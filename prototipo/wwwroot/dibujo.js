// Vehículos vistos desde arriba, con formas sencillas. En metros, con el centro en 0 y el largo en x.
export const COLOR = {
  carbon: '#2b2d2f', mineral: '#8a4a34', arrabio: '#ff8a2b', fruta: '#f08a1f', grano: '#e2b13c', abono: '#e9e4d2', madera: '#a5682f', chatarra: '#a4502c', balasto: '#8f8b84', cemento: '#b9c0c4', ceniza: '#6f767b', combustible: '#3e7fc1',
  paqueteria: '#8e5aa8', acero: '#5f8296', bobinas: '#9fb4c2', paletizada: '#d08a4e', automoviles: '#d8413c', contenedores: '#1f8a8a', carro_combate: '#5c6b36', vehiculo_ligero: '#94a35c',
  segunda: '#3a6ea5', primera: '#d9a514', cafeteria: '#c0392b', literas: '#4b8f6b', camas: '#6a4c93',
};
// Lo que se ve de un coche desde arriba: el techo, el costado y la raya del costado.
const LIBREA = [[/591/, '#e9e0c8', '#7b2b22', '#7b2b22'], [/592/, '#2f74c0', '#f0c93c', '#2f74c0'], [/594|599/, '#6b7074', '#f4f4f1', '#8a2f74'], [/440/, '#9aa1a5', '#2f74c0', '#f0c93c'], [/447/, '#5b6165', '#f4f4f1', '#d8322c'], [/8000|8500/, '#9aa19c', '#37492f', '#c9a23c'], [/azul/, '#a9b1b6', '#f1f2f4', '#3353b0'], [/estrella/, '#75695c', '#ead9b6', '#6b3524'], [/wl7100/, '#4d545c', '#e6e1d5', '#6b1f47'], [/sncf_/, '#565b5e', '#bdbdb3', '#7c1a22'], [/db_/, '#8b8d8c', '#d8c79c', '#7a1f2b'],
  [/_100$/, '#d9dbdc', '#f4f4f1', '#6d3a78'], [/_102$/, '#c9cccf', '#f4f4f1', '#7a2f7d'], [/_103$/, '#e3e4e5', '#f4f4f1', '#8a2f74'], [/_106$/, '#8c2a86', '#7a1f76', '#f08a24'], [/_130$/, '#e6e7e8', '#f4f4f1', '#6d3a78'], [/_449$/, '#6b7074', '#f4f4f1', '#8a2f74'], [/civia/, '#8b9094', '#f4f4f1', '#c8322c'], [/talgo/, '#3b4763', '#22304f', '#efe6cd']];
const LOCO = { diesel: ['#f7c600', '#25282a'], electrica: ['#e9e7df', '#c8201e'], vapor: ['#1f2224', '#a81a18'] };
const A = 3.4;   // ancho dibujado: algo más que el real, para que se vea bien de lejos
const azar = s => { let h = 0; for (const c of s) h = (h * 31 + c.charCodeAt(0)) | 0; return () => ((h = Math.imul(h ^ (h >>> 15), 2246822519) + 1013904223 | 0) >>> 0) / 4294967296 };

