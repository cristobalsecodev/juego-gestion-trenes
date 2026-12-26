// Los montes: cómo se pintan en el plano y qué forma tienen en 3D. Las alturas y los túneles los dicen las reglas.
const entre = (v, a, b) => Math.max(a, Math.min(b, v)), suave = (a, b, v) => { v = entre((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v) };

/** De lo que devuelve Relieve(): una rejilla con su altura en cualquier punto del plano. Null si el mapa es llano. */
export function leerRelieve(d, paso) {
  if (!d.length) return null; const [x, y, w, h] = d, a = Float32Array.from(d.slice(4));
  const en = (i, j) => i < 0 || j < 0 || i >= w || j >= h ? 0 : a[j * w + i];
  const alto = (px, py) => { const u = px / paso - x, v = py / paso - y, i = Math.floor(u), j = Math.floor(v), s = u - i, t = v - j; return i < -1 || j < -1 || i >= w || j >= h ? 0 : (en(i, j) * (1 - s) + en(i + 1, j) * s) * (1 - t) + (en(i, j + 1) * (1 - s) + en(i + 1, j + 1) * s) * t };
  return { x, y, w, h, paso, en, alto, x0: x * paso, y0: y * paso, x1: (x + w - 1) * paso, y1: (y + h - 1) * paso };
}

/** De lo que devuelve Cuestas(): lo mismo para el suelo sobre el que va todo. Más allá de la rejilla sigue igual que en su borde. */
export function leerCuestas(d, paso) {
  if (!d.length) return null; const [x, y, w, h] = d, a = Float32Array.from(d.slice(4)), x0 = x * paso, z0 = y * paso;
  const alto = (px, pz) => { const u = entre((px - x0) / paso, 0, w - 1), v = entre((pz - z0) / paso, 0, h - 1), i = Math.min(w - 2, Math.floor(u)), j = Math.min(h - 2, Math.floor(v)), s = u - i, t = v - j, k = j * w + i; return s + t < 1 ? a[k] * (1 - s - t) + a[k + 1] * s + a[k + w] * t : a[k + w + 1] * (s + t - 1) + a[k + w] * (1 - s) + a[k + 1] * (1 - t) };
  let max = 0, min = 0; for (const v of a) { max = Math.max(max, v); min = Math.min(min, v) } return { x0, z0, w, h, paso, a, alto, max, min };
}

/** El suelo que sube y baja, en el plano: más claro cuanto más alto, con una línea cada tantos metros de altura. «k» son los píxeles por metro. */
export function pintarCuestas(c, C, k, cada = 5) {
  if (!C) return; const { w, h, a, x0, z0, paso } = C, s = document.createElement('canvas'); s.width = w; s.height = h; const x = s.getContext('2d'), m = x.createImageData(w, h);
  for (let i = 0; i < w * h; i++) { const v = a[i], q = i * 4; m.data[q] = v > 0 ? 226 : 40; m.data[q + 1] = v > 0 ? 208 : 74; m.data[q + 2] = v > 0 ? 140 : 58; m.data[q + 3] = 255 * Math.min(.5, Math.abs(v) / 46) }
  x.putImageData(m, 0, 0); c.save(); c.imageSmoothingEnabled = true; c.drawImage(s, x0 - paso / 2, z0 - paso / 2, w * paso, h * paso);
  c.lineJoin = c.lineCap = 'round'; const n0 = Math.ceil(C.min / cada), n1 = Math.floor(C.max / cada), corta = (v, p, q) => (v - p) / (q - p);
  for (let n = n0; n <= n1; n++) {
    if (!n) continue; const v = n * cada + .013; c.beginPath();      // un poco más arriba, para que no siga el borde de un llano que está justo a esa altura
    for (let j = 0; j + 1 < h; j++) for (let i = 0; i + 1 < w; i++) {
      const o = j * w + i, A = a[o], B = a[o + 1], D = a[o + w], E = a[o + w + 1]; if ((A > v) === (B > v) && (A > v) === (D > v) && (A > v) === (E > v)) continue;
      const X = x0 + i * paso, Z = z0 + j * paso, H = (B > v) !== (D > v) ? [X + paso * (1 - corta(v, B, D)), Z + paso * corta(v, B, D)] : null;      // los dos triángulos de la casilla
      const uno = l => { if (l.length === 2) { c.moveTo(...l[0]); c.lineTo(...l[1]) } }, p = [], q = []; if (H) { p.push(H); q.push(H) }
      if ((A > v) !== (B > v)) p.push([X + paso * corta(v, A, B), Z]); if ((A > v) !== (D > v)) p.push([X, Z + paso * corta(v, A, D)]); if ((B > v) !== (E > v)) q.push([X + paso, Z + paso * corta(v, B, E)]); if ((D > v) !== (E > v)) q.push([X + paso * corta(v, D, E), Z + paso]); uno(p); uno(q);
    }
    c.strokeStyle = n % 2 ? '#5b4a2485' : '#5b4a24b8'; c.lineWidth = Math.max(n % 2 ? .8 : 1.3, (n % 2 ? .8 : 1.2) / k); c.stroke();
  }
  c.restore();
}

// De la hierba a la roca. El último número es la altura a la que toca ese color.
const HIERBA = [127, 141, 77], TONOS = [[...HIERBA, 0], [...HIERBA, 5], [112, 127, 67, 20], [126, 126, 78, 48], [142, 130, 98, 80], [156, 148, 130, 112], [198, 194, 184, 150]];
function tono(h, seco) {
  h += seco; let i = 1; while (i < TONOS.length - 1 && h > TONOS[i][3]) i++; const p = TONOS[i - 1], q = TONOS[i], u = entre((h - p[3]) / (q[3] - p[3]), 0, 1); return [0, 1, 2].map(k => p[k] + (q[k] - p[k]) * u);
}

/** Los montes en el plano, con luz de arriba a la izquierda. */
export function pintarMontes(c, R) {
  if (!R) return; const F = 2, w = (R.w - 1) * F, h = (R.h - 1) * F, s = document.createElement('canvas'); s.width = w; s.height = h; const x = s.getContext('2d'), m = x.createImageData(w, h), d = R.paso / F;
  for (let j = 0, k = 0; j < h; j++) for (let i = 0; i < w; i++, k += 4) {
    const px = R.x0 + (i + .5) * d, py = R.y0 + (j + .5) * d, a = R.alto(px, py); if (a <= 0) continue;
    const dx = (R.alto(px + 9, py) - R.alto(px - 9, py)) / 18, dy = (R.alto(px, py + 9) - R.alto(px, py - 9)) / 18, l = 1 / Math.sqrt(1 + dx * dx + dy * dy), luz = entre(.42 + 1.02 * l * (.62 + (dx + dy) * .62), .4, 1.42), t = tono(a, 26 * Math.hypot(dx, dy) - 10);
    for (let q = 0; q < 3; q++) m.data[k + q] = t[q] * luz; m.data[k + 3] = 255 * suave(.2, 3.5, a);
  }
  x.putImageData(m, 0, 0); c.save(); c.imageSmoothingEnabled = true; c.imageSmoothingQuality = 'high'; c.drawImage(s, R.x0, R.y0, w * d, h * d); c.restore();
}

/** Árboles en las laderas, más juntos abajo que arriba. Donde ya hay una zona no hay monte. */
export function arbolesDeMonte(R) {
  const r = []; if (!R) return r; let n = 77; const a = () => (n = n * 16807 % 2147483647) / 2147483647, veces = Math.min(9000, R.w * R.h * .16);
  for (let i = 0; i < veces && r.length < 2600; i++) { const x = R.x0 + a() * (R.x1 - R.x0), y = R.y0 + a() * (R.y1 - R.y0), h = R.alto(x, y); if (h > 1.5 && a() > (h - 20) / 85) r.push([x, y]) }
  return r;
}

const ANCHO = 2.25, RECTO = 4, ALTO = RECTO + ANCHO;          // el hueco del túnel: paredes rectas y medio punto
const arco = n => { const p = [[-ANCHO, -.8]]; for (let i = 0; i <= n; i++) { const g = Math.PI * (1 - i / n); p.push([Math.cos(g) * ANCHO, RECTO + Math.sin(g) * ANCHO]) } p.push([ANCHO, -.8]); return p };

/**
 * El terreno de los montes, con las trincheras abiertas y las bocas de los túneles. «fuera» son trozos de vía a la luz y «dentro», los que
 * van en túnel; de cada uno, sus puntos y si cada extremo es una boca. «inclinacion» es la del suelo de debajo. Devuelve los objetos y cómo iluminar el túnel en el que se está.
 */
export function levantarMontes(T, R, fuera, dentro, mMonte, mPiedra, mTecho, inclinacion) {
  const grupo = new T.Group(), tubos = [], SUELO = -.75, F = 4, G = R.paso;
  // Los trozos de vía que pasan cerca de cada casilla. Junto a una boca se acorta el trozo, para que el monte caiga encima de ella.
  const cerca = new Map();
  for (const o of fuera) o.pts.forEach((p, n) => {
    if (!n) return; let [ax, ay] = o.pts[n - 1], [bx, by] = p; const l = Math.hypot(bx - ax, by - ay) || 1;
    if (n === 1 && o.bocaA) { const k = Math.min(1, 6 / l); ax += (bx - ax) * k; ay += (by - ay) * k } if (n === o.pts.length - 1 && o.bocaB) { const k = Math.min(1, 6 / l); bx += (ax - bx) * k; by += (ay - by) * k }
    if (Math.max(R.alto(ax, ay), R.alto(bx, by), R.alto((ax + bx) / 2, (ay + by) / 2)) <= 0 && l < 40 && ![[-14, -14], [14, -14], [-14, 14], [14, 14]].some(([u, v]) => R.alto((ax + bx) / 2 + u, (ay + by) / 2 + v) > 0)) return;
    const trozo = [ax, ay, bx, by], pasos = Math.ceil(l / 12), visto = new Set(); for (let q = 0; q <= pasos; q++) { const i = Math.floor((ax + (bx - ax) * q / pasos) / G) - R.x, j = Math.floor((ay + (by - ay) * q / pasos) / G) - R.y; for (let v = -3; v <= 3; v++) for (let u = -3; u <= 3; u++) { const k = (j + v) * 4096 + i + u; if (!visto.has(k)) { visto.add(k); if (!cerca.has(k)) cerca.set(k, []); cerca.get(k).push(trozo) } } }
  });
  const casilla = (x, y) => (Math.floor(y / G) - R.y) * 4096 + Math.floor(x / G) - R.x;
  const alto = (x, y) => { let h = R.alto(x, y); if (h <= 0) return 0; const l = cerca.get(casilla(x, y)); if (l) for (const [a, b, c, d] of l) { const dx = c - a, dy = d - b, u = entre(((x - a) * dx + (y - b) * dy) / (dx * dx + dy * dy || 1), 0, 1); h = Math.min(h, Math.max(0, (Math.hypot(x - a - u * dx, y - b - u * dy) - 6.2) * 1.25)) } return h };
  const pos = [], nor = [], col = [], uv = [], idx = [], C = new T.Color(), base = new T.Color().setRGB(...HIERBA.map(v => v / 255), T.SRGBColorSpace), punto = (x, y, h, d) => {
    const dx = (alto(x + d, y) - alto(x - d, y)) / (2 * d), dy = (alto(x, y + d) - alto(x, y - d)) / (2 * d), l = 1 / Math.sqrt(1 + dx * dx + dy * dy), t = tono(h, h < 3 ? 0 : Math.min(1, (h - 3) / 9) * (30 * Math.hypot(dx, dy) - 12 + 9 * Math.sin(x / 23) * Math.cos(y / 19)));
    const corte = entre((R.alto(x, y) - h - .4) / 2.5, 0, .85); if (corte > 0) for (let k = 0; k < 3; k++) t[k] += ([146, 130, 100][k] - t[k]) * corte;      // lo excavado se queda en tierra
    pos.push(x, h > 0 ? SUELO + h : SUELO - .3, y); { const [sx, sy] = inclinacion(x, y), k = 1 / Math.hypot(dx + sx, dy + sy, 1); nor.push(-(dx + sx) * k, k, -(dy + sy) * k) } C.setRGB(t[0] / 255, t[1] / 255, t[2] / 255, T.SRGBColorSpace); col.push(C.r / base.r, C.g / base.g, C.b / base.b);      // el color es lo que cambia respecto a la hierba, que es la textura que lleva
    uv.push(x, y); return pos.length / 3 - 1;
  };
  const gruesos = new Map(), grueso = (i, j) => { const k = j * 4096 + i; if (!gruesos.has(k)) { const x = (R.x + i) * G, y = (R.y + j) * G; gruesos.set(k, punto(x, y, alto(x, y), G * .6)) } return gruesos.get(k) };
  const monte = (i, j) => R.en(i, j) > 0 || R.en(i + 1, j) > 0 || R.en(i, j + 1) > 0 || R.en(i + 1, j + 1) > 0, fina = (i, j) => cerca.has(j * 4096 + i) && monte(i, j);
  const dos = (a, b, c, d) => idx.push(a, c, b, b, c, d);
  for (let j = 0; j < R.h - 1; j++) for (let i = 0; i < R.w - 1; i++) {
    if (!monte(i, j)) continue; if (!fina(i, j)) { dos(grueso(i, j), grueso(i + 1, j), grueso(i, j + 1), grueso(i + 1, j + 1)); continue }
    const x = (R.x + i) * G, y = (R.y + j) * G, e = [[0, 0], [1, 0], [0, 1], [1, 1]].map(([u, v]) => alto(x + u * G, y + v * G)), lados = [fina(i, j - 1), fina(i, j + 1), fina(i - 1, j), fina(i + 1, j)], v0 = [];
    for (let b = 0; b <= F; b++) for (let a = 0; a <= F; a++) {      // en el borde con una casilla gruesa se sigue su línea recta, para que no quede rendija
      const u = a / F, v = b / F; let h = null; if (b === 0 && !lados[0]) h = e[0] + (e[1] - e[0]) * u; else if (b === F && !lados[1]) h = e[2] + (e[3] - e[2]) * u; else if (a === 0 && !lados[2]) h = e[0] + (e[2] - e[0]) * v; else if (a === F && !lados[3]) h = e[1] + (e[3] - e[1]) * v;
      v0.push(punto(x + u * G, y + v * G, h ?? alto(x + u * G, y + v * G), 2.5));
    }
    for (let b = 0; b < F; b++) for (let a = 0; a < F; a++) { const k = b * (F + 1) + a; dos(v0[k], v0[k + 1], v0[k + F + 1], v0[k + F + 2]) }
  }
  const malla = (p, i, m, mas = {}) => { const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); for (const [n, [v, t]] of Object.entries(mas)) g.setAttribute(n, new T.Float32BufferAttribute(v, t)); if (i) g.setIndex(i); const o = new T.Mesh(g, m); return o };
  if (idx.length) { const o = malla(pos, idx, mMonte, { normal: [nor, 3], color: [col, 3], uv: [uv, 2] }); o.receiveShadow = true; grupo.add(o) }

  // Las bocas. El hueco es una chapa negra que solo se ve desde fuera; detrás, un falso túnel tapa el tren hasta que lo cubre el monte.
  const todas = [...fuera, ...dentro].flatMap(o => o.pts.slice(1).map((p, i) => [...o.pts[i], ...p])), figura = pts => { const s = new T.Shape(); pts.forEach((p, i) => i ? s.lineTo(...p) : s.moveTo(...p)); return s };
  const gNegro = new T.ShapeGeometry(figura(arco(12))), mNegro = new T.MeshBasicMaterial({ color: '#08090a', fog: false }), gCaja = new T.BoxGeometry(5.3, 7.4, 10);
  const boca = ([x, y], [x2, y2]) => {
    const l = Math.hypot(x2 - x, y2 - y) || 1, dx = (x2 - x) / l, dy = (y2 - y) / l, g = new T.Group(); g.position.set(x, 0, y); g.rotation.y = Math.atan2(-dx, -dy);      // mira hacia fuera: su z positiva
    // Las aletas llegan hasta donde pase otra vía.
    const sitio = [4.6, 4.6]; for (const [a, b, c, d] of todas) { const den = (c - a) * dx + (d - b) * dy; if (Math.abs(den) < 1e-6) continue; const u = ((x - a) * dx + (y - b) * dy) / den; if (u < 0 || u > 1) continue; const lado = (a + (c - a) * u - x) * -dy + (b + (d - b) * u - y) * dx, m = Math.abs(lado); if (m > .5) sitio[lado > 0 ? 1 : 0] = Math.min(sitio[lado > 0 ? 1 : 0], Math.max(ANCHO + .02, m - ANCHO)) }
    const [iz, de] = [sitio[1], sitio[0]], s = figura([[-iz, -.8], [de, -.8], [de, ALTO + .7], [Math.min(de, 2.6), ALTO + 1.5], [-Math.min(iz, 2.6), ALTO + 1.5], [-iz, ALTO + .7]]), h = new T.Path(); arco(12).forEach((p, i) => i ? h.lineTo(...p) : h.moveTo(...p)); s.holes.push(h);
    const frente = new T.Mesh(new T.ExtrudeGeometry(s, { depth: .9, bevelEnabled: false }), mPiedra); frente.position.z = -.15; const chapa = new T.Mesh(gNegro, mNegro), caja = new T.Mesh(gCaja, [mPiedra, mPiedra, mTecho, mPiedra, mPiedra, mPiedra]); caja.position.set(0, 2.9, -5.25); for (const o of [frente, caja]) o.castShadow = o.receiveShadow = true;
    const anillo = new T.Mesh(new T.ExtrudeGeometry((() => { const f = figura([[-ANCHO - .5, -.8], ...arco(14).slice(1, -1).map(([a, b]) => { const q = 1 + .5 / ANCHO; return [a * q, RECTO + (b - RECTO) * q] }), [ANCHO + .5, -.8]]), k = new T.Path(); arco(12).forEach((p, i) => i ? k.lineTo(...p) : k.moveTo(...p)); f.holes.push(k); return f })(), { depth: .14, bevelEnabled: false }), mPiedra); anillo.position.z = .75; if (iz > 3 && de > 3) g.add(anillo);
    g.add(frente, chapa, caja); grupo.add(g);
  };
  // Por dentro: paredes que se van oscureciendo, con una luz cada tanto, y una sombra sobre el suelo.
  const perfil = arco(10), mTubo = new T.MeshBasicMaterial({ vertexColors: true, side: T.DoubleSide, fog: false }), mSombra = new T.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: T.DoubleSide, fog: false });
  for (const t of dentro) {
    const l = []; let s = 0; t.pts.forEach((p, i) => { if (!i) return l.push([...p, 0]); const [a, b] = t.pts[i - 1], d = Math.hypot(p[0] - a, p[1] - b), n = Math.max(1, Math.ceil(d / 4)); for (let k = 1; k <= n; k++) l.push([a + (p[0] - a) * k / n, b + (p[1] - b) * k / n, s + d * k / n]); s += d });
    if (l.length < 2) continue; if (t.bocaA) boca(l[0], l[1]); if (t.bocaB) boca(l[l.length - 1], l[l.length - 2]);
    const p = [], q = [], ix = [], sp = [], sc = [], si = [], N = perfil.length;
    l.forEach(([x, y, m], i) => {
      const a = l[Math.max(0, i - 1)], b = l[Math.min(l.length - 1, i + 1)], d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / d, ny = (b[0] - a[0]) / d, luz = Math.max(t.bocaA ? .5 * Math.exp(-m / 16) : 0, t.bocaB ? .5 * Math.exp(-(s - m) / 16) : 0);
      perfil.forEach(([u, v], k) => { p.push(x + nx * u, v, y + ny * u); const f = .035 + luz * (.55 + .45 * v / ALTO) + (i % 6 === 3 && (k === 2 || k === N - 3) ? .55 : 0) + (i % 6 === 3 ? .035 : 0); q.push(f, f * .93, f * .8) });
      if (i) for (let k = 0; k + 1 < N; k++) { const o = i * N + k; ix.push(o, o + 1, o - N, o + 1, o - N + 1, o - N) }
      for (const u of [-ANCHO, ANCHO]) { sp.push(x + nx * u, .24, y + ny * u); sc.push(0, 0, 0, .86 * (1 - Math.min(1, luz * 1.9))) } if (i) { const o = i * 2; si.push(o, o + 1, o - 2, o + 1, o - 1, o - 2) }
    });
    // Si el túnel sigue por otra vía, más allá de una aguja, al fondo solo se ve negro.
    for (const [si2, k] of [[!t.bocaA, 0], [!t.bocaB, l.length - 1]]) if (si2) { const o = p.length / 3; for (let i = 0; i < N; i++) { p.push(...p.slice((k * N + i) * 3, (k * N + i) * 3 + 3)); q.push(.02, .02, .02) } for (let i = 1; i + 1 < N; i++) ix.push(o, o + i, o + i + 1) }
    const tubo = malla(p, ix, mTubo, { color: [q, 3] }), sombra = malla(sp, si, mSombra, { color: [sc, 4] }); sombra.renderOrder = 2; tubo.visible = sombra.visible = false; grupo.add(tubo, sombra); tubos.push({ pts: l, tubo, sombra });
  }
  let actual = null;
  return {
    grupo, alto,
    /** Enseña por dentro el túnel en el que está un punto, y los demás no. Devuelve si está en alguno. */
    dentro(x, y, z) { let m = null, dm = ANCHO + .3; if (y < ALTO) for (const t of tubos) for (const [a, b] of t.pts) { const d = Math.hypot(a - x, b - z) - 2; if (d < dm) { dm = d; m = t } } if (m !== actual) { for (const [t, si] of [[actual, false], [m, true]]) if (t) t.tubo.visible = t.sombra.visible = si; actual = m } return !!m },
    quitar() { grupo.removeFromParent(); grupo.traverse(o => o.geometry?.dispose()); for (const m of [mNegro, mTubo, mSombra]) m.dispose() },
  };
}
