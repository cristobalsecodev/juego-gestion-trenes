// La vista en 3D. No sabe de reglas: pone cada modelo donde le dice el juego.
// Los ejes son los del plano: x hacia la derecha, z hacia abajo, y hacia arriba, en metros. La altura se cuenta desde el suelo: de que cada cosa
// suba y baje con él se encarga suelo.js al dibujarla.
import * as T from './lib/tres.js';
import { alto as delSuelo, ponerSuelo, seVe, plegar, losas, inclinacion } from './suelo.js';
import { crearClima } from './clima.js';
import { levantarMontes } from './relieve.js';
import { ajustarCruce } from './cruces.js';
import { levantarRio, mascaraDeRio, doblarPuente } from './rios.js';
import { levantarVia } from './alzadas.js';
import { rellenar, estaEn } from './malla.js';
import { crearLuces } from './senales.js';

const RAD = Math.PI / 180, FILA = 4.5, HILO = 5.3;
const azar = s => { let h = 7; for (const c of String(s)) h = (h * 31 + c.charCodeAt(0)) | 0; return () => ((h = Math.imul(h ^ (h >>> 15), 2246822519) + 1013904223 | 0) >>> 0) / 4294967296 };
const nombre = r => r.slice(r.lastIndexOf('/') + 1);
const mezcla = (a, b, k) => a + (b - a) * k, entre = (v, a, b) => Math.max(a, Math.min(b, v));

