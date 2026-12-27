import { dotnet } from './motor/dotnet.js';
import { dibujarVehiculo, COLOR } from './dibujo.js';
import { sonar, motor, silencio, ambiente } from './sonido.js';
import { leerRelieve, leerCuestas, pintarCuestas, pintarMontes, arbolesDeMonte } from './relieve.js';
import { leerRio, pintarRio } from './rios.js';
import { colorDe } from './senales.js';
import { CUANTAS, mallaDe, giroDe, girado, aMetros, masCerca, medio, esquinas, estaEn, encimaDe, alGiro, rellenar } from './malla.js';

const $ = i => document.getElementById(i);
const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const leer = (k, d) => { try { return JSON.parse(localStorage.getItem('trenes.' + k)) ?? d } catch { return d } };
const escribir = (k, v) => { try { localStorage.setItem('trenes.' + k, JSON.stringify(v)) } catch { } };

// ---- forma de las vías. Sale de las reglas, en metros: x hacia la derecha e y hacia abajo en el plano.
let GENTE = {}, vias, tramos, CELDA, PASO, GEO, RAYAS, TUNELES, PUENTES, ALTAS, RELIEVE = null, CUESTAS = null, RIO = null, DESVIOS, TOPERAS, NOMBRES, T, PL;   // RAYAS: lo que va a la luz, y al final la línea general. TUNELES: lo que va bajo un monte. PUENTES: lo que va sobre el río. ALTAS: lo que se levanta del suelo para pasar por encima de otras vías. T: el terreno donde se puede construir, en metros. PL: la parte con algo, que es lo que enseña el plano pequeño
const porNombre = (a, b) => (a.id[0] !== 'v') - (b.id[0] !== 'v') || a.id.localeCompare(b.id, 'es', { numeric: true });
const enMetros = (x, f) => aMetros(x, f, CELDA, PASO), cerca = (k, x, y) => masCerca(k, x, y, CELDA, PASO);
/** Los dos puntos en los que empieza y acaba una pieza, por su nombre. */
const nodosDe = p => { const n = p.id.replace(/^c/, '').split('_').map(Number); return p.id[0] === 'c' ? [[n[0], n[1]], [n[4], n[5]]] : [[n[0], n[1]], [n[0] + (n[2] ? 3 : 1), n[1] + n[2]]] };
/** Los trozos rectos de una línea que viene como [x0, y0, x1, y1…]. */
const trozos = l => { const r = []; for (let i = 0; i + 3 < l.length; i += 2) r.push(l.slice(i, i + 4)); return r };
function trazar() {
  vias = JSON.parse(J.Vias()); tramos = vias.tramos; CELDA = vias.celda; PASO = vias.fila;
  const t = vias.terreno; T = { x0: t.x_min * CELDA, x1: t.x_max * CELDA, y0: t.fila_min * PASO, y1: t.fila_max * PASO };
  { const k = JSON.stringify([t, vias.mundo, vias.bocas]); if (k !== paisajeDe) { paisajeDe = k; MX = vias.llegada ? 500 : 160; RELIEVE = leerRelieve(J.Relieve(false), CELDA); CUESTAS = leerCuestas(J.Cuestas(false), CELDA); RIO = leerRio(J.Rio(false)); BOSQUE = [...plantar(vias.mundo), ...arbolesDeMonte(RELIEVE)].filter(p => !RIO?.dentro(...p, 6)); hacerSuelo(); if (rapidez > vias.recta) rapidez = 30; pintaVel() } }
  GEO = {};
  for (const v of tramos) {   // las esquinas, y a cuántos metros del principio está cada una
    const pts = [v.piezas[0].linea.slice(0, 2)], d = [0]; let s = 0, antes = null;
    for (const [a, b, x, y] of v.piezas.flatMap(p => trozos(p.linea))) { const l = Math.hypot(x - a, y - b), r = Math.atan2(y - b, x - a); s += l; if (antes !== null && Math.abs(r - antes) < 1e-4) { pts.pop(); d.pop() } pts.push([x, y]); d.push(s); antes = r }
    GEO[v.id] = { pts, d, l: v.largo }; const [x, y] = pts[pts.length - 1]; v.salida = Math.abs(x - vias.salida.x * CELDA) < 1 && Math.abs(y - vias.salida.fila * PASO) < 1;
  }
  { const x = vias.salida.x * CELDA, y = vias.salida.fila * PASO, l = T.x1 - x + 9000; TUNELES = []; RAYAS = []; PUENTES = tramos.flatMap(v => v.puentes.map(([a, b]) => parte(GEO[v.id], a, b, v)));
    for (const v of tramos) {      // cada vía, partida por las bocas de sus túneles
      const g = GEO[v.id]; let s = 0; for (const [a, b] of v.tuneles) { if (a > s + .01) RAYAS.push(parte(g, s, a, v)); { const o = parte(g, a, b, v); if (v.fuera) o.corto = o.bocaA ? parte(g, a, Math.min(b, a + 60), v) : parte(g, Math.max(a, b - 60), b, v); TUNELES.push(o) } s = b } if (s < g.l - .01) RAYAS.push(parte(g, s, g.l, v));
    }
    if (!vias.llegada) RAYAS.push({ pts: [[x, y], [x + l, y]], d: [0, l], l }) }   // en las partidas de antes, con la línea general, que sigue más allá de la salida
  ALTAS = tramos.filter(v => v.altos).sort((a, b) => a.nivel - b.nivel).flatMap(v => [...levantada(v, .6, VIADUCTO).map(g => [g, false]), ...levantada(v, VIADUCTO).map(g => [g, true])].map(([[a, b], alta]) => ({ ...parte(GEO[v.id], a, b, v), alta, s: a })));
  DESVIOS = {};
  for (const n of vias.desvios) DESVIOS[n.id] = { x: enMetros(n.x, n.fila)[0], y: enMetros(n.x, n.fila)[1], g: giroDe(mallaDe(n.x)), recta: n.recta, desviada: n.desviada };
  for (const n of vias.desvios) {   // la marca va en el hueco más grande que haya junto al desvío
    const D = DESVIOS[n.id], cerca = [n.tronco, n.recta, n.desviada].flatMap(([id, e]) => [0, 5, 10, 15, 20].map(m => punto(GEO[id], e === 'A' ? m : GEO[id].l - m)));
    const hueco = p => Math.min(...cerca.map(q => Math.hypot(p[0] - q[0], p[1] - q[1])), ...Object.values(DESVIOS).filter(o => o.marca).map(o => Math.hypot(p[0] - o.marca[0], p[1] - o.marca[1])));
    D.marca = [[-3, 2.2], [3, 2.2], [-3, -2.2], [3, -2.2]].map(p => girado(D.g, ...p)).map(([a, b]) => [D.x + a, D.y + b]).sort((a, b) => hueco(b) - hueco(a))[0];
  }
  TOPERAS = vias.toperas.map(t => { const g = giroDe(mallaDe(t.x)), [x, y] = girado(-g, ...enMetros(t.x, t.fila)); return [x + (t.derecha ? 1 : -1), y, g] });
  NOMBRES = tramos.filter(v => v.nombre).map(v => { const g = GEO[v.id]; if (v.curva) { const [x, y] = punto(g, g.l / 2); return [v.nombre, x, x, y, v] } const gi = giroDe(mallaDe(nodosDe(v.piezas[0])[0][0])), l = g.pts.map(p => girado(-gi, ...p)); let m = null; for (let i = 1; i < l.length; i++) if (Math.abs(l[i][1] - l[i - 1][1]) < 1e-3 && (!m || l[i][0] - l[i - 1][0] > m[1] - m[0])) m = [l[i - 1][0], l[i][0], l[i][1]]; if (v.fuera) { m[0] = Math.max(m[0], T.x0); m[1] = Math.min(m[1], T.x1) } return [v.id === vias.linea && !v.fuera ? 'Línea, salida' : v.nombre, ...m, v, gi] });
  $('vias').innerHTML = tramos.filter(v => v.nombre && !v.fuera && v.nombre !== 'Cabecera').sort(porNombre).map(v => `<button data-v="${v.id}">${esc(v.nombre.replace(/^Vía /, ''))}</button>`).join('');
  const xs = Object.values(GEO).flatMap(g => g.pts.map(p => p[0])), ys = Object.values(GEO).flatMap(g => g.pts.map(p => p[1])); for (const o of vias.objetos) for (const h of o.huella) for (const [x, y] of esquinas(h)) { xs.push(x); ys.push(y) }
  PL = { x0: Math.max(T.x0, Math.min(...xs) - 40), x1: Math.min(T.x1, Math.max(...xs) + 40), y0: Math.max(T.y0, Math.min(...ys) - 25), y1: Math.min(T.y1, Math.max(...ys) + 25) }; if (vias.mundo) PL = { ...T }; medidas();
  GENTE = JSON.parse(J.Personas()); quienes = ''; hacerVias(); if (en3d) vias3d();
}
/** El trozo de una vía entre dos distancias. «bocaA» y «bocaB» dicen si en ese extremo entra o sale de un túnel. */
const parte = (g, a, b, via) => { const pts = [], d = []; if (a <= 0 && b >= g.l) return { ...g, via }; const pon = s => { pts.push(punto(g, s)); d.push(s - a) }; pon(a); g.d.forEach((s, i) => { if (s > a + .01 && s < b - .01) { pts.push(g.pts[i]); d.push(s - a) } }); pon(b); return { pts, d, l: b - a, via, bocaA: a > .01, bocaB: b < g.l - .01 } };
/** Desde esta altura una vía va por un viaducto, y no por un terraplén. */
const VIADUCTO = 3.2;
/** Lo que se levanta del suelo una vía a esos metros. */
const altoEn = (v, s) => { if (!v?.altos) return 0; const n = v.altos.length - 1, p = Math.max(0, Math.min(1, s / v.largo)) * n, i = Math.min(n - 1, Math.floor(p)); return v.altos[i] + (v.altos[i + 1] - v.altos[i]) * (p - i) };
/** De qué metro a qué metro se levanta una vía más de «menos» y no más de «mas». */
const levantada = (v, menos, mas = 1e9) => { const r = []; let a = null; if (v.altos) for (let s = 0; s <= v.largo + 2; s += 2) { const h = s <= v.largo ? altoEn(v, s) : -1, si = h > menos && h <= mas; if (si) a ??= s; else if (a !== null) { r.push([Math.max(0, a - 1), Math.min(v.largo, s - 1)]); a = null } } return r };
/** Lo que va por el suelo de lo que hay a la luz, y lo que no, a trozos rectos. */
function porElSuelo() {
  const suelo = [], altas = []; for (const g of RAYAS.slice(0, -1)) { if (!g.via.altos) { suelo.push(...trozos(g.pts.flat())); continue } const e = GEO[g.via.id]; let s = 0; for (const [a, b] of levantada(g.via, .6)) { suelo.push(...trozos(parte(e, s, a, g.via).pts.flat())); altas.push(...trozos(parte(e, a, b, g.via).pts.flat())); s = b } suelo.push(...trozos(parte(e, s, e.l, g.via).pts.flat())) }
  return [suelo, altas];
}
const punto = (g, s) => { s = Math.max(0, Math.min(g.l, s)); let i = 1; while (i < g.d.length - 1 && s > g.d[i]) i++; const u = (s - g.d[i - 1]) / (g.d[i] - g.d[i - 1]), a = g.pts[i - 1], b = g.pts[i]; return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u] };

// ---- estado
let J, E, pos = [], libre = -1, vel = 0, cuesta = 0, listo = false;
let hacia = 0, rumbo = 0, sentido = 1, rapidez = 30, op = { gastan: false, ayuda: true, ritmo: 4, sonido: true, marcas: true, tiempo: 'despejado', ...leer('opciones', {}) };
let E3 = null, en3d = false;   // la vista en 3D, si está abierta: ver escena.js
let cam = { x: 0, y: 5, z: 4 }, seguir = true, ido = null, inicioPedido = null, tAviso = 0, cursor = null;
const ctx = $('vista').getContext('2d'), mtx = $('mapa').getContext('2d');

const aviso = (t, mal) => { $('aviso').textContent = t; $('aviso').className = 'si' + (mal ? ' mal' : ''); clearTimeout(tAviso); tAviso = setTimeout(() => $('aviso').className = '', 2500 + t.length * 45) };
const guardar = () => escribir('partida', J.Guardar());
const loco = () => E.vehiculos.find(v => v.id === E.conducida);
const clase = (m, s) => COLOR[s] ?? COLOR[m] ?? '#888';
const ORDEN = { Libre: 'En cualquier orden', PorGrupos: 'Los de cada mercancía, seguidos', Exacto: 'En este orden, desde la locomotora' };