export function dibujarVehiculo(c, v, p, opciones) {
  if (!v.coches?.length) return uno(c, v, p, opciones);
  // Una unidad o una rama, que no tiene cabinas: un trozo por coche, del último al primero. En línea recta se reparte por lo que mide cada uno.
  const n = v.coches.length, total = v.coches.reduce((s, l) => s + l, 0); let q = p.puntos, s = 0; if (!q) { q = [[p[0], p[1]]]; for (let i = n - 1; i >= 0; i--) { s += v.coches[i] / total; q.push([p[0] + (p[2] - p[0]) * s, p[1] + (p[3] - p[1]) * s]) } }
  for (let i = 0; i < n; i++) uno(c, { ...v, largo: v.coches[n - 1 - i], detras: v.loco && i === 0, delante: v.loco && i === n - 1 }, [...q[i], ...q[i + 1]], opciones);
}
function uno(c, v, p, { sirve, activa, z }) {
  const dx = p[2] - p[0], dy = p[3] - p[1], l = v.largo - .9, r = (x, y, w, h, col, rd = 0) => { c.fillStyle = col; c.beginPath(); c.roundRect(x, y, w, h, rd); c.fill() };
  c.save(); c.translate((p[0] + p[2]) / 2, (p[1] + p[3]) / 2); c.rotate(Math.atan2(dy, dx));
  r(-v.largo / 2, -.35, v.largo, .7, '#25282a');
  c.save(); c.rotate(-Math.atan2(dy, dx)); c.translate(.7, .9); c.rotate(Math.atan2(dy, dx)); r(-l / 2, -A / 2, l, A, '#0004', .6); c.restore();
  if (activa || sirve) r(-l / 2 - .5, -A / 2 - .5, l + 1, A + 1, activa ? '#fff' : '#ffd21f', 1.2);
  if (v.plazas) coche(c, v, l, r); else if (v.loco) locomotora(c, v, l, r); else vagon(c, v, l, r);
  c.restore();
  if (sirve && z > 1.6) { const x = (p[0] + p[2]) / 2, y = (p[1] + p[3]) / 2, R = Math.min(2.2, Math.max(1.5, 8 / z)); c.fillStyle = '#ffd21f'; c.strokeStyle = '#25282a'; c.lineWidth = .3; c.beginPath(); c.arc(x, y, R, 0, 7); c.fill(); c.stroke(); c.fillStyle = '#25282a'; c.font = `700 ${R * 1.6}px Barlow,sans-serif`; c.textAlign = 'center'; c.fillText(sirve, x, y + R * .57) }
  if (v.loco && z > 1.8 && v.delante !== false) { c.fillStyle = '#25282a'; c.strokeStyle = '#fff'; c.lineWidth = 3 / z; c.font = `700 ${Math.max(1.8, 13 / z)}px Barlow,sans-serif`; c.textAlign = 'center'; const t = v.nombre.replace(/^Renfe serie |, serie.*|,.*$| \(serie.*$/g, ''), x = (p[0] + p[2]) / 2, y = (p[1] + p[3]) / 2 - 2.4; c.strokeText(t, x, y); c.fillText(t, x, y) }
}

// El extremo 1 mira a +x.
function coche(c, v, l, r) {
  const [, techo, lado, raya] = LIBREA.find(x => x[0].test(v.ficha)) ?? LIBREA[6];
  r(-l / 2, -A / 2, l, A, lado, .5); r(-l / 2, -A * .36, l, A * .72, raya, .4); r(-l / 2, -A * .3, l, A * .6, techo, .4);
  for (const s of [-1, 1]) for (let x = -l / 2 + 2.6; x < l / 2 - 3; x += 1.7) r(x, s * A * .43 - .14, 1.1, .28, '#22303a');
  for (let x = -l / 2 + 3; x < l / 2 - 3; x += 4.4) r(x, -A * .16, 2.4, A * .32, '#0002', .2);
  for (const [si, s] of [[v.delante, 1], [v.detras, -1]]) if (si) { r(s > 0 ? l / 2 - 1.5 : -l / 2, -A / 2, 1.5, A, lado, .7); r(s > 0 ? l / 2 - 1.1 : -l / 2 + .4, -A / 2 + .5, .7, A - 1, '#9ed0e6', .2) }
}
function locomotora(c, v, l, r) {
  const [a, b] = LOCO[v.traccion] ?? LOCO.diesel;
  if (v.traccion === 'vapor') {
    const t = l * .36; r(-l / 2, -A / 2, t - .6, A, a, .4); r(-l / 2 + .8, -A / 2 + .6, t - 2.4, A - 1.2, '#111');
    r(-l / 2 + t, -A / 2, l * .16, A, b, .3); r(-l / 2 + t, -A * .33, l - t, A * .66, a, A * .3); r(-l / 2 + t + l * .16, -A * .1, l * .44, A * .1, '#ffffff30');
    for (const f of [.42, .3, .16]) { c.fillStyle = '#5c6165'; c.beginPath(); c.arc(l * f, 0, f > .4 ? 1 : .7, 0, 7); c.fill() } return;
  }
  r(-l / 2, -A / 2, l, A, a, 1); r(-l / 2, -A / 2, l * .13, A, b, 1); r(l / 2 - l * .13, -A / 2, l * .13, A, b, 1);
  r(l / 2 - 1.5, -A / 2 + .5, .8, A - 1, '#9ed0e6', .2); r(-l / 2 + .7, -A / 2 + .5, .8, A - 1, '#9ed0e6', .2);
  if (v.traccion === 'diesel') { r(-l * .3, -A * .22, l * .22, A * .44, '#0005', .3); for (const x of [.08, .22]) { c.fillStyle = '#0006'; c.beginPath(); c.arc(l * x, 0, .8, 0, 7); c.fill() } }
  else for (const s of [-1, 1]) { c.strokeStyle = '#4a4f52'; c.lineWidth = .3; c.beginPath(); for (const x of [.2, .28]) { c.moveTo(s * l * x, -A * .42); c.lineTo(s * l * x, A * .42) } c.moveTo(s * l * .2, 0); c.lineTo(s * l * .28, 0); c.stroke() }
}

function vagon(c, v, l, r) {
  const col = COLOR[v.subtipo] ?? COLOR[v.mercancia] ?? '#888', n = azar(v.id), w = A;
  const monton = (x, y, L, H) => { r(x, y, L, H, col, .5); for (let i = 0; i < L * 3; i++) { c.fillStyle = i % 2 ? '#fff3' : '#0003'; c.fillRect(x + n() * (L - .7), y + n() * (H - .6), .7, .5) } r(x + L * .1, y + H * .38, L * .8, H * .24, '#ffffff22', .5) };
  const caja = '#7b3b2a';
  if (v.tipo === 'torpedo') {   // dos carros y el recipiente entre ellos, con la boca encendida si va lleno
    for (const s of [-1, 1]) r(s * l * .3 - l * .2, -w * .42, l * .4, w * .84, '#4a4038', .3); r(-l / 2 + 1, -w * .38, l * .11, w * .76, '#8b8f92', .3);
    c.fillStyle = '#7a5444'; c.beginPath(); for (const [i, [x, y]] of [[-.29, .18], [-.08, .5], [.08, .5], [.29, .18], [.29, -.18], [.08, -.5], [-.08, -.5], [-.29, -.18]].entries()) i ? c.lineTo(x * l, y * w) : c.moveTo(x * l, y * w); c.closePath(); c.fill();
    r(-l * .24, -w * .1, l * .48, w * .14, '#fff2', .3); r(-1, -.8, 2, 1.6, '#3a2c26', .5); r(-.7, -.5, 1.4, 1, v.vacio ? '#1d1815' : col, .4); return;
  }
  if (v.vacio) {   // el fondo del vagón, a la vista
    const llano = !['tolva', 'abierto', 'cisterna', 'torpedo', 'cerrado', 'furgon'].includes(v.tipo), [fuera, dentro] = v.tipo === 'abierto' ? [caja, '#4b2419'] : llano ? ['#83705c', '#94816c'] : v.tipo === 'tolva' ? ['#6b7175', '#3f4447'] : ['#8b9194', '#a9afb2'];
    r(-l / 2, -w / 2, l, w, fuera, v.tipo === 'cisterna' ? w / 2 : .4); r(-l / 2 + .7, -w / 2 + .4, l - 1.4, w - .8, dentro, v.tipo === 'cisterna' ? w / 2 : .3);
    if (llano) for (let x = -l / 2 + .9; x < l / 2 - .7; x += .9) r(x, -w / 2 + .4, .1, w - .8, '#0003'); return;
  }
  switch (v.tipo) {
    case 'tolva':
      if (v.mercancia === 'cemento' || v.mercancia === 'ceniza') { r(-l / 2, -w / 2, l, w, '#a5abae', w / 2); r(-l / 2, -w / 2, l, w, col, w / 2); r(-l / 2 + 1.5, -w * .3, l - 3, w * .18, '#fff5', 1); for (const x of [-.22, .22]) { c.fillStyle = '#4a4f52'; c.beginPath(); c.arc(l * x, 0, .8, 0, 7); c.fill() } }
      else { r(-l / 2, -w / 2, l, w, '#6b7175', .4); monton(-l / 2 + 1, -w / 2 + .4, l - 2, w - .8) } break;
    case 'abierto':
      r(-l / 2, -w / 2, l, w, caja, .3);
      if (v.mercancia === 'madera') for (let i = 0; i < 5; i++) { const y = -w / 2 + .35 + i * (w - .7) / 5; r(-l / 2 + .7 + n() * .5, y, l - 1.9, (w - .7) / 5 - .08, i % 2 ? '#a5682f' : '#bd8046', .3) } else monton(-l / 2 + .7, -w / 2 + .4, l - 1.4, w - .8); break;
    case 'cisterna': r(-l / 2, -w * .25, l, w * .5, '#4a4f52'); r(-l / 2 + .7, -w / 2, l - 1.4, w, col, w / 2); r(-l / 2 + 2.5, -w * .32, l - 5, w * .16, '#fff6', 1); r(-l * .08, -.6, l * .16, 1.2, '#25282a', .4); break;
    case 'cerrado': case 'furgon': r(-l / 2, -w / 2, l, w, col, .4); r(-l / 2, 0, l, w / 2, '#0002', .4); for (let x = -l / 2 + 1.5; x < l / 2 - .5; x += 1.6) r(x, -w / 2, .16, w, '#0003'); r(-l / 2, -.14, l, .28, '#fff5'); break;
    default: {
      r(-l / 2, -w / 2, l, w, '#83705c', .2); for (let x = -l / 2 + .5; x < l / 2; x += .9) r(x, -w / 2, .1, w, '#0002');
      const q = v.cargas, L = l - 1.2;
      if (v.tipo === 'portacontenedores') { const teu = q.reduce((s, k) => s + (k.includes('_40') ? 2 : 1), 0); let x = -teu * 3.05; for (const k of q) { const g = k.includes('_40') ? 12.2 : 6.1; r(x + .1, -w / 2 + .3, g - .2, w - .6, { gris: '#8b9194', renfe: '#e8e4d8', rojo: '#b5312b', azul: '#23599c', verde: '#2f7d4f' }[k.split('_')[2]] ?? col, .2); for (let i = .7; i < g - .4; i += .8) r(x + i, -w / 2 + .3, .12, w - .6, '#0003'); x += g } }
      else if (v.tipo === 'portaautomoviles') { const f = Math.ceil(q.length / 2), g = L / f; for (let i = 0; i < f; i++) { const x = -L / 2 + i * g + .25; r(x, -w * .32, g - .5, w * .64, ['#d8413c', '#e9e7df', '#3e7fc1', '#25282a', '#8b9194'][Math.floor(n() * 5)], .9); r(x + g * .22, -w * .26, g * .4, w * .52, '#1c1e2088', .4) } r(-l / 2, -w / 2, l, .4, '#5c6165'); r(-l / 2, w / 2 - .4, l, .4, '#5c6165') }
      else if (v.tipo === 'portabobinas') q.forEach((k, i) => { const x = q.length > 1 ? -L * .4 + i * L * .8 / (q.length - 1) : 0, R = k.includes('28') ? 1.1 : .85; r(x - R, -w * .36, R * 2, w * .72, '#7f97a6', .3); r(x - R * .5, -w * .36, R * .5, w * .72, '#e5eef3', .2) });
      else if (v.subtipo === 'carro_combate') q.forEach((k, i) => { const x = q.length > 1 ? (i - (q.length - 1) / 2) * L / q.length : 0, g = Math.min(8, L / q.length - .6); r(x - g / 2, -w / 2 + .1, g, w - .2, '#39401f', .4); r(x - g / 2 + .2, -w * .32, g - .4, w * .64, col, .5); r(x - g * .22, -w * .25, g * .42, w * .5, '#73834a', .9); r(x + g * .15, -.2, g * .5, .4, '#39401f') });
      else if (v.subtipo === 'vehiculo_ligero') q.forEach((k, i) => { const g = Math.min(6.6, L / q.length - .5), x = q.length > 1 ? -L / 2 + (i + .5) * L / q.length : 0; r(x - g / 2, -w * .36, g * .68, w * .72, k.includes('aljibe') ? '#7c8a4a' : col, k.includes('aljibe') ? 1.4 : .3); r(x + g * .2, -w * .34, g * .3, w * .68, '#5c6b36', .5); r(x + g * .36, -w * .27, g * .06, w * .54, '#9ed0e6') });
      else if (v.mercancia === 'madera') for (const s of [-1, 1]) for (let i = 0; i < 5; i++) { const y = -w / 2 + .35 + i * (w - .7) / 5, g = L / 2 - .5; r(s * L / 4 - g / 2 + n() * .3, y, g - .3, (w - .7) / 5 - .08, i % 2 ? '#a5682f' : '#bd8046', .3) }
      else if (v.mercancia === 'paletizada') q.forEach((k, i) => bulto(k, (i - (q.length - 1) / 2) * L / q.length, Math.min(3.2, L / q.length - .4), w * .8, r, c));
      else { const f = [q[0]?.includes('tubos') ? 4 : q[0]?.includes('alambron') ? 2 : 5][0]; for (let i = 0; i < f; i++) r(-L / 2, -w * .4 + i * w * .8 / f, L, w * .8 / f - .22, i % 2 ? '#5f8296' : '#7d9fb2', q[0]?.includes('tubos') ? .5 : .1) }
    }
  }
}

// Un grupo de palés visto desde arriba: x es su centro, g lo que ocupa a lo largo y a lo que ocupa a lo ancho.
function bulto(k, x, g, a, r, c) {
  const rejilla = (n, m, f) => { for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) f(x - g / 2 + (i + .5) * g / n, -a / 2 + (j + .5) * a / m, g / n - .12, a / m - .12, i * m + j) };
  const punto = (px, py, R, col) => { c.fillStyle = col; c.beginPath(); c.arc(px, py, R, 0, 7); c.fill() }, cuadro = (col, rd = .1) => (px, py, l, h, i) => r(px - l / 2, py - h / 2, l, h, typeof col === 'string' ? col : col[i % col.length], rd);
  if (k === 'bidones') { rejilla(2, 2, cuadro('#ab9166')); rejilla(4, 4, (px, py, l, h, i) => punto(px, py, Math.min(l, h) / 2, ['#2a5fa3', '#8d9294', '#b0362a', '#357a50'][(i >> 3) * 2 + (i % 4 >> 1)])) }
  else if (k === 'depositos_1000') rejilla(3, 2, (px, py, l, h) => { cuadro('#8f9597')(px, py, l, h); cuadro('#e2e5df')(px, py, l - .16, h - .16); punto(px, py, .16, '#b0362a') });
  else if (k === 'cajones_madera') { cuadro('#b99a66')(x - g * .24, 0, g * .48, a); cuadro('#a98955')(x + g * .26, -a * .26, g * .48, a * .48); cuadro('#c6a876')(x + g * .26, a * .26, g * .48, a * .48); r(x - g * .26, -a / 2, .1, a, '#0003') }
  else if (k === 'palets_lona') rejilla(2, 2, (px, py, l, h, i) => { cuadro(['#33694a', '#2d5a9b', '#c4973a', '#949897'])(px, py, l, h, i); r(px - l * .25, py - h / 2, .1, h, '#c8641e'); r(px + l * .2, py - h / 2, .1, h, '#c8641e') });
  else if (k === 'sacas') rejilla(3, 2, (px, py, l, h, i) => { cuadro('#dedbce', .3)(px, py, l, h); punto(px, py, .15, i % 2 ? '#a5402f' : '#2f5c93') });
  else if (k === 'bobinas_cable') rejilla(2, 2, (px, py, l, h, i) => { cuadro(i % 3 ? '#b4531c' : '#2b2d2f')(px, py, l * .8, h); for (const s of [-1, 1]) r(px - l / 2, py + s * h / 2 - (s > 0 ? .16 : 0), l, .16, '#ab8f60') });
  else rejilla(4, 2, cuadro(['#c39a68', '#d8d2c4']));
}
