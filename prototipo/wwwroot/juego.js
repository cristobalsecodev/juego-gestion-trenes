import { dotnet } from './motor/dotnet.js';
import { dibujarVehiculo, COLOR } from './dibujo.js';
import { sonar, motor, silencio } from './sonido.js';

const $ = i => document.getElementById(i);
const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const leer = (k, d) => { try { return JSON.parse(localStorage.getItem('trenes.' + k)) ?? d } catch { return d } };
const escribir = (k, v) => { try { localStorage.setItem('trenes.' + k, JSON.stringify(v)) } catch { } };

// ---- forma de las vías. Las distancias son las del patio; solo se separan más de lo real (18 m y no 4,50) para que se vean bien.
const PASO = 18, y = n => n * PASO;
let x1, DX, FORMA, DESVIOS, GEO, TOPERAS, NOMBRES;
function trazar(L) {   // L: metros de cada tramo
  x1 = L.mango; DX = Math.sqrt(L.e2 ** 2 - PASO ** 2);
  const x5 = x1 + L.v1, x6 = x5 + L.cabecera, x = n => x1 + n * DX, fin = { v3: x(2) + L.v3, v4: x(3) + L.v4, v5: x(4) + L.v5 - L.e2, ap: x6 - DX - (L.apartadero - L.e2) };
  FORMA = {
    mango: [[0, 0], [x1, 0]], v1: [[x1, 0], [x5, 0]], cabecera: [[x5, 0], [x6, 0]], linea: [[x6, 0], [x6 + L.linea, 0]],
    e1: [[x1, 0], [x(1), y(1)]], e2: [[x(1), y(1)], [x(2), y(2)]], e3: [[x(2), y(2)], [x(3), y(3)]],
    v2: [[x(1), y(1)], [x5 - DX, y(1)], [x5, 0]], v3: [[x(2), y(2)], [fin.v3, y(2)]], v4: [[x(3), y(3)], [fin.v4, y(3)]],
    v5: [[x(3), y(3)], [x(4), y(4)], [fin.v5, y(4)]], apartadero: [[fin.ap, -PASO], [x6 - DX, -PASO], [x6, 0]],
  };
  GEO = Object.fromEntries(Object.entries(FORMA).map(([k, p]) => [k, lineal(p)]));
  DESVIOS = { d1: [x1, 0, 'v1', 'e1'], d2: [x(1), y(1), 'e2', 'v2'], d3: [x(2), y(2), 'e3', 'v3'], d4: [x(3), y(3), 'v5', 'v4'], d5: [x5, 0, 'v1', 'v2'], d6: [x6, 0, 'cabecera', 'apartadero'] };
  TOPERAS = [[-1, 0], [fin.v3 + 1, y(2)], [fin.v4 + 1, y(3)], [fin.v5 + 1, y(4)], [fin.ap - 1, -PASO]];
  NOMBRES = [['Vía 1, salida', 0, 0], ['Vía 2, llegada', 0, y(1)], ['Vía 3', 0, y(2)], ['Vía 4', 0, y(3)], ['Vía 5', 0, y(4)], ['Mango', 60, 13], ['Apartadero', fin.ap - 70, -PASO + 6], ['Salida', x6 + 65, 0]];
}
const lineal = pts => { const d = [0]; for (let i = 1; i < pts.length; i++) d.push(d[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])); return { pts, d, l: d[d.length - 1] } };
const punto = (g, f) => { const s = Math.max(0, Math.min(1, f)) * g.l; let i = 1; while (i < g.d.length - 1 && s > g.d[i]) i++; const u = (s - g.d[i - 1]) / (g.d[i] - g.d[i - 1]), a = g.pts[i - 1], b = g.pts[i]; return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u] };

// ---- estado
let J, tramos, E, pos = [], libre = -1, vel = 0, listo = false;
let hacia = 0, rapidez = 30, op = { ayuda: true, ritmo: 4, sonido: true, marcas: true, ...leer('opciones', {}) };
let cam = { x: 180, y: 20, z: 3 }, seguir = true, ido = null, inicioPedido = null, tAviso = 0, cursor = null;
const ctx = $('vista').getContext('2d'), mtx = $('mapa').getContext('2d');