const CUALES = p => p.viajeros ? ['coche', 'coches'] : ['vagón', 'vagones'];
function refrescar() {
  E = JSON.parse(J.Estado()); E.viaje = E.viajes.find(v => v.loco === E.conducida); for (const q of E.faenas) if (q.gente) { const a = vias.objetos[q.edificio].anden; q.en = medio(a); q.largo = Math.abs(a[2] - a[0]) } for (const v of E.viajes) if (v.estacion) v.trabaja = E.faenas.some(q => q.solo === v.loco); pintaVel(); colocar(J.Avanzar(0)); if (en3d) trenes3d();
  const p = E.pedido, nuevos = E.esperan.length;
  if (!obra) $('pedido').innerHTML = `<h1>Tren ${p.viajeros ? 'de viajeros ' : p.grande ? 'grande ' : ''}para ${esc(p.destino)}</h1><p>${p.unidad ? `La ${esc(p.nombre_unidad)}, con viajeros` : p.viajeros ? ORDEN[p.orden].replace('mercancía', 'clase') : ORDEN[p.orden]}.${p.grande ? ` Unos ${p.grande.largo} m de vagones y hasta ${p.grande.masa.toLocaleString('es', { useGrouping: 'always' })} t: puede que necesite dos locomotoras. ${p.grande.donde ? `Cabe entero en una vía: «${esc(p.grande.donde)}».` : 'Fórmalo por partes en la vía de salida.'}` : ''}${E.sobran ? ` ${E.sobran === 1 ? `Sobra 1 ${CUALES(p)[0]}` : `Sobran ${E.sobran} ${CUALES(p)[1]}`} en el tren que estás formando.` : ''}</p><div class="lineas">${p.lineas.map((l, i) => `<span class="${l.hay === l.cantidad ? 'ok' : ''}"><i style="background:${clase(l.mercancia, l.subtipo)}">${i + 1}</i>${l.cantidad} ${esc(l.nombre)}${l.hay ? ` (hay ${l.hay})` : porCargar(l) ? ` (por cargar: ${porCargar(l)})` : ''}</span>`).join('')}</div>${loQueToca(p).map(t => `<p class="toca">${esc(t)}</p>`).join('')}`;
  $('zonas').hidden = !E.zonas.length;
  $('trenes').textContent = nuevos ? `Trenes esperando: ${nuevos}` : 'Traer un tren'; $('trenes').classList.toggle('p', p.lineas.some(l => l.playa < l.cantidad) || !!laPedida());
  $('marcador').innerHTML = `<b>★ ${E.estrellas}</b>Nivel ${E.nivel}, tren ${E.cumplidos + 1}`;
  $('loco').disabled = E.vehiculos.filter(v => v.loco).length < 2 && !E.guardadas.length;
  pintarFaena();
}
const pueblo = () => E.zonas.find(z => z.pueblo), personas = n => n === 1 ? '1 persona' : n + ' personas';
/** La unidad que se ha pedido, si todavía espera fuera. */
const laPedida = () => E.pedido.unidad && E.esperan.find(t => t.ficha === E.pedido.unidad);
/** Lo que falta por hacer con el pedido, si no se ve en los vagones: adónde ir a cargar o a por la gente. */
function loQueToca(p) {
  if (p.unidad) { const t = laPedida(); return [t ? `Espera fuera: es el tren ${t.numero}. Mándala a la estación del pueblo y, cuando suba la gente, que se vaya.` : 'Mándala a la estación del pueblo y, cuando suba la gente, dale la salida.'] }
  const r = []; if (p.con_gente) r.push('Antes de irse tiene que parar en una estación a recoger gente.');
  for (const c of new Map(p.lineas.filter(l => l.cargan && porCargar(l)).map(l => [l.mercancia, l])).values()) r.push(`${mayus(nombreDe(c.mercancia))}: se carga en «${lista(c.cargan.zonas)}»${c.cargan.puesto ? '' : `. Falta poner allí un edificio para cargarlo: ${lista(c.cargan.con).toLowerCase()}`}.`);
  return r;
}
/** Cuántos vagones de una línea del pedido hay que cargar aquí, porque no han venido cargados. */
const porCargar = l => Math.min(l.vacios, Math.max(0, l.cantidad - l.playa - l.llenos));
const corto = n => n.replace(/^Renfe (serie )?|, serie.*|,.*$| \(serie.*$/g, '');   // «Renfe serie 319», «319»
let faenaPintada = '';
/** Lo que se puede hacer con el tren donde está parado: cargar, vaciar, girar o guardar la locomotora; y lo que se está haciendo. */
function pintarFaena() {
  if (mira && !E.vehiculos.some(v => v.id === mira)) mira = null;
  const f = []; for (const q of E.faenas) if (!q.solo) f.push(`<div class="hace"><span>${q.repone ? `Echando ${esc(lista(q.repone))} a la ${esc(corto(q.nombre))}` : q.gente ? 'Sube y baja la gente' : `${q.descarga ? 'Descargando' : 'Cargando'} ${esc(q.nombre)}`}</span><i><u data-f="${q.edificio}"></u></i></div>`);
  if (E.gira) f.push('<div class="hace"><span>Girando el puente</span></div>');
  if (!obra) {
    if (E.sin_llegada || E.sin_salida) f.push(`<div class="falta"><span>${E.sin_llegada && E.sin_salida ? 'Los túneles de llegada y de salida no están unidos a la playa' : `El túnel de ${E.sin_llegada ? 'llegada' : 'salida'} no está unido a la playa`}</span><button class="p" data-h="unir">Tender su vía</button></div>`);
    const vagones = [...new Set((E.ofertas ?? []).map(o => o.edificio + '|' + o.vagon))];
    for (const k of vagones) {
      const suyas = E.ofertas.filter(o => o.edificio + '|' + o.vagon === k).sort((a, b) => b.hace_falta - a.hace_falta), o = suyas[0];
      f.push(`<div><span>${esc(o.donde)}: ${o.lleva === 'vacío' ? 'vagón vacío' : 'vagón con ' + esc(o.lleva)}</span>${suyas.map(o => `<button class="${o.hace_falta ? 'p' : ''}" data-v="${o.vagon}" data-m="${o.mercancia ?? ''}" data-s="${o.subtipo ?? ''}">${o.mercancia ? 'Cargar ' + esc(o.nombre) : 'Vaciar'}</button>`).join('')}</div>`);
    }
    if (op.gastan) for (const q of E.repostar ?? []) f.push(`<div><span>${esc(corto(q.nombre))}: aquí hay ${esc(lista(q.que))}</span><button class="${q.que.some(k => E.sitios[q.loco].depositos[k] < .5) ? 'p' : ''}" data-h="repostar" data-l="${q.loco}">Repostar</button></div>`);
    if (E.en_anden && vel < .01) {
      const { nombre, bajan, suben, otra } = E.en_anden, que = [bajan && `bajan ${bajan}`, suben && `suben ${suben}`].filter(Boolean).join(' y ');
      f.push(`<div><span>Andén de «${esc(nombre)}»: ${que || (otra ? 'no espera nadie' : 'para que suba gente hace falta otra estación a la que ir')}</span>${que ? '<button class="p" data-h="subir">Abrir las puertas</button>' : ''}</div>`);
    }
    if (E.en_puente && !E.gira && !E.viaje && vel < .01) f.push('<div><span>Puente giratorio</span><button class="p" data-h="girar">Dar media vuelta</button></div>');
    if (E.en_cochera && !E.viaje && vel < .01) f.push('<div><span>Cochera</span><button class="p" data-h="guardar">Guardar la locomotora</button></div>');
    for (const v of E.viajes) {
      if (v.se_va) { f.push(`<div class="va${v.espera ? ' espera' : ''}"><span>${esc(corto(v.nombre))} se va por su túnel${v.espera ? `<small>${esc(v.espera.replace(/Renfe (serie )?/g, ''))}</small>` : ''}</span><button data-h="mirar" data-l="${v.loco}">Ver</button></div>`); continue }
      const r = v.recorrido && recorridoDe(v.loco), suya = E.faenas.find(q => q.solo === v.loco), que = v.estacion ? 'está' : v.luego === 'Vaciar' ? 'vacía' : v.luego === 'Repostar' ? 'reposta' : 'carga', dentro = E.sitios[v.loco]?.viajeros, luego = r && r.paradas[(r.indice + 1) % r.paradas.length];
      const dice = [dentro && !v.espera && !v.aparte ? `Lleva ${dentro} viajeros` : '', v.para ? '' : v.espera ? v.espera.replace(/Renfe (serie )?/g, '') : v.aparte ? `Se aparta a «${v.aparte}» para dejar pasar a otra` : v.trabaja ? v.de_cuantos > 1 ? `Vagón ${Math.max(1, v.hechos)} de ${v.de_cuantos}` : '' : r ? `Vuelta ${r.vueltas + 1}. Después, ${minus(enParada(luego))}` : ''].filter(Boolean).join('. ');
      f.push(`<div class="va${v.espera ? ' espera' : ''}"><span>${esc(corto(v.nombre))} ${v.para ? 'está frenando' : `${v.trabaja ? que + ' en' : 'va a'} ${v.estacion && !/^Estación/.test(v.via) ? 'la estación de ' : ''}«${esc(v.via)}»`}${dice ? `<small>${esc(dice)}</small>` : ''}</span>${suya ? `<i><u data-f="${suya.edificio}"></u></i>` : ''}${v.loco === E.conducida ? '' : `<button data-h="ver" data-l="${v.loco}">Ver</button>`}${v.para ? '' : `<button data-h="parar" data-l="${v.loco}">Parar</button>`}</div>`);
    }
    // Los recorridos que se han parado, por qué, y seguir por donde iban.
    for (const r of E.recorridos) if (!r.marcha && !viajeDe(r.loco)) f.push(`<div class="va${r.parado ? ' espera' : ''}"><span>${esc(corto(r.nombre))} tiene parado su recorrido<small>${esc(r.parado?.replace(/Renfe (serie )?/g, '') ?? `${r.vueltas ? `Lleva ${veces(r.vueltas)}. ` : ''}Le toca ${minus(enParada(r.paradas[r.indice]))}`)}</small></span><button data-h="seguir" data-l="${r.loco}">Continuar</button><button data-h="olvidar" data-l="${r.loco}">Quitar</button></div>`);
  }
  const h = f.join(''); if (h !== faenaPintada) { faenaPintada = h; $('faena').innerHTML = h; $('aviso').style.setProperty('--alto', $('faena').offsetHeight + 'px') }
}
$('faena').onclick = e => {
  const d = e.target.closest('button')?.dataset; if (!d || !listo) return; if (d.h === 'ver') return conducir(d.l); if (d.h === 'mirar') return acompanar(d.l); if (d.h === 'unir') return unirTunel();
  if (d.h === 'parar') { const v = E.viajes.find(v => v.loco === d.l); J.Cancelar(d.l); refrescar(); guardar(); return aviso(v.recorrido ? `La ${v.nombre} deja su recorrido. Con «Continuar», sigue por donde iba.` : d.l === E.conducida ? 'Viaje cancelado. Ahora la llevas tú.' : `La ${v.nombre} ya no va a «${v.via}».`) }
  if (d.h === 'olvidar') { J.OlvidarRecorrido(d.l); refrescar(); return guardar() }
  mover(0);
  if (d.h === 'seguir') { const mal = J.SeguirRecorrido(d.l); refrescar(); guardar(); sonar(mal ? 'mal' : 'silbato'); return mal && aviso(mal + '.', true) }
  const mal = d.h === 'subir' ? J.Subir() : d.h === 'girar' ? J.Girar() : d.h === 'guardar' ? J.GuardarLocomotora() : d.h === 'repostar' ? J.Repostar(d.l) : J.CargarVagon(d.v, d.m, d.s);
  if (mal) { sonar('mal'); aviso(mal + '.', true) } else { sonar(d.h ? 'aguja' : 'enganche'); if (d.h === 'guardar') aviso('Locomotora guardada. Para sacarla, pulsa «Cambiar de locomotora».') }
  refrescar(); guardar();
};
function sacar(id) { const mal = J.SacarLocomotora(id); cerrar(); refrescar(); guardar(); if (mal) return aviso(mal + '.', true); seguir = true; $('seguir').ariaPressed = 'true'; llevas() }
/** Dice qué locomotora se lleva ahora. */
function llevas() { aviso(E.viaje?.trabaja ? `La ${loco().nombre} va sola y está en «${E.viaje.via}». Si pulsas ◀ o ▶, la llevas tú.` : E.viaje ? `La ${loco().nombre} va sola a «${E.viaje.via}». Si pulsas ◀ o ▶, la llevas tú.` : `Llevas la ${loco().nombre}.`) }

// ---- órdenes
function mover(h) {
  if (!listo || obra || !$('dialogo').hidden) h = 0;
  if (h) cursor = null;
  if (h && !hacia) { seguir = true; $('seguir').ariaPressed = 'true' }
  if (h && E?.viaje) { E.viajes = E.viajes.filter(v => v !== E.viaje); E.viaje = null; pintarFaena(); pintaVel() }
  hacia = h; J?.Marcha(h, rapidez, op.ayuda);
  $('izq').classList.toggle('on', h < 0); $('der').classList.toggle('on', h > 0);
}
function aguja(id) { const mal = J.Aguja(id); if (mal) aviso(mal + '.', true); else sonar('aguja'); refrescar(); guardar() }
function ruta(v) {
  if (E.viaje) return aviso('Este tren va solo y se pone él las agujas. Para llevarlo tú, pulsa «Parar».', true);
  const r = JSON.parse(J.Ruta(v)), via = tramos.find(t => t.id === v).nombre; refrescar(); guardar();
  if (!r.hay) return aviso(`Desde aquí no se puede llegar a «${via}».`, true);
  if (r.hacia) sonar('aguja');
  const lado = r.hacia < 0 ? 'izquierda' : 'derecha';
  if (r.reservada) aviso(`Por alguna de esas agujas va a pasar la ${r.reservada}. Espera a que pase y vuelve a pulsar.`, true);
  else if (r.ocupadas.length) aviso('Alguna aguja tiene un vehículo encima. Apártalo y vuelve a probar.', true);
  else if (!r.hacia) aviso('Ya estás ahí.');
  else if (r.vuelta) aviso(`Hay que ir y volver. Sal hacia la ${lado} hasta dejar atrás la última aguja y pulsa otra vez el mismo botón.`);
  else aviso(`Agujas puestas. Sal hacia la ${lado}.`);
}
// ---- mandar un tren a una vía
let orden = null;   // { loco, via, luego, merc, repite, paradas }, y «entra» con el número del tren si todavía espera fuera
const LUEGO = { Viajeros: 'Parar', Parar: 'Parar', Enganchar: 'Enganchar', Soltar: 'Soltar los vagones', Cargar: 'Cargar', Vaciar: 'Vaciar', Repostar: 'Repostar' }, estacion = id => E.estaciones.find(e => e.id === id);
/** El jugador está moviendo su tren. Los que van solos no cuentan. */
const aMano = () => hacia || (vel > 0 && !E.viaje);
const recorridoDe = id => E.recorridos.find(r => r.loco === id), viajeDe = id => E.viajes.find(v => v.loco === id), nombreVia = id => tramos.find(t => t.id === id)?.nombre;
/** «Cargar carbón en «Mina»». */
const enParada = p => p.estacion ? `Parar en la estación de «${estacion(p.estacion)?.nombre ?? p.nombre}»` : `${p.luego === 'Enganchar' ? 'Enganchar vagones' : LUEGO[p.luego]}${p.carga ? ' ' + p.carga.toLowerCase() : ''} en «${nombreVia(p.via) ?? p.nombre}»`;
const minus = t => t[0].toLowerCase() + t.slice(1), mayus = t => t[0].toUpperCase() + t.slice(1), veces = n => n === 1 ? '1 vuelta' : n + ' vueltas';
function mandar() {
  if (aMano()) return aviso('Primero para el tren.', true);
  ordenar(E.conducida); pintarOrden();
}
/** Empieza una orden para una locomotora. Si ya tenía un recorrido, se puede cambiar. */
function ordenar(id) { const r = recorridoDe(id); orden = { loco: id, via: null, estacion: null, luego: 'Parar', merc: '', va: corren() ? vias.recta : rapidez, repite: r ? '1' : '', paradas: r ? r.paradas.map(p => ({ ...p })) : [], sale: esLaPedida(E.vehiculos.find(v => v.id === id).ficha) } }
/** Si es la unidad del pedido, lo normal es que se vaya en cuanto suba la gente. */
const esLaPedida = ficha => vias.llegada && ficha === E.pedido.unidad ? '1' : '';
/** Una orden para un tren que espera: entra y va derecho a donde se diga. */
function ordenarEntrada(n) {
  const t = E.esperan.find(t => t.numero === n), cual = estacionDe(t); orden = { entra: n, loco: '#' + n, via: null, estacion: cual, luego: 'Parar', merc: '', va: corren() ? vias.recta : rapidez, repite: '', paradas: [], sale: esLaPedida(t.ficha) }; pintarOrden();
}
/** La única estación a la que puede ir un tren de viajeros, ya elegida. */
const estacionDe = t => { const l = t.plazas ? E.estaciones.filter(e => e.sirve) : []; return l.length === 1 ? l[0].id : null };
/** Lo que se sabe del tren de la orden, esté ya dentro o esperando. */
function sitioDe(id) {
  if (id[0] !== '#') return E.sitios[id]; const t = E.esperan.find(t => '#' + t.numero === id), coches = t.coches || t.viajeros ? t.vagones.length : 0;
  return { plazas: t.plazas, coches, vagones: t.vagones.length - coches, corre: t.corre, depositos: t.depositos };
}
/** En un mundo, en las rectas largas se corre más. */
const corren = () => vias.recta > vias.velocidad;
function pintarOrden() {
  const vagones = n => n ? n === 1 ? '1 vagón' : n + ' vagones' : '', locos = E.vehiculos.filter(v => v.loco), boton = (k, v, si, t, p) => `<button data-o="${k}" data-x="${v}" aria-pressed="${si}">${esc(t)}${p ? `<small>${esc(p)}</small>` : ''}</button>`;
  const el = sitioDe(orden.loco), cabe = el.plazas, sinCoches = cabe && !el.coches, paran = E.estaciones.filter(e => e.sirve);
  const va = id => { const v = viajeDe(id); return v && (v.recorrido ? 'repite su recorrido' : `va a «${v.via}»`) }, hace = v => v.carga.length ? 'carga ' + v.carga.join(', ').toLowerCase() : v.vacia.length ? 'vacía ' + v.vacia.join(', ').toLowerCase() : op.gastan && v.repone.length ? 'hay ' + lista(v.repone) : '';
  // Si antes engancha otros vagones, vale cualquier cosa que se pueda cargar allí; si no, solo lo que cabe en los que lleva.
  const en = orden.via ? JSON.parse(J.EnVia(orden.via, orden.repite && orden.paradas.some(p => p.luego === 'Enganchar') ? '' : orden.loco)) : { carga: [], vacia: [], repone: [] }, hay = { Cargar: en.carga.length, Vaciar: en.vacia.length, Repostar: op.gastan ? en.repone.length : 0 };
  if (hay[orden.luego] === 0) orden.luego = 'Parar'; const que = orden.luego === 'Cargar' && en.carga.length > 1 ? en.carga : []; if (!que.some(q => q.mercancia + '|' + (q.subtipo ?? '') === orden.merc)) orden.merc = '';
  const cuantas = orden.paradas.length;
  abrir((orden.entra ? `<h2>Dar entrada al tren ${orden.entra}</h2><p>Sale del túnel y va derecho a donde le digas, sin pararse antes.</p>` : `<h2>Mandar un tren</h2><p>Qué tren</p><div class="fila orden">${locos.map(v => { const s = E.sitios[v.id]; return boton('loco', v.id, orden.loco === v.id, v.nombre, [s.plazas ? `de viajeros, ${s.plazas} plazas` : s.vagones ? 'con ' + vagones(s.vagones) : 'sola', va(v.id) ?? (s.via && 'en ' + s.via)].filter(Boolean).join(', ')) }).join('')}</div>
  <p>Cuántas veces</p><div class="fila orden">${boton('repite', '', !orden.repite, 'Una vez', cabe ? 'va a un sitio y ya está' : 'va a una vía y ya está')}${boton('repite', '1', !!orden.repite, 'Que lo repita', 'varias paradas, una y otra vez')}</div>`) + `
  ${orden.repite ? `<p>Su recorrido</p>${cuantas ? `<ol class="paradas">${orden.paradas.map((p, i) => `<li><span>${esc(enParada(p))}</span><button data-q="${i}" aria-label="Quitar la parada ${i + 1}">Quitar</button></li>`).join('')}</ol>` : `<p class="nota">Todavía no tiene paradas. ${cabe ? 'Toca las estaciones en las que para.' : 'Elige una vía, qué hace al llegar, y añádela.'}</p>`}` : ''}
  ${!cabe ? '' : `<p>${orden.repite ? 'En qué estaciones para. Toca cada una, por orden' : 'A qué estación'}</p>` + (paran.length ? `<div class="fila orden">${paran.map(e => boton('estacion', e.id, orden.estacion === e.id, e.nombre, `${e.esperan ? `esperan ${e.esperan}` : 'no espera nadie'}${e.nombre_via ? `, en ${e.nombre_via}` : ''}`)).join('')}</div>` : '<p class="nota">No hay ninguna a la que ir. En «Construir», en «Edificios», pon una al lado de una vía.</p>')}
  <p>${orden.repite ? cabe ? 'O a una vía' : cuantas ? 'Otra parada: a qué vía' : 'Primera parada: a qué vía' : cabe ? 'O a qué vía' : 'A qué vía'}</p><div class="fila orden">${tramos.filter(v => v.nombre && !v.fuera).sort(porNombre).map(v => boton('via', v.id, orden.via === v.id, v.nombre, [vagones(E.ocupadas[v.id]), hace(v)].filter(Boolean).join(', '))).join('')}</div>
  ${orden.estacion ? '<p class="nota">Al llegar abre las puertas: bajan los que van allí y suben los que esperan.</p>' : ''}${orden.estacion && !orden.repite && vias.llegada ? `<p>Y luego</p><div class="fila orden">${boton('sale', '', !orden.sale, 'Que se quede')}${boton('sale', '1', !!orden.sale, 'Que se vaya', 'por el túnel de salida')}</div>` : ''}<div ${orden.estacion ? 'hidden' : ''}><p>Al llegar</p><div class="fila orden">${Object.entries(LUEGO).filter(([k]) => k !== 'Viajeros' && hay[k] !== 0 && !(sinCoches && (k === 'Enganchar' || k === 'Soltar'))).map(([k, t]) => boton('luego', k, orden.luego === k, k === 'Soltar' && cabe ? 'Soltar los coches' : t)).join('')}</div></div>
  ${que.length ? `<p>Qué carga</p><div class="fila orden">${boton('merc', '', !orden.merc, orden.repite ? 'Lo que luego pueda vaciar' : 'Lo que quepa')}${que.map(q => { const k = q.mercancia + '|' + (q.subtipo ?? ''); return boton('merc', k, orden.merc === k, q.nombre) }).join('')}</div>` : ''}
  ${corren() ? `<p>A qué velocidad</p><div class="fila orden">${[30, ...el.corre > vias.velocidad ? [vias.velocidad] : []].map(v => boton('va', v, +orden.va === v, v + ' km/h')).join('')}${boton('va', vias.recta, +orden.va === vias.recta, 'Lo que pueda', `hasta ${el.corre} km/h${el.corre > vias.velocidad ? ' en las rectas largas' : ''}`)}</div>` : ''}
  <p id="porque" class="porque" role="status"></p><div class="fila">${orden.repite ? `<button class="${cuantas < 2 ? 'p' : ''}" data-a="parada" ${orden.via ? '' : 'disabled'}>Añadir parada</button><button class="${cuantas < 2 ? '' : 'p'}" data-a="recorrido" ${cuantas < 2 ? 'disabled' : ''}>Que empiece</button>` : `<button class="p" data-a="enviar" ${orden.via || orden.estacion ? '' : 'disabled'}>Que vaya</button><button id="espere" data-a="esperar" hidden>Que espere a que se pueda</button>`}<button data-c>Volver</button></div>`);
}
/** Lo que se toca al dar una orden. En un recorrido, tocar una estación ya la añade: allí no hay nada más que elegir. */
function elige(que, x) {
  if (que === 'estacion' && orden.repite) { orden.paradas.push({ estacion: x, luego: 'Viajeros' }); orden.via = null; return sonar('aguja') }
  orden[que] = x; if (que === 'estacion') orden.via = null; if (que === 'via') { orden.estacion = null; proponer() } if (que === 'repite') orden.estacion = null;
}
/** Lo más probable en la vía elegida: cargar si se puede, y vaciar si ya viene de cargar o si allí solo se vacía. */
function proponer() {
  const v = tramos.find(t => t.id === orden.via), dep = sitioDe(orden.loco).depositos, reposta = op.gastan && v.repone.some(k => dep[k] < .98);
  if (!orden.repite) { if (orden.luego === 'Repostar' || !v.carga.length && v.repone.some(k => dep[k] < .5)) orden.luego = reposta ? 'Repostar' : 'Parar'; return } const antes = orden.paradas.findLast(p => p.luego === 'Cargar' || p.luego === 'Vaciar')?.luego;
  orden.luego = v.vacia.length && (antes === 'Cargar' || !v.carga.length) ? 'Vaciar' : v.carga.length ? 'Cargar' : op.gastan && v.repone.some(k => k in dep) ? 'Repostar' : 'Parar';
}
function noPuede(mal) { const puede = mal[0] === '?'; sonar('mal'); $('porque').textContent = mal.slice(puede) + '.'; if ($('espere')) $('espere').hidden = !puede; $('porque').scrollIntoView({ block: 'nearest' }) }
function enMarcha(como) { cerrar(); refrescar(); guardar(); sonar('silbato'); if (orden.loco === E.conducida) { seguir = true; $('seguir').ariaPressed = 'true' } else aviso(`La ${E.vehiculos.find(v => v.id === orden.loco).nombre} ${como}. Tú sigues con la ${loco().nombre}.`) }
function enviar(esperar = false) {
  J.Marcha(0, +orden.va, op.ayuda); const [m, s] = orden.merc.split('|'), n = orden.entra;
  const mal = orden.estacion ? n ? J.EntradaAEstacion(n, orden.estacion, esperar, !!orden.sale) : J.EnviarAEstacion(orden.loco, orden.estacion, esperar, !!orden.sale) : n ? J.EntradaA(n, orden.via, orden.luego, m, s ?? '', esperar) : J.Enviar(orden.loco, orden.via, orden.luego, m, s ?? '', esperar);
  if (mal) noPuede(mal); else if (n) { const donde = orden.estacion ? estacion(orden.estacion).nombre : nombreVia(orden.via); haEntrado(`El tren ${n} viene por el túnel de llegada y va a «${donde}».`) } else enMarcha(esperar ? 'saldrá en cuanto pueda' : 'va sola');
}
function anadirParada() {
  const [mercancia, subtipo] = orden.merc.split('|'), q = mercancia && JSON.parse(J.EnVia(orden.via, '')).carga.find(q => q.mercancia === mercancia && (q.subtipo ?? '') === subtipo);
  orden.paradas.push({ via: orden.via, luego: orden.luego, mercancia: mercancia || null, subtipo: subtipo || null, carga: q?.nombre }); Object.assign(orden, { via: null, luego: 'Parar', merc: '' }); sonar('aguja'); pintarOrden();
}
function mandarRecorrido() { J.Marcha(0, +orden.va, op.ayuda); const mal = J.MandarRecorrido(orden.loco, JSON.stringify(orden.paradas.map(({ via, estacion, luego, mercancia, subtipo }) => estacion ? { estacion } : { via, luego, mercancia, subtipo }))); if (mal) noPuede(mal); else enMarcha('empieza su recorrido') }
function soltar(a, b) { if (J.Soltar(a, b)) { sonar('soltar'); aviso('Vagones sueltos.') } else aviso('Para soltar, el tren tiene que estar parado.', true); refrescar(); guardar() }
function conducir(id) { if (J.Conducir(id)) { refrescar(); seguir = true; $('seguir').ariaPressed = 'true'; llevas() } else aviso('Primero para el tren.', true) }
function otraLoco() {
  if (E.guardadas.length) return abrir(`<h2>Cambiar de locomotora</h2><div class="fila">${E.vehiculos.filter(v => v.loco && v.id !== E.conducida).map(v => `<button data-l="${v.id}">${esc(v.nombre)}</button>`).join('')}</div><p>Guardadas en la cochera</p><div class="fila" style="margin-top:0">${E.guardadas.map(v => `<button data-g="${v.id}">Sacar la ${esc(v.nombre)}</button>`).join('')}</div><div class="fila"><button data-c>Volver</button></div>`);
  const l = E.vehiculos.filter(v => v.loco); if (l.length > 1) conducir(l[(l.findIndex(v => v.id === E.conducida) + 1) % l.length].id) }
function entrada(n) {
  const mal = J.Entrada(n); if (mal) return aviso(mal + '.', true);
  haEntrado(vias.llegada ? `El tren ${n} viene por el túnel de llegada. Se para solo antes de la playa y, desde ahí, lo llevas tú.` : `Ha entrado el tren ${n} y llevas su locomotora. Elige la vía donde dejarlo.`);
}
function haEntrado(dice) { cerrar(); refrescar(); seguir = true; $('seguir').ariaPressed = 'true'; sonar('silbato'); guardar(); aviso(dice) }
let mira = null;   // la locomotora del que se va, mientras la cámara lo acompaña
/** La cámara sigue a un tren sin llevarlo, hasta que se mueve o el tren desaparece. */
function acompanar(id) { if (en3d) { ponerCamara(camara > 2 ? 0 : camara); E3.cam.d = Math.max(E3.cam.d, 80 * lejos()) } seguir = false; $('seguir').ariaPressed = 'false'; mira = id }
function salida(sinContar = false) {
  mover(0);
  const antes = E, faltas = J.DarSalida(sinContar), s = E.sitios[E.conducida];
  if (faltas) {
    sonar('mal'); refrescar(); guardar(); if (sinContar || E.fallos === antes.fallos || !s?.coches || s.vagones) return aviso(faltas, true);
    // Son solo coches: puede que no sea el del pedido, sino uno que ha llevado gente o los que sobraban.
    return abrir(`<h2>Aún no es el tren que piden</h2><ul>${faltas.split('\n').map(f => `<li>${esc(f)}.</li>`).join('')}</ul><div class="fila"><button class="p" data-c>Corregirlo</button><button data-a="sincontar">Que se vaya sin contar</button></div>`);
  }
  const suya = antes.conducida, ids = vias.llegada ? [] : J.VehiculosIda(); ido = vias.llegada ? null : { t: 0, ids, v: ids.map(id => antes.vehiculos.find(v => v.id === id)) };   // para verlo salir, que las reglas ya lo han quitado
  J.Conducir(antes.vehiculos.find(v => v.maniobras).id); refrescar(); sonar('silbato'); guardar();
  if (E.cumplidos === antes.cumplidos) return aviso(`${s.plazas ? 'El tren de viajeros' : 'La locomotora'} se va${vias.llegada ? ' por el túnel de salida' : ''}. Ahora llevas la de maniobras.`);
  cumplido(antes, suya);
}
/** El tren del pedido se va, lo haya mandado el juego o lo haya llevado el jugador: se le ve marchar y se dan las estrellas. */
function cumplido(antes, suya) {
  const n = 1 + (antes.fallos === 0) + (antes.golpes === 0);
  inicioPedido = J.Guardar(); escribir('inicio', inicioPedido);
  if (vias.llegada) acompanar(suya); else if (en3d) { ponerCamara(camara > 2 ? 0 : camara); E3.cam.d = Math.max(E3.cam.d, 80 * lejos()) } else ir(vias.salida.x * CELDA - 200, vias.salida.fila * PASO); seguir = false;
  setTimeout(() => abrir(`<div class="est" aria-label="${n} de 3 estrellas"><b>${'★'.repeat(n)}</b>${'★'.repeat(3 - n)}</div><h2>El tren sale para ${esc(antes.pedido.destino)}</h2><p>${antes.fallos ? 'Hubo que corregirlo antes de salir.' : 'Bien a la primera.'} ${antes.golpes ? `Golpes: ${antes.golpes}.` : 'Sin un solo golpe.'}</p>${E.esperan.length > antes.esperan.length ? '<p>Han llegado más trenes y esperan a que les des entrada.</p>' : ''}<div class="fila"><button class="p" data-c>Siguiente pedido</button></div>`, () => { seguir = true; $('seguir').ariaPressed = 'true' }), 3800);
}

// ---- diálogos
let alCerrar = null;
function abrir(html, fin, clase = '') { mover(0); alCerrar = fin; const d = $('dialogo'); d.className = clase; d.innerHTML = html; d.hidden = false; d.querySelector('[data-c]')?.focus({ preventScroll: true }); d.scrollTop = 0 }
function cerrar() { $('dialogo').hidden = true; const f = alCerrar; alCerrar = null; f?.() }
const AYUDA = `<h2>Cómo se juega</h2><ol><li><b>Une los túneles.</b> Por uno llegan los trenes y por otro se van, y al empezar no están unidos a la playa. Con «Tender su vía» arrastras una curva desde cada túnel hasta tus vías.</li><li><b>Da entrada</b> a los trenes que esperan. Traen los vagones con los que se hace el pedido. Salen del túnel de llegada, en una esquina del mapa, y se paran solos antes de la playa. Si quieres, los mandas derechos a una vía.</li><li><b>Muévete</b> manteniendo pulsado ◀ o ▶, o las flechas del teclado. Al soltar, frena.</li><li><b>Elige la vía</b> donde dejar cada tren con los botones de abajo, o toca las agujas una a una. Una aguja no se mueve si tiene un vehículo encima.</li><li><b>O que vaya sola.</b> Con «Mandar un tren» eliges un tren y una vía. Pone las agujas, da la vuelta donde haga falta y, al llegar, se para, engancha lo que haya, suelta sus vagones, o los carga o los vacía si hay un cargadero. A las vías se les pone nombre en «Construir».</li><li><b>Que lo repita.</b> Dale varias paradas, como cargar en la mina y vaciar en la playa, y dará vueltas hasta que lo pares. Si le falta algo, espera y te lo dice.</li><li><b>Lleva a la gente.</b> El pueblo da viajeros, como la mina da carbón, y ya tiene estación: haz que pase una vía por ella. Cuando piden una unidad, mándala al pueblo y, cuando suba la gente, que se vaya. Cuando piden coches, junta los que toquen y pasa por la estación antes de irte. Si lo llevas tú, para en el andén y abre las puertas. Con otra estación, también puedes llevar gente de una a otra.</li><li><b>Lleva a cada zona lo que pide.</b> Cada una pide algo que dan las demás, como carbón para los hornos de la acería. En «Zonas» ves qué quiere, quién lo da y qué te falta, y puedes traer vagones vacíos para llevarlo.</li><li><b>Varios a la vez.</b> Puedes mandar más trenes y llevar tú otro mientras tanto. Cada uno reserva su camino, y si dos coinciden, o si sus vías se cruzan, uno espera a que pase el otro. Un cruce cerrado lleva un aro naranja en el plano. Una señal roja está cerrada: tócala y te dice por qué. Abajo ves adónde va cada uno y a qué espera.</li><li><b>Engancha</b> acercándote despacio: al tocar un vagón, queda unido. <b>Suelta</b> tocando el punto blanco que hay entre dos vagones, con el tren parado.</li><li><b>Junta los vagones del pedido</b> en la vía que quieras. Los que sirven llevan un borde amarillo y su número. Si el pedido es de viajeros, se hace igual con coches de primera, de segunda y con cafetería.</li><li><b>Carga los vagones vacíos.</b> Lo que dan las zonas de tu mapa llega sin cargar: pon en la zona su cargadero y lleva allí los vagones, tú o con «Mandar un tren». Van debajo del silo o al lado de la grúa que tenga lo que necesitas. El tren se para solo en el sitio y abajo salen los botones para cargar. Si el vagón se mueve antes de acabar, se queda como estaba.</li><li><b>Reposta, si quieres.</b> Viene quitado: se pone más abajo, en las opciones. Debajo de la velocidad ves lo que le queda a tu locomotora: agua y carbón o fuel a las de vapor, gasóleo a las diésel, y arena a todas. En «Construir» hay una aguada, una carbonera y las demás tomas: ponlas al lado de una vía, para delante y pulsa «Repostar», o mándala con «Mandar un tren». Si se queda sin algo, sigue, pero a 15 km/h. La arena se echa sola para arrancar mejor con mucho peso.</li><li><b>Para acabar</b>, pon una locomotora de línea delante, del lado por el que se sale. Con «Dar la salida» el tren se va solo desde donde esté, poniendo sus agujas. O llévalo tú hasta el túnel de salida: al entrar se mira si está bien, y cuenta igual. Una locomotora sola se puede ir cuando quieras.</li><li><b>De vez en cuando, uno grande.</b> Desde el octavo pedido, más o menos uno de cada seis es un tren de hasta 750 m. Cabe entero en la vía larga, al otro lado de la vía 1. Junta unos vagones en una vía, llévalos allí con la de maniobras y vuelve a por más. En las partidas de antes, que no tienen esa vía, se forma por partes en la de salida, o la construyes tú. Si una sola no puede con el peso, pon dos: tiran las dos.</li><li><b>Construye</b> tus vías y pon edificios con el botón «Construir». Es gratis y se puede deshacer. Con «Curva» unes dos puntos lejanos. En el puente giratorio una locomotora da media vuelta, y en la cochera se guarda.</li><li><b>Une las zonas.</b> Si has elegido un mundo, cada cargadero carga lo que da la zona donde lo pones. Llega hasta allí con una curva, ponle nombre a la vía y manda trenes.</li><li><b>Atraviesa los montes o rodéalos.</b> Donde el monte es alto, la vía va en túnel, y donde es bajo se abre una trinchera. Sale solo al tenderla. Para rodear, haz el camino con varias curvas por lo llano. En una ladera no se puede poner un edificio.</li><li><b>Cuenta con las cuestas.</b> El suelo sube y baja, y la vía con él. En el plano, cada línea fina son cinco metros más de altura, y al tender una vía ves lo que sube. Cuesta arriba un tren cargado tarda más en coger velocidad, pero ninguno se queda parado. Junto a la velocidad ves la cuesta que lleva tu tren: «↗ 12‰» es que sube 12 metros en un kilómetro.</li><li><b>Cruza el río.</b> Tiende la vía de una orilla a la otra y el puente sale solo, de hierro o de piedra según el sitio. Encima caben curvas, desvíos y varias vías. En el río no se puede poner un edificio.</li><li><b>Mira por donde quieras.</b> Arrastra para moverte y usa la rueda o dos dedos para acercarte. Con el botón derecho, o moviendo dos dedos a la vez, se gira. «Cámara» cambia de punto de vista y «Plano» enseña las vías desde arriba.</li></ol>`;
function verTrenes() {
  const p = E.pedido;
  const botones = (t, a) => E.sin_llegada ? '' : `<div class="fila" style="margin-top:8px"><button class="p" data-e="${t.numero}">Dar entrada al tren ${t.numero}</button><button data-w="${t.numero}">${a}</button></div>`;
  const varios = CUALES(p)[1], deViajeros = t => `<section class="tren"><h3>Tren ${t.numero}, de viajeros</h3><p>${esc(t.loco)}${t.electrica ? ', eléctrico: solo va por vías con catenaria' : ''}. ${t.plazas} plazas, ${Math.round(t.largo)} m.${t.ficha === p.unidad ? ' Es el que piden.' : ''}</p>${botones(t, 'Mandarlo a una estación')}</section>`;
  const tren = t => t.viajeros ? deViajeros(t) : `<section class="tren"><h3>Tren ${t.numero}${t.coches ? ', con coches' : ''}</h3><p>${esc(t.loco)}${t.electrica ? ', eléctrica: solo va por vías con catenaria' : ''}. ${t.vagones.length ? `${t.vagones.length} ${t.coches ? 'coches' : 'vagones'}, ` : 'Viene sola, '}${Math.round(t.largo)} m.</p><div class="vagones">${t.vagones.map(v => `<span class="${v.sirve ? 's' : ''}" style="background:${v.vacio ? '#fff' : clase(v.mercancia, v.subtipo)}" title="${esc(v.nombre)}">${v.sirve || ''}</span>`).join('')}</div><p>${Object.entries(t.vagones.reduce((o, v) => (o[v.nombre] = (o[v.nombre] ?? 0) + 1, o), {})).map(([n, c]) => `${c} ${esc(n)}`).join(', ')}</p>${botones(t, 'Mandarlo a una vía')}</section>`;
  abrir(`<h2>Trenes esperando</h2><p>${E.esperan.length ? p.unidad ? `Piden la ${esc(p.nombre_unidad)}, con viajeros.` : `El número marca los ${varios} que sirven para el tren de ${esc(p.destino)}.` : 'No espera ninguno.'}</p>${E.sin_llegada ? '<p>Todavía no pueden entrar: el túnel de llegada no está unido a la playa.</p><div class="fila"><button class="p" data-a="unir">Tender su vía</button></div>' : ''}${E.esperan.map(tren).join('')}<div class="fila"><button data-c>Volver</button>${E.caben ? `<button data-a="pedir">Que venga otro tren${p.viajeros ? ' con coches' : ''}</button>` : ''}<button data-a="viajeros">Traer un tren de viajeros ya formado</button></div>`);
}
/** Los trenes de viajeros que pueden venir. Traen la gente que suba en las estaciones, no la suya. */
function traerViajeros() {
  const l = JSON.parse(J.TrenesDeViajeros()), sin = pueblo() ? E.estaciones.some(e => e.sirve) ? '' : 'Todavía no tienes ninguna estación. ' : 'En este mundo no hay ningún pueblo, así que no subirá nadie. ';
  abrir(`<h2>Traer un tren de viajeros</h2><p>${sin}Los eléctricos necesitan catenaria en todo el camino.</p>${E.caben_viajeros ? Object.entries({ cercanias: 'Cercanías y media distancia', rapidos: 'AVE y otros rápidos', locomotora: 'Con locomotora' }).map(([g, titulo]) => `<p>${titulo}</p><div class="fila orden">${l.filter(t => t.grupo === g).map(t => `<button data-j="${t.id}">${esc(t.nombre)}<small>${t.plazas} plazas, ${Math.round(t.largo)} m${t.electrica ? ', eléctrico' : ''}</small></button>`).join('')}</div>`).join('') : '<p>Ya esperan tres. Dales entrada antes de traer otro.</p>'}<div class="fila"><button data-c>Volver</button></div>`);
}
const barra = (a, b) => `<i class="barra"><u style="width:${Math.min(100, 100 * a / b)}%"></u></i>`, loQuePide = z => z.necesita.find(n => n.id === z.pide);
/** «4 vagones de carbón». Lo que pide puede ser algo de una partida vieja que ya no necesita. */
const cuanto = z => `${z.vagones} vagones de ${esc(nombreDe(z.pide).toLowerCase())}`, nombreDe = m => vias.mundo.zonas.flatMap(z => z.mercancias).find(o => o.id === m)?.nombre ?? m;
/** Quién da una mercancía: los nombres de las zonas. */
const loQueDa = v => v.mercancias.length ? lista(v.mercancias.map(m => m.nombre)).toLowerCase() : 'viajeros';
const quienDa = m => vias.mundo.zonas.filter(z => z.mercancias.some(o => o.id === m)).map(z => z.nombre);
/** Todas las zonas, y lo que pide cada una. */
function verZonas() {
  if (E.zonas.length === 1) return verZona(0);
  abrir(`<h2>Zonas</h2><p>Cada una da lo suyo y pide algo que dan las demás.</p><ul class="paradas sin">${E.zonas.map((z, i) => `<li><i class="color" style="background:${COLOR_ZONA[z.tipo]}"></i><span>${esc(z.nombre)}<small>Da ${esc(loQueDa(vias.mundo.zonas[i]))}. ${z.pide ? `Pide ${cuanto(z)}${z.llevados ? `: tiene ${z.llevados}` : ''}` : 'No le hace falta nada de lo que hay en el mapa'}</small>${z.llevados ? barra(z.llevados, z.vagones) : ''}</span><button data-u="${i}">Abrir</button></li>`).join('')}</ul><div class="fila"><button class="p" data-c>Volver</button></div>`);
}
/** Cómo va una zona: qué da, qué pide, para qué, y qué falta para llevárselo. Un pueblo da viajeros: quién vive en él y quién espera en las estaciones. */
function verZona(i) {
  const z = E.zonas[i], n = loQuePide(z), otras = z.necesita.filter(o => o !== n), da = m => { const l = quienDa(m); return l.length ? `${l.length > 1 ? 'Lo dan' : 'Lo da'} ${esc(lista(l.map(q => `«${q}»`)))}.` : '' };
  const falta = n && (n.se_carga && n.se_vacia ? 'Ya tienes dónde cargarlo y dónde vaciarlo.' : `${n.se_carga || n.se_vacia ? `Falta un edificio ${n.se_carga ? 'aquí, para vaciarlo' : 'allí, para cargarlo'}` : 'Faltan dos edificios, uno allí para cargarlo y otro aquí para vaciarlo'}: ${esc(lista(n.con).toLowerCase())}. ${n.se_carga || n.se_vacia ? 'Se pone' : 'Se ponen'} junto a una vía, en «Construir».`);
  abrir(`<h2>${esc(z.nombre)}</h2><p>Da <b>${esc(loQueDa(vias.mundo.zonas[i]))}</b>.${z.pueblo ? ` Viven ${personas(z.habitantes)}. ${z.viajeros ? `Han viajado ${z.viajeros}` : 'Aún no ha viajado nadie'}.` : ''}</p>${z.pueblo ? verEstaciones(z) : ''}
  ${z.pide ? `<h3>Pide ${cuanto(z)}</h3><p>${n ? `Para ${esc(n.para)}. ` : ''}${z.llevados ? `Tiene ${z.llevados}.` : 'Aún no tiene ninguno.'}${z.cumplidos ? ` Pedidos completos: ${z.cumplidos}.` : ''}</p>${barra(z.llevados, z.vagones)}<p>${da(z.pide)} ${falta ?? ''}</p>${E.caben ? `<div class="fila"><button data-v="${z.pide}" data-n="${z.vagones - z.llevados}">Traer vagones vacíos para llevarlo</button></div>` : '<p class="nota">Para traer vagones vacíos, da entrada antes a alguno de los trenes que esperan.</p>'}` : `<p>${E.zonas.length > 1 ? 'No le hace falta nada de lo que dan las demás zonas.' : 'No pide nada, porque en este mapa no hay más zonas.'}</p>`}
  ${otras.length ? `<h3>Luego pedirá</h3><p>Si se lo llevas ya, lo guarda.</p><ul class="paradas sin">${otras.map(o => `<li><span>${esc(o.nombre[0].toUpperCase() + o.nombre.slice(1))}<small>Para ${esc(o.para)}. ${da(o.id)}${o.guarda ? ` Guarda ${o.guarda === 1 ? '1 vagón' : o.guarda + ' vagones'}.` : ''}</small></span></li>`).join('')}</ul>` : ''}
  <div class="fila">${E.zonas.length > 1 ? '<button data-a="zonas">Todas las zonas</button>' : ''}<button data-a="ir" data-x="${i}">Ver en el mapa</button>${z.pueblo ? '<button data-a="viajeros">Traer un tren de viajeros</button>' : ''}<button class="p" data-c>Volver</button></div>`);
}
const verEstaciones = z => `<h3>Estaciones</h3>${E.estaciones.length ? `<ul class="paradas sin">${[...E.estaciones].sort((a, b) => (b.pueblo === z.nombre) - (a.pueblo === z.nombre)).map(e => `<li><span>${esc(e.nombre)}<small>${e.falta ? `No funciona: ${e.falta}` : `${e.esperan ? `esperan ${e.esperan}` : 'no espera nadie'}${e.nombre_via ? `, en ${esc(e.nombre_via)}` : ''}`}</small></span><button data-i="${e.edificio}">Ver</button></li>`).join('')}</ul>` : ''}${vias.llegada && !E.estaciones.some(e => e.sirve) ? '<p>Tiende una vía que pase por la del pueblo, en «Construir». Con una basta: la gente que sube se va por el túnel de salida. Con dos, también va de una a otra.</p>' : !vias.llegada && E.estaciones.filter(e => e.sirve).length < 2 ? `<p>Hacen falta dos con vía. ${E.zonas.filter(o => o.pueblo).length > 1 ? 'Cada pueblo ya tiene la suya: en «Construir», tiende una vía que pase por dos de ellas. También puedes poner otras con «Edificios».' : 'La del pueblo ya está puesta, y la otra va donde quieras: en «Construir», tiende una vía que pase por la primera y pon la otra con «Edificios».'}</p>` : ''}`;
/** Viene un tren vacío con vagones que valen para esa mercancía. */
function traerVagones(m, n) { const hay = J.PedirVagones(m, n); refrescar(); guardar(); cerrar(); aviso(hay ? `Viene un tren con ${hay} vagones vacíos para ${nombreDe(m).toLowerCase()}. Dale entrada en «Trenes esperando».` : 'Ya esperan tres trenes. Dales entrada antes de traer otro.', !hay) }
/** Lleva la cámara a un punto, sin seguir a ningún tren. */
function mirar(x, y) { cerrar(); if (en3d && camara > 2) ponerCamara(0); seguir = false; mira = null; $('seguir').ariaPressed = 'false'; ir(x, y) }
const TIEMPO = { despejado: 'Despejado', lluvia: 'Lluvia', nieve: 'Nieve', arena: 'Tormenta de arena' };
let hace = 'despejado', tTiempo = 0;
/** Pone el tiempo elegido. Si va cambiando, despejado una vez de cada dos, y entre medias uno de los otros. */
function ponerTiempo(ya) {
  tTiempo = 0; if (op.tiempo !== 'cambia') hace = TIEMPO[op.tiempo] ? op.tiempo : 'despejado'; else { const o = Object.keys(TIEMPO); hace = hace !== 'despejado' ? 'despejado' : o[1 + Math.floor(Math.random() * (o.length - 1))] }
  E3?.clima.poner(hace, ya); ambiente(en3d ? hace : 'despejado');
}
function menu() {
  const c = (k, t) => `<label><input type="checkbox" id="op-${k}" ${op[k] ? 'checked' : ''}>${t}</label>`;
  abrir(AYUDA + `<h2>Opciones</h2>${c('ayuda', 'Frenar solo al acercarse a vagones y topes')}${c('gastan', 'Las locomotoras gastan agua, combustible y arena')}${c('marcas', 'Marcar los vagones que sirven')}${c('sonido', 'Sonido')}
  <p>Tiempo que hace, solo en 3D</p><div class="fila" style="margin-top:0">${Object.entries({ ...TIEMPO, cambia: 'Que vaya cambiando' }).map(([k, t]) => `<button data-t="${k}" aria-pressed="${op.tiempo === k}">${t}</button>`).join('')}</div>
  <p>Ritmo del juego</p><div class="fila" style="margin-top:0">${[1, 2, 4].map(r => `<button data-r="${r}" aria-pressed="${op.ritmo === r}">${{ 1: 'Real', 2: 'Rápido', 4: 'Muy rápido' }[r]}</button>`).join('')}</div>
  <div class="fila"><button class="p" data-c>Jugar</button><button data-a="repetir">Repetir este pedido</button><button data-a="nueva">Partida nueva</button></div>`);
}
$('dialogo').addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.c !== undefined) cerrar();
  if (b.dataset.r) { op.ritmo = +b.dataset.r; escribir('opciones', op); $('dialogo').querySelectorAll('[data-r]').forEach(o => o.ariaPressed = String(o === b)) }
  if (b.dataset.q) { orden.paradas.splice(+b.dataset.q, 1); pintarOrden() }
  if (b.dataset.o) { const s = $('dialogo').scrollTop; if (b.dataset.o === 'loco') ordenar(b.dataset.x); else elige(b.dataset.o, b.dataset.x); pintarOrden(); $('dialogo').scrollTop = s; $('dialogo').querySelector(`[data-o=${b.dataset.o}][data-x="${b.dataset.x}"]`)?.focus({ preventScroll: true }) }
  if (b.dataset.a === 'enviar') enviar(); if (b.dataset.a === 'esperar') enviar(true); if (b.dataset.a === 'parada') anadirParada(); if (b.dataset.a === 'recorrido') mandarRecorrido();
  if (b.dataset.a === 'nombrar') nombrar();
  if (b.dataset.e) entrada(+b.dataset.e); if (b.dataset.w) ordenarEntrada(+b.dataset.w); if (b.dataset.a === 'unir') { cerrar(); unirTunel() }
  if (b.dataset.l) { cerrar(); conducir(b.dataset.l) }
  if (b.dataset.g) sacar(b.dataset.g);
  if (b.dataset.t) { op.tiempo = b.dataset.t; escribir('opciones', op); ponerTiempo(); $('dialogo').querySelectorAll('[data-t]').forEach(o => o.ariaPressed = String(o === b)) }
  if (b.dataset.a === 'viajeros') traerViajeros(); if (b.dataset.j) { J.PedirTrenDeViajeros(b.dataset.j); refrescar(); guardar(); verTrenes() }
  if (b.dataset.i) mirar(...medio(vias.objetos[b.dataset.i].anden ?? vias.objetos[b.dataset.i].huella[0]));
  if (b.dataset.a === 'zonas') verZonas(); if (b.dataset.u) verZona(+b.dataset.u); if (b.dataset.v) traerVagones(b.dataset.v, +b.dataset.n); if (b.dataset.a === 'ir') mirar(...medio(enSuelo(vias.mundo.zonas[b.dataset.x])));
  if (b.dataset.a === 'sincontar') { cerrar(); salida(true) }
  if (b.dataset.a === 'pedir') { J.PedirTren(); refrescar(); guardar(); verTrenes() }
  if (b.dataset.a === 'repetir' && inicioPedido) { const bien = J.Repetir(inicioPedido); cerrar(); trazar(); empezar(); if (!bien) aviso('Se han recuperado también las vías que había al empezar el pedido, porque en las de ahora no cabía todo.') }
  if (b.dataset.a === 'nueva') elegirMundo();
  if (b.dataset.z || b.dataset.m) eligeMundo(b);
  if (b.dataset.a === 'otro') bosquejar(true);
  if (b.dataset.a === 'mundo' || b.dataset.a === 'sola') { cerrar(); nueva(b.dataset.a === 'mundo'); if (primera) { primera = false; abrir(AYUDA + '<div class="fila"><button class="p" data-c>Empezar</button></div>') } }
});
let tBarra = 0;
$('dialogo').addEventListener('input', e => { if (e.target.id !== 'escarpado') return; plan.escarpado = +e.target.value; $('escarpado-es').innerHTML = terreno(); clearTimeout(tBarra); tBarra = setTimeout(() => $('boceto') && bosquejar(), 40) });
$('dialogo').addEventListener('change', e => { const k = e.target.id.slice(3); if (k in op) { op[k] = e.target.checked; escribir('opciones', op); silencio(!op.sonido); if (k === 'gastan') { J.Gastan(op.gastan); refrescar(); guardar() } } });

