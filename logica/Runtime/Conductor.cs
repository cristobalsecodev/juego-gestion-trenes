using System;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>
    /// Maneja regulador y freno para ir a la velocidad que pide el jugador. Con la ayuda puesta,
    /// frena a tiempo antes de lo que haya delante y llega despacio a los enganches.
    /// También lleva un tren solo a una vía: <see cref="Enviar"/>.
    /// </summary>
    public sealed class Conductor
    {
        const double FrenadaMs2 = 0.35, LlegadaKmh = 3.5, MargenSitioM = 0.05;
        /// <summary>Un viaje nunca necesita tantos cambios de sentido, y un tren que puede arrancar no tarda tanto.</summary>
        const int EtapasMaximas = 20;
        const double AtascadoS = 6;
        /// <summary>1 a la derecha de la pantalla, -1 a la izquierda, 0 parar. No cuenta mientras un tren va solo.</summary>
        public int Hacia;
        public double VelocidadKmh = 15;
        public bool Ayuda = true;
        /// <summary>Se ha parado solo en un cargadero o en el puente giratorio. Se borra al leerlo.</summary>
        public bool EnSitio;

        /// <summary>El tren que va solo, o null.</summary>
        public Viaje Viaje { get; private set; }
        /// <summary>Cómo ha acabado el último viaje, y si ha ido mal. Lo borra quien lo lee.</summary>
        public string Aviso;
        public bool AvisoMal;

        /// <summary>El sentido de marcha de la locomotora para ir a ese lado de la pantalla, tal como está puesta ahora.</summary>
        public static int SentidoDe(Patio p, int hacia) => Sentido(p, p.CorteDe(p.Conducida).LadoDeLaCabeza(p.Conducida) == hacia);
        static int Sentido(Patio p, bool deCabeza) => deCabeza != p.Conducida.Girado ? 1 : -1;

        // En una curva se puede acabar yendo a la izquierda habiendo salido a la derecha. El sentido se elige al pulsar y ya no
        // cambia hasta que el tren se para o se pulsa el otro.
        Vehiculo elegidaPara; int elegidoHacia, elegido;
        int Elegido(Patio p)
        {
            if (elegidoHacia != Hacia || elegidaPara != p.Conducida) { elegidoHacia = Hacia; elegidaPara = p.Conducida; elegido = SentidoDe(p, Hacia); }
            return elegido;
        }

        /// <summary>Hay que llamarlo antes de cada trozo de tiempo, que no debe pasar de 0,05 segundos.</summary>
        public void Mandar(Partida partida, double segundos = 0.05)
        {
            var p = partida.Patio; if (p.Conducida == null) return;
            p.PararAlEnganchar = Viaje != null;
            if (Viaje != null) { Seguir(partida, segundos); return; }
            double objetivo = 0; if (Hacia == 0 && p.VelocidadMs == 0) elegidoHacia = 0;
            if (Hacia != 0)
            {
                int s = Elegido(p);
                if (p.Sentido == s || p.CambiarSentido(s)) objetivo = VelocidadKmh / 3.6;
                if (Ayuda && objetivo > 0)
                {
                    var (metros, motivo) = p.Visibilidad(200);
                    if (motivo != Motivo.Ninguno) objetivo = Math.Min(objetivo, Acercandose(metros - 1, LlegadaKmh));
                }
            }
            if (Ayuda && Hacia != 0 && objetivo > 0 && partida.HastaElSitio(60) is double sitio)
            {
                // Se para solo donde hay que cargar. Para seguir, se vuelve a pulsar.
                if (HayQueFrenar(p, sitio)) { Hacia = 0; objetivo = 0; EnSitio = true; }
                else objetivo = Math.Min(objetivo, Acercandose(sitio, 1));
            }
            Mandos(p, objetivo);
        }

        // La velocidad para llegar frenando con suavidad a algo que está a esos metros, sin bajar de una mínima.
        static double Acercandose(double metros, double minimaKmh) => Math.Max(minimaKmh / 3.6, Math.Sqrt(2 * FrenadaMs2 * Math.Max(0, metros)));
        static bool HayQueFrenar(Patio p, double metros) => metros < MargenSitioM + p.VelocidadMs * p.VelocidadMs / (2 * Fisica.FrenadaMax * 0.85);
        static void Mandos(Patio p, double objetivo)
        {
            double falta = objetivo - p.VelocidadMs;
            p.Regulador = objetivo > 0 && falta > 0 ? Math.Min(1, 0.05 + falta * 1.5) : 0;
            p.Freno = objetivo == 0 ? 0.85 : falta < -0.05 ? Math.Min(1, -falta * 1.5) : 0;
        }

        // ---- trenes que van solos

        /// <summary>
        /// Manda a una vía el tren de una locomotora, que pasa a ser la que se conduce. Pone las agujas, cambia de sentido donde haga
        /// falta y se para al fondo o antes de lo que haya. Devuelve por qué no puede, o null.
        /// </summary>
        public string Enviar(Partida partida, Vehiculo locomotora, string via, AlLlegar luego)
        {
            var p = partida.Patio; if (p.VelocidadMs > 0) return "Primero para el tren que se mueve";
            if (partida.Giro != null) return "Espera a que el puente acabe de girar";
            if (!locomotora.EsLocomotora || !p.Vehiculos.Contains(locomotora)) return "Esa locomotora no está en las vías";
            if (!p.Red.Tramos.TryGetValue(via, out var meta) || meta.Nombre == null) return "Esa vía no existe";
            if (partida.Faenas.Any(f => p.CorteDe(locomotora).Vehiculos.Contains(f.Vagon))) return "Espera a que acabe la carga";
            var (etapa, error) = Planificador.Buscar(p, locomotora, meta, luego == AlLlegar.Enganchar); if (error != null) return error;
            if (etapa == null && luego != AlLlegar.Soltar) return $"Ya está en «{meta.Nombre}»";
            Hacia = 0; p.Conducir(locomotora); Viaje = new Viaje { Locomotora = locomotora, Via = meta, Luego = luego };
            return null;
        }

        /// <summary>El tren que va solo frena y se queda donde esté.</summary>
        public void Cancelar() { Viaje = null; Hacia = 0; }

        void Acabar(string aviso, bool mal = false) { Viaje = null; Aviso = aviso; AvisoMal = mal; }

        void Seguir(Partida partida, double segundos)
        {
            var p = partida.Patio; var v = Viaje; string quien = v.Locomotora.Locomotora.Nombre;
            if (p.Conducida != v.Locomotora || !p.Red.Tramos.TryGetValue(v.Via.Id, out var meta) || meta != v.Via) { Viaje = null; return; }
            var tren = p.CorteDe(v.Locomotora);
            if (v.etapa == null)
            {
                if (p.VelocidadMs > 0) { Mandos(p, 0); return; }
                var (etapa, error) = Planificador.Buscar(p, v.Locomotora, v.Via, v.Luego == AlLlegar.Enganchar);
                if (error == null && ++v.etapas > EtapasMaximas) error = $"No encuentra cómo llegar a «{v.Via.Nombre}»";
                if (error != null) { Acabar(error, true); return; }
                if (etapa == null) { Llegar(partida, tren); return; }
                if (etapa.Agujas.Any(a => !p.PonerAguja(a.desvio, a.aDesviada))) { Acabar("Una de las agujas tiene un vehículo encima", true); return; }
                p.CambiarSentido(Sentido(p, etapa.DeCabeza)); v.etapa = etapa; v.Hacia = tren.LadoDeLaCabeza(v.Locomotora) * (etapa.DeCabeza ? 1 : -1); v.desdeM = p.RecorridoM; v.vehiculos = tren.Vehiculos.Count; v.paradoS = 0; v.frenando = false;
                // Una eléctrica se queda donde acaba el hilo, aunque los vagones que empuja sigan más allá.
                if (p.Visibilidad(etapa.MetrosM) is var (metros, motivo) && motivo == Motivo.SinCatenaria)
                {
                    if (!etapa.Ultima) { Acabar($"La {quien} es eléctrica y se queda sin catenaria por el camino", true); return; }
                    etapa.MetrosM = Math.Min(etapa.MetrosM, metros - 0.3);
                }
            }
            double falta = v.etapa.MetrosM - (p.RecorridoM - v.desdeM), minima = 1; bool enganchado = tren.Vehiculos.Count > v.vehiculos;
            // Si en la vía de destino hay un cargadero que le sirve, se para en él.
            if (v.etapa.Ultima && v.Luego != AlLlegar.Enganchar && partida.HastaElSitio(60, v.Via) is double sitio) falta = Math.Min(falta, sitio);
            if (v.etapa.Ultima && v.Luego == AlLlegar.Enganchar) { minima = LlegadaKmh; falta -= 1.5; }
            v.frenando |= enganchado || v.etapa.MetrosM < MargenSitioM || (minima == 1 && HayQueFrenar(p, falta));
            if (v.frenando)
            {
                Mandos(p, 0); if (p.VelocidadMs > 0) return;
                if (v.etapa.Ultima) Llegar(partida, tren); else v.etapa = null;
                return;
            }
            Mandos(p, Math.Min(VelocidadKmh / 3.6, Acercandose(falta, minima)));
            v.paradoS = p.VelocidadMs > 0 ? 0 : v.paradoS + segundos;
            if (v.paradoS > 1) p.Regulador = 1;                 // con mucho peso, el regulador a medias no basta para arrancar
            if (v.paradoS > AtascadoS) { p.Regulador = 0; Acabar($"La {quien} no puede seguir: pesa demasiado lo que lleva o algo le corta el paso", true); }
        }

        void Llegar(Partida partida, Corte tren)
        {
            var v = Viaje; var p = partida.Patio; string quien = v.Locomotora.Locomotora.Nombre, donde = $"«{v.Via.Nombre}»";
            bool entero = tren.Ocupacion().All(o => o.tramo == v.Via), dentro = tren.Ocupacion().Any(o => o.tramo == v.Via);
            string aviso = v.Luego == AlLlegar.Enganchar ? $"La {quien} ha enganchado en {donde}" : $"La {quien} está en {donde}";
            if (v.Luego == AlLlegar.Soltar)
            {
                int i = tren.Vehiculos.ToList().IndexOf(v.Locomotora); var otros = new[] { i - 1, i + 1 }.Where(k => k >= 0 && k < tren.Vehiculos.Count).Select(k => tren.Vehiculos[k]).Where(o => !o.EsLocomotora).ToList();
                foreach (var o in otros) p.Desenganchar(v.Locomotora, o);
                if (otros.Count > 0) aviso = $"La {quien} ha soltado sus vagones en {donde}";
            }
            if (!dentro) aviso = $"La {quien} se ha quedado antes de {donde}: no hay sitio";
            else if (!entero && v.Luego != AlLlegar.Enganchar) aviso += ", pero el tren no cabe entero";
            Acabar(aviso, !dentro);
        }
    }
}
