// Deja en wwwroot lo que necesita la vista en 3D: la biblioteca three.js y los modelos del repositorio, aligerados.
// Los niveles de detalle de cada modelo van en un solo fichero, uno por escena. No toca los originales. Los coches de un mismo tren
// llevan todos las mismas texturas: van aparte, en un fichero por tren, para bajarlas y tenerlas en memoria una sola vez.
//   npm install && npm run preparar        (solo rehace lo que haya cambiado; «-- --todo» lo rehace entero)
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { dedup, flatten, join, mergeDocuments, prune, quantize, reorder, resample, textureCompress, unpartition, weld } from '@gltf-transform/functions';
import { MeshoptEncoder } from 'meshoptimizer';
import { build } from 'esbuild';
import sharp from 'sharp';
import { createHash } from 'node:crypto';
import { availableParallelism } from 'node:os';
import { fileURLToPath } from 'node:url';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const AQUI = path.dirname(fileURLToPath(import.meta.url)), RAIZ = path.join(AQUI, '..'), DESTINO = path.join(AQUI, 'wwwroot/modelos'), SUELTAS = path.join(DESTINO, 'sueltas'), YO = fileURLToPath(import.meta.url);
const leer = f => JSON.parse(fs.readFileSync(path.join(RAIZ, f), 'utf8'));
const fichas = d => fs.readdirSync(path.join(RAIZ, 'datos', d)).filter(f => f.endsWith('.json')).map(f => leer(`datos/${d}/${f}`));
const dir = d => [...new Set(fs.readdirSync(path.join(RAIZ, d)).filter(f => f.endsWith('_LOD0.glb')).map(f => d + '/' + f.slice(0, -9)))];

const CABINA = 9, fichero = (r, n) => path.join(RAIZ, n === CABINA ? r + '.glb' : `${r}_LOD${n}.glb`);     // una cabina no tiene niveles
// Qué modelos, y con qué niveles. El de primer plano, solo donde se va a mirar de cerca.
const cochesDe = u => { const f = leer(`datos/${u}.json`); return f.composiciones ? [...new Set(f.composiciones[0].coches.map(c => c.coche))].map(c => f.coches[c]) : [] };
const GENTE = [...fs.readFileSync(path.join(RAIZ, 'logica/Runtime/Montaje.cs'), 'utf8').match(/string\[\] Gente = \{([^}]*)\}/)[1].matchAll(/"(\w+)"/g)].map(m => m[1]);
const LISTA = Object.values(Object.fromEntries([
  ...fichas('locomotoras').flatMap(f => f.tender ? [f.modelo, f.tender.modelo] : [f.modelo]).map(m => [m, [0, 1, 2]]),
  ...[...fichas('vagones'), ...fichas('cargas')].map(f => [f.modelo, [1, 2]]),
  ...dir('modelos/escenario/via').filter(m => /Via_|Curva_|Desvio_|Travesia_|Cruce_|Topera_Carril|Final_|Motor_|Palanca_/.test(m)).map(m => [m, [0, 1, 2]]),
  ...dir('modelos/escenario/catenaria').filter(m => /Portico|Poste_Cat|Vano/.test(m)).map(m => [m, [1, 2]]),
  ...['Senal_Alta_3', 'Senal_Baja_2'].map(m => ['modelos/escenario/senales/' + m, [0, 1, 2]]),
  // Los coches sueltos de los pedidos, y los trenes de viajeros que se pueden traer, con sus cabinas; los andenes, y la gente que espera en ellos.
  ...fichas('coches').filter(f => f.tipo === 'coche_viajeros').map(f => [f.modelo, [0, 1, 2]]),
  ...leer('datos/trenes_viajeros.json').flatMap(t => [t.unidad && `unidades/${t.unidad}`, ...(t.coches ?? []).map(c => `coches/${c}`)].filter(Boolean).flatMap(cochesDe)).flatMap(c => [[c.modelo, [0, 1, 2]], ...c.modelo_cabina ? [[c.modelo_cabina, [CABINA]]] : []]),
  ...['Anden_6', 'Anden_Rampa', 'Anden_Rampa_Fin'].map(m => ['modelos/escenario/estacion/' + m, [1, 2]]),
  ...leer('datos/construcciones.json').flatMap(c => c.anden?.cosas ?? []).map(c => [c.modelo, [1, 2]]),
  ...GENTE.map(m => ['modelos/vida/personas/' + m, [1, 2]]),
  // Las fábricas y las casas de las zonas no se miran tan de cerca como lo que está junto a la vía.
  ...leer('datos/construcciones.json').map(c => [c.modelo, /industrias|ciudad/.test(c.modelo) ? [1, 2] : [0, 1, 2]]),
  ...[...new Set(leer('datos/mundo.json').zonas.flatMap(z => (z.adornos ?? []).map(a => a.modelo)))].map(m => [m, [1, 2]]),
  // El río, los puentes para pasarlo, y el viaducto de las vías que pasan por encima de otras.
  ['modelos/agua/rios/Rio', [1, 2]], ['modelos/escenario/estacion/Puente_Celosia_1', [0, 1, 2]], ...['estacion/Estribo_1', 'estacion/Pila_1', 'estacion/Viaducto_1', 'obras/Viaducto_Alto_1', 'obras/Viaducto_Moderno_1'].map(m => ['modelos/escenario/' + m, [1, 2]]),
  ...fichas('locomotoras').filter(f => f.modelo_cabina).map(f => [f.modelo_cabina, [CABINA]]),
].map(x => [x[0], x])));      // sin repetir
const LADO = { Color: [2048, 1024, 512], Normal: [1024, 1024, 512], ORM: [1024, 512, 256] };   // píxeles de cada textura según el nivel

