// El río: cómo se pinta en el plano y qué forma tiene en 3D, con su valle. Y los puentes de piedra, que se doblan con la vía y se juntan con los de al
// lado. Por dónde va el río, lo hondo que es y qué puente va en cada sitio lo dicen las reglas.
const { min, max, abs, hypot, floor, ceil, round, sin, cos } = Math, entre = (v, a, b) => max(a, min(b, v));
/** De orilla a orilla, media anchura; lo que se aparta la ladera por cada metro que sube; y lo que baja el agua desde el fondo del valle. */
const MEDIA = 13, TALUD = 1.6, SUELO = -.72;
/** Lo que se ve del río más allá de donde acaba lo que dicen las reglas. */
const FUERA = 1500;

/** De lo que devuelve Rio(): sus puntos, y si un sitio cae dentro del valle. Null si no hay río. */
export function leerRio(d) {
  if (!d.length) return null; const p = []; for (let i = 0; i < d.length; i += 3) p.push({ x: d[i], z: d[i + 1], h: d[i + 2] });
  // Sigue recto por los dos lados. Es lo que se ve a lo lejos.
  const sigue = (a, b) => { const l = hypot(b.x - a.x, b.z - a.z) || 1, r = []; for (let m = 50; m <= FUERA; m += 50) r.push({ x: b.x + (b.x - a.x) / l * m, z: b.z + (b.z - a.z) / l * m, h: b.h }); return r }, n = p.length - 1;
  const antes = sigue(p[3], p[0]).reverse(), l = [...antes, ...p, ...sigue(p[n - 3], p[n])]; let s = 0; l.forEach((q, i) => { if (i) s += hypot(q.x - l[i - 1].x, q.z - l[i - 1].z); q.s = s; const a = l[max(0, i - 1)], b = l[min(l.length - 1, i + 1)], m = hypot(b.x - a.x, b.z - a.z) || 1; q.dx = (b.x - a.x) / m; q.dz = (b.z - a.z) / m; q.w = MEDIA + TALUD * q.h });
  const LADO = 60, cerca = new Map(), clave = (x, z) => floor(x / LADO) * 65536 + floor(z / LADO);
  for (let i = 1; i < l.length; i++) { const a = l[i - 1], b = l[i], m = max(a.w, b.w) + 12; for (let x = floor((min(a.x, b.x) - m) / LADO); x <= floor((max(a.x, b.x) + m) / LADO); x++) for (let z = floor((min(a.z, b.z) - m) / LADO); z <= floor((max(a.z, b.z) + m) / LADO); z++) { const k = x * 65536 + z; if (!cerca.has(k)) cerca.set(k, []); cerca.get(k).push(i) } }
  /** Si un punto está en el valle o a menos de «margen» metros de él (hasta 12). */
  const dentro = (x, z, margen = 0) => (cerca.get(clave(x, z)) ?? []).some(i => { const a = l[i - 1], b = l[i], dx = b.x - a.x, dz = b.z - a.z, u = entre(((x - a.x) * dx + (z - a.z) * dz) / (dx * dx + dz * dz || 1), 0, 1); return hypot(x - a.x - u * dx, z - a.z - u * dz) < a.w + (b.w - a.w) * u + margen });
  /** El borde de una franja del río, para pintarla: «ancho» dice cuánto mide a cada lado en cada punto. */
  const franja = ancho => { const f = new Path2D(), q = l.map(p => { const w = ancho(p); return [p.x - p.dz * w, p.z + p.dx * w, p.x + p.dz * w, p.z - p.dx * w] }); for (let i = 1; i < q.length; i++) { const [a, b] = [q[i - 1], q[i]]; f.moveTo(a[0], a[1]); f.lineTo(b[0], b[1]); f.lineTo(b[2], b[3]); f.lineTo(a[2], a[3]); f.closePath() } return f };
  const linea = new Path2D(); for (const q of l) linea.lineTo(q.x, q.z); return { p: l, dentro, franja, linea };
}

/** El río en el plano, con su valle. «k» son los píxeles por metro. */
export function pintarRio(c, R, k) {
  if (!R) return; c.save(); c.fillStyle = '#4d5b3342'; c.fill(R.franja(p => p.w)); c.fillStyle = '#4d5b3350'; c.fill(R.franja(p => MEDIA + (p.w - MEDIA) * .45));
  c.fillStyle = '#b3a479'; c.fill(R.franja(() => max(10.6, 2.4 / k))); c.fillStyle = '#3f7f99'; c.fill(R.franja(() => max(8.4, 1.9 / k))); c.fillStyle = '#5b9bb2'; c.fill(R.franja(() => 3.4)); c.restore();
}

