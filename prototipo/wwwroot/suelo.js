// El suelo que sube y baja. Todo se coloca como si el mapa fuera llano, y al dibujarlo cada punto se levanta lo que mide el suelo ahí: así las
// vías, los trenes, las casas y los túneles van pegados a él sin que nadie más tenga que saberlo. Lo que se calcula fuera de la tarjeta gráfica
// (la cámara, lo que se toca con el ratón) usa alto(). En Unity se haría igual, o sumando la altura al colocar cada pieza.
import * as T from './lib/tres.js';

const llano = new T.DataTexture(new Float32Array(4), 2, 2, T.RedFormat, T.FloatType); llano.needsUpdate = true;
const u = { cAlturas: { value: llano }, cRejilla: { value: new T.Vector3(0, 0, 1) } }; let campo = null;

/** Metros que hay que subir en un punto del plano. */
export const alto = (x, z) => campo ? campo.alto(x, z) : 0;
/** Cambia el suelo: lo que devuelve leerCuestas(), o null si es llano. */
export function ponerSuelo(c) {
  if (campo === c) return; campo = c; if (u.cAlturas.value !== llano) u.cAlturas.value.dispose(); if (!c) return u.cAlturas.value = llano;
  const t = new T.DataTexture(c.a, c.w, c.h, T.RedFormat, T.FloatType); t.needsUpdate = true; u.cAlturas.value = t; u.cRejilla.value.set(c.x0, c.z0, c.paso);
}

// Entre punto y punto de la rejilla el suelo son dos triángulos, los mismos que tiene su malla: nada se queda por encima ni por debajo de él.
T.ShaderChunk.common += `
#ifdef CON_SUELO
uniform highp sampler2D cAlturas;uniform vec3 cRejilla;
float cSuelo(vec2 p){ivec2 n=textureSize(cAlturas,0);vec2 q=clamp((p-cRejilla.xy)/cRejilla.z,vec2(0.),vec2(n-1));ivec2 i=min(ivec2(q),n-2);vec2 f=q-vec2(i);
float b=texelFetch(cAlturas,i+ivec2(1,0),0).r,c=texelFetch(cAlturas,i+ivec2(0,1),0).r,s=f.x+f.y;if(s<1.)return texelFetch(cAlturas,i,0).r*(1.-s)+b*f.x+c*f.y;return texelFetch(cAlturas,i+ivec2(1,1),0).r*(s-1.)+c*(1.-f.x)+b*(1.-f.y);}
#endif
`;
const cambiar = (n, de, a) => { if (!T.ShaderChunk[n].includes(de)) throw new Error('three.js ha cambiado: ' + n); T.ShaderChunk[n] = T.ShaderChunk[n].replace(de, a) };
cambiar('project_vertex', 'mvPosition = modelViewMatrix * mvPosition;', `
#ifdef CON_SUELO
float cSube=cSuelo((modelMatrix*mvPosition).xz);mvPosition=modelViewMatrix*mvPosition;mvPosition.xyz+=viewMatrix[1].xyz*cSube;
#else
mvPosition=modelViewMatrix*mvPosition;
#endif
`);
cambiar('worldpos_vertex', 'worldPosition = modelMatrix * worldPosition;', `worldPosition = modelMatrix * worldPosition;
#ifdef CON_SUELO
worldPosition.y+=cSuelo(worldPosition.xz);
#endif
`);
/** Lo que hay que hacerle al sombreador de un material para que siga el suelo. Los de three.js lo llevan solos; los propios y los que ya lo cambian, no. */
export function conSuelo(s) { Object.assign(s.uniforms, u); s.vertexShader = '#define CON_SUELO\n' + s.vertexShader; return s }
T.Material.prototype.onBeforeCompile = function (s) { if (!this.isShaderMaterial) conSuelo(s) };

// Para saber si algo se ve, también hay que levantarlo. Lo que ocupa mucho puede subir más por un lado que por otro.
const cabe = T.Frustum.prototype.intersectsSphere;
/** Si se ve una esfera que ya está a su altura. */
export const seVe = (cono, esfera) => cabe.call(cono, esfera);
T.Frustum.prototype.intersectsSphere = function (s) { if (!campo) return cabe.call(this, s); const { y } = s.center, r = s.radius; s.center.y += alto(s.center.x, s.center.z); s.radius += Math.min(40, r * .05); const si = cabe.call(this, s); s.center.y = y; s.radius = r; return si };