const aviso = (t, mal) => { $('aviso').textContent = t; $('aviso').className = 'si' + (mal ? ' mal' : ''); clearTimeout(tAviso); tAviso = setTimeout(() => $('aviso').className = '', 2500 + t.length * 45) };
const guardar = () => escribir('partida', J.Guardar());
const loco = () => E.vehiculos.find(v => v.id === E.conducida);
const clase = (m, s) => COLOR[s] ?? COLOR[m] ?? '#888';
const ORDEN = { Libre: 'En cualquier orden', PorGrupos: 'Los de cada mercancía, seguidos', Exacto: 'En este orden, desde la locomotora de línea' };

function refrescar() {
  E = JSON.parse(J.Estado()); colocar(J.Avanzar(0));
  const p = E.pedido;
  $('pedido').innerHTML = p ? `<h1>Tren para ${esc(p.destino)}</h1><p>${ORDEN[p.orden]}. Se forma en la vía 1.${E.sobran ? ` Sobran ${E.sobran} en la vía 1.` : ''}</p><div class="lineas">${p.lineas.map((l, i) => `<span class="${l.hay === l.cantidad ? 'ok' : ''}"><i style="background:${clase(l.mercancia, l.subtipo)}">${i + 1}</i>${l.cantidad} de ${esc(l.nombre)}${l.hay ? ` (hay ${l.hay})` : ''}</span>`).join('')}</div>` : '<h1>El apartadero está ocupado</h1><p>Déjalo libre para que llegue la locomotora del siguiente pedido.</p>';
  $('marcador').innerHTML = `<b>★ ${E.estrellas}</b>Nivel ${E.nivel}, tren ${E.cumplidos + 1}`;
  const l = loco();
  $('loco').textContent = l?.maniobras ? 'Llevar la de línea' : 'Llevar la de maniobras';
}

// ---- órdenes
function mover(h) {
  if (!listo || !$('dialogo').hidden) h = 0;
  if (h) cursor = null;
  if (h && !hacia) { seguir = true; $('seguir').ariaPressed = 'true' }
  hacia = h; J?.Marcha(h, rapidez, op.ayuda);
  $('izq').classList.toggle('on', h < 0); $('der').classList.toggle('on', h > 0);
}
function aguja(id) { if (J.Aguja(id)) sonar('aguja'); else aviso('No se puede mover la aguja: hay un vehículo encima.', true); refrescar(); guardar() }
function ruta(v) { const mal = J.Ruta(v); sonar('aguja'); if (mal) aviso('Alguna aguja tiene un vehículo encima. Apártalo y vuelve a probar.', true); refrescar(); guardar() }
function soltar(a, b) { if (J.Soltar(a, b)) { sonar('soltar'); aviso('Vagones sueltos.') } else aviso('Para soltar, el tren tiene que estar parado.', true); refrescar(); guardar() }
function conducir(id) { if (J.Conducir(id)) { refrescar(); seguir = true; $('seguir').ariaPressed = 'true'; aviso('Llevas la ' + loco().nombre + '.') } else aviso('Primero para el tren.', true) }
function otraLoco() { const o = E.vehiculos.find(v => v.loco && v.id !== E.conducida); if (o) conducir(o.id) }
function salida() {
  mover(0);
  const antes = E, donde = pos.slice(), tren = new Set(); // para ver salir el tren, que las reglas ya habrán quitado
  const l = E.vehiculos.findIndex(v => v.id === E.pedido?.locomotora);
  if (l >= 0) E.vehiculos.forEach((v, i) => v.corte === E.vehiculos[l].corte && tren.add(i));
  const faltas = J.DarSalida();
  if (faltas) { aviso(faltas, true); sonar('mal'); refrescar(); guardar(); return }
  ido = { t: 0, v: [...tren].map(i => [antes.vehiculos[i], donde[i]]) };
  const n = 1 + (antes.fallos === 0) + (antes.golpes === 0);
  refrescar(); sonar('silbato'); inicioPedido = J.Guardar(); escribir('inicio', inicioPedido);
  const man = E.vehiculos.find(v => v.maniobras); if (man) { J.Conducir(man.id); refrescar() } guardar();
  cam.x = x1 + 400; seguir = false;
  setTimeout(() => abrir(`<div class="est" aria-label="${n} de 3 estrellas"><b>${'★'.repeat(n)}</b>${'★'.repeat(3 - n)}</div><h2>El tren sale para ${esc(antes.pedido.destino)}</h2><p>${antes.fallos ? 'Hubo que corregirlo antes de salir.' : 'Bien a la primera.'} ${antes.golpes ? `Golpes: ${antes.golpes}.` : 'Sin un solo golpe.'}</p><p>Han llegado vagones nuevos y otra locomotora.</p><div class="fila"><button class="p" data-c>Siguiente pedido</button></div>`, () => { seguir = true; $('seguir').ariaPressed = 'true' }), 3800);
}

