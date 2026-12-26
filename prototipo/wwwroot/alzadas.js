// Las vías que pasan por encima de otras: lo que llevan debajo. Mientras van bajas, un terraplén de hierba; y cuando ya están altas, un viaducto de
// hormigón. Por dónde van, lo que suben y dónde va cada pila lo dicen las reglas.
const { min, max, abs, hypot, floor, ceil, round, sin, cos } = Math, entre = (v, a, b) => max(a, min(b, v));
/** Hasta dónde baja la plataforma de la vía desde el carril, lo que mide a cada lado, y lo que se aparta la ladera por cada metro que baja. */
const SUELO = -.72, PLATAFORMA = 3.7, TALUD = 1.5;
/** En el vano del modelo: donde empieza el cajón, que se aplasta, donde acaba, y cada cuánto se parte para que se doble bien. */
const CAJON = -1.47, FONDO = -3.85, TROZO = 2.5;

/** Un punto de la línea [[x, z, rumbo], …], a esos metros de su principio: dónde está en la escena, hacia dónde va y a qué altura. */
const recorrer = ({ linea, altos, largo }) => { const N = linea.length - 1, RAD = Math.PI / 180; return s => { const p = s / largo * N, i = entre(floor(p), 0, N - 1), u = p - i, a = linea[i], b = linea[i + 1]; let g = b[2] - a[2]; g -= 360 * round(g / 360); const r = (a[2] + g * u) * RAD; return { x: a[0] + (b[0] - a[0]) * u, z: -a[1] + (a[1] - b[1]) * u, dx: sin(r), dz: -cos(r), h: altos[i] + (altos[i + 1] - altos[i]) * entre(u, 0, 1) } } };

/** Las piezas de un nivel del modelo, con sus triángulos partidos a lo largo, para que al doblarlas no queden cuerdas. Las pilas no se parten. */
function enTrozos(T, e) {
  const v = new T.Vector3(), n3 = new T.Matrix3(), r = [];
  e.traverse(o => {
    if (!o.isMesh) return; const a = o.geometry.attributes, ix = o.geometry.index, d = []; n3.getNormalMatrix(o.matrixWorld);
    const punto = i => { v.fromBufferAttribute(a.position, i).applyMatrix4(o.matrixWorld); const p = [v.x, v.y, v.z]; v.fromBufferAttribute(a.normal, i).applyMatrix3(n3).normalize(); p.push(v.x, v.y, v.z, a.uv ? a.uv.getX(i) : 0, a.uv ? a.uv.getY(i) : 0, ...a.color ? [a.color.getX(i), a.color.getY(i), a.color.getZ(i)] : [1, 1, 1]); return p };
    const cortar = (l, z, lado) => { const q = []; for (let i = 0; i < l.length; i++) { const a = l[i], b = l[(i + 1) % l.length], u = (a[2] - z) * lado, w = (b[2] - z) * lado; if (u >= 0) q.push(a); if ((u > 1e-6 && w < -1e-6) || (u < -1e-6 && w > 1e-6)) { const k = u / (u - w); q.push(a.map((c, j) => c + (b[j] - c) * k)) } } return q };
    for (let t = 0; t < ix.count; t += 3) {
      let l = [0, 1, 2].map(k => punto(ix.getX(t + k))); const z = l.map(p => p[2]), k0 = floor(min(...z) / TROZO + 1e-4), k1 = ceil(max(...z) / TROZO - 1e-4); if (l.every(p => p[1] < FONDO + .1) || k1 - k0 < 2) { d.push(...l); continue }
      for (let k = k0; k < k1; k++) { const c = cortar(k > k0 ? cortar(l, k * TROZO, 1) : l, (k + 1) * TROZO, -1), m = k < k1 - 1 ? c : k > k0 ? cortar(l, k * TROZO, 1) : l; for (let i = 2; i < m.length; i++) d.push(m[0], m[i - 1], m[i]) }
    }
    r.push({ d, material: o.material });
  });
  return r;
}

/** Lo que se dibuja, contado desde el sitio de en medio, como si fuera un modelo más. */
function pieza(T, nombre, centro, niveles) {
  const caja = new T.Box3(); for (const g of niveles) if (g) { g.updateMatrixWorld(true); caja.expandByObject(g) } caja.max.y = max(1, caja.max.y); return { nombre, clips: [], caja, centro, niveles };
}
const malla = (T, material, P, N, U, C) => { const b = new T.BufferGeometry(); for (const [q, l, t] of [['position', P, 3], ['normal', N, 3], ['uv', U, 2], ['color', C, 3]]) b.setAttribute(q, new T.Float32BufferAttribute(l, t)); b.setIndex(Array.from({ length: P.length / 3 }, (_, i) => i)); return new T.Mesh(b, material) };

