using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>Una esquina del mapa.</summary>
    public readonly struct Esquina : IEquatable<Esquina>
    {
        public readonly bool Derecha, Abajo;
        public Esquina(bool derecha, bool abajo) { Derecha = derecha; Abajo = abajo; }
        public static readonly Esquina[] Todas = { new Esquina(false, false), new Esquina(true, false), new Esquina(false, true), new Esquina(true, true) };
        /// <summary>De qué esquina a cuál se puede ir, en un orden que depende de la semilla.</summary>
        internal static List<(Esquina llegada, Esquina salida)> Parejas(ulong semilla) { var r = Todas.SelectMany(a => Todas.Where(b => !b.Equals(a)).Select(b => (a, b))).ToList(); new Azar(semilla ^ 0xA0761D6478BD642Ful).Barajar(r); return r; }
        public bool Equals(Esquina o) => Derecha == o.Derecha && Abajo == o.Abajo;
        public override bool Equals(object o) => o is Esquina e && Equals(e);
        public override int GetHashCode() => (Derecha ? 1 : 0) + (Abajo ? 2 : 0);
        public override string ToString() => (Abajo ? "abajo" : "arriba") + (Derecha ? " a la derecha" : " a la izquierda");
    }

    // Las dos vías por las que un mapa se une con el resto del mundo: una de llegada y otra de salida. Cada una se mete en un túnel en una esquina, y
    // sigue bajo tierra lo que mide un tren. Así, los trenes que esperan están ya puestos ahí dentro cuando salen a la luz, y los que se van desaparecen dentro.
    public sealed partial class Trazado
    {
        /// <summary>Las celdas de línea que siguen bajo tierra más allá del borde. Cabe el tren más largo que se puede pedir: ver <see cref="GeneradorPedidos.LargoMaxM"/>.</summary>
        internal const int CeldasDeTunel = 58;
        internal static int LargoDeTunelM => (int)Math.Ceiling(CeldasDeTunel * CeldaM);
        /// <summary>Las celdas de dentro del mapa, junto a la boca, que no se pueden tocar, y las filas que hay de la boca a la esquina.</summary>
        internal const int CeldasDeBoca = 4, FilasDeEsquina = 26;
        /// <summary>Lo que queda de vía hasta su final cuando ya no se ve nada. La boca está un poco más allá del borde.</summary>
        internal const double BajoTierraM = CeldasDeTunel * CeldaM - 15;
        // Las vías rectas que tiene la playa a cada lado para maniobrar. Las líneas salen de su final con un desvío, y detrás queda un trozo con su topera.
        const int CeldasDeMango = 18, EntreLineas = 4;
        // La vía larga, donde cabe entero el tren más largo: lo que hay de una de sus agujas a la otra, y a cuántas filas va de la vía 1. Por el lado del que no
        // sale ninguna línea, detrás de su aguja queda sitio para que dos locomotoras den la vuelta.
        const int CeldasDeLarga = 70, FilasALaLarga = 2, CeldasDeVuelta = 6;

        /// <summary>Los dos sitios por los que se entra y se sale del mapa o, en las partidas de antes de que hubiera túneles, el único que hay.</summary>
        internal IEnumerable<PuntoSalida> Bordes { get { yield return Salida; if (Llegada != null) yield return Llegada; } }
        /// <summary>Si ahí se acaba la vía porque lo que sigue ya no es del mapa.</summary>
        internal bool EsBorde(int x, int fila) => Bordes.Any(b => b.X == x && b.Fila == fila);

        /// <summary>
        /// El mismo trazado con una vía de llegada y otra de salida, cada una desde su esquina hasta el lado de la playa que le queda más cerca. La línea que
        /// tuviera a la derecha se queda en un mango. Null si por ahí no caben.
        /// </summary>
        public Trazado ConTuneles(Esquina llegada, Esquina salida)
        {
            if (llegada.Equals(salida)) throw new ArgumentException("Cada línea va a una esquina distinta"); if (Llegada != null) throw new InvalidOperationException("Ya tiene sus dos líneas");
            var t = Copia(); int f = Salida.Fila; var puntos = Uniones().Where(u => u.Key.fila == f && u.Value.Total > 2).Select(u => u.Key.x).ToList(); if (puntos.Count == 0) return null;
            t.VelocidadMaxKmh = Math.Max(VelocidadMaxKmh, EnMundoKmh);
            // A la derecha, lo que pasa del último desvío se rehace. A la izquierda, el mango se alarga.
            int ultimo = puntos.Max(), primero = piezas.Keys.Where(p => p.Recta && p.Fila == f).Min(p => p.X); foreach (var p in piezas.Keys.Where(p => p.Recta && p.Fila == f && p.X >= ultimo).ToList()) t.piezas.Remove(p);
            void Tramo(int de, int a) { for (int x = Math.Min(de, a); x < Math.Max(de, a); x++) t.piezas[new Pieza(x, f, 0)] = true; }
            var dos = new[] { (esquina: llegada, llega: true), (esquina: salida, llega: false) }; int derecha = ultimo + CeldasDeMango, izquierda = Math.Min(primero, derecha - CeldasDeLarga);
            Tramo(izquierda, primero); Tramo(ultimo, derecha); t.vias.RemoveAll(v => v.Curva == null && v.Fila == f && v.X >= ultimo); if (t.vias.All(v => v.Id != "mango2")) t.vias.Add(new NombreVia { Id = "mango2", Nombre = "Mango derecho", X = ultimo + CeldasDeMango / 2, Fila = f });
            t.PonerLarga(izquierda, derecha, f);
            foreach (bool d in new[] { false, true })
            {
                bool linea = dos.Any(x => x.esquina.Derecha == d); int de = d ? derecha : izquierda, s = d ? 1 : -1, n = linea ? EntreLineas : CeldasDeVuelta; Tramo(de, de + s * n); if (d) derecha += n; else izquierda -= n;
                if (!linea) t.vias.Add(new NombreVia { Id = "vuelta", Nombre = "Vía de vuelta", X = de + s * n / 2, Fila = f });
            }
            foreach (var (esquina, llega) in dos)
            {
                int s = esquina.Derecha ? 1 : -1, de = esquina.Derecha ? derecha : izquierda, borde = esquina.Derecha ? Limites.XMax : Limites.XMin, fila = esquina.Abajo ? Limites.FilaMax - FilasDeEsquina : Limites.FilaMin + FilasDeEsquina;
                var b = new PuntoSalida { X = borde + s * CeldasDeTunel, Fila = fila, ProtegidaDesdeX = borde - s * CeldasDeBoca }; if (llega) t.Llegada = b; else t.Salida = b;
                for (int x = Math.Min(b.X, b.ProtegidaDesdeX); x < Math.Max(b.X, b.ProtegidaDesdeX); x++) t.piezas[new Pieza(x, fila, 0)] = true;
                Tramo(de, de + s * EntreLineas); if (esquina.Derecha) derecha += EntreLineas; else izquierda -= EntreLineas;
                // La más corta que sale hacia ese lado y llega recta a la boca.
                var curva = new[] { -1, 1 }.SelectMany(baja => Curva.Formas.Select(forma => new Curva(de, f, s, baja, b.ProtegidaDesdeX, fila, s, 0, forma))).Where(c => c.Vale).OrderBy(c => c.LargoM).FirstOrDefault(); if (curva == null) return null;
                t.piezas[new Pieza(curva)] = true; string cual = llega ? "llegada" : "salida";
                t.vias.Add(new NombreVia { Id = "via_" + cual, Nombre = "Vía de " + cual, X = curva.X, Fila = curva.Fila, Curva = curva.Clave }); t.vias.Add(new NombreVia { Id = "tunel_" + cual, Nombre = "Túnel de " + cual, X = Math.Min(b.X, b.ProtegidaDesdeX) + CeldasDeTunel / 2, Fila = fila });
            }
            if (t.Error() != null) return null; t.Nombrar(); return t;
        }

        /// <summary>
        /// El mismo, con los dos túneles sin unir a la playa: quedan sus bocas, cada una con su trozo de vía, y los mangos con su topera. Así empieza una partida: la
        /// vía que va de unas a otros la hace el jugador.
        /// </summary>
        public Trazado SinUnir()
        {
            if (Llegada == null) return this; var suyas = Curvas.Where(p => Unida(Llegada, p) || Unida(Salida, p)).ToList(); if (suyas.Count == 0) return this;
            var t = Copia(); foreach (var p in suyas) { t.piezas.Remove(p); t.vias.RemoveAll(v => v.Curva == p.Curva.Clave); }
            // Lo que queda en la punta de cada mango no es una vía más de la playa: que no reciba número.
            foreach (var lado in suyas.Select(p => p.Curva).GroupBy(c => c.HastaX > c.X)) { var c = lado.OrderBy(q => lado.Key ? -q.X : q.X).First(); t.vias.Add(new NombreVia { Id = lado.Key ? "fondo2" : "fondo", Nombre = lado.Key ? "Fondo del mango derecho" : "Fondo del mango", X = lado.Key ? c.X : c.X - 1, Fila = c.Fila }); }
            t.Nombrar(); return t;
        }
        static bool Unida(PuntoSalida b, Pieza p) => p.Inicio.Equals((b.ProtegidaDesdeX, b.Fila)) || p.Fin.Equals((b.ProtegidaDesdeX, b.Fila));
        /// <summary>Si la vía de un túnel sigue más allá de lo suyo, hacia la playa.</summary>
        bool EstaUnido(PuntoSalida b) => piezas.Keys.Count(p => Unida(b, p)) > 1;
        public bool LlegadaUnida => Llegada != null && EstaUnido(Llegada);
        public bool SalidaUnida => Llegada == null || EstaUnido(Salida);

        // Paralela a la vía 1, por el otro lado que las demás. Los edificios que hubiera ahí se apartan lo justo.
        void PonerLarga(int de, int a, int fila)
        {
            var suyas = new List<Pieza>(); int baja = FilasALaLarga * CeldasPorFila; for (int i = 0; i < FilasALaLarga; i++) { suyas.Add(new Pieza(de + i * CeldasPorFila, fila - i, -1)); suyas.Add(new Pieza(a - baja + i * CeldasPorFila, fila - FilasALaLarga + i, 1)); }
            for (int x = de + baja; x < a - baja; x++) suyas.Add(new Pieza(x, fila - FilasALaLarga, 0)); foreach (var p in suyas) piezas[p] = true;
            vias.Add(new NombreVia { Id = "larga", Nombre = "Vía larga", X = (de + a) / 2, Fila = fila - FilasALaLarga });
            for (int i = 0; i < objetos.Count; i++)
                for (int k = 0; k < 2 * FilasALaLarga && objetos[i].Fila <= fila && ErrorDeObjeto(objetos[i]) != null; k++) { var o = objetos[i]; objetos[i] = new Objeto { Tipo = o.Tipo, X = o.X, Fila = o.Fila - 1, Girado = o.Girado }; }
        }

        /// <summary>Lo mismo en dos esquinas al azar. Si no cabe en ninguna, se queda como está.</summary>
        public Trazado ConTuneles(ulong semilla) => Esquina.Parejas(semilla).Select(e => ConTuneles(e.llegada, e.salida)).FirstOrDefault(t => t != null) ?? this;

        /// <summary>Con los túneles tan largos como los de ahora. Los de las primeras partidas que los tuvieron eran más cortos.</summary>
        internal Trazado ConTunelesLargos()
        {
            if (Llegada == null || Bordes.All(b => Math.Abs(b.X - Borde(b)) >= CeldasDeTunel)) return this; var t = Copia(); t.Relieve = null;
            PuntoSalida Largo(PuntoSalida b)
            {
                int hasta = Borde(b) + b.Hacia * CeldasDeTunel; bool hilo = piezas[new Pieza(Math.Min(b.X, b.X - b.Hacia), b.Fila, 0)]; for (int x = Math.Min(b.X, hasta); x < Math.Max(b.X, hasta); x++) t.piezas[new Pieza(x, b.Fila, 0)] = hilo;
                return new PuntoSalida { X = hasta, Fila = b.Fila, ProtegidaDesdeX = b.ProtegidaDesdeX };
            }
            t.Llegada = Largo(Llegada); t.Salida = Largo(Salida); return t;
        }
        int Borde(PuntoSalida b) => b.Hacia > 0 ? Limites.XMax : Limites.XMin;

        /// <summary>Una vía de línea, de la boca de su túnel a la playa, en metros del plano. Lo que sigue bajo tierra no.</summary>
        internal IEnumerable<IReadOnlyList<(double x, double y)>> PorDondeVanLasLineas() => Llegada == null ? Enumerable.Empty<IReadOnlyList<(double, double)>>() :
            Curvas.Where(p => Bordes.Any(b => p.Curva.HastaX == b.ProtegidaDesdeX && p.Curva.HastaFila == b.Fila)).Select(p => (IReadOnlyList<(double, double)>)p.Curva.Muestras.Select(m => (m.sitio.X, -m.sitio.Z)).ToList());

        /// <summary>Dónde se mete bajo tierra cada una.</summary>
        internal IEnumerable<Boca> Bocas() => Llegada == null ? Enumerable.Empty<Boca>() : Bordes.Select(b => { int x = b.Hacia > 0 ? Limites.XMax : Limites.XMin; return new Boca { X = (int)Math.Round(x * CeldaM), Y = (int)Math.Round(b.Fila * SeparacionM), Hacia = b.Hacia, LargoM = (int)Math.Ceiling(Math.Abs(b.X - x) * CeldaM) }; });

        // Lo que pasa del borde solo puede ser de una de las dos líneas.
        bool BajoElBorde(Pieza p) => Llegada != null && p.Recta && Bordes.Any(b => p.Fila == b.Fila && (b.Hacia > 0 ? p.X >= Limites.XMax && p.FinX <= b.X : p.FinX <= Limites.XMin && p.X >= b.X));

        // Una curva puede acabar donde empieza la parte protegida, pero no tocarla más allá ni cruzarla. Una vía de otra dirección, tampoco.
        bool EnLinea(Pieza p) => Bordes.Any(b => EnLinea(p, b));
        bool EnLinea(Pieza p, PuntoSalida b)
        {
            int s = b.Hacia; double de = b.ProtegidaDesdeX * CeldaM, y = b.Fila * SeparacionM;
            if (p.Curva != null) return p.Curva.Muestras.Any(m => (m.sitio.X - de) * s > 0.1 && Math.Abs(m.sitio.Z + y) < EntreViasM);
            if (Malla.De(p.X) == 0) return (p.Fila == b.Fila && (p.X - b.ProtegidaDesdeX) * s > 0) || (p.FinFila == b.Fila && (p.FinX - b.ProtegidaDesdeX) * s > 0);
            double a = (s > 0 ? Math.Max(b.X, Limites.XMax) : Math.Min(b.X, Limites.XMin)) * CeldaM; return new Rectangulo(0, Math.Min(a, de), y, Math.Max(a, de), y).Distancia(p.Esquinas[0], p.Esquinas[1]) < EntreViasM;
        }
    }
}