// ---- diálogos
let alCerrar = null;
function abrir(html, fin) { mover(0); alCerrar = fin; const d = $('dialogo'); d.innerHTML = html; d.hidden = false; d.querySelector('[data-c]')?.focus({ preventScroll: true }); d.scrollTop = 0 }
function cerrar() { $('dialogo').hidden = true; const f = alCerrar; alCerrar = null; f?.() }
const AYUDA = `<h2>Cómo se juega</h2><ol><li><b>Muévete</b> manteniendo pulsado ◀ o ▶, o las flechas del teclado. Al soltar, frena.</li><li><b>Elige la vía</b> con los botones de abajo, o toca las agujas una a una.</li><li><b>Engancha</b> acercándote despacio: al tocar un vagón, queda unido.</li><li><b>Suelta</b> tocando el punto blanco que hay entre dos vagones, con el tren parado.</li><li><b>Lleva a la vía 1</b> los vagones del pedido. Los que sirven llevan un borde amarillo y el número de su mercancía en el pedido.</li><li><b>Para acabar</b>, suelta la locomotora de maniobras. Con la de línea, sal del apartadero hasta pasar la aguja, elige «vía 1», retrocede hasta enganchar y da la salida.</li></ol>`;
function menu() {
  const c = (k, t) => `<label><input type="checkbox" id="op-${k}" ${op[k] ? 'checked' : ''}>${t}</label>`;
  abrir(AYUDA + `<h2>Opciones</h2>${c('ayuda', 'Frenar solo al acercarse a vagones y topes')}${c('marcas', 'Marcar los vagones que sirven')}${c('sonido', 'Sonido')}
  <p>Ritmo del tiempo</p><div class="fila" style="margin-top:0">${[1, 2, 4].map(r => `<button data-r="${r}" aria-pressed="${op.ritmo === r}">${{ 1: 'Real', 2: 'Rápido', 4: 'Muy rápido' }[r]}</button>`).join('')}</div>
  <div class="fila"><button class="p" data-c>Jugar</button><button data-a="repetir">Repetir este pedido</button><button data-a="nueva">Partida nueva</button></div>`);
}
$('dialogo').addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.c !== undefined) cerrar();
  if (b.dataset.r) { op.ritmo = +b.dataset.r; escribir('opciones', op); $('dialogo').querySelectorAll('[data-r]').forEach(o => o.ariaPressed = String(o === b)) }
  if (b.dataset.a === 'repetir') { if (inicioPedido && J.Cargar(inicioPedido)) { cerrar(); empezar() } }
  if (b.dataset.a === 'nueva') { if (b.dataset.si) { cerrar(); nueva() } else { b.dataset.si = 1; b.textContent = 'Borrar esta y empezar' } }
});
$('dialogo').addEventListener('change', e => { const k = e.target.id.slice(3); if (k in op) { op[k] = e.target.checked; escribir('opciones', op); silencio(!op.sonido) } });

// ---- cámara y puntero
const ancho = () => $('vista').clientWidth, alto = () => $('vista').clientHeight;
const aMundo = (px, py) => [(px - ancho() / 2) / cam.z + cam.x, (py - alto() / 2) / cam.z + cam.y];
const zoom = (f, px = ancho() / 2, py = alto() / 2) => { const [a, b] = aMundo(px, py); cam.z = Math.max(Math.min(1, ancho() / 800), Math.min(9, cam.z * f)); if (!seguir) { const [c, d] = aMundo(px, py); cam.x += a - c; cam.y += b - d } };
function tocable(px, py) {   // lo que hay bajo el dedo: enganche, aguja o locomotora
  const [mx, my] = aMundo(px, py), r = Math.max(5, 20 / cam.z); let mejor = null, dm = r;
  const prueba = (x, y, o, f = 1) => { const d = Math.hypot(mx - x, my - y) * f; if (d < dm) { dm = d; mejor = o } };
  if (vel < .01) enganches().forEach(([x, y, a, b]) => prueba(x, y, { soltar: [a, b] }, 1.2));
  for (const k in DESVIOS) { const [x, y] = marca(k); prueba(x, y, { aguja: k }) }
  E.vehiculos.forEach((v, i) => { if (v.loco && v.id !== E.conducida && pos[i]) prueba((pos[i][0] + pos[i][2]) / 2, (pos[i][1] + pos[i][3]) / 2, { loco: v.id }, .9) });
  return mejor;
}
const enganches = () => E.enganches.map(([a, b]) => {   // el punto medio entre los dos extremos más cercanos
  const p = pos[E.vehiculos.findIndex(v => v.id === a)], q = pos[E.vehiculos.findIndex(v => v.id === b)]; let m = null, dm = 1e9;
  for (const i of [0, 2]) for (const j of [0, 2]) { const d = Math.hypot(p[i] - q[j], p[i + 1] - q[j + 1]); if (d < dm) { dm = d; m = [(p[i] + q[j]) / 2, (p[i + 1] + q[j + 1]) / 2, a, b] } }
  return m;
});
const marca = k => { const [x, y] = DESVIOS[k]; return k === 'd5' || k === 'd6' ? [x, y + 7] : [x - 2, y + 8] };