// ---- elegir el mundo
const MAR = '#3f7186', ORILLA = 26;   // metros de tierra que quedan entre el borde del mapa y el agua
const SUELO = { bosque: '#6f8348', carbon: '#55514b', mineral: '#94664f', escoria: '#7b736b', grava: '#aaa498', cemento: '#b7b4aa', asfalto: '#6e6f70', tierra: '#a58f68', trigo: '#cdb05c', arado: '#8f7150', girasoles: '#b9a53a' };
const COLOR_ZONA = { monte: '#4d8a3a', mina: '#5b5f63', mina_hierro: '#9a4f36', cantera: '#b3ab9c', puerto: '#3f8fb5', campo: '#dcb84a', cementera: '#c9c6bd', refineria: '#d9772b', altos_hornos: '#e2622c', aceria: '#8c6fae', poligono: '#c98f5a', coches: '#3fa39a', cuartel: '#7d8348', pueblo: '#d0604a' };
const alAzar = () => 1 + Math.floor(Math.random() * 2e9), lista = l => l.length > 1 ? l.slice(0, -1).join(', ') + ' y ' + l[l.length - 1] : l.join('');
let paisajeDe = '', BOSQUE = [], primera = false, catalogoZonas = null, boceto = null;
let plan = { zonas: ['monte', 'mina', 'pueblo'], tamano: 'pequeno', escarpado: 40, playa: true, rio: true, semilla: alAzar(), ...leer('mundo', {}) };
const TERRENO = [[0, 'Llano', 'ni montes ni cuestas'], [30, 'Con lomas', 'cuestas suaves y algún túnel corto'], [70, 'Montañoso', 'cuestas que se notan, y elegir entre túnel o rodeo'], [100, 'Muy escarpado', 'cuestas duras y montes altos por todas partes']], terreno = () => { const [, a, b] = TERRENO.find(t => plan.escarpado <= t[0]); return `<b>${a}</b>: ${b}` };
/** Lo que ha puesto el juego en las zonas, que no es parte de la playa de vías. */
const deZona = o => o.de_zona || o.grupo === 'Industrias' || o.grupo === 'Pueblo';
const enSuelo = (s, celda = CELDA, paso = PASO) => [s.x * celda, s.fila * paso, s.hasta_x * celda, s.hasta_fila * paso];
/** Por dónde va el borde de un trozo de suelo: el de los campos y el de lo que está pavimentado, recto; los demás, irregular. */
function borde(s, celda = CELDA, paso = PASO) {
  const [a, b, d, e] = enSuelo(s, celda, paso), r = []; if (!/bosque|carbon|mineral|escoria|grava|tierra/.test(s.tipo)) return [[a, b], [d, b], [d, e], [a, e]];
  let n = 1 + Math.abs(Math.round(a * 7 + b * 13)); const al = () => { n = n * 16807 % 2147483647; return n / 2147483647 }; al(); al();
  for (const [x, y, X, Y] of [[a, b, d, b], [d, b, d, e], [d, e, a, e], [a, e, a, b]]) { const k = Math.max(3, Math.round(Math.hypot(X - x, Y - y) / 26)); for (let i = 0; i < k; i++) { const u = (i + (i ? al() * .5 - .25 : 0)) / k, h = i ? al() * 15 - 3 : 9; r.push([x + (X - x) * u + (Y > y ? -h : Y < y ? h : i ? 0 : X > x ? h : -h), y + (Y - y) * u + (X > x ? h : X < x ? -h : i ? 0 : Y > y ? h : -h)]) } }
  return r;
}
/** Dónde va cada árbol de los bosques del mundo. */
function plantar(m) {
  const r = [], otros = (m?.suelos ?? []).filter(s => s.tipo !== 'bosque').map(s => enSuelo(s)); let n = 5; const a = () => (n = n * 16807 % 2147483647) / 2147483647;
  for (const s of (m?.suelos ?? []).filter(s => s.tipo === 'bosque')) { const [x0, y0, x1, y1] = enSuelo(s); for (let i = 0; i < 1300; i++) { const x = x0 + a() * (x1 - x0), y = y0 + a() * (y1 - y0); if (!otros.some(o => x > o[0] - 4 && x < o[2] + 4 && y > o[1] - 4 && y < o[3] + 4)) r.push([x, y]) } }
  return r;
}
/** El suelo de las zonas y el mar, tanto en el plano como en la pantalla de elegir. */
function pintarPaisaje(c, m, t, celda, paso) {
  const x0 = t.x_min * celda - 4000, y0 = t.fila_min * paso, y1 = t.fila_max * paso; let n = 3; const a = () => (n = n * 16807 % 2147483647) / 2147483647;
  if (m.mar) { const y = m.mar > 0 ? y1 + ORILLA : y0 - ORILLA; c.fillStyle = '#d3c08d'; c.fillRect(x0, m.mar > 0 ? y - 16 : y, 16000, 16); c.fillStyle = MAR; c.fillRect(x0, m.mar > 0 ? y : y - 4000, 16000, 4000) }
  for (const s of m.suelos) {
    const [x, y, X, Y] = enSuelo(s, celda, paso); c.fillStyle = SUELO[s.tipo]; c.beginPath(); borde(s, celda, paso).forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); c.closePath(); c.fill();
    if (s.tipo === 'trigo' || s.tipo === 'arado' || s.tipo === 'girasoles') { c.fillStyle = '#0000000f'; for (let k = y + 4; k < Y - 3; k += 7) c.fillRect(x + 3, k, X - x - 6, 3) }
    else if (s.tipo !== 'asfalto') for (let i = 0; i < 260; i++) { c.fillStyle = i % 2 ? '#0000000d' : '#ffffff10'; c.beginPath(); c.ellipse(x + 6 + a() * (X - x - 12), y + 5 + a() * (Y - y - 10), 2 + a() * 5, 1 + a() * 3, 0, 0, 7); c.fill() }
  }
  for (const z of m.zonas) if (z.tipo === 'puerto') {      // el muelle y los barcos, como en la ficha de la zona
    const [zx, zy, zX, zY] = enSuelo(z, celda, paso), en = (x, y, w, h) => z.girada ? [zX - x - w, zy - y - h, w, h] : [zx + x, zY + y, w, h]; c.fillStyle = '#c4c1b7'; c.fillRect(...en(3, 0, 576, 26));
    for (const [x, y, w, h, color] of [[79, 29.5, 142, 22, '#a83a2e'], [301, 29.5, 118, 18, '#34566b']]) { const r = en(x, y, w, h); c.fillStyle = color; c.beginPath(); c.roundRect(...r, h / 2); c.fill(); c.fillStyle = '#d8d6cc'; c.fillRect(r[0] + w * .15, r[1] + h * .2, w * .6, h * .6) }
  }
}
/** Lo que está pidiendo una zona del mapa, en pocas palabras. */
const encargo = v => { const z = E?.zonas[vias.mundo.zonas.indexOf(v)]; return z?.pide ? `Pide ${nombreDe(z.pide).toLowerCase()}: ${z.llevados} de ${z.vagones}` : '' };
/** El nombre de una zona y, si no está a la altura de la playa, cuánto sube o baja. */
const conAltura = v => v.nombre + (v.alto ? `, ${v.alto > 0 ? '+' : '−'}${Math.abs(v.alto)} m` : '');
function letrerosDeZona(c, z) {
  c.textAlign = 'left'; c.lineJoin = 'round';
  for (const v of vias.mundo.zonas) {
    const [a, b, d, e] = enSuelo(v); c.strokeStyle = '#ffffff99'; c.lineWidth = 2 / z; c.setLineDash([10 / z, 7 / z]); c.strokeRect(a, b, d - a, e - b); c.setLineDash([]); if (z > 5) continue;
    const L = Math.min(17 / z, 60), x = Math.max(a, Math.min(cam.x - ancho() / 2 / z, d - 90 / z)) + 8 / z, y = b + L * 1.25; c.lineWidth = 4 / z; c.strokeStyle = '#ffffffd9'; c.fillStyle = '#25282a';
    for (const [t, f, k] of [[conAltura(v), 700, 0], ...z > .45 ? [['Da ' + loQueDa(v), 600, 1]] : [], ...z > .3 && encargo(v) ? [[encargo(v), 600, z > .45 ? 2 : 1]] : []]) { c.font = `${f} ${k ? L * .82 : L}px Barlow,sans-serif`; c.strokeText(t, x, y + k * L * 1.1); c.fillText(t, x, y + k * L * 1.1) }
  }
}
function elegirMundo() {
  catalogoZonas ??= JSON.parse(J.Zonas()); plan.zonas = plan.zonas.filter(z => catalogoZonas.zonas.some(o => o.id === z));
  const cuantos = Math.max(...catalogoZonas.tamanos.map(t => t.pueblos)), donde = n => { const l = catalogoZonas.tamanos.filter(t => t.pueblos >= n).map(t => t.nombre.toLowerCase()); return l.length === catalogoZonas.tamanos.length ? 'en cualquier mapa' : l.length > 1 ? `mapa ${l.join(' o ')}` : `solo mapa ${l[0]}` };
  const uno = (k, v, si, t, p) => `<button data-m="${k}" data-x="${v}" aria-pressed="${si}">${t}<small>${p}</small></button>`, km = m => (m / 1000).toLocaleString('es', { maximumFractionDigits: 1 });
  abrir(`<h2>Elige tu mundo</h2><div class="dos"><div><p>Lo que hay en el mapa. Cada zona da unas cosas y pide otras que dan las demás. Tú pones las vías y los cargaderos, que solo cargan en la zona de su mercancía.</p>
  <div class="zonas">${catalogoZonas.zonas.map(z => `<button data-z="${z.id}" aria-pressed="${plan.zonas.includes(z.id)}"><i style="background:${COLOR_ZONA[z.id]}"></i><span>${esc(z.nombre)}<small>${z.viajeros ? 'viajeros' : esc(lista(z.mercancias.map(m => m.nombre)))}</small></span></button>`).join('')}</div>
  <div id="cuantos"><p>Cuántos pueblos</p><div class="fila orden tamanos">${Array.from({ length: cuantos }, (_, i) => uno('pueblos', i + 1, false, ['Uno', 'Dos', 'Tres'][i] ?? i + 1, donde(i + 1))).join('')}</div></div>
  <p>Tamaño del mapa</p><div class="fila orden tamanos">${catalogoZonas.tamanos.map(t => uno('tamano', t.id, plan.tamano === t.id, t.nombre, `${km(t.ancho)} × ${km(t.alto)} km<br>hasta ${t.zonas} zonas`)).join('')}</div>
  <p>Con qué se empieza</p><div class="fila orden">${uno('playa', '1', plan.playa, 'La playa de vías hecha', 'con sus vías y sus desvíos')}${uno('playa', '', !plan.playa, 'Solo las líneas y la vía larga', 'la playa la haces tú')}</div></div>
  <div class="ver"><canvas id="boceto" aria-label="Cómo queda el mapa"></canvas><p id="escarpado-p">Cómo es el terreno. <span id="escarpado-es">${terreno()}</span></p><input type="range" id="escarpado" min="0" max="100" step="5" value="${plan.escarpado}" aria-labelledby="escarpado-p"><div class="fila orden">${uno('rio', '1', plan.rio, 'Con un río', 'se cruza por puentes')}${uno('rio', '', !plan.rio, 'Sin río', 'todo tierra firme')}<button data-a="otro">Otro mapa</button></div><p id="porque" class="porque" role="status"></p><div id="pediran"></div></div></div>
  <div class="fila"><button class="p" data-a="mundo">${primera ? 'Empezar' : 'Borrar la partida y empezar'}</button><button data-a="sola">${primera ? 'Solo la playa, sin zonas' : 'Borrarla y jugar sin zonas'}</button>${primera ? '' : '<button data-c>Volver</button>'}</div>`, null, 'mundo');
  marcarMundo(); if (primera) $('dialogo').querySelector('[data-a=mundo]').focus({ preventScroll: true }); bosquejar();
}
/** Cuántos pueblos se han elegido: es la única zona que se puede repetir. */
const esPueblo = z => catalogoZonas.zonas.find(o => o.id === z)?.viajeros, pueblosDelPlan = () => plan.zonas.filter(esPueblo).length;
/** Marca los botones con lo que se lleva elegido. */
function marcarMundo() {
  const D = $('dialogo'); D.querySelectorAll('[data-z]').forEach(o => o.ariaPressed = String(plan.zonas.includes(o.dataset.z))); $('cuantos').hidden = !pueblosDelPlan();
  D.querySelectorAll('[data-m]').forEach(o => { const { m, x } = o.dataset; o.ariaPressed = String(m === 'tamano' ? plan.tamano === x : m === 'pueblos' ? pueblosDelPlan() === +x : plan[m] === !!x) });
}
function eligeMundo(b) {
  const { z, m, x } = b.dataset, ficha = t => catalogoZonas.tamanos.find(o => o.id === t), dice = t => $('porque').textContent = t; dice('');
  const pon = zonas => {      // si no caben, el mapa crece
    const n = zonas.filter(esPueblo).length, t = catalogoZonas.tamanos.find(o => o.zonas >= Math.max(zonas.length, ficha(plan.tamano).zonas) && o.pueblos >= n); if (!t) return dice(`En un mapa caben ${Math.max(...catalogoZonas.tamanos.map(o => o.zonas))} zonas. Quita una para poner otra.`);
    plan.zonas = zonas; plan.tamano = t.id; return true;
  };
  if (z) { if (plan.zonas.includes(z)) plan.zonas = plan.zonas.filter(o => o !== z); else if (!pon([...plan.zonas, z])) return }
  else if (m === 'pueblos') { const p = plan.zonas.find(esPueblo); if (!pon([...plan.zonas.filter(o => o !== p), ...Array(+x).fill(p)])) return }
  else if (m === 'tamano') {
    const t = ficha(x), n = pueblosDelPlan(); if (t.zonas < plan.zonas.length) return dice(`En ese tamaño caben ${t.zonas} zonas y has elegido ${plan.zonas.length}.`);
    if (t.pueblos < n) return dice(`En ese tamaño ${t.pueblos === 1 ? 'solo cabe un pueblo' : `caben ${t.pueblos} pueblos`} y has elegido ${n}.`); plan.tamano = x;
  } else plan[m] = !!x;
  marcarMundo(); bosquejar();
}
/** Inventa el mapa y lo enseña. Al cambiar algo se conserva la semilla, para que cambie lo menos posible. */
function bosquejar(otro) {   // al mover la barra se llama muchas veces seguidas
  if (otro) plan.semilla = alAzar(); escribir('mundo', plan); boceto = JSON.parse(J.Boceto(plan.zonas.join(), plan.tamano, plan.semilla, plan.escarpado, plan.rio, plan.playa));
  const b = boceto, t = b.terreno, X = t.x_min * b.celda - 60, Y = t.fila_min * b.fila - 90, W = (t.x_max - t.x_min) * b.celda + 120, H = (t.fila_max - t.fila_min) * b.fila + 180, cv = $('boceto'), c = cv.getContext('2d'), dpr = Math.min(2, devicePixelRatio || 1);
  cv.style.aspectRatio = `${W} / ${H}`; const w = cv.clientWidth, k = w / W; cv.width = Math.round(w * dpr); cv.height = Math.round(H * k * dpr); c.setTransform(dpr * k, 0, 0, dpr * k, -X * k * dpr, -Y * k * dpr);
  c.fillStyle = '#8f9c5c'; c.fillRect(X, Y, W, H); const R = leerRelieve(J.Relieve(true), b.celda); pintarCuestas(c, leerCuestas(J.Cuestas(true), b.celda), k, 10); pintarMontes(c, R); const rio = leerRio(J.Rio(true)); pintarRio(c, rio, k); pintarPaisaje(c, b.mundo, t, b.celda, b.fila); { const p = $('porque'), no = 'Con estas zonas no cabe un río en este mapa. Prueba con «Otro mapa».'; if (plan.rio && !rio) p.textContent = no; else if (p.textContent === no) p.textContent = '' }
  for (const [x, y] of [...plantar(b.mundo), ...arbolesDeMonte(R)].filter(([x, y], i) => !(i % 5) && !rio?.dentro(x, y, 9))) { c.fillStyle = '#4d6b35'; c.beginPath(); c.arc(x, y, 9, 0, 7); c.fill() }
  c.fillStyle = '#54595d'; for (const h of b.huellas) c.fillRect(h[0], h[1], h[2] - h[0], h[3] - h[1]);
  c.strokeStyle = '#25282a'; c.lineWidth = 1.6 / k; c.lineCap = 'round'; c.beginPath(); for (const l of b.lineas) for (const [p, q, r, s] of trozos(l)) { c.moveTo(p, q); c.lineTo(r, s) } c.save(); { const p = new Path2D(); p.rect(t.x_min * b.celda, t.fila_min * b.fila, (t.x_max - t.x_min) * b.celda, (t.fila_max - t.fila_min) * b.fila); c.clip(p) } c.stroke(); c.restore();
  for (const z of b.mundo.zonas) { const [p, q, r, s] = enSuelo(z, b.celda, b.fila); c.strokeStyle = COLOR_ZONA[z.tipo]; c.lineWidth = 3 / k; c.strokeRect(p, q, r - p, s - q) }
  c.setTransform(dpr, 0, 0, dpr, 0, 0); const letra = '700 13px Barlow,sans-serif', puestos = [];
  // Cada nombre en el centro de su zona o, si pisa a otro, un poco más arriba o más abajo.
  const poner = (txt, x, y) => { c.font = letra; const l = c.measureText(txt).width / 2 + 4; x = Math.max(l, Math.min(w - l, x)); y += [0, 15, -15, 30, -30].find(d => !puestos.some(o => Math.abs(o[0] - x) < o[2] + l && Math.abs(o[1] - y - d) < 15)) ?? 0; puestos.push([x, y, l]); rotulo(c, txt, x, y, letra) };
  poner(plan.playa ? 'Playa de vías' : 'Línea', (b.playa - X) * k, -Y * k - 7);
  for (const z of b.mundo.zonas) { const [p, q, r, s] = enSuelo(z, b.celda, b.fila); poner(conAltura(z), ((p + r) / 2 - X) * k, ((q + s) / 2 - Y) * k + 4) }
  const pide = b.mundo.zonas.map(z => [z.nombre, z.necesita.map(n => n.nombre.toLowerCase())]), nada = pide.filter(p => !p[1].length).map(p => p[0]);
  $('pediran').innerHTML = pide.length > 1 ? `<h3>Lo que pedirá cada una</h3><ul>${pide.filter(p => p[1].length).map(p => `<li><b>${esc(p[0])}:</b> ${esc(lista(p[1]))}</li>`).join('')}</ul>${nada.length ? `<p class="nota">${esc(lista(nada))} no ${nada.length > 1 ? 'pedirán' : 'pedirá'} nada: las otras zonas no dan lo que necesita${nada.length > 1 ? 'n' : ''}.</p>` : ''}` : pide.length ? '<p class="nota">Con una zona más, se pedirán cosas la una a la otra.</p>' : '';
  { const n = pueblosDelPlan(); if (n) $('pediran').innerHTML += `<p class="nota">${n > 1 ? 'Si unes las estaciones de los pueblos con una vía, la gente irá de uno a otro. ' : ''}Uno de cada tres pedidos será de viajeros: unas veces una unidad, que solo hay que mandar al pueblo y de ahí a la salida, y otras un tren de coches.</p>` }
  $('pediran').innerHTML += '<p class="nota">Los túneles de llegada y de salida están sin unir: su vía hasta la playa la tiendes tú al empezar.</p>';
  for (const o of b.bocas) {   // por dónde llegan y por dónde se van
    const x = (o.x - X) * k, y = (o.y - Y) * k, s = o.derecha ? -1 : 1, a = o.llegada ? 1 : -1; c.fillStyle = '#25282a'; c.fillRect(x - (s > 0 ? 3 : 1), y - 6, 4, 12);
    const m = x + s * 13; c.beginPath(); c.moveTo(m + s * a * 6, y - 11); c.lineTo(m - s * a * 5, y - 16); c.lineTo(m - s * a * 5, y - 6); c.fill(); c.font = '700 13px Barlow,sans-serif'; const txt = o.llegada ? 'Llegada' : 'Salida'; rotulo(c, txt, m + s * (12 + c.measureText(txt).width / 2), y - 7, '700 13px Barlow,sans-serif');
  }
}

