using System;
using System.Collections.Generic;
using System.Linq;
using Newtonsoft.Json;

namespace Trenes.Logica
{
    /// <summary>
    /// Un río que cruza el mapa por el fondo de su valle. Las vías lo pasan por un puente, que sale solo donde hace falta, como los túneles: no hay
    /// que pedirlo ni cuesta nada. Lo que no se puede es levantar un edificio en él.
    /// </summary>
    public sealed class Rio
    {
        /// <summary>Un punto por el que pasa, en metros del plano, y lo que baja el fondo del valle desde el suelo, en decímetros.</summary>
        public sealed class Punto { public int X, Y, HondoDm; }

        /// <summary>De donde acaba a donde viene. Los de los extremos quedan fuera del mapa, y más allá sigue recto.</summary>
        public List<Punto> Puntos = new List<Punto>();

        /// <summary>De orilla a orilla, en el fondo del valle, y lo que se aparta la ladera por cada metro que sube.</summary>
        public const double AnchoM = 26, TaludM = 1.6;
        /// <summary>Lo que baja el agua desde el fondo del valle.</summary>
        public const double AguaM = 1.1;
        /// <summary>Lo que hay desde el medio del río hasta donde el suelo vuelve a estar a su altura.</summary>
        public static double MedioM(double hondo) => AnchoM / 2 + TaludM * hondo;
        // El puente empieza un poco antes, para que la vía no se asome por un lado.
        const double AsomaM = 3;
        // Entre dos puentes tan seguidos no se vuelve a pisar tierra.
        const double EntrePuentesM = 24;

        // ---- por dónde va

        /// <summary>Su línea, cada pocos metros. Pasa suavemente cerca de los puntos.</summary>
        [JsonIgnore] public IReadOnlyList<(double x, double y, double hondo)> Cauce => cauce = cauce ?? Trazar();
        List<(double x, double y, double hondo)> cauce;
        const int Trozos = 6; const double CasillaM = 54;
        Dictionary<(int, int), List<int>> cerca;

        List<(double x, double y, double hondo)> Trazar()
        {
            var r = new List<(double, double, double)>(); Punto P(int i) => Puntos[Math.Max(0, Math.Min(Puntos.Count - 1, i))];
            for (int i = 0; i + 1 < Puntos.Count; i++)
                for (int q = 0; q < Trozos || (q == Trozos && i + 2 == Puntos.Count); q++)
                {
                    double u = (double)q / Trozos, v = 1 - u, a = v * v * v / 6, d = u * u * u / 6, b = (3 * u * u * u - 6 * u * u + 4) / 6, c = 1 - a - b - d; Punto p = P(i - 1), s = P(i), t = P(i + 1), z = P(i + 2);
                    r.Add((a * p.X + b * s.X + c * t.X + d * z.X, a * p.Y + b * s.Y + c * t.Y + d * z.Y, (a * p.HondoDm + b * s.HondoDm + c * t.HondoDm + d * z.HondoDm) / 10));
                }
            return r;
        }

        /// <summary>Metros que faltan para salir de su valle, o cero si ese punto está fuera.</summary>
        public double Dentro(double x, double y) => Math.Max(0, Dentro(x, y, 0));

        double Dentro(double x, double y, double mas)
        {
            var l = Cauce;
            if (cerca == null)
            {
                cerca = new Dictionary<(int, int), List<int>>();
                for (int i = 0; i + 1 < l.Count; i++)
                {
                    double m = MedioM(Math.Max(l[i].hondo, l[i + 1].hondo)) + 3 * AsomaM; int De(double a, double b) => (int)Math.Floor((Math.Min(a, b) - m) / CasillaM); int A(double a, double b) => (int)Math.Floor((Math.Max(a, b) + m) / CasillaM);
                    for (int a = De(l[i].x, l[i + 1].x); a <= A(l[i].x, l[i + 1].x); a++) for (int b = De(l[i].y, l[i + 1].y); b <= A(l[i].y, l[i + 1].y); b++) { if (!cerca.TryGetValue((a, b), out var c)) cerca[(a, b)] = c = new List<int>(); c.Add(i); }
                }
            }
            double r = -1e9; if (!cerca.TryGetValue(((int)Math.Floor(x / CasillaM), (int)Math.Floor(y / CasillaM)), out var estos)) return r;
            foreach (int i in estos)
            {
                var (a, b) = (l[i], l[i + 1]); double dx = b.x - a.x, dy = b.y - a.y, u = Math.Max(0, Math.Min(1, ((x - a.x) * dx + (y - a.y) * dy) / Math.Max(1e-9, dx * dx + dy * dy))), ex = x - a.x - u * dx, ey = y - a.y - u * dy;
                r = Math.Max(r, MedioM(a.hondo + (b.hondo - a.hondo) * u) + mas - Math.Sqrt(ex * ex + ey * ey));
            }
            return r;
        }