const dedos = new Map(); let arrastre = null;
const V = $('vista');
V.addEventListener('pointerdown', e => { V.setPointerCapture(e.pointerId); dedos.set(e.pointerId, [e.offsetX, e.offsetY]); arrastre = { x: e.offsetX, y: e.offsetY, mov: dedos.size > 1 } });
V.addEventListener('pointermove', e => {
  if (!listo) return;
  if (!dedos.has(e.pointerId)) { cursor = [e.offsetX, e.offsetY]; V.classList.toggle('click', !!tocable(...cursor)); return }
  const a = dedos.get(e.pointerId), b = [e.offsetX, e.offsetY];
  if (dedos.size === 2) { const o = [...dedos].find(([i]) => i !== e.pointerId)[1]; zoom(Math.hypot(b[0] - o[0], b[1] - o[1]) / Math.max(1, Math.hypot(a[0] - o[0], a[1] - o[1])), (b[0] + o[0]) / 2, (b[1] + o[1]) / 2) }
  else if (arrastre.mov || Math.hypot(b[0] - arrastre.x, b[1] - arrastre.y) > 8) { arrastre.mov = true; seguir = false; $('seguir').ariaPressed = 'false'; cam.x -= (b[0] - a[0]) / cam.z; cam.y -= (b[1] - a[1]) / cam.z }
  dedos.set(e.pointerId, b);
});
const fin = e => {
  if (dedos.delete(e.pointerId) && e.type === 'pointerup' && listo && !arrastre.mov) { const o = tocable(e.offsetX, e.offsetY); if (o?.aguja) aguja(o.aguja); else if (o?.soltar) soltar(...o.soltar); else if (o?.loco) conducir(o.loco); cursor = [e.offsetX, e.offsetY] }
};
V.addEventListener('pointerup', fin); V.addEventListener('pointercancel', fin);
V.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') cursor = null });
V.addEventListener('wheel', e => { e.preventDefault(); zoom(Math.exp(-e.deltaY * .0015), e.offsetX, e.offsetY) }, { passive: false });
$('mapa').addEventListener('pointerdown', e => { const k = LMAPA / $('mapa').clientWidth; seguir = false; $('seguir').ariaPressed = 'false'; cam.x = e.offsetX * k - 10; cam.y = 25 });
$('mas').onclick = () => zoom(1.35); $('menos').onclick = () => zoom(1 / 1.35);
$('seguir').onclick = () => { seguir = !seguir; $('seguir').ariaPressed = String(seguir) };
for (const [id, h] of [['izq', -1], ['der', 1]]) {
  const b = $(id);
  b.addEventListener('pointerdown', e => { b.setPointerCapture(e.pointerId); mover(h) });
  for (const t of ['pointerup', 'pointercancel', 'lostpointercapture']) b.addEventListener(t, () => mover(0));
  b.addEventListener('contextmenu', e => e.preventDefault());
}
$('salida').onclick = () => listo && salida(); $('loco').onclick = () => listo && otraLoco(); $('menu').onclick = () => listo && menu();
$('vias').innerHTML = [['v1', '1'], ['v2', '2'], ['v3', '3'], ['v4', '4'], ['v5', '5'], ['apartadero', 'Apartadero']].map(([v, t]) => `<button data-v="${v}">${t}</button>`).join('');
$('vias').onclick = e => { const v = e.target.dataset.v; if (v && listo) ruta(v) };
const pintaVel = () => $('velocidades').innerHTML = [5, 15, 30].map(v => `<button data-k="${v}" aria-pressed="${v === rapidez}" aria-label="${v} kilómetros por hora">${v}</button>`).join('');
pintaVel(); $('velocidades').onclick = e => { if (e.target.dataset.k) { rapidez = +e.target.dataset.k; pintaVel(); if (hacia) mover(hacia) } };
addEventListener('keydown', e => {
  if (!$('dialogo').hidden) { if (e.key === 'Escape') cerrar(); return }
  if (e.repeat || !listo || e.ctrlKey || e.metaKey) { if (e.key.startsWith('Arrow')) e.preventDefault(); return }
  if (e.key === 'ArrowLeft') mover(-1); else if (e.key === 'ArrowRight') mover(1); else if (e.key >= '1' && e.key <= '5') ruta('v' + e.key); else if (e.key === 'l') otraLoco(); else return;
  e.preventDefault();
});
addEventListener('keyup', e => { if ((e.key === 'ArrowLeft' && hacia < 0) || (e.key === 'ArrowRight' && hacia > 0)) mover(0) });
addEventListener('blur', () => mover(0));
document.addEventListener('visibilitychange', () => { if (document.hidden && listo) { mover(0); guardar() } });

