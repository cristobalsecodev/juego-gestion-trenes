using System;
using System.Collections.Generic;

namespace Trenes.Logica
{
    /// <summary>Una vía por la que pasa un recorrido, y lo que hace el tren en ella.</summary>
    public sealed class Parada
    {
        public Tramo Via { get; internal set; }
        public readonly AlLlegar Luego;
        /// <summary>Lo que se carga o se vacía; null si vale cualquier cosa.</summary>
        public readonly string Mercancia, Subtipo;
        public Parada(Tramo via, AlLlegar luego, string mercancia = null, string subtipo = null) { Via = via; Luego = luego; Mercancia = mercancia; Subtipo = subtipo; }
    }

    /// <summary>
    /// Viajes seguidos que un tren repite sin que haya que mandarlo cada vez: «carga en la mina, vacía en el puerto». Lo lleva el
    /// <see cref="Conductor"/>. Al pararlo no se pierde: se puede seguir por donde iba.
    /// </summary>
    public sealed class Recorrido
    {
        public Vehiculo Locomotora { get; internal set; }
        public IReadOnlyList<Parada> Paradas { get; internal set; }
        /// <summary>La parada a la que va, o en la que está trabajando.</summary>
        public int Indice { get; internal set; }
        public Parada Ahora => Paradas[Indice];
        public Parada Luego => Paradas[(Indice + 1) % Paradas.Count];
        /// <summary>Las veces que lo ha hecho entero, y lo que ha dejado en su sitio: lo vaciado y los vagones cargados que ha soltado.</summary>
        public int Vueltas { get; internal set; }
        public double LlevadoT { get; internal set; }
        public double VelocidadKmh { get; internal set; }
        /// <summary>Por qué se ha parado sin que nadie se lo diga, o null.</summary>
        public string Parado { get; internal set; }
    }
}
