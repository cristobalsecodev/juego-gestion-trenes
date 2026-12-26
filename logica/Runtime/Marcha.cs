using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>
    /// Los mandos de una locomotora y cómo se mueve con ellos. La tiene la que conduce el jugador y cada una de las que van solas.
    /// La que va sola tiene además reservado el camino que le queda, para que nadie se le ponga delante.
    /// </summary>
    public sealed class Marcha
    {
        public readonly Vehiculo Locomotora;
        public double VelocidadMs { get; internal set; }
        /// <summary>1 hacia el extremo 1 de la locomotora, -1 hacia el 2. Solo cambia en parado.</summary>
        public int Sentido { get; internal set; } = 1;
        /// <summary>Todo lo que se ha movido, en metros y en cualquier sentido. Sirve para medir lo andado desde un momento.</summary>
        public double RecorridoM { get; internal set; }
        /// <summary>Los segundos que ha echado arena desde la última cuenta.</summary>
        internal double ArenaS;
        double regulador, freno;
        public double Regulador { get => regulador; set => regulador = Math.Max(0, Math.Min(1, value)); }
        public double Freno { get => freno; set => freno = Math.Max(0, Math.Min(1, value)); }

        /// <summary>Adónde va sola, o null.</summary>
        public Viaje Viaje { get; internal set; }
        /// <summary>Al tocar otros vehículos los engancha y se para, sin empujarlos hacia lo que tengan detrás.</summary>
        internal bool PararAlEnganchar;
        /// <summary>Iba sola y otro tren se le ha enganchado.</summary>
        internal bool Cortada;
        /// <summary>El camino de esta etapa, desde donde está su cola. Lo que deja atrás se va quitando.</summary>
        internal readonly List<Paso> Camino = new List<Paso>();
        /// <summary>Las vías que le harán falta después, cuando vuelva hacia el otro lado.</summary>
        internal readonly HashSet<Tramo> Despues = new HashSet<Tramo>();
        /// <summary>Los cruces de esta etapa, en el orden en que llega a ellos. No los reserva al salir, como las vías, sino al acercarse: si no, dos trenes de líneas distintas se esperarían de punta a punta.</summary>
        internal readonly List<Pasada> Cruces = new List<Pasada>();
        /// <summary>Los que le harán falta después para quitarse del cruce sobre el que acaba esta etapa.</summary>
        internal readonly HashSet<Cruce> CrucesDespues = new HashSet<Cruce>();

        internal Marcha(Vehiculo locomotora) { Locomotora = locomotora; }

        internal bool Reserva(Tramo t) => Despues.Contains(t) || Camino.Any(p => p.Tramo == t);
        internal bool Reserva(Nodo n) => Camino.Take(Camino.Count - 1).Any(p => p.NodoFinal == n);
        internal bool Reserva(Cruce x) => CrucesDespues.Contains(x) || PorPasar.Any(c => c.Suyo && c.Cruce == x);
        internal IEnumerable<Pasada> PorPasar => Cruces.Where(c => c.LibreM > RecorridoM);
        /// <summary>Las vías reservadas, y el cruce al que está llegando si se va a quedar encima. Los demás solo los cierra un momento, y no hay que contar con ellos para salir.</summary>
        internal IEnumerable<IReservable> Reservados => Camino.Select(p => (IReservable)p.Tramo).Concat(Despues).Concat(PorPasar.Where(c => c.Suyo && c.SeQueda).Select(c => c.Cruce));
        internal void SoltarCamino() { Camino.Clear(); Despues.Clear(); Cruces.Clear(); CrucesDespues.Clear(); }
        internal void Parar() { VelocidadMs = 0; Regulador = 0; }

        /// <summary>
        /// Los siguientes cruces que tiene que pedir, y hasta dónde puede llegar sin ellos. Van juntos los que no dejan sitio en medio para esperar con
        /// el tren entero: así, un tren que espera ante un cruce nunca está parado encima de otro. Null si no le queda ninguno.
        /// </summary>
        internal (List<Pasada> grupo, double esperaM)? SiguienteCruce()
        {
            var quedan = PorPasar.ToList(); int i = quedan.FindIndex(c => !c.Suyo); if (i < 0) return null;
            double antes = quedan.Take(i).Select(c => c.LibreM).DefaultIfEmpty(double.MinValue).Max(), libre = quedan[i].LibreM, entra = quedan[i].EntraM; var grupo = new List<Pasada> { quedan[i] };
            for (int j = i + 1; j < quedan.Count && quedan[j].EntraM - Pasada.SitioM < libre; j++) { grupo.Add(quedan[j]); libre = Math.Max(libre, quedan[j].LibreM); }
            return (grupo, Math.Min(entra - 1, Math.Max(entra - Pasada.AntesM, antes + 0.5)));
        }
    }

    /// <summary>Un cruce por el que va a pasar un tren que va solo.</summary>
    internal sealed class Pasada
    {
        /// <summary>A qué distancia se espera, si se puede, y lo que tiene que haber entre dos cruces, además del tren, para esperar entre ellos.</summary>
        public const double AntesM = 10, SitioM = 2;
        public Cruce Cruce;
        /// <summary>Lo que habrá recorrido la locomotora cuando el tren llegue a él y cuando lo deje libre.</summary>
        public double EntraM, LibreM;
        /// <summary>Ya lo tiene reservado; y se va a quedar encima al acabar.</summary>
        public bool Suyo, SeQueda;
    }
}