/** Dónde hay valle y dónde no, para que el suelo no lo tape: una máscara de un punto cada tres metros. */
export function mascaraDeRio(T, R) {
  const M = 3, x0 = min(...R.p.map(p => p.x - p.w)) - 30, x1 = max(...R.p.map(p => p.x + p.w)) + 30, z0 = min(...R.p.map(p => p.z - p.w)) - 30, z1 = max(...R.p.map(p => p.z + p.w)) + 30, w = ceil((x1 - x0) / M), h = ceil((z1 - z0) / M), s = document.createElement('canvas'), c = s.getContext('2d', { willReadFrequently: true });
  s.width = w; s.height = h; c.fillStyle = '#fff'; c.fillRect(0, 0, w, h); c.setTransform(1 / M, 0, 0, 1 / M, -x0 / M, -z0 / M); c.fillStyle = '#000'; c.fill(R.franja(p => p.w + .4)); const d = c.getImageData(0, 0, w, h).data, a = new Uint8Array(w * h * 2); for (let i = 0; i < w * h; i++) a[i * 2 + 1] = d[i * 4];
  // En el borde no queda nada pintado: fuera de la máscara se repite su última fila.
  for (let i = 0; i < w; i++) a[i * 2 + 1] = a[((h - 1) * w + i) * 2 + 1] = 255; for (let j = 0; j < h; j++) a[j * w * 2 + 1] = a[(j * w + w - 1) * 2 + 1] = 255;
  const t = new T.DataTexture(a, w, h, T.RGFormat); t.minFilter = t.magFilter = T.LinearFilter; t.unpackAlignment = 1; t.repeat.set(1 / (w * M), 1 / (h * M)); t.offset.set(-x0 / (w * M), -z0 / (h * M)); t.needsUpdate = true; return t;
}

/**
 * El río en 3D: su modelo, un módulo detrás de otro doblado por la línea, y las laderas hasta el suelo. «suelo» es {alto, inclinacion}; «mar», si lo
 * hay, {lado, costa}: el río acaba en él. «material» da el de cada pieza del modelo. Todo se coloca contando con que luego lo levanta el suelo.
 */
