using System;
using Trenes.Logica;

namespace Trenes.Prototipo
{
    /// <summary>
    /// Maneja regulador y freno para ir a la velocidad que pide el jugador. Con la ayuda puesta,
    /// frena a tiempo antes de lo que haya delante y llega despacio a los enganches.
    /// </summary>
    sealed class Conductor
    {
        const double FrenadaMs2 = 0.35, LlegadaKmh = 3.5, MargenSitioM = 0.05;
        /// <summary>1 a la derecha de la pantalla, -1 a la izquierda, 0 parar.</summary>
        public int Hacia;
        public double VelocidadKmh = 15;
        public bool Ayuda = true;
        /// <summary>Se ha parado solo en un cargadero o en el puente giratorio. Se borra al leerlo.</summary>
        public bool EnSitio;

        /// <summary>Las vías del patio van de A, a la izquierda, a B, a la derecha.</summary>
        public static int SentidoDe(Patio p, int hacia)
        {
            var c = p.CorteDe(p.Conducida);
            bool cabezaDerecha = c.Punto(c.InicioDe(p.Conducida) + p.Conducida.LongitudM / 2).paso.Directo;
            return cabezaDerecha != p.Conducida.Girado ? hacia : -hacia;
        }

        public void Mandar(Partida partida)
        {
            var p = partida.Patio; if (p.Conducida == null) return;
            double objetivo = 0;
            if (Hacia != 0)
            {
                int s = SentidoDe(p, Hacia);
                if (p.Sentido == s || p.CambiarSentido(s)) objetivo = VelocidadKmh / 3.6;
                if (Ayuda && objetivo > 0)
                {
                    var (metros, motivo) = p.Visibilidad(200);
                    if (motivo != Motivo.Ninguno) objetivo = Math.Min(objetivo, Math.Max(LlegadaKmh / 3.6, Math.Sqrt(2 * FrenadaMs2 * Math.Max(0, metros - 1))));
                }
            }
            if (Ayuda && Hacia != 0 && objetivo > 0 && partida.HastaElSitio(60) is double sitio)
            {
                // Se para solo donde hay que cargar. Para seguir, se vuelve a pulsar.
                if (sitio < MargenSitioM + p.VelocidadMs * p.VelocidadMs / (2 * Fisica.FrenadaMax * 0.85)) { Hacia = 0; objetivo = 0; EnSitio = true; }
                else objetivo = Math.Min(objetivo, Math.Max(1 / 3.6, Math.Sqrt(2 * FrenadaMs2 * sitio)));
            }
            double falta = objetivo - p.VelocidadMs;
            p.Regulador = objetivo > 0 && falta > 0 ? Math.Min(1, 0.05 + falta * 1.5) : 0;
            p.Freno = objetivo == 0 ? 0.85 : falta < -0.05 ? Math.Min(1, -falta * 1.5) : 0;
        }
    }
}
