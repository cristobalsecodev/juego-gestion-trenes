// El modelo de un cruce está hecho para dos vías rectas con un ángulo dado. Aquí se ajusta a las dos vías de verdad.
// Cada vértice conserva lo que dista de los dos ejes, así que no cambian ni el ancho de vía ni las gargantas; y en las cuatro
// puntas el corte queda a escuadra, para que case con la vía que sigue. La misma cuenta está en modelos/escenario/comun/trazado.py.
const RAD = Math.PI / 180, MEDIA = 2.25, { sin, cos, min, max, abs, floor } = Math;

/** Una vía por sus posturas [x, z, rumbo], de metro en metro, con el cruce en la de en medio. */
function eje(puntos) {
  const c = (puntos.length - 1) / 2;
  const en = s => {
    const i = max(0, min(puntos.length - 2, floor(s + c))), u = s + c - i, a = puntos[i], b = puntos[i + 1]; let g = b[2] - a[2]; g -= 360 * Math.round(g / 360);
    return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, (a[2] + g * max(0, min(1, u))) * RAD];
  };
  return { en, lado: (s, o) => { const [x, z, r] = en(s); return [x + o * cos(r), z - o * sin(r)] } };
}

/** Devuelve la función que lleva un punto del modelo, a «x» metros a la derecha de la primera vía e «y» metros por ella, a su sitio. */
export function encaje(grados, una, otra) {
  const A = eje(una), B = eje(otra), w = grados * RAD, sw = sin(w), cw = cos(w), H = MEDIA / sw, k = sw / sin(B.en(0)[2] - A.en(0)[2]);
  // Por dónde van las dos vías cuando se está a «a» metros de la primera y a «b» de la segunda, buscando desde m y n.
  const corte = (a, b, m, n) => {
    for (let i = 0; i < 4; i++) {
      const [x, z, r] = A.en(m), [X, Z, q] = B.en(n), dx = X + b * cos(q) - x - a * cos(r), dz = Z - b * sin(q) - z + a * sin(r), d = sin(q - r);
      m += (dz * sin(q) - dx * cos(q)) / d; n += (dz * sin(r) - dx * cos(r)) / d;
    }
    return [m, n];
  };
  const puntaA = [-1, 1].map(g => abs(corte(0, -g * MEDIA, g * H * k, 0)[0])), puntaB = [-1, 1].map(g => abs(corte(g * MEDIA, 0, 0, g * H * k)[1]));
  const suave = u => { u = max(0, min(1, u)); return u * u * (3 - 2 * u) }, cerca = (d, o) => suave((abs(d) / H - .75) / .25) * max(0, min(1, (abs(o) - .95) / .5));
  return (x, y) => {
    const b = x * cw - y * sw, t = x * sw + y * cw, [m] = corte(x, b, y * k, t * k), p = A.lado(m, x), u = cerca(y, b), v = cerca(t, x);
    if (u) { const q = A.lado(y / H * puntaA[+(y > 0)], x); p[0] += u * (q[0] - A.lado(m, x)[0]); p[1] += u * (q[1] - A.lado(m, x)[1]) }
    if (v) { const o = A.lado(m, x), q = B.lado(t / H * puntaB[+(t > 0)], b); p[0] += v * (q[0] - o[0]); p[1] += v * (q[1] - o[1]) }
    return p;
  };
}

/** Un modelo nuevo, con los mismos niveles y materiales, ajustado a esas dos vías. Las medidas son desde el punto donde se cortan. */
export function ajustarCruce(T, m, una, otra) {
  const [x0, z0] = una[(una.length - 1) / 2], f = encaje(+m.nombre.split('_')[1], una, otra), o = f(0, 0), a = f(.01, 0), b = f(0, .01), J = [a[0] - o[0], b[0] - o[0], a[1] - o[1], b[1] - o[1]].map(v => v * 100), d = J[0] * J[3] - J[1] * J[2];
  const v = new T.Vector3(), n3 = new T.Matrix3(), hechos = new Map(), lleva = (x, y) => { const c = x.toFixed(4) + ' ' + y.toFixed(4); let r = hechos.get(c); if (!r) hechos.set(c, r = f(x, y)); return r };
  return {
    nombre: m.nombre, clips: [], caja: new T.Box3(new T.Vector3(-9, m.caja.min.y, -9), new T.Vector3(9, m.caja.max.y, 9)), niveles: m.niveles.map(e => {
      if (!e) return null; const g = new T.Group();
      e.traverse(q => {
        if (!q.isMesh) return; const s = q.geometry, P = s.attributes.position, N = s.attributes.normal, n = P.count, pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), geo = new T.BufferGeometry(); n3.getNormalMatrix(q.matrixWorld);
        for (let i = 0; i < n; i++) {
          v.fromBufferAttribute(P, i).applyMatrix4(q.matrixWorld); const [x, z] = lleva(-v.x, v.z); pos[i * 3] = x - x0; pos[i * 3 + 1] = v.y; pos[i * 3 + 2] = z0 - z;
          v.fromBufferAttribute(N, i).applyMatrix3(n3).normalize(); const h = -v.x, l = v.z; v.set((h * J[3] - l * J[2]) / d, v.y, (h * J[1] - l * J[0]) / d).normalize(); v.toArray(nor, i * 3);
        }
        geo.setAttribute('position', new T.BufferAttribute(pos, 3)); geo.setAttribute('normal', new T.BufferAttribute(nor, 3)); for (const k of ['uv', 'color']) if (s.attributes[k]) geo.setAttribute(k, s.attributes[k].clone()); geo.setIndex(s.index.clone());
        const mm = new T.Mesh(geo, q.material); g.add(mm);
      });
      g.updateMatrixWorld(true); return g;
    }),
  };
}