// ---- construir
const HERRAMIENTAS = { tender: ['Tender vía', 'Arrastra de un punto a otro, en la dirección que quieras: de 15 en 15 grados. Si empiezas o acabas en una vía que ya existe, sigue la de ella y se pone el desvío solo.'], curva: ['Curva', 'Arrastra desde donde acaba una vía, o desde en medio, hasta otro punto o hasta otra vía. Gira con 190 m de radio, así que aleja la vista y dale sitio. Si acaba donde no hay nada, puedes girar su final.'], edificio: ['Edificios', 'Elige uno y toca dónde ponerlo. Las estaciones y los que cargan vagones van al lado de una vía: toca esa vía. La cochera, el puente giratorio y las rampas, donde acaba una vía. Lejos de las vías, gíralo como quieras.'], quitar: ['Quitar', 'Toca una vía para quitarla entera, de desvío a desvío, o arrastra por encima para quitar solo un trozo. Un edificio se quita tocándolo.'], nombre: ['Nombres', 'Toca una vía para ponerle nombre. Va de desvío a desvío, y con él podrás mandar allí un tren.'], alzar: ['Por encima', 'Toca una curva que cruce otras vías para que pase por encima de ellas: así ningún tren espera. Si ya pasa por encima, vuelve al suelo. Le hacen falta unos 230 metros a cada lado para subir.'], electrificar: ['Catenaria', 'Toca una vía para ponerle o quitarle la catenaria. Las locomotoras eléctricas solo van por las azules.'], mover: ['Mover la vista', 'Arrastra para moverte por el terreno. Con dos dedos también se puede, sin cambiar de herramienta.'] };
let obra = null, ultima = null, casas = [], porEncima = false, casa = 'silo_grano', girada = false, giroCasa = 0, camAntes = null;   // obra: { que, hilo, de, a, plan }
function construir(si, que = 'tender', hilo = false) {
  if (si && aMano()) return aviso('Primero para el tren.', true);
  mover(0); $('aviso').className = ''; obra = si ? { que, hilo } : null; J.FinObras(); if (en3d) camaraObra(si); cursor = null;
  document.body.classList.toggle('obra', si); if (si) { seguir = false; mira = null; $('seguir').ariaPressed = 'false' } else { refrescar(); guardar() } pintarObra(); pintarFaena(); medidas();
}
/** Para unir un túnel a la playa: la curva con catenaria, que muchos trenes son eléctricos, y a la vista la boca y el final de vía que le queda más a mano. */
function unirTunel() {
  if (aMano()) return aviso('Primero para el tren.', true); const b = sinUnir()[0]; if (!b) return; construir(true, 'curva', true); if (obra) verTunel(b);
}
/** Enseña un túnel sin unir y adónde hay que llevarlo. */
function verTunel(b) {
  // Las dos puntas, a la vista. A un lado queda el plano pequeño, y abajo, los avisos.
  const [x, y] = b.punta, f = enfrente(b);
  const tapa = ancho() > 800 ? 370 : 40, bajo = 150, w = Math.abs(f[0] - x) + 40, h = Math.abs(f[1] - y) + 40, z = Math.min((ancho() - tapa - 80) / w, (alto() - bajo - 20) / h, 2); if (en3d) E3.cam.d = alto() / (2 * Math.tan(19 * Math.PI / 180) * z) * 1.25; else cam.z = z; ir((x + f[0] - tapa / z) / 2, (y + f[1]) / 2 + bajo / 2 / z);
  aviso(`Arrastra desde el círculo del túnel de ${b.llegada ? 'llegada' : 'salida'} hasta el de la playa. También vale cualquier otra vía.`);
}
/** El final de la playa que le queda más cerca a una boca. */
function enfrente({ punta: [x] }) {
  const mangos = tramos.filter(t => /^(mango|fondo|vuelta)/.test(t.id)), de = mangos.length ? mangos : tramos.filter(t => t.nombre && !t.fuera && !t.curva);
  return de.flatMap(t => t.piezas.flatMap(p => nodosDe(p).map(n => enMetros(...n)))).sort((p, q) => Math.abs(p[0] - x) - Math.abs(q[0] - x))[0] ?? [0, 0];
}
/** Las bocas a las que no llega ninguna vía de la playa, y dónde acaba la suya. */
const sinUnir = () => vias.bocas.map(b => { const p = b.llegada ? vias.llegada : vias.salida; return { ...b, punta: [p.protegida_desde_x * CELDA, p.fila * PASO], falta: b.llegada ? E.sin_llegada : E.sin_salida } }).filter(b => b.falta);
function pintarObra() {
  if (!obra) return;
  $('pedido').innerHTML = `<h1>Construir</h1><p>${HERRAMIENTAS[obra.que][1]}</p>`;
  $('obra').innerHTML = Object.entries(HERRAMIENTAS).map(([k, [t]]) => `<button data-q="${k}" aria-pressed="${obra.que === k}">${t}</button>`).join('') + (obra.que === 'edificio' ? `<select id="casa" aria-label="Qué edificio">${[...new Set(casas.map(c => c.grupo))].map(g => `<optgroup label="${esc(g)}">${casas.filter(c => c.grupo === g).map(c => `<option value="${c.id}" ${c.id === casa ? 'selected' : ''}>${esc(c.nombre)}</option>`).join('')}</optgroup>`).join('')}</select><button data-q="girar">Al otro lado</button><button data-q="rumbo">Girar 15°</button>` : '') + (obra.que === 'curva' ? `<button data-q="forma" ${ultima ? '' : 'disabled'}>Otra forma</button><button data-q="final" ${ultima?.suelta ? '' : 'disabled'}>Girar el final</button>` : '') + (obra.que === 'tender' || obra.que === 'curva' ? `<label class="hilo"><input type="checkbox" id="hilo" ${obra.hilo ? 'checked' : ''}>Con catenaria</label>` : '') + (obra.que === 'curva' ? `<label class="hilo"><input type="checkbox" id="encima" ${porEncima ? 'checked' : ''}>Por encima de otras</label>` : '') + `<button data-q="deshacer" ${J.ObrasHechas() ? '' : 'disabled'}>Deshacer</button><button class="p" data-q="fin">Listo</button>`;
}
$('obra').onclick = e => {
  const q = e.target.dataset.q; if (!q) return;
  if (q === 'fin') return construir(false);
  if (q === 'girar') { girada = !girada; return aviso(girada ? 'Se pondrá por encima de la vía.' : 'Se pondrá por debajo de la vía.') }
  if (q === 'rumbo') return girarCasa();
  if (q === 'forma') return otraForma(); if (q === 'final') return girarFinal();
  if (q === 'deshacer') { ultima = null; if (J.Deshacer()) cambiado(); else aviso('No se puede deshacer.', true) } else { obra.que = q; if (q === 'curva') alejar() }
  sinPlan(); pintarObra();
};
/** Cambia la última curva por la siguiente de las que unen los mismos puntos. */
function otraForma() {
  if (!ultima || !J.Deshacer()) return aviso('Traza antes una curva.'); ultima.v++;
  const r = JSON.parse(J.Obra('curva', ...ultima.de, ...ultima.a, ultima.hilo, ultima.v, ultima.encima, true)); if (r.error) { ultima = null; aviso(r.error + '.', true) } else { const linea = String(r.lineas); if (linea === ultima.linea) aviso('Entre esos dos puntos no cabe de otra forma.'); else sonar('enganche'); ultima.linea = linea } cambiado(); pintarObra();
}
/** La última curva, si acaba donde no había nada: que acabe 15 grados más girada. Las direcciones en las que no cabe se saltan. */
function girarFinal() {
  if (!ultima?.suelta || !J.Deshacer()) return aviso('Traza antes una curva que acabe donde no haya otra vía.');
  for (let i = 1; i <= CUANTAS; i++) {
    const a = cerca((mallaDe(ultima.a[0]) + i) % CUANTAS, ...ultima.suelta), r = JSON.parse(J.Obra('curva', ...ultima.de, ...a, ultima.hilo, i === CUANTAS ? ultima.v : 0, ultima.encima, true)); if (r.error) continue;
    if (i < CUANTAS) { ultima.a = a; ultima.v = 0; sonar('enganche') } else aviso('Ahí no cabe de otra manera.'); ultima.linea = String(r.lineas); break;
  }
  cambiado(); pintarObra();
}
/** Gira los edificios que se pongan lejos de una vía. Pasa por todas las direcciones: al llegar a las doce sigue por el otro lado. */
function girarCasa() {
  if (giroCasa === CUANTAS / 2 - 1) girada = !girada; giroCasa = (giroCasa + 1) % CUANTAS; const g = ((Math.round(giroDe(giroCasa) * 180 / Math.PI) + (girada ? 180 : 0)) % 360 + 360) % 360;
  obra.k = null; if (cursor) obraMueve(...cursor); aviso(`Girado ${g} grados. Al lado de una vía se pone siempre en la dirección de ella.`);
}
/** Una curva necesita ver cientos de metros. */
function alejar() { if (en3d) E3.cam.d = Math.max(E3.cam.d, 620 * lejos()); else cam.z = Math.min(cam.z, Math.max(.7, ancho() / 1100)) }
$('obra').onchange = e => { if (e.target.id === 'casa') casa = e.target.value; else if (e.target.id === 'encima') porEncima = e.target.checked; else obra.hilo = e.target.checked };
const sinPlan = () => { obra.plan = obra.de = obra.a = null; E3?.fantasma(null) };
const cambiado = () => { trazar(); refrescar(); guardar() };
/** El punto más cercano, dentro del terreno, de una de las cuadrículas. */
const aCuadricula = (px, py, k = 0) => enElTerreno(k, ...aMundo(px, py));
const enElTerreno = (k, x, y) => cerca(k, Math.max(T.x0, Math.min(T.x1, x)), Math.max(T.y0, Math.min(T.y1, y)));
/** La vía recta que pasa más cerca de un sitio, a no más de esos metros: su cuadrícula. Null si no hay. */
function mallaDeVia(x, y, hasta) {
  let k = null, m = hasta; for (const v of tramos) if (!v.curva) for (const p of v.piezas) { const l = p.linea, d = alSegmento(x, y, [l[0], l[1]], [l[2], l[3]]); if (d < m) { m = d; k = mallaDe(nodosDe(p)[0][0]) } }
  for (const t of vias.toperas) { const [a, b] = enMetros(t.x, t.fila), d = Math.hypot(a - x, b - y); if (d < m) { m = d; k = mallaDe(t.x) } } return k;
}
const enUnaVia = n => tramos.some(v => v.piezas.some(p => nodosDe(p).some(q => q[0] === n[0] && q[1] === n[1])));
/** Lo que se apartan dos direcciones, en grados y sin mirar el sentido: de 0 a 90. */
const seApartan = (a, b) => { const d = Math.abs((a - b) * 180 / Math.PI) % 180; return Math.min(d, 180 - d) };
const masParecida = g => ((Math.round(g / (Math.PI / CUANTAS)) % CUANTAS) + CUANTAS) % CUANTAS;
/**
 * De qué punto a qué punto va lo que se arrastra. Si sale de una vía o acaba en ella, en su dirección. Si no, en la de las doce que más se parezca a
 * la del dedo; y si al lado hay una vía que va casi igual, en la suya, para que queden paralelas.
 */
