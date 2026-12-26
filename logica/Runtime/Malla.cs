using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>
    /// Las cuadrículas del terreno. Hay doce iguales, giradas de 15 en 15 grados alrededor del mismo punto: la primera va a lo largo del plano. Cada
    /// vía recta y cada edificio están en una y, dentro de ella, nada cambia: vale lo mismo que si no estuviera girada. De una a otra se pasa con una curva.
    /// La que es va dentro de la X, que en cada una empieza a contar más lejos: así un punto son siempre dos números, y los de la primera son los de siempre.
    /// </summary>
    public static class Malla
    {
        public const int Cuantas = 12;
        public const double PasoGrados = 15;
        const int Ancho = 4096;

        /// <summary>En cuál está un punto, por su X. Si no es ninguna de las doce, ese punto no existe.</summary>
        public static int De(double x) => x >= -Ancho / 2 && x < Ancho / 2 ? 0 : (int)Math.Floor((x + Ancho / 2) / Ancho);
        /// <summary>La X que tiene dentro de la suya, sin contar cuál es.</summary>
        internal static double Dentro(double x) => x - De(x) * Ancho;
        /// <summary>Cuánto está girada, en el sentido del reloj: de -90 a 75. Así, en todas, hacia delante es hacia la derecha del plano o justo hacia arriba.</summary>
        public static double Grados(int malla) => malla < Cuantas / 2 ? malla * PasoGrados : malla * PasoGrados - 180;
        internal static double Grados(double x) => Grados(De(x));

        static (double cos, double sen) Giro(int malla) { double a = Grados(malla) * Math.PI / 180; return malla == 6 ? (0, -1) : (Math.Cos(a), Math.Sin(a)); }
        /// <summary>Un punto que se mide a lo largo de una de ellas, en metros del plano: a la derecha y hacia abajo.</summary>
        public static (double x, double y) AlPlano(int malla, double x, double y) { if (malla == 0) return (x, y); var (c, s) = Giro(malla); return (x * c - y * s, x * s + y * c); }
        /// <summary>Y al revés.</summary>
        public static (double x, double y) DelPlano(int malla, double x, double y) { if (malla == 0) return (x, y); var (c, s) = Giro(malla); return (x * c + y * s, y * c - x * s); }

        /// <summary>Dónde está un punto de cualquiera de ellas, en metros a la derecha y hacia abajo en el plano.</summary>
        public static (double x, double y) Metros(double x, double fila) { int m = De(x); return AlPlano(m, (x - m * Ancho) * Trazado.CeldaM, fila * Trazado.SeparacionM); }
        /// <summary>El punto de una de ellas que queda más cerca de un sitio del plano.</summary>
        public static (int x, int fila) Cerca(int malla, double x, double y) { var (u, v) = DelPlano(malla, x, y); return ((int)Math.Round(u / Trazado.CeldaM) + malla * Ancho, (int)Math.Round(v / Trazado.SeparacionM)); }
        /// <summary>El de la primera que queda más cerca de ese otro. Es la que usan los límites del terreno y las zonas.</summary>
        internal static (int x, int fila) EnLaPrimera(int x, int fila) { if (De(x) == 0) return (x, fila); var (u, v) = Metros(x, fila); return Cerca(0, u, v); }
        /// <summary>Una postura en un punto, con el rumbo contado desde su cuadrícula: 90 es hacia delante.</summary>
        public static Postura Postura(double x, double fila, double rumbo) { var (u, v) = Metros(x, fila); return new Postura(u, -v, rumbo + Grados(x)); }
    }

    /// <summary>Un trozo de suelo rectangular, con los lados a lo largo de una cuadrícula. Los metros se cuentan en ella; si es la primera, son los del plano.</summary>
    public readonly struct Rectangulo
    {
        public readonly int malla; public readonly double x0, y0, x1, y1;
        public Rectangulo(int malla, double x0, double y0, double x1, double y1) { this.malla = malla; this.x0 = x0; this.y0 = y0; this.x1 = x1; this.y1 = y1; }
        public void Deconstruct(out double x0, out double y0, out double x1, out double y1) { x0 = this.x0; y0 = this.y0; x1 = this.x1; y1 = this.y1; }

        /// <summary>Sus cuatro esquinas, en metros a la derecha y hacia abajo en el plano, dando la vuelta.</summary>
        public (double x, double y)[] Esquinas => new[] { Malla.AlPlano(malla, x0, y0), Malla.AlPlano(malla, x1, y0), Malla.AlPlano(malla, x1, y1), Malla.AlPlano(malla, x0, y1) };
        /// <summary>El que lo contiene, sin girar.</summary>
        public (double x0, double y0, double x1, double y1) Caja { get { if (malla == 0) return (x0, y0, x1, y1); var e = Esquinas; return (e.Min(p => p.x), e.Min(p => p.y), e.Max(p => p.x), e.Max(p => p.y)); } }

        /// <summary>Si se pisa con otro. Dos rectángulos no se pisan cuando, mirando a lo largo de un lado de alguno de los dos, queda uno detrás del otro.</summary>
        public bool Pisa(Rectangulo o)
        {
            if (o.malla == malla) return x0 < o.x1 && o.x0 < x1 && y0 < o.y1 && o.y0 < y1;
            return !Aparte(o) && !o.Aparte(this);
        }
        bool Aparte(Rectangulo o) { int m = malla; var e = o.Esquinas.Select(p => Malla.DelPlano(m, p.x, p.y)).ToList(); return e.Min(p => p.x) >= x1 || e.Max(p => p.x) <= x0 || e.Min(p => p.y) >= y1 || e.Max(p => p.y) <= y0; }

        /// <summary>Lo que hay de él a un segmento del plano.</summary>
        public double Distancia((double x, double y) a, (double x, double y) b)
        {
            a = Malla.DelPlano(malla, a.x, a.y); b = Malla.DelPlano(malla, b.x, b.y); var (l0, t0, l1, t1) = this;
            // La distancia es convexa: basta con ir cerrando el tramo.
            double D(double u) { double x = a.x + (b.x - a.x) * u, y = a.y + (b.y - a.y) * u, dx = Math.Max(0, Math.Max(l0 - x, x - l1)), dy = Math.Max(0, Math.Max(t0 - y, y - t1)); return Math.Sqrt(dx * dx + dy * dy); }
            double i = 0, j = 1; for (int k = 0; k < 40; k++) { double p = i + (j - i) / 3, q = j - (j - i) / 3; if (D(p) <= D(q)) j = q; else i = p; }
            return D((i + j) / 2);
        }

        /// <summary>Puntos suyos, repartidos por todo él y por sus bordes, a no más de esos metros.</summary>
        internal IEnumerable<(double x, double y)> Puntos(double cada)
        {
            int n = 1 + (int)((x1 - x0) / cada), m = 1 + (int)((y1 - y0) / cada);
            for (int i = 0; i <= n; i++) for (int j = 0; j <= m; j++) yield return Malla.AlPlano(malla, x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / m);
        }
    }
}