export function levantarRio(T, R, modelo, { suelo, mar, material, mLadera, limites }) {
  const grupo = new T.Group(), L = 12, l = R.p, total = l[l.length - 1].s, n = round(total / L), k = total / (n * L), v = new T.Vector3(), nm = new T.Vector3(), n3 = new T.Matrix3();
  // El fondo no baja nunca hacia donde viene el agua.
  let sube = -1e9; const fondo = l.map(p => sube = max(sube, suelo.alto(p.x, p.z) - p.h));
  const en = s => { let a = 0, b = l.length - 1; while (b - a > 1) { const m = (a + b) >> 1; if (l[m].s <= s) a = m; else b = m } const p = l[a], q = l[b], u = (s - p.s) / (q.s - p.s || 1); let dx = p.dx + (q.dx - p.dx) * u, dz = p.dz + (q.dz - p.dz) * u; const d = hypot(dx, dz) || 1; return { x: p.x + (q.x - p.x) * u, z: p.z + (q.z - p.z) * u, dx: dx / d, dz: dz / d, w: p.w + (q.w - p.w) * u, y: fondo[a] + (fondo[b] - fondo[a]) * u } };
  // Al llegar al mar, las orillas se hunden con la playa y se vuelven de arena, y el agua va cogiendo su color. Cada color es lo que cambia respecto al del material.
  const aMar = z => mar ? (z - mar.costa) * mar.lado : -1e9, baja = (z, y) => { const m = aMar(z); return m < -1 ? y : min(y, -.72 - 3.5 * (m + 1) / 20) };
  const ARENA = [2.88, 1.82, 3.32], SAL = [.87, 1.54, 2.99], tinte = (c, a, u) => c.map((v, i) => v + (a[i] - v) * entre(u, 0, 1));
  const piezas = [1, 2].map(i => { const r = []; modelo.niveles[i].traverse(o => { if (o.isMesh) r.push(o) }); return r });
  const TROZO = 12, partes = [];
  for (let m0 = 0; m0 < n; m0 += TROZO) {
    const grupos = new Map(), de = nombre => { let g = grupos.get(nombre); if (!g) grupos.set(nombre, g = { p: [], n: [], u: [], c: [], i: [] }); return g };
    for (let m = m0; m < min(n, m0 + TROZO); m++) {
      const c = en((m + .5) * L * k); if (aMar(c.z) > 24) continue; const lejos = c.x < limites.x0 - 60 || c.x > limites.x1 + 60 || c.z < limites.z0 - 60 || c.z > limites.z1 + 60;
      // El modelo tiene el agua hacia su +Z, y la línea va de donde acaba a donde viene: al revés.
      for (const o of piezas[+lejos]) {
        const g = de(o.material.name), a = o.geometry.attributes, desde = g.p.length / 3, hierba = o.material.name === 'M_Suelo_Hierba', agua = o.material.name === 'M_Suelo_Rio'; n3.getNormalMatrix(o.matrixWorld);
        for (let i = 0; i < a.position.count; i++) {
          v.fromBufferAttribute(a.position, i).applyMatrix4(o.matrixWorld); const f = en((m + 1 - v.z / L) * L * k), X = f.x - f.dz * v.x, Z = f.z + f.dx * v.x; g.p.push(X, baja(Z, SUELO + f.y + v.y) - suelo.alto(X, Z), Z);
          nm.fromBufferAttribute(a.normal, i).applyMatrix3(n3).normalize(); g.n.push(-f.dz * nm.x - f.dx * nm.z, nm.y, f.dx * nm.x - f.dz * nm.z); if (hierba) { g.u.push(X, Z); g.c.push(...tinte([1, 1, 1], ARENA, (aMar(Z) + 4) / 4)) } else { g.u.push(a.uv.getX(i), a.uv.getY(i)); const w = a.color ? [a.color.getX(i), a.color.getY(i), a.color.getZ(i)] : [1, 1, 1]; g.c.push(...agua ? tinte(w, SAL, (aMar(Z) + 170) / 160) : w) }
        }
        for (let i = 0; i < o.geometry.index.count; i++) g.i.push(desde + o.geometry.index.getX(i));
      }
      const g = de('M_Suelo_Hierba'), T4 = [0, .3, .65, 1, 2], PASOS = lejos && aMar(c.z) < -20 ? 1 : 3;
      for (const lado of [-1, 1]) for (let q = 0; q <= PASOS; q++) {
        const f = en((m + q / PASOS) * L * k), hondo = max(0, suelo.alto(f.x, f.z) - f.y), desde = g.p.length / 3, a = hondo / (f.w - MEDIA + .01), tierra = entre((hondo - 5) / 30, 0, .4);
        for (const t of T4) {
          const o = t > 1 ? f.w + 3 : MEDIA - .3 + (f.w - MEDIA + .3) * t, X = f.x - f.dz * o * lado, Z = f.z + f.dx * o * lado, tope = suelo.alto(X, Z), u = min(1, t), y = t > 1 ? tope - .08 : f.y + (tope - f.y) * u, corte = tierra * 4 * u * (1 - u), pend = t >= 1 ? 0 : t ? a : a * .5;
          g.p.push(X, baja(Z, SUELO + y) - tope, Z); g.u.push(X, Z); const [ix, iz] = suelo.inclinacion(X, Z), nx = f.dz * lado * pend - ix * u, nz = -f.dx * lado * pend - iz * u, d = hypot(nx, nz, 1); g.n.push(nx / d, 1 / d, nz / d); g.c.push(...tinte([1 + .15 * corte, 1 - .1 * corte, 1 + .2 * corte], ARENA, (aMar(Z) + 4) / 4));
        }
        if (q) for (let i = 0; i + 1 < T4.length; i++) { const A = desde + i, B = A + 1, C = A - T4.length, D = C + 1; if (lado > 0) g.i.push(A, C, B, B, C, D); else g.i.push(A, B, C, B, D, C) }
      }
    }
    for (const [nombre, g] of grupos) {
      if (!g.i.length) continue; const b = new T.BufferGeometry(); for (const [q, w, t] of [['position', g.p, 3], ['normal', g.n, 3], ['uv', g.u, 2], ['color', g.c, 3]]) b.setAttribute(q, new T.Float32BufferAttribute(w, t)); b.setIndex(g.i);
      const o = new T.Mesh(b, nombre === 'M_Suelo_Hierba' ? mLadera : material(nombre)); o.receiveShadow = true; grupo.add(o); partes.push(b);
    }
  }
  return { grupo, quitar() { grupo.removeFromParent(); for (const b of partes) b.dispose() } };
}

/**
 * Un puente de piedra: los vanos que diga, del modelo, doblados por la línea [[x, z, rumbo], …] a trozos iguales. «vias» son los trozos de vía [x0, z0, x1, z1] que hay
 * cerca: donde pasa otra al lado, los dos puentes se parten el sitio y se quedan sin pretil en medio. Las medidas son desde el principio del puente.
 */
