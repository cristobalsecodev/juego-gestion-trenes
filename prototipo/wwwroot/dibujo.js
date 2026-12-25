// Vehículos vistos desde arriba, con formas sencillas. En metros, con el centro en 0 y el largo en x.
export const COLOR = {
  carbon: '#2b2d2f', grano: '#e2b13c', abono: '#e9e4d2', madera: '#a5682f', chatarra: '#a4502c', balasto: '#8f8b84', cemento: '#b9c0c4', ceniza: '#6f767b', combustible: '#3e7fc1',
  paqueteria: '#8e5aa8', acero: '#5f8296', bobinas: '#9fb4c2', paletizada: '#d08a4e', automoviles: '#d8413c', contenedores: '#1f8a8a', carro_combate: '#5c6b36', vehiculo_ligero: '#94a35c',
};
const LOCO = { diesel: ['#f7c600', '#25282a'], electrica: ['#e9e7df', '#c8201e'], vapor: ['#1f2224', '#a81a18'] };
const A = 5.2;   // ancho dibujado: más que el real, para que se vea bien de lejos
const azar = s => { let h = 0; for (const c of s) h = (h * 31 + c.charCodeAt(0)) | 0; return () => ((h = Math.imul(h ^ (h >>> 15), 2246822519) + 1013904223 | 0) >>> 0) / 4294967296 };

export function dibujarVehiculo(c, v, p, { sirve, activa, z }) {
  const dx = p[2] - p[0], dy = p[3] - p[1], l = v.largo - .9, r = (x, y, w, h, col, rd = 0) => { c.fillStyle = col; c.beginPath(); c.roundRect(x, y, w, h, rd); c.fill() };
  c.save(); c.translate((p[0] + p[2]) / 2, (p[1] + p[3]) / 2); c.rotate(Math.atan2(dy, dx));
  r(-v.largo / 2, -.35, v.largo, .7, '#25282a');
  c.save(); c.rotate(-Math.atan2(dy, dx)); c.translate(.7, .9); c.rotate(Math.atan2(dy, dx)); r(-l / 2, -A / 2, l, A, '#0004', .6); c.restore();
  if (activa || sirve) r(-l / 2 - .8, -A / 2 - .8, l + 1.6, A + 1.6, activa ? '#fff' : '#ffd21f', 1.2);
  if (v.loco) locomotora(c, v, l, r); else vagon(c, v, l, r);
  c.restore();
  if (sirve && z > 1.6) { const x = (p[0] + p[2]) / 2, y = (p[1] + p[3]) / 2, R = Math.min(2.4, Math.max(1.9, 8 / z)); c.fillStyle = '#ffd21f'; c.strokeStyle = '#25282a'; c.lineWidth = .4; c.beginPath(); c.arc(x, y, R, 0, 7); c.fill(); c.stroke(); c.fillStyle = '#25282a'; c.font = `700 ${R * 1.6}px Barlow,sans-serif`; c.textAlign = 'center'; c.fillText(sirve, x, y + R * .57) }
  if (v.loco && z > 1.8) { c.fillStyle = '#25282a'; c.strokeStyle = '#fff'; c.lineWidth = 3 / z; c.font = `700 ${Math.max(3.2, 12 / z)}px Barlow,sans-serif`; c.textAlign = 'center'; const t = v.nombre.replace(/^Renfe serie |, serie.*|,.*$/g, ''), x = (p[0] + p[2]) / 2, y = (p[1] + p[3]) / 2 - 4.4; c.strokeText(t, x, y); c.fillText(t, x, y) }
}