function deRecta([x0, y0], [x1, y1]) {
  if (obra.que === 'quitar') { const de = puntaEn(x0, y0, false), a = puntaEn(x1, y1, false), k = mallaDe((de ?? a ?? [0])[0]); return [de ?? enElTerreno(k, x0, y0), a && mallaDe(a[0]) === k ? a : enElTerreno(k, x1, y1)] }
  const roce = Math.max(PASO / 2, 10 / escala()), g = Math.atan2(y1 - y0, x1 - x0); let k = mallaDeVia(x0, y0, roce) ?? mallaDeVia(x1, y1, roce);
  if (k === null) { const v = mallaDeVia(x0, y0, 40) ?? mallaDeVia(x1, y1, 40); k = v !== null && seApartan(giroDe(v), g) < 12 ? v : masParecida(g) }
  const de = enElTerreno(k, x0, y0), a = enElTerreno(mallaDeVia(x1, y1, 4) ?? k, x1, y1); if (k && !enUnaVia(de) && !enUnaVia(a) && Math.abs(a[1] - de[1]) < 4) a[1] = de[1];      // en diagonal cuesta llevar el dedo justo: sale recta del todo
  return [de, a];      // si acaba en una de otra dirección, las reglas dicen que hace falta una curva
}
/** Lo mismo de una curva. El final que queda suelto sigue la dirección con la que se llega sin torcer más; y si va casi recta, queda en paralelo. */
function deCurva(p, q) {
  const de = puntaEn(...p), a = puntaEn(...q), g = Math.atan2(q[1] - p[1], q[0] - p[0]); let s = de ? giroDe(mallaDe(de[0])) : giroDe(masParecida(g)); if (Math.cos(g - s) < 0) s += Math.PI;
  const t = vias.toperas.find(t => de && t.x === de[0] && t.fila === de[1]); if (t) s = giroDe(mallaDe(t.x)) + (t.derecha ? 0 : Math.PI);
  const d = Math.atan2(Math.sin(g - s), Math.cos(g - s)), k = masParecida(Math.abs(d) < Math.PI / 9 ? s : s + 2 * d); return [de ?? enElTerreno(masParecida(s), ...p), a ?? enElTerreno(k, ...q), !a];
}
function piezaEn(px, py) {
  const [x, y] = aMundo(px, py); let m = null, dm = Math.max(2.5, 18 / escala());
  // En 3D, una que va en alto no se ve donde está en el plano: se busca en la pantalla, y si se ha tocado es la que queda delante.
  if (en3d) for (const v of tramos) if (v.altos) { let a = null; for (let s = 0; s <= v.largo; s += 6) { const h = altoEn(v, s), b = h > .6 && P3(...punto(GEO[v.id], s), h); if (a && b && alSegmento(px, py, a, b) < Math.max(10, 3.6 * alto() / (.69 * b[2]))) return v.piezas[0]; a = b } }
  for (const v of tramos) for (const p of v.piezas) for (const [a, b, c, e] of trozos(p.linea)) { const d = alSegmento(x, y, [a, b], [c, e]); if (d < dm) { dm = d; m = p } }
  return m;
}
/** Dónde empieza o acaba una curva: el final de vía más cercano o, si no, un punto de una vía. Null si no hay. Sin «finales», el punto más cercano sin más. */
function puntaEn(x, y, finales = true) {
  const e = escala(); let m = null, dm = Math.max(7, 26 / e);
  const mira = n => { const [a, b] = enMetros(...n), d = Math.hypot(a - x, b - y); if (d < dm) { dm = d; m = n } };
  if (finales) for (const t of vias.toperas) mira([t.x, t.fila]); if (m) return m;
  dm = Math.max(7, 12 / e); for (const v of tramos) for (const p of v.piezas) nodosDe(p).forEach(mira); return m;
}
/** Dónde se pone un edificio: al lado de una vía, en su dirección; si no, como lo haya girado el jugador. */
const sitioDeCasa = (px, py) => { const [x, y] = aMundo(px, py); return enElTerreno(mallaDeVia(x, y, 12) ?? giroCasa, x, y) };
const pedir = (que, a, b, hacer) => JSON.parse(J.Obra(que, a[0], a[1], b[0], b[1], obra.hilo, 0, porEncima, hacer));
function obraMueve(px, py) {
  if (obra.que === 'edificio') {
    const a = sitioDeCasa(px, py), k = [...a, casa, girada].join(); if (obra.k === k && obra.plan) return; obra.k = k; obra.a = a; obra.plan = JSON.parse(J.PonerObjeto(casa, ...a, girada, false));
    const p = obra.plan; E3?.fantasma(casas.find(c => c.id === casa).modelo, ...enMetros(p.x, p.fila), (p.girado ? 270 : 90) + giroDe(mallaDe(p.x)) * 180 / Math.PI, !p.error); return;
  }
  const hasta = aMundo(px, py), [de, a, suelta] = (obra.que === 'curva' ? deCurva : deRecta)(obra.desde, hasta), k = [...de, ...a].join(); if (obra.k === k && obra.a) return;
  obra.k = k; obra.de = de; obra.a = a; obra.suelta = suelta ? hasta : null; obra.plan = a[0] === obra.de[0] && a[1] === obra.de[1] ? null : pedir(obra.que, obra.de, a, false);
}
function obraSuelta(px, py) {
  const { de, a, que, suelta } = obra; let r = null; sinPlan();
  if (que === 'edificio') { r = JSON.parse(J.PonerObjeto(casa, ...sitioDeCasa(px, py), girada, true)); if (r.error) return aviso(r.error + '.', true); ultima = null; sonar('enganche'); cambiado(); if (r.anden) avisoDeEstacion(); const pone = casas.find(c => c.id === casa); if ((pone.repone || pone.reserva) && !op.gastan) aviso('De momento es de adorno. Para que las locomotoras gasten y reposten aquí, márcalo en las opciones de «Ayuda».'); else if (pone.repone) aviso(`Aquí se echa ${lista(pone.repone)}: para la locomotora al lado y pulsa «Repostar», o mándala con «Mandar un tren».`); else if (pone.reserva) aviso(`Si está a menos de 150 m de donde se echa ${pone.reserva.join(' o ')}, allí se llena el doble de deprisa.`); if (r.carga && vias.mundo && !vias.mundo.libre) aviso([r.carga.length && `Aquí carga ${lista(r.carga).toLowerCase()}.`, r.pide.length && `Aquí ${r.carga.length ? 'también ' : ''}se puede vaciar ${lista(r.pide).toLowerCase()}, que le hace falta a la zona.`].filter(Boolean).join(' ') || 'Está fuera de su zona: aquí solo sirve para vaciar vagones.', !r.carga.length && !r.pide.length); return pintarObra() }
  if (que === 'nombre') return pedirNombre(piezaEn(px, py));
  if (que !== 'electrificar' && que !== 'alzar' && a && (a[0] !== de[0] || a[1] !== de[1])) { r = pedir(que, de, a, true); if (!r.error) ultima = que === 'curva' ? { de, a, suelta, hilo: obra.hilo, encima: porEncima, v: 0, linea: String(r.lineas) } : null }
  else if (que === 'tender' || que === 'curva') return aviso('Arrastra de un punto a otro.');
  else { const p = piezaEn(px, py), o = !p && que === 'quitar' ? edificioEn(px, py) : -1; if (o >= 0) { J.QuitarObjeto(o); ultima = null; sonar('soltar'); cambiado(); return pintarObra() } if (!p) return aviso('Ahí no hay nada que cambiar.'); r = JSON.parse(J.ObraEnVia(que, p.id)); if (!r.error) ultima = null }
  if (r.error) return aviso(r.error + '.', true);
  const sueltos = sinUnir().length; sonar(que === 'quitar' ? 'soltar' : 'enganche'); cambiado(); pintarObra(); const quedan = sinUnir();
  if (quedan.length < sueltos) { if (quedan.length) return verTunel(quedan[0]); return aviso('Los dos túneles están ya unidos a la playa. Pulsa «Listo» para seguir jugando.') }
  if (que === 'tender' || que === 'curva') { const q = cuestaDe(r, de)?.texto, t = lista([r.tunel && TUNEL(r.tunel), r.puente && PUENTE(r.puente)].filter(Boolean)); if (q || t || r.pasa) aviso(`Vía tendida${t ? `, con ${t}` : ''}${r.pasa ? '. ' + PASA(r.pasa) : ''}${q ? '. ' + q[0].toUpperCase() + q.slice(1) : ''}.`) }
  if (que === 'alzar') aviso(r.pasa ? PASA(r.pasa) + '.' : 'Vuelve a ir por el suelo.');
  if (que === 'electrificar') aviso(r.hilo ? 'Catenaria puesta.' : 'Catenaria quitada.');
}

/** Al poner una estación, si ya sirve o qué le falta. */
function avisoDeEstacion() {
  const e = E.estaciones.findLast(e => e.edificio === vias.objetos.length - 1) ?? E.estaciones[E.estaciones.length - 1], [a, , b] = vias.objetos[e.edificio].anden ?? [0, 0, 0]; if (!e.sirve) return aviso(`Estación puesta, pero aún no funciona: ${e.falta}.`, true);
  aviso(`Estación de «${e.nombre}», con un andén de ${Math.round(b - a)} m.${pueblo() && !e.pueblo && !E.estaciones.some(o => o.pueblo) ? ` Falta otra en ${E.zonas.filter(z => z.pueblo).length > 1 ? 'un' : 'el'} pueblo.` : ''}`);
}
let bautizo = null;   // la pieza de vía a la que se le pone nombre
function pedirNombre(p) {
  if (!p) return aviso('Toca una vía.'); bautizo = p; const v = tramos.find(v => v.piezas.includes(p));
  abrir(`<h2>Nombre de la vía</h2><p>Mide ${Math.round(v.largo)} m.</p><input id="nombre" type="text" maxlength="20" autocomplete="off" aria-label="Nombre de la vía" value="${esc(v.nombre ?? '')}"><p id="porque" class="porque" role="status"></p><div class="fila"><button class="p" data-a="nombrar">Guardar</button><button data-c>Volver</button></div>`); $('nombre').select();
}
function nombrar() {
  const mal = J.Renombrar(bautizo.id, $('nombre').value); if (mal) { sonar('mal'); $('porque').textContent = mal + '.'; return }
  cerrar(); sonar('enganche'); cambiado(); pintarObra();
}

function edificioEn(px, py) { if (en3d) return E3.edificioEn(px, py); const [x, y] = aMundo(px, py); return vias.objetos.findIndex(o => o.huella.some(h => estaEn(h, x, y, 1))) }

// ---- vista en 3D. La «y» del plano es la «z» de la escena
const CAMARAS = [['Cerca', 52, .27, .38], ['Lejos', 170, .5, .2], ['Desde arriba', 260, 1.52, 0], ['Delante del tren'], ['Desde la cabina']];
let camara = 0, fosos = '', quienes = '';   // quienes: la gente de los andenes que está puesta en el 3D
/** Cuántas personas se dibujan en un andén: las primeras, todas; luego, una de cada seis. */
const seVen = n => n <= 6 ? n : Math.min(16, 6 + Math.round((n - 6) / 6));
function vias3d() {
  E3.montar(JSON.parse(J.Escena()), JSON.parse(J.Rotulos()), JSON.parse(J.Puentes()), JSON.parse(J.Alzadas()), RAYAS.flatMap(g => trozos(g.pts.flat())));
  const f = vias.objetos.filter(o => o.foso).map(o => [...enMetros(o.x, o.fila), o.foso + .3]), k = JSON.stringify([f, paisajeDe]); if (k !== fosos) { fosos = k; const mundo = vias.mundo ?? (RELIEVE && { mar: 0, zonas: [], suelos: [] }); E3.terreno(vias.terreno, CELDA, f, mundo && { mar: mundo.mar, muelle: mundo.zonas.filter(z => z.tipo === 'puerto').map(z => { const [a, , d] = enSuelo(z); return z.girada ? [d - 579, d - 3] : [a + 3, a + 579] })[0], orilla: ORILLA, relieve: RELIEVE, cuestas: CUESTAS, rio: RIO, bosque: BOSQUE, suelos: mundo.suelos.map(s => [SUELO[s.tipo], ...enSuelo(s), borde(s)]) }) }
  const linea = vias.salida, [suelo, altas] = porElSuelo(); E3.levantar(RAYAS, TUNELES); E3.despejar(vias.llegada ? suelo : [...suelo, [linea.x * CELDA, linea.fila * PASO, T.x1 + 340, linea.fila * PASO]], vias.objetos.filter(o => !deZona(o)).flatMap(o => o.huella), vias.objetos.filter(deZona).flatMap(o => o.huella), altas);
}
function trenes3d() {
  { const l = E.estaciones.flatMap(e => (GENTE[e.id] ?? []).slice(0, seVen(e.esperan))), k = E.estaciones.map(e => e.id + seVen(e.esperan)).join(); if (k !== quienes) { quienes = k; E3.gente(l) } }
  E3.poblar(E.vehiculos, () => JSON.parse(J.Figuras()), ido?.ids); E3.mover(J.Posturas(true)); E3.agujas(E.agujas); E3.senales(E.senales);
  E3.guias(Object.entries(DESVIOS).map(([k, D]) => { const [id, ext] = E.agujas[k] ? D.desviada : D.recta, g = GEO[id]; return [0, 6, 12, 18, 24].map(m => punto(g, ext === 'A' ? m : g.l - m)) }));
}
const lejos = () => ancho() < alto() ? 1.5 : 1;
function ponerCamara(n) { camara = n; document.body.classList.toggle('cabina', n === 4); const [, d, a, g] = CAMARAS[n]; if (d) { E3.fijar(null); E3.cam.d = d * lejos(); E3.cam.alto = a; E3.cam.giro = g; } seguir = true; $('seguir').ariaPressed = 'true' }
function camaraObra(si) { const c = E3.cam; if (si) { camAntes = [c.d, c.alto, c.giro, camara]; E3.fijar(null); c.d = 130 * lejos(); c.alto = 1.15; c.giro = 0 } else if (camAntes) { [c.d, c.alto, c.giro, camara] = camAntes; camAntes = null; if (camara > 2) { seguir = true; $('seguir').ariaPressed = 'true' } } }
/** Los ojos en la punta del tren que se conduce, mirando hacia donde se mueve. */
function delante() {
  if (!loco()) return; const [x, z, r, h, cuesta] = J.Punta(); E3.fijar({ x, y: 3.7 + h, z: -z, giro: r * Math.PI / 180, cuesta });
}
let mirada = { giro: 0, baja: 0 }, miraba = 1;   // mirada: hacia dónde vuelve la cabeza el maquinista
/** Hacia dónde va el tren, en el plano: un paso de un metro. Parado, ninguno. */
const avance = p => { if (!rumbo || !p) return [0, 0]; const dx = p[2] - p[0], dy = p[3] - p[1], l = sentido / (Math.hypot(dx, dy) || 1); return [dx * l, dy * l] };
function enCabina(dt) {
  if (miraba !== sentido) { miraba = sentido; mirada = { giro: 0, baja: 0 } }
  if (!E3.cabina(E.conducida, mirada, J.Mandos(), vel, dt)) delante();
}
async function ponerVista(si) {
  if (si && !E3) {
    aviso('Preparando la vista en 3D…');
    try { const { crearEscena } = await import('./escena.js'); E3 = crearEscena($('tres')); E3.alCargar((a, b) => { if (!listo) { $('barra').style.width = 100 * a / b + '%'; $('cargaTexto').textContent = `Trayendo los trenes: ${a} de ${b}` } }) }
    catch (e) { console.error(e); E3 = null; op.vista = 'plano'; $('modo').textContent = 'Ver en 3D'; aviso('Este navegador no puede con la vista en 3D. Se queda el plano.', true); return }
    E3.cam.d = CAMARAS[0][1] * lejos(); E3.cam.alto = CAMARAS[0][2]; E3.cam.giro = CAMARAS[0][3]; E3.cam.x = cam.x; E3.cam.z = cam.y; ponerTiempo(true);
  }
  en3d = si; op.vista = si ? '3d' : 'plano'; escribir('opciones', op); document.body.classList.toggle('tres', si); $('modo').textContent = si ? 'Plano' : 'Ver en 3D';
  if (si) { vias3d(); if (E) trenes3d(); const [x, y] = [cam.x, cam.y]; E3.cam.x = x; E3.cam.z = y; E3.ensuciar() } else if (E3) { cam.x = E3.cam.x; cam.y = E3.cam.z }
  if (obra && en3d) camaraObra(true); ambiente(en3d ? hace : 'despejado');
}
/** Abre el juego en 3D. El 3D nunca impide jugar: si falla, tarda o el jugador no quiere esperar, se empieza en el plano. Devuelve qué ha pasado, o nada si va bien. */
async function abrir3d() {
  const ESPERA = 'Cuando quieras, pulsa «Ver en 3D».', PLANO = 'Se abre el plano. Puedes volver a probar con «Ver en 3D».';
  if (leer('tres', '') === 'abriendo') { escribir('tres', ''); $('modo').textContent = 'Ver en 3D'; return 'La última vez no llegó a abrirse la vista en 3D. ' + PLANO }
  escribir('tres', 'abriendo'); let motivo = null, reloj; const b = $('yaPlano');   // si el navegador se queda bloqueado, la próxima vez se sabrá
  const salir = new Promise(r => { b.onclick = () => r(ESPERA); let n = -1, t = 0; reloj = setInterval(() => { const h = E3?.datos.pendientes ?? 0; if (h !== n) { n = h; t = 0 } else if (++t >= 40) r('Los modelos en 3D tardan demasiado. ' + PLANO) }, 1000) });
  b.hidden = false;
  try {
    motivo = await Promise.race([salir, (async () => {
      await ponerVista(true); if (!en3d) return 'Este navegador no puede con la vista en 3D. Se queda el plano.';
      ir(...pos[E.vehiculos.findIndex(v => v.id === E.conducida)]); await E3.esperar();
      return E3.datos.fallidas > 9 ? 'No se han podido traer los modelos en 3D. ' + PLANO : null;
    })()]);
  } catch (e) { console.error(e); motivo = `La vista en 3D ha fallado (${e?.message ?? e}). ` + PLANO }
  clearInterval(reloj); b.hidden = true; if (!motivo) { requestAnimationFrame(() => requestAnimationFrame(() => escribir('tres', ''))); return null }
  escribir('tres', ''); await ponerVista(false); op.vista = '3d'; escribir('opciones', op);   // la próxima vez se intenta de nuevo
  if (motivo !== ESPERA && E3) { E3.cerrar(); E3 = null } return motivo;
}
/** Llevar la vista a un punto del plano. */
const ir = (x, y) => { cam.x = x; if (y !== undefined) cam.y = y; if (E3) { E3.cam.x = x; if (y !== undefined) E3.cam.z = y } };
/** Píxeles por metro en el centro de la vista. */
const escala = () => en3d ? alto() / (2 * Math.tan(19 * Math.PI / 180) * E3.cam.d) : cam.z;
/** De un punto del plano, y su altura, a la pantalla. Solo en 3D. */
const P3 = (x, y, h = 0) => E3.aPantalla(x, y, h);
const alSegmento = (px, py, a, b) => { const dx = b[0] - a[0], dy = b[1] - a[1], u = Math.max(0, Math.min(1, ((px - a[0]) * dx + (py - a[1]) * dy) / (dx * dx + dy * dy || 1))); return Math.hypot(px - a[0] - u * dx, py - a[1] - u * dy) };
/** Los trozos rectos de un vehículo, uno o uno por coche si es una unidad, y a qué altura están sus extremos. */
const coches = p => p.puntos.slice(1).map((b, i) => [p.puntos[i], b, p.altos[i], p.altos[i + 1]]);
/** El vehículo que hay bajo un punto de la pantalla. */
function vehiculoEn(px, py) {
  if (!en3d) { const [mx, my] = aMundo(px, py); return pos.findIndex(p => coches(p).some(([a, b]) => alSegmento(mx, my, a, b) < Math.max(1.8, 9 / cam.z))) }
  let m = -1, dm = 1e9; pos.forEach((p, i) => { for (const q of coches(p)) { const a = P3(...q[0], 2.1 + q[2]), b = P3(...q[1], 2.1 + q[3]); if (!a || !b) continue; const l = Math.min(a[2], b[2]), grueso = Math.max(9, 2.1 * alto() / (.69 * l)); if (alSegmento(px, py, a, b) < grueso && l < dm) { dm = l; m = i } } }); return m;
}