export function doblarPuente(T, m, { linea, vanos, vano, mide }, vias) {
  const RAD = Math.PI / 180, N = linea.length - 1, largo = vanos * vano, paso = largo / N, [ox, oz] = [linea[0][0], -linea[0][1]], v = new T.Vector3(), nm = new T.Vector3(), n3 = new T.Matrix3();
  const en = s => { const i = entre(floor(s / paso), 0, N - 1), u = s / paso - i, a = linea[i], b = linea[i + 1]; let g = b[2] - a[2]; g -= 360 * round(g / 360); const r = (a[2] + g * u) * RAD; return { x: a[0] + (b[0] - a[0]) * u, z: -a[1] + (a[1] - b[1]) * u, dx: sin(r), dz: -cos(r) } };
  // A cada lado, hasta dónde llega: la mitad de lo que falta para otra vía que vaya más o menos en la misma dirección.
  const NADA = 99, sitio = [1, -1].map(lado => Array.from({ length: N + 1 }, (_, i) => {
    const p = en(i * paso); let r = NADA; for (const [a, b, c, d] of vias) { const l = hypot(c - a, d - b) || 1, den = ((c - a) * p.dx + (d - b) * p.dz) / l; if (abs(den) < .7) continue; const u = ((p.x - a) * p.dx + (p.z - b) * p.dz) / (den * l); if (u < 0 || u > 1) continue; const q = ((a + (c - a) * u - p.x) * p.dz - (b + (d - b) * u - p.z) * p.dx) * lado; if (q > .3 && q < 9) r = min(r, q / 2) } return r;
  }));
  const tope = (s, lado) => { const l = sitio[lado > 0 ? 0 : 1], i = entre(floor(s / paso), 0, N - 1), u = entre(s / paso - i, 0, 1); return l[i] === NADA || l[i + 1] === NADA ? min(l[i], l[i + 1]) : l[i] + (l[i + 1] - l[i]) * u };
  const otra = (x, z) => vias.some(([a, b, c, d]) => { const dx = c - a, dz = d - b, u = entre(((x - a) * dx + (z - b) * dz) / (dx * dx + dz * dz || 1), 0, 1); return hypot(x - a - u * dx, z - b - u * dz) < 3 });
  const medio = en(largo / 2), caja = new T.Box3(new T.Vector3(-largo / 2, m.caja.min.y, -largo / 2), new T.Vector3(largo / 2, m.caja.max.y, largo / 2));
  return {
    nombre: m.nombre, clips: [], caja, centro: [medio.x, medio.z], niveles: m.niveles.map(e => {
      if (!e) return null; const g = new T.Group();
      e.traverse(q => {
        if (!q.isMesh) return; const a = q.geometry.attributes, P = [], W = [], U = [], C = [], I = []; n3.getNormalMatrix(q.matrixWorld);
        for (let k = 0; k < vanos; k++) {
          const desde = P.length / 3;
          for (let i = 0; i < a.position.count; i++) {
            v.fromBufferAttribute(a.position, i).applyMatrix4(q.matrixWorld); const s = (k + v.z / mide) * vano, f = en(s), t = tope(s, v.x), o = abs(v.x) > t ? Math.sign(v.x) * t : v.x, X = f.x + f.dz * o, Z = f.z - f.dx * o;
            const y = v.y > -.75 && abs(v.x) > 2.4 && (o !== v.x || otra(X, Z)) ? -.75 : v.y; P.push(X - medio.x, y, Z - medio.z);
            nm.fromBufferAttribute(a.normal, i).applyMatrix3(n3).normalize(); W.push(f.dz * nm.x + f.dx * nm.z, nm.y, -f.dx * nm.x + f.dz * nm.z); if (a.uv) U.push(a.uv.getX(i), a.uv.getY(i)); if (a.color) C.push(a.color.getX(i), a.color.getY(i), a.color.getZ(i));
          }
          for (let i = 0; i < q.geometry.index.count; i++) I.push(desde + q.geometry.index.getX(i));
        }
        const b = new T.BufferGeometry(); b.setAttribute('position', new T.Float32BufferAttribute(P, 3)); b.setAttribute('normal', new T.Float32BufferAttribute(W, 3)); if (U.length) b.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); if (C.length) b.setAttribute('color', new T.Float32BufferAttribute(C, 3)); b.setIndex(I); g.add(new T.Mesh(b, q.material));
      });
      g.updateMatrixWorld(true); return g;
    }),
  };
}
