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

        internal Marcha(Vehiculo locomotora) { Locomotora = locomotora; }

        internal bool Reserva(Tramo t) => Despues.Contains(t) || Camino.Any(p => p.Tramo == t);
        internal bool Reserva(Nodo n) => Camino.Take(Camino.Count - 1).Any(p => p.NodoFinal == n);
        internal IEnumerable<Tramo> Reservados => Camino.Select(p => p.Tramo).Concat(Despues);
        internal void SoltarCamino() { Camino.Clear(); Despues.Clear(); }
        internal void Parar() { VelocidadMs = 0; Regulador = 0; }
    }
}
