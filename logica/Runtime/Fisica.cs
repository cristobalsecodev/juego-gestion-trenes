using System;

namespace Trenes.Logica
{
    /// <summary>Cuentas de tracción sencillas: bastan para que un tren pesado se note pesado.</summary>
    public static class Fisica
    {
        public const double G = 9.81;
        /// <summary>Resistencia al arrancar y al rodar despacio, en newtons por tonelada.</summary>
        public const double ResistenciaArranqueNt = 50, ResistenciaRodarNt = 20;
        /// <summary>Parte de la potencia que llega a las ruedas.</summary>
        public const double Rendimiento = 0.85;
        /// <summary>Frenada máxima, en m/s².</summary>
        public const double FrenadaMax = 0.6;
        /// <summary>Lo que frena, en m/s², un tren que se encuentra de pronto con que ahí no se puede ir tan deprisa.</summary>
        public const double FrenadaDeApuro = 1.2;
        /// <summary>Lo menos que tiene que correr un tren en la rampa más dura de su línea.</summary>
        public const double VelocidadMinRampaKmh = 20;

        /// <summary>Con arena agarra más: tira más despacio, pero no tiene más potencia.</summary>
        public static double EsfuerzoN(FichaLocomotora l, double velocidadMs, bool conArena = false) =>
            Math.Min(l.EsfuerzoN * (conArena ? Depositos.ConArena : 1), velocidadMs > 0.01 ? l.PotenciaKw * 1000 * Rendimiento / velocidadMs : double.MaxValue);

        /// <summary>Masa máxima de los vagones que la locomotora sube por una rampa, en milésimas: arranca y no baja de 20 km/h.</summary>
        public static double MasaMaxRemolcadaT(FichaLocomotora l, double rampaMilesimas)
        {
            double pesoNt = G * rampaMilesimas;
            double arranque = l.EsfuerzoN / (ResistenciaArranqueNt + pesoNt);
            double enMarcha = EsfuerzoN(l, VelocidadMinRampaKmh / 3.6) / (ResistenciaRodarNt + pesoNt);
            return Math.Max(0, Math.Min(arranque, enMarcha) - l.MasaT);
        }
    }

    /// <summary>Azar repetible: su estado se puede guardar con la partida.</summary>
    public sealed class Azar
    {
        public ulong Estado;
        public Azar(ulong semilla) { Estado = semilla; }

        ulong Siguiente()   // SplitMix64
        {
            ulong z = Estado += 0x9E3779B97F4A7C15UL;
            z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9UL;
            z = (z ^ (z >> 27)) * 0x94D049BB133111EBUL;
            return z ^ (z >> 31);
        }

        /// <summary>Entero entre los dos, ambos incluidos.</summary>
        public int Entre(int min, int max) => min + (int)(Siguiente() % (ulong)(max - min + 1));
        public T Elegir<T>(System.Collections.Generic.IList<T> lista) => lista[Entre(0, lista.Count - 1)];
        public void Barajar<T>(System.Collections.Generic.IList<T> lista)
        {
            for (int i = lista.Count - 1; i > 0; i--) { int j = Entre(0, i); (lista[i], lista[j]) = (lista[j], lista[i]); }
        }
    }
}