/** Un viaducto: los vanos que hay entre esos apoyos, del modelo «m», doblados por la vía. */
export function doblarViaducto(T, m, via, apoyos) {
  const en = recorrer(via), medio = en((apoyos[0] + apoyos[apoyos.length - 1]) / 2), k = (via.canto + CAJON) / (CAJON - FONDO), sube = -via.canto - FONDO; m.enTrozos ??= m.niveles.map(e => e && enTrozos(T, e));
  return pieza(T, m.nombre, [medio.x, medio.z], m.enTrozos.map(l => {
    if (!l) return null; const g = new T.Group();
    for (const { d, material } of l) {
      const P = [], N = [], U = [], C = [];
      for (let i = 1; i < apoyos.length; i++) for (const [x, y, z, nx, ny, nz, u, v, ...c] of d) {
        const pila = y < FONDO + .1, f = en(apoyos[i - 1] + (pila ? z : z / via.mide * (apoyos[i] - apoyos[i - 1]))); P.push(f.x + f.dz * x - medio.x, f.h + (pila ? y + sube : y < CAJON ? CAJON + (y - CAJON) * k : y), f.z - f.dx * x - medio.z);
        N.push(f.dz * nx + f.dx * nz, ny, -f.dx * nx + f.dz * nz); U.push(u, v); C.push(...c);
      }
      g.add(malla(T, material, P, N, U, C));
    }
    return g;
  }));
}

/** El terraplén de una vía entre dos distancias. En los extremos que dan a un viaducto baja por debajo del tablero. «otras» son los trozos de vía de alrededor: la ladera no los pisa. */
export function terraplen(T, material, via, a, b, antes, despues, otras) {
  const en = recorrer(via), P = [], N = [], U = [], C = [], secciones = [], BAJA = via.canto + .15;
  // Cada sección es a qué metros, hasta qué altura llega y cuánto se abre. Las de la cara del final se van cerrando en redondo.
  const cara = (s, hacia) => { const h = en(s).h, y = h - BAJA; return y > SUELO + .1 ? [0, .35, .65, .87, 1].map(u => [s + hacia * u * (y - SUELO) * TALUD, y + (SUELO - y) * u, h * Math.sqrt(1 - u * u)]) : [] };
  if (antes) secciones.push(...cara(a, -1).reverse()); const n = max(1, ceil((b - a) / 3)); for (let i = 0; i <= n; i++) { const s = a + (b - a) * i / n; secciones.push([s, en(s).h + SUELO, en(s).h]) } if (despues) secciones.push(...cara(b, 1));
  const medio = en((a + b) / 2), l = secciones.map(([s, y, alto]) => {
    const f = en(s), pie = [1, -1].map(lado => { let r = PLATAFORMA + alto * TALUD + .15; for (const [x0, z0, x1, z1] of otras) { const d = hypot(x1 - x0, z1 - z0) || 1, den = ((x1 - x0) * f.dx + (z1 - z0) * f.dz) / d; if (abs(den) < .3) continue; const u = ((f.x - x0) * f.dx + (f.z - z0) * f.dz) / (den * d); if (u < 0 || u > 1) continue; const q = ((x0 + (x1 - x0) * u - f.x) * f.dz - (z0 + (z1 - z0) * u - f.z) * f.dx) * lado; if (q > 3) r = min(r, max(3, q - 2.3)) } return r });
    const p = (o, h) => [f.x + f.dz * o, h, f.z - f.dx * o]; return { c: [p(pie[0], SUELO - .1), p(min(PLATAFORMA, pie[0]), y), p(-min(PLATAFORMA, pie[1]), y), p(-pie[1], SUELO - .1)] };
  });
  const v = new T.Vector3(), w = new T.Vector3(), tono = (x, z) => { const q = .8 + .06 * sin(x * .31 + z * .17) * cos(z * .23 - x * .11); return [q * .95, q, q] };
  for (let i = 1; i < l.length; i++) for (let k = 0; k < 3; k++) {
    const [A, B, D, E] = [l[i - 1].c[k], l[i - 1].c[k + 1], l[i].c[k], l[i].c[k + 1]]; v.set(E[0] - A[0], E[1] - A[1], E[2] - A[2]); w.set(D[0] - B[0], D[1] - B[1], D[2] - B[2]); v.cross(w).normalize(); if (v.y < 0) v.negate();
    // La hierba se ve desde arriba: el orden de los puntos es el que deja su cara hacia fuera.
    for (const t of [[A, D, B], [B, D, E]]) { const [p, q, r] = t, n = (q[2] - p[2]) * (r[0] - p[0]) - (q[0] - p[0]) * (r[2] - p[2]); for (const x of n >= 0 ? [p, q, r] : [p, r, q]) { P.push(x[0] - medio.x, x[1], x[2] - medio.z); N.push(v.x, v.y, v.z); U.push(x[0], x[2]); C.push(...tono(x[0], x[2])) } }
  }
  const g = new T.Group(); g.add(malla(T, material, P, N, U, C)); return pieza(T, 'Terraplen', [medio.x, medio.z], [null, g, null]);
}

/** Todo lo que lleva debajo una vía que se levanta: sus viaductos y, entre ellos, sus terraplenes. */
export function levantarVia(T, m, material, via, otras) {
  const r = []; let s = 0; for (const v of via.viaductos) { if (v[0] - s > .5) r.push(terraplen(T, material, via, s, v[0], s > 0, true, otras)); r.push(doblarViaducto(T, m, via, v)); s = v[v.length - 1] }
  if (via.largo - s > .5) r.push(terraplen(T, material, via, s, via.largo, s > 0, false, otras)); return r;
}
