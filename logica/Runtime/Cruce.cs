using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>Lo que un tren que va solo no puede compartir con otro: una vía o un cruce.</summary>
    internal interface IReservable { }

    /// <summary>
    /// Donde una vía atraviesa otra a su misma altura: una travesía de la cuadrícula, una curva que cruza cualquier vía, o dos rectas de distinta dirección. No se puede ir de una
    /// a otra y, mientras hay algo encima por una de las dos, por la otra no se pasa.
    /// </summary>
    public sealed class Cruce : IReservable
    {
        /// <summary>La mitad de lo ancho que es un tren, con algo de holgura.</summary>
        const double MitadM = 1.7;
        /// <summary>Lo más que cierra a cada lado. Con ángulos pequeños los trenes se rozarían desde mucho más lejos, pero cerca de un cruce se puede dejar un vagón, igual que cerca de un desvío.</summary>
        internal const double CierraM = 8;
        /// <summary>Con menos ángulo que este no hay modelo de cruce. Las travesías de la cuadrícula tienen el suyo.</summary>
        internal const double MenorConModelo = 23.5;

        /// <summary>Por dónde pasa cada una de las dos vías: el tramo, y los metros desde su extremo A. Si justo ahí acaba un tramo y empieza otro, están los dos.</summary>
        public IReadOnlyList<(Tramo tramo, double metros)> Una { get; internal set; }
        public IReadOnlyList<(Tramo tramo, double metros)> Otra { get; internal set; }
        /// <summary>El punto donde se cortan, mirando hacia donde va cada una de A a B.</summary>
        public Postura PorUna { get; internal set; }
        public Postura PorOtra { get; internal set; }

        /// <summary>El ángulo con el que se cruzan, de 0 a 90 grados.</summary>
        public double AnguloGrados { get { double g = Math.Abs(Postura.Normal(PorOtra.Rumbo - PorUna.Rumbo)); return g > 90 ? 180 - g : g; } }
        /// <summary>Lo que hay que apartarse para que no se toquen dos trenes, uno en cada vía.</summary>
        internal double HolguraM { get; private set; }
        /// <summary>A menos de esto del centro, un vehículo está encima.</summary>
        public double MargenM { get; private set; }

        /// <summary>Todos los tramos a los que llega por cada una de las dos vías. Si está cerca del final de uno, también el siguiente, con el punto fuera de él.</summary>
        internal readonly List<(Tramo tramo, double metros)>[] alcance = { new List<(Tramo, double)>(), new List<(Tramo, double)>() };

        /// <summary>Si un corte está encima, por una de las dos vías.</summary>
        internal bool Pisa(Corte c, bool otra) => c.Ocupacion().Any(o => alcance[otra ? 1 : 0].Any(l => l.tramo == o.tramo && o.desde < l.metros + MargenM - 1e-3 && o.hasta > l.metros - MargenM + 1e-3));
        internal bool Pisa(Corte c) => Pisa(c, false) || Pisa(c, true);

        /// <summary>
        /// Los que hay en un camino para un tren que tiene la cola a esos metros de su principio y va a recorrer otros tantos. De cada uno,
        /// cuánto habrá recorrido cuando su cabeza llegue y cuando su cola lo deje libre.
        /// </summary>
        internal static List<(Cruce cruce, double entra, double libre)> EnCamino(IEnumerable<Paso> camino, double cola, double largo, double metros)
        {
            var r = new List<(Cruce cruce, double entra, double libre)>(); double s = 0;
            foreach (var p in camino)
            {
                foreach (var (x, m, _) in p.Cruces)
                {
                    double entra = s + m - x.MargenM - cola - largo, libre = s + m + x.MargenM - cola;
                    if (libre > 1e-3 && entra < metros - 1e-3 && !r.Any(q => q.cruce == x && Math.Abs(q.entra - entra) < 0.01)) r.Add((x, entra, libre));
                }
                s += p.Tramo.LongitudM;
            }
            return r.OrderBy(q => q.entra).ToList();
        }

        // ---- encontrarlos

        /// <summary>Todos los que hay en unas vías. Las de distinto nivel no se cruzan: una pasa por encima de la otra.</summary>
        internal static List<Cruce> Buscar(IReadOnlyList<Tramo> tramos, Dictionary<(int x, int fila), Trazado.Union> uniones, Func<Pieza, int> nivel)
        {
            var donde = new Dictionary<Pieza, (Tramo tramo, double desde)>(); foreach (var t in tramos) { double s = 0; foreach (var z in t.Piezas) { donde.Add(z, (t, s)); s += z.LargoM; } }
            var r = new List<Cruce>(); (Tramo, double) En(Pieza z, double metros) { var (t, desde) = donde[z]; return (t, desde + metros); }
            foreach (var u in uniones.OrderBy(u => u.Key.x).ThenBy(u => u.Key.fila).Select(u => u.Value).Where(u => u.Total == 4))
            {
                List<(Tramo, double)> Via(Func<int, bool> cual) => u.Izquierda.Where(p => cual(p.Baja)).Select(p => En(p.Pieza, p.Pieza.LargoM)).Concat(u.Derecha.Where(p => cual(p.Baja)).Select(p => En(p.Pieza, 0))).GroupBy(x => x.Item1).Select(g => g.First()).ToList();
                r.Add(new Cruce { Una = Via(b => b == 0), Otra = Via(b => b != 0) });
            }

            // Las curvas, con cada una de las demás vías y con ellas mismas. Y las rectas de las cuadrículas giradas, con las de las otras.
            var todas = donde.Keys.ToList(); var curvas = todas.Where(z => z.Curva != null).ToList(); var cajas = todas.ToDictionary(z => z, z => Caja(z.Esquinas)); var hechas = new HashSet<Pieza>(); var rectas = new List<(Cruce cruce, (int, int, int, int) de, (double x, double y) sitio)>();
            foreach (var c in curvas.Concat(todas.Where(z => z.Curva == null && Malla.De(z.X) != 0)))
            {
                hechas.Add(c); var suya = cajas[c]; bool recta = c.Curva == null; int malla = Malla.De(c.X), primero = r.Count;
                foreach (var z in todas)
                {
                    bool misma = z.Equals(c); if (recta && (z.Curva != null || Malla.De(z.X) == malla) || hechas.Contains(z) && !misma || !SeTocan(suya, cajas[z]) || (misma ? nivel(c) > 0 : nivel(c) != nivel(z))) continue;
                    foreach (var (sa, sb, _) in Cortes(c.Esquinas, z.Esquinas, misma))
                    {
                        if (!misma && SeJuntan(c, sa, z)) continue;
                        // Justo entre dos piezas sale dos veces: es el mismo. Entre dos rectas, puede serlo de las dos.
                        var una = En(c, sa); var otra = En(z, sb); if (recta)
                        {
                            bool alReves = Malla.De(z.X) < malla; var (p, q) = alReves ? (z, c) : (c, z); if (alReves) (una, otra) = (otra, una); var sitio = c.En(sa); var de = (Malla.De(p.X), p.Baja, Malla.De(q.X), q.Baja);
                            int k = rectas.FindIndex(x => x.de == de && Math.Abs(x.sitio.x - sitio.x) + Math.Abs(x.sitio.y - sitio.y) < 0.5); if (k < 0) { var nuevo = new Cruce { Una = new[] { una }, Otra = new[] { otra } }; r.Add(nuevo); rectas.Add((nuevo, de, sitio)); continue; }
                            var ya = rectas[k].cruce; if (ya.Una.All(x => x.tramo != una.Item1)) ya.Una = ya.Una.Append(una).ToList(); if (ya.Otra.All(x => x.tramo != otra.Item1)) ya.Otra = ya.Otra.Append(otra).ToList(); continue;
                        }
                        var mismo = r.Skip(primero).FirstOrDefault(x => Math.Abs(x.Una[0].metros - una.Item2) < 0.5 && (x.Otra[0].tramo == otra.Item1 ? Math.Abs(x.Otra[0].metros - otra.Item2) < 0.5 : Seguidos(x.Otra[0], otra)));
                        if (mismo == null) r.Add(new Cruce { Una = new[] { una }, Otra = new[] { otra } }); else if (mismo.Otra.All(x => x.tramo != otra.Item1)) mismo.Otra = mismo.Otra.Append(otra).ToList();
                    }
                }
            }
            var ejes = new Dictionary<Tramo, Eje>(); Eje De(Tramo t) => ejes.TryGetValue(t, out var e) ? e : ejes[t] = new Eje(t.Piezas.SelectMany(z => z.Esquinas).Select(p => (p.x, -p.y)));
            foreach (var x in r) { x.Ajustar(De(x.Una[0].tramo), De(x.Otra[0].tramo)); x.alcance[0].AddRange(x.Una); x.alcance[1].AddRange(x.Otra); }
            return r;
        }

        /// <summary>Dónde se cortan dos vías, a cuántos metros del principio de cada una, y el seno del ángulo. Una vía también se puede cortar a sí misma.</summary>
        internal static IEnumerable<(double a, double b, double seno)> Cortes(IReadOnlyList<(double x, double y)> a, IReadOnlyList<(double x, double y)> b, bool misma)
        {
            var caja = Caja(b); double s = 0;
            for (int i = 0; i + 1 < a.Count; s += Largo(a[i], a[i + 1]), i++)
            {
                if (!SeTocan(Caja(new[] { a[i], a[i + 1] }), caja)) continue; double q = 0;
                for (int k = 0; k + 1 < b.Count; q += Largo(b[k], b[k + 1]), k++)
                    if (!(misma && k < i + 2) && Donde(a[i], a[i + 1], b[k], b[k + 1]) is var (u, v)) { double l = Largo(a[i], a[i + 1]), m = Largo(b[k], b[k + 1]); yield return (s + u * l, q + v * m, Math.Abs((a[i + 1].x - a[i].x) * (b[k + 1].y - b[k].y) - (a[i + 1].y - a[i].y) * (b[k + 1].x - b[k].x)) / (l * m)); }
            }
        }

        /// <summary>Si, a esos metros de una curva, es que la otra vía sale de ella: ahí se tocan, pero no se cruzan.</summary>
        internal static bool SeJuntan(Pieza c, double metros, Pieza z) => metros < 1 && (z.Inicio.Equals(c.Inicio) || z.Fin.Equals(c.Inicio)) || metros > c.LargoM - 1 && (z.Inicio.Equals(c.Fin) || z.Fin.Equals(c.Fin));

        // Un tramo acaba donde empieza el otro.
        static bool Seguidos((Tramo tramo, double metros) a, (Tramo tramo, double metros) b) => (a.metros < 0.5 || a.metros > a.tramo.LongitudM - 0.5) && (b.metros < 0.5 || b.metros > b.tramo.LongitudM - 0.5);
        static double Largo((double x, double y) a, (double x, double y) b) => Math.Sqrt((b.x - a.x) * (b.x - a.x) + (b.y - a.y) * (b.y - a.y));
        static (double x0, double y0, double x1, double y1) Caja(IReadOnlyList<(double x, double y)> e) => (e.Min(p => p.x), e.Min(p => p.y), e.Max(p => p.x), e.Max(p => p.y));
        static bool SeTocan((double x0, double y0, double x1, double y1) a, (double x0, double y0, double x1, double y1) b) => a.x0 <= b.x1 + 0.01 && b.x0 <= a.x1 + 0.01 && a.y0 <= b.y1 + 0.01 && b.y0 <= a.y1 + 0.01;
        // En qué parte de cada segmento se cortan, o null.
        static (double u, double v)? Donde((double x, double y) a, (double x, double y) b, (double x, double y) c, (double x, double y) d)
        {
            double ax = b.x - a.x, ay = b.y - a.y, cx = d.x - c.x, cy = d.y - c.y, k = ax * cy - ay * cx; if (Math.Abs(k) < 1e-9) return null;
            double u = ((c.x - a.x) * cy - (c.y - a.y) * cx) / k, v = ((c.x - a.x) * ay - (c.y - a.y) * ax) / k; const double e = 1e-7;
            return u < -e || u > 1 + e || v < -e || v > 1 + e ? ((double, double)?)null : (u, v);
        }

        // Las reglas miden por las esquinas, y la vía de verdad va por el arco: se busca dónde se cortan los arcos.
        void Ajustar(Eje una, Eje otra)
        {
            double a = Una[0].metros, b = Otra[0].metros;
            for (int i = 0; ; i++)
            {
                PorUna = una.En(a); PorOtra = otra.En(b); if (i == 6) break; double r = PorUna.Rumbo * Math.PI / 180, q = PorOtra.Rumbo * Math.PI / 180, dx = PorOtra.X - PorUna.X, dz = PorOtra.Z - PorUna.Z, k = Math.Sin(r) * Math.Cos(q) - Math.Cos(r) * Math.Sin(q);
                a += (dx * Math.Cos(q) - dz * Math.Sin(q)) / k; b += (dx * Math.Cos(r) - dz * Math.Sin(r)) / k;
            }
            if (Una.Count == 1) Una = new[] { (Una[0].tramo, a) }; if (Otra.Count == 1) Otra = new[] { (Otra[0].tramo, b) };
            double g = AnguloGrados * Math.PI / 180; HolguraM = MitadM * (1 + Math.Cos(g)) / Math.Sin(g); MargenM = Math.Min(CierraM, HolguraM);
        }
    }
}
