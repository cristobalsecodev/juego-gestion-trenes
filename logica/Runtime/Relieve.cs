using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>Un monte alargado: la línea de sus cumbres, en metros del plano, lo que se extiende a cada lado y lo que sube.</summary>
    public sealed class Monte { public int X, Y, HastaX, HastaY, AnchoM, AltoM; }

    /// <summary>Un trozo de valle por el que se pasa entre los montes, en metros del plano.</summary>
    public sealed class Puerto { public int X, Y, HastaX, HastaY; }

    /// <summary>Donde una de las líneas se mete bajo tierra para salir del mapa, en metros del plano: su punto del borde, hacia qué lado sigue y cuánto.</summary>
    public sealed class Boca { public int X, Y, Hacia, LargoM; }

    /// <summary>
    /// El terreno de un mundo: las <see cref="Cuestas"/>, por las que la vía sube y baja, y encima los montes, que son demasiado empinados.
    /// Donde el monte es bajo se abre una trinchera y donde es alto, un túnel. No hay que pedirlos ni cuestan nada. Lo que no se puede es
    /// levantar un edificio en una ladera.
    /// </summary>
    public sealed class Relieve
    {
        /// <summary>Un sitio que se queda llano, en metros.</summary>
        public sealed class Llano { public int X, Y, HastaX, HastaY; }

        /// <summary>Cuánto lo es, de 0 a 100.</summary>
        public int Escarpado;
        /// <summary>De él salen las irregularidades de las laderas.</summary>
        public int Grano;
        public List<Monte> Montes = new List<Monte>();
        public List<Llano> Llanos = new List<Llano>();
        public List<Puerto> Puertos = new List<Puerto>();
        /// <summary>Las bocas de las dos líneas. Cada una tiene su monte, que empieza justo donde acaba el mapa. Vacío en los mundos de antes de que las hubiera.</summary>
        public List<Boca> Bocas = new List<Boca>();
        /// <summary>Lo que sube y baja el suelo por el que van las vías. Null en los mundos de antes de que lo hubiera: son llanos.</summary>
        public Cuestas Cuestas;
        /// <summary>El río que lo cruza, si lo hay.</summary>
        public Rio Rio;
        /// <summary>Metros sobre la playa a los que está el suelo, y con él la vía, en un punto del plano.</summary>
        public double Suelo(double x, double y) => Cuestas?.Altura(x, y) ?? 0;

        /// <summary>Cada cuánto se sabe la altura.</summary>
        public const double PasoM = 13.5;
        /// <summary>Con más monte encima, la vía va en túnel. Con menos, en trinchera.</summary>
        public const double TunelM = 9;
        /// <summary>Hasta esta altura el terreno se allana sin más.</summary>
        public const double LlanoM = 0.5;
        // Un túnel suelto más corto se queda en trinchera, y entre dos túneles tan seguidos no se sale a la luz.
        const double TunelMinimoM = 20;
        // Lo que se separan los montes de lo que tiene que ser llano.
        const double PieM = 14;
        /// <summary>Lo llano que hay a cada lado del medio de un puerto.</summary>
        const double PuertoM = 54;
        // El monte de una boca: lo que se extiende a cada lado de la vía, lo que sube nada más empezar y lo que acaba subiendo.
        const double AntesDeBocaM = 110, BocaAnchoM = 95, BocaPronto = 15, BocaAltoM = 34;

        // ---- alturas

        /// <summary>La altura del terreno cada <see cref="PasoM"/>, de izquierda a derecha y de arriba abajo. Fuera de ella es llano.</summary>
        public sealed class Rejilla { public int X, Y, Columnas, Filas; public float[] Alturas; }
        Rejilla rejilla;
        // De cada punto con monte: lo que subiría sin nada llano cerca, lo lejos que está de lo llano y lo que cambia por irregular. Y lo que tiene que subir por estar sobre una boca.
        float[] bruto, pie, grano, boca;
        public Rejilla Alturas() => rejilla = rejilla ?? Levantar();

        /// <summary>Metros sobre la vía en un punto del plano.</summary>
        public double Altura(double x, double y)
        {
            var r = Alturas(); double u = x / PasoM - r.X, v = y / PasoM - r.Y; int i = (int)Math.Floor(u), j = (int)Math.Floor(v);
            if (i < 0 || j < 0 || i + 1 >= r.Columnas || j + 1 >= r.Filas) return 0;
            u -= i; v -= j; int k = j * r.Columnas + i; var a = r.Alturas;
            return (a[k] * (1 - u) + a[k + 1] * u) * (1 - v) + (a[k + r.Columnas] * (1 - u) + a[k + r.Columnas + 1] * u) * v;
        }

        Rejilla Levantar()
        {
            var r = new Rejilla { Alturas = new float[0] }; if (Montes.Count == 0 && Bocas.Count == 0) return r;
            const double temblor = 34;      // lo que se tuercen las cumbres
            int Celda(double m) => (int)Math.Floor(m / PasoM);
            var cajas = Montes.Select(m => (x0: Math.Min(m.X, m.HastaX) - m.AnchoM - temblor, y0: Math.Min(m.Y, m.HastaY) - m.AnchoM - temblor, x1: Math.Max(m.X, m.HastaX) + m.AnchoM + temblor, y1: Math.Max(m.Y, m.HastaY) + m.AnchoM + temblor))
                .Concat(Bocas.Select(b => (x0: Math.Min(b.X, b.X + b.Hacia * (b.LargoM + BocaAnchoM)), y0: b.Y - BocaAnchoM, x1: Math.Max(b.X, b.X + b.Hacia * (b.LargoM + BocaAnchoM)), y1: b.Y + BocaAnchoM))).ToList();
            r.X = cajas.Min(c => Celda(c.x0)); r.Y = cajas.Min(c => Celda(c.y0)); r.Columnas = cajas.Max(c => Celda(c.x1)) + 2 - r.X; r.Filas = cajas.Max(c => Celda(c.y1)) + 2 - r.Y;
            var h = r.Alturas = new float[r.Columnas * r.Filas]; var tx = new float[h.Length]; var ty = new float[h.Length]; var visto = new bool[h.Length];
            foreach (var m in Montes)
            {
                double dx = m.HastaX - m.X, dy = m.HastaY - m.Y, l2 = Math.Max(1, dx * dx + dy * dy), w2 = (double)m.AnchoM * m.AnchoM;
                int i0 = Celda(Math.Min(m.X, m.HastaX) - m.AnchoM - temblor), i1 = Celda(Math.Max(m.X, m.HastaX) + m.AnchoM + temblor) + 1, j0 = Celda(Math.Min(m.Y, m.HastaY) - m.AnchoM - temblor), j1 = Celda(Math.Max(m.Y, m.HastaY) + m.AnchoM + temblor) + 1;
                for (int j = j0; j <= j1; j++)
                    for (int i = i0; i <= i1; i++)
                    {
                        int k = (j - r.Y) * r.Columnas + i - r.X; double x = i * PasoM, y = j * PasoM;
                        if (!visto[k]) { visto[k] = true; tx[k] = (float)((Ruido(x, y, 120, 1) - 0.5) * 2 * temblor); ty[k] = (float)((Ruido(x, y, 120, 2) - 0.5) * 2 * temblor); }
                        x += tx[k] - m.X; y += ty[k] - m.Y; double u = Math.Max(0, Math.Min(1, (x * dx + y * dy) / l2)); x -= u * dx; y -= u * dy;
                        double t = (x * x + y * y) / w2; if (t >= 1) continue;
                        double a = h[k], b = m.AltoM * (1 - t) * (1 - t); h[k] = (float)(Math.Max(a, b) + 0.35 * Math.Min(a, b));
                    }
            }
            bruto = new float[h.Length]; pie = new float[h.Length]; grano = new float[h.Length]; boca = new float[h.Length];
            for (int j = 0, k = 0; j < r.Filas; j++)
                for (int i = 0; i < r.Columnas; i++, k++)
                {
                    double x = (i + r.X) * PasoM, y = (j + r.Y) * PasoM; foreach (var b in Bocas) boca[k] = Math.Max(boca[k], (float)Math.Round(SobreLaBoca(b, x, y), 1)); if (h[k] <= 0) { h[k] = boca[k]; continue; }
                    double n = Ruido(x, y, 75, 3) * 0.65 + Ruido(x, y, 31, 4) * 0.35;
                    double p = double.MaxValue; foreach (var l in Llanos) { double ex = Math.Max(0, Math.Max(l.X - x, x - l.HastaX)), ey = Math.Max(0, Math.Max(l.Y - y, y - l.HastaY)); p = Math.Min(p, ex * ex + ey * ey); }
                    grano[k] = (float)n; bruto[k] = (float)(h[k] * (0.65 + 0.7 * n)); pie[k] = (float)Math.Min(1e4, Math.Sqrt(p) - PieM - 14 * Ruido(x, y, 95, 5)); h[k] = Cota(k);
                }
            foreach (var p in Puertos) Abrir(r, p); return r;
        }

        // Al pie se sube poco a poco, y más allá cada vez más deprisa.
        float Cota(int k)
        {
            double p = Math.Max(0, pie[k]), alto = Math.Min(bruto[k], p * p / (p + 26) * (0.7 + 0.6 * grano[k])) - 1.5;
            return Math.Max(boca[k], (float)(alto <= 0 ? 0 : Math.Round(alto > 130 ? 130 + (alto - 130) * 0.35 : alto, 1)));
        }

        // Sube de golpe en el borde del mapa, para que la boca quede ahí, y sigue más despacio. Por los lados y por detrás de donde acaba la vía, baja hasta el suelo.
        double SobreLaBoca(Boca b, double x, double y)
        {
            double d = (x - b.X) * b.Hacia; if (d <= 0) return 0; double fuera = Math.Max(0, d - b.LargoM), lado = (y - b.Y) * (y - b.Y) + fuera * fuera, t = 1 - lado / (BocaAnchoM * BocaAnchoM); if (t <= 0) return 0;
            return Math.Min(BocaPronto * d / PasoM, BocaPronto + (BocaAltoM - BocaPronto) * Math.Min(1, d / 160)) * t * (0.9 + 0.25 * Ruido(x, y, 45, 6));
        }

        // Rebaja el monte alrededor de un trozo de puerto. Más lejos de lo que se mira, ya no se nota.
        void Abrir(Rejilla r, Puerto l)
        {
            const double alcance = 270; double dx = l.HastaX - l.X, dy = l.HastaY - l.Y, l2 = Math.Max(1, dx * dx + dy * dy);
            int De(double m, int origen) => Math.Max(0, (int)Math.Floor((m - alcance) / PasoM) - origen); int A(double m, int origen, int cuantos) => Math.Min(cuantos - 1, (int)Math.Ceiling((m + alcance) / PasoM) - origen);
            for (int j = De(Math.Min(l.Y, l.HastaY), r.Y); j <= A(Math.Max(l.Y, l.HastaY), r.Y, r.Filas); j++)
                for (int i = De(Math.Min(l.X, l.HastaX), r.X); i <= A(Math.Max(l.X, l.HastaX), r.X, r.Columnas); i++)
                {
                    int k = j * r.Columnas + i; if (bruto[k] <= 0) continue; double x = (i + r.X) * PasoM - l.X, y = (j + r.Y) * PasoM - l.Y, u = Math.Max(0, Math.Min(1, (x * dx + y * dy) / l2)); x -= u * dx; y -= u * dy;
                    double p = Math.Sqrt(x * x + y * y) - PuertoM - 10 * grano[k]; if (p < pie[k]) { pie[k] = (float)p; r.Alturas[k] = Cota(k); }
                }
        }

        // De 0 a 1, suave, con cumbres y hoyos cada tantos metros.
        double Ruido(double x, double y, double cada, int cual)
        {
            x /= cada; y /= cada; double i = Math.Floor(x), j = Math.Floor(y), u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); int a = (int)i, b = (int)j;
            return (Suelto(a, b, cual) * (1 - u) + Suelto(a + 1, b, cual) * u) * (1 - v) + (Suelto(a, b + 1, cual) * (1 - u) + Suelto(a + 1, b + 1, cual) * u) * v;
        }
        double Suelto(int x, int y, int cual) { unchecked { uint n = (uint)(x * 374761393 + y * 668265263 + cual * 1274126177 + Grano); n = (n ^ (n >> 13)) * 1274126177u; n ^= n >> 16; return (n & 0xFFFF) / 65535.0; } }

        // ---- túneles

        /// <summary>Por dónde va en túnel una vía, en metros desde el principio de sus piezas.</summary>
        internal List<(double desde, double hasta)> Tuneles(IEnumerable<Pieza> piezas)
        {
            var r = new List<(double desde, double hasta)>(); double s = 0, antes = 0, ha = 0, de = -1; bool primero = true;
            void Mirar(double en, double h)
            {
                double corte = primero || h == ha ? en : antes + (en - antes) * (TunelM - ha) / (h - ha);
                if (h >= TunelM && de < 0) de = corte; else if (h < TunelM && de >= 0) { r.Add((de, corte)); de = -1; }
                antes = en; ha = h; primero = false;
            }
            foreach (var p in piezas)
            {
                int n = Math.Max(1, (int)Math.Ceiling(p.LargoM / 5));
                for (int i = primero ? 0 : 1; i <= n; i++) { double m = p.LargoM * i / n; var (x, y) = p.En(m); Mirar(s + m, Altura(x, y)); }
                s += p.LargoM;
            }
            if (de >= 0) r.Add((de, s));
            for (int i = r.Count - 1; i > 0; i--) if (r[i].desde - r[i - 1].hasta < TunelMinimoM) { r[i - 1] = (r[i - 1].desde, r[i].hasta); r.RemoveAt(i); }
            r.RemoveAll(t => t.desde > 0 && t.hasta < s && t.hasta - t.desde < TunelMinimoM); return r;
        }

        /// <summary>Si en ese rectángulo hay algo más que llano.</summary>
        internal bool HayMonte(Rectangulo r) => (Montes.Count > 0 || Bocas.Count > 0) && r.Puntos(7).Any(p => Altura(p.x, p.y) > LlanoM);

        // ---- inventarlo

        /// <summary>
        /// Pone montes alrededor de lo que tiene que quedar llano. Los primeros se atraviesan en el camino recto de la playa a cada zona.
        /// A todas se puede llegar también rodeando, sin ningún túnel. Con la misma semilla, al subir lo escarpado crecen los mismos montes.
        /// </summary>
        internal static Relieve Inventar(int escarpado, Trazado.Terreno limites, (int x0, int y0, int x1, int y1) playa, (int x, int fila) punta, List<Zona> zonas, int mar, ulong semilla, Func<Zona, bool> alta = null, bool rio = false, List<Boca> bocas = null)
        {
            bocas = bocas ?? new List<Boca>(); escarpado = Math.Max(0, Math.Min(100, escarpado)); if (escarpado == 0 && !rio && bocas.Count == 0) return null;
            const double C = Trazado.CeldaM, F = Trazado.SeparacionM; const int lejos = 100000;
            var azar = new Azar(semilla ^ 0x9E3779B97F4A7C15ul); var r = new Relieve { Escarpado = escarpado, Grano = azar.Entre(1, 1000000), Bocas = bocas }; double k = escarpado / 100.0;
            Llano Rect(double x0, double y0, double x1, double y1) => new Llano { X = (int)Math.Round(x0), Y = (int)Math.Round(y0), HastaX = (int)Math.Round(x1), HastaY = (int)Math.Round(y1) };
            var laPlaya = Rect(playa.x0 * C, playa.y0 * F, lejos, playa.y1 * F); r.Llanos.Add(laPlaya); var suyas = zonas.Select(z => Rect(z.X * C, z.Fila * F, z.HastaX * C, z.HastaFila * F)).ToList(); r.Llanos.AddRange(suyas);
            if (mar != 0) r.Llanos.Add(mar > 0 ? Rect(-lejos, limites.FilaMax * F - 40, lejos, lejos) : Rect(-lejos, -lejos, lejos, limites.FilaMin * F + 40));
            // Delante de cada boca no hay más monte que el suyo, y el río no pasa por ahí.
            var delante = bocas.Select(b => Rect(Math.Min(b.X, b.X - b.Hacia * AntesDeBocaM), b.Y - 14, Math.Max(b.X, b.X - b.Hacia * AntesDeBocaM), b.Y + 14)).ToList(); r.Llanos.AddRange(delante);
            var sinRio = bocas.Select(b => Rect(Math.Min(b.X - b.Hacia * AntesDeBocaM, b.X + b.Hacia * (b.LargoM + BocaAnchoM)), b.Y - BocaAnchoM, Math.Max(b.X - b.Hacia * AntesDeBocaM, b.X + b.Hacia * (b.LargoM + BocaAnchoM)), b.Y + BocaAnchoM)).ToList();
            if (escarpado == 0) { r.Rio = rio ? Rio.Inventar(0, limites, laPlaya, suyas, mar, semilla, (x, y) => 0, sinRio) : null; r.Rio?.Ahondar(mar != 0, p => 0); return r.Rio == null && bocas.Count == 0 ? null : r; }
            double Suerte(double a, double b) => a + (b - a) * azar.Entre(0, 1000) / 1000.0;
            void Poner(double x, double y, double angulo, double medioLargo, double ancho, double alto)
            {
                double dx = Math.Cos(angulo) * medioLargo, dy = Math.Sin(angulo) * medioLargo;
                r.Montes.Add(new Monte { X = (int)(x - dx), Y = (int)(y - dy), HastaX = (int)(x + dx), HastaY = (int)(y + dy), AnchoM = (int)ancho, AltoM = (int)alto });
            }
            var orden = suyas.ToList(); azar.Barajar(orden); int cerradas = (int)Math.Ceiling(orden.Count * Math.Min(1, k * 1.4));
            for (int i = 0; i < orden.Count; i++)
            {
                // Entre donde se sale de la playa y donde se entra en la zona, atravesado.
                var z = orden[i]; double ax = punta.x * C, ay = punta.fila * F, bx = (z.X + z.HastaX) / 2.0, by = (z.Y + z.HastaY) / 2.0; bool En(Llano l, double u) { double x = ax + (bx - ax) * u, y = ay + (by - ay) * u; return x >= l.X && x <= l.HastaX && y >= l.Y && y <= l.HastaY; }
                double u0 = 0, u1 = 1; while (u0 < 1 && En(laPlaya, u0)) u0 += 0.01; while (u1 > u0 && En(z, u1)) u1 -= 0.01;
                double u = u0 + (u1 - u0) * Suerte(0.4, 0.6), giro = Math.Atan2(by - ay, bx - ax) + Math.PI / 2 + Suerte(-0.35, 0.35), largo = Suerte(0.8, 1.25), alto = Suerte(0.85, 1.15), ancho = Suerte(0.85, 1.15);
                if (i < cerradas) Poner(ax + (bx - ax) * u, ay + (by - ay) * u, giro, (130 + 330 * k) * largo, (95 + 145 * k) * ancho, (10 + 120 * k) * alto);
            }
            double km2 = (limites.XMax - limites.XMin) * C * (limites.FilaMax - limites.FilaMin) * F / 1e6; int sueltos = (int)Math.Round(km2 * 2.4), estos = (int)Math.Round(sueltos * k);
            for (int i = 0; i < sueltos; i++)
            {
                double x = Suerte(limites.XMin * C, limites.XMax * C), y = Suerte(limites.FilaMin * F, limites.FilaMax * F), giro = Suerte(0, Math.PI), largo = Suerte(40, 260), ancho = Suerte(0.6, 1.2), alto = Suerte(0.5, 1.1);
                if (i < estos) Poner(x, y, giro, largo * (0.5 + 0.5 * k), (80 + 120 * k) * ancho, (10 + 100 * k) * alto);
            }
            r.AbrirPaso(limites, suyas); if (rio) r.Correr(Rio.Inventar(k, limites, laPlaya, suyas, mar, semilla, r.Altura, sinRio));
            // De lo que se guarda alrededor de la playa, solo se queda a nivel lo que está cerca de sus vías.
            var fijos = r.Llanos.Where(l => !suyas.Contains(l) && !delante.Contains(l) && l != laPlaya).ToList(); fijos.Insert(0, new Llano { X = laPlaya.X + 100, Y = laPlaya.Y + 30, HastaX = laPlaya.HastaX, HastaY = laPlaya.HastaY - 30 });
            r.Cuestas = Cuestas.Inventar(k, limites, fijos, zonas.Select((z, i) => (suyas[i], alta != null && alta(z))).ToList(), r.Montes.Take(cerradas).ToList(), mar != 0, semilla, r.Rio); r.Rio?.Ahondar(mar != 0, p => r.Suelo(p.X, p.Y)); return r;
        }

        // El río se abre paso entre los montes, como los puertos.
        void Correr(Rio rio)
        {
            Rio = rio; if (rio == null) return;
            for (int i = 0; i + 1 < rio.Puntos.Count; i += 2) { var (a, b) = (rio.Puntos[i], rio.Puntos[Math.Min(i + 2, rio.Puntos.Count - 1)]); var trozo = new Puerto { X = a.X, Y = a.Y, HastaX = b.X, HastaY = b.Y }; Puertos.Add(trozo); if (Alturas().Alturas.Length > 0) Abrir(Alturas(), trozo); }
        }

        // Si los montes cierran del todo el camino a una zona, se abre un puerto por donde menos cuesta.
        void AbrirPaso(Trazado.Terreno limites, List<Llano> zonas)
        {
            for (int vuelta = 0; vuelta < zonas.Count; vuelta++)
            {
                int cual = Array.IndexOf(SeLlegaRodeando(limites, zonas, out var malo, out var de, out int w, out int x0, out int y0), false); if (cual < 0) return;
                // Del borde de la zona a la playa, sumando lo que se anda y lo que se sube.
                int h = malo.Length / w; var coste = new int[w * h]; var antes = new int[w * h]; for (int n = 0; n < coste.Length; n++) { coste[n] = int.MaxValue; antes[n] = -1; }
                var colas = new List<List<int>>(); void Anotar(int n, int c, int desde) { if (c >= coste[n]) return; coste[n] = c; antes[n] = desde; while (colas.Count <= c) colas.Add(null); (colas[c] = colas[c] ?? new List<int>()).Add(n); }
                for (int n = 0; n < de.Length; n++) if (de[n] == cual + 1) Anotar(n, 0, -1);
                int fin = -1; var p = Llanos[0];
                for (int c = 0; c < colas.Count && fin < 0; c++)
                    for (int k = 0; colas[c] != null && k < colas[c].Count; k++)
                    {
                        int n = colas[c][k], a = n % w, b = n / w; if (coste[n] != c) continue; double x = (a + x0) * PasoM, y = (b + y0) * PasoM;
                        if (x >= p.X && y >= p.Y && y <= p.HastaY && !malo[n]) { fin = n; break; }
                        for (int j = -1; j <= 1; j++)
                            for (int i = -1; i <= 1; i++)
                            {
                                if ((i == 0 && j == 0) || a + i < 3 || a + i >= w - 3 || b + j < 3 || b + j >= h - 3) continue; int o = n + j * w + i; if (de[o] > 0 && de[o] != cual + 1) continue;
                                Anotar(o, c + (i != 0 && j != 0 ? 7 : 5) + (malo[o] ? 4 + (int)(Altura((a + i + x0) * PasoM, (b + j + y0) * PasoM)) : 0), n);
                            }
                    }
                if (fin < 0) return; var ruta = new List<int>(); for (int n = fin; n >= 0; n = antes[n]) ruta.Add(n);
                for (int i = 0; i + 1 < ruta.Count; i += 3)
                {
                    int n = ruta[i], o = ruta[Math.Min(i + 3, ruta.Count - 1)]; var trozo = new Puerto { X = (int)((n % w + x0) * PasoM), Y = (int)((n / w + y0) * PasoM), HastaX = (int)((o % w + x0) * PasoM), HastaY = (int)((o / w + y0) * PasoM) };
                    Puertos.Add(trozo); Abrir(Alturas(), trozo);
                }
            }
        }

        /// <summary>A qué zonas se puede ir desde la playa por lo llano y sin salir del mapa, con sitio de sobra a los lados para que la vía gire.</summary>
        bool[] SeLlegaRodeando(Trazado.Terreno limites, List<Llano> zonas, out bool[] malo, out int[] de, out int w, out int x0, out int y0)
        {
            const int holgura = 2; x0 = limites.XMin; y0 = (int)Math.Ceiling(limites.FilaMin / 3.0); w = limites.XMax - x0 + 1; int h = (int)Math.Floor(limites.FilaMax / 3.0) - y0 + 1; malo = new bool[w * h];
            var r = Alturas();
            for (int j = 0; j < r.Filas; j++)
                for (int i = 0; i < r.Columnas; i++)
                    if (r.Alturas[j * r.Columnas + i] > LlanoM)
                        for (int b = Math.Max(0, j + r.Y - y0 - holgura); b <= Math.Min(h - 1, j + r.Y - y0 + holgura); b++) for (int a = Math.Max(0, i + r.X - x0 - holgura); a <= Math.Min(w - 1, i + r.X - x0 + holgura); a++) malo[b * w + a] = true;
            de = new int[w * h]; for (int n = 0; n < zonas.Count; n++)       // en qué zona cae cada punto, contando desde uno. Por las otras no se pasa
                for (int b = Math.Max(0, (int)Math.Ceiling((zonas[n].Y - 1) / PasoM) - y0); b < h && (b + y0) * PasoM <= zonas[n].HastaY + 1; b++) for (int a = Math.Max(0, (int)Math.Ceiling((zonas[n].X - 1) / PasoM) - x0); a < w && (a + x0) * PasoM <= zonas[n].HastaX + 1; a++) de[b * w + a] = n + 1;
            var llega = new bool[zonas.Count]; var visto = new bool[w * h]; var cola = new Queue<int>(); var p = Llanos[0];
            for (int b = 0; b < h; b++) for (int a = 0; a < w; a++) if (!malo[b * w + a] && (a + x0) * PasoM >= p.X && (b + y0) * PasoM >= p.Y && (b + y0) * PasoM <= p.HastaY) { visto[b * w + a] = true; cola.Enqueue(b * w + a); }
            while (cola.Count > 0)
            {
                int c = cola.Dequeue(), a = c % w, b = c / w;
                foreach (var (i, j) in new[] { (a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1) })
                {
                    if (i < 0 || j < 0 || i >= w || j >= h) continue; int n = j * w + i; if (visto[n]) continue; visto[n] = true;
                    if (de[n] > 0) llega[de[n] - 1] = true; else if (!malo[n] && i >= 3 && j >= 3 && i < w - 3 && j < h - 3) cola.Enqueue(n);     // pegado al borde del mapa no hay sitio
                }
            }
            return llega;
        }
    }
}