/** Hacia dónde sube el suelo y cuánto, para darle luz y sombra. Va exagerado: una cuesta de tren casi no se ve. */
export const inclinacion = (x, z) => { if (!campo) return [0, 0]; const d = campo.paso, k = 5 / (2 * d); return [(alto(x + d, z) - alto(x - d, z)) * k, (alto(x, z + d) - alto(x, z - d)) * k] };
/** Una malla plana, con los puntos en el plano y la textura en metros. Se mira por detrás, que es la cara que queda arriba al tumbarla. */
function plana(v, ix) {
  const g = new T.BufferGeometry(), n = v.length, p = new Float32Array(n * 3), q = new Float32Array(n * 2), w = new Float32Array(n * 3); v.forEach(([x, y], i) => { p[i * 3] = q[i * 2] = x; p[i * 3 + 1] = q[i * 2 + 1] = y; const [a, b] = inclinacion(x, y), l = Math.hypot(a, b, 1); w[i * 3] = a / l; w[i * 3 + 1] = b / l; w[i * 3 + 2] = 1 / l });
  g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setAttribute('normal', new T.BufferAttribute(w, 3)); g.setAttribute('uv', new T.BufferAttribute(q, 2)); g.setIndex(ix); return g;
}
const cortar = (l, a, b, c) => { const r = []; for (let i = 0; i < l.length; i++) { const p = l[i], q = l[(i + 1) % l.length], u = a * p[0] + b * p[1] - c, v = a * q[0] + b * q[1] - c; if (u >= 0) r.push(p); if ((u > 0 && v < 0) || (u < 0 && v > 0)) { const k = u / (u - v); r.push([p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k]) } } return r };
/** Parte una forma plana por los triángulos del suelo, para que se doble igual que él. Lo que está en llano se queda como está. */
export function plegar(g) {
  if (!campo) return g; const { x0, z0, paso, w, h, a } = campo, p = g.attributes.position, v = [], ix = [], en = (m, d, n) => Math.max(0, Math.min(n - 2, Math.floor((m - d) / paso)));
  const poner = l => { const n = v.length; v.push(...l); for (let i = 2; i < l.length; i++) ix.push(n, n + i - 1, n + i) };
  for (let t = 0; t < g.index.count; t += 3) {
    const l = [0, 1, 2].map(k => g.index.getX(t + k)).map(i => [p.getX(i), p.getY(i)]), xs = l.map(q => q[0]), ys = l.map(q => q[1]), i0 = en(Math.min(...xs), x0, w), i1 = en(Math.max(...xs), x0, w), j0 = en(Math.min(...ys), z0, h), j1 = en(Math.max(...ys), z0, h);
    let llano = true; for (let j = j0; j <= j1 + 1 && llano; j++) for (let i = i0; i <= i1 + 1; i++) if (Math.abs(a[j * w + i] - a[j0 * w + i0]) > .001) { llano = false; break } if (llano) { poner(l); continue }
    for (let j = j0; j <= j1; j++) {      // las casillas del borde llegan hasta donde haga falta
      const Y = z0 + j * paso; let fila = l; if (j > j0) fila = cortar(fila, 0, 1, Y); if (j < j1) fila = cortar(fila, 0, -1, -Y - paso); if (fila.length < 3) continue;
      for (let i = i0; i <= i1; i++) { const X = x0 + i * paso; let c = fila; if (i > i0) c = cortar(c, 1, 0, X); if (i < i1) c = cortar(c, -1, 0, -X - paso); if (c.length < 3) continue; for (const s of [1, -1]) { const m = cortar(c, -s, -s, -s * (X + Y + paso)); if (m.length > 2) poner(m) } }
    }
  }
  g.dispose(); return plana(v, ix);
}
/**
 * Un rectángulo de suelo con agujeros redondos [x, z, radio], hecho con los triángulos de la rejilla. Fuera de ella, donde todo sigue igual, una
 * sola casilla llega hasta el borde. Va en losas, para dibujar solo las que se ven.
 */
export function losas(x0, z0, x1, z1, fosos) {
  const lineas = (a, b, desde, cuantas) => [a, ...Array.from({ length: cuantas }, (_, i) => desde + i * campo.paso).filter(v => v > a && v < b), b], sitio = (l, m) => l.findLastIndex(q => q <= m);
  const xs = lineas(x0, x1, campo.x0, campo.w), zs = lineas(z0, z1, campo.z0, campo.h), W = xs.length - 1, H = zs.length - 1, r = [], quita = new Set(), LADO = 48;
  for (const [x, z, R] of fosos) {
    const i0 = sitio(xs, x - R - .5), i1 = sitio(xs, x + R + .5), j0 = sitio(zs, z - R - .5), j1 = sitio(zs, z + R + .5); if (i0 < 0 || j0 < 0 || i1 >= W || j1 >= H) continue; for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) quita.add(j * W + i);
    const s = new T.Shape(), c = new T.Path(), [a, b, d, e] = [xs[i0], zs[j0], xs[i1 + 1], zs[j1 + 1]]; s.moveTo(a, b); s.lineTo(d, b); s.lineTo(d, e); s.lineTo(a, e); c.absarc(x, z, R, 0, Math.PI * 2, true); s.holes.push(c); r.push(plegar(new T.ShapeGeometry(s, 40)));
  }
  for (let J = 0; J < H; J += LADO) for (let I = 0; I < W; I += LADO) {
    const n = Math.min(LADO, W - I) + 1, m = Math.min(LADO, H - J) + 1, v = [], ix = []; for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) v.push([xs[I + i], zs[J + j]]);
    for (let j = 0; j + 1 < m; j++) for (let i = 0; i + 1 < n; i++) { const k = j * n + i; if (!quita.has((J + j) * W + I + i)) ix.push(k, k + 1, k + n, k + 1, k + n + 1, k + n) } r.push(plana(v, ix));
  }
  return r;
}
