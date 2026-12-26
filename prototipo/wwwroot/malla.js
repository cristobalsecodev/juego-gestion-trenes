// Las doce cuadrículas del terreno, como en Malla.cs: iguales, giradas de 15 en 15 grados alrededor del mismo punto. Cuál es va dentro de la x.
const ANCHO = 4096;
export const CUANTAS = 12;
/** En cuál está un punto, por su x. */
export const mallaDe = x => Math.floor((x + ANCHO / 2) / ANCHO);
/** Cuánto está girada, en radianes y en el sentido del reloj: de -90 a 75 grados. */
export const giroDe = k => (k < CUANTAS / 2 ? k : k - CUANTAS) * Math.PI / 12;
/** Gira un punto del plano alrededor del centro. */
export const girado = (g, x, y) => { if (!g) return [x, y]; const c = Math.cos(g), s = Math.sin(g); return [x * c - y * s, x * s + y * c] };
/** Dónde está, en metros, un punto de cualquiera de ellas; y el punto de una que queda más cerca de un sitio. */
export const aMetros = (x, fila, celda, paso) => { const k = mallaDe(x); return girado(giroDe(k), (x - k * ANCHO) * celda, fila * paso) };
export const masCerca = (k, x, y, celda, paso) => { const [u, v] = girado(-giroDe(k), x, y); return [Math.round(u / celda) + k * ANCHO, Math.round(v / paso)] };

// Un rectángulo viene como [x0, y0, x1, y1] y, si está girado, con su giro detrás: los metros se cuentan entonces a lo largo de él.
export const medio = r => r && girado(r[4], (r[0] + r[2]) / 2, (r[1] + r[3]) / 2);
export const esquinas = ([a, b, d, e, g], m = 0) => [[a - m, b - m], [d + m, b - m], [d + m, e + m], [a - m, e + m]].map(p => girado(g, ...p));
export const estaEn = ([a, b, d, e, g], x, y, m = 0) => { if (g) [x, y] = girado(-g, x, y); return x > a - m && x < d + m && y > b - m && y < e + m };
/** El punto de en medio de su lado de arriba: ahí va su nombre. */
export const encimaDe = r => { const e = esquinas(r); return [medio(r)[0], Math.min(...e.map(p => p[1]))] };
/** Dibuja algo como si no estuviera girado. */
export const alGiro = (c, g, hacer) => { if (!g) return hacer(); c.save(); c.rotate(g); hacer(); c.restore() };
export const rellenar = (c, [a, b, d, e, g], m = 0) => alGiro(c, g, () => c.fillRect(a - m, b - m, d - a + 2 * m, e - b + 2 * m));
