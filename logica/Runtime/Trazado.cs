using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>
    /// Un trozo de vía. Los de la cuadrícula van siempre hacia delante en ella: rectos, o en diagonal a la fila de al lado.
    /// Los que son una <see cref="Curva"/> van de un punto a otro cualquiera.
    /// </summary>
    public readonly struct Pieza : IEquatable<Pieza>
    {
        public readonly int X, Fila;
        /// <summary>0 si es recta, 1 si acaba en la fila siguiente y -1 si acaba en la anterior. En una curva no dice nada.</summary>
        public readonly int Baja;
        /// <summary>Null en las piezas de la cuadrícula.</summary>
        public readonly Curva Curva;
        public Pieza(int x, int fila, int baja) { X = x; Fila = fila; Baja = baja; Curva = null; }
        public Pieza(Curva curva) { X = curva.X; Fila = curva.Fila; Baja = 0; Curva = curva; }
        public int FinX => Curva != null ? Curva.HastaX : X + (Baja == 0 ? 1 : Trazado.CeldasPorFila);
        public int FinFila => Curva != null ? Curva.HastaFila : Fila + Baja;
        public double LargoM => Curva != null ? Curva.LargoM : Baja == 0 ? Trazado.CeldaM : Trazado.DiagonalM;
        internal bool Recta => Curva == null && Baja == 0;
        internal (int, int) Inicio => (X, Fila);
        internal (int, int) Fin => (FinX, FinFila);
        /// <summary>Por dónde pasa, en metros a la derecha y hacia abajo en el plano. En las esquinas de en medio va un arco.</summary>
        public IReadOnlyList<(double x, double y)> Esquinas => Curva != null ? Curva.Esquinas : new[] { Malla.Metros(X, Fila), Malla.Metros(FinX, FinFila) };
        /// <summary>El punto que está a esos metros de su inicio.</summary>
        internal (double x, double y) En(double metros) { var (a, b, u) = Lado(metros); return (a.x + (b.x - a.x) * u, a.y + (b.y - a.y) * u); }
        /// <summary>Si ahí se va hacia la derecha del plano al recorrerla de su inicio a su fin. Si va justo de abajo arriba, también.</summary>
        internal bool ALaDerecha(double metros) { if (Curva == null && Malla.De(X) == 0) return true; var (a, b, _) = Lado(metros); double dx = b.x - a.x; return Math.Abs(dx) > 1e-6 ? dx > 0 : b.y < a.y; }
        ((double x, double y) a, (double x, double y) b, double u) Lado(double metros)
        {
            var e = Esquinas;
            for (int i = 0; ; i++)
            {
                double dx = e[i + 1].x - e[i].x, dy = e[i + 1].y - e[i].y, l = Math.Sqrt(dx * dx + dy * dy);
                if (metros <= l || i + 2 == e.Count) return (e[i], e[i + 1], metros / l); metros -= l;
            }
        }
        public bool Equals(Pieza o) => X == o.X && Fila == o.Fila && Baja == o.Baja && (Curva == o.Curva || (Curva != null && Curva.Equals(o.Curva)));
        public override bool Equals(object o) => o is Pieza p && Equals(p);
        public override int GetHashCode() => Curva != null ? Curva.GetHashCode() : (X * 397 ^ Fila) * 397 ^ Baja;
        public override string ToString() => Curva != null ? Curva.Clave : $"{X}_{Fila}_{Baja}";
    }

    /// <summary>
    /// La forma de una playa de vías, que el jugador puede cambiar. Es una cuadrícula que sale de las piezas 3D:
    /// con tangente 1:9, dos vías a 4,50 m se unen en 40,5 m, que son tres celdas. Puede ir en doce direcciones: las de <see cref="Malla"/>.
    /// Para ir lejos, dar la vuelta o cambiar de dirección están las curvas, que solo empiezan y acaban en la cuadrícula.
    /// De ella se sacan los tramos y los desvíos que usan las reglas: <see cref="Compilar"/>.
    /// </summary>
    public sealed partial class Trazado
    {
        public const double SeparacionM = 4.5, CeldaM = 13.5;
        public const int CeldasPorFila = 3;
        public static readonly double DiagonalM = Math.Sqrt(CeldasPorFila * CeldaM * CeldasPorFila * CeldaM + SeparacionM * SeparacionM);

        /// <summary>En un mundo se va más lejos que en una playa, y también más deprisa: a esto en cualquier vía, y a esto otro en las rectas largas, los trenes que puedan.</summary>
        const double EnMundoKmh = 60, EnRectaKmh = 160;
        /// <summary>Lo que mide, como poco, una recta larga. En una más corta no da tiempo a correr: solo se notaría el frenazo.</summary>
        const double RectaLargaM = 500;

        const string OtraDireccion = "Esas dos vías no llevan la misma dirección: únelas con una curva";
        const string DosFinales = "Dos vías no pueden acabar en el mismo punto";
        // Lo que ocupa cada pieza a cada lado de su punto de la cuadrícula.
        const double PuntaM = 14.25, TalonM = 20.25, CruceM = 20.25, CurvaM = 10.5, HolguraM = 0.15;

        public sealed class Terreno { public int XMin, XMax, FilaMin, FilaMax; }
        public sealed class Punto { public int X, Fila; }
        public sealed class PuntoSalida
        {
            public int X, Fila, ProtegidaDesdeX;
            /// <summary>Hacia qué lado del plano se sale por él: 1 a la derecha y -1 a la izquierda.</summary>
            internal int Hacia => X < ProtegidaDesdeX ? -1 : 1;
        }
        public sealed class Trazo { public int X, Fila, HastaX, HastaFila; public bool Electrificado; }
        /// <summary>El nombre de la vía que pasa por la pieza recta que empieza ahí o, si es una curva, por ella.</summary>
        public sealed class NombreVia { public string Id, Nombre, Curva; public int X, Fila; internal bool En(Pieza p) => Curva == null ? p.Equals(new Pieza(X, Fila, 0)) : p.Curva?.Clave == Curva; }
        public sealed class CurvaGuardada { public int X, Fila, Hacia, Baja, HastaX, HastaFila, HastaHacia, HastaBaja; public string Forma; public bool Electrificado; /// <summary>Si pasa por encima de otras: de las que tienen menos.</summary>
            public int? Nivel; }
        public sealed class NombreDesvio { public string Id; public int X, Fila; }
        /// <summary>
        /// Un edificio o una instalación. Mira hacia delante en su cuadrícula o, si está girado, hacia atrás; lo que va
        /// junto a una vía queda debajo de ella y, girado, encima.
        /// </summary>
        public sealed class Objeto { public string Tipo; public int X, Fila; public bool Girado; }

        sealed class Fichero
        {
            public string Id, Nombre;
            public double VelocidadMaxKmh = 30;
            public Terreno Terreno; public PuntoSalida Salida, Llegada; public Punto Maniobras;
            public List<Trazo> Trazos; public List<CurvaGuardada> Curvas; public List<NombreVia> Vias; public List<NombreDesvio> Desvios; public List<Objeto> Objetos;
        }

        public string Id { get; private set; }
        public string Nombre { get; private set; }
        public double VelocidadMaxKmh { get; private set; }
        /// <summary>A la que se puede ir en las rectas largas. No se guarda: así también vale para los mundos empezados antes de que las hubiera.</summary>
        public double VelocidadRectaKmh => VelocidadMaxKmh < EnMundoKmh ? VelocidadMaxKmh : EnRectaKmh;
        public Terreno Limites { get; private set; }
        /// <summary>Los montes del mundo en el que está, o null si es llano. No se guarda con las vías, sino con el mundo.</summary>
        public Relieve Relieve { get; private set; }
        /// <summary>Por donde se van los trenes. Desde su X protegida hasta ahí, la vía no se toca.</summary>
        public PuntoSalida Salida { get; private set; }
        /// <summary>Por donde llegan. Null en las partidas de antes de que hubiera dos vías, en las que llegan por la de salida. Ver Lineas.cs.</summary>
        public PuntoSalida Llegada { get; private set; }
        /// <summary>Donde empieza la locomotora de maniobras.</summary>
        public Punto Maniobras { get; private set; }
        /// <summary>Cada pieza, y si tiene catenaria.</summary>
        readonly Dictionary<Pieza, bool> piezas = new Dictionary<Pieza, bool>();
        /// <summary>De las curvas que pasan por encima de otras vías, su nivel: van por encima de las que tienen menos. Las que no están, van por el suelo.</summary>
        readonly Dictionary<Pieza, int> niveles = new Dictionary<Pieza, int>();
        Alzado alzado;
        List<NombreVia> vias; List<NombreDesvio> desvios; List<Objeto> objetos = new List<Objeto>();
        IReadOnlyDictionary<string, FichaConstruccion> construcciones;
        // Los puntos donde empieza y acaba un puente giratorio: ahí la vía se corta aunque siga recta. Solo en ConPuentes().
        readonly HashSet<(int, int)> bordes = new HashSet<(int, int)>();

        public IEnumerable<Pieza> Piezas => piezas.Keys;
        public IEnumerable<Pieza> Curvas => piezas.Keys.Where(p => p.Curva != null);
        public IReadOnlyList<Objeto> Objetos => objetos;
        public FichaConstruccion Ficha(Objeto o) => construcciones[o.Tipo];
        public bool Tiene(Pieza p) => piezas.ContainsKey(p);
        public bool Electrificada(Pieza p) => piezas.TryGetValue(p, out bool e) && e;

        // ---- leer, escribir y copiar

        /// <summary>Las construcciones son las del catálogo. Sin ellas solo se puede leer un trazado que no tenga objetos.</summary>
        public static Trazado DesdeJson(string json, IReadOnlyDictionary<string, FichaConstruccion> construcciones = null)
        {
            var f = Json.Leer<Fichero>(json);
            if (f?.Terreno == null || f.Salida == null || f.Maniobras == null || f.Trazos == null) throw new FormatException("Al trazado le faltan datos");
            var t = new Trazado { Id = f.Id, Nombre = f.Nombre, VelocidadMaxKmh = f.VelocidadMaxKmh, Limites = f.Terreno, Salida = f.Salida, Llegada = f.Llegada, Maniobras = f.Maniobras, vias = f.Vias ?? new List<NombreVia>(), desvios = f.Desvios ?? new List<NombreDesvio>(), objetos = f.Objetos ?? new List<Objeto>(), construcciones = construcciones };
            foreach (var o in t.objetos) if (Malla.De(o.X) is var m && (m < 0 || m >= Malla.Cuantas)) throw new FormatException($"No hay ningún punto {o.X},{o.Fila}"); else if (construcciones == null || !construcciones.ContainsKey(o.Tipo)) throw new FormatException($"No se conoce la construcción {o.Tipo}");
            foreach (var z in f.Trazos)
            {
                int dx = z.HastaX - z.X, df = z.HastaFila - z.Fila, baja = Math.Sign(df);
                if (dx <= 0 || (df != 0 && dx != Math.Abs(df) * CeldasPorFila)) throw new FormatException($"Trazo imposible desde {z.X},{z.Fila}");
                if (Malla.De(z.X) is var m && (m < 0 || m >= Malla.Cuantas || m != Malla.De(z.HastaX))) throw new FormatException($"No hay ningún punto {z.X},{z.Fila}");
                for (var p = new Pieza(z.X, z.Fila, baja); p.X < z.HastaX; p = new Pieza(p.FinX, p.FinFila, baja)) t.piezas[p] = z.Electrificado;
            }
            foreach (var c in f.Curvas ?? new List<CurvaGuardada>())
            {
                var curva = new Curva(c.X, c.Fila, c.Hacia, c.Baja, c.HastaX, c.HastaFila, c.HastaHacia, c.HastaBaja, c.Forma); if (!curva.Vale) throw new FormatException($"Curva imposible desde {c.X},{c.Fila}");
                t.piezas[new Pieza(curva)] = c.Electrificado; if (c.Nivel > 0) t.niveles[new Pieza(curva)] = c.Nivel.Value;
            }
            string error = t.Error(); if (error != null) throw new FormatException(error);
            t.Nombrar(); return t;
        }

        public string AJson()
        {
            var trazos = new List<Trazo>(); var hechas = new HashSet<Pieza>();
            foreach (var p in piezas.Keys.Where(p => p.Curva == null).OrderBy(p => p.X).ThenBy(p => p.Fila).ThenBy(p => p.Baja))
            {
                if (hechas.Contains(p)) continue;
                var u = p; hechas.Add(p);
                while (true) { var s = new Pieza(u.FinX, u.FinFila, p.Baja); if (!piezas.TryGetValue(s, out bool e) || e != piezas[p]) break; u = s; hechas.Add(s); }
                trazos.Add(new Trazo { X = p.X, Fila = p.Fila, HastaX = u.FinX, HastaFila = u.FinFila, Electrificado = piezas[p] });
            }
            var curvas = Curvas.Select(p => (c: p.Curva, hilo: piezas[p], nivel: Nivel(p))).OrderBy(x => x.c.Clave, StringComparer.Ordinal).Select(x => new CurvaGuardada { X = x.c.X, Fila = x.c.Fila, Hacia = x.c.Hacia, Baja = x.c.Baja, HastaX = x.c.HastaX, HastaFila = x.c.HastaFila, HastaHacia = x.c.HastaHacia, HastaBaja = x.c.HastaBaja, Forma = x.c.Forma, Electrificado = x.hilo, Nivel = x.nivel > 0 ? x.nivel : (int?)null }).ToList();
            return Json.Escribir(new Fichero { Curvas = curvas.Count == 0 ? null : curvas, Id = Id, Nombre = Nombre, VelocidadMaxKmh = VelocidadMaxKmh, Terreno = Limites, Salida = Salida, Llegada = Llegada, Maniobras = Maniobras, Trazos = trazos, Vias = vias, Desvios = desvios, Objetos = objetos.Count == 0 ? null : objetos });
        }

        Trazado Copia()
        {
            var t = new Trazado { Id = Id, Nombre = Nombre, VelocidadMaxKmh = VelocidadMaxKmh, Limites = Limites, Relieve = Relieve, Salida = Salida, Llegada = Llegada, Maniobras = Maniobras, vias = vias.ToList(), desvios = desvios.ToList(), objetos = objetos.ToList(), construcciones = construcciones };
            foreach (var p in piezas) t.piezas.Add(p.Key, p.Value); foreach (var p in niveles) t.niveles.Add(p.Key, p.Value);
            return t;
        }

        // ---- cambios. Ninguno toca este trazado: devuelven otro, o la razón por la que no se puede

        public sealed class Cambio
        {
            /// <summary>Las piezas de las que se trata, también si no se puede. Sirven para enseñarlo antes de hacerlo.</summary>
            public List<Pieza> Piezas = new List<Pieza>();
            public Trazado Resultado;
            public string Error;
            /// <summary>El edificio que se pone o se quita; null si la obra es de vía.</summary>
            public Objeto Objeto;
        }

        /// <summary>
        /// Vía nueva de un punto a otro. Para cambiar de fila va primero en diagonal y luego recta o, si así no encaja,
        /// al revés. Si no hay sitio para la diagonal, se alarga.
        /// </summary>
        public Cambio Tender(int x0, int fila0, int x1, int fila1, bool electrificada)
        {
            Cambio primero = null; if (Malla.De(x0) != Malla.De(x1)) return new Cambio { Error = OtraDireccion };
            foreach (bool diagonalAntes in new[] { true, false })
            {
                var c = new Cambio { Piezas = Camino(x0, fila0, x1, fila1, diagonalAntes) };
                var nuevas = c.Piezas.Where(p => !piezas.ContainsKey(p)).ToList();
                if (nuevas.Count == 0) c.Error = c.Piezas.Count == 0 ? "Arrastra de un punto a otro" : "Ahí ya hay vía";
                else if (nuevas.Any(EnLinea)) c.Error = "La línea general no se puede tocar";
                else
                {
                    var t = Copia(); foreach (var p in nuevas) t.piezas.Add(p, electrificada);
                    c.Error = t.Error(); if (c.Error == null) { t.Nombrar(); c.Resultado = t; }
                }
                if (c.Error == null) return c;
                primero = primero ?? c;
                if (fila0 == fila1) break;
            }
            return primero;
        }

        /// <summary>Quita la vía que haya de un punto a otro.</summary>
        public Cambio Levantar(int x0, int fila0, int x1, int fila1)
        {
            if (Malla.De(x0) != Malla.De(x1)) return new Cambio { Error = "Ahí no hay vía" };
            var a = Camino(x0, fila0, x1, fila1, true).Where(Tiene).ToList(); var b = Camino(x0, fila0, x1, fila1, false).Where(Tiene).ToList();
            return Levantar(a.Count >= b.Count ? a : b);
        }

        public Cambio Levantar(IEnumerable<Pieza> cuales)
        {
            var c = new Cambio { Piezas = cuales.Where(Tiene).ToList() };
            if (c.Piezas.Count == 0) c.Error = "Ahí no hay vía";
            else if (c.Piezas.Any(EnLinea)) c.Error = "La línea general no se puede tocar";
            else
            {
                var t = Copia(); foreach (var p in c.Piezas) { t.piezas.Remove(p); t.niveles.Remove(p); }
                // Si se quita justo el punto que llevaba el nombre, lo hereda el trozo que queda más cerca.
                var antes = Cadenas(Uniones(), true);
                t.vias = vias.Select(n =>
                {
                    if (n.Curva != null || t.Tiene(new Pieza(n.X, n.Fila, 0))) return n;
                    var quedan = antes.First(l => l.Contains(new Pieza(n.X, n.Fila, 0))).Where(p => p.Recta && t.Tiene(p)).OrderBy(p => Math.Abs(p.X - n.X)).ToList();
                    return quedan.Count == 0 ? n : new NombreVia { Id = n.Id, Nombre = n.Nombre, X = quedan[0].X, Fila = quedan[0].Fila };
                }).ToList();
                c.Error = t.Error(); if (c.Error == DosFinales) c.Error = "De ahí sale un desvío: quita antes una de sus dos vías";
                if (c.Error == null) { t.Nombrar(); c.Resultado = t; }
            }
            return c;
        }

        public Cambio Electrificar(IEnumerable<Pieza> cuales, bool si)
        {
            var c = new Cambio { Piezas = cuales.Where(Tiene).ToList() };
            if (c.Piezas.Count == 0) { c.Error = "Ahí no hay vía"; return c; }
            if (c.Piezas.Any(EnLinea)) { c.Error = "La línea general no se puede tocar"; return c; }
            var t = Copia(); foreach (var p in c.Piezas) t.piezas[p] = si;
            t.Nombrar(); c.Resultado = t; return c;
        }

        /// <summary>
        /// Hace que las curvas que haya entre esas piezas pasen por encima de las vías que cruzan, sin que haya que esperar, o que vuelvan a cruzarlas a su
        /// altura. Las demás no pueden: no tienen sitio para subir.
        /// </summary>
        public Cambio Alzar(IEnumerable<Pieza> cuales, bool si)
        {
            var c = new Cambio { Piezas = cuales.Where(Tiene).ToList() }; var curvas = c.Piezas.Where(p => p.Curva != null).ToList();
            if (c.Piezas.Count == 0) { c.Error = "Ahí no hay vía"; return c; }
            if (curvas.Count == 0) { c.Error = "Solo una curva puede pasar por encima de otra vía"; return c; }
            var t = Copia(); foreach (var p in curvas) { t.niveles.Remove(p); if (si && !t.PonerEncima(p)) c.Error = "Esa vía no cruza ninguna otra"; }
            c.Error = c.Error ?? t.Error(); if (c.Error == null) { t.Nombrar(); c.Resultado = t; }
            return c;
        }
        // La sube por encima de todas las que cruza. Falso si no cruza ninguna: entonces se queda en el suelo.
        bool PonerEncima(Pieza p)
        {
            var otras = Alzado.Cruces(p, piezas.Keys).Select(x => x.pieza).ToList(); if (otras.Count == 0 && Alzado.Bucles(p).Count == 0) return false;
            niveles[p] = 1 + otras.Select(Nivel).DefaultIfEmpty(0).Max(); return true;
        }

        /// <summary>Pone un edificio. Si como se pide no cabe pero al otro lado sí, lo pone girado.</summary>
        public Cambio PonerObjeto(string tipo, int x, int fila, bool girado)
        {
            Cambio primero = null;
            foreach (bool g in new[] { girado, !girado })
            {
                var c = new Cambio { Objeto = new Objeto { Tipo = tipo, X = x, Fila = fila, Girado = g } }; var t = Copia();
                if (Malla.EnLaPrimera(x, fila) is var (cx, cf) && (cx < Limites.XMin || cx > Limites.XMax || cf < Limites.FilaMin || cf > Limites.FilaMax)) c.Error = "Se sale del terreno";
                else { t.objetos.Add(c.Objeto); c.Error = t.ErrorDeObjeto(c.Objeto); }
                if (c.Error == null) { c.Resultado = t; return c; }
                primero = primero ?? c;
            }
            return primero;
        }

        public Cambio QuitarObjeto(Objeto o) { var t = Copia(); return new Cambio { Objeto = o, Resultado = t.objetos.Remove(o) ? t : null }; }

        public const int LetrasNombre = 20;

        /// <summary>Le pone nombre a la vía que pasa por esa pieza, de desvío a desvío.</summary>
        public Cambio Renombrar(Pieza donde, string nombre)
        {
            nombre = string.Join(" ", (nombre ?? "").Split((char[])null, StringSplitOptions.RemoveEmptyEntries));
            var via = Cadenas(Uniones(), true).FirstOrDefault(l => l.Contains(donde)); var c = new Cambio { Piezas = via ?? new List<Pieza>() };
            if (via == null) { c.Error = "Ahí no hay vía"; return c; }
            var rectas = via.Where(p => p.Recta || p.Curva != null).ToList(); var t = Copia(); int i = t.vias.FindIndex(n => via.Any(n.En));
            if (nombre == "") c.Error = "Escribe un nombre";
            else if (nombre.Length > LetrasNombre) c.Error = $"El nombre no puede pasar de {LetrasNombre} letras";
            else if (rectas.Count == 0) c.Error = "Ese trozo es solo el paso de una vía a otra: ponle el nombre a la vía";
            else if (via.Any(EnLinea)) c.Error = "La línea general no se puede tocar";
            else if (t.vias.Where((n, k) => k != i).Any(n => string.Equals(n.Nombre, nombre, StringComparison.OrdinalIgnoreCase))) c.Error = "Ya hay otra vía con ese nombre";
            if (c.Error != null) return c;
            if (i >= 0) t.vias[i] = new NombreVia { Id = t.vias[i].Id, Nombre = nombre, X = t.vias[i].X, Fila = t.vias[i].Fila, Curva = t.vias[i].Curva };
            else { int k = 1; while (t.vias.Any(n => n.Id == "v" + k)) k++; var medio = rectas[rectas.Count / 2]; t.vias.Add(new NombreVia { Id = "v" + k, Nombre = nombre, X = medio.X, Fila = medio.Fila }); }
            c.Resultado = t; return c;
        }

        /// <summary>El mismo trazado con sitio para construir al menos hasta esos límites. Para partidas que empezaron con menos terreno.</summary>
        public Trazado ConTerreno(Terreno otro)
        {
            var t = Copia(); var a = Limites;
            t.Limites = new Terreno { XMin = Math.Min(a.XMin, otro.XMin), XMax = Math.Max(a.XMax, otro.XMax), FilaMin = Math.Min(a.FilaMin, otro.FilaMin), FilaMax = Math.Max(a.FilaMax, otro.FilaMax) };
            return t;
        }

        /// <summary>Sobre ese terreno. En un mapa sin mundo no hay más monte que los de los túneles por los que llegan y se van los trenes.</summary>
        internal Trazado ConRelieve(Relieve relieve) { if (relieve == null && Llegada != null) relieve = Relieve ?? new Relieve { Bocas = Bocas().ToList() }; if (relieve == Relieve) return this; var t = Copia(); t.Relieve = relieve; return t; }

        /// <summary>Por dónde va en túnel una vía, en metros desde su extremo A.</summary>
        public List<(double desde, double hasta)> Tuneles(Tramo t) => Relieve == null ? new List<(double, double)>() : Relieve.Tuneles(t.Piezas);
        /// <summary>Los metros de túnel de unas piezas seguidas.</summary>
        public double MetrosDeTunel(IReadOnlyList<Pieza> piezas) => Relieve == null || piezas.Count == 0 ? 0 : Relieve.Tuneles(piezas).Sum(x => x.hasta - x.desde);

        /// <summary>Si pasa por encima de otras vías, de cuáles: de las que tienen menos nivel. Cero si va por el suelo.</summary>
        public int Nivel(Pieza p) => niveles.TryGetValue(p, out int n) ? n : 0;
        internal Alzado Alzado => alzado = alzado ?? new Alzado(piezas.Keys, niveles, p => Relieve?.Tuneles(new[] { p }) ?? new List<(double, double)>(), p => Relieve?.Cuestas?.Perfil(new[] { p }) is float[] h ? s => Alzado.En(h, p.LargoM, s) : (Func<double, double>)null);
        /// <summary>Lo que va sobre el suelo una pieza a esos metros de su inicio.</summary>
        public double AltoSobreElSuelo(Pieza p, double metros) => Alzado.En(Alzado.De(p), p.LargoM, metros);

        /// <summary>Por dónde va sobre un puente una vía, en metros desde su extremo A.</summary>
        public List<(double desde, double hasta)> Puentes(Tramo t) => Puentes(t.Piezas);
        /// <summary>Lo mismo de unas piezas seguidas.</summary>
        public List<(double desde, double hasta)> Puentes(IReadOnlyList<Pieza> piezas) => Relieve?.Rio == null || piezas.Count == 0 ? new List<(double, double)>() : Relieve.Rio.Puentes(piezas);

        /// <summary>A qué altura va una vía, a trozos iguales de su principio a su fin. Null si va toda a la de la playa.</summary>
        public float[] Perfil(IReadOnlyList<Pieza> piezas)
        {
            if (piezas.Count == 0) return null; var r = Relieve?.Cuestas?.Perfil(piezas); if (niveles.Count == 0 || piezas.All(p => Alzado.De(p) == null)) return r;
            double largo = piezas.Sum(p => p.LargoM), s = 0; r = r ?? new float[Math.Max(1, (int)Math.Ceiling(largo / Cuestas.CadaM)) + 1]; int cual = 0;
            for (int i = 0; i < r.Length; i++) { double m = largo * i / (r.Length - 1); while (cual + 1 < piezas.Count && m > s + piezas[cual].LargoM) s += piezas[cual++].LargoM; r[i] += (float)AltoSobreElSuelo(piezas[cual], m - s); }
            return r;
        }

        /// <summary>Lo mismo en un mapa de otro tamaño y con lo que hay en sus zonas, sin sus edificios que cargan vagones. Lo que no cabe se queda sin poner.</summary>
        internal Trazado EnMundo(Terreno limites, IEnumerable<Objeto> nuevos)
        {
            var t = Copia(); t.Limites = limites; t.VelocidadMaxKmh = EnMundoKmh; t.objetos.RemoveAll(o => Ficha(o).Carga != null);
            foreach (var o in nuevos) { t.objetos.Add(o); if (t.ErrorDeObjeto(o) != null) t.objetos.RemoveAt(t.objetos.Count - 1); }
            string error = t.Error(); if (error != null) throw new InvalidOperationException(error);
            return t;
        }

        static List<Pieza> Camino(int x0, int fila0, int x1, int fila1, bool diagonalAntes)
        {
            int filas = Math.Abs(fila1 - fila0), hacia = x1 < x0 ? -1 : 1;
            if (Math.Abs(x1 - x0) < filas * CeldasPorFila) x1 = x0 + hacia * filas * CeldasPorFila;
            if (hacia < 0) { (x0, x1) = (x1, x0); (fila0, fila1) = (fila1, fila0); diagonalAntes = !diagonalAntes; }
            int baja = Math.Sign(fila1 - fila0), rectas = x1 - x0 - filas * CeldasPorFila, x = x0, f = fila0;
            var r = new List<Pieza>();
            void Rectas() { for (int i = 0; i < rectas; i++) r.Add(new Pieza(x++, f, 0)); }
            if (!diagonalAntes) Rectas();
            for (int i = 0; i < filas; i++) { r.Add(new Pieza(x, f, baja)); x += CeldasPorFila; f += baja; }
            if (diagonalAntes) Rectas();
            return r;
        }

        // ---- comprobar

        /// <summary>Un extremo de una pieza, con la inclinación que tiene la vía ahí.</summary>
        internal readonly struct Punta
        {
            public readonly Pieza Pieza; public readonly bool Fin;
            public Punta(Pieza pieza, bool fin) { Pieza = pieza; Fin = fin; }
            public int Baja => Pieza.Curva == null ? Pieza.Baja : Fin ? Pieza.Curva.HastaBaja : Pieza.Curva.Baja;
            public bool DeCurva => Pieza.Curva != null;
        }
        /// <summary>Lo que llega a un punto por cada lado del plano.</summary>
        internal sealed class Union { public readonly List<Punta> Izquierda = new List<Punta>(), Derecha = new List<Punta>(); public int Total => Izquierda.Count + Derecha.Count; public IEnumerable<Punta> Todas => Izquierda.Concat(Derecha); }

        internal Dictionary<(int x, int fila), Union> Uniones()
        {
            var r = new Dictionary<(int, int), Union>();
            Union En((int, int) p) => r.TryGetValue(p, out var u) ? u : r[p] = new Union();
            foreach (var p in piezas.Keys.OrderBy(p => p.X).ThenBy(p => p.Fila).ThenBy(p => p.Baja).ThenBy(p => p.Curva?.Clave, StringComparer.Ordinal))
            {
                var inicio = En(p.Inicio); var fin = En(p.Fin);
                (p.Curva == null || p.Curva.Hacia > 0 ? inicio.Derecha : inicio.Izquierda).Add(new Punta(p, false));
                (p.Curva == null || p.Curva.HastaHacia > 0 ? fin.Izquierda : fin.Derecha).Add(new Punta(p, true));
            }
            return r;
        }

        /// <summary>Por qué no se puede construir así, o null si está bien.</summary>
        public string Error()
        {
            foreach (var p in piezas.Keys)
                if (BajoElBorde(p)) continue;
                else if (p.Curva != null || Malla.De(p.X) != 0) { if (p.Esquinas.Any(e => e.x < Limites.XMin * CeldaM - 0.1 || e.x > Limites.XMax * CeldaM + 0.1 || e.y < Limites.FilaMin * SeparacionM - 0.1 || e.y > Limites.FilaMax * SeparacionM + 0.1)) return "Se sale del terreno"; }
                else if (p.X < Limites.XMin || p.FinX > Limites.XMax || Math.Min(p.Fila, p.FinFila) < Limites.FilaMin || Math.Max(p.Fila, p.FinFila) > Limites.FilaMax) return "Se sale del terreno";
            var uniones = Uniones();
            foreach (var u in uniones.Values)
            {
                int i = u.Izquierda.Count, d = u.Derecha.Count;
                if (i + d <= 1) continue;
                if (i == 0 || d == 0) return DosFinales;
                if (i + d > 4 || Math.Max(i, d) > 2) return "En un punto no caben tantas vías";
                if (i == 2 && d == 2)
                {
                    if (u.Todas.Any(p => p.DeCurva)) return "En un punto no caben tantas vías";
                    if (!u.Izquierda.Select(p => p.Baja).OrderBy(b => b).SequenceEqual(u.Derecha.Select(p => p.Baja).OrderBy(b => b)) || Math.Abs(u.Derecha[0].Baja - u.Derecha[1].Baja) != 1) return "En un punto no caben tantas vías";
                    continue;
                }
                var (solo, otras) = i == 1 ? (u.Izquierda[0], u.Derecha) : (u.Derecha[0], u.Izquierda);
                if (otras.Any(p => Math.Abs(p.Baja - solo.Baja) > 1)) return "La curva es demasiado cerrada: deja un trozo recto en medio";
                if (otras.Count == 2 && otras.All(p => p.Baja != solo.Baja)) return "Un desvío solo puede abrirse hacia un lado";
                if (otras.Count == 2 && otras[0].Baja == otras[1].Baja) return Juntas;      // una curva y una recta que salen iguales
            }
            var cuadricula = piezas.Keys.Where(p => p.Curva == null).ToList();
            foreach (var p in cuadricula.Where(p => p.Baja != 0))
            {
                int arriba = Math.Min(p.Fila, p.FinFila);
                foreach (var o in cuadricula)
                {
                    if (o.Baja != 0) { if (!o.Equals(p) && Math.Min(o.Fila, o.FinFila) == arriba && Math.Abs(o.X - p.X) < CeldasPorFila) return Juntas; continue; }
                    foreach (var (x, fila) in new[] { p.Inicio, p.Fin })
                        if (o.Fila == fila && o.FinX > x - CeldasPorFila && o.X < x + CeldasPorFila)
                            for (int k = o.X >= x ? x : o.FinX; k < (o.X >= x ? o.X : x); k++) if (!Tiene(new Pieza(k, fila, 0))) return Juntas;
                }
            }
            foreach (var camino in Cadenas(uniones, false).Where(c => c[0].Curva == null))         // que los desvíos y las curvas quepan uno detrás de otro
            {
                double x = 0, ultimo = 0, falta = Ocupa(uniones[camino[0].Inicio], camino[0], true);
                for (int k = 0; k < camino.Count; k++)
                {
                    x += camino[k].LargoM; var u = uniones[camino[k].Fin];
                    bool curva = k + 1 < camino.Count && camino[k + 1].Baja != camino[k].Baja, cruce = u.Izquierda.Count == 2 && u.Derecha.Count == 2;
                    if (k + 1 < camino.Count && !curva && !cruce) continue;
                    double mio = cruce ? CruceM : curva ? CurvaM : Ocupa(u, camino[k], false);
                    if (falta + mio > x - ultimo + HolguraM) return $"No cabe: hacen falta {Math.Ceiling((falta + mio) / CeldaM) * CeldaM:0} m entre un desvío y otro".Replace("un desvío y otro", curva || falta == CurvaM ? "el desvío y la curva" : "un desvío y otro");
                    ultimo = x; falta = mio;
                }
            }
            foreach (var c in Curvas) { string e = ErrorDeCurva(c.Curva, uniones); if (e != null) return e; }
            if (cuadricula.Any(p => Malla.De(p.X) != 0) && ErrorEntreMallas(uniones) is string mal) return mal;
            foreach (var o in objetos) { string e = ErrorDeObjeto(o); if (e != null) return e; }
            if (niveles.Values.Any(n => n > Alzado.NivelMaximo)) return "No caben más vías una encima de otra";
            return Alzado.Error;
        }

        // Lo que tienen que separarse dos vías, y a qué distancia de un desvío se puede cruzar otra.
        const double EntreViasM = 4.3, DesvioDeCruceM = 15;
        /// <summary>Cerca de donde se une a otras, a una curva le basta con irse separando de ellas.</summary>
        const double SaliendoM = 70;
        /// <summary>Con un ángulo menor, dos vías no se cruzan: se rozan. Es el seno de unos 24 grados.</summary>
        const double SenoDeCruce = 0.4;
        const string Juntas = "Dos vías quedan demasiado juntas";

        const string CruceEnDesvio = "No se puede cruzar tan cerca de un desvío";
        static bool HayDesvio(Dictionary<(int x, int fila), Union> uniones, double x, double y, params (int, int)[] menos) =>
            uniones.Any(u => u.Value.Total > 2 && !menos.Contains(u.Key) && Malla.Metros(u.Key.x, u.Key.fila) is var (a, b) && Math.Abs(a - x) < DesvioDeCruceM && Math.Abs(b - y) < DesvioDeCruceM);

        // Dos rectas de distinta dirección se pueden cruzar, si no es de refilón, pero ninguna puede acabar pegada a la otra.
        string ErrorEntreMallas(Dictionary<(int x, int fila), Union> uniones)
        {
            var rectas = Rectas();
            for (int i = 0; i < rectas.Count; i++)
                for (int k = 0; k < i; k++)
                {
                    var (a, b, m) = rectas[i]; var (c, d, n) = rectas[k]; if (m == n) continue;
                    if (Math.Max(a.x, b.x) + EntreViasM < Math.Min(c.x, d.x) || Math.Max(c.x, d.x) + EntreViasM < Math.Min(a.x, b.x) || Math.Max(a.y, b.y) + EntreViasM < Math.Min(c.y, d.y) || Math.Max(c.y, d.y) + EntreViasM < Math.Min(a.y, b.y)) continue;
                    if (Lejos(a, c, d) < EntreViasM || Lejos(b, c, d) < EntreViasM || Lejos(c, a, b) < EntreViasM || Lejos(d, a, b) < EntreViasM) return Juntas;
                    foreach (var (s, _, seno) in Cruce.Cortes(new[] { a, b }, new[] { c, d }, false))
                    {
                        if (seno < SenoDeCruce) return Juntas; double u = s / Math.Sqrt((b.x - a.x) * (b.x - a.x) + (b.y - a.y) * (b.y - a.y));
                        if (HayDesvio(uniones, a.x + (b.x - a.x) * u, a.y + (b.y - a.y) * u)) return CruceEnDesvio;
                    }
                }
            return null;
        }
        // De un punto a un segmento.
        static double Lejos((double x, double y) p, (double x, double y) a, (double x, double y) b)
        {
            double dx = b.x - a.x, dy = b.y - a.y, u = Math.Max(0, Math.Min(1, ((p.x - a.x) * dx + (p.y - a.y) * dy) / (dx * dx + dy * dy))), ex = p.x - a.x - u * dx, ey = p.y - a.y - u * dy; return Math.Sqrt(ex * ex + ey * ey);
        }

        // Las curvas se pueden cruzar con cualquier vía, pero no ir pegadas a ella.
        string ErrorDeCurva(Curva c, Dictionary<(int x, int fila), Union> uniones)
        {
            var m = c.Muestras; int n = m.Length, mio = Nivel(new Pieza(c));
            foreach (var (otra, nivel) in Lineas(c))
            {
                double x0 = otra.Min(e => e.x) - EntreViasM, x1 = otra.Max(e => e.x) + EntreViasM, y0 = otra.Min(e => e.y) - EntreViasM, y1 = otra.Max(e => e.y) + EntreViasM;
                (double d, double seno) A(int k)
                {
                    double x = m[k].sitio.X, y = -m[k].sitio.Z; if (x < x0 || x > x1 || y < y0 || y > y1) return (double.MaxValue, 0);
                    double mejor = double.MaxValue, seno = 0, rumbo = (m[k].sitio.Rumbo - 90) * Math.PI / 180;
                    for (int i = 0; i + 1 < otra.Count; i++)
                    {
                        double dx = otra[i + 1].x - otra[i].x, dy = otra[i + 1].y - otra[i].y, l = Math.Sqrt(dx * dx + dy * dy), u = Math.Max(0, Math.Min(1, ((x - otra[i].x) * dx + (y - otra[i].y) * dy) / (l * l))), ex = x - otra[i].x - u * dx, ey = y - otra[i].y - u * dy, d = Math.Sqrt(ex * ex + ey * ey);
                        if (d < mejor) { mejor = d; seno = Math.Abs(Math.Cos(rumbo) * dy - Math.Sin(rumbo) * dx) / l; }
                    }
                    return (mejor, seno);
                }
                for (int k = 0; k < n; k++)
                {
                    var (d, seno) = A(k); if (d >= EntreViasM) continue;
                    if (k == 0 || k == n - 1) { if (d > 0.01) return Juntas; continue; }
                    if ((m[k].s < SaliendoM && d >= A(k - 1).d - 1e-3) || (c.LargoM - m[k].s < SaliendoM && d >= A(k + 1).d - 1e-3)) continue;
                    if (seno < SenoDeCruce) return Juntas;
                    if (nivel == mio && HayDesvio(uniones, m[k].sitio.X, -m[k].sitio.Z, (c.X, c.Fila), (c.HastaX, c.HastaFila))) return CruceEnDesvio;
                }
            }
            foreach (var u in uniones.Where(u => u.Value.Total == 1 && u.Key != (c.X, c.Fila) && u.Key != (c.HastaX, c.HastaFila)))
            {
                var (x, y) = Malla.Metros(u.Key.x, u.Key.fila); if (m.Any(p => Math.Abs(p.sitio.X - x) < EntreViasM && Math.Abs(p.sitio.Z + y) < EntreViasM)) return Juntas;
            }
            return null;
        }

        // Las demás vías: cada recta de la cuadrícula, entera aunque tenga desvíos, y cada una de las otras curvas.
        List<(IReadOnlyList<(double x, double y)> esquinas, int nivel)> Lineas(Curva menos)
        {
            var r = Curvas.Where(p => !p.Curva.Equals(menos)).Select(p => (p.Esquinas, Nivel(p))).ToList();
            r.AddRange(Rectas().Select(q => ((IReadOnlyList<(double, double)>)new[] { q.a, q.b }, 0))); return r;
        }
        List<((double x, double y) a, (double x, double y) b, int malla)> Rectas()
        {
            var r = new List<((double x, double y), (double x, double y), int)>();
            foreach (var recta in piezas.Keys.Where(p => p.Curva == null).GroupBy(p => (p.Baja, p.Fila * CeldasPorFila - p.Baja * p.X)))
            {
                (int x, int fila)? de = null, a = null; void Cerrar() { if (de.HasValue) r.Add((Malla.Metros(de.Value.x, de.Value.fila), Malla.Metros(a.Value.x, a.Value.fila), Malla.De(de.Value.x))); }
                foreach (var p in recta.OrderBy(p => p.X)) { if (a?.x != p.X) { Cerrar(); de = p.Inicio; } a = p.Fin; }
                Cerrar();
            }
            return r;
        }

        /// <summary>
        /// Una curva de un punto a otro. En cada extremo sigue la vía que acaba allí o, si pasa de largo, sale de ella con un desvío.
        /// De las que se pueden hacer se elige la más corta; con «variante», la siguiente que vaya por otro sitio, y así dando la vuelta.
        /// «PorEncima» es que no cruce a su altura las vías que encuentre: sube antes y baja después.
        /// </summary>
        public Cambio Unir(int x0, int fila0, int x1, int fila1, bool electrificada, int variante = 0, bool porEncima = false)
        {
            var uniones = Uniones(); if (x0 == x1 && fila0 == fila1) return new Cambio { Error = "Arrastra de un punto a otro" };
            // Por dónde se puede salir de un punto: hacia qué lado y con qué inclinación.
            List<(int lado, int baja)> Salidas(int x, int fila)
            {
                if (!uniones.TryGetValue((x, fila), out var u)) return new List<(int, int)> { (1, 0), (-1, 0) };
                int i = u.Izquierda.Count, d = u.Derecha.Count;
                if (i + d == 1) return new List<(int, int)> { i == 1 ? (1, u.Izquierda[0].Baja) : (-1, u.Derecha[0].Baja) };
                if (i != 1 || d != 1 || u.Izquierda[0].Baja != u.Derecha[0].Baja) return new List<(int, int)>();
                int b = u.Izquierda[0].Baja; return new[] { (1, b - 1), (1, b + 1), (-1, b - 1), (-1, b + 1) }.Where(s => Math.Abs(s.Item2) <= 1).ToList();
            }
            var de = Salidas(x0, fila0); var a = Salidas(x1, fila1); if (de.Count == 0 || a.Count == 0) return new Cambio { Error = "De ahí no puede salir otra vía: hay un desvío o una curva" };
            var todas = de.SelectMany(p => a.SelectMany(q => Curva.Formas.Select(f => new Curva(x0, fila0, p.lado, p.baja, x1, fila1, -q.lado, q.baja, f)))).Where(c => c.Vale).OrderBy(c => c.LargoM).Take(variante > 0 ? int.MaxValue : CurvasAProbar).ToList();
            var buenas = new List<Cambio>(); Cambio primero = null;
            foreach (var curva in todas)
            {
                if (buenas.Any(b => Parecidas(b.Piezas[0].Curva, curva))) continue;
                var c = new Cambio { Piezas = { new Pieza(curva) } }; var t = Copia();
                if (EnLinea(c.Piezas[0])) c.Error = "La línea general no se puede tocar";
                else if (Cruce.Cortes(curva.Esquinas, curva.Esquinas, true).Any(q => q.seno < SenoDeCruce)) c.Error = Juntas;       // con vuelta entera, se roza a sí misma
                else { t.piezas[c.Piezas[0]] = electrificada; if (porEncima) t.PonerEncima(c.Piezas[0]); c.Error = t.ErrorDeCurva(curva, t.Uniones()) ?? t.Error(); }
                primero = primero ?? c; if (c.Error != null) continue;
                t.Nombrar(); c.Resultado = t; if (buenas.Count == variante) return c; buenas.Add(c);
            }
            return buenas.Count > 0 ? buenas[variante % buenas.Count] : primero ?? new Cambio { Error = "Ahí no cabe una curva: necesita más sitio" };
        }
        // Las que se prueban mientras se arrastra, y lo que tienen que separarse dos para que elegir entre ellas tenga sentido.
        const int CurvasAProbar = 24;
        const double OtroSitioM = 30;
        static bool Parecidas(Curva a, Curva b)
        {
            bool Cerca(Curva p, Curva q) => p.Muestras.Where((_, i) => i % 5 == 0).All(m => q.Muestras.Any(n => { double x = m.sitio.X - n.sitio.X, z = m.sitio.Z - n.sitio.Z; return x * x + z * z < OtroSitioM * OtroSitioM; }));
            return Cerca(a, b) && Cerca(b, a);
        }

        // Del eje de una vía a un edificio: el andén y el muelle están a 1,75 m. Y lo que puede sobresalir del terreno.
        const double GaliboM = 1.7, AlrededorM = 36;

        string ErrorDeObjeto(Objeto o)
        {
            var f = construcciones[o.Tipo]; var (cx, cy) = Malla.Metros(o.X, o.Fila); var mia = Huella(o).ToList(); var cajas = mia.Select(r => r.Caja).ToList();
            foreach (var (x0, y0, x1, y1) in cajas)
                if (x0 < Limites.XMin * CeldaM - AlrededorM || x1 > Limites.XMax * CeldaM + AlrededorM || y0 < Limites.FilaMin * SeparacionM - AlrededorM || y1 > Limites.FilaMax * SeparacionM + AlrededorM) return $"{f.Nombre}: se sale del terreno";
            if (Relieve != null && mia.Any(r => Relieve.HayMonte(r))) return $"{f.Nombre}: ahí hay un monte";
            if (Relieve?.Rio != null && mia.Any(r => Relieve.Rio.Toca(r))) return $"{f.Nombre}: por ahí pasa el río";
            // Lo que está lejos se descarta antes de medir: hay miles de piezas.
            double lejos = f.RadioM.HasValue ? CeldaM : GaliboM, ix = cajas.Min(r => r.x0) - lejos, dx = cajas.Max(r => r.x1) + lejos, iy = cajas.Min(r => r.y0) - lejos, dy = cajas.Max(r => r.y1) + lejos;
            foreach (var p in piezas.Keys)
            {
                var e = p.Esquinas;
                for (int i = 0; i + 1 < e.Count; i++)
                {
                    double ax = e[i].x, ay = e[i].y, bx = e[i + 1].x, by = e[i + 1].y; if (Math.Max(ax, bx) < ix || Math.Min(ax, bx) > dx || Math.Max(ay, by) < iy || Math.Min(ay, by) > dy) continue;
                    // En el puente giratorio las vías acaban en el borde: a una celda del centro.
                    if (f.RadioM.HasValue ? Lejos((cx, cy), e[i], e[i + 1]) < CeldaM - 0.01 : mia.Any(r => r.Distancia(e[i], e[i + 1]) < GaliboM)) return $"{f.Nombre}: pasa una vía por en medio";
                }
            }
            foreach (var otro in objetos)
                if (otro != o && Huella(otro).Any(b => mia.Any(a => a.Pisa(b)))) return $"{f.Nombre}: choca con {construcciones[otro.Tipo].Nombre}";
            return null;
        }

        /// <summary>Lo que ocupa en el suelo.</summary>
        public IEnumerable<Rectangulo> Huella(Objeto o)
        {
            var f = construcciones[o.Tipo]; int m = Malla.De(o.X); double x = Malla.Dentro(o.X) * CeldaM, y = o.Fila * SeparacionM;
            if (f.RadioM.HasValue) { double r = f.RadioM.Value; yield return new Rectangulo(m, x - r, y - r, x + r, y + r); }
            foreach (var h in f.HuellaM) yield return o.Girado ? new Rectangulo(m, x - h[3], y - h[2], x - h[1], y - h[0]) : new Rectangulo(m, x + h[1], y + h[0], x + h[3], y + h[2]);
        }

        // ---- andenes

        /// <summary>El borde y el fondo de un andén, desde el eje de la vía; y lo que miden sus módulos y sus rampas.</summary>
        internal const double BordeAndenM = 1.75, FondoAndenM = 6, ModuloAndenM = 6, RampaAndenM = 9;
        readonly Dictionary<Objeto, (double desde, double hasta)?> andenes = new Dictionary<Objeto, (double, double)?>();

        /// <summary>De dónde a dónde llega el andén de una estación, sin las rampas: metros desde su origen, hacia donde mira. Null si no tiene o no le queda sitio.</summary>
        public (double desde, double hasta)? Anden(Objeto o) { if (!andenes.TryGetValue(o, out var a)) andenes.Add(o, a = MedirAnden(o)); return a; }

        /// <summary>Lo que ocupa en el suelo, con las rampas. Null si no hay andén.</summary>
        public Rectangulo? SueloDeAnden(Objeto o)
        {
            if (!(Anden(o) is var (desde, hasta))) return null; int m = Malla.De(o.X); double x = Malla.Dentro(o.X) * CeldaM, y = o.Fila * SeparacionM; desde -= RampaAndenM; hasta += RampaAndenM;
            return o.Girado ? new Rectangulo(m, x - hasta, y - FondoAndenM, x - desde, y - BordeAndenM) : new Rectangulo(m, x + desde, y + BordeAndenM, x + hasta, y + FondoAndenM);
        }

        (double, double)? MedirAnden(Objeto o)
        {
            var f = construcciones[o.Tipo].Anden; if (f == null) return null; int s = o.Girado ? -1 : 1, malla = Malla.De(o.X); double cx = Malla.Dentro(o.X) * CeldaM, cy = o.Fila * SeparacionM, desde = -f.LargoM / 2 - RampaAndenM, hasta = -desde; bool tapado = false;
            void Corta(double a, double b) { if (a <= 0 && b >= 0) tapado = true; else if (a > 0) hasta = Math.Min(hasta, a); else desde = Math.Max(desde, b); }
            void Estorba(Rectangulo r)
            {
                if (r.malla != malla)
                {
                    // Girado respecto al andén: lo que ocupa de su franja es lo que ocupan sus cuatro lados.
                    var l = r.Esquinas.Select(p => Malla.DelPlano(malla, p.x, p.y)).ToList(); double de = double.MaxValue, a1 = double.MinValue;
                    for (int i = 0; i < 4; i++) if (EnLaFranja(l[i], l[(i + 1) % 4], BordeAndenM, FondoAndenM) is var (u, v)) { de = Math.Min(de, u); a1 = Math.Max(a1, v); }
                    if (de <= a1) Corta(de, a1); return;
                }
                double a = s * (r.y0 - cy), b = s * (r.y1 - cy); if (Math.Max(a, b) <= BordeAndenM || Math.Min(a, b) >= FondoAndenM) return;
                a = s * (r.x0 - cx); b = s * (r.x1 - cx); Corta(Math.Min(a, b), Math.Max(a, b));
            }
            // De dónde a dónde va, a lo largo del andén, el trozo de un segmento que pasa entre dos distancias a la vía. Null si no pasa.
            (double, double)? EnLaFranja((double x, double y) p, (double x, double y) q, double cerca, double lejos)
            {
                double a = s * (p.y - cy), b = s * (q.y - cy); if (Math.Max(a, b) <= cerca || Math.Min(a, b) >= lejos) return null;
                double m = s * (p.x - cx), n = s * (q.x - cx); double Donde(double d) => Math.Abs(b - a) < 1e-9 ? m : m + (n - m) * Math.Max(0, Math.Min(1, (d - a) / (b - a)));
                var (u, v) = Math.Abs(b - a) < 1e-9 ? (m, n) : (Donde(cerca), Donde(lejos)); return (Math.Min(u, v), Math.Max(u, v));
            }
            foreach (var p in piezas.Keys)
            {
                var e = p.Esquinas;
                for (int i = 0; i + 1 < e.Count; i++)
                    if (EnLaFranja(Malla.DelPlano(malla, e[i].x, e[i].y), Malla.DelPlano(malla, e[i + 1].x, e[i + 1].y), BordeAndenM - GaliboM, FondoAndenM + GaliboM) is var (u, v)) Corta(u - GaliboM, v + GaliboM);
            }
            foreach (var otro in objetos) if (otro != o) foreach (var r in Huella(otro)) Estorba(r);
            foreach (var otro in objetos.TakeWhile(x => x != o)) if (SueloDeAnden(otro) is Rectangulo suelo) Estorba(suelo);      // de dos estaciones seguidas, primero la que se puso antes
            if (tapado) return null;
            double Modulos(double m) => ModuloAndenM * Math.Max(0, Math.Floor((m - RampaAndenM) / ModuloAndenM + 1e-6)); double atras = -Modulos(-desde), delante = Modulos(hasta);
            if (Relieve != null)
            {
                bool Monte(double a, double b) { double p = cx + s * a, q = cx + s * b, y0 = cy + s * BordeAndenM, y1 = cy + s * FondoAndenM; (p, q, y0, y1) = (Math.Min(p, q), Math.Max(p, q), Math.Min(y0, y1), Math.Max(y0, y1)); var r = new Rectangulo(malla, p, y0, q, y1); return Relieve.HayMonte(r) || (Relieve.Rio != null && Relieve.Rio.Toca(r)); }
                while (delante > 0 && Monte(0, delante + RampaAndenM)) delante -= ModuloAndenM; while (atras < 0 && Monte(atras - RampaAndenM, 0)) atras += ModuloAndenM;
            }
            return delante - atras < 2 * ModuloAndenM ? ((double, double)?)null : (atras, delante);
        }

        /// <summary>
        /// El mismo trazado con la línea general más larga, para que se vea seguir más allá del terreno y los trenes no salgan
        /// de la nada. Solo para dibujarlo. Si las líneas acaban en un túnel, no hace falta.
        /// </summary>
        internal Trazado ConLinea(int celdas)
        {
            if (Llegada != null) return this; celdas += Math.Max(0, Limites.XMax - Salida.X);
            var t = Copia(); bool hilo = Electrificada(new Pieza(Salida.X - 1, Salida.Fila, 0));
            for (int i = 0; i < celdas; i++) t.piezas.Add(new Pieza(Salida.X + i, Salida.Fila, 0), hilo);
            return t;
        }

        /// <summary>
        /// El mismo trazado con la vía que lleva encima cada puente giratorio, de una celda a cada lado de su centro. Es lo que usan
        /// las reglas; para construir y para dibujar, ahí no hay vía.
        /// </summary>
        internal Trazado ConPuentes()
        {
            var con = objetos.Where(o => Ficha(o).RadioM.HasValue).ToList(); if (con.Count == 0) return this;
            var t = Copia(); var uniones = Uniones();
            foreach (var o in con)
            {
                var llegan = new[] { o.X - 1, o.X + 1 }.Where(x => uniones.ContainsKey((x, o.Fila))).SelectMany(x => uniones[(x, o.Fila)].Todas).ToList(); if (llegan.Count == 0) continue;
                bool hilo = llegan.Any(p => piezas[p.Pieza]);
                foreach (int x in new[] { o.X - 1, o.X }) t.piezas.Add(new Pieza(x, o.Fila, 0), hilo);
                t.bordes.Add((o.X - 1, o.Fila)); t.bordes.Add((o.X + 1, o.Fila));
                t.vias.Add(new NombreVia { Id = IdPuente(o), Nombre = "Puente giratorio", X = o.X, Fila = o.Fila });
            }
            return t;
        }
        internal static string IdPuente(Objeto o) => $"puente{o.X}_{o.Fila}";

        // Metros que ocupa el desvío de ese punto en una de sus vías.
        static double Ocupa(Union u, Pieza p, bool alPrincipio)
        {
            if (u.Total == 4) return CruceM;
            if (u.Total == 2 && u.Izquierda.Count == 1 && u.Izquierda[0].Baja != u.Derecha[0].Baja) return CurvaM;
            if (u.Total != 3) return 0;
            return (alPrincipio ? u.Derecha : u.Izquierda).Count == 1 ? PuntaM : TalonM;
        }

        // Donde acaba una vía aunque siga recta: en el borde de un puente giratorio y donde empieza lo de cada túnel, que siempre es una vía aparte.
        bool Corta((int x, int fila) p) => bordes.Contains(p) || Llegada != null && Bordes.Any(b => b.ProtegidaDesdeX == p.x && b.Fila == p.fila);

        // Las piezas seguidas, de desvío a desvío. Un cruce no corta: cada vía sigue recta. Cada curva va sola.
        internal List<List<Pieza>> Cadenas(Dictionary<(int x, int fila), Union> uniones, bool cortarPorHilo)
        {
            bool Sigue(Pieza p, out Pieza s)
            {
                var u = uniones[p.Fin]; s = default; if (p.Curva != null || Corta(p.Fin)) return false;
                if (u.Izquierda.Count == 1 && u.Derecha.Count == 1) s = u.Derecha[0].Pieza;
                else if (u.Izquierda.Count == 2 && u.Derecha.Count == 2) s = u.Derecha.First(o => o.Baja == p.Baja).Pieza;
                else return false;
                if (s.Curva != null) return false;
                return !cortarPorHilo || piezas[s] == piezas[p];
            }
            var siguientes = new Dictionary<Pieza, Pieza>();
            foreach (var p in piezas.Keys) if (Sigue(p, out var s)) siguientes.Add(p, s);
            var conAnterior = new HashSet<Pieza>(siguientes.Values);
            var r = new List<List<Pieza>>();
            foreach (var p in piezas.Keys.Where(p => !conAnterior.Contains(p)).OrderBy(p => p.X).ThenBy(p => p.Fila).ThenBy(p => p.Baja))
            {
                var l = new List<Pieza> { p }; while (siguientes.TryGetValue(l[l.Count - 1], out var s)) l.Add(s);
                r.Add(l);
            }
            return r;
        }

        // ---- nombres. Se quedan pegados a un punto, para que no cambien al construir en otra parte

        /// <summary>A partir de estos metros rectos, una vía nueva recibe número.</summary>
        const int CeldasConNumero = 5;

        void Nombrar()
        {
            var uniones = Uniones(); var cadenas = Cadenas(uniones, true); var conNombre = new HashSet<List<Pieza>>();
            var quedan = new List<NombreVia>();
            foreach (var n in vias) { var c = cadenas.FirstOrDefault(l => l.Any(n.En)); if (c != null && conNombre.Add(c)) quedan.Add(n); }
            // La que llega a un túnel, la haga el jugador como la haga, se llama siempre igual.
            if (Llegada != null)
                foreach (var (b, cual) in new[] { (Llegada, "llegada"), (Salida, "salida") })
                {
                    if (quedan.Any(n => n.Id == "via_" + cual) || !uniones.TryGetValue((b.ProtegidaDesdeX, b.Fila), out var u)) continue;
                    var c = cadenas.FirstOrDefault(l => !conNombre.Contains(l) && u.Todas.Any(q => l.Contains(q.Pieza))); if (c == null || c[0].Curva == null && c.All(q => q.Baja != 0)) continue;
                    var recta = c[0].Curva != null ? c[0] : c.Where(q => q.Baja == 0).OrderBy(q => Math.Abs(q.X - b.ProtegidaDesdeX)).First();
                    conNombre.Add(c); quedan.Add(new NombreVia { Id = "via_" + cual, Nombre = "Vía de " + cual, X = recta.X, Fila = recta.Fila, Curva = c[0].Curva?.Clave });
                }
            foreach (var c in cadenas.Where(c => !conNombre.Contains(c) && (c[0].Curva != null || c.Count(p => p.Baja == 0) >= CeldasConNumero)))
            {
                if (c[0].Curva is Curva curva)
                {
                    int m = 1; while (quedan.Concat(vias).Any(n => n.Id == "c" + m || n.Nombre == "Curva " + m)) m++;
                    quedan.Add(new NombreVia { Id = "c" + m, Nombre = "Curva " + m, X = curva.X, Fila = curva.Fila, Curva = curva.Clave }); continue;
                }
                int k = 1; while (quedan.Any(n => n.Id == "v" + k || n.Nombre == "Vía " + k)) k++;
                var rectas = c.Where(p => p.Baja == 0).ToList(); var medio = rectas[rectas.Count / 2];
                quedan.Add(new NombreVia { Id = "v" + k, Nombre = "Vía " + k, X = medio.X, Fila = medio.Fila });
            }
            vias = quedan;
            var puntos = uniones.Where(u => u.Value.Total == 3).Select(u => u.Key).ToList();
            desvios = desvios.Where(d => puntos.Contains((d.X, d.Fila))).ToList();
            foreach (var (x, fila) in puntos.Where(p => !desvios.Any(d => d.X == p.x && d.Fila == p.fila)).OrderBy(p => p.x).ThenBy(p => p.fila).ToList())
            {
                int k = 1; while (desvios.Any(d => d.Id == "d" + k)) k++;
                desvios.Add(new NombreDesvio { Id = "d" + k, X = x, Fila = fila });
            }
        }

        // ---- sacar los tramos y los desvíos

        /// <summary>Lo que usan las reglas. El extremo A de un tramo es el de atrás en su cuadrícula, que si no está girada es el de la izquierda, y si es una curva, donde se empezó a dibujar.</summary>
        public DefinicionPatio Compilar()
        {
            if (bordes.Count == 0 && ConPuentes() is Trazado con && con != this && con.bordes.Count > 0) return con.Compilar();
            var uniones = Uniones(); var d = new DefinicionPatio { Id = Id, Nombre = Nombre, VelocidadMaxKmh = VelocidadMaxKmh, VelocidadRectaKmh = VelocidadRectaKmh };
            var porInicio = new Dictionary<Pieza, Tramo>(); var porFin = new Dictionary<Pieza, Tramo>();
            foreach (var c in Cadenas(uniones, true))
            {
                var n = vias.FirstOrDefault(v => c.Any(v.En));
                var t = new Tramo { Id = n?.Id ?? "t" + c[0], Nombre = n?.Nombre, LongitudM = c.Sum(p => p.LargoM), Electrificado = piezas[c[0]], Piezas = c, Alturas = Perfil(c), AlzadoM = c.Count == 1 ? Alzado.De(c[0]) : null };
                d.Tramos.Add(t); porInicio.Add(c[0], t); porFin.Add(c[c.Count - 1], t);
            }
            if (VelocidadRectaKmh > VelocidadMaxKmh) MarcarRectas(uniones, d.Tramos);
            d.Cruces = Cruce.Buscar(d.Tramos, uniones, Nivel);
            string Con(Punta p) => p.Fin ? porFin[p.Pieza].Id + ".B" : porInicio[p.Pieza].Id + ".A";
            foreach (var par in uniones.OrderBy(u => u.Key.x).ThenBy(u => u.Key.fila))
            {
                var (x, fila) = par.Key; var iz = par.Value.Izquierda; var de = par.Value.Derecha; int total = iz.Count + de.Count;
                var n = new Nodo { Id = $"n{x}_{fila}", X = x, Fila = fila };
                if (total == 1)
                {
                    n.Tipo = x == Salida.X && fila == Salida.Fila ? TipoNodo.Salida : EsBorde(x, fila) ? TipoNodo.Llegada : TipoNodo.Topera;
                    n.Tronco = Con(par.Value.Todas.First()); n.ALaDerecha = iz.Count == 1;
                }
                else if (total == 2)
                {
                    if (piezas[iz[0].Pieza] == piezas[de[0].Pieza] && !Corta(par.Key) && !iz[0].DeCurva && !de[0].DeCurva) continue;       // la misma vía
                    n.Tipo = TipoNodo.Union; n.Tronco = Con(iz[0]); n.Recta = Con(de[0]);
                }
                else if (total == 3)
                {
                    n.Id = desvios.First(v => v.X == x && v.Fila == fila).Id; n.Tipo = TipoNodo.Desvio;
                    bool abreDerecha = de.Count == 2; var solo = abreDerecha ? iz[0] : de[0]; var otras = abreDerecha ? de : iz;
                    var recta = otras.First(p => p.Baja == solo.Baja); var desviada = otras.First(p => p.Baja != solo.Baja);
                    n.Tronco = Con(solo); n.Recta = Con(recta); n.Desviada = Con(desviada);
                }
                else
                {
                    foreach (var p in iz) { var s = de.First(o => o.Baja == p.Baja); if (piezas[p.Pieza] != piezas[s.Pieza]) d.Nodos.Add(new Nodo { Id = $"n{x}_{fila}_{p.Baja}", X = x, Fila = fila, Tipo = TipoNodo.Union, Tronco = Con(p), Recta = Con(s) }); }
                    continue;
                }
                d.Nodos.Add(n);
            }
            return d;
        }

        // Una recta sigue mientras no cambia de inclinación, aunque pase por desvíos y sea parte de varias vías. También lo es lo que
        // no gira de una curva. Donde se une a otra vía que lleva otra inclinación, lo del desvío ya no cuenta.
        void MarcarRectas(Dictionary<(int x, int fila), Union> uniones, List<Tramo> tramos)
        {
            var trozos = new List<(Tramo tramo, double desde, double hasta)>(); var libre = new List<(bool desde, bool hasta)>(); var de = new Dictionary<(Pieza pieza, bool fin), int>();
            foreach (var t in tramos)
            {
                double s = 0; void Trozo(double a, double b) { trozos.Add((t, a, b)); libre.Add((true, true)); }
                foreach (var p in t.Piezas)
                {
                    if (p.Curva == null) { de[(p, false)] = de[(p, true)] = trozos.Count; Trozo(s, s + p.LargoM); }
                    else
                    {
                        var l = p.Curva.Trechos;
                        for (int i = 0; i < l.Count; i++)
                        {
                            if (l[i].Giro != 0) continue; double a = s + l[i].DesdeM, b = a + l[i].LargoM;
                            if (i > 0 && l[i - 1].Giro == 0) trozos[trozos.Count - 1] = (t, trozos[trozos.Count - 1].desde, b); else Trozo(a, b);
                            if (i == 0) de[(p, false)] = trozos.Count - 1; if (i == l.Count - 1) de[(p, true)] = trozos.Count - 1;
                        }
                    }
                    s += p.LargoM;
                }
            }
            var con = Enumerable.Range(0, trozos.Count).ToArray(); int Raiz(int i) { while (con[i] != i) i = con[i] = con[con[i]]; return i; }
            void Seguida(Punta p) { int i = de[(p.Pieza, p.Fin)]; if (p.Fin) libre[i] = (libre[i].desde, false); else libre[i] = (false, libre[i].hasta); }
            foreach (var u in uniones.Where(u => !bordes.Contains(u.Key)).Select(u => u.Value))
                foreach (var a in u.Izquierda) foreach (var b in u.Derecha) if (a.Baja == b.Baja) { con[Raiz(de[(a.Pieza, a.Fin)])] = Raiz(de[(b.Pieza, b.Fin)]); Seguida(a); Seguida(b); }
            foreach (var g in Enumerable.Range(0, trozos.Count).GroupBy(Raiz).Where(g => g.Sum(i => trozos[i].hasta - trozos[i].desde) >= RectaLargaM))
            {
                var juntos = new List<int[]>();     // de cada tramo, el primer trozo seguido y el último
                foreach (int i in g) if (juntos.Count > 0 && juntos[juntos.Count - 1] is var u && trozos[u[1]].tramo == trozos[i].tramo && trozos[i].desde - trozos[u[1]].hasta < Corte.Eps) u[1] = i; else juntos.Add(new[] { i, i });
                foreach (var u in juntos)
                {
                    double a = trozos[u[0]].desde + (libre[u[0]].desde ? TalonM : 0), b = trozos[u[1]].hasta - (libre[u[1]].hasta ? TalonM : 0);
                    if (b > a) trozos[u[0]].tramo.Rectas.Add((a, b));
                }
            }
        }
    }
}