const deTren = ruta => /\/(unidades|coches)\//.test(ruta), json = f => JSON.parse(fs.readFileSync(path.join(DESTINO, f), 'utf8'));

// De GLB a glTF en texto, con los datos dentro: hay sitios web que no sirven ficheros .glb.
function aTexto(glb) {
  const n = glb.readUInt32LE(12), j = JSON.parse(glb.toString('utf8', 20, 20 + n)); j.buffers[0].uri = 'data:application/octet-stream;base64,' + glb.toString('base64', 28 + n, 28 + n + glb.readUInt32LE(20 + n)); return JSON.stringify(j);
}

async function modelo(ruta, niveles) {
  await MeshoptEncoder.ready;
  const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
  const aparte = deTren(ruta) && niveles[0] !== CABINA; let doc = null; const callado = { debug() { }, info() { }, warn() { }, error: console.error }; const escenario = /\/(escenario|ciudad|agua|vida)\//.test(ruta);
  for (const n of niveles) {
    const d = await io.read(fichero(ruta, n)); d.setLogger(callado); d.getRoot().listScenes()[0].setName('LOD' + (n === CABINA ? 0 : n));
    if (/\/personas\//.test(ruta)) { for (const a of d.getRoot().listAnimations()) a.dispose(); await d.transform(flatten(), join({ keepNamed: false })) }      // esperan quietas: de una pieza, para que cueste menos dibujarlas
    if (escenario) for (const t of d.getRoot().listTextures()) t.dispose();     // comparten las suyas: van aparte, una sola vez
    else for (const [k, l] of Object.entries(n === CABINA ? { '': [] } : LADO)) await d.transform(textureCompress({ encoder: sharp, targetFormat: 'webp', quality: k === 'Color' ? 84 : 78, resize: [l[n] ?? 1024, l[n] ?? 1024], pattern: new RegExp(k) }));
    if (aparte) for (const t of d.getRoot().listTextures()) t.setURI(createHash('md5').update(t.getImage()).digest('hex').slice(0, 8));
    // Al comprimir, la malla cambia de escala. Se cuelga de un nodo propio para que los de las piezas conserven su sitio y su giro.
    for (const o of d.getRoot().listNodes()) { const m = o.getMesh(); if (m) { o.setMesh(null); o.addChild(d.createNode('').setMesh(m)); for (const a of d.getRoot().listAnimations()) for (const c of a.listChannels()) if (c.getTargetNode() === o && c.getTargetPath() === 'weights') c.dispose() } }
    if (doc) mergeDocuments(doc, d); else doc = d;
  }
  doc.setLogger(callado);
  // Los materiales iguales se juntan solo si se llaman igual: por el nombre se sabe qué textura compartida llevan y cuál es el parabrisas.
  await doc.transform(dedup({ propertyTypes: ['Accessor', 'Mesh', 'Texture', 'Skin'] }), dedup({ propertyTypes: ['Material'], keepUniqueNames: true }), prune({ keepLeaves: true, keepAttributes: true }), weld(), resample(), reorder({ encoder: MeshoptEncoder, target: 'size' }), quantize({ quantizePosition: 14, quantizeNormal: 8, quantizeColor: 8, quantizationVolume: 'mesh' }), unpartition());
  doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.FILTER });
  const f = path.join(DESTINO, path.basename(ruta) + '.json'); if (!aparte) return fs.writeFileSync(f, aTexto(Buffer.from(await io.writeBinary(doc))));
  const { json: j, resources } = await io.writeJSON(doc); for (const i of j.images ?? []) { fs.writeFileSync(path.join(SUELTAS, i.uri), resources[i.uri]); i.uri = `Texturas_${path.basename(path.dirname(ruta))}.json#${i.uri}` }
  j.buffers[0].uri = 'data:application/octet-stream;base64,' + Buffer.from(resources[j.buffers[0].uri]).toString('base64'); fs.writeFileSync(f, JSON.stringify(j));
}