// ---- tiempo
// Van en el mismo orden que E.vehiculos: de cada uno, su extremo 2 y su extremo 1.
function colocar(r) {
  vel = r[0]; libre = r[1]; pos = [];
  for (let i = 2; i < r.length; i += 4) { const t = tramos[r[i]], u = tramos[r[i + 2]]; pos.push([...punto(GEO[t.id], r[i + 1] / t.largo), ...punto(GEO[u.id], r[i + 3] / u.largo)]) }
}
function avanzar(dt) {
  colocar(J.Avanzar(dt));
  const ev = J.Eventos();
  if (ev) {
    for (const e of ev.split(';')) {
      const [tipo, motivo, kmh] = e.split(':');
      if (tipo === 'Enganche') sonar('enganche'); else if (tipo !== 'Parada') { sonar('golpe'); aviso(`Golpe a ${Math.round(kmh)} km/h. Hasta 5 es suave.`, true) }
      else if (motivo === 'AgujaEnContra') aviso('La aguja está en contra. Cámbiala para seguir.'); else if (motivo === 'PiqueteOcupado') aviso('Un vehículo de la otra vía está demasiado cerca del desvío.', true);
      else if (motivo === 'SinCatenaria') aviso('Aquí se acaba la catenaria: una eléctrica no puede seguir.', true); else if (motivo === 'FinDeLinea') aviso('Fin de la playa. Para que el tren se vaya, da la salida.');
    }
    refrescar();
  }
}
let antes = 0, tEstado = 0, tGuardar = 0, dprAnt = 0;
function cuadro(t) {
  const real = Math.min(.1, (t - antes) / 1000 || 0); antes = t;
  if (listo) {
    if ($('dialogo').hidden && (hacia || vel > 0)) avanzar(real * op.ritmo);
    if ((tEstado += real) > .5) { tEstado = 0; if (vel > 0) refrescar() }
    if ((tGuardar += real) > 5) { tGuardar = 0; if (vel < .01 && !hacia) guardar() }
    if (ido && (ido.t += real) > 9) ido = null;
    $('vel').textContent = Math.round(vel) + ' km/h'; motor(vel, hacia);
    if (seguir) { const i = E.vehiculos.findIndex(v => v.id === E.conducida), p = pos[i]; if (p) { const k = 1 - Math.exp(-real * 5); cam.x += ((p[0] + p[2]) / 2 + hacia * ancho() / cam.z * .16 - cam.x) * k; cam.y += ((p[1] + p[3]) / 2 * .5 + 14 - cam.y) * k } }
    cam.x = Math.max(-20, Math.min(860, cam.x)); cam.y = Math.max(-60, Math.min(120, cam.y));
    pintar();
  }
  requestAnimationFrame(cuadro);
}

