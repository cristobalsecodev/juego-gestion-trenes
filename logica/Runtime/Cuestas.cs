using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>Un sitio que está todo a la misma altura, en metros sobre la playa. Un cerro o un hoyo es un sitio de un solo punto.</summary>
    public sealed class Rellano { public int X, Y, HastaX, HastaY, AltoM; }

    /// <summary>
    /// El suelo de un mundo, que sube y baja tan poco a poco que la vía puede ir siempre pegada a él. La playa está a cero y cada zona, a su
    /// altura. Todo se construye encima: también los montes y sus túneles, que cuentan su altura desde aquí.
    /// </summary>
    public sealed class Cuestas
    {
        /// <summary>Lo más empinado que hay, en milésimas.</summary>
        public int Milesimas;
        /// <summary>La rejilla en la que se sabe la altura: su primera columna y su primera fila, y cuántas hay. Más allá sigue igual que en el borde.</summary>
        public int X, Y, Columnas, Filas;
        public List<Rellano> Rellanos = new List<Rellano>();

        const double PasoM = Relieve.PasoM;
        /// <summary>Cada cuánto se mide la altura de una vía, como mucho.</summary>
        internal const double CadaM = 10;
        // Los cambios de pendiente se redondean con la media de tantos puntos seguidos, tantas veces.
        const int Media = 5, Veces = 2;
        /// <summary>Lo que un rellano sigue llano por fuera. Al redondear, su borde sube o baja un par de centímetros.</summary>
        const double MargenM = 40;

        Relieve.Rejilla rejilla;
        public Relieve.Rejilla Alturas() => rejilla = rejilla ?? Levantar();

        /// <summary>Metros sobre la playa en un punto del plano.</summary>
        public double Altura(double x, double y)
        {
            var r = Alturas(); double u = Math.Max(0, Math.Min(r.Columnas - 1, x / PasoM - r.X)), v = Math.Max(0, Math.Min(r.Filas - 1, y / PasoM - r.Y)); int i = Math.Min(r.Columnas - 2, (int)u), j = Math.Min(r.Filas - 2, (int)v);
            u -= i; v -= j; int k = j * r.Columnas + i; var a = r.Alturas;
            return (a[k] * (1 - u) + a[k + 1] * u) * (1 - v) + (a[k + r.Columnas] * (1 - u) + a[k + r.Columnas + 1] * u) * v;
        }

        /// <summary>La altura cada pocos metros, a trozos iguales, a lo largo de unas piezas seguidas. Null si van todas por lo llano, a cero.</summary>
        internal float[] Perfil(IReadOnlyList<Pieza> piezas)
        {
            double largo = piezas.Sum(p => p.LargoM), s = 0; int n = Math.Max(1, (int)Math.Ceiling(largo / CadaM)), cual = 0; var r = new float[n + 1]; bool llano = true;
            for (int i = 0; i <= n; i++)
            {
                double m = largo * i / n; while (cual + 1 < piezas.Count && m > s + piezas[cual].LargoM) s += piezas[cual++].LargoM;
                var (x, y) = piezas[cual].En(Math.Min(m - s, piezas[cual].LargoM)); r[i] = (float)Altura(x, y); llano &= r[i] == 0;
            }
            return llano ? null : r;
        }

        // Entre los rellanos se va por el medio de lo más alto y lo más bajo que se puede estar sin pasar de la cuesta máxima desde ninguno. Se
        // hace cada dos puntos, que con tantos rellanos es lo que tarda, y al redondear no se nota.
        Relieve.Rejilla Levantar()
        {
            var r = new Relieve.Rejilla { X = X, Y = Y, Columnas = Columnas, Filas = Filas, Alturas = new float[Columnas * Filas] }; int w = Columnas / 2 + 1, h = Filas / 2 + 1; var ancha = new double[w * h]; double g = Milesimas / 1000.0;
            for (int j = 0; j < h; j++)
                for (int i = 0; i < w; i++)
                {
                    double x = (X + 2 * i) * PasoM, y = (Y + 2 * j) * PasoM, bajo = double.MinValue, alto = double.MaxValue;
                    foreach (var l in Rellanos) { double d = g * Lejos(l, x, y); if (l.AltoM - d > bajo) bajo = l.AltoM - d; if (l.AltoM + d < alto) alto = l.AltoM + d; }
                    ancha[j * w + i] = (bajo + alto) / 2;
                }
            var a = r.Alturas; for (int j = 0; j < Filas; j++) for (int i = 0; i < Columnas; i++) { int k = j / 2 * w + i / 2, d = i % 2, b = j % 2 * w; a[j * Columnas + i] = (float)((ancha[k] + ancha[k + d] + ancha[k + b] + ancha[k + b + d]) / 4); }
            for (int n = 0; n < Veces; n++) { for (int j = 0; j < Filas; j++) Redondear(a, j * Columnas, 1, Columnas); for (int i = 0; i < Columnas; i++) Redondear(a, i, Columnas, Filas); }
            return r;
        }

        static void Redondear(float[] a, int desde, int paso, int cuantos)
        {
            var antes = new float[cuantos]; for (int i = 0; i < cuantos; i++) antes[i] = a[desde + i * paso]; float En(int i) => antes[Math.Max(0, Math.Min(cuantos - 1, i))];
            for (int i = 0; i < cuantos; i++) { double s = 0; for (int k = -Media / 2; k <= Media / 2; k++) s += En(i + k); a[desde + i * paso] = (float)(s / Media); }
        }

        static double Margen(Rellano r) => r.X == r.HastaX && r.Y == r.HastaY ? 0 : MargenM;
        static double Lejos(Rellano r, double x, double y) { double a = Math.Max(0, Math.Max(r.X - x, x - r.HastaX)), b = Math.Max(0, Math.Max(r.Y - y, y - r.HastaY)); return Math.Max(0, Math.Sqrt(a * a + b * b) - Margen(r)); }
        static double Lejos(Rellano r, Rellano o) { double a = Math.Max(0, Math.Max(r.X - o.HastaX, o.X - r.HastaX)), b = Math.Max(0, Math.Max(r.Y - o.HastaY, o.Y - r.HastaY)); return Math.Max(0, Math.Sqrt(a * a + b * b) - Margen(r) - Margen(o)); }

        // ---- inventarlo

        /// <summary>
        /// Da una altura a cada zona y pone cerros y hoyos por medio. «Fijos» es lo que se queda a cero: la playa, con la línea general, y la costa.
        /// Las zonas altas quedan todo lo arriba que se puede. Donde hay que atravesar un monte, también se sube hasta él.
        /// </summary>
        internal static Cuestas Inventar(double k, Trazado.Terreno limites, List<Relieve.Llano> fijos, List<(Relieve.Llano sitio, bool alta)> zonas, List<Monte> montes, bool conMar, ulong semilla, Rio rio = null)
        {
            const double C = Trazado.CeldaM, F = Trazado.SeparacionM; const int margen = 24; const double cada = 450;
            var azar = new Azar(semilla ^ 0xC2B2AE3D27D4EB4Ful); double Suerte(double a, double b) => a + (b - a) * azar.Entre(0, 1000) / 1000.0;
            var r = new Cuestas { Milesimas = (int)Math.Round(10 + 36 * k), X = limites.XMin - margen, Y = (int)Math.Floor(limites.FilaMin * F / PasoM) - margen }; r.Columnas = limites.XMax + margen - r.X + 1; r.Filas = (int)Math.Ceiling(limites.FilaMax * F / PasoM) + margen - r.Y + 1;
            var quiere = new List<double>(); double subida = 14 + 60 * k;
            void Poner(Relieve.Llano l, double alto) { r.Rellanos.Add(new Rellano { X = l.X, Y = l.Y, HastaX = l.HastaX, HastaY = l.HastaY }); quiere.Add(alto); }
            void Punto(double x, double y, double alto) { int a = (int)Math.Round(x), b = (int)Math.Round(y); Poner(new Relieve.Llano { X = a, Y = b, HastaX = a, HastaY = b }, alto); }
            foreach (var l in fijos) Poner(l, 0); int suyos = r.Rellanos.Count; if (rio != null) foreach (var p in rio.Puntos) Punto(p.X, p.Y, 0);
            foreach (var (l, alta) in zonas.OrderBy(z => z.alta ? 0 : 1)) Poner(l, subida * (alta ? Suerte(0.7, 1) : Suerte(-0.45, 0.65)));
            foreach (var m in montes) Punto((m.X + m.HastaX) / 2.0, (m.Y + m.HastaY) / 2.0, subida * Suerte(0.4, 1));
            for (double y = limites.FilaMin * F + cada / 2; y < limites.FilaMax * F; y += cada) for (double x = limites.XMin * C + cada / 2; x < limites.XMax * C; x += cada) Punto(x + Suerte(-0.4, 0.4) * cada, y + Suerte(-0.4, 0.4) * cada, subida * Suerte(-0.6, 1));

            // Lo que puede cambiar la altura de uno a otro, yendo si hace falta por los demás. Así, al fijarlos uno a uno siempre queda alguna que vale para todos.
            int n = r.Rellanos.Count; var puede = new int[n, n]; for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) puede[i, j] = (int)Math.Min(1e6, Lejos(r.Rellanos[i], r.Rellanos[j]) * r.Milesimas / 1000.0);
            for (int q = 0; q < n; q++) for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) if (puede[i, q] + puede[q, j] < puede[i, j]) puede[i, j] = puede[i, q] + puede[q, j];
            if (rio != null)
            {
                // El suelo del río no baja nunca hacia donde viene: sube todo lo que puede, sin prisa.
                int m = rio.Puntos.Count; double s = 0; var h = new int[m]; for (int i = 0; i < m; i++) { if (i > 0) s += Math.Sqrt(Math.Pow(rio.Puntos[i].X - rio.Puntos[i - 1].X, 2) + Math.Pow(rio.Puntos[i].Y - rio.Puntos[i - 1].Y, 2)); h[i] = (int)Math.Min(subida * 0.7, 0.4 * r.Milesimas / 1000.0 * s); for (int j = 0; j < suyos; j++) h[i] = Math.Min(h[i], puede[suyos + i, j]); }
                for (bool cambia = true; cambia;) { cambia = false; for (int i = m - 1; i >= 0; i--) for (int j = 0; j < m; j++) { int tope = h[j] + (j > i ? 0 : puede[suyos + i, suyos + j]); if (tope < h[i]) { h[i] = tope; cambia = true; } } }
                for (int i = 0; i < m; i++) quiere[suyos + i] = h[i];
            }
            for (int i = 0; i < n; i++)
            {
                int bajo = -1000000, alto = 1000000; for (int j = 0; j < i; j++) { bajo = Math.Max(bajo, r.Rellanos[j].AltoM - puede[i, j]); alto = Math.Min(alto, r.Rellanos[j].AltoM + puede[i, j]); }
                double suya = quiere[i]; if (conMar) suya = Math.Abs(suya); r.Rellanos[i].AltoM = Math.Max(bajo, Math.Min(alto, (int)Math.Round(suya)));      // junto al mar no hay nada por debajo de él
            }
            return r;
        }
    }
}