// ---- cámara y puntero
const ancho = () => $('vista').clientWidth, alto = () => $('vista').clientHeight;
const aMundo = (px, py) => en3d ? E3.aSuelo(px, py) : [(px - ancho() / 2) / cam.z + cam.x, (py - alto() / 2) / cam.z + cam.y];
const zoom = (f, px = ancho() / 2, py = alto() / 2) => {
  if (en3d) { if (E3.fija) return; const a = E3.aSuelo(px, py), c = E3.cam; c.d = Math.max(16, Math.min(1500, c.d / f)); if (!seguir && c.alto > .2) { E3.situar(); const b = E3.aSuelo(px, py), t = c.d * .4; c.x += Math.max(-t, Math.min(t, a[0] - b[0])); c.z += Math.max(-t, Math.min(t, a[1] - b[1])) } return }
  const [a, b] = aMundo(px, py); cam.z = Math.max(Math.min(1, ancho() / (T.x1 - T.x0 + 60), alto() / (T.y1 - T.y0 + 60)), Math.min(20, cam.z * f)); if (!seguir) { const [c, d] = aMundo(px, py); cam.x += a - c; cam.y += b - d } };
function tocable(px, py) {   // lo que hay bajo el dedo: enganche, aguja, señal o locomotora
  if (en3d && E3.fija?.mira) return null;
  if (en3d) {
    let mejor = null, dm = 26; const mira = (p, o, f = 1) => { if (!p || p[2] > 600) return; const d = Math.hypot(px - p[0], py - p[1]) * f; if (d < dm) { dm = d; mejor = o } };
    if (vel < .01) enganches().forEach(([x, y, a, b, h]) => mira(P3(x, y, 1.1 + h), { soltar: [a, b] }, 1.2));
    for (const k in DESVIOS) mira(P3(...DESVIOS[k].marca, 1.2), { aguja: k });
    vias.senales.forEach(([x, y, , alta], i) => mira(P3(x, y, alta ? 2.8 : .6), { senal: i }, 1.3));
    if (!mejor) { const v = E.vehiculos[vehiculoEn(px, py)]; if (v?.loco && v.id !== E.conducida) mejor = { loco: v.id } }
    return mejor;
  }
  const [mx, my] = aMundo(px, py), r = Math.max(1.8, 20 / cam.z); let mejor = null, dm = r;
  const prueba = (x, y, o, f = 1) => { const d = Math.hypot(mx - x, my - y) * f; if (d < dm) { dm = d; mejor = o } };
  if (vel < .01) enganches().forEach(([x, y, a, b]) => prueba(x, y, { soltar: [a, b] }, 1.2));
  for (const k in DESVIOS) prueba(...DESVIOS[k].marca, { aguja: k });
  if (cam.z >= .5) vias.senales.forEach(([x, y], i) => prueba(x, y, { senal: i }, 1.3));
  E.vehiculos.forEach((v, i) => { if (v.loco && v.id !== E.conducida && pos[i]) prueba((pos[i][0] + pos[i][2]) / 2, (pos[i][1] + pos[i][3]) / 2, { loco: v.id }, .9) });
  return mejor;
}
const enganches = () => E.enganches.map(([a, b]) => {   // el punto medio entre los dos extremos más cercanos
  const p = pos[E.vehiculos.findIndex(v => v.id === a)], q = pos[E.vehiculos.findIndex(v => v.id === b)]; let m = null, dm = 1e9;
  for (const i of [0, 2]) for (const j of [0, 2]) { const d = Math.hypot(p[i] - q[j], p[i + 1] - q[j + 1]); if (d < dm) { dm = d; m = [(p[i] + q[j]) / 2, (p[i + 1] + q[j + 1]) / 2, a, b, (p.h + q.h) / 2] } }
  return m;
});
const dedos = new Map(); let arrastre = null;
const V = $('vista');
V.addEventListener('pointerdown', e => { V.setPointerCapture(e.pointerId); dedos.set(e.pointerId, [e.offsetX, e.offsetY]); arrastre = { x: e.offsetX, y: e.offsetY, mov: dedos.size > 1, gira: e.button === 2 || e.shiftKey }; if (obra) { if (dedos.size > 1) sinPlan(); else if (obra.que !== 'mover' && e.button === 0) { obra.desde = aMundo(e.offsetX, e.offsetY); obra.de = aCuadricula(e.offsetX, e.offsetY); obra.a = obra.k = null; if (obra.que === 'edificio') obraMueve(e.offsetX, e.offsetY) } } });
V.addEventListener('pointermove', e => {
  if (!listo) return;
  if (!dedos.has(e.pointerId)) { cursor = [e.offsetX, e.offsetY]; if (obra?.que === 'edificio' && e.pointerType === 'mouse') obraMueve(...cursor); V.classList.toggle('click', !obra && !!tocable(...cursor)); return }
  const a = dedos.get(e.pointerId), b = [e.offsetX, e.offsetY];
  if (obra?.de) { if (Math.hypot(b[0] - arrastre.x, b[1] - arrastre.y) > 8) arrastre.mov = true; if ((arrastre.mov && obra.que !== 'electrificar' && obra.que !== 'nombre') || obra.que === 'edificio') obraMueve(...b) }
  else if (en3d) {
    const c = E3.cam, dx = b[0] - a[0], dy = b[1] - a[1];
    if (dedos.size === 2) { const o = [...dedos].find(([i]) => i !== e.pointerId)[1]; zoom(Math.hypot(b[0] - o[0], b[1] - o[1]) / Math.max(1, Math.hypot(a[0] - o[0], a[1] - o[1])), (b[0] + o[0]) / 2, (b[1] + o[1]) / 2); if (obra) { c.x -= dx / 2 / escala(); c.z -= dy / 2 / escala() } else girar(dx / 2, dy / 2) }
    else if (arrastre.gira && !obra) { arrastre.mov = true; girar(dx, dy) }
    else if (arrastre.mov || Math.hypot(b[0] - arrastre.x, b[1] - arrastre.y) > 8) {
      arrastre.mov = true; if (E3.fija) girar(dx, dy); else { seguir = false; mira = null; $('seguir').ariaPressed = 'false'; const p = E3.aSuelo(...a), q = E3.aSuelo(...b), t = 6 * Math.hypot(dx, dy) / escala(), k = Math.min(1, t / (Math.hypot(q[0] - p[0], q[1] - p[1]) || 1)); c.x -= (q[0] - p[0]) * k; c.z -= (q[1] - p[1]) * k }
    }
  }
  else if (dedos.size === 2) { const o = [...dedos].find(([i]) => i !== e.pointerId)[1]; if (!seguir) { cam.x -= (b[0] - a[0]) / 2 / cam.z; cam.y -= (b[1] - a[1]) / 2 / cam.z } zoom(Math.hypot(b[0] - o[0], b[1] - o[1]) / Math.max(1, Math.hypot(a[0] - o[0], a[1] - o[1])), (b[0] + o[0]) / 2, (b[1] + o[1]) / 2) }
  else if (arrastre.mov || Math.hypot(b[0] - arrastre.x, b[1] - arrastre.y) > 8) { arrastre.mov = true; seguir = false; mira = null; $('seguir').ariaPressed = 'false'; cam.x -= (b[0] - a[0]) / cam.z; cam.y -= (b[1] - a[1]) / cam.z }
  dedos.set(e.pointerId, b);
});
const girar = (dx, dy) => { if (E3.fija?.mira) { mirada.giro = Math.max(-2.4, Math.min(2.4, mirada.giro - dx * .004)); mirada.baja = Math.max(-.6, Math.min(.9, mirada.baja - dy * .004)); return } if (E3.fija) return; const c = E3.cam; c.giro = Math.max(-1.35, Math.min(1.35, c.giro - dx * .005)); c.alto = Math.max(.06, Math.min(1.54, c.alto + dy * .005)) };
const fin = e => {
  const estaba = dedos.delete(e.pointerId);
  if (obra) { cursor = null; if (estaba && obra.de) { if (e.type === 'pointerup') obraSuelta(e.offsetX, e.offsetY); else sinPlan() } return }
  if (estaba && e.type === 'pointerup' && listo && !arrastre.mov && !arrastre.gira) { const o = tocable(e.offsetX, e.offsetY); if (o?.aguja) aguja(o.aguja); else if (o?.senal >= 0) aviso(J.PorQueSenal(o.senal) + '.'); else if (o?.soltar) soltar(...o.soltar); else if (o?.loco) conducir(o.loco); cursor = [e.offsetX, e.offsetY] }
};
V.addEventListener('pointerup', fin); V.addEventListener('pointercancel', fin);
V.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') { cursor = null; if (obra?.que === 'edificio' && !obra.de) sinPlan() } });
V.addEventListener('wheel', e => { e.preventDefault(); zoom(Math.exp(-e.deltaY * .0015), e.offsetX, e.offsetY) }, { passive: false });
$('mapa').addEventListener('pointerdown', e => { const k = $('mapa').clientWidth / (PL.x1 - PL.x0 + 24); seguir = false; mira = null; $('seguir').ariaPressed = 'false'; if (en3d && camara > 2) ponerCamara(0); seguir = false; mira = null; $('seguir').ariaPressed = 'false'; ir(e.offsetX / k + PL.x0 - 12, e.offsetY / k + PL.y0 - 6) });
$('mas').onclick = () => zoom(1.35); $('menos').onclick = () => zoom(1 / 1.35);
V.addEventListener('contextmenu', e => (obra || en3d) && e.preventDefault());
$('camara').onclick = () => { if (listo) { ponerCamara((camara + 1) % CAMARAS.length); aviso('Cámara: ' + CAMARAS[camara][0].toLowerCase() + '.') } }; $('modo').onclick = () => listo && ponerVista(!en3d);
$('seguir').onclick = () => { seguir = !seguir; $('seguir').ariaPressed = String(seguir) };
for (const [id, h] of [['izq', -1], ['der', 1]]) {
  const b = $(id);
  b.addEventListener('pointerdown', e => { b.setPointerCapture(e.pointerId); mover(h) });
  for (const t of ['pointerup', 'pointercancel', 'lostpointercapture']) b.addEventListener(t, () => mover(0));
  b.addEventListener('contextmenu', e => e.preventDefault());
}
$('zonas').onclick = () => listo && verZonas(); $('salida').onclick = () => listo && salida(); $('loco').onclick = () => listo && otraLoco(); $('menu').onclick = () => listo && menu();
$('trenes').onclick = () => listo && (E.esperan.length ? verTrenes() : (J.PedirTren(), refrescar(), guardar(), verTrenes())); $('mandar').onclick = () => listo && mandar(); $('construir').onclick = () => listo && construir(true);
$('vias').onclick = e => { const v = e.target.dataset.v; if (v && listo) ruta(v) };
let velPintada = '';   // la del tren que va solo, si es el que se mira; si no, la que pide el jugador
let llevaPintado = '';
function pintaVel() {
  if (!vias) return; const corre = E?.sitios?.[E.conducida]?.corre ?? 0, hay = [5, 15, 30, ...vias.velocidad > 30 ? [vias.velocidad] : [], ...corre > vias.velocidad ? [vias.recta] : []], k = Math.min(E?.viaje?.velocidad ?? rapidez, hay[hay.length - 1]);   // la última es lo que pueda ese tren en las rectas largas
  const h = hay.map(v => { const n = Math.min(v, Math.max(corre, vias.velocidad)); return `<button data-k="${v}" aria-pressed="${v === k}" aria-label="${n} kilómetros por hora${v > vias.velocidad ? ' en las rectas largas' : ''}">${n}</button>` }).join(''); if (h !== velPintada) $('velocidades').innerHTML = velPintada = h;
  // Lo que le queda en los depósitos a la locomotora que se lleva. En rojo, lo que se está acabando.
  const d = Object.entries(op.gastan && E?.sitios?.[E.conducida]?.depositos || {}), t = d.map(([k, u]) => `<span class="${u < .2 && k !== 'arena' ? 'poco' : ''}" role="img" aria-label="${k}: ${Math.round(100 * u)} %" title="${k}: ${Math.round(100 * u)} %">${k[0].toUpperCase() + k.slice(1)}<i><u style="width:${Math.round(100 * u)}%"></u></i></span>`).join(''); if (t !== llevaPintado) $('depositos').innerHTML = llevaPintado = t;
}
$('velocidades').onclick = e => { const k = +e.target.dataset.k; if (!k) return; if (E?.viaje) { J.VelocidadDelViaje(k); E.viaje.velocidad = k } else { rapidez = k; if (hacia) mover(hacia) } pintaVel() };
addEventListener('keydown', e => {
  if (!$('dialogo').hidden) { if (e.key === 'Escape') cerrar(); else if (e.key === 'Enter' && e.target.id === 'nombre') nombrar(); return }
  if (obra) { if (e.key === 'Escape') construir(false); else if ((e.ctrlKey || e.metaKey) && e.key === 'z') $('obra').querySelector('[data-q=deshacer]').click(); return }
  if (e.repeat || !listo || e.ctrlKey || e.metaKey) { if (e.key.startsWith('Arrow')) e.preventDefault(); return }
  if (e.key === 'ArrowLeft') mover(-1); else if (e.key === 'ArrowRight') mover(1); else if (e.key >= '1' && e.key <= '9') { if (GEO['v' + e.key]) ruta('v' + e.key) } else if (e.key === 'l') otraLoco(); else if (e.key === 'c') $('camara').click(); else if (e.key === 'v') $('modo').click(); else return;
  e.preventDefault();
});
addEventListener('keyup', e => { if ((e.key === 'ArrowLeft' && hacia < 0) || (e.key === 'ArrowRight' && hacia > 0)) mover(0) });
addEventListener('blur', () => mover(0));
function pintaCuesta() { const o = $('cuesta'), n = Math.abs(cuesta), t = n < 2 ? '' : `${cuesta > 0 ? '↗' : '↘'} ${n}‰`; if (o.textContent === t) return; o.textContent = t; o.title = o.ariaLabel = t && `${cuesta > 0 ? 'Sube' : 'Baja'} ${n} metros por kilómetro` }
document.addEventListener('visibilitychange', () => { if (document.hidden && listo) { mover(0); guardar() } });

// ---- tiempo
// Van en el mismo orden que E.vehiculos: de cada uno, su extremo 2 y su extremo 1, con las uniones de sus coches en medio.
function colocar(r) {
  vel = r[0]; libre = r[1]; sentido = r[2]; cuesta = Math.round(r[3]); pos = [];
  for (let i = 4; i < r.length;) {
    const q = [], altos = []; let bajo = true; for (let n = r[i++]; n--; i += 2) { const t = tramos[r[i]], s = r[i + 1]; q.push(punto(GEO[t.id], s)); altos.push(altoEn(t, s)); bajo &&= t.tuneles.some(([a, b]) => s > a && s < b) }
    pos.push(Object.assign([...q[0], ...q[q.length - 1]], { puntos: q, bajo, altos, h: altos.reduce((a, b) => a + b) / altos.length }));
  }
}
function avanzar(dt) {
  const iba = vel; colocar(J.Avanzar(dt)); if (en3d) E3.mover(J.Posturas(false));
  const ev = J.Eventos();
  if (ev) {
    const antes = E; let hecho = false; const nuevas = [];   // si llegan varias a la vez, se dicen juntas, para que una no tape a la otra
    for (const e of ev.split(';')) {
      const [tipo, motivo, kmh] = e.split(':');
      if (tipo === 'FinViaje') { const t = J.AvisoViaje(), mal = t[0] === '!'; sonar(mal ? 'mal' : 'hecho'); aviso(t.slice(mal) + '.', mal); guardar() }
      else if (tipo === 'Cede') aviso(J.AvisoViaje() + '.'); else if (tipo === 'Noticia' || tipo === 'Servido') { nuevas.push(J.AvisoViaje() + '.'); if (tipo === 'Servido' && nuevas.length === 1) sonar('hecho') }
      else if (tipo === 'TrenFuera') guardar();
      else if (tipo === 'Cumplido') hecho = true;
      else if (tipo === 'SeVa') { mover(0); sonar('silbato'); aviso('Se va por el túnel de salida. Ahora llevas la de maniobras.') }
      else if (tipo === 'Faltas') { mover(0); sonar('mal'); const l = J.Faltas().split('\n'); aviso(`Todavía no se puede ir. ${l.join('. ')}.${E.sitios[E.conducida]?.coches ? ' Si quieres que se vaya sin contar, para y da la salida.' : ''}`, true) }
      else if (tipo === 'EnSitio') { sonar('soltar'); mover(0) }
      else if (tipo === 'ViajerosListos') { sonar('silbato'); if (vel < .01) guardar() }
      else if (tipo === 'TrabajoDeOtro') { if (E.viaje?.trabaja) sonar('hecho') }
      else if (AVISOS[tipo]) { const mal = tipo === 'CargaInterrumpida' || tipo === 'SalidaAntesDeTiempo'; sonar(mal ? 'mal' : 'hecho'); aviso(AVISOS[tipo], mal); if (vel < .01) guardar() }
      else if (tipo === 'Enganche') sonar('enganche'); else if (tipo !== 'Parada') { sonar('golpe'); aviso(`Golpe a ${Math.round(kmh)} km/h. Hasta 5 es suave.`, true) }
      else if (motivo === 'Cruce') aviso('Hay algo encima del cruce: por ahí no se puede pasar.', true); else if (motivo === 'AgujaEnContra') aviso('La aguja está en contra. Cámbiala para seguir.');
      else if (motivo === 'SinCatenaria') aviso('Aquí se acaba la catenaria: una eléctrica no puede seguir.', true); else if (motivo === 'SoloLlegada') aviso('Por este túnel solo se llega. Para que un tren se vaya, llévalo al de salida.', true); else if (motivo === 'FinDeLinea') aviso(vias.llegada ? 'La vía se acaba aquí.' : 'Fin de la playa. Para que el tren se vaya, da la salida.');
    }
    if (nuevas.length) aviso(nuevas.slice(-3).join(' '));
    refrescar(); if (hecho) { mover(0); sonar('silbato'); guardar(); cumplido(antes, E.viajes.find(v => v.se_va && !antes.viajes.some(o => o.se_va && o.loco === v.loco))?.loco) }
  } else if (iba > 0 && !vel) refrescar();
}
const AVISOS = { RepostajeTerminado: 'Depósitos llenos.', CargaTerminada: 'Vagón cargado.', DescargaTerminada: 'Vagón vacío.', CargaInterrumpida: 'El vagón se ha movido y se ha quedado como estaba.', GiroTerminado: 'Media vuelta dada.', SalidaAntesDeTiempo: 'El tren se ha movido antes de que subiera la gente.' };
/** Los edificios que están trabajando: lo que se ve de ellos y por dónde van. */
function trabajos(dt) {
  const d = J.Trabajando(); if (en3d) E3.trabajar(d, E.faenas, dt);
  for (const u of $('faena').querySelectorAll('u')) { const i = d.findIndex((n, i) => !(i % 2) && n === +u.dataset.f); if (i >= 0) u.style.width = 100 * d[i + 1] + '%' }
}
let antes = 0, quieto = 0, tEstado = 0, tGuardar = 0, dprAnt = 0;
function cuadro(t) {
  const real = Math.min(.1, (t - antes) / 1000 || 0); antes = t;
  if (listo) {
    if ($('dialogo').hidden && !obra && (hacia || vel > 0 || E.viajes.length || E.faenas.length || E.gira)) { avanzar((real + quieto) * op.ritmo); quieto = 0 }
    else if ($('dialogo').hidden && !obra && E.zonas.length && (quieto += real) > 1) { avanzar(quieto * op.ritmo); quieto = 0; refrescar() }      // con todo parado, la gente sigue llegando a la estación y salen edificios
    trabajos(real); if (op.tiempo === 'cambia' && (tTiempo += real) > 150) ponerTiempo();
    if ((tEstado += real) > .5) { tEstado = 0; if (vel > 0 || E.faenas.some(q => q.repone) || (E.viajes.length && $('dialogo').hidden && !obra)) refrescar() }
    if ((tGuardar += real) > (E.viajes.length ? 20 : 5)) { tGuardar = 0; if (!aMano()) guardar() }
    rumbo = hacia || (E.viaje && !E.viaje.espera) ? 1 : 0;   // si lo que se conduce tiene que moverse
    if (ido && (ido.t += real) > 9) { ido = null; if (en3d) trenes3d() } else if (ido && en3d) E3.mover(J.PosturasIda(.5 * 9 * ido.t ** 2), ido.ids);
    if (ido && en3d && !seguir) { const p = E3.sitio(ido.ids[ido.ids.length - 1]), c = E3.cam, k = 1 - Math.exp(-real * 5); if (p) { c.x += (p.x + 15 - c.x) * k; c.z += (p.z - c.z) * k } }   // la cámara lo acompaña
    if (mira && !seguir && !ido) { const p = pos[E.vehiculos.findIndex(v => v.id === mira)], c = en3d ? E3.cam : cam, y = en3d ? 'z' : 'y', k = 1 - Math.exp(-real * 4); if (p) { c.x += ((p[0] + p[2]) / 2 - c.x) * k; c[y] += ((p[1] + p[3]) / 2 - c[y]) * k } }
    $('vel').textContent = Math.round(vel) + ' km/h'; pintaCuesta(); motor(vel, rumbo);
    if (en3d) { const h = seguir ? pos[E.vehiculos.findIndex(v => v.id === E.conducida)]?.h ?? 0 : 0; E3.cam.y += (h - E3.cam.y) * (1 - Math.exp(-real * 4)); if (Math.abs(h - E3.cam.y) < .02) E3.cam.y = h }
    if (en3d && seguir) { const i = E.vehiculos.findIndex(v => v.id === E.conducida), p = pos[i], c = E3.cam; if (camara === 3) delante(); else if (camara === 4 && !obra) enCabina(real); if (p) { const k = 1 - Math.exp(-real * 4); const [ux, uy] = avance(p); c.x += ((p[0] + p[2]) / 2 + ux * c.d * .2 - c.x) * k; c.z += ((p[1] + p[3]) / 2 + uy * c.d * .2 - c.z) * k } }
    else if (seguir) { const i = E.vehiculos.findIndex(v => v.id === E.conducida), p = pos[i]; if (p) { const k = 1 - Math.exp(-real * 5); const [ux, uy] = avance(p); cam.x += ((p[0] + p[2]) / 2 + ux * ancho() / cam.z * .16 - cam.x) * k; cam.y += ((p[1] + p[3]) / 2 + uy * alto() / cam.z * .16 - cam.y) * k } }
    cam.x = Math.max(T.x0 - 20, Math.min(T.x1 + 20, cam.x)); cam.y = Math.max(T.y0 - 20, Math.min(T.y1 + 20, cam.y));
    if (en3d) { const c = E3.cam; const [a, b] = vias.llegada ? [-12, -12] : [20, 60]; c.x = Math.max(T.x0 - a, Math.min(T.x1 + b, c.x));   // a un tren que viene por el túnel se le espera a la salida
      c.z = Math.max(T.y0 - 25, Math.min(T.y1 + 25, c.z)); E3.pintar(t, real); encima() } else pintar();
  }
  requestAnimationFrame(cuadro);
}