// ---- dibujo
const camino = (c, g) => { c.beginPath(); g.pts.forEach((p, i) => { if (!i) c.moveTo(...p); else if (i < g.pts.length - 1) { const n = g.pts[i + 1], a = Math.hypot(p[0] - g.pts[i - 1][0], p[1] - g.pts[i - 1][1]), b = Math.hypot(n[0] - p[0], n[1] - p[1]), r = 10; c.lineTo(p[0] - (p[0] - g.pts[i - 1][0]) * r / a, p[1] - (p[1] - g.pts[i - 1][1]) * r / a); c.quadraticCurveTo(...p, p[0] + (n[0] - p[0]) * r / b, p[1] + (n[1] - p[1]) * r / b) } else c.lineTo(...p) }) };
let suelo = null;
function hacerSuelo() { // el terreno se pinta una vez, a 2 píxeles por metro
  const s = suelo = document.createElement('canvas'), k = 2, c = s.getContext('2d'); s.width = 1200 * k; s.height = 420 * k; c.scale(k, k); c.translate(100, 160);
  let n = 7; const a = () => (n = n * 16807 % 2147483647) / 2147483647;
  c.fillStyle = '#8f9c5c'; c.fillRect(-100, -160, 1200, 420);
  for (let i = 0; i < 1500; i++) { c.fillStyle = ['#849253', '#99a666', '#7d8b4e'][i % 3]; c.beginPath(); c.ellipse(a() * 1200 - 100, a() * 420 - 160, 2 + a() * 7, 1 + a() * 3, 0, 0, 7); c.fill() }
  c.fillStyle = '#b8a988'; c.beginPath(); c.roundRect(-30, -34, 1200, 128, 14); c.fill();
  for (let i = 0; i < 5000; i++) { c.fillStyle = ['#a99a79', '#c6b897', '#9d8f70'][i % 3]; c.fillRect(-30 + a() * 1130, -34 + a() * 127, .5 + a(), .5 + a() * .7) }
  c.fillStyle = '#6e6f70'; c.fillRect(-100, 112, 1200, 13); c.fillStyle = '#d8d6cc'; for (let x = -100; x < 1100; x += 12) c.fillRect(x, 118.2, 6, .6);
  const nave = (x, y, w, h, col, t) => { c.fillStyle = '#0003'; c.fillRect(x + 4, y + 4, w, h); c.fillStyle = col; c.fillRect(x, y, w, h / 2); c.fillStyle = '#00000026'; c.fillRect(x, y + h / 2, w, h / 2); c.fillStyle = col; c.globalAlpha = .8; c.fillRect(x, y + h / 2, w, h / 2); c.globalAlpha = 1; c.strokeStyle = '#0002'; c.lineWidth = .5; for (let i = 4; i < w; i += 4) { c.beginPath(); c.moveTo(x + i, y); c.lineTo(x + i, y + h); c.stroke() } };
  nave(60, -72, 92, 28, '#b5583f'); nave(200, -64, 34, 20, '#8b9194'); nave(390, -78, 130, 34, '#9aa3a8'); nave(80, 42, 120, 30, '#7c868b'); nave(760, 36, 70, 40, '#b5583f');
  for (let i = 0; i < 190; i++) { const x = a() * 1200 - 100, arriba = a() < .5, y = arriba ? -90 - a() * 65 : 136 + a() * 110, r = 4 + a() * 5; c.fillStyle = '#0002'; c.beginPath(); c.arc(x + 2, y + 2.5, r, 0, 7); c.fill(); c.fillStyle = ['#4d6b35', '#5b7a3d', '#46612f'][i % 3]; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); c.fillStyle = '#ffffff18'; c.beginPath(); c.arc(x - r * .3, y - r * .3, r * .55, 0, 7); c.fill() }
  for (const k of Object.values(GEO)) { camino(c, k); c.lineCap = 'butt'; c.strokeStyle = '#8b8478'; c.lineWidth = 6.4; c.stroke() }
  for (const k of Object.values(GEO)) { camino(c, k); c.strokeStyle = '#5b4632'; c.lineWidth = 4.4; c.setLineDash([.7, .9]); c.stroke(); c.setLineDash([]) }
}
const ACTIVO = '#ffd21f';
function pintar() {
  const dpr = Math.min(2, devicePixelRatio || 1), w = ancho(), h = alto(), cv = ctx.canvas;
  if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr) }
  const c = ctx, z = cam.z; c.setTransform(dpr, 0, 0, dpr, 0, 0); c.fillStyle = '#8f9c5c'; c.fillRect(0, 0, w, h);
  c.setTransform(dpr * z, 0, 0, dpr * z, dpr * (w / 2 - cam.x * z), dpr * (h / 2 - cam.y * z));
  c.drawImage(suelo, -100, -160, 1200, 420);
  // carriles: dos líneas, a partir de una ancha y otra más estrecha encima
  for (const g of Object.values(GEO)) { camino(c, g); c.lineCap = 'butt'; c.strokeStyle = '#3d4144'; c.lineWidth = 2.5; c.stroke() }
  for (const g of Object.values(GEO)) { camino(c, g); c.strokeStyle = '#8b7f6e'; c.lineWidth = 1.75; c.stroke() }
  for (const [x, y] of TOPERAS) { c.fillStyle = '#a81a18'; c.fillRect(x - 1, y - 2.6, 2.4, 5.2); c.fillStyle = '#fff'; c.fillRect(x - 1, y - .8, 2.4, 1.6) }
  // hacia dónde lleva cada desvío
  for (const k in DESVIOS) {
    const [x, y, recta, desv] = DESVIOS[k], g = GEO[E.agujas[k] ? desv : recta], deB = k === 'd5' || k === 'd6';
    c.beginPath(); for (let s = 0; s <= 24; s += 3) { const p = punto(g, deB ? 1 - s / g.l : s / g.l); s ? c.lineTo(...p) : c.moveTo(...p) }
    c.strokeStyle = ACTIVO; c.lineWidth = 1.1; c.lineCap = 'round'; c.stroke();
    const [mx, my] = marca(k); c.fillStyle = '#25282a'; c.beginPath(); c.arc(mx, my, 3.1, 0, 7); c.fill(); c.fillStyle = ACTIVO; const q = punto(g, deB ? 1 - 24 / g.l : 24 / g.l), an = Math.atan2(q[1] - y, q[0] - x);
    c.save(); c.translate(mx, my); c.rotate(an); c.beginPath(); c.moveTo(2.2, 0); c.lineTo(-1.2, -1.8); c.lineTo(-1.2, 1.8); c.fill(); c.restore();
  }
  c.font = `700 ${Math.max(4, 13 / z)}px Barlow,sans-serif`; c.textAlign = 'left'; c.lineJoin = 'round';
  for (const [t, x, y] of NOMBRES) { const l = Math.max(t.startsWith('Vía') ? x1 + 4 * DX + 12 : -50, Math.min(cam.x - w / 2 / z + 14 / z, x + 60)); const X = t.startsWith('Vía') ? l : x; c.strokeStyle = '#b8a988'; c.lineWidth = 3 / z; c.strokeText(t, X, y - 4.6); c.fillStyle = '#25282a'; c.fillText(t, X, y - 4.6) }
  E.vehiculos.forEach((v, i) => pos[i] && dibujarVehiculo(c, v, pos[i], { sirve: op.marcas ? v.sirve : 0, activa: v.id === E.conducida, z }));
  if (ido) { const d = .5 * 9 * ido.t ** 2; c.save(); c.translate(d, 0); for (const [v, p] of ido.v) dibujarVehiculo(c, v, p, { z }); c.restore() }
  if (vel < .01) for (const [x, y] of enganches()) { c.beginPath(); c.arc(x, y, Math.max(1.1, 4.5 / z), 0, 7); c.fillStyle = '#fff'; c.fill(); c.strokeStyle = '#25282a'; c.lineWidth = .5; c.stroke() }
  if (cursor && !dedos.size) ficha(...cursor);
  mapa();
}
function ficha(px, py) {   // qué es el vehículo que hay bajo el ratón o el último toque
  const [mx, my] = aMundo(px, py), i = pos.findIndex((p, i) => { const l = E.vehiculos[i].largo / 2; return Math.hypot(mx - (p[0] + p[2]) / 2, (my - (p[1] + p[3]) / 2) * l / 3) < l }); if (i < 0) return;
  const v = E.vehiculos[i], dpr = Math.min(2, devicePixelRatio || 1), c = ctx, t = [v.loco ? v.nombre : v.carga[0].toUpperCase() + v.carga.slice(1), (v.loco ? '' : v.nombre + '. ') + Math.round(v.masa) + ' t']; c.setTransform(dpr, 0, 0, dpr, 0, 0); c.textAlign = 'left';
  c.font = '500 14px Barlow,sans-serif'; const w2 = c.measureText(t[1]).width; c.font = '700 16px Barlow,sans-serif'; const w = Math.max(w2, c.measureText(t[0]).width) + 24, x = Math.max(8, Math.min(ancho() - w - 8, px - w / 2)), y = py > 90 ? py - 74 : py + 24;
  c.fillStyle = '#25282a'; c.beginPath(); c.roundRect(x, y, w, 52, 5); c.fill(); c.fillStyle = '#fff'; c.fillText(t[0], x + 12, y + 22); c.font = '500 14px Barlow,sans-serif'; c.fillText(t[1], x + 12, y + 41);
}
const LMAPA = 860;       // metros que caben en el mapa pequeño
function mapa() {
  const cv = mtx.canvas, dpr = Math.min(2, devicePixelRatio || 1), w = cv.clientWidth, h = cv.clientHeight; if (cv.width !== Math.round(w * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr) }
  const k = w / LMAPA, c = mtx; c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, w, h); c.setTransform(dpr * k, 0, 0, dpr * k, dpr * 10 * k, dpr * 36 * k);
  c.strokeStyle = '#8b9194'; c.lineWidth = 2; for (const g of Object.values(GEO)) { camino(c, g); c.stroke() }
  c.lineCap = 'butt';
  E.vehiculos.forEach((v, i) => { const p = pos[i]; if (!p) return; const d = Math.hypot(p[2] - p[0], p[3] - p[1]) || 1, u = 1 / d; c.beginPath(); c.moveTo(p[0] + (p[2] - p[0]) * u, p[1] + (p[3] - p[1]) * u); c.lineTo(p[2] - (p[2] - p[0]) * u, p[3] - (p[3] - p[1]) * u); if (op.marcas && v.sirve) { c.strokeStyle = ACTIVO; c.lineWidth = 13; c.stroke() } c.strokeStyle = v.loco ? v.id === E.conducida ? '#fff' : '#e8504d' : clase(v.mercancia, v.subtipo); c.lineWidth = 9; c.stroke() });
  c.strokeStyle = '#fff9'; c.lineWidth = 1.5; const W = ancho() / cam.z, H = alto() / cam.z; c.strokeRect(cam.x - W / 2, Math.max(-34, cam.y - H / 2), W, Math.min(94, cam.y + H / 2) - Math.max(-34, cam.y - H / 2));
}

