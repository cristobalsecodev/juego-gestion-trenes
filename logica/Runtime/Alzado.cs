using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>
    /// Lo que se levantan del suelo las curvas que pasan por encima de otras vías. Suben lo justo antes de cada una y vuelven a bajar, con la rampa más
    /// suave que quepa. No se guarda: sale de las vías que haya, así que si se quita la de abajo, la de arriba vuelve al suelo.
    /// </summary>
    public sealed class Alzado
    {
        /// <summary>De un carril al otro. Debajo cabe un tren con su catenaria, y aún queda sitio para el tablero.</summary>
        public const double AltoM = 8.7;
        /// <summary>De la cabeza del carril de arriba a lo más bajo de su tablero.</summary>
        public const double CantoM = 1.9;
        /// <summary>Las que puede haber una encima de otra, además de la del suelo.</summary>
        public const int NivelMaximo = 3;
        /// <summary>La rampa más suave y la más empinada, en milésimas, y de cuánto en cuánto se prueban.</summary>
        const int RampaMinima = 25, RampaMaxima = 50, Escalon = 5;
        /// <summary>Lo que va llano a cada lado del cruce. Los cambios de pendiente se redondean con la media de otro tanto.</summary>
        const double LlanoM = 16;
        /// <summary>Lo que va por el suelo en cada extremo, para que quepa el desvío.</summary>
        const double ExtremoM = 22;
        const double PasoM = 2; const int Lado = 4;     // dos medias de cuatro puntos a cada lado son esos 16 m

        readonly Dictionary<Pieza, float[]> altos = new Dictionary<Pieza, float[]>();
        /// <summary>Por qué alguna no puede subir, o null.</summary>
        public string Error { get; private set; }

        /// <summary>La altura sobre el suelo a trozos iguales, del principio al fin de una pieza. Null si va toda pegada a él.</summary>
        public float[] De(Pieza p) => p.Curva != null && altos.TryGetValue(p, out var a) ? a : null;
        public static double En(float[] a, double largo, double metros)
        {
            if (a == null) return 0; double u = Math.Max(0, Math.Min(1, metros / largo)) * (a.Length - 1); int i = Math.Min(a.Length - 2, (int)u); return a[i] + (a[i + 1] - a[i]) * (u - i);
        }

        /// <summary>«Niveles» dice qué curvas pasan por encima: cada una, de las que tienen menos nivel que ella. «Tuneles», por dónde va una bajo un monte; y «terreno», a qué altura está el suelo por ella.</summary>
        internal Alzado(IEnumerable<Pieza> piezas, IReadOnlyDictionary<Pieza, int> niveles, Func<Pieza, List<(double desde, double hasta)>> tuneles, Func<Pieza, Func<double, double>> terreno = null)
        {
            if (niveles.Count == 0) return; var todas = piezas.ToList(); int Nivel(Pieza p) => niveles.TryGetValue(p, out int n) ? n : 0;
            // De abajo arriba: hay que saber a qué altura va la de debajo.
            foreach (var c in niveles.OrderBy(n => n.Value).ThenBy(n => n.Key.Curva.Clave, StringComparer.Ordinal).Select(n => n.Key))
            {
                var pasa = Cruces(c, todas.Where(z => Nivel(z) < Nivel(c))).Select(x => (x.donde, alto: En(De(x.pieza), x.pieza.LargoM, x.enella) + AltoM)).ToList();
                var bucles = Bucles(c); if (pasa.Count == 0 && bucles.Count == 0) continue;
                var bajo = tuneles(c); var suelo = terreno?.Invoke(c); float[] h = null;
                // Si da la vuelta y se cruza a sí misma, sube la segunda vez que pasa o, si no puede, la primera.
                foreach (bool alFinal in bucles.Count > 0 ? new[] { true, false } : new[] { true })
                {
                    var suyos = pasa.ToList(); h = Subir(c.LargoM, suyos, bajo, suelo);
                    for (int i = 0; i < 4 && h != null && bucles.Any(q => Math.Abs(En(h, c.LargoM, q.a) - En(h, c.LargoM, q.b)) < AltoM - 0.05); i++)
                        h = i == 3 ? null : Subir(c.LargoM, suyos = pasa.Concat(bucles.Select(q => alFinal ? (q.b, En(h, c.LargoM, q.a) + AltoM) : (q.a, En(h, c.LargoM, q.b) + AltoM))).ToList(), bajo, suelo);
                    if (h != null) break;
                }
                if (h == null) { Error = pasa.Any(p => bajo.Any(t => p.donde > t.desde - LlanoM && p.donde < t.hasta + LlanoM)) ? "Bajo un monte no se puede pasar por encima de otra vía" : $"Para pasar por encima de una vía hacen falta unos {Math.Ceiling((ExtremoM + 2 * LlanoM + (pasa.Count == 0 ? AltoM : pasa.Max(p => p.alto)) * 1000 / RampaMaxima) / 10) * 10:0} m a cada lado"; return; }
                altos.Add(c, h);
            }
        }

        /// <summary>Dónde cruza una curva a cada una de esas vías: los metros por ella y por la otra. Donde solo se juntan no se cruzan.</summary>
        public static List<(double donde, Pieza pieza, double enella)> Cruces(Pieza c, IEnumerable<Pieza> otras)
        {
            var r = new List<(double donde, Pieza pieza, double enella)>(); double x0 = c.Esquinas.Min(e => e.x), x1 = c.Esquinas.Max(e => e.x), y0 = c.Esquinas.Min(e => e.y), y1 = c.Esquinas.Max(e => e.y);
            foreach (var z in otras)
            {
                if (z.Equals(c) || z.Esquinas.All(e => e.x < x0) || z.Esquinas.All(e => e.x > x1) || z.Esquinas.All(e => e.y < y0) || z.Esquinas.All(e => e.y > y1)) continue;
                // Justo entre dos piezas sale dos veces: es el mismo.
                foreach (var (a, b, _) in Cruce.Cortes(c.Esquinas, z.Esquinas, false)) if (!Cruce.SeJuntan(c, a, z) && !r.Any(q => Math.Abs(q.donde - a) < 0.5)) r.Add((a, z, b));
            }
            return r;
        }

        /// <summary>Dónde se cruza una curva a sí misma, si da la vuelta entera: los metros a los que pasa por ahí la primera vez y la segunda.</summary>
        public static List<(double a, double b)> Bucles(Pieza c) => Cruce.Cortes(c.Esquinas, c.Esquinas, true).Select(q => (q.a, q.b)).ToList();

        // La altura de una vía que tiene que estar así de alta en esos puntos, y en el suelo en sus extremos y en los túneles. Null si no hay sitio.
        // La rampa puede contar con lo que ya sube o baja el terreno, o sumarse a él, que ocupa menos por el lado que baja: vale la que deje la cuesta más suave.
        static float[] Subir(double largo, List<(double donde, double alto)> puntos, List<(double desde, double hasta)> bajo, Func<double, double> terreno)
        {
            int n = (int)Math.Ceiling(largo / PasoM); double paso = largo / n; const double Borde = LlanoM + PasoM, Redondeo = LlanoM - PasoM; float[] mejor = null; double menos = double.MaxValue;
            bool EnSuelo(double s) => s < ExtremoM + Redondeo || s > largo - ExtremoM - Redondeo || bajo.Any(t => s > t.desde - Redondeo && s < t.hasta + Redondeo);
            var suelo = new double[n + 1]; if (terreno != null) for (int i = 0; i <= n; i++) suelo[i] = terreno(i * paso); double Suelo(double s) { double u = Math.Max(0, Math.Min(n, s / paso)); int i = Math.Min(n - 1, (int)u); return suelo[i] + (suelo[i + 1] - suelo[i]) * (u - i); }
            for (int g = RampaMinima; g <= RampaMaxima; g += Escalon) foreach (bool cuenta in terreno == null ? new[] { false } : new[] { true, false })
            {
                double k = g / 1000.0; var h = new double[n + 1]; bool cabe = true;
                for (int i = 0; i <= n && cabe; i++)
                {
                    double s = i * paso; foreach (var p in puntos) { double lejos = Math.Abs(s - p.donde) - Borde; h[i] = Math.Max(h[i], lejos <= 0 ? p.alto : p.alto - k * lejos + (cuenta ? Suelo(p.donde + Math.Sign(s - p.donde) * Borde) - suelo[i] : 0)); }
                    cabe = h[i] < 1e-9 || !EnSuelo(s);
                }
                if (!cabe) continue;
                for (int v = 0; v < 2; v++) { var a = (double[])h.Clone(); for (int i = 0; i <= n; i++) { double s = 0; for (int j = -Lado; j <= Lado; j++) s += a[Math.Max(0, Math.Min(n, i + j))]; h[i] = s / (2 * Lado + 1); } }
                double cuesta = Enumerable.Range(1, n).Max(i => Math.Abs(h[i] + suelo[i] - h[i - 1] - suelo[i - 1])) / paso; if (cuesta > menos - 5e-4) continue;
                menos = cuesta; mejor = h.Select(x => (float)x).ToArray(); if (terreno == null) break;
            }
            return mejor;
        }
    }
}