        /// <summary>Lo que baja la ladera, o el fondo, en un punto del plano.</summary>
        public double Hondo(double x, double y)
        {
            double d = Dentro(x, y); if (d <= 0) return 0; var l = Cauce; double mejor = double.MaxValue, h = 0;
            foreach (int i in cerca[((int)Math.Floor(x / CasillaM), (int)Math.Floor(y / CasillaM))]) { double ex = l[i].x - x, ey = l[i].y - y; if (ex * ex + ey * ey < mejor) { mejor = ex * ex + ey * ey; h = l[i].hondo; } }
            return Math.Min(h, d / TaludM);
        }

        /// <summary>Si en ese rectángulo hay algo de su valle.</summary>
        public bool Toca(double x0, double y0, double x1, double y1)
        {
            int n = 1 + (int)((x1 - x0) / 7), m = 1 + (int)((y1 - y0) / 7);
            for (int i = 0; i <= n; i++) for (int j = 0; j <= m; j++) if (Dentro(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / m) > 0) return true;
            return false;
        }

        /// <summary>Por dónde va sobre un puente una vía, en metros desde el principio de sus piezas.</summary>
        internal List<(double desde, double hasta)> Puentes(IEnumerable<Pieza> piezas)
        {
            var r = new List<(double desde, double hasta)>(); double s = 0, antes = 0, ha = -1, de = -1; bool primero = true;
            void Mirar(double en, double h)
            {
                double corte = primero || h == ha ? en : antes + (en - antes) * Math.Max(0, Math.Min(1, -ha / (h - ha)));
                if (h > 0 && de < 0) de = corte; else if (h <= 0 && de >= 0) { r.Add((de, corte)); de = -1; }
                antes = en; ha = h; primero = false;
            }
            foreach (var p in piezas)
            {
                int n = Math.Max(1, (int)Math.Ceiling(p.LargoM / 3));
                for (int i = primero ? 0 : 1; i <= n; i++) { double m = p.LargoM * i / n; var (x, y) = p.En(m); Mirar(s + m, Dentro(x, y, AsomaM)); }
                s += p.LargoM;
            }
            if (de >= 0) r.Add((de, s));
            for (int i = r.Count - 1; i > 0; i--) if (r[i].desde - r[i - 1].hasta < EntrePuentesM) { r[i - 1] = (r[i - 1].desde, r[i].hasta); r.RemoveAt(i); }
            return r;
        }

        // ---- inventarlo

        const double PasoM = 27; const int Intentos = 60, Buenos = 6;
        // Lo que se acerca a una zona y al borde del mapa. Las curvas que da no son más cerradas que esto: si no, sus dos orillas se cruzarían.
        const double HolguraM = 26, BordeM = 81, RadioM = 75;

        /// <summary>
        /// Lo más hondo que es su valle según lo escarpado que sea el mapa, de 0 a 1.
        /// </summary>
        static double Hondo(double k) => 4 + 18.5 * k;
        // Junto al mar no puede ir más bajo que él.
        const double HondoEnElMar = 1.4;

        /// <summary>
        /// Busca por dónde llevar un río de un lado a otro del mapa, sin tocar ni la playa ni las zonas y por donde menos monte hay. De varios se
        /// queda con el que deja al otro lado más o menos la mitad de las zonas. Si hay mar, acaba en él. Si un
        /// valle tan hondo no cabe, o no separa nada, prueba con otros menos hondos. Null si no hay por dónde.
        /// </summary>
        internal static Rio Inventar(double k, Trazado.Terreno limites, Relieve.Llano playa, List<Relieve.Llano> zonas, int mar, ulong semilla, Func<double, double, double> monte)
        {
            Rio mejor = null; double nota = double.MaxValue;
            foreach (double hondo in new[] { Hondo(k), Hondo(k / 2), Hondo(0) }.Distinct())
            {
                var (r, n) = Buscar(hondo, limites, playa, zonas, mar, semilla, monte); if (r == null) continue; if (n < nota) { mejor = r; nota = n; }
                if (nota < SinSeparar) break;
            }
            return mejor;
        }
        const double SinSeparar = 100;