// El extremo 1 mira a +x.
function locomotora(c, v, l, r) {
  const [a, b] = LOCO[v.traccion] ?? LOCO.diesel;
  if (v.traccion === 'vapor') {
    const t = l * .36; r(-l / 2, -A / 2, t - .6, A, a, .4); r(-l / 2 + .8, -A / 2 + .8, t - 2.4, A - 1.6, '#111');
    r(-l / 2 + t, -A / 2, l * .16, A, b, .3); r(-l / 2 + t, -A * .33, l - t, A * .66, a, A * .3); r(-l / 2 + t + l * .16, -A * .1, l * .44, A * .1, '#ffffff30');
    for (const f of [.42, .3, .16]) { c.fillStyle = '#5c6165'; c.beginPath(); c.arc(l * f, 0, f > .4 ? 1 : .7, 0, 7); c.fill() } return;
  }
  r(-l / 2, -A / 2, l, A, a, 1); r(-l / 2, -A / 2, l * .13, A, b, 1); r(l / 2 - l * .13, -A / 2, l * .13, A, b, 1);
  r(l / 2 - 1.5, -A / 2 + .9, .8, A - 1.8, '#9ed0e6', .2); r(-l / 2 + .7, -A / 2 + .9, .8, A - 1.8, '#9ed0e6', .2);
  if (v.traccion === 'diesel') { r(-l * .3, -A * .22, l * .22, A * .44, '#0005', .3); for (const x of [.08, .22]) { c.fillStyle = '#0006'; c.beginPath(); c.arc(l * x, 0, 1.1, 0, 7); c.fill() } }
  else for (const s of [-1, 1]) { c.strokeStyle = '#4a4f52'; c.lineWidth = .3; c.beginPath(); for (const x of [.2, .28]) { c.moveTo(s * l * x, -A * .42); c.lineTo(s * l * x, A * .42) } c.moveTo(s * l * .2, 0); c.lineTo(s * l * .28, 0); c.stroke() }
}