export function crearEscena(lienzo) {
  const tactil = matchMedia('(pointer:coarse)').matches, CERCA = tactil ? .55 : 1;
  const r = new T.WebGLRenderer({ canvas: lienzo, antialias: true, powerPreference: 'high-performance' });
  r.toneMapping = T.ACESFilmicToneMapping; r.toneMappingExposure = 1.05; r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap;
  let nitidez = Math.min(devicePixelRatio || 1, tactil ? 1.5 : 2), sucio = true, reagrupar = true, ultimo = 0, lentos = 0, rapidos = 0;
  const escena = new T.Scene(), camara = new T.PerspectiveCamera(38, 1, .5, 12000), suelo = new T.Group(), via = new T.Group(), trenes = new T.Group(); escena.add(suelo, via, trenes);

  // ---- cielo y luz
  const cielo = document.createElement('canvas'); cielo.width = 16; cielo.height = 256;
  const tCielo = new T.CanvasTexture(cielo); tCielo.colorSpace = T.SRGBColorSpace; tCielo.mapping = T.EquirectangularReflectionMapping; escena.background = tCielo;
  escena.fog = new T.Fog('#d9e2e0', 500, 1900);
  const sol = new T.DirectionalLight('#fff1d8', 3.1); sol.castShadow = true; sol.shadow.mapSize.set(tactil ? 1024 : 2048, tactil ? 1024 : 2048); sol.shadow.bias = -.0004; sol.shadow.normalBias = .06; escena.add(sol, sol.target);
  const DIR_SOL = new T.Vector3(-.45, .8, .62).normalize();

  const clima = crearClima(T, escena, sol, r, { tactil, cielo: tCielo, lienzoCielo: cielo, ensuciar: () => sucio = true });

  // ---- materiales del escenario: sus texturas se comparten y se cargan una sola vez
  const tex = new T.TextureLoader(), comunes = {};
  const textura = (f, color) => { const t = tex.load('modelos/' + f + '.webp', () => sucio = true); t.wrapS = t.wrapT = T.RepeatWrapping; t.flipY = false; t.anisotropy = 8; if (color) t.colorSpace = T.SRGBColorSpace; return t };
  function comun(m, conColor) {
    const base = { M_Via: 'Via', M_Escenario: 'Escenario', M_Rotulos: 'Rotulos', M_Letreros: 'Letreros', M_Naturaleza: 'Naturaleza', M_Vida: 'Vida' }[m.name]; if (!base) return m;
    return comunes[base + conColor] ??= (() => { const o = comunes[base + !conColor], n = o ? o.clone() : new T.MeshStandardMaterial({ name: m.name, map: textura(base + '_Color', true), normalMap: textura(base + '_Normal'), roughnessMap: textura(base + '_ORM'), metalnessMap: null, roughness: 1, metalness: 0 }); n.metalnessMap = n.roughnessMap; n.metalness = m.metalness ?? 1; n.vertexColors = conColor; n.side = m.side; return clima.vestir(n) })();
  }

  // ---- modelos
  const cargador = new T.GLTFLoader().setMeshoptDecoder(T.MeshoptDecoder), pedidos = new Map();
  // Con <img> y no con fetch, que la página puede tener prohibido para lo que va dentro del modelo.
  // Las texturas que comparten los coches de un tren vienen aparte, en un fichero por tren: se piden una vez, y la tarjeta gráfica guarda una sola copia.
  const deTrenes = new Map(), juegos = new Map();
  async function deTren(url) {
    const [f, h] = url.split('#'); if (!juegos.has(f)) juegos.set(f, pedir(f).catch(e => { juegos.delete(f); throw e }));
    const u = URL.createObjectURL(new Blob([Uint8Array.from(atob((await juegos.get(f))[h]), c => c.charCodeAt(0))], { type: 'image/webp' })); try { return await tex.loadAsync(u) } finally { URL.revokeObjectURL(u) }
  }
  cargador.register(p => {
    const suyo = new T.TextureLoader(p.options.manager); return p.textureLoader = { load(url, bien, _, mal) { if (!url.startsWith('modelos/')) return suyo.load(url, bien, undefined, mal); if (!deTrenes.has(url)) deTrenes.set(url, deTren(url)); deTrenes.get(url).then(t => { const v = t.source.version, c = t.clone(); t.source.version = v; bien(c) }, e => { deTrenes.delete(url); mal(e) }) } }, { name: 'imagenes' };
  });
  // El modelo viene como glTF en texto. Se rehace el GLB aquí, para no tener que pedir otra vez los datos que lleva dentro.
  // De seis en seis y con reintentos: pedir cien ficheros de golpe puede hacer que el servidor frene.
  let libres = 6; const cola = [];
  async function pedir(url) {
    if (libres > 0) libres--; else await new Promise(r => cola.push(r));
    try {
      for (let i = 0; ; i++) try { const q = await fetch(url, { signal: AbortSignal.timeout(90000) }); if (!q.ok) throw new Error('respuesta ' + q.status); return await q.json() } catch (e) { if (i === 2) throw e; await new Promise(r => setTimeout(r, 600 * 3 ** i)) }
    } finally { const s = cola.shift(); if (s) s(); else libres++ }
  }
  async function traer(url) {
    const j = await pedir(url), t = atob(j.buffers[0].uri.split(',')[1]); delete j.buffers[0].uri;
    const c = new TextEncoder().encode(JSON.stringify(j)); const k = (c.length + 3) & ~3, m = (t.length + 3) & ~3, b = new ArrayBuffer(28 + k + m), v = new DataView(b), u = new Uint8Array(b);
    [0x46546C67, 2, b.byteLength, k, 0x4E4F534A].forEach((x, i) => v.setUint32(i * 4, x, true)); u.fill(32, 20, 20 + k); u.set(c, 20); v.setUint32(20 + k, m, true); v.setUint32(24 + k, 0x004E4942, true);
    for (let i = 0, o = 28 + k; i < t.length; i++) u[o + i] = t.charCodeAt(i); return b;
  }
  let alCargar = () => { }, pendientes = 0, pedidas = 0, fallidas = 0;
  function cargar(ruta) {
    const n = nombre(ruta); if (pedidos.has(n)) return pedidos.get(n);
    pendientes++; pedidas++;
    const p = traer(`modelos/${n}.json`).then(b => cargador.parseAsync(b, 'modelos/')).then(g => {
      const m = { nombre: n, clips: g.animations, niveles: [] };
      for (const e of g.scenes) { const k = +e.name.slice(3); e.updateMatrixWorld(true); e.traverse(o => { if (o.isMesh) { o.material = comun(o.material, !!o.geometry.attributes.color); if (!/_Cabina$/.test(n)) clima.vestir(o.material); o.castShadow = true; o.receiveShadow = true; if (o.material.map) o.material.map.anisotropy = 8 } }); m.niveles[k] = e }
      if (g.animations.some(c => /^Pantografo_\d_subir/.test(c.name))) pantografos(m);
      m.caja = new T.Box3().setFromObject(m.niveles.findLast(x => x)); return m;
    }).catch(e => { fallidas++; console.error('No se ha podido cargar', n, e); return null }).finally(() => { pendientes--; alCargar(pedidas - pendientes, pedidas); sucio = reagrupar = true });
    pedidos.set(n, p); return p;
  }
  // El último pantógrafo, arriba hasta tocar el hilo; los demás, plegados. Los otros niveles copian la postura.
  function pantografos(m) {
    const e = m.niveles[0]; if (!e) return; const mix = new T.AnimationMixer(e), clips = m.clips.filter(c => /^Pantografo_\d_subir/.test(c.name)), caja = new T.Box3();
    clips.forEach((c, i) => {
      const a = mix.clipAction(c); a.play(); const pieza = e.getObjectByName(c.name.slice(0, 12)), pon = t => { a.time = t; mix.update(0); e.updateMatrixWorld(true); return pieza ? caja.setFromObject(pieza, true).max.y : 0 };
      let lo = 0, hi = c.duration * .999; if (i === clips.length - 1 && pon(hi) > HILO) { for (let k = 0; k < 12; k++) { const t = (lo + hi) / 2; if (pon(t) < HILO) lo = t; else hi = t } } pon(lo);
    });
    const pose = {}; e.traverse(o => { if (/^Panto/.test(o.name)) pose[o.name] = [o.position.clone(), o.quaternion.clone(), o.scale.clone()] }); mix.stopAllAction();
    for (const x of m.niveles) x?.traverse(o => { const p = pose[o.name.replace(/_LOD\d$/, '')]; if (p) { o.position.copy(p[0]); o.quaternion.copy(p[1]); o.scale.copy(p[2]) } });
    for (const x of m.niveles) x?.updateMatrixWorld(true);
  }

  // ---- vía, catenaria y edificios: muchas copias de pocos modelos, que se dibujan de una vez
  let lotes = [], personas = [], tanda = 0, desvios = {}, edificios = [], maquinas = new Map(), cruces = new Map(), version = 0;
  /** Un punto, a la altura a la que se ve. */
  const subido = v => { v.y += delSuelo(v.x, v.z); return v };
  const M = new T.Matrix4(), Q = new T.Quaternion(), Q2 = new T.Quaternion(), X = new T.Vector3(1, 0, 0), P = new T.Vector3(), S = new T.Vector3(), Y = new T.Vector3(0, 1, 0);
  /** Dónde va una pieza. La última cifra es lo que sube por cada metro hacia delante. */
  const matriz = ([, x, z, rumbo, y, ancho, largo, , , , cuesta = 0]) => { Q.setFromAxisAngle(Y, Math.PI - rumbo * RAD); if (cuesta) Q.multiply(Q2.setFromAxisAngle(X, -Math.atan(cuesta))); return new T.Matrix4().compose(P.set(x, y, -z), Q, S.set(ancho, 1, largo * Math.hypot(1, cuesta))) };
  function lote(m, piezas) {
    const l = { m, piezas, niveles: m.niveles.map((e, k) => {
      if (!e) return null; const mallas = []; let tope = piezas.length;
      e.traverse(o => { if (!o.isMesh) return; const im = new T.InstancedMesh(o.geometry, o.material, tope); im.userData.propia = o.matrixWorld.clone(); im.count = 0; im.frustumCulled = false; im.castShadow = !/^(Via_|Curva|Travesia|Cruce_)/.test(m.nombre) && k < 2; im.receiveShadow = true; via.add(im); mallas.push(im) });
      return { mallas, n: 0 };
    }), alto: m.caja.max.y };
    return l;
  }
  /** Los trozos de vía que pasan cerca de una línea [[x, z, rumbo], …]. */
  const alLado = (linea, trozos) => { const xs = linea.map(q => q[0]), zs = linea.map(q => -q[1]), [x0, x1, z0, z1] = [Math.min(...xs) - 12, Math.max(...xs) + 12, Math.min(...zs) - 12, Math.max(...zs) + 12]; return trozos.filter(([a, b, c, d]) => Math.max(a, c) > x0 && Math.min(a, c) < x1 && Math.max(b, d) > z0 && Math.min(b, d) < z1) };
  // Los carteles y los edificios de las estaciones traen un nombre de ejemplo. Encima se les pone el suyo.
  const luces = crearLuces(T, via);
  const placas = new Map(), carteles = new T.Group(); via.add(carteles);
  function placa(texto, forma) {
    const clave = texto + forma.toFixed(1); if (placas.has(clave)) return placas.get(clave); const c = document.createElement('canvas'), h = c.height = 160, w = c.width = Math.round(h * forma), x = c.getContext('2d'); let l = h * .56;
    x.fillStyle = '#1b3b7d'; x.fillRect(0, 0, w, h); x.strokeStyle = '#f4f4f0'; x.lineWidth = 7; x.strokeRect(10, 10, w - 20, h - 20); x.fillStyle = '#f4f4f0'; x.textAlign = 'center'; x.textBaseline = 'middle';
    do x.font = `700 ${l}px Barlow,Arial,sans-serif`; while (x.measureText(texto).width > w - 60 && (l -= 4) > 20); x.fillText(texto, w / 2, h / 2 + l * .05);
    const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; const m = clima.vestir(new T.MeshStandardMaterial({ map: t, roughness: .55 })); placas.set(clave, m); return m;
  }
  /** Las placas con el nombre que tiene un modelo: son los trozos planos que llevan esa parte de la textura de rótulos. */
  function placasDe(m) {
    const caras = new Map(), a = new T.Vector3(), b = new T.Vector3(), c = new T.Vector3(), n = new T.Vector3();
    m.niveles.find(e => e).traverse(o => {
      if (!o.isMesh || o.material.name !== 'M_Rotulos') return; const { position: p, uv } = o.geometry.attributes, ind = o.geometry.index;
      for (let i = 0; i < ind.count; i += 3) {
        const t = [0, 1, 2].map(k => ind.getX(i + k)); if (!t.every(k => uv.getX(k) > .055 && uv.getX(k) < .66 && uv.getY(k) > .315 && uv.getY(k) < .43)) continue;
        [a, b, c].forEach((v, k) => v.fromBufferAttribute(p, t[k]).applyMatrix4(o.matrixWorld)); n.copy(b).sub(a).cross(V3.copy(c).sub(a)).normalize(); const k = [n.x, n.y, n.z, n.dot(a)].map(v => Math.round(v * 20)).join();
        if (!caras.has(k)) caras.set(k, { n: n.clone(), caja: new T.Box3() }); for (const v of [a, b, c]) caras.get(k).caja.expandByPoint(v);
      }
    });
    return [...caras.values()].map(({ n, caja }) => { const d = caja.getSize(new T.Vector3()); return { an: Math.hypot(d.x, d.z), al: d.y, m: new T.Matrix4().compose(caja.getCenter(new T.Vector3()).addScaledVector(n, .012), new T.Quaternion().setFromAxisAngle(Y, Math.atan2(n.x, n.z)), new T.Vector3(1, 1, 1)) } });
  }
  function rotular(modelos, piezas, nombres) {
    for (const o of [...carteles.children]) { carteles.remove(o); o.geometry.dispose() }
    for (const p of piezas) { const m = nombres[p[8]] && modelos.get(p[0]); if (m) for (const q of m.placas ??= placasDe(m)) { const o = new T.Mesh(new T.PlaneGeometry(q.an, q.al), placa(nombres[p[8]], q.an / q.al)); o.matrixAutoUpdate = false; o.matrix.copy(matriz(p)).multiply(q.m); o.receiveShadow = true; carteles.add(o) } }
    soltarPlacas(new Set(carteles.children.map(o => o.material)));
  }
  /** Libera las placas de los nombres que ya no lleva nadie. */
  function soltarPlacas(puestas) {
    for (const [clave, m] of placas) {
      if (puestas.has(m)) continue;
      m.map.dispose();
      m.dispose();
      placas.delete(clave);
    }
  }
  /** «puentes» son los de piedra; «alzadas», las vías que pasan por encima de otras; y «trozosDeVia», los trozos rectos de todas: donde van juntas, sus puentes también. */
  async function montar(piezas, nombres = {}, puentes = [], alzadas = [], trozosDeVia = []) {
    const mia = ++version, modelos = new Map(await Promise.all([...new Set([...piezas.map(p => p[0]), ...puentes.map(p => p.modelo), ...alzadas.map(p => p.modelo)])].map(async r => [r, await cargar(r)]))); if (mia !== version) return;
    for (const l of lotes) for (const k of l.niveles) for (const im of k?.mallas ?? []) { via.remove(im); im.dispose() }
    for (const d of Object.values(desvios)) for (const x of d.partes) via.remove(x.raiz);
    const antes = maquinas; for (const x of antes.values()) quitarMaquina(x);
    lotes = []; desvios = {}; edificios = []; maquinas = new Map();
    // Un cruce no se repite: cada uno se ajusta a sus dos vías. Los que siguen igual no se rehacen.
    const tenia = cruces; cruces = new Map();
    for (const p of piezas) {
      const m = p[9] && modelos.get(p[0]); if (!m) continue; const k = p[0] + JSON.stringify(p[9]), suyo = tenia.get(k) ?? ajustarCruce(T, m, ...p[9]); cruces.set(k, suyo); tenia.delete(k);
      const centro = new T.Vector3(p[1], 0, -p[2]); lotes.push(lote(suyo, [{ mt: new T.Matrix4().setPosition(centro), centro: subido(centro.clone()) }]));
    }
    const poner = suyo => { const centro = new T.Vector3(suyo.centro[0], 0, suyo.centro[1]); lotes.push(lote(suyo, [{ mt: new T.Matrix4().setPosition(centro), centro: subido(centro.clone()) }])) };
    for (const p of alzadas) {
      const m = modelos.get(p.modelo); if (!m) continue; const suyas = alLado(p.linea, trozosDeVia), k = JSON.stringify([p, suyas]), partes = tenia.get(k + 0) ? Array.from({ length: tenia.get(k + 0).de }, (_, i) => tenia.get(k + i)) : levantarVia(T, m, mMonte, p, suyas);
      partes.forEach((s, i) => { s.de = partes.length; cruces.set(k + i, s); tenia.delete(k + i); poner(s) });
    }
    // Los puentes de piedra tampoco: dependen de la vía que llevan y de las que tienen al lado.
    for (const p of puentes) {
      const m = modelos.get(p.modelo); if (!m) continue; const suyas = alLado(p.linea, trozosDeVia), k = JSON.stringify([p, suyas]), suyo = tenia.get(k) ?? doblarPuente(T, m, p, suyas); cruces.set(k, suyo); tenia.delete(k); poner(suyo);
    }
    for (const m of tenia.values()) for (const e of m.niveles) e?.traverse(o => o.geometry?.dispose());
    for (const [ruta, m] of modelos) {
      if (!m) continue; const suyas = piezas.filter(p => p[0] === ruta), sola = p => p[8] >= 0 && (m.clips.length > 0 || MANGUERAS[m.nombre]), fijas = suyas.filter(p => !p[7] && !p[9] && !sola(p));
      if (fijas.length) lotes.push(lote(m, fijas.map(p => { const mt = matriz(p); return { mt, centro: subido(new T.Vector3().setFromMatrixPosition(mt).add(new T.Vector3(...(/^Via|^Curva|^Trav/.test(m.nombre) ? [0, 0, (m.caja.min.z + m.caja.max.z) / 2 * p[6]] : [0, 0, 0])).applyQuaternion(Q.setFromAxisAngle(Y, Math.PI - p[3] * RAD)))) } })));
      for (const p of suyas) if (p[7]) {
        const D = desvios[p[7]] ??= { partes: [], u: null, meta: 0 }, raiz = new T.Group(); raiz.applyMatrix4(matriz(p)); via.add(raiz);
        D.partes.push({ raiz, niveles: m.niveles.map(e => { if (!e) return null; const o = e.clone(true); o.visible = false; o.traverse(x => { if (x.isMesh) x.castShadow = false }); raiz.add(o); return { o, claves: claves(m, o) } }) });
      }
      for (const p of suyas) if (sola(p)) maquinas.set(p[8], maquina(m, p, antes));
      for (const p of suyas) if (p[8] >= 0) { const caja = m.caja.clone().applyMatrix4(matriz(p)); caja.getCenter(V3); edificios.push({ i: p[8], caja: caja.translate(P.set(0, delSuelo(V3.x, V3.z), 0)) }) }
    }
    luces.poner(piezas.filter(p => /\/senales\//.test(p[0]) && modelos.get(p[0])).map(p => ({ m: modelos.get(p[0]), mt: matriz(p) }))); luces.ver(aspectos);
    rotular(modelos, piezas, nombres); reagrupar = sucio = true;
  }
  let aspectos = [];
  /** Lo que enseña cada señal, en el orden en que están en las piezas. */
  const senales = l => { aspectos = l; if (luces.ver(l)) sucio = true };
  /** La gente que espera en los andenes, cada una con su modelo y su sitio, como las piezas de montar(). */
  async function gente(lista) {
    const mia = ++tanda, modelos = await Promise.all([...new Set(lista.map(p => p[0]))].map(async r => [r, await cargar(r)])); if (mia !== tanda) return;
    for (const l of personas) for (const k of l.niveles) for (const im of k?.mallas ?? []) { via.remove(im); im.dispose() }
    personas = modelos.filter(([, m]) => m).map(([ruta, m]) => Object.assign(lote(m, lista.filter(p => p[0] === ruta).map(p => { const mt = matriz([...p, 1, 1]); return { mt, centro: subido(new T.Vector3().setFromMatrixPosition(mt)) } })), { gente: true })); reagrupar = sucio = true;
  }
  // El principio y el final de la animación de agujas, para poder pararla en cualquier punto y en cualquier nivel.
  function claves(m, o, cual = /cambiar$/i) {
    const c = m.clips.find(c => cual.test(c.name)); if (!c) return [];
    return c.tracks.map(t => { const [quien, que] = [t.name.slice(0, t.name.lastIndexOf('.')), t.name.slice(t.name.lastIndexOf('.') + 1)], n = o.getObjectByName(quien) ?? [1, 2].map(k => o.getObjectByName(`${quien}_LOD${k}`)).find(x => x), l = t.getValueSize(), v = t.values; return n && (que === 'position' || que === 'quaternion') && { n, que, a: Array.from(v.slice(0, l)), b: Array.from(v.slice(-l)) } }).filter(x => x);
  }
  const Qa = new T.Quaternion(), Qb = new T.Quaternion();
  function agujas(estado, ya) { for (const k in desvios) { const d = desvios[k], m = estado[k] ? 1 : 0; if (d.meta !== m || d.u === null) { d.meta = m; if (ya || d.u === null) { d.u = m; moverAgujas(d) } sucio = true } } }
  const alPunto = (lista, u) => { for (const c of lista) if (c.que === 'position') c.n.position.set(...c.a.map((v, i) => mezcla(v, c.b[i], u))); else c.n.quaternion.slerpQuaternions(Qa.fromArray(c.a), Qb.fromArray(c.b), u) };
  function moverAgujas(d) { for (const p of d.partes) for (const n of p.niveles) alPunto(n?.claves ?? [], d.u) }

  // ---- edificios con piezas que se mueven
  const COLOR_CHORRO = { carbon: '#1d1e20', balasto: '#8f8b84', mineral: '#7a4433', arrabio: '#ff7a1c', grano: '#d9ac45', abono: '#e4dfcf' };
  /** De dónde sale la manguera de los que no tienen brazo, y hasta dónde llega: el costado de la locomotora. */
  const MANGUERAS = { Arenero: [[-2.4, 1.28, 0], [-1.42, 1.25, .3]], Surtidor_Gasoleo: [[-2.68, .85, 2.7], [-1.4, 1.05, .4]] };
  function maquina(m, p, antes) {
    const raiz = new T.Group(); raiz.applyMatrix4(matriz(p)); via.add(raiz);
    const x = { nombre: m.nombre, raiz, clips: m.clips.map(c => c.name), base: 0, grados: 0, puertas: 0, chorro: null, niveles: m.niveles.map(e => {
      if (!e) return null; const o = e.clone(true); o.visible = false; raiz.add(o);
      return { o, claves: Object.fromEntries(m.clips.map(c => [c.name, claves(m, o, new RegExp('^' + c.name + '$'))])), puente: o.getObjectByName('Puente') ?? o.getObjectByName('Puente_LOD1') ?? o.getObjectByName('Puente_LOD2') };
    }) };
    for (const n of x.niveles) if (n?.puente) n.q = n.puente.quaternion.clone();
    for (const v of antes.values()) if (v.nombre === x.nombre && v.raiz.position.distanceTo(raiz.position) < .1) { x.base = v.base; x.puertas = v.puertas }     // el puente se queda como estaba
    if (/^(Silo_Grano|Cargadero_Carbon|Cargadero_Arrabio)$/.test(m.nombre)) {
      const y = m.niveles[0]?.getObjectByName('Carga')?.position.y ?? 4.5, g = new T.CylinderGeometry(.17, .26, 1, 10, 1, true); x.chorro = new T.Mesh(g, new T.MeshStandardMaterial({ color: '#333', roughness: 1, side: T.DoubleSide }));
      x.chorro.scale.y = y - 1.9; x.chorro.position.y = (y + 1.9) / 2; x.chorro.visible = false; raiz.add(x.chorro);
    }
    if (MANGUERAS[m.nombre]) {
      const [a, b] = MANGUERAS[m.nombre].map(q => new T.Vector3(...q)), medio = a.clone().lerp(b, .5); medio.y = Math.max(.15, medio.y - .75);
      x.manguera = new T.Mesh(new T.TubeGeometry(new T.QuadraticBezierCurve3(a, medio, b), 14, .045, 7), new T.MeshStandardMaterial({ color: '#1b1b1c', roughness: .8 })); x.manguera.visible = false; raiz.add(x.manguera);
    }
    girarPuente(x); return x;
  }
  /** El modelo es compartido y se queda; el chorro y la manguera son solo suyos. */
  function quitarMaquina(x) {
    via.remove(x.raiz);
    for (const o of [x.chorro, x.manguera]) {
      o?.geometry.dispose();
      o?.material.dispose();
    }
  }
  function girarPuente(x) { for (const n of x.niveles) if (n?.puente && /Puente_Giratorio/.test(x.nombre)) n.puente.quaternion.setFromAxisAngle(Y, -(x.base + x.grados) * RAD).multiply(n.q) }
  const suave = u => { u = entre(u, 0, 1); return u * u * (3 - 2 * u) }, pico = (p, a, b) => p < a || p > b ? 0 : suave(1 - Math.abs(2 * (p - a) / (b - a) - 1));
  /** Dónde está cada pieza cuando el trabajo va por «p». Las grúas van y vuelven una vez por cada bulto. */
  function postura(clip, p, bultos) {
    const c = p * bultos % 1;
    if (/^Carro_mover/.test(clip)) return c < .3 ? suave(c / .3) : c < .5 ? 1 : c < .8 ? 1 - suave((c - .5) / .3) : 0;
    if (/^(Gancho|Agarre)_bajar/.test(clip)) return pico(c, .3, .5) + pico(c, .8, 1);
    if (/^Grua_girar/.test(clip)) return c < .5 ? suave(c / .4) : 1 - suave((c - .5) / .4);
    if (/^(Puente|Portico)_mover/.test(clip)) return 0;
    return Math.min(suave(p / .15), suave((1 - p) / .15));
  }
  /**
   * Mueve los edificios y va llenando los vagones. «datos» es lo que devuelve Trabajando(); «faenas», las de Estado.
   */
  function trabajar(datos, faenas, dt) {
    const con = new Set();
    for (let i = 0; i < datos.length; i += 2) {
      const x = maquinas.get(datos[i]), q = faenas.find(f => f.edificio === datos[i]), p = datos[i + 1]; con.add(datos[i]);
      if (!q) { if (x) { x.grados = p; girarPuente(x); sucio = true } continue }
      if (q.gente) { for (const id of q.vagones) { const v = flota.get(id); if (v?.cuerpos) { v.abre = Math.min(suave(p / .12), suave((1 - p) / .12)); puertas(v, v.abre, q.en, q.largo); abiertos.add(v) } } continue }
      const v = flota.get(q.vagon), n = Math.max(1, Math.min(6, v?.cuerpos?.reduce((s, c) => s + c.cargas.length, 0) || 3)); if (v && !q.repone) llenar(v, q.descarga ? 1 - p : p);
      if (!x) continue; sucio = true;
      for (const c of x.clips) for (const l of x.niveles) if (l) alPunto(l.claves[c], postura(c, p, n)); x.activa = true;
      if (x.manguera) x.manguera.visible = true;
      if (x.chorro) { x.chorro.visible = !q.descarga && p > .14 && p < .88; { const m = x.chorro.material; m.color.set(COLOR_CHORRO[q.mercancia] ?? '#888'); m.emissive.set(q.mercancia === 'arrabio' ? '#ff5a10' : '#000') } x.chorro.rotation.y += dt * 9 }
    }
    for (const v of abiertos) if (!faenas.some(q => q.gente && q.vagones.includes(v.id))) { puertas(v, 0, null); abiertos.delete(v) }
    for (const [i, x] of maquinas) {
      if (con.has(i)) continue;
      if (x.grados) { if (x.grados > 90) x.base = (x.base + 180) % 360; x.grados = 0; girarPuente(x); sucio = true }
      if (x.activa) { x.activa = false; for (const c of x.clips) for (const l of x.niveles) if (l) alPunto(l.claves[c], 0); if (x.manguera) x.manguera.visible = false; if (x.chorro) x.chorro.visible = false; sucio = true }
      if (x.nombre === 'Cochera') {      // se abre al acercarse un vehículo
        let cerca = false; for (const v of flota.values()) { const s = v.cuerpos?.[0]?.raiz.position; if (s && x.raiz.worldToLocal(V3.copy(s)) && Math.hypot(V3.z - 14, (V3.x - 2.25) * 2) < 48) { cerca = true; break } }
        const u = entre(x.puertas + (cerca ? dt : -dt) / 3, 0, 1); if (u !== x.puertas || x.nuevas !== true) { x.nuevas = true; x.puertas = u; for (const l of x.niveles) if (l) alPunto(l.claves.Puertas_abrir ?? [], suave(u)); sucio = true }
      }
    }
  }
  const abiertos = new Set();
  /**
   * Abre las puertas de un tren del todo (1) o en parte, por el lado en el que está el andén y solo en los coches que tiene delante: un AVE es más
   * largo que cualquiera. Sin andén, las de los dos lados se quedan como se diga.
   */
  function puertas(v, u, anden, largo) {
    for (const c of v.cuerpos ?? []) {
      if (!c.m) continue; if (anden) c.raiz.worldToLocal(V3.set(anden[0], 0, anden[1])); if (anden && Math.abs(V3.z) > largo / 2 + 5) continue; const lado = !anden ? null : V3.x < 0 ? 'der' : 'izq';
      for (const n of c.niveles) if (n) { n.puertas ??= Object.fromEntries(['izq', 'der'].map(l => [l, c.m.clips.filter(k => k.name.startsWith('Puertas_' + l)).flatMap(k => claves(c.m, n.o, new RegExp('^' + k.name + '$')))])); for (const l of lado ? [lado] : ['izq', 'der']) alPunto(n.puertas[l], u) }
    }
    sucio = true;
  }
  /** Cuánto lleva dentro un vagón, de 0 a 1. A granel sube el montón; los bultos aparecen de uno en uno. */
  function llenar(v, u) {
    if (v.lleno === u && v.llenado === v.cuerpos) return; v.lleno = u; if (!v.cuerpos) return; v.llenado = v.cuerpos; sucio = true;
    const total = v.cuerpos.reduce((s, c) => s + c.cargas.length, 0); let i = 0;
    for (const c of v.cuerpos) {
      for (const n of c.niveles) { const g = n?.monton; if (g) { g.n.visible = u > .01; g.n.scale.y = Math.max(.01, u); g.n.position.y = g.y + g.fondo * (1 - u) } }
      for (const g of c.cargas) g.visible = u >= 1 || ++i <= Math.floor(u * total + .02);
    }
  }

  // ---- terreno
  function manchas(colores, n, lado, semilla, grano) {
    const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'), a = azar(semilla); x.fillStyle = colores[0]; x.fillRect(0, 0, 512, 512);
    for (let i = 0; i < n; i++) { x.fillStyle = colores[1 + i % (colores.length - 1)]; const [px, py, s] = [a() * 512, a() * 512, grano * (.4 + a())]; for (const dx of [0, 512, -512]) for (const dy of [0, 512, -512]) if (px + dx > -60 && px + dx < 572 && py + dy > -60 && py + dy < 572) { x.beginPath(); x.ellipse(px + dx, py + dy, s, s * .8, 0, 0, 7); x.fill() } }
    const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(1 / lado, 1 / lado); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t;
  }
  const mHierba = clima.vestir(new T.MeshStandardMaterial({ map: manchas(['#7f8d4d', '#76854680', '#8a985560', '#6d7c4060', '#94a05e50'], 1500, 34, 'h', 15), roughness: 1, polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 4 }));
  const mPlaya = clima.vestir(new T.MeshStandardMaterial({ map: manchas(['#9d9179', '#8b7f69', '#aea28a', '#7d725e', '#b9ae97'], 9000, 9, 'p', 2.6), roughness: 1 }), 1);
  const rect = (x0, z0, x1, z1) => { const s = new T.Shape(); s.moveTo(x0, z0); s.lineTo(x1, z0); s.lineTo(x1, z1); s.lineTo(x0, z1); return s }, hueco = (x0, z0, x1, z1) => new T.Path([[x0, z0], [x0, z1], [x1, z1], [x1, z0]].map(p => new T.Vector2(...p)));
  // La playa de balasto no cubre todo el terreno, solo lo que rodea a vías y edificios. Es una máscara, a un píxel cada metro y medio.
  const lienzoPlaya = document.createElement('canvas'), mascara = new T.CanvasTexture(lienzoPlaya); mascara.flipY = false; mPlaya.alphaMap = mascara; mPlaya.transparent = true; mPlaya.depthWrite = false;
  let zona = null, arboles = [], copas, troncos, pinos = [], copasPino = null;
  const NADA = new T.Matrix4().makeScale(0, 0, 0);
  /** Pone la playa donde hay algo y quita los árboles que estorban. «vias» son trozos [x0, z0, x1, z1] y «huellas», rectángulos. «otras» y «altas», que son huellas y vías que van por encima del suelo, solo quitan árboles. */
  function despejar(vias, huellas, otras = [], altas = []) {
    const { x0, z0, x1, z1 } = zona, k = 1 / 1.5, w = Math.ceil((x1 - x0) * k), h = Math.ceil((z1 - z0) * k), c = lienzoPlaya.getContext('2d');
    if (lienzoPlaya.width !== w || lienzoPlaya.height !== h) { lienzoPlaya.width = w; lienzoPlaya.height = h; mascara.dispose() }
    c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = '#000'; c.fillRect(0, 0, w, h); c.setTransform(k, 0, 0, k, -x0 * k, -z0 * k); c.lineCap = 'round'; c.lineJoin = 'round';
    for (const [ancho, tono] of [[25, '#555'], [22, '#aaa'], [19, '#fff']]) {
      c.strokeStyle = c.fillStyle = tono; c.lineWidth = ancho; c.beginPath(); for (const [a, b, d, e] of vias) { c.moveTo(a, b); c.lineTo(d, e) } c.stroke();
      const m = (ancho - 13) / 2; for (const h of huellas) rellenar(c, h, m);
    }
    if (rio) { c.fillStyle = '#000'; c.fill(rio.franja(p => p.w + .4)) } mascara.needsUpdate = true;
    const todas = [...huellas, ...otras], porTodas = [...vias, ...altas], lejos = (x, z) => todas.every(h => !estaEn(h, x, z, 7)) && porTodas.every(([a, b, d, e]) => { const dx = d - a, dz = e - b, u = Math.max(0, Math.min(1, ((x - a) * dx + (z - b) * dz) / (dx * dx + dz * dz))); return Math.hypot(x - a - u * dx, z - b - u * dz) > 14 });
    arboles.forEach((o, i) => { const si = !o.nunca && (!o.dentro || lejos(o.x, o.z)); troncos.setMatrixAt(i, si ? o.tronco : NADA); o.copas.forEach((m, k) => copas.setMatrixAt(i * 6 + k, si ? m : NADA)) });
    if (copasPino) { pinos.forEach((o, i) => copasPino.setMatrixAt(i, lejos(o.x, o.z) ? o.m : NADA)); copasPino.instanceMatrix.needsUpdate = true }
    troncos.instanceMatrix.needsUpdate = copas.instanceMatrix.needsUpdate = true; sucio = true;
  }
  const mMar = new T.MeshStandardMaterial({ color: '#2c6072', roughness: .22, metalness: .1 }), mArena = clima.vestir(new T.MeshStandardMaterial({ color: '#cdb988', roughness: 1, side: T.DoubleSide }));
  const grano = manchas(['#e9e9e9', '#d2d2d2', '#ffffff', '#c4c4c4', '#dedede'], 2600, 11, 'g', 5), mSuelos = {};
  /** Un abeto de pocas caras, con su tronco. De ellos hay cientos. */
  const abeto = (() => { const p = []; const cono = (r, y0, y1, n) => { for (let i = 0; i < n; i++) { const a = i / n * 2 * Math.PI, b = (i + 1) / n * 2 * Math.PI; p.push(r * Math.sin(a), y0, r * Math.cos(a), r * Math.sin(b), y0, r * Math.cos(b), 0, y1, 0) } }; cono(.025, 0, .9, 4); cono(.23, .14, .62, 8); cono(.17, .4, .84, 8); cono(.1, .66, 1, 7); const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.computeVertexNormals(); return g })();
  // Lo que comparten todos los árboles y las lomas. Se hace una sola vez: rehacerlo con cada terreno dejaría lo anterior ocupando memoria de la gráfica.
  function geometriaDeCopa() {
    const g = new T.IcosahedronGeometry(1, 2), { position: p, normal } = g.attributes, v = new T.Vector3();
    for (let i = 0; i < p.count; i++) {
      const bulto = 1 + .16 * Math.sin(p.getX(i) * 9 + p.getY(i) * 7) * Math.cos(p.getZ(i) * 8);
      v.fromBufferAttribute(p, i).multiplyScalar(bulto);
      p.setXYZ(i, v.x, v.y, v.z);
      v.normalize();
      normal.setXYZ(i, v.x, v.y, v.z);
    }
    return g;
  }
  const gCopa = geometriaDeCopa(), gTronco = new T.CylinderGeometry(.16, .28, 1, 6);
  const hojas = manchas(['#8f9c70', '#5f6f42', '#c3cf9a', '#4c5a36', '#a9b880', '#738354'], 5200, .34, 'hojas', 7);
  const mCopa = clima.vestir(new T.MeshStandardMaterial({ map: hojas, bumpMap: hojas, bumpScale: 2, roughness: 1 }));
  const mTronco = new T.MeshStandardMaterial({ color: '#5b4a38', roughness: 1 });
  const mPino = clima.vestir(new T.MeshStandardMaterial({ roughness: 1, flatShading: false, side: T.DoubleSide }));
  const mLomas = clima.vestir(new T.MeshStandardMaterial({ color: '#7d8c56', roughness: 1 }));
  /** «mundo», si lo hay: cómo sube y baja el suelo, dónde está el mar (-1 arriba del plano, 1 abajo), los trozos de suelo [color, x0, z0, x1, z1, borde] y los árboles de sus bosques. */
  let relieve = null, montes = null, rio = null, cauce = null, mRio = null, tapaRio = null;
  const altura = (x, z) => relieve ? relieve.alto(x, z) : 0, mMonte = clima.vestir(new T.MeshStandardMaterial({ map: mHierba.map, vertexColors: true, roughness: 1 })), mPiedra = clima.vestir(new T.MeshStandardMaterial({ color: '#a59b89', map: grano, roughness: 1 })), mTecho = clima.vestir(new T.MeshStandardMaterial({ color: '#626b3c', roughness: 1 }));
  // Lo que lleva el modelo del río. El agua corre cuando hay algo moviéndose en la escena.
  const delRio = {}, texturaDeRio = n => { const t = textura(n + '_Color', true); return { map: t, normalMap: textura(n + '_Normal') } };
  const materialDeRio = n => delRio[n] ??= n === 'M_Suelo_Rio' ? mRio = new T.MeshStandardMaterial({ ...texturaDeRio('Suelo_Rio'), color: '#b9d3d3', roughness: .16, metalness: .1, vertexColors: true }) : clima.vestir(new T.MeshStandardMaterial({ ...texturaDeRio(n.slice(2)), roughness: 1, vertexColors: true }));
  /** El suelo se abre donde está el valle del río, y el río se pone debajo. */
  function correrRio(limites, mar) {
    cauce?.quitar(); cauce = null; tapaRio?.dispose(); tapaRio = rio ? mascaraDeRio(T, rio) : null; const mio = rio;
    for (const m of [mHierba, mArena]) { if (!m.alphaMap !== !tapaRio) m.needsUpdate = true; m.alphaMap = tapaRio; m.alphaTest = tapaRio ? .5 : 0 }
    if (rio) cargar('modelos/agua/rios/Rio').then(m => { if (!m || rio !== mio) return; cauce = levantarRio(T, rio, m, { suelo: { alto: delSuelo, inclinacion }, mar, material: materialDeRio, mLadera: mMonte, limites }); escena.add(cauce.grupo); sucio = true });
  }
  /** El terreno que sube, con lo que le abren las vías. «fuera» y «dentro» son los trozos a la luz y los que van en túnel. */
  function levantar(fuera, dentro) { montes?.quitar(); montes = null; if (relieve) { montes = levantarMontes(T, relieve, fuera, dentro, mMonte, mPiedra, mTecho, inclinacion); escena.add(montes.grupo) } sucio = true }
  function terreno(t, celda, fosos, mundo) {   // el puente giratorio necesita un agujero en el suelo
    for (const o of [...suelo.children]) { suelo.remove(o); if (o.isInstancedMesh) o.dispose(); else o.geometry.dispose() }      // los árboles comparten la geometría
    relieve = mundo?.relieve ?? null; rio = mundo?.rio ?? null; const cuestas = mundo?.cuestas ?? null; ponerSuelo(cuestas);
    const x0 = t.x_min * celda - 20, x1 = t.x_max * celda + 330, z0 = t.fila_min * FILA - 18, z1 = t.fila_max * FILA + 18, tender = (g, m, y) => { const o = new T.Mesh(g, m); o.rotation.x = Math.PI / 2; o.position.y = y; m.side = T.BackSide; o.receiveShadow = true; suelo.add(o) }, plano = (s, m, y) => tender(plegar(new T.ShapeGeometry(s, 40)), m, y);
    zona = { x0, z0, x1, z1 }; mascara.repeat.set(1 / (x1 - x0), 1 / (z1 - z0)); mascara.offset.set(-x0 / (x1 - x0), -z0 / (z1 - z0));
    const mar = mundo?.mar ?? 0, costa = mar > 0 ? t.fila_max * FILA + mundo.orilla : t.fila_min * FILA - (mundo?.orilla ?? 0);
    for (const [c, m, y] of [[[x0 - 9000, mar < 0 ? costa : z0 - 9000, x1 + 9000, mar > 0 ? costa : z1 + 9000], mHierba, -.72], [[x0, z0, x1, z1], mPlaya, -.71]])
      if (cuestas) for (const g of losas(...c, fosos)) tender(g, m, y); else { const s = rect(...c); for (const [x, z, R] of fosos) { const c = new T.Path(); c.absarc(x, z, R, 0, Math.PI * 2, true); s.holes.push(c) } plano(s, m, y) }
    for (const [color, a, b, d, e, borde] of mundo?.suelos ?? []) { const encima = color === '#6e6f70' || color === '#a58f68', s = new T.Shape(borde.map(p => new T.Vector2(...p))); for (const [x, z, R] of fosos) if (x > a + R && x < d - R && z > b + R && z < e - R) { const c = new T.Path(); c.absarc(x, z, R, 0, Math.PI * 2, true); s.holes.push(c) } plano(s, mSuelos[color] ??= clima.vestir(new T.MeshStandardMaterial({ color, map: grano, roughness: 1, polygonOffset: true, polygonOffsetFactor: encima ? .5 : 1, polygonOffsetUnits: encima ? 1 : 2 })), encima ? -.713 : -.716) }   // el asfalto y la tierra van encima de los demás suelos
    if (mar) {
      const [m0, m1] = mundo.muelle ?? [x0, x0], agua = (a, b, dentro) => plano(rect(a, mar > 0 ? costa - dentro : costa - 9000, b, mar > 0 ? costa + 9000 : costa + dentro), mMar, -3.2);
      if (rio) { agua(x0 - 9000, m0, 0); if (m1 > m0) agua(m0, m1, 40); agua(m1, x1 + 9000, 0) } else agua(x0 - 9000, x1 + 9000, 40);      // con río, empieza donde él acaba
      for (const [a, b] of [[x0 - 9000, m0], [m1, x1 + 9000]]) { const g = new T.PlaneGeometry(b - a, 20), q = g.attributes.position; for (let i = 0; i < 4; i++) q.setXYZ(i, i % 2 ? b : a, i < 2 ? -.7 : -4.2, costa + mar * (i < 2 ? -1 : 19)); g.computeVertexNormals(); for (let i = 0; i < 4; i++) g.attributes.uv.setXY(i, q.getX(i), q.getZ(i)); const o = new T.Mesh(g, mArena); o.receiveShadow = true; suelo.add(o) }
    }
    correrRio(zona, mar ? { lado: mar, costa } : null);
    const enMundo = (x, z) => mundo && (rio?.dentro(x, z, 5) || (mar > 0 && z > costa - 6) || (mar < 0 && z < costa + 6) || mundo.suelos.some(([, a, b, d, e]) => x > a - 4 && x < d + 4 && z > b - 4 && z < e + 4));
    const a = azar('arboles'), n = Math.round((tactil ? 200 : 520) * (mundo ? Math.min(1.5, Math.max(1, (x1 - x0) * (z1 - z0) / 4e6)) : 1)), col = new T.Color();
    copas = new T.InstancedMesh(gCopa, mCopa, n * 6); troncos = new T.InstancedMesh(gTronco, mTronco, n);
    // La mayoría están dentro del terreno, en bosquecillos, y se quitan donde se construye.
    const sotos = Array.from({ length: 26 }, () => [x0 + 30 + a() * (x1 - x0 - 60), z0 + a() * (z1 - z0)]); arboles = [];
    for (let i = 0; i < n; i++) {
      const dentro = i % 5 < 3, arriba = a() < .62, soto = sotos[Math.floor(a() * sotos.length)], lejos = 34 * Math.sqrt(a()), vuelta = a() * 7;
      const x = dentro ? soto[0] + lejos * 1.5 * Math.cos(vuelta) : x0 - 150 + a() * (x1 - x0 + 300), z = dentro ? soto[1] + lejos * .8 * Math.sin(vuelta) : arriba ? z0 - 14 - a() ** 1.6 * 170 : z1 + 20 + a() ** 1.4 * 200, H = 5 + a() * 6, b = -.8 + altura(x, z);
      const o = { x, z, dentro, nunca: enMundo(x, z), tronco: new T.Matrix4().compose(P.set(x, b + H * .3, z), Q.identity(), S.set(1.3, H * .6, 1.3)), copas: [] }; arboles.push(o);
      const tono = ['#a6c27a', '#8fae68', '#b7c98a', '#86a35f'][Math.floor(a() * 4)]; for (let k = 0; k < 6; k++) { const s = H * (k ? .17 + a() * .1 : .3), v = k * 2.1 + a(), l = k ? H * .2 : 0; o.copas.push(new T.Matrix4().compose(P.set(x + Math.cos(v) * l, b + H * (k ? .5 + a() * .36 : .66), z + Math.sin(v) * l), Q.setFromAxisAngle(Y, a() * 6), S.set(s, s * .88, s))); copas.setColorAt(i * 6 + k, col.set(tono).multiplyScalar(.85 + a() * .3)) }
    }
    copas.castShadow = troncos.castShadow = true; copas.frustumCulled = troncos.frustumCulled = false; suelo.add(copas, troncos);
    pinos = []; copasPino = null;
    if (mundo?.bosque.length) {
      const l = mundo.bosque.filter((_, i) => !tactil || i % 2 === 0); copasPino = new T.InstancedMesh(abeto, mPino, l.length); copasPino.castShadow = true; copasPino.frustumCulled = false; suelo.add(copasPino);
      l.forEach(([x, z], i) => { const H = 9 + a() * 9; pinos.push({ x, z, m: new T.Matrix4().compose(P.set(x, -.85 + altura(x, z), z), Q.setFromAxisAngle(Y, a() * 6), S.set(H * (.9 + a() * .3), H, H * (.9 + a() * .3))) }); copasPino.setColorAt(i, col.set(['#4f6b3a', '#5a7540', '#456034'][i % 3]).multiplyScalar(.85 + a() * .3)) });
    }
    // Lomas al fondo, para que el terreno no acabe en una raya.
    const g = new T.PlaneGeometry(5200, 500, 90, 6), q = g.attributes.position; for (let i = 0; i < q.count; i++) { const x = q.getX(i), v = (q.getY(i) + 250) / 500; q.setXYZ(i, x, Math.sin(v * Math.PI) * (24 + 12 * Math.sin(x / 310 + 1) + 7 * Math.sin(x / 127)), -v * 500) } g.computeVertexNormals();
    const lomas = new T.Mesh(g, mLomas); lomas.position.set((x0 + x1) / 2, -6, z0 - 620); if (mar >= 0) suelo.add(lomas); sucio = true;
  }

  // ---- trenes
  const flota = new Map(); let orden = [];
  const mira = new T.Vector3(1, 0, 0), eje = new T.Vector3();
  function preparar(e, m, k) {   // una copia de un nivel, con sus bogies y sus ejes a mano
    const o = e.clone(true), f = { o, bogies: [], ejes: [], carga: null, mezclador: null }; o.visible = false;
    o.updateMatrixWorld(true);
    o.traverse(n => {
      const s = n.name.replace(/_LOD\d$/, ''); let x;
      if ((x = /^Bogie_(\d)$/.exec(s))) f.bogies[x[1] - 1] = { n, p: n.position.clone(), q: n.quaternion.clone() };
      else if (/^Eje_\d+$/.test(s) && k < 2) f.ejes.push({ n, q: n.quaternion.clone(), s: eje.copy(mira).applyQuaternion(n.parent.getWorldQuaternion(Q)).x < 0 ? -1 : 1 });
      else if (s === 'Carga') { f.carga = n; let fondo = Infinity; n.traverse(x => { if (x.isMesh) { x.geometry.computeBoundingBox(); fondo = Math.min(fondo, V3.copy(x.geometry.boundingBox.min).applyMatrix4(x.matrixWorld).y - n.getWorldPosition(eje).y) } }); if (fondo < Infinity) f.monton = { n, y: n.position.y, fondo } }
    });
    if (k === 0 && m.clips.some(c => c.name === 'Ruedas_avance') && o.getObjectByName('Acople_izq') || k === 0 && m.clips.some(c => c.name === 'Ruedas_libres_avance')) {   // con bielas: lo mueve la animación
      f.mezclador = new T.AnimationMixer(o); f.ruedas = ['Ruedas_avance', 'Ruedas_libres_avance'].map(n => { const c = m.clips.find(c => c.name === n); if (!c) return null; const a = f.mezclador.clipAction(c); a.play(); a.paused = true; return a }); f.ejes = [];
    }
    return f;
  }
  // Los materiales de los modelos, con otro color. Los comparten todos los que van del mismo: así no hay que liberarlos al irse cada vehículo.
  const tenidos = new Map();
  function tenido(material, color, liso = false) {
    const clave = [material.uuid, color, liso].join();
    if (tenidos.has(clave)) return tenidos.get(clave);
    const m = material.clone();
    m.color.set(color);
    if (liso) m.map = null;
    tenidos.set(clave, m);
    return m;
  }
  async function vestir(v, figura) {
    const modelos = await Promise.all([...figura.cuerpos.map(c => cargar(c.modelo)), ...(v.cerrado ? [] : figura.cargas.map(c => cargar(c.modelo)))]); if (v.fuera) return; const a = azar(v.id);
    v.cuerpos = figura.cuerpos.map((c, i) => {
      const m = modelos[i], raiz = new T.Group(); v.grupo.add(raiz); if (!m) return { raiz, niveles: [], cargas: [], radio: 1, vueltas: 0 };
      const niveles = m.niveles.map((e, k) => { if (!e) return null; const f = preparar(e, m, k); raiz.add(f.o); return f });
      return { m, raiz, niveles, cargas: [], radio: c.radio, libre: c.libre ?? c.radio, metros: 0, alto: m.caja.max.y, bogies: [], antes: null };
    });
    if (!v.cerrado) figura.cargas.forEach((q, i) => {
      const m = modelos[figura.cuerpos.length + i], c = v.cuerpos[q.cuerpo]; if (!m) return; const nodo = c.niveles.find(n => n?.carga)?.carga, g = new T.Group(); g.position.set(0, (nodo ? nodo.position.y : 1.2) + q.altura, q.avance); if (q.girada) g.rotation.y = Math.PI;
      const color = ['#b5231f', '#e9e7df', '#2d5f9e', '#25282a', '#9aa1a5', '#3d6b4a', '#d8cfae'][Math.floor(a() * 7)];
      g.niveles = m.niveles.map(e => { if (!e) return null; const o = e.clone(true); o.traverse(x => { if (x.isMesh && /M_Pintura/.test(x.material.name)) x.material = tenido(x.material, color) }); o.visible = false; g.add(o); return o }); c.raiz.add(g); c.cargas.push(g);
    });
    // Tolvas y vagones abiertos llevan la mercancía en el modelo: la que se puede confundir cambia de color.
    const tinte = { abono: '#d9d4c3', chatarra: '#8a5a44' }[v.mercancia]; if (tinte) for (const c of v.cuerpos) for (const n of c.niveles) n?.carga?.traverse(x => { if (x.isMesh) x.material = tenido(x.material, tinte, v.mercancia === 'abono') });
    v.figura = figura; const u = v.lleno ?? 1; v.lleno = null; llenar(v, u);
    if (v.postura) aplicar(v, ...v.postura, 0); sucio = true;
  }
  /** Que haya un modelo por cada vehículo. «figuras» se pide solo si falta alguno. */
  function poblar(vehiculos, figuras, conservar = []) {
    orden = vehiculos.map(v => v.id); let f = null; const clave = v => v.ficha + '|' + v.mercancia + '|' + (v.cargas ?? []).join(), vivos = new Set([...orden, ...conservar]);
    for (const [id, v] of flota) { const n = vehiculos.find(x => x.id === id); if (!vivos.has(id) || (n && v.clave !== clave(n))) { v.fuera = true; trenes.remove(v.grupo); flota.delete(id); sucio = true } }
    for (const v of vehiculos) if (!flota.has(v.id)) { f ??= figuras(); const n = { id: v.id, clave: clave(v), mercancia: v.mercancia, cerrado: v.tipo === 'cerrado' || v.tipo === 'furgon' || v.ficha === 'renfe_jj5', grupo: new T.Group(), cuerpos: null, postura: null }; trenes.add(n.grupo); flota.set(v.id, n); n.lleno = v.vacio ? 0 : 1; n.listo = vestir(n, f[v.id]) }
    for (const v of vehiculos) if (!v.loco && !(v.vacio && v.mercancia)) { const n = flota.get(v.id); if (n) llenar(n, v.vacio ? 0 : 1) }
  }
  function aplicar(v, d, i) {
    v.postura = [d, i]; let n = d[i++];
    for (let k = 0; k < n; k++) {
      const c = v.cuerpos?.[k], x = d[i], z = -d[i + 1], g = Math.PI - d[i + 2] * RAD, nb = d[i + 5];
      if (c) {
        if (c.antes) { const a = (x - c.antes[0]) * Math.sin(g) + (z - c.antes[1]) * Math.cos(g); if (Math.abs(a) < 30) c.metros += a } c.antes = [x, z];
        c.raiz.position.set(x, d[i + 3], z); c.raiz.rotation.set(-Math.atan(d[i + 4]), g, 0, 'YXZ'); c.bogies = d.slice(i + 6, i + 6 + nb * 3); c.pendiente = true; sucio = true;
      }
      i += 6 + nb * 3;
    }
    return i;
  }
  /** Lo que devuelve Posturas(): a cada vehículo, su sitio. «ids» es a quién se refiere cada número. */
  function mover(d, ids = orden) { for (let i = 0; i < d.length;) { const v = flota.get(ids[d[i]]), fin = saltar(d, i + 1); if (v) aplicar(v, Array.from(d.slice(i + 1, fin)), 0); i = fin } }
  const saltar = (d, i) => { let n = d[i++]; while (n--) i += 6 + d[i + 5] * 3; return i };
  function articular(c, f, k) {
    f.bogies.forEach((b, i) => { const [de, av, gi] = [c.bogies[i * 3], c.bogies[i * 3 + 1], c.bogies[i * 3 + 2]]; if (de === undefined) return; b.n.position.set(-de, b.p.y, av); b.n.quaternion.copy(Q.setFromAxisAngle(Y, -gi * RAD)).multiply(b.q) });
    for (const e of f.ejes) e.n.quaternion.copy(e.q).multiply(Q.setFromAxisAngle(mira, e.s * c.metros / c.radio % (2 * Math.PI)));
    if (f.mezclador) { [c.radio, c.libre].forEach((R, i) => { const a = f.ruedas[i]; if (a) { const u = c.metros / (2 * Math.PI * R); const q = a.getClip(), t0 = Math.min(...q.tracks.map(x => x.times[0])); a.time = t0 + (u - Math.floor(u)) * (q.duration - t0) } }); f.mezclador.update(0); f.bogies.forEach((b, i) => { const de = c.bogies[i * 3]; if (de === undefined) return; b.n.position.set(-de, b.p.y, c.bogies[i * 3 + 1]); b.n.quaternion.copy(Q.setFromAxisAngle(Y, -c.bogies[i * 3 + 2] * RAD)).multiply(b.q) }) }
  }

  // ---- la marca amarilla de hacia dónde lleva cada desvío, pegada al suelo
  const mMarca = new T.MeshBasicMaterial({ color: '#ffd21f', transparent: true, opacity: .85, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 }); let marcas = null;
  function guias(lineas) {
    if (marcas) { escena.remove(marcas); marcas.geometry.dispose() } const v = [];
    for (const l of lineas) for (let i = 1; i < l.length; i++) { const [a, b] = [l[i - 1], l[i]], d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / d * .22, nz = (b[0] - a[0]) / d * .22, y = .03; v.push(a[0] + nx, y, a[1] + nz, b[0] + nx, y, b[1] + nz, a[0] - nx, y, a[1] - nz, a[0] - nx, y, a[1] - nz, b[0] + nx, y, b[1] + nz, b[0] - nx, y, b[1] - nz) }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(v, 3)); mMarca.side = T.DoubleSide; marcas = new T.Mesh(g, mMarca); marcas.frustumCulled = false; escena.add(marcas); sucio = true;
  }

  // ---- el edificio que se está a punto de poner
  let sombra = null, sombraDe = '';
  const mBien = new T.MeshBasicMaterial({ color: '#2fbf62', transparent: true, opacity: .5, depthWrite: false }), mMal = new T.MeshBasicMaterial({ color: '#d11f1c', transparent: true, opacity: .5, depthWrite: false });
  async function fantasma(ruta, x, z, rumbo, bien) {
    sucio = true; if (!ruta) { if (sombra) escena.remove(sombra); sombra = null; sombraDe = ''; return }
    if (sombraDe !== ruta) { sombraDe = ruta; if (sombra) escena.remove(sombra); sombra = null; const m = await cargar(ruta); if (sombraDe !== ruta || !m) return; sombra = m.niveles.findLast(e => e).clone(true); sombra.traverse(o => { o.castShadow = o.receiveShadow = false }); escena.add(sombra) }
    if (sombra) { sombra.position.set(x, .02, z); sombra.rotation.y = Math.PI - rumbo * RAD; sombra.traverse(o => { if (o.isMesh) o.material = bien ? mBien : mMal }); sucio = true }
  }

  // ---- cámara
  const cam = { x: 0, z: 8, d: 95, giro: 0, alto: .5, y: 0 }; let fija = null;   // giro 0 mira al norte del plano; «alto» es el ángulo sobre el horizonte, e «y», lo que está por encima del suelo lo que se mira
  const rayo = new T.Raycaster(), N2 = new T.Vector2(), V3 = new T.Vector3(), tope = 2500;
  let subida = 0;
  // La cámara no se mete en un monte, y sube lo que haga falta para ver por encima del que quede en medio. Lo que va por un túnel no se ve desde
  // fuera. «piso» es la altura del suelo donde se mira.
  function salvarMontes(piso) {
    const p = camara.position, alto = p.y, en = (x, z) => altura(x, z) + delSuelo(x, z); let y = alto; if (altura(cam.x, cam.z) < 9) for (let k = .1; k < 1; k += .05) { const x = cam.x + (p.x - cam.x) * k, z = cam.z + (p.z - cam.z) * k; if (altura(x, z) > 0) y = Math.max(y, piso + 3 + (en(x, z) - piso - 2.5) / k) }
    y = Math.min(y, alto + cam.d * 1.6) - alto; subida += (y - subida) * .12; if (Math.abs(y - subida) < .05) subida = y; p.y = Math.max(alto + subida, en(p.x, p.z) + 5);
  }
  function situar() {
    const fov = fija?.mira ? 58 : 38; if (camara.fov !== fov) camara.fov = fov;
    if (fija?.mira) {      // la vista sube y baja con la cuesta, como la cabina
      const { giro, baja, cuesta: suya = 0 } = fija.mira, s = Math.sin(giro), c = -Math.cos(giro), cuesta = (delSuelo(fija.x + s * 8, fija.z + c * 8) - delSuelo(fija.x - s * 8, fija.z - c * 8)) / 16 + suya, h = Math.cos(baja);
      camara.position.set(fija.x, fija.y + delSuelo(fija.x, fija.z), fija.z); V3.copy(camara.position).add(P.set(s * h, cuesta * h - Math.sin(baja), c * h));
    } else if (fija) { camara.position.set(fija.x, fija.y + delSuelo(fija.x, fija.z), fija.z); subido(V3.set(fija.x + Math.sin(fija.giro) * 30, fija.y - 3.2 + (fija.cuesta ?? 0) * 30, fija.z - Math.cos(fija.giro) * 30)) }
    else {
      cam.d = entre(cam.d, 14, 1600); cam.alto = entre(cam.alto, .06, 1.54); cam.giro = entre(cam.giro, -1.35, 1.35); const h = Math.cos(cam.alto) * cam.d, piso = delSuelo(cam.x, cam.z) + cam.y, p = camara.position;
      p.set(cam.x - Math.sin(cam.giro) * h, piso + Math.max(1.2, 1.2 + Math.sin(cam.alto) * cam.d), cam.z + Math.cos(cam.giro) * h); if (relieve) salvarMontes(piso); p.y = Math.max(p.y, delSuelo(p.x, p.z) + 1.2); V3.set(cam.x, piso + 1.2, cam.z);
    }
    camara.near = fija?.mira ? .08 : fija ? .3 : entre(cam.d * .02, .3, 6); camara.lookAt(V3); camara.updateProjectionMatrix(); camara.updateMatrixWorld(true); camara.matrixWorldInverse.copy(camara.matrixWorld).invert();
  }

  // ---- dentro de la locomotora
  let puesto = null;   // la cabina en la que se está
  const EXTERIOR = /^(Caja|Detalles|Cristales)(_LOD\d)?$/;
  function verPorFuera(c, si) { for (const n of c?.niveles ?? []) n?.o.traverse(o => { if (EXTERIOR.test(o.name)) o.visible = si }); sucio = true }
  function salirDeCabina() { if (!puesto) return; if (puesto.grupo) puesto.grupo.visible = false; verPorFuera(puesto.c, true); puesto = null; clima.enCabina(null) }
  function traerCabina(v, c, ruta) {
    c.cabina = { listo: false }; cargar(ruta).then(m => {
      if (!m || v.fuera) return; const g = new T.Group(), o = m.niveles[0].clone(true); g.add(o); g.visible = false; c.raiz.add(g); g.updateMatrixWorld(true);
      const mezclador = new T.AnimationMixer(o), acciones = Object.fromEntries(m.clips.map(c => { const a = mezclador.clipAction(c); a.play(); a.paused = true; return [c.name, a] }));
      let luna = null; o.traverse(x => { if (x.isMesh && x.material.name === 'M_Parabrisas') { luna = x; x.castShadow = false } if (x.isMesh && x.material.transparent) x.castShadow = false });
      Object.assign(c.cabina, { listo: true, grupo: g, mezclador, acciones, ojo: o.getObjectByName('Ojo_Maquinista').position.clone(), luna });
    });
  }
  /**
   * Los ojos del maquinista. Mira hacia donde va la locomotora, que lo dicen los mandos. Con dos cabinas se cambia
   * de una a otra; con una sola, si va hacia atrás, se asoma por la ventanilla. En una unidad, la otra cabina está en su último
   * coche, que ya va mirando hacia atrás; y en una locomotora de dos secciones, en la segunda. Falso mientras no esté lista.
   */
  function cabina(id, mirada, mandos, kmh, dt) {
    const v = flota.get(id), cola = mandos[2] <= 0 && v?.figura?.cola, c = v?.cuerpos?.[cola ? v.cuerpos.length - 1 : 0]; if (!c || !v.figura?.cabina) { salirDeCabina(); return false }
    if (!c.cabina) traerCabina(v, c, cola || v.figura.cabina); const k = c.cabina; if (!k.listo) { salirDeCabina(); return false }
    const g = c.raiz.rotation.y, sube = -Math.tan(c.raiz.rotation.x), delante = cola || mandos[2] > 0, dos = v.figura.cabinas > 1, asomado = !dos && !delante;
    if (puesto?.c !== c || puesto.asomado !== asomado) { salirDeCabina(); puesto = { c, grupo: k.grupo, asomado }; k.grupo.visible = !asomado; verPorFuera(c, asomado) }
    k.grupo.rotation.y = dos && !delante ? Math.PI : 0; c.raiz.updateMatrixWorld(true);
    const p = V3.copy(k.ojo); if (asomado) { p.x = Math.sign(p.x || 1) * 1.78; p.y -= .15; c.raiz.localToWorld(p) } else k.grupo.localToWorld(p);
    fija = { x: p.x, y: p.y, z: p.z, giro: Math.PI - g + (delante ? 0 : Math.PI), mira: { giro: Math.PI - g + (delante ? 0 : Math.PI) + mirada.giro, baja: (asomado ? .08 : .17) + mirada.baja, cuesta: sube * (delante ? 1 : -1) * Math.cos(mirada.giro) } };
    const [regulador, freno, sentido] = mandos, pon = (n, u) => { const a = k.acciones[n + '_mover']; if (!a) return; const q = a.getClip(), t0 = Math.min(...q.tracks.map(x => x.times[0])), t = t0 + entre(u, 0, 1) * (q.duration - t0) * .9999; a.time = mezcla(a.time, t, 1 - Math.exp(-dt * 7)) };
    pon('Mando_Traccion', regulador); pon('Regulador', regulador); pon('Mando_Freno', freno); pon('Freno_Loco', freno); pon('Aguja_Freno', freno); pon('Inversor', (cola || (dos && !delante) ? -sentido : sentido) > 0 ? 1 : 0); pon('Aguja_Velocidad', kmh / (v.figura.velocimetro || 120)); pon('Aguja_Caldera', .8);
    const l = k.acciones.Limpia_barrer; if (l) { if (clima.limpia) l.time = (l.time + dt) % l.getClip().duration; else if (l.time > .05) l.time = (l.time + dt) % l.getClip().duration < l.time ? 0 : l.time + dt }
    k.mezclador.update(0); clima.enCabina(asomado ? null : k.luna); sucio = true; return true;
  }

  const ancho = () => lienzo.clientWidth, alto = () => lienzo.clientHeight;
  const apuntar = (px, py) => { rayo.setFromCamera(N2.set(px / ancho() * 2 - 1, 1 - py / alto() * 2), camara); return rayo.ray };
  /** El punto del suelo que hay bajo un punto de la pantalla. */
  const aSuelo = (px, py) => {
    const { origin: o, direction: d } = apuntar(px, py), sobre = m => o.y + d.y * m - delSuelo(o.x + d.x * m, o.z + d.z * m); let a = 0, b = 2; while (b < tope && sobre(b) > 0) { a = b; b += Math.max(2, b * .03) } if (b >= tope) return [o.x + d.x * 1500, o.z + d.z * 1500];
    for (let i = 0; i < 24; i++) { const m = (a + b) / 2; if (sobre(m) > 0) a = m; else b = m } return [o.x + d.x * b, o.z + d.z * b];
  };
  /** Dónde se ve un punto del terreno; null si queda detrás. */
  const aPantalla = (x, z, y = 0) => { subido(V3.set(x, y, z)).applyMatrix4(camara.matrixWorldInverse); if (V3.z > -.3) return null; const l = -V3.z; V3.applyMatrix4(camara.projectionMatrix); return [(V3.x + 1) / 2 * ancho(), (1 - V3.y) / 2 * alto(), l] };
  /** Si algo que mira hacia atrás de un rumbo se está viendo por detrás. */
  const porDetras = (x, z, rumbo) => { const a = rumbo * RAD; V3.copy(camara.position); return ((V3.x - x) * Math.sin(a) - (V3.z - z) * Math.cos(a)) / Math.hypot(V3.x - x, V3.z - z) > -.12 };
  const edificioEn = (px, py) => { const ray = apuntar(px, py); let m = -1, dm = 1e9; for (const e of edificios) { const p = ray.intersectBox(e.caja, V3), d = p ? p.distanceTo(camara.position) : 1e9; if (d < dm) { dm = d; m = e.i } } return m };

  const cono = new T.Frustum(), bola = new T.Sphere(), prev = new T.Matrix4(); let caras = 0;
  function pintar(t, dt) {
    const w = ancho(), h = alto(), px = r.getDrawingBufferSize(N2); if (!w || !h) return;
    if (Math.abs(px.x - Math.floor(w * nitidez)) > 1 || Math.abs(px.y - Math.floor(h * nitidez)) > 1) { r.setPixelRatio(nitidez); r.setSize(w, h, false); camara.aspect = w / h; sucio = true }
    situar(); if (!prev.equals(camara.matrixWorld)) { prev.copy(camara.matrixWorld); sucio = reagrupar = true }
    for (const k in desvios) { const d = desvios[k]; if (d.u !== d.meta) { d.u = d.meta > d.u ? Math.min(1, d.u + dt / .8) : Math.max(0, d.u - dt / .8); moverAgujas(d); sucio = true } }
    const piso = delSuelo(camara.position.x, camara.position.z); if (montes) clima.bajoTecho(!!fija && montes.dentro(camara.position.x, camara.position.y - piso, camara.position.z)); else clima.bajoTecho(false);
    if (clima.pasar(dt, camara, fija, piso)) sucio = true;
    if (!sucio) return; sucio = false; if (cauce && mRio) { mRio.map.offset.x = mRio.normalMap.offset.x = (mRio.map.offset.x - dt * .2) % 1 }
    cono.setFromProjectionMatrix(M.multiplyMatrices(camara.projectionMatrix, camara.matrixWorldInverse)); const ojo = camara.position, lejos = p => subido(V3.copy(p)).distanceTo(ojo), corte = [38 * CERCA, 150 * CERCA];
    const elegir = (l, d, k = 1) => { let n = d < corte[0] * k ? 0 : d < corte[1] * k ? 1 : 2; while (n < 2 && !l[n]) n++; while (n > 0 && !l[n]) n--; return n };
    if (reagrupar) {
      reagrupar = false;
      for (const l of [...lotes, ...personas]) {
        const esVia = l.alto < .5, R = l.m.caja.getBoundingSphere(bola).radius + 1, grande = esVia ? 1 : Math.max(1, R / 6); for (const n of l.niveles) if (n) n.n = 0;
        for (const p of l.piezas) { bola.center.copy(p.centro); bola.radius = R; if ((esVia || l.gente) && !seVe(cono, bola) || (l.gente && p.centro.distanceTo(ojo) > 480)) continue; const n = l.niveles[elegir(l.niveles, p.centro.distanceTo(ojo), grande)]; for (const im of n.mallas) im.setMatrixAt(n.n, M.multiplyMatrices(p.mt, im.userData.propia)); n.n++ }
        for (const n of l.niveles) for (const im of n?.mallas ?? []) { im.count = n.n; im.visible = n.n > 0; im.instanceMatrix.needsUpdate = true }
      }
      for (const x of maquinas.values()) { const n = elegir(x.niveles, lejos(x.raiz.position) - 8, 1.6); x.niveles.forEach((l, i) => l && (l.o.visible = i === n)) }
      for (const k in desvios) for (const p of desvios[k].partes) { const n = elegir(p.niveles, lejos(p.raiz.position) - 12, 1); p.niveles.forEach((x, i) => x && (x.o.visible = i === n)) }
    }
    for (const v of flota.values()) for (const c of v.cuerpos ?? []) {
      const d = lejos(c.raiz.position) - 6, n = elegir(c.niveles, d, .9), f = c.niveles[n], cambia = c.nivel !== n;
      if (cambia) { c.niveles.forEach((x, i) => x && (x.o.visible = i === n)); for (const g of c.cargas) { const m = elegir(g.niveles, d, .6); g.niveles.forEach((x, i) => x && (x.visible = i === m)) } c.nivel = n }
      if (f && (c.pendiente || cambia)) { articular(c, f, n); c.pendiente = false }
    }
    // La sombra sigue a lo que se mira: cuanto más lejos, más abarca y menos fina es.
    const R = fija ? 90 : entre(cam.d * .8, 45, 260), cx = fija ? fija.x + Math.sin(fija.giro) * 60 : cam.x, cz = fija ? fija.z - Math.cos(fija.giro) * 60 : cam.z, paso = 2 * R / sol.shadow.mapSize.x * 8, S3 = sol.shadow.camera;
    sol.target.position.set(...[cx, delSuelo(cx, cz), cz].map(v => Math.round(v / paso) * paso)); sol.position.copy(sol.target.position).addScaledVector(DIR_SOL, 260); S3.left = S3.bottom = -R; S3.right = S3.top = R; S3.near = 60; S3.far = 480; S3.updateProjectionMatrix();
    luces.medir(h, nitidez, camara.fov); r.render(escena, camara); caras = r.info.render.triangles;
    // Si el equipo no da para tanto, menos nitidez; y si le sobra, más.
    const ms = t - ultimo; ultimo = t; if (ms < 200) { if (ms > 30) { if (++lentos > 40 && nitidez > .8) { nitidez = Math.max(.8, nitidez * .8); lentos = 0 } } else if (lentos > 0) lentos-- }
  }
  function limpiar() { for (const v of flota.values()) { v.fuera = true; trenes.remove(v.grupo) } flota.clear(); sucio = true }
  function cerrar() { limpiar(); r.dispose(); r.forceContextLoss(); lienzo.replaceWith(lienzo.cloneNode()) }
  return {
    cerrar,
    /** Dónde está el primer modelo de un vehículo. */ sitio: id => flota.get(id)?.cuerpos?.[0]?.raiz.position, cam, montar, senales, gente, terreno, levantar, despejar, poblar, mover, agujas, guias, fantasma, trabajar, cabina, salirDeCabina, clima, pintar, situar, aSuelo, aPantalla, porDetras, edificioEn, limpiar, cargar,
    fijar: f => { salirDeCabina(); fija = f }, get fija() { return fija }, ensuciar: () => { sucio = reagrupar = true }, alCargar: f => alCargar = f,
    esperar: () => Promise.all([...pedidos.values(), ...[...flota.values()].map(v => v.listo)]), get datos() { return { caras, llamadas: r.info.render.calls, geometrias: r.info.memory.geometries, texturas: r.info.memory.textures, nitidez, pendientes, fallidas } },
  };
}