        static (Rio rio, double nota) Buscar(double hondo, Trazado.Terreno limites, Relieve.Llano playa, List<Relieve.Llano> zonas, int mar, ulong semilla, Func<double, double, double> monte)
        {
            const double C = Trazado.CeldaM, F = Trazado.SeparacionM; var azar = new Azar(semilla ^ 0xD6E8FEB86659FD93ul); double medio = MedioM(hondo);
            double x0 = limites.XMin * C + BordeM, y0 = limites.FilaMin * F + BordeM; int w = (int)((limites.XMax * C - BordeM - x0) / PasoM) + 1, h = (int)((limites.FilaMax * F - BordeM - y0) / PasoM) + 1;
            double X(int i) => x0 + i * PasoM; double Y(int j) => y0 + j * PasoM; double Lejos(Relieve.Llano l, double x, double y) { double a = Math.Max(0, Math.Max(l.X - x, x - l.HastaX)), b = Math.Max(0, Math.Max(l.Y - y, y - l.HastaY)); return Math.Sqrt(a * a + b * b); }
            var prohibidos = zonas.Concat(new[] { playa }).ToList(); var cerrado = new bool[w * h]; var sube = new double[w * h];
            for (int j = 0; j < h; j++) for (int i = 0; i < w; i++) { double x = X(i), y = Y(j); cerrado[j * w + i] = prohibidos.Any(l => Lejos(l, x, y) < medio + HolguraM); sube[j * w + i] = monte(x, y); }
            Rio mejor = null; double nota = double.MaxValue; int buenos = 0, quiere = Math.Max(1, (zonas.Count + 1) / 2);
            for (int intento = 0; intento < Intentos && buenos < Buenos; intento++)
            {
                // De qué borde a qué borde. Por la derecha sale la línea general, así que por ahí no.
                int sale = mar != 0 ? mar : azar.Entre(0, 1) == 0 ? -1 : 1; bool deLado = azar.Entre(0, 2) == 0; int fin = (sale > 0 ? h - 1 : 0) * w + azar.Entre(0, w - 1), origen = deLado ? azar.Entre(h / 4, h - 1 - h / 4) * w : (sale > 0 ? 0 : h - 1) * w + azar.Entre(0, w - 1); int grano = azar.Entre(1, 1000000);
                if (cerrado[fin] || cerrado[origen]) continue; var ruta = Camino(w, h, cerrado, sube, grano, fin, origen); if (ruta == null) continue;
                var l = new List<(double x, double y)>(); void Fuera(double dx, double dy, double x, double y, bool alreves) { var f = Enumerable.Range(1, 14).Select(n => (x + dx * n * PasoM, y + dy * n * PasoM)); l.AddRange(alreves ? f.Reverse() : f); }
                Fuera(0, sale, X(fin % w), Y(fin / w), true); l.AddRange(ruta.Select(n => (X(n % w), Y(n / w)))); Fuera(deLado ? -1 : 0, deLado ? 0 : -sale, X(origen % w), Y(origen / w), false);
                for (int v = 0; v < 6; v++) l = l.Select((p, i) => i == 0 || i == l.Count - 1 ? p : ((l[i - 1].x + 2 * p.x + l[i + 1].x) / 4, (l[i - 1].y + 2 * p.y + l[i + 1].y) / 4)).ToList();
                var r = new Rio { Puntos = l.Where((p, i) => i % 2 == 0 || i == l.Count - 1).Select(p => new Punto { X = (int)Math.Round(p.x), Y = (int)Math.Round(p.y), HondoDm = (int)Math.Round(hondo * 10) }).ToList() };
                if (!r.Vale(prohibidos, medio, Lejos)) continue; buenos++;
                int otro = zonas.Count(z => r.Separa(limites.XMax * C, (playa.Y + playa.HastaY) / 2.0, (z.X + z.HastaX) / 2.0, (z.Y + z.HastaY) / 2.0)); double esta = Math.Abs(otro - quiere) + (otro == 0 ? SinSeparar : 0) + r.Cauce.Average(p => monte(p.x, p.y)) / 40;
                if (esta < nota) { nota = esta; mejor = r; }
            }
            return (mejor, nota);
        }

        // Que no se eche encima de nada al suavizarlo, y que no se doble tanto que una orilla pise la otra.
        bool Vale(List<Relieve.Llano> prohibidos, double medio, Func<Relieve.Llano, double, double, double> lejos)
        {
            var l = Cauce; if (l.Any(p => prohibidos.Any(z => lejos(z, p.x, p.y) < medio + 8))) return false; const int d = 4;
            for (int i = d; i + d < l.Count; i++)
            {
                double ax = l[i].x - l[i - d].x, ay = l[i].y - l[i - d].y, bx = l[i + d].x - l[i].x, by = l[i + d].y - l[i].y, giro = Math.Abs(Math.Atan2(ax * by - ay * bx, ax * bx + ay * by)), largo = (Math.Sqrt(ax * ax + ay * ay) + Math.Sqrt(bx * bx + by * by)) / 2;
                if (giro * RadioM > largo) return false;
            }
            for (int i = 0; i < l.Count; i += 6) for (int j = i + 48; j < l.Count; j += 6) { double dx = l[i].x - l[j].x, dy = l[i].y - l[j].y; if (dx * dx + dy * dy < 9 * medio * medio) return false; }
            return true;
        }