// ---- arranque
function empezar() { ido = null; refrescar(); const i = E.vehiculos.findIndex(v => v.id === E.conducida); if (pos[i]) cam.x = pos[i][0] + 80; cam.y = 25; seguir = true; guardar() }
function nueva() { J.Nueva(1 + Math.floor(Math.random() * 2e9)); comenzar() }
function comenzar() { inicioPedido = J.Guardar(); escribir('inicio', inicioPedido); empezar() }
try {
  let total = 0, hechos = 0;
  const rt = await dotnet.withModuleConfig({ onDownloadResourceProgress: (a, b) => { hechos = a; total = b; $('barra').style.width = 100 * hechos / Math.max(1, total) + '%'; $('cargaTexto').textContent = `Cargando el juego: ${hechos} de ${total} piezas` } }).create();
  const cfg = rt.getConfig(); await rt.runMain(cfg.mainAssemblyName, []);
  J = (await rt.getAssemblyExports(cfg.mainAssemblyName)).Trenes.Prototipo.Puente;
  tramos = JSON.parse(J.Tramos()); trazar(Object.fromEntries(tramos.map(t => [t.id, t.largo]))); hacerSuelo(); silencio(!op.sonido);
  cam.z = Math.max(1.8, Math.min(3.6, ancho() / 330));
  const g = leer('partida', null); inicioPedido = leer('inicio', null);
  const semilla = 1 + Math.floor(Math.random() * 2e9), seguida = g && J.Cargar(g), rescatada = g && !seguida && J.Rescatar(g, semilla);
  if (seguida) empezar(); else if (rescatada) comenzar(); else nueva();
  listo = true; $('carga').hidden = true;
  if (rescatada) abrir('<h2>La playa de vías ha cambiado</h2><p>Ahora tiene las medidas de los modelos 3D, y la partida guardada no encaja en ella. Conservas las estrellas y el nivel, con un pedido nuevo.</p><div class="fila"><button class="p" data-c>Seguir</button></div>');
  else if (!seguida) abrir(AYUDA + '<div class="fila"><button class="p" data-c>Empezar</button></div>');
} catch (e) { $('cargaTexto').textContent = 'No se ha podido cargar el juego en este navegador.'; console.error(e) }
requestAnimationFrame(cuadro);
