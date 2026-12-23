using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>Un trozo de vía de la cuadrícula. Va siempre de izquierda a derecha: recto, o en diagonal a la fila de al lado.</summary>
    public readonly struct Pieza : IEquatable<Pieza>
    {
        public readonly int X, Fila;
        /// <summary>0 si es recta, 1 si acaba en la fila siguiente y -1 si acaba en la anterior.</summary>
        public readonly int Baja;
        public Pieza(int x, int fila, int baja) { X = x; Fila = fila; Baja = baja; }
        public int FinX => X + (Baja == 0 ? 1 : Trazado.CeldasPorFila);
        public int FinFila => Fila + Baja;
        public double LargoM => Baja == 0 ? Trazado.CeldaM : Trazado.DiagonalM;
        internal (int, int) Inicio => (X, Fila);
        internal (int, int) Fin => (FinX, FinFila);
        public bool Equals(Pieza o) => X == o.X && Fila == o.Fila && Baja == o.Baja;
        public override bool Equals(object o) => o is Pieza p && Equals(p);
        public override int GetHashCode() => (X * 397 ^ Fila) * 397 ^ Baja;
        public override string ToString() => $"{X}_{Fila}_{Baja}";
    }

    /// <summary>
    /// La forma de una playa de vías, que el jugador puede cambiar. Es una cuadrícula que sale de las piezas 3D:
    /// con tangente 1:9, dos vías a 4,50 m se unen en 40,5 m, que son tres celdas.
    /// De ella se sacan los tramos y los desvíos que usan las reglas: <see cref="Compilar"/>.
    /// </summary>
    public sealed class Trazado
    {
        public const double SeparacionM = 4.5, CeldaM = 13.5;
        public const int CeldasPorFila = 3;
        public static readonly double DiagonalM = Math.Sqrt(CeldasPorFila * CeldaM * CeldasPorFila * CeldaM + SeparacionM * SeparacionM);

        const string DosFinales = "Dos vías no pueden acabar en el mismo punto";
        // Lo que ocupa cada pieza a cada lado de su punto de la cuadrícula.
        const double PuntaM = 14.25, TalonM = 20.25, CruceM = 20.25, CurvaM = 10.5, HolguraM = 0.15;

        public sealed class Terreno { public int XMin, XMax, FilaMin, FilaMax; }
        public sealed class Punto { public int X, Fila; }
        public sealed class PuntoSalida { public int X, Fila, ProtegidaDesdeX; }
        public sealed class Trazo { public int X, Fila, HastaX, HastaFila; public bool Electrificado; }
        /// <summary>El nombre de la vía que pasa por la pieza recta que empieza ahí.</summary>
        public sealed class NombreVia { public string Id, Nombre; public int X, Fila; }
        public sealed class NombreDesvio { public string Id; public int X, Fila; }

        sealed class Fichero
        {
            public string Id, Nombre;
            public double VelocidadMaxKmh = 30;
            public Terreno Terreno; public PuntoSalida Salida; public Punto Maniobras;
            public List<Trazo> Trazos; public List<NombreVia> Vias; public List<NombreDesvio> Desvios;
        }

        public string Id { get; private set; }
        public string Nombre { get; private set; }
        public double VelocidadMaxKmh { get; private set; }
        public Terreno Limites { get; private set; }
        /// <summary>Por donde llegan y se van los trenes. Desde su X protegida hasta ahí, la vía no se toca.</summary>
        public PuntoSalida Salida { get; private set; }
        /// <summary>Donde empieza la locomotora de maniobras.</summary>
        public Punto Maniobras { get; private set; }
        /// <summary>Cada pieza, y si tiene catenaria.</summary>
        readonly Dictionary<Pieza, bool> piezas = new Dictionary<Pieza, bool>();
        List<NombreVia> vias; List<NombreDesvio> desvios;

        public IEnumerable<Pieza> Piezas => piezas.Keys;
        public bool Tiene(Pieza p) => piezas.ContainsKey(p);
        public bool Electrificada(Pieza p) => piezas.TryGetValue(p, out bool e) && e;

        // ---- leer, escribir y copiar

        public static Trazado DesdeJson(string json)
        {
            var f = Json.Leer<Fichero>(json);
            if (f?.Terreno == null || f.Salida == null || f.Maniobras == null || f.Trazos == null) throw new FormatException("Al trazado le faltan datos");
            var t = new Trazado { Id = f.Id, Nombre = f.Nombre, VelocidadMaxKmh = f.VelocidadMaxKmh, Limites = f.Terreno, Salida = f.Salida, Maniobras = f.Maniobras, vias = f.Vias ?? new List<NombreVia>(), desvios = f.Desvios ?? new List<NombreDesvio>() };
            foreach (var z in f.Trazos)
            {
                int dx = z.HastaX - z.X, df = z.HastaFila - z.Fila, baja = Math.Sign(df);
                if (dx <= 0 || (df != 0 && dx != Math.Abs(df) * CeldasPorFila)) throw new FormatException($"Trazo imposible desde {z.X},{z.Fila}");
                for (var p = new Pieza(z.X, z.Fila, baja); p.X < z.HastaX; p = new Pieza(p.FinX, p.FinFila, baja)) t.piezas[p] = z.Electrificado;
            }
            string error = t.Error(); if (error != null) throw new FormatException(error);
            t.Nombrar(); return t;
        }

        public string AJson()
        {
            var trazos = new List<Trazo>(); var hechas = new HashSet<Pieza>();
            foreach (var p in piezas.Keys.OrderBy(p => p.X).ThenBy(p => p.Fila).ThenBy(p => p.Baja))
            {
                if (hechas.Contains(p)) continue;
                var u = p; hechas.Add(p);
                while (true) { var s = new Pieza(u.FinX, u.FinFila, p.Baja); if (!piezas.TryGetValue(s, out bool e) || e != piezas[p]) break; u = s; hechas.Add(s); }
                trazos.Add(new Trazo { X = p.X, Fila = p.Fila, HastaX = u.FinX, HastaFila = u.FinFila, Electrificado = piezas[p] });
            }
            return Json.Escribir(new Fichero { Id = Id, Nombre = Nombre, VelocidadMaxKmh = VelocidadMaxKmh, Terreno = Limites, Salida = Salida, Maniobras = Maniobras, Trazos = trazos, Vias = vias, Desvios = desvios });
        }

        Trazado Copia()
        {
            var t = new Trazado { Id = Id, Nombre = Nombre, VelocidadMaxKmh = VelocidadMaxKmh, Limites = Limites, Salida = Salida, Maniobras = Maniobras, vias = vias.ToList(), desvios = desvios.ToList() };
            foreach (var p in piezas) t.piezas.Add(p.Key, p.Value);
            return t;
        }

        // ---- cambios. Ninguno toca este trazado: devuelven otro, o la razón por la que no se puede

        public sealed class Cambio
        {
            /// <summary>Las piezas de las que se trata, también si no se puede. Sirven para enseñarlo antes de hacerlo.</summary>
            public List<Pieza> Piezas = new List<Pieza>();
            public Trazado Resultado;
            public string Error;
        }

        /// <summary>
        /// Vía nueva de un punto a otro. Para cambiar de fila va primero en diagonal y luego recta o, si así no encaja,
        /// al revés. Si no hay sitio para la diagonal, se alarga.
        /// </summary>
        public Cambio Tender(int x0, int fila0, int x1, int fila1, bool electrificada)
        {
            Cambio primero = null;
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
                var t = Copia(); foreach (var p in c.Piezas) t.piezas.Remove(p);
                // Si se quita justo el punto que llevaba el nombre, lo hereda el trozo que queda más cerca.
                var antes = Cadenas(Uniones(), true);
                t.vias = vias.Select(n =>
                {
                    if (t.Tiene(new Pieza(n.X, n.Fila, 0))) return n;
                    var quedan = antes.First(l => l.Contains(new Pieza(n.X, n.Fila, 0))).Where(p => p.Baja == 0 && t.Tiene(p)).OrderBy(p => Math.Abs(p.X - n.X)).ToList();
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

        bool EnLinea(Pieza p) => (p.Fila == Salida.Fila && p.FinX > Salida.ProtegidaDesdeX && (p.Baja == 0 || p.X > Salida.ProtegidaDesdeX)) || (p.FinFila == Salida.Fila && p.FinX > Salida.ProtegidaDesdeX);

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

        internal sealed class Union { public readonly List<Pieza> Izquierda = new List<Pieza>(), Derecha = new List<Pieza>(); }

        internal Dictionary<(int x, int fila), Union> Uniones()
        {
            var r = new Dictionary<(int, int), Union>();
            Union En((int, int) p) => r.TryGetValue(p, out var u) ? u : r[p] = new Union();
            foreach (var p in piezas.Keys.OrderBy(p => p.X).ThenBy(p => p.Fila).ThenBy(p => p.Baja)) { En(p.Inicio).Derecha.Add(p); En(p.Fin).Izquierda.Add(p); }
            return r;
        }

        /// <summary>Por qué no se puede construir así, o null si está bien.</summary>
        public string Error()
        {
            foreach (var p in piezas.Keys)
                if (p.X < Limites.XMin || p.FinX > Limites.XMax || Math.Min(p.Fila, p.FinFila) < Limites.FilaMin || Math.Max(p.Fila, p.FinFila) > Limites.FilaMax) return "Se sale del terreno";
            var uniones = Uniones();
            foreach (var u in uniones.Values)
            {
                int i = u.Izquierda.Count, d = u.Derecha.Count;
                if (i + d <= 1) continue;
                if (i == 0 || d == 0) return DosFinales;
                if (i + d > 4 || Math.Max(i, d) > 2) return "En un punto no caben tantas vías";
                if (i == 2 && d == 2)
                {
                    if (!u.Izquierda.Select(p => p.Baja).OrderBy(b => b).SequenceEqual(u.Derecha.Select(p => p.Baja).OrderBy(b => b)) || Math.Abs(u.Derecha[0].Baja - u.Derecha[1].Baja) != 1) return "En un punto no caben tantas vías";
                    continue;
                }
                var (solo, otras) = i == 1 ? (u.Izquierda[0], u.Derecha) : (u.Derecha[0], u.Izquierda);
                if (otras.Any(p => Math.Abs(p.Baja - solo.Baja) > 1)) return "La curva es demasiado cerrada: deja un trozo recto en medio";
                if (otras.Count == 2 && otras.All(p => p.Baja != solo.Baja)) return "Un desvío solo puede abrirse hacia un lado";
            }
            foreach (var p in piezas.Keys.Where(p => p.Baja != 0))
            {
                int arriba = Math.Min(p.Fila, p.FinFila);
                foreach (var o in piezas.Keys)
                {
                    if (o.Baja != 0) { if (!o.Equals(p) && Math.Min(o.Fila, o.FinFila) == arriba && Math.Abs(o.X - p.X) < CeldasPorFila) return "Dos vías quedan demasiado juntas"; continue; }
                    foreach (var (x, fila) in new[] { p.Inicio, p.Fin })
                        if (o.Fila == fila && o.FinX > x - CeldasPorFila && o.X < x + CeldasPorFila)
                            for (int k = o.X >= x ? x : o.FinX; k < (o.X >= x ? o.X : x); k++) if (!Tiene(new Pieza(k, fila, 0))) return "Dos vías quedan demasiado juntas";
                }
            }
            foreach (var camino in Cadenas(uniones, false))         // que los desvíos y las curvas quepan uno detrás de otro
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
            return null;
        }

        // Metros que ocupa el desvío de ese punto en una de sus vías.
        static double Ocupa(Union u, Pieza p, bool alPrincipio)
        {
            if (u.Izquierda.Count + u.Derecha.Count == 4) return CruceM;
            if (u.Izquierda.Count + u.Derecha.Count != 3) return 0;
            return (alPrincipio ? u.Derecha : u.Izquierda).Count == 1 ? PuntaM : TalonM;
        }

        // Las piezas seguidas, de desvío a desvío. Un cruce no corta: cada vía sigue recta.
        List<List<Pieza>> Cadenas(Dictionary<(int x, int fila), Union> uniones, bool cortarPorHilo)
        {
            bool Sigue(Pieza p, out Pieza s)
            {
                var u = uniones[p.Fin]; s = default;
                if (u.Izquierda.Count == 1 && u.Derecha.Count == 1) s = u.Derecha[0];
                else if (u.Izquierda.Count == 2 && u.Derecha.Count == 2) s = u.Derecha.First(o => o.Baja == p.Baja);
                else return false;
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
            foreach (var n in vias) { var c = cadenas.FirstOrDefault(l => l.Contains(new Pieza(n.X, n.Fila, 0))); if (c != null && conNombre.Add(c)) quedan.Add(n); }
            foreach (var c in cadenas.Where(c => !conNombre.Contains(c) && c.Count(p => p.Baja == 0) >= CeldasConNumero))
            {
                int k = 1; while (quedan.Any(n => n.Id == "v" + k)) k++;
                var rectas = c.Where(p => p.Baja == 0).ToList(); var medio = rectas[rectas.Count / 2];
                quedan.Add(new NombreVia { Id = "v" + k, Nombre = "Vía " + k, X = medio.X, Fila = medio.Fila });
            }
            vias = quedan;
            var puntos = uniones.Where(u => u.Value.Izquierda.Count + u.Value.Derecha.Count == 3).Select(u => u.Key).ToList();
            desvios = desvios.Where(d => puntos.Contains((d.X, d.Fila))).ToList();
            foreach (var (x, fila) in puntos.Where(p => !desvios.Any(d => d.X == p.x && d.Fila == p.fila)).OrderBy(p => p.x).ThenBy(p => p.fila).ToList())
            {
                int k = 1; while (desvios.Any(d => d.Id == "d" + k)) k++;
                desvios.Add(new NombreDesvio { Id = "d" + k, X = x, Fila = fila });
            }
        }

        // ---- sacar los tramos y los desvíos

        /// <summary>Lo que usan las reglas. En todos los tramos, el extremo A es el de la izquierda.</summary>
        public DefinicionPatio Compilar()
        {
            var uniones = Uniones(); var d = new DefinicionPatio { Id = Id, Nombre = Nombre, VelocidadMaxKmh = VelocidadMaxKmh };
            var porInicio = new Dictionary<Pieza, Tramo>(); var porFin = new Dictionary<Pieza, Tramo>();
            foreach (var c in Cadenas(uniones, true))
            {
                var n = vias.FirstOrDefault(v => c.Contains(new Pieza(v.X, v.Fila, 0)));
                var t = new Tramo { Id = n?.Id ?? "t" + c[0], Nombre = n?.Nombre, LongitudM = c.Sum(p => p.LargoM), Electrificado = piezas[c[0]], Piezas = c };
                d.Tramos.Add(t); porInicio.Add(c[0], t); porFin.Add(c[c.Count - 1], t);
            }
            string A(Pieza p) => porInicio[p].Id + ".A"; string B(Pieza p) => porFin[p].Id + ".B";
            foreach (var par in uniones.OrderBy(u => u.Key.x).ThenBy(u => u.Key.fila))
            {
                var (x, fila) = par.Key; var iz = par.Value.Izquierda; var de = par.Value.Derecha; int total = iz.Count + de.Count;
                var n = new Nodo { Id = $"n{x}_{fila}", X = x, Fila = fila };
                if (total == 1)
                {
                    n.Tipo = x == Salida.X && fila == Salida.Fila ? TipoNodo.Salida : TipoNodo.Topera;
                    n.Tronco = iz.Count == 1 ? B(iz[0]) : A(de[0]);
                }
                else if (total == 2)
                {
                    if (piezas[iz[0]] == piezas[de[0]]) continue;       // la misma vía
                    n.Tipo = TipoNodo.Union; n.Tronco = B(iz[0]); n.Recta = A(de[0]);
                }
                else if (total == 3)
                {
                    n.Id = desvios.First(v => v.X == x && v.Fila == fila).Id; n.Tipo = TipoNodo.Desvio;
                    bool abreDerecha = de.Count == 2; var solo = abreDerecha ? iz[0] : de[0]; var otras = abreDerecha ? de : iz;
                    var recta = otras.First(p => p.Baja == solo.Baja); var desviada = otras.First(p => p.Baja != solo.Baja);
                    n.Tronco = abreDerecha ? B(solo) : A(solo); n.Recta = abreDerecha ? A(recta) : B(recta); n.Desviada = abreDerecha ? A(desviada) : B(desviada);
                }
                else
                {
                    foreach (var p in iz) { var s = de.First(o => o.Baja == p.Baja); if (piezas[p] != piezas[s]) d.Nodos.Add(new Nodo { Id = $"n{x}_{fila}_{p.Baja}", X = x, Fila = fila, Tipo = TipoNodo.Union, Tronco = B(p), Recta = A(s) }); }
                    continue;
                }
                d.Nodos.Add(n);
            }
            return d;
        }
    }
}