        /// <summary>Si para ir en línea recta de un punto a otro hay que cruzarlo un número impar de veces: si están en orillas distintas.</summary>
        public bool Separa(double ax, double ay, double bx, double by)
        {
            bool r = false; var l = Cauce; double Lado(double px, double py, double qx, double qy, double x, double y) => (qx - px) * (y - py) - (qy - py) * (x - px);
            for (int i = 0; i + 1 < l.Count; i++) { var (p, q) = (l[i], l[i + 1]); if ((Lado(ax, ay, bx, by, p.x, p.y) > 0) != (Lado(ax, ay, bx, by, q.x, q.y) > 0) && (Lado(p.x, p.y, q.x, q.y, ax, ay) > 0) != (Lado(p.x, p.y, q.x, q.y, bx, by) > 0)) r = !r; }
            return r;
        }

        // El camino que menos cuesta entre dos puntos de la rejilla. Subir cuesta mucho, y lo demás un poco más o un poco menos según el sitio: así da curvas.
        static List<int> Camino(int w, int h, bool[] cerrado, double[] sube, int grano, int de, int a)
        {
            var coste = new int[w * h]; var antes = new int[w * h]; for (int n = 0; n < coste.Length; n++) { coste[n] = int.MaxValue; antes[n] = -1; }
            var colas = new List<List<int>>(); void Anotar(int n, int c, int desde) { if (c >= coste[n]) return; coste[n] = c; antes[n] = desde; while (colas.Count <= c) colas.Add(null); (colas[c] = colas[c] ?? new List<int>()).Add(n); }
            var pesa = new int[w * h]; for (int n = 0; n < pesa.Length; n++) pesa[n] = 10 + (int)(38 * Suave(n % w / 10.0, n / w / 10.0, grano)) + (int)Math.Min(400, sube[n] * 5);
            Anotar(de, 0, -1);
            for (int c = 0; c < colas.Count; c++)
                for (int q = 0; colas[c] != null && q < colas[c].Count; q++)
                {
                    int n = colas[c][q], x = n % w, y = n / w; if (coste[n] != c) continue; if (n == a) { var r = new List<int>(); for (int m = a; m >= 0; m = antes[m]) r.Add(m); r.Reverse(); return r; }
                    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { if ((i == 0 && j == 0) || x + i < 0 || y + j < 0 || x + i >= w || y + j >= h) continue; int o = n + j * w + i; if (!cerrado[o]) Anotar(o, c + pesa[o] * (i != 0 && j != 0 ? 7 : 5) / 5, n); }
                }
            return null;
        }
        static double Suave(double x, double y, int grano)
        {
            double Suelto(int a, int b) { unchecked { uint n = (uint)(a * 374761393 + b * 668265263 + grano); n = (n ^ (n >> 13)) * 1274126177u; n ^= n >> 16; return (n & 0xFFFF) / 65535.0; } }
            int i = (int)Math.Floor(x), j = (int)Math.Floor(y); double u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); double s = (Suelto(i, j) * (1 - u) + Suelto(i + 1, j) * u) * (1 - v) + (Suelto(i, j + 1) * (1 - u) + Suelto(i + 1, j + 1) * u) * v; return s * s;
        }

        /// <summary>
        /// Deja el fondo del valle bajando siempre hacia donde acaba, con el suelo a esas alturas. Donde el suelo es bajo y hay mar, el valle es menos hondo.
        /// </summary>
        internal void Ahondar(bool conMar, Func<Punto, double> suelo)
        {
            double s = 0, fondo = double.MinValue; for (int i = 0; i < Puntos.Count; i++)
            {
                var p = Puntos[i]; if (i > 0) s += Math.Sqrt(Math.Pow(p.X - Puntos[i - 1].X, 2) + Math.Pow(p.Y - Puntos[i - 1].Y, 2));
                double d = p.HondoDm / 10.0, alto = suelo(p); if (conMar) d = Math.Max(HondoEnElMar, Math.Min(d, alto + HondoEnElMar - 0.002 * s));
                fondo = Math.Max(fondo, alto - d); p.HondoDm = Math.Max(10, (int)Math.Round((alto - fondo) * 10));
            }
            cauce = null; cerca = null;
        }
    }
}