// ---- dibujo
const camino = (c, g) => { c.beginPath(); g.pts.forEach((p, i) => { if (!i) c.moveTo(...p); else if (i < g.pts.length - 1) { const n = g.pts[i + 1], a = Math.hypot(p[0] - g.pts[i - 1][0], p[1] - g.pts[i - 1][1]), b = Math.hypot(n[0] - p[0], n[1] - p[1]), r = Math.min(10.5, a / 2, b / 2); c.lineTo(p[0] - (p[0] - g.pts[i - 1][0]) * r / a, p[1] - (p[1] - g.pts[i - 1][1]) * r / a); c.quadraticCurveTo(...p, p[0] + (n[0] - p[0]) * r / b, p[1] + (n[1] - p[1]) * r / b) } else c.lineTo(...p) }) };
let suelo = null, capa = null;
let MX = 160, K = 2; const MY = 110;      // lo que se ve alrededor del terreno, y píxeles por metro
const lienzo = () => { K = Math.min(2, Math.sqrt(9e6 / ((T.x1 - T.x0 + 2 * MX) * (T.y1 - T.y0 + 2 * MY)))); const s = document.createElement('canvas'), c = s.getContext('2d'); s.width = (T.x1 - T.x0 + 2 * MX) * K; s.height = (T.y1 - T.y0 + 2 * MY) * K; c.scale(K, K); c.translate(MX - T.x0, MY - T.y0); return [s, c] };
function hacerSuelo() { // el terreno se pinta una vez
  const [s, c] = lienzo(), X = T.x0 - MX, Y = T.y0 - MY, W = T.x1 - T.x0 + 2 * MX, H = T.y1 - T.y0 + 2 * MY; suelo = s;
  let n = 7; const a = () => (n = n * 16807 % 2147483647) / 2147483647;
  c.fillStyle = '#8f9c5c'; c.fillRect(X, Y, W, H);
  for (let i = 0; i < 9000; i++) { c.fillStyle = ['#849253', '#99a666', '#7d8b4e'][i % 3]; c.beginPath(); c.ellipse(X + a() * W, Y + a() * H, 2 + a() * 7, 1 + a() * 3, 0, 0, 7); c.fill() }
  if (vias.mundo) { pintarCuestas(c, CUESTAS, K); pintarMontes(c, RELIEVE); pintarRio(c, RIO, K); return pintarPaisaje(c, vias.mundo, vias.terreno, CELDA, PASO) }
  const cy = T.y1 + 24; c.fillStyle = '#6e6f70'; c.fillRect(X, cy, W, 13); c.fillStyle = '#d8d6cc'; for (let x = X; x < X + W; x += 12) c.fillRect(x, cy + 6.2, 6, .6);
  const nave = (x, y, w, h, col) => { c.fillStyle = '#0003'; c.fillRect(x + 4, y + 4, w, h); c.fillStyle = col; c.fillRect(x, y, w, h); c.fillStyle = '#0002'; c.fillRect(x, y + h / 2, w, h / 2); c.strokeStyle = '#0002'; c.lineWidth = .5; for (let i = 4; i < w; i += 4) { c.beginPath(); c.moveTo(x + i, y); c.lineTo(x + i, y + h); c.stroke() } };
  const arriba = T.y0 - 18; nave(-180, arriba - 26, 92, 26, '#b5583f'); nave(60, arriba - 20, 34, 20, '#8b9194'); nave(230, arriba - 34, 130, 34, '#9aa3a8'); nave(560, arriba - 24, 80, 24, '#7c868b');
  for (let i = 0; i < 260; i++) { const x = X + a() * W, sube = a() < .5, y = sube ? T.y0 - 58 - a() * (MY - 60) : cy + 24 + a() * (MY - 50), r = 4 + a() * 5; c.fillStyle = '#0002'; c.beginPath(); c.arc(x + 2, y + 2.5, r, 0, 7); c.fill(); c.fillStyle = ['#4d6b35', '#5b7a3d', '#46612f'][i % 3]; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); c.fillStyle = '#ffffff18'; c.beginPath(); c.arc(x - r * .3, y - r * .3, r * .55, 0, 7); c.fill() }
}
function hacerVias() { // balasto y traviesas, cada vez que cambian las vías
  const [s, c] = lienzo(); capa = s; c.lineCap = c.lineJoin = 'round'; c.fillStyle = c.strokeStyle = '#b8a988'; c.lineWidth = 9;
  for (const g of RAYAS) { camino(c, g); c.stroke() }
  for (const o of vias.objetos) if (!deZona(o)) for (const h of o.huella) alGiro(c, h[4], () => { c.beginPath(); c.roundRect(h[0] - 4, h[1] - 4, h[2] - h[0] + 8, h[3] - h[1] + 8, 3); c.fill() });
  let n = 11; const a = () => (n = n * 16807 % 2147483647) / 2147483647, X = T.x0 - MX, Y = T.y0 - MY, W = T.x1 - T.x0 + 2 * MX, H = T.y1 - T.y0 + 2 * MY;
  c.globalCompositeOperation = 'source-atop'; for (let i = 0; i < 26000; i++) { c.fillStyle = ['#a99a79', '#c6b897', '#9d8f70'][i % 3]; c.fillRect(X + a() * W, Y + a() * H, .5 + a() * 1.2, .5 + a()) } c.globalCompositeOperation = 'source-over';
  // Los árboles del terreno se quitan donde hay algo construido.
  const rectas = RAYAS.flatMap(g => trozos(g.pts.flat()));
  const suelos = (vias.mundo?.suelos ?? []).map(enSuelo), sueltos = Math.round(Math.min(1000, Math.max(420, 420 * (T.x1 - T.x0) * (T.y1 - T.y0) / 2.6e6)));
  for (let i = 0; i < sueltos + BOSQUE.length; i++) {
    const [x, y] = i < sueltos ? [T.x0 + a() * (T.x1 - T.x0), T.y0 + a() * (T.y1 - T.y0)] : BOSQUE[i - sueltos], r = 4 + a() * 5; if ((i < sueltos && RIO?.dentro(x, y, 6)) || (i < sueltos && suelos.some(s => x > s[0] && x < s[2] && y > s[1] && y < s[3])) || rectas.some(t => alSegmento(x, y, [t[0], t[1]], [t[2], t[3]]) < 14) || vias.objetos.some(o => o.huella.some(h => estaEn(h, x, y, 12)))) continue;
    c.fillStyle = '#0002'; c.beginPath(); c.arc(x + 2, y + 2.5, r, 0, 7); c.fill(); c.fillStyle = ['#4d6b35', '#5b7a3d', '#46612f'][i % 3]; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); c.fillStyle = '#ffffff18'; c.beginPath(); c.arc(x - r * .3, y - r * .3, r * .55, 0, 7); c.fill();
  }
  c.lineCap = 'butt'; c.lineJoin = 'miter';
  for (const g of RAYAS) { camino(c, g); c.strokeStyle = '#8b8478'; c.lineWidth = 3.8; c.stroke() }
  for (const g of RAYAS) { camino(c, g); c.strokeStyle = '#5b4632'; c.lineWidth = 2.7; c.setLineDash([.6, .7]); c.stroke(); c.setLineDash([]) }
}
const ACTIVO = '#ffd21f', RESERVADA = '#9aa3a8', CAMINO = '#1f6fc4', CERRADO = '#e8502a';   // RESERVADA: una aguja por la que va a pasar un tren que va solo
/** Por dónde va a ir cada tren que va solo, hasta donde pare o dé la vuelta. */
function caminos(c, grueso) {
  c.strokeStyle = CAMINO; c.lineWidth = grueso; c.lineCap = 'butt'; c.lineJoin = 'round';
  for (const v of E.viajes) for (const [id, desde, hasta] of v.camino) { const g = GEO[id]; if (!g || Math.abs(hasta - desde) < .1) continue; const t = parte(g, Math.min(desde, hasta), Math.max(desde, hasta)); c.beginPath(); t.pts.forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); c.stroke() }
}
/** Los puentes: el tablero con sus dos pretiles. Los de vías que van juntas se juntan. De lejos no se hacen más finos que lo que se ve. */
function puentes(c, z) {
  c.lineCap = 'butt'; c.lineJoin = 'round'; for (const [color, ancho, menos] of [['#2f3336', 9, 9], ['#cfc6b1', 7.4, 5.4]]) for (const g of PUENTES) { camino(c, g); c.strokeStyle = color; c.lineWidth = Math.max(ancho, menos / z); c.stroke() }
}
/** Las vías que pasan por encima de otras, después de todo lo que tienen debajo: la ladera de su terraplén, o el tablero del viaducto con su sombra. */
function enAlto(c, z) {
  c.lineCap = 'butt'; c.lineJoin = 'round'; const raya = (g, color, ancho) => { camino(c, g); c.strokeStyle = color; c.lineWidth = ancho; c.stroke() };
  for (const v of new Set(ALTAS.map(g => g.via))) {      // de abajo arriba
    const suyas = ALTAS.filter(g => g.via === v);
    for (const g of suyas) {
      if (!g.alta) { raya(g, '#66743f', Math.max(13, 7 / z)); raya(g, '#b8a988', Math.max(8, 5 / z)) }
      else { c.save(); c.translate(2.5, 3.5); raya(g, '#0004', Math.max(9, 7 / z)); c.restore(); raya(g, '#2f3336', Math.max(9, 7 / z)); raya(g, '#d3d0c8', Math.max(7.4, 4.4 / z)) }
    }
    for (const g of suyas) { if (z > .8) { c.setLineDash([.6, .7]); raya(g, '#5b4632', 2.7); c.setLineDash([]) } raya(g, '#3d4144', Math.max(1.95, 2.4 / z)); if (z > 1.2) raya(g, '#8b7f6e', 1.5); if (v.hilo) catenaria(c, g, z) }
  }
}
/** Las señales, como en los planos de vías: el pie, y la luz hacia donde va el tren al que mandan. */
function senales(c, z) {
  if (z < .5) return; const R = Math.max(.8, Math.min(1.7, 4.2 / z)); c.lineCap = 'butt';
  vias.senales.forEach(([x, y, rumbo, alta], i) => {
    const a = rumbo * Math.PI / 180, u = Math.sin(a), v = -Math.cos(a), k = R * (alta ? 1.25 : 1), X = x + u * k * 1.7, Y = y + v * k * 1.7; c.strokeStyle = c.fillStyle = '#25282a'; c.lineWidth = k * .6;
    c.beginPath(); c.moveTo(x - v * k, y + u * k); c.lineTo(x + v * k, y - u * k); c.moveTo(x, y); c.lineTo(X, Y); c.stroke(); c.beginPath(); c.arc(X, Y, k * 1.25, 0, 7); c.fill(); c.fillStyle = colorDe(E.senales[i], alta); c.beginPath(); c.arc(X, Y, k * .85, 0, 7); c.fill();
  });
}
/** Los túneles, a rayas, y sus bocas. */
function tuneles(c, z) {
  c.lineCap = 'butt'; c.lineJoin = 'round';
  for (const o of TUNELES) { const g = o.corto ?? o; camino(c, g); c.strokeStyle = '#25282a66'; c.lineWidth = Math.max(3.4, 4.5 / z); c.stroke(); c.strokeStyle = g.via.hilo && obra ? '#8fd0ff' : '#fff'; c.lineWidth = Math.max(1.4, 1.8 / z); c.setLineDash([Math.max(4, 7 / z), Math.max(3, 5 / z)]); c.stroke(); c.setLineDash([]) }
  for (const g of TUNELES) for (const [hay, s, k] of [[g.bocaA, 0, 2], [g.bocaB, g.l, g.l - 2]]) if (hay) { const [x, y] = punto(g, s), [u, v] = punto(g, k), l = Math.hypot(u - x, v - y) || 1, r = Math.max(4, 6 / z), a = -(v - y) / l * r, b = (u - x) / l * r; c.strokeStyle = '#25282a'; c.lineWidth = Math.max(1.6, 2.6 / z); c.beginPath(); c.moveTo(x - a - b * .45, y - b + a * .45); c.lineTo(x - a, y - b); c.lineTo(x + a, y + b); c.lineTo(x + a - b * .45, y + b + a * .45); c.stroke() }
}
/** Lo que pone encima de una estación. */
const letrero = e => e.sirve ? `Estación de ${e.nombre.replace(/^Estación( de )?/, '') || 'paso'}: ${e.esperan ? `esperan ${e.esperan}` : 'nadie'}` : `Estación sin ${e.via ? 'sitio para el andén' : 'vía'}`;
const ROPA = ['#2d5f9e', '#b5312b', '#f1eee4', '#3d6b4a', '#e0a53a', '#6b4a7a', '#25282a'];
/** Los andenes y, de cerca, la gente que espera en ellos. */
function andenes(c, z) {
  for (const o of vias.objetos) if (o.anden) { const [a, b, d, e, g] = o.anden, y = o.fila * PASO, arriba = Math.abs(b - y) < Math.abs(e - y); c.save(); c.translate(1, 1); c.fillStyle = '#0003'; rellenar(c, o.anden); c.restore(); c.fillStyle = '#c3beb2'; rellenar(c, o.anden); c.fillStyle = '#f6f3ea'; rellenar(c, [a, arriba ? b : e - .5, d, arriba ? b + .5 : e, g]) }
  if (z > 2) for (const e of E.estaciones) (GENTE[e.id] ?? []).slice(0, seVen(e.esperan)).forEach(([, x, n], i) => { c.fillStyle = '#0004'; c.beginPath(); c.arc(x + .15, .2 - n, .5, 0, 7); c.fill(); c.fillStyle = ROPA[i % ROPA.length]; c.beginPath(); c.arc(x, -n, .48, 0, 7); c.fill() });
}
const TUNEL = m => `${Math.round(m).toLocaleString('es')} m de túnel`, PUENTE = m => `${Math.round(m).toLocaleString('es')} m de puente`, PASA = n => `Pasa por encima de ${n === 1 ? 'otra vía' : `${n} vías`}`;
/** Cómo sube o baja la vía que se está tendiendo, de donde se empezó a donde se va, y su perfil. Nada si es llana. */
function cuestaDe({ perfil, largo, lineas }, de) {
  if (!perfil || perfil.length < 2) return null; const [x, y] = enMetros(...de), l = lineas[lineas.length - 1], lejos = (a, b) => Math.hypot(a - x, b - y); if (lejos(lineas[0][0], lineas[0][1]) > lejos(l[l.length - 2], l[l.length - 1])) perfil = [...perfil].reverse();
  const n = perfil.length - 1, max = Math.round(Math.max(...perfil.slice(1).map((v, i) => Math.abs(v - perfil[i]))) / largo * n * 1000), sube = Math.round(perfil[n] - perfil[0]); if (max < 2) return null;
  return { perfil, texto: `${sube ? `${sube > 0 ? 'sube' : 'baja'} ${Math.abs(sube)} m` : 'sube y baja'}, con cuestas de ${max} milésimas` };
}
/** Lo que hay que saber de la vía que se está tendiendo, encima de donde acaba, en píxeles de la pantalla. */
function rotuloDeObra(c, x, y) {
  const p = obra.plan; if (p.error || obra.que === 'quitar') return; const q = p.cuesta ??= cuestaDe(p, obra.de) ?? { texto: '' }, l = [q.texto && q.texto[0].toUpperCase() + q.texto.slice(1), p.tunel && TUNEL(p.tunel), p.puente && PUENTE(p.puente), p.pasa && PASA(p.pasa)].filter(Boolean), f = '700 16px Barlow,sans-serif'; if (!l.length) return;
  c.font = f; const W = Math.max(...l.map(t => c.measureText(t).width)) / 2 + 8; x = Math.max(W, Math.min(ancho() - W, x)); l.forEach((t, i) => rotulo(c, t, x, y - 34 - i * 20, f)); if (!q.perfil) return;
  const w = 150, h = 26, X = x - w / 2, Y = y - 58 - (l.length - 1) * 20, a = Math.min(...q.perfil), k = Math.min(h / Math.max(1, Math.max(...q.perfil) - a), 3), n = q.perfil.length - 1, alReves = enMetros(...obra.a)[0] < enMetros(...obra.de)[0]; c.beginPath(); q.perfil.forEach((v, i) => c.lineTo(X + w * (alReves ? 1 - i / n : i / n), Y - 4 - (v - a) * k)); c.lineJoin = 'round'; c.strokeStyle = '#ffffffd9'; c.lineWidth = 7; c.stroke();
  c.save(); c.strokeStyle = '#25282a'; c.lineWidth = 2.5; c.stroke(); c.lineTo(alReves ? X : X + w, Y); c.lineTo(alReves ? X + w : X, Y); c.closePath(); c.fillStyle = '#25282a33'; c.fill(); c.restore();
}
function pintar() {
  const dpr = Math.min(2, devicePixelRatio || 1), w = ancho(), h = alto(), cv = ctx.canvas;
  if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr) }
  const c = ctx, z = cam.z; c.setTransform(dpr, 0, 0, dpr, 0, 0); c.fillStyle = '#8f9c5c'; c.fillRect(0, 0, w, h);
  c.setTransform(dpr * z, 0, 0, dpr * z, dpr * (w / 2 - cam.x * z), dpr * (h / 2 - cam.y * z));
  if (!vias.llegada) { const y = vias.salida.fila * PASO; c.fillStyle = '#b8a988'; c.fillRect(T.x1 + MX - 1, y - 4.5, 1e4, 9) }   // la línea general sigue más allá de lo dibujado
  if (vias.mundo?.mar) { const s = vias.mundo.mar; c.fillStyle = MAR; c.fillRect(cam.x - w / z, s > 0 ? T.y1 + ORILLA : T.y0 - ORILLA - 1e4, 2 * w / z, 1e4) }
  for (const k of [suelo, capa]) c.drawImage(k, T.x0 - MX, T.y0 - MY, T.x1 - T.x0 + 2 * MX, T.y1 - T.y0 + 2 * MY);
  andenes(c, z);
  for (const o of vias.objetos) { if (deZona(o) && z > .5) { c.fillStyle = '#0003'; c.save(); c.translate(3, 3); for (const h of o.huella) rellenar(c, h); c.restore() } o.huella.forEach(h => { c.fillStyle = o.grupo === 'Industrias' ? '#7c868bee' : o.grupo === 'Pueblo' ? '#b5583f' : '#b5583fcc'; rellenar(c, h) }); }
  if (obra?.plan?.anden) { c.fillStyle = '#1d9b4b66'; rellenar(c, obra.plan.anden) }
  if (obra?.plan?.huella) for (const h of obra.plan.huella) { c.fillStyle = obra.plan.error ? '#d11f1caa' : '#1d9b4baa'; rellenar(c, h) }
  if (vias.mundo) letrerosDeZona(c, z); if (!obra?.plan && z > .45) for (const e of E.estaciones) { const [x, y] = encimaDe(vias.objetos[e.edificio].huella[0]); rotulo(c, letrero(e), x, y - 5 / z, `700 ${13 / z}px Barlow,sans-serif`, 'center', 4 / z) }
  if (obra) cuadricula(c, z);
  // En un mapa grande el balasto pintado de antemano se ve borroso de cerca: se repasa lo que está a la vista.
  if (K < 1.5 && z > K * 1.4) {
    const cerca = RAYAS.filter(g => { const xs = g.pts.map(p => p[0]), ys = g.pts.map(p => p[1]), W = w / 2 / z + 9, H = h / 2 / z + 9; return Math.min(...xs) < cam.x + W && Math.max(...xs) > cam.x - W && Math.min(...ys) < cam.y + H && Math.max(...ys) > cam.y - H });
    c.lineCap = 'butt'; for (const g of cerca) { camino(c, g); c.strokeStyle = '#b8a988'; c.lineWidth = 7; c.stroke() } for (const g of cerca) { camino(c, g); c.strokeStyle = '#8b8478'; c.lineWidth = 3.8; c.stroke(); c.strokeStyle = '#5b4632'; c.lineWidth = 2.7; c.setLineDash([.6, .7]); c.stroke(); c.setLineDash([]) }
  }
  // Los puentes, con sus traviesas, y encima los carriles: dos líneas, a partir de una ancha y otra más estrecha encima
  if (PUENTES.length) { puentes(c, z); if (z > .8) for (const g of PUENTES) { camino(c, g); c.strokeStyle = '#5b4632'; c.lineWidth = 2.7; c.setLineDash([.6, .7]); c.stroke(); c.setLineDash([]) } }
  for (const g of RAYAS) { camino(c, g); c.lineCap = 'butt'; c.strokeStyle = '#3d4144'; c.lineWidth = Math.max(1.95, 2.4 / z); c.stroke() }
  for (const g of RAYAS) { camino(c, g); c.strokeStyle = '#8b7f6e'; c.lineWidth = 1.5; if (z > 1.2) c.stroke() }
  for (const v of tramos) if (v.hilo) { for (const g of RAYAS) if (g.via === v) catenaria(c, g, z); if (v.salida && !vias.llegada) catenaria(c, RAYAS[RAYAS.length - 1], z) }
  const debajo = ALTAS.length ? pos.map(p => p && vias.pasos.some(([x, y, h]) => h > p.h + 4 && coches(p).some(([a, b]) => alSegmento(x, y, a, b) < 11))) : [], dibujar = i => { const x = pos[i][0]; if (pos[i].bajo && vias.llegada && (x < T.x0 - 60 || x > T.x1 + 60)) return; c.globalAlpha = pos[i].bajo ? .6 : 1; dibujarVehiculo(c, E.vehiculos[i], pos[i], { sirve: op.marcas ? E.vehiculos[i].sirve : 0, activa: E.vehiculos[i].id === E.conducida, z }); c.globalAlpha = 1 };
  debajo.forEach((si, i) => si && dibujar(i)); enAlto(c, z);
  if (!obra) caminos(c, Math.max(.9, 3 / z)); tuneles(c, z);
  for (const [x, y, g] of TOPERAS) { c.fillStyle = '#a81a18'; rellenar(c, [x - .7, y - 1.6, x + .7, y + 1.6, g]); c.fillStyle = '#fff'; rellenar(c, [x - .7, y - .5, x + .7, y + .5, g]) }
  // Los nombres de los edificios van aquí para que no los tape la vía de al lado.
  c.lineJoin = 'round'; for (const o of vias.objetos) if (o.grupo !== 'Estaciones' && z > (o.grupo === 'Pueblo' ? 5 : 1.6)) rotulo(c, o.nombre, encimaDe(o.huella[0])[0], encimaDe(o.huella[0])[1] - 4 / z, `600 ${11 / z}px Barlow,sans-serif`, 'center', 3 / z);
  // Los cruces que están cerrados, porque hay algo encima o porque va a pasar un tren que va solo.
  vias.cruces.forEach(([x, y], i) => { if (!E.cruces[i] || z < .35) return; c.beginPath(); c.arc(x, y, Math.max(4, 7 / z), 0, 7); c.strokeStyle = '#25282a'; c.lineWidth = Math.max(1.3, 4 / z); c.stroke(); c.strokeStyle = CERRADO; c.lineWidth = Math.max(.8, 2.4 / z); c.stroke() });
  // hacia dónde lleva cada desvío
  for (const k in DESVIOS) {
    if (z < 1) break; const R = Math.max(1.1, Math.min(2, 8 / z)), { x, y, recta, desviada, marca: [mx, my] } = DESVIOS[k], [id, ext] = E.agujas[k] ? desviada : recta, g = GEO[id], en = s => punto(g, ext === 'A' ? s : g.l - s);
    c.beginPath(); for (let s = 0; s <= 24; s += 3) { const p = en(s); s ? c.lineTo(...p) : c.moveTo(...p) }
    c.strokeStyle = ACTIVO; c.lineWidth = .7; c.lineCap = 'round'; c.stroke();
    c.fillStyle = '#25282a'; c.beginPath(); c.arc(mx, my, R, 0, 7); c.fill(); c.fillStyle = E.reservadas.includes(k) ? RESERVADA : ACTIVO; const q = en(24), an = Math.atan2(q[1] - y, q[0] - x);
    c.save(); c.translate(mx, my); c.rotate(an); c.beginPath(); c.moveTo(R * .7, 0); c.lineTo(-R * .4, -R * .58); c.lineTo(-R * .4, R * .58); c.fill(); c.restore();
  }
  const LETRA = Math.max(1.6, 13 / z); c.font = `700 ${LETRA}px Barlow,sans-serif`; c.textAlign = 'left'; c.lineJoin = 'round';
  const BAJO = Math.max(2.25 + LETRA * .35, 1.6 + LETRA * .75), escritos = []; for (const [t, a, b, y, v, g] of NOMBRES) {
    if (b - a < 40.6 && !obra && v.id === 'cabecera') continue; const txt = obra && z > .8 ? `${t}, ${Math.round(v.largo)} m` : t, W = c.measureText(txt).width; const orilla = g ? girado(-g, cam.x, cam.y)[0] - Math.min(w / 2 / Math.abs(Math.cos(g)), h / 2 / Math.abs(Math.sin(g))) / z : cam.x - w / 2 / z; let X = v.curva ? a - W / 2 : Math.max(a + 5, Math.min(orilla + 14 / z, b - W - 10));
    const pisa = () => escritos.some(e => e[3] === g && Math.abs(e[1] - y) < LETRA && X < e[0] + e[2] && e[0] < X + W); while (!v.curva && pisa() && X + W * 1.3 < b) X += W * .3; if (pisa()) continue;   // que no se pisen
    escritos.push([X, y, W, g]); alGiro(c, g, () => { c.strokeStyle = '#b8a988'; c.lineWidth = 3 / z; c.strokeText(txt, X, y + BAJO); c.fillStyle = '#25282a'; c.fillText(txt, X, y + BAJO) }) }
  E.vehiculos.forEach((_, i) => { if (pos[i] && !debajo[i]) dibujar(i) });
  senales(c, z);   // encima de los trenes, para que el que pasa no tape la del que espera
  if (ido) { const q = J.ExtremosIda(.5 * 9 * ido.t ** 2); ido.v.forEach((v, i) => dibujarVehiculo(c, v, q.slice(i * 4, i * 4 + 4), { z })) }
  if (obra?.que === 'curva') for (const q of sinUnir().flatMap(b => [b.punta, enfrente(b)])) { c.strokeStyle = '#e87722'; c.lineWidth = 3 / z; c.beginPath(); c.arc(...q, 13 / z, 0, 7); c.stroke() }
  if (obra?.plan) { const { error, lineas } = obra.plan; c.lineCap = c.lineJoin = 'round'; c.strokeStyle = error ? '#d11f1cdd' : obra.que === 'quitar' ? '#e87722dd' : '#1d9b4bdd'; c.lineWidth = Math.max(2.4, 4 / z); for (const l of lineas ?? []) { c.beginPath(); trozos(l).forEach(([a, b, x, y], i) => { if (!i) c.moveTo(a, b); c.lineTo(x, y) }); c.stroke() } if (error) { const [x, y] = enMetros(...obra.a); c.font = `700 ${14 / z}px Barlow,sans-serif`; c.textAlign = 'center'; c.lineWidth = 5 / z; c.strokeStyle = '#a81a18'; c.strokeText(error, x, y - 26 / z); c.fillStyle = '#fff'; c.fillText(error, x, y - 26 / z) } }
  if (obra?.plan?.lineas) { const [x, y] = enMetros(...obra.a); c.save(); c.setTransform(dpr, 0, 0, dpr, 0, 0); rotuloDeObra(c, (x - cam.x) * z + w / 2, (y - cam.y) * z + h / 2); c.restore() }
  if (vel < .01 && !obra) for (const [x, y] of enganches()) { c.beginPath(); c.arc(x, y, Math.max(.6, 4.5 / z), 0, 7); c.fillStyle = '#fff'; c.fill(); c.strokeStyle = '#25282a'; c.lineWidth = 1.5 / z; c.stroke() }
  if (cursor && !dedos.size && !obra) ficha(...cursor);
  mapa();
}
const rotulo = (c, t, x, y, f = '700 14px Barlow,sans-serif', al = 'center', borde = 4) => { c.font = f; c.textAlign = al; c.lineJoin = 'round'; c.lineWidth = borde; c.strokeStyle = '#ffffffd9'; c.strokeText(t, x, y); c.fillStyle = '#25282a'; c.fillText(t, x, y) };
/** Lo que se dibuja encima de la vista en 3D: nombres, agujas, enganches y obras. */
function encima() {
  const dpr = Math.min(2, devicePixelRatio || 1), w = ancho(), h = alto(), cv = ctx.canvas, c = ctx, m = E3.cam;
  if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr) }
  c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, w, h); if (E3.fija?.mira) return mapa();   // en la cabina, las marcas se verían a través de las paredes
  const dentro = p => p && p[0] > -20 && p[0] < w + 20 && p[1] > -20 && p[1] < h + 20;
  if (obra) { c.fillStyle = '#25282a66'; if (escala() > 2.2) for (const q of puntosALaVista()) { const p = P3(...q, .05); if (dentro(p)) c.fillRect(p[0] - 1.5, p[1] - 1.5, 3, 3) } }
  const dichos = [], zonas = [];   // los rótulos de las zonas ya puestos, para que los demás no los pisen
  if (vias.mundo && !E3.fija) for (const v of vias.mundo.zonas) {
    const [a, b, d, e] = enSuelo(v);
    if (obra) { c.strokeStyle = '#fffc'; c.lineWidth = 2; c.setLineDash([8, 6]); for (const [p, q, r, s] of [[a, b, d, b], [d, b, d, e], [d, e, a, e], [a, e, a, b]]) for (let i = 0; i < 6; i++) { const m = P3(p + (r - p) * i / 6, q + (s - q) * i / 6), n = P3(p + (r - p) * (i + 1) / 6, q + (s - q) * (i + 1) / 6); if (m && n) { c.beginPath(); c.moveTo(m[0], m[1]); c.lineTo(n[0], n[1]); c.stroke() } } c.setLineDash([]) }
    const p = P3((a + d) / 2, (b + e) / 2, 42); if (dentro(p) && p[2] > 160) zonas.push([p, v]);
  }
  for (const [p, v] of zonas.sort((a, b) => a[0][2] - b[0][2])) {   // la más cercana manda
    const pide = p[2] < 1500 && encargo(v); if (dichos.some(q => Math.abs(q[0] - p[0]) < 170 && Math.abs(q[1] - p[1]) < 38)) continue; dichos.push(p);
    rotulo(c, v.nombre, p[0], p[1], '700 18px Barlow,sans-serif'); if (pide) rotulo(c, pide, p[0], p[1] + 19, '600 15px Barlow,sans-serif');
  }
  if (!obra && !E3.fija) for (const e of E.estaciones) { const m = medio(vias.objetos[e.edificio].huella[0]), p = P3(...m, 9); if (!dentro(p) || p[2] > 1100) continue; for (const q of dichos) if (Math.abs(q[0] - p[0]) < 190 && p[1] > q[1] - 20 && p[1] < q[1] + 38) p[1] = q[1] + 38; rotulo(c, letrero(e), p[0], p[1], '700 15px Barlow,sans-serif') }
  const W = w / escala();
  const puestos = []; if (!E3.fija) for (const [t, a, b, y, v, g] of NOMBRES) { if (b - a < 40.6 && !obra && v.id === 'cabecera') continue; let x = v.curva ? a : Math.max(a + 8, Math.min(girado(-(g ?? 0), m.x, m.z)[0] - W * .3 * Math.cos(g), b - 40)), p; const l = obra ? 62 : 34;
    for (let n = 0; n < 12 && (p = P3(...girado(g, x, y + 1.75), v.curva ? altoEn(v, v.largo / 2) : 0)) && puestos.some(q => Math.abs(q[0] - p[0]) < 2 * l && Math.abs(q[1] - p[1]) < 17); n++) x += W * .05;   // que no se pisen
    if (dentro(p) && p[2] < (obra ? 1200 : v.curva ? 900 : 420)) { puestos.push(p); rotulo(c, obra ? `${t}, ${Math.round(v.largo)} m` : t, p[0], p[1] + 4) } }
  for (const k in DESVIOS) {
    const D = DESVIOS[k], p = P3(...D.marca, 1.2); if (!dentro(p) || p[2] > 420) continue; const [id, ext] = E.agujas[k] ? D.desviada : D.recta, g = GEO[id], q = punto(g, ext === 'A' ? 24 : g.l - 24), A = P3(D.x, D.y, 0), B = P3(...q, 0), R = Math.max(8, Math.min(15, 900 / p[2])), an = A && B ? Math.atan2(B[1] - A[1], B[0] - A[0]) : 0;
    c.fillStyle = '#25282a'; c.strokeStyle = '#fff'; c.lineWidth = 1.5; c.beginPath(); c.arc(p[0], p[1], R, 0, 7); c.fill(); c.stroke(); c.save(); c.translate(p[0], p[1]); c.rotate(an); c.fillStyle = E.reservadas.includes(k) ? RESERVADA : ACTIVO; c.beginPath(); c.moveTo(R * .7, 0); c.lineTo(-R * .4, -R * .55); c.lineTo(-R * .4, R * .55); c.fill(); c.restore();
  }
  // Una señal vista por detrás no enseña su luz: se pinta un punto encima. A las blancas no, que se confundiría con el de soltar vagones.
  if (!obra && !E3.fija) vias.senales.forEach(([x, y, rumbo, alta], i) => {
    const p = P3(x, y, alta ? 2.8 : .55); if (E.senales[i] && !alta || !dentro(p) || p[2] > 320 || !E3.porDetras(x, y, rumbo)) return; const R = Math.max(2.6, Math.min(5.5, 420 / p[2]));
    c.fillStyle = '#25282a'; c.beginPath(); c.arc(p[0], p[1], R + 1.3, 0, 7); c.fill(); c.fillStyle = colorDe(E.senales[i], alta); c.beginPath(); c.arc(p[0], p[1], R, 0, 7); c.fill();
  });
  if (!obra) E.vehiculos.forEach((v, i) => {
    if (!pos[i]) return; const x = (pos[i][0] + pos[i][2]) / 2, y = (pos[i][1] + pos[i][3]) / 2, p = (v.loco || (op.marcas && v.sirve)) && P3(x, y, (v.loco ? 5.6 : 5.2) + pos[i].h); if (!dentro(p) || p[2] > 420) return;
    if (v.loco) { if (p[2] < 260 && !E3.fija) { rotulo(c, corto(v.nombre), p[0], p[1]); if (v.id === E.conducida) { c.fillStyle = '#25282a'; c.strokeStyle = '#fff'; c.lineWidth = 3; c.beginPath(); c.moveTo(p[0] - 7, p[1] + 5); c.lineTo(p[0] + 7, p[1] + 5); c.lineTo(p[0], p[1] + 14); c.closePath(); c.stroke(); c.fill() } } }
    else { const R = Math.max(7, Math.min(12, 900 / p[2])); c.fillStyle = ACTIVO; c.strokeStyle = '#25282a'; c.lineWidth = 1.5; c.beginPath(); c.arc(p[0], p[1], R, 0, 7); c.fill(); c.stroke(); c.fillStyle = '#25282a'; c.font = `700 ${R * 1.45}px Barlow,sans-serif`; c.textAlign = 'center'; c.fillText(v.sirve, p[0], p[1] + R * .52) }
  });
  if (vel < .01 && !obra) for (const [x, y, , , h] of enganches()) { const p = P3(x, y, 1.1 + h); if (!dentro(p) || p[2] > 300) continue; c.beginPath(); c.arc(p[0], p[1], 5, 0, 7); c.fillStyle = '#fff'; c.fill(); c.strokeStyle = '#25282a'; c.lineWidth = 1.5; c.stroke() }
  if (obra?.que === 'curva') for (const q of sinUnir().flatMap(b => [b.punta, enfrente(b)])) { const p = P3(...q, 1); if (!dentro(p)) continue; c.strokeStyle = '#e87722'; c.lineWidth = 3; c.beginPath(); c.arc(p[0], p[1], 14, 0, 7); c.stroke() }
  if (obra?.plan) {
    const { error, lineas, huella, anden } = obra.plan; c.lineCap = 'round'; c.lineJoin = 'round'; c.strokeStyle = error ? '#d11f1cdd' : obra.que === 'quitar' ? '#e87722dd' : '#1d9b4bdd'; c.lineWidth = Math.max(4, 2.4 * escala());
    const suya = { altos: obra.plan.altos, largo: obra.plan.largo }; let va = 0;
    for (const [ax, ay, bx, by] of (lineas ?? []).flatMap(trozos)) { const l = Math.hypot(bx - ax, by - ay), n = CUESTAS || suya.altos ? Math.ceil(l / 27) : 1, de = va; va += l; let a = P3(ax, ay, altoEn(suya, de)); for (let i = 1; i <= n; i++) { const b = P3(ax + (bx - ax) * i / n, ay + (by - ay) * i / n, altoEn(suya, de + l * i / n)); if (a && b) { c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.stroke() } a = b } }
    c.lineWidth = 2; for (const h of [...huella ?? [], ...anden ? [anden] : []]) { const e = esquinas(h).map(([x, y]) => E3.aPantalla(x, y)); if (e.every(q => q)) { c.beginPath(); e.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); c.closePath(); c.stroke() } }
    if (lineas) { const p = P3(...enMetros(...obra.a)); if (p) rotuloDeObra(c, p[0], p[1]) }
    if (error) { const p = P3(...enMetros(...obra.a)); if (p) { c.font = '700 15px Barlow,sans-serif'; c.textAlign = 'center'; const l = c.measureText(error).width / 2 + 10, x = Math.max(l, Math.min(w - l, p[0])); c.lineWidth = 6; c.strokeStyle = '#a81a18'; c.strokeText(error, x, p[1] - 34); c.fillStyle = '#fff'; c.fillText(error, x, p[1] - 34) } }
  }
  if (cursor && !dedos.size && !obra) ficha(...cursor);
  mapa();
}
function catenaria(c, g, z) {   // el hilo y sus postes; al construir se ve más
  camino(c, g); c.strokeStyle = obra ? '#2f8fe0' : '#2b5f86aa'; c.lineWidth = obra ? Math.max(.8, 1.5 / z) : .25; c.stroke(); if (obra || z < 2) return;
  c.fillStyle = '#4a5358'; for (let s = 14; s < g.l; s += 40.5) { const [x, y] = punto(g, s), [p, q] = punto(g, s - 1), an = Math.atan2(y - q, x - p), a = an > 1.58 ? an - Math.PI : an < -1.58 ? an + Math.PI : an; c.save(); c.translate(x, y); alGiro(c, a, () => { c.fillRect(-.3, -2.6, .6, .7); c.fillRect(-.1, -2, .2, 2) }); c.restore() }
}
/** La cuadrícula en la que se está construyendo, y sus puntos que caen a la vista. */
const mallaDeObra = () => obra.plan && obra.a ? mallaDe(obra.a[0]) : obra.que === 'edificio' ? giroCasa : 0;
function puntosALaVista() {
  const k = mallaDeObra(), e = [[0, 0], [ancho(), 0], [0, alto()], [ancho(), alto()]].map(q => aCuadricula(...q, k)), xs = e.map(q => q[0]), fs = e.map(q => q[1]), r = [];
  for (let x = Math.min(...xs); x <= Math.max(...xs); x++) for (let f = Math.min(...fs); f <= Math.max(...fs); f++) { if (!k && [vias.salida, vias.llegada].some(b => b && f === b.fila && (x - b.protegida_desde_x) * (b.x - b.protegida_desde_x) > 0)) continue; const p = enMetros(x, f); if (!k || (p[0] >= T.x0 && p[0] <= T.x1 && p[1] >= T.y0 && p[1] <= T.y1)) r.push(p) }
  return r;
}
function cuadricula(c, z) {
  const r = Math.max(.4, 1.6 / z); c.fillStyle = '#25282a55'; if (z > 2.2) for (const [a, b] of puntosALaVista()) c.fillRect(a - r / 2, b - r / 2, r, r);
  c.strokeStyle = '#25282a88'; c.lineWidth = 1 / z; c.setLineDash([6 / z, 4 / z]); c.strokeRect(T.x0 - 5, T.y0 - 7, T.x1 - T.x0 + 10, T.y1 - T.y0 + 14); c.setLineDash([]);
}
function ficha(px, py) {   // qué es el vehículo que hay bajo el ratón o el último toque
  const i = vehiculoEn(px, py); if (i < 0) return;
  const v = E.vehiculos[i], dpr = Math.min(2, devicePixelRatio || 1), c = ctx, t = [v.loco || v.plazas ? v.nombre : v.carga[0].toUpperCase() + v.carga.slice(1), (v.plazas ? `${v.viajeros} viajeros en ${v.plazas} plazas. ` : v.loco ? '' : v.nombre + '. ') + Math.round(v.masa) + ' t']; c.setTransform(dpr, 0, 0, dpr, 0, 0); c.textAlign = 'left';
  c.font = '500 14px Barlow,sans-serif'; const w2 = c.measureText(t[1]).width; c.font = '700 16px Barlow,sans-serif'; const w = Math.max(w2, c.measureText(t[0]).width) + 24, x = Math.max(8, Math.min(ancho() - w - 8, px - w / 2)), y = py > 90 ? py - 74 : py + 24;
  c.fillStyle = '#25282a'; c.beginPath(); c.roundRect(x, y, w, 52, 5); c.fill(); c.fillStyle = '#fff'; c.fillText(t[0], x + 12, y + 22); c.font = '500 14px Barlow,sans-serif'; c.fillText(t[1], x + 12, y + 41);
}
function mapa() {
  const cv = mtx.canvas, dpr = Math.min(2, devicePixelRatio || 1), w = cv.clientWidth, h = cv.clientHeight; if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr) }
  const k = w / (PL.x1 - PL.x0 + 24), c = mtx; c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, w, h); c.setTransform(dpr * k, 0, 0, dpr * k, dpr * k * (12 - PL.x0), dpr * k * (6 - PL.y0));
  if (RIO) { c.lineCap = 'butt'; c.strokeStyle = '#4a93b0'; c.lineWidth = Math.max(17, 2 / k); c.stroke(RIO.linea) }
  for (const v of vias.mundo?.zonas ?? []) { const [a, b, d, e] = enSuelo(v); c.fillStyle = COLOR_ZONA[v.tipo] + 'aa'; c.fillRect(a, b, d - a, e - b) }
  c.strokeStyle = '#8b9194'; c.lineWidth = 1 / k; for (const g of Object.values(GEO)) { camino(c, g); c.stroke() }
  if (!obra) caminos(c, 2 / k); c.lineCap = 'butt'; c.fillStyle = '#fff'; for (const o of vias.objetos) if (o.anden) { const [a, b, d, e, g] = o.anden, y = (b + e) / 2; rellenar(c, [a, y - 1.2 / k, d, y + 1.2 / k, g]) }
  E.vehiculos.forEach((v, i) => { const p = pos[i]; if (!p) return; const d = Math.hypot(p[2] - p[0], p[3] - p[1]) || 1, u = 1 / d; c.beginPath(); c.moveTo(p[0] + (p[2] - p[0]) * u, p[1] + (p[3] - p[1]) * u); for (const q of p.puntos.slice(1, -1)) c.lineTo(...q); c.lineTo(p[2] - (p[2] - p[0]) * u, p[3] - (p[3] - p[1]) * u); if (op.marcas && v.sirve) { c.strokeStyle = ACTIVO; c.lineWidth = 4.4 / k; c.stroke() } c.strokeStyle = v.loco ? v.id === E.conducida ? '#fff' : '#e8504d' : v.plazas ? '#9ec9ec' : clase(v.mercancia, v.subtipo); c.lineWidth = 2.8 / k; c.stroke() });
  c.strokeStyle = '#fff9'; c.lineWidth = 1 / k; const [CX, CY] = en3d ? [E3.cam.x, E3.cam.z] : [cam.x, cam.y], W = ancho() / escala(), H = en3d ? alto() / escala() / Math.max(.3, Math.sin(E3.fija ? .3 : E3.cam.alto)) : alto() / cam.z; const x0 = Math.max(PL.x0 - 10, CX - W / 2), x1 = Math.min(PL.x1 + 10, CX + W / 2), y0 = Math.max(PL.y0 - 4, CY - H / 2), y1 = Math.min(PL.y1 + 4, CY + H / 2); if (x1 > x0 && y1 > y0) c.strokeRect(x0, y0, x1 - x0, y1 - y0);
}