function vagon(c, v, l, r) {
  const col = COLOR[v.subtipo] ?? COLOR[v.mercancia] ?? '#888', n = azar(v.id), w = A;
  const monton = (x, y, L, H) => { r(x, y, L, H, col, .5); for (let i = 0; i < L * 3; i++) { c.fillStyle = i % 2 ? '#fff3' : '#0003'; c.fillRect(x + n() * (L - .7), y + n() * (H - .6), .7, .5) } r(x + L * .1, y + H * .38, L * .8, H * .24, '#ffffff22', .5) };
  const caja = '#7b3b2a';
  if (v.vacio) {   // el fondo del vagón, a la vista
    const llano = !['tolva', 'abierto', 'cisterna', 'cerrado', 'furgon'].includes(v.tipo), [fuera, dentro] = v.tipo === 'abierto' ? [caja, '#4b2419'] : llano ? ['#83705c', '#94816c'] : v.tipo === 'tolva' ? ['#6b7175', '#3f4447'] : ['#8b9194', '#a9afb2'];
    r(-l / 2, -w / 2, l, w, fuera, v.tipo === 'cisterna' ? w / 2 : .4); r(-l / 2 + .7, -w / 2 + .7, l - 1.4, w - 1.4, dentro, v.tipo === 'cisterna' ? w / 2 : .3);
    if (llano) for (let x = -l / 2 + .9; x < l / 2 - .7; x += .9) r(x, -w / 2 + .7, .1, w - 1.4, '#0003'); return;
  }
  switch (v.tipo) {
    case 'tolva':
      if (v.mercancia === 'cemento' || v.mercancia === 'ceniza') { r(-l / 2, -w / 2, l, w, '#a5abae', w / 2); r(-l / 2, -w / 2, l, w, col, w / 2); r(-l / 2 + 1.5, -w * .3, l - 3, w * .18, '#fff5', 1); for (const x of [-.22, .22]) { c.fillStyle = '#4a4f52'; c.beginPath(); c.arc(l * x, 0, .8, 0, 7); c.fill() } }
      else { r(-l / 2, -w / 2, l, w, '#6b7175', .4); monton(-l / 2 + 1, -w / 2 + .7, l - 2, w - 1.4) } break;
    case 'abierto':
      r(-l / 2, -w / 2, l, w, caja, .3);
      if (v.mercancia === 'madera') for (let i = 0; i < 5; i++) { const y = -w / 2 + .55 + i * (w - 1.1) / 5; r(-l / 2 + .7 + n() * .5, y, l - 1.9, (w - 1.1) / 5 - .1, i % 2 ? '#a5682f' : '#bd8046', .3) } else monton(-l / 2 + .7, -w / 2 + .6, l - 1.4, w - 1.2); break;
    case 'cisterna': r(-l / 2, -w * .25, l, w * .5, '#4a4f52'); r(-l / 2 + .7, -w / 2, l - 1.4, w, col, w / 2); r(-l / 2 + 2.5, -w * .32, l - 5, w * .16, '#fff6', 1); r(-l * .08, -.9, l * .16, 1.8, '#25282a', .4); break;
    case 'cerrado': case 'furgon': r(-l / 2, -w / 2, l, w, col, .4); r(-l / 2, 0, l, w / 2, '#0002', .4); for (let x = -l / 2 + 1.5; x < l / 2 - .5; x += 1.6) r(x, -w / 2, .16, w, '#0003'); r(-l / 2, -.14, l, .28, '#fff5'); break;
    default: {
      r(-l / 2, -w / 2, l, w, '#83705c', .2); for (let x = -l / 2 + .5; x < l / 2; x += .9) r(x, -w / 2, .1, w, '#0002');
      const q = v.cargas, L = l - 1.2;
      if (v.tipo === 'portacontenedores') { const teu = q.reduce((s, k) => s + (k.includes('_40') ? 2 : 1), 0); let x = -teu * 3.05; for (const k of q) { const g = k.includes('_40') ? 12.2 : 6.1; r(x + .1, -w / 2 + .3, g - .2, w - .6, { gris: '#8b9194', renfe: '#e8e4d8', rojo: '#b5312b', azul: '#23599c', verde: '#2f7d4f' }[k.split('_')[2]] ?? col, .2); for (let i = .7; i < g - .4; i += .8) r(x + i, -w / 2 + .3, .12, w - .6, '#0003'); x += g } }
      else if (v.tipo === 'portaautomoviles') { const f = Math.ceil(q.length / 2), g = L / f; for (let i = 0; i < f; i++) { const x = -L / 2 + i * g + .25; r(x, -w * .32, g - .5, w * .64, ['#d8413c', '#e9e7df', '#3e7fc1', '#25282a', '#8b9194'][Math.floor(n() * 5)], .9); r(x + g * .22, -w * .26, g * .4, w * .52, '#1c1e2088', .4) } r(-l / 2, -w / 2, l, .4, '#5c6165'); r(-l / 2, w / 2 - .4, l, .4, '#5c6165') }
      else if (v.tipo === 'portabobinas') q.forEach((k, i) => { const x = q.length > 1 ? -L * .4 + i * L * .8 / (q.length - 1) : 0, R = k.includes('28') ? 1.1 : .85; r(x - R, -w * .36, R * 2, w * .72, '#7f97a6', .3); r(x - R * .5, -w * .36, R * .5, w * .72, '#e5eef3', .2) });
      else if (v.subtipo === 'carro_combate') q.forEach((k, i) => { const x = q.length > 1 ? (i - (q.length - 1) / 2) * L / q.length : 0, g = Math.min(8, L / q.length - .6); r(x - g / 2, -w / 2 + .1, g, w - .2, '#39401f', .4); r(x - g / 2 + .2, -w * .32, g - .4, w * .64, col, .5); r(x - g * .22, -w * .25, g * .42, w * .5, '#73834a', .9); r(x + g * .15, -.2, g * .5, .4, '#39401f') });
      else if (v.subtipo === 'vehiculo_ligero') q.forEach((k, i) => { const g = Math.min(6.6, L / q.length - .5), x = q.length > 1 ? -L / 2 + (i + .5) * L / q.length : 0; r(x - g / 2, -w * .36, g * .68, w * .72, k.includes('aljibe') ? '#7c8a4a' : col, k.includes('aljibe') ? 1.4 : .3); r(x + g * .2, -w * .34, g * .3, w * .68, '#5c6b36', .5); r(x + g * .36, -w * .27, g * .06, w * .54, '#9ed0e6') });
      else { const f = [q[0]?.includes('tubos') ? 4 : q[0]?.includes('alambron') ? 2 : 5][0]; for (let i = 0; i < f; i++) r(-L / 2, -w * .4 + i * w * .8 / f, L, w * .8 / f - .22, i % 2 ? '#5f8296' : '#7d9fb2', q[0]?.includes('tubos') ? .5 : .1) }
    }
  }
}