if (process.argv[2] === '--unos') { for (const [r, n] of JSON.parse(process.argv[3])) await modelo(r, n); process.exit() }

fs.mkdirSync(SUELTAS, { recursive: true });
await build({
  stdin: { contents: `export * from 'three'; export { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'; export { MeshoptDecoder } from 'meshoptimizer/decoder';`, resolveDir: AQUI },
  bundle: true, format: 'esm', minify: true, legalComments: 'eof', outfile: path.join(AQUI, 'wwwroot/lib/tres.js'),
});
// Las casas llevan además letreros y un poco de vegetación. El suelo del río se ve siempre desde algo de altura.
for (const [T, cuales, lado] of [['modelos/escenario/texturas/', /./], ['modelos/ciudad/texturas/', /^Letreros_/], ['modelos/naturaleza/texturas/', /^Naturaleza_/], ['modelos/vida/texturas/', /./], ['modelos/naturaleza/suelos/', /^Suelo_(Rio|Granito|Rambla|Tierra)_(Color|Normal)/, 512]])
  for (const f of fs.readdirSync(path.join(RAIZ, T)).filter(f => cuales.test(f))) await sharp(path.join(RAIZ, T, f)).resize(lado).webp({ quality: 82 }).toFile(path.join(DESTINO, f.replace('.jpg', '.webp')));
const viejo = ([r, n]) => { const d = path.join(DESTINO, path.basename(r) + '.json'); return process.argv.includes('--todo') || !fs.existsSync(d) || Math.max(fs.statSync(YO).mtimeMs, ...n.map(l => fs.statSync(fichero(r, l)).mtimeMs)) > fs.statSync(d).mtimeMs };
const faltan = LISTA.filter(viejo), k = Math.min(8, availableParallelism()), partes = Array.from({ length: k }, (_, i) => faltan.filter((_, j) => j % k === i)).filter(p => p.length);
await Promise.all(partes.map(p => new Promise((bien, mal) => spawn(process.execPath, [YO, '--unos', JSON.stringify(p)], { stdio: 'inherit' }).on('exit', c => c ? mal(new Error('No se ha podido preparar un modelo')) : bien()))));
// Las texturas de cada tren, juntas: las que usan sus coches y ninguna más. Las de los que no han cambiado ya estaban.
const juegos = {}; for (const [r] of LISTA.filter(([r]) => deTren(r))) for (const i of json(path.basename(r) + '.json').images ?? []) if (i.uri) { const [f, h] = i.uri.split('#'); (juegos[f] ??= new Set()).add(h) }
for (const [f, hs] of Object.entries(juegos)) { const antes = fs.existsSync(path.join(DESTINO, f)) ? json(f) : {}; fs.writeFileSync(path.join(DESTINO, f), JSON.stringify(Object.fromEntries([...hs].sort().map(h => [h, antes[h] ?? fs.readFileSync(path.join(SUELTAS, h)).toString('base64')])))) }
fs.rmSync(SUELTAS, { recursive: true });
const nombres = new Set([...LISTA.map(([r]) => path.basename(r) + '.json'), ...Object.keys(juegos)]); for (const f of fs.readdirSync(DESTINO)) if (!f.endsWith('.webp') && !nombres.has(f)) fs.rmSync(path.join(DESTINO, f));
console.log(`${faltan.length} modelos preparados de ${LISTA.length}, ${(fs.readdirSync(DESTINO).reduce((s, f) => s + fs.statSync(path.join(DESTINO, f)).size, 0) / 1e6).toFixed(1)} MB en total`);