// ---- arranque
function empezar() { ido = null; refrescar(); const i = E.vehiculos.findIndex(v => v.id === E.conducida); if (pos[i]) ir(pos[i][0] + (en3d ? 10 : 80), pos[i][1]); seguir = true; guardar() }
function nueva(conMundo) { E3?.limpiar(); if (conMundo) J.NuevaEnMundo(alAzar()); else J.Nueva(alAzar()); trazar(); comenzar() }
function medidas() { const a = PL.x1 - PL.x0 + 24, b = PL.y1 - PL.y0 + 12; $('mapa').style.aspectRatio = `${a} / ${b}`; $('mapa').style.setProperty('--ancho', Math.round(Math.min(560, 165 * a / b)) + 'px') }
function comenzar() { inicioPedido = J.Guardar(); escribir('inicio', inicioPedido); empezar() }
try {
  let total = 0, hechos = 0;
  const rt = await dotnet.withConfig({ maxParallelDownloads: 8 }).withModuleConfig({ onDownloadResourceProgress: (a, b) => { hechos = a; total = b; $('barra').style.width = 100 * hechos / Math.max(1, total) + '%'; $('cargaTexto').textContent = `Cargando el juego: ${hechos} de ${total} piezas` } }).create();
  const cfg = rt.getConfig(); await rt.runMain(cfg.mainAssemblyName, []);
  J = (await rt.getAssemblyExports(cfg.mainAssemblyName)).Trenes.Prototipo.Puente;
  silencio(!op.sonido);
  cam.z = Math.max(3, Math.min(6, ancho() / 230));
  const g = leer('partida', null); inicioPedido = leer('inicio', null);
  const semilla = 1 + Math.floor(Math.random() * 2e9), seguida = g && J.Cargar(g), rescatada = g && !seguida && J.Rescatar(g, semilla);
  if (!seguida && !rescatada) J.Nueva(semilla);
  J.Gastan(op.gastan); casas = JSON.parse(J.Construcciones()); trazar(); if (seguida) empezar(); else comenzar();
  const sin3d = op.vista !== 'plano' && await abrir3d();
  $('aviso').className = ''; listo = true; $('carga').hidden = true;
  if (sin3d) aviso(sin3d, true);
  if (rescatada) abrir('<h2>El juego ha cambiado</h2><p>Ahora los vagones llegan en trenes, tú eliges dónde dejarlos y puedes construir tus propias vías. Conservas las estrellas y el nivel, con un pedido nuevo.</p><div class="fila"><button class="p" data-c>Seguir</button></div>');
  else if (!seguida) { primera = true; elegirMundo() }
} catch (e) { $('cargaTexto').textContent = `No se ha podido cargar el juego. Recarga la página para volver a probar. Detalle: ${e?.message ?? e}`; console.error(e) }
requestAnimationFrame(cuadro);
