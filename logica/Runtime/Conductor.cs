using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>
    /// Maneja regulador y freno para ir a la velocidad que pide el jugador. Con la ayuda puesta,
    /// frena a tiempo antes de lo que haya delante y llega despacio a los enganches.
    /// También lleva trenes solos a una vía, varios a la vez: <see cref="Enviar"/>.
    /// </summary>
    public sealed class Conductor
    {
        const double FrenadaMs2 = 0.35, LlegadaKmh = 3.5, MargenSitioM = 0.05;
        /// <summary>Un viaje nunca necesita tantos cambios de sentido, y un tren que puede arrancar no tarda tanto.</summary>
        const int EtapasMaximas = 20;
        const double AtascadoS = 6;
        /// <summary>Lo que se deja antes de una vía reservada, para no estorbar en el desvío. Y cada cuánto mira un tren que espera si ya puede salir.</summary>
        const double HorizonteM = 330, AntesDeReservadaM = 25, MirarS = 1;
        /// <summary>Las veces que un tren se aparta en un viaje, y lo que se queda quieto después, para que pase el otro.</summary>
        const int ApartesMaximos = 3; const double DejarPasarS = 3;
        /// <summary>1 a la derecha de la pantalla, -1 a la izquierda, 0 parar. No cuenta mientras ese tren va solo.</summary>
        public int Hacia;
        /// <summary>A la que va el tren que lleva el jugador, y a la que salen los que se mandan. Los que ya van solos tienen la suya.</summary>
        public double VelocidadKmh = 15;
        public bool Ayuda = true;
        /// <summary>Se ha parado solo en un cargadero o en el puente giratorio. Se borra al leerlo.</summary>
        public bool EnSitio;

        /// <summary>La que va por delante y tiene la vía reservada. El tren que lleva el jugador la espera, y sigue solo cuando ha pasado. Null si no espera.</summary>
        public Vehiculo Cede { get; private set; }

        Partida partida;
        /// <summary>El viaje del tren que se conduce, si va solo, o null.</summary>
        public Viaje Viaje => partida?.Patio.Conducida == null ? null : partida.Patio.Sola(partida.Patio.CorteDe(partida.Patio.Conducida))?.Viaje;
        /// <summary>Cómo han acabado los últimos viajes, y si alguno ha ido mal. Lo borra quien lo lee.</summary>
        public string Aviso;
        public bool AvisoMal;

        /// <summary>El sentido de marcha de la locomotora para ir a ese lado de la pantalla, tal como está puesta ahora.</summary>
        public static int SentidoDe(Patio p, int hacia) => Sentido(p.Conducida, p.CorteDe(p.Conducida).LadoDeLaCabeza(p.Conducida) == hacia);
        static int Sentido(Vehiculo locomotora, bool deCabeza) => deCabeza != locomotora.Girado ? 1 : -1;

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
            this.partida = partida; var p = partida.Patio; Cede = null;
            foreach (var x in p.Marchas.Where(x => x.Viaje != null).ToList()) { x.PararAlEnganchar = true; Seguir(partida, x, segundos); }
            if (p.Conducida == null || p.Sola(p.CorteDe(p.Conducida)) != null) return;
            var m = p.Actual; m.PararAlEnganchar = false;
            double objetivo = 0; if (Hacia == 0 && m.VelocidadMs == 0) elegidoHacia = 0;
            if (Hacia != 0)
            {
                int s = Elegido(p);
                if (m.Sentido == s || Patio.CambiarSentido(m, s)) objetivo = VelocidadKmh / 3.6;
                if (Ayuda && objetivo > 0)
                {
                    var (metros, motivo) = p.Visibilidad(m, 200);
                    if (motivo != Motivo.Ninguno) objetivo = Math.Min(objetivo, Acercandose(metros - 1, LlegadaKmh));
                    // Donde va a pasar un tren solo no se entra: se espera antes del desvío.
                    var (hasta, quien) = p.HastaLoReservado(m, HorizonteM);
                    if (hasta is double h) { if (HayQueFrenar(m, h - AntesDeReservadaM)) { objetivo = 0; Cede = quien.Locomotora; } else objetivo = Math.Min(objetivo, Acercandose(h - AntesDeReservadaM, 1)); }
                }
            }
            if (Ayuda && Hacia != 0 && objetivo > 0 && partida.HastaElSitio(60) is double sitio)
            {
                // Se para solo donde hay que cargar. Para seguir, se vuelve a pulsar.
                if (HayQueFrenar(m, sitio)) { Hacia = 0; objetivo = 0; EnSitio = true; }
                else objetivo = Math.Min(objetivo, Acercandose(sitio, 1));
            }
            Mandos(m, objetivo);
        }

        // La velocidad para llegar frenando con suavidad a algo que está a esos metros, sin bajar de una mínima.
        static double Acercandose(double metros, double minimaKmh) => Math.Max(minimaKmh / 3.6, Math.Sqrt(2 * FrenadaMs2 * Math.Max(0, metros)));
        static bool HayQueFrenar(Marcha m, double metros) => metros < MargenSitioM + m.VelocidadMs * m.VelocidadMs / (2 * Fisica.FrenadaMax * 0.85);
        static void Mandos(Marcha m, double objetivo)
        {
            double falta = objetivo - m.VelocidadMs;
            m.Regulador = objetivo > 0 && falta > 0 ? Math.Min(1, 0.05 + falta * 1.5) : 0;
            m.Freno = objetivo == 0 ? 0.85 : falta < -0.05 ? Math.Min(1, -falta * 1.5) : 0;
        }

        // ---- trenes que van solos

        /// <summary>
        /// Manda a una vía el tren de una locomotora. Pone las agujas, cambia de sentido donde haga falta y se para al fondo o antes de lo
        /// que haya. Si otro tren va a pasar por su camino, espera. El jugador sigue con la que llevaba. Devuelve por qué no puede, o null.
        /// Si lo único que se lo impide son vehículos parados en medio, con «esperar» se queda esperando a que se quiten.
        /// </summary>
        public string Enviar(Partida partida, Vehiculo locomotora, string via, AlLlegar luego, bool esperar = false)
        {
            this.partida = partida; var p = partida.Patio; PodriaEsperar = false;
            if (!locomotora.EsLocomotora || !p.Vehiculos.Contains(locomotora)) return "Esa locomotora no está en las vías";
            if (!p.Red.Tramos.TryGetValue(via, out var meta) || meta.Nombre == null) return "Esa vía no existe";
            var tren = p.CorteDe(locomotora); if (partida.Giro?.Tren == tren) return "Espera a que el puente acabe de girar";
            if (partida.Faenas.Any(f => tren.Vehiculos.Contains(f.Vagon))) return "Espera a que acabe la carga";
            var otra = p.Marchas.FirstOrDefault(x => x.Locomotora != locomotora && x.VelocidadMs > 0 && tren.Vehiculos.Contains(x.Locomotora)); if (otra != null) return $"Primero para la {p.NombreDe(otra.Locomotora)}, que lleva ese tren";
            var turno = Turnos.Pedir(p, locomotora, meta, luego == AlLlegar.Enganchar);
            if (turno.Error != null) { PodriaEsperar = ConTodoLibre(p, locomotora, meta, luego); if (!esperar || !PodriaEsperar) return turno.Error; turno.Espera = EnMedio; }
            if (turno.Etapa == null && turno.Espera == null && luego != AlLlegar.Soltar) return $"Ya está en «{meta.Nombre}»";
            var m = p.MarchaDe(locomotora); if (p.Sola(tren) is Marcha antes && antes != m) Dejar(antes);      // si ya iba a otro sitio, frena con su camino guardado y busca el nuevo
            m.Cortada = false; m.Viaje = new Viaje { Locomotora = locomotora, Via = meta, Luego = luego, VelocidadKmh = VelocidadKmh, Espera = turno.Espera }; if (p.Conducida == locomotora) Hacia = 0;
            return null;
        }

        /// <summary>Al último tren que no se ha podido mandar solo se lo impide lo que hay parado en medio: podría esperar a que se quite.</summary>
        public bool PodriaEsperar { get; private set; }
        const string EnMedio = "Espera a que quites lo que hay en medio";
        static bool ConTodoLibre(Patio p, Vehiculo locomotora, Tramo meta, AlLlegar luego) { var tren = p.CorteDe(locomotora); return Planificador.Buscar(p, locomotora, meta, luego == AlLlegar.Enganchar, p.Cortes.Where(c => c != tren).ToList()).etapa != null; }

        /// <summary>
        /// Pasa a otra locomotora. Si iba sola, sigue sola, y la que se deja también. Falso si el jugador está moviendo su tren: primero hay que pararlo.
        /// </summary>
        public bool Llevar(Partida partida, Vehiculo locomotora)
        {
            this.partida = partida; var p = partida.Patio; if (p.Conducida == locomotora) return true;
            if (!p.Conducir(locomotora)) return false; Hacia = 0; return true;
        }

        /// <summary>El tren que se conduce deja de ir solo: frena y se queda donde esté, o donde lo lleve el jugador.</summary>
        public void Cancelar() { Hacia = 0; if (partida?.Patio.Conducida is Vehiculo l) Cancelar(l); }
        /// <summary>Lo mismo con cualquiera de los que van solos.</summary>
        public void Cancelar(Vehiculo locomotora)
        {
            var p = partida?.Patio; var m = p?.Sola(p.CorteDe(locomotora)); if (m == null) return;
            if (m == p.Actual || m.VelocidadMs == 0) Dejar(m); else m.Viaje.parando = true;
        }

        static void Dejar(Marcha m) { m.Viaje = null; m.Cortada = false; m.SoltarCamino(); }
        void Avisar(string aviso, bool mal) { Aviso = Aviso == null ? aviso : Aviso + ". " + aviso; AvisoMal |= mal; }
        void Acabar(Marcha m, string aviso, bool mal = false) { if (Aviso == null) AvisoMal = false; Dejar(m); Avisar(aviso, mal); }

        void Seguir(Partida partida, Marcha m, double segundos)
        {
            var p = partida.Patio; var v = m.Viaje; string quien = p.NombreDe(v.Locomotora);
            if (v.parando) { Mandos(m, 0); if (m.VelocidadMs == 0) Dejar(m); return; }
            if (m.Cortada) { Acabar(m, $"La {quien} se ha parado: otro tren se le ha enganchado", true); return; }
            if (!p.Red.Tramos.TryGetValue(v.Via.Id, out var meta) || meta != v.Via)
            {
                if (Aviso == null) AvisoMal = false; Avisar($"La {quien} se para: la vía a la que iba ya no está", true); v.parando = true; return;
            }
            var tren = p.CorteDe(v.Locomotora);
            if (v.etapa == null)
            {
                if (m.VelocidadMs > 0) { Mandos(m, 0); return; }
                Mandos(m, 0); if ((v.mirarS -= segundos) > 0) return;
                v.mirarS = MirarS;
                if (partida.Giro?.Tren == tren || partida.Faenas.Any(f => tren.Vehiculos.Contains(f.Vagon))) { Esperar(m, "Espera a que acabe " + (partida.Giro?.Tren == tren ? "de girar el puente" : "la carga")); return; }
                var turno = Turnos.Pedir(p, v.Locomotora, v.aparte ?? v.Via, v.aparte == null && v.Luego == AlLlegar.Enganchar, v.aparte == null && v.apartes < ApartesMaximos);
                if (v.aparte != null && (turno.Etapa == null || turno.Etapa.NoCabe)) { v.aparte = null; return; }        // ya está apartado, o ya no hace falta
                if (turno.Espera != null) { Esperar(m, turno.Espera, turno.AQuien, turno.Quiere); return; }
                if (turno.Aparte != null) { v.aparte = turno.Aparte; v.apartes++; }
                // Si ya había salido y ahora hay algo en medio, espera a que lo quiten.
                if (turno.Error != null && (v.etapas > 0 || v.Espera != null) && ConTodoLibre(p, v.Locomotora, v.Via, v.Luego)) { Esperar(m, EnMedio); return; }
                if (turno.Error == null && ++v.etapas > EtapasMaximas) turno.Error = $"No encuentra cómo llegar a «{v.Via.Nombre}»";
                if (turno.Error != null) { Acabar(m, turno.Error, true); return; }
                v.Espera = null; v.aQuien.Clear(); var etapa = turno.Etapa; if (etapa == null) { Llegar(partida, m, tren); return; }
                m.SoltarCamino(); if (etapa.Agujas.Any(a => !p.PonerAguja(a.desvio, a.aDesviada, m))) { Esperar(m, "Espera a que quede libre una aguja"); return; }
                m.Camino.AddRange(etapa.Camino); m.Despues.UnionWith(etapa.Despues);
                Patio.CambiarSentido(m, Sentido(v.Locomotora, etapa.DeCabeza)); v.etapa = etapa; v.Hacia = tren.LadoDeLaCabeza(v.Locomotora) * (etapa.DeCabeza ? 1 : -1); v.desdeM = m.RecorridoM; v.vehiculos = tren.Vehiculos.Count; v.paradoS = 0; v.frenando = false;
                // Una eléctrica se queda donde acaba el hilo, aunque los vagones que empuja sigan más allá.
                if (p.Visibilidad(m, etapa.MetrosM) is var (metros, motivo) && motivo == Motivo.SinCatenaria)
                {
                    if (!etapa.Ultima) { Acabar(m, $"La {quien} es eléctrica y se queda sin catenaria por el camino", true); return; }
                    etapa.MetrosM = Math.Min(etapa.MetrosM, metros - 0.3);
                }
            }
            // Lo que deja atrás queda libre para otros.
            while (m.Camino.Count > 1 && !tren.Camino.Any(x => x.Tramo == m.Camino[0].Tramo)) m.Camino.RemoveAt(0);
            double falta = v.etapa.MetrosM - (m.RecorridoM - v.desdeM), minima = 1, fin = falta; bool enganchado = tren.Vehiculos.Count > v.vehiculos;
            // Si en la vía de destino hay un cargadero que le sirve, se para en él.
            if (v.etapa.Ultima && v.aparte == null && v.Luego != AlLlegar.Enganchar && partida.HastaElSitio(m, 60, v.Via) is double sitio) falta = Math.Min(falta, sitio);
            if (v.etapa.Ultima && v.aparte == null && v.Luego == AlLlegar.Enganchar) { minima = LlegadaKmh; falta -= 1.5; }
            // El camino es suyo, pero el jugador puede meter algo sin querer, o cambiar una aguja. Se para antes y busca otra vez.
            if (!v.frenando && !enganchado && m.VelocidadMs > 0 && p.Visibilidad(m, Math.Min(HorizonteM, fin)) is var (libre, que) && (que == Motivo.Vehiculos || que == Motivo.AgujaEnContra) && libre < fin - 3)
            {
                if (HayQueFrenar(m, libre - 5)) { v.etapa = null; v.mirarS = 0; Mandos(m, 0); return; }
                falta = Math.Min(falta, libre - 5);
            }
            v.frenando |= enganchado || v.etapa.MetrosM < MargenSitioM || (minima == 1 && HayQueFrenar(m, falta));
            if (v.frenando)
            {
                Mandos(m, 0); if (m.VelocidadMs > 0) return;
                if (v.etapa.Ultima && v.aparte == null) { Llegar(partida, m, tren); return; }
                v.mirarS = v.etapa.Ultima ? DejarPasarS : 0; if (v.etapa.Ultima) { v.aparte = null; m.SoltarCamino(); } v.etapa = null;
                return;
            }
            Mandos(m, Math.Min(v.VelocidadKmh / 3.6, Acercandose(falta, minima)));
            v.paradoS = m.VelocidadMs > 0 ? 0 : v.paradoS + segundos;
            if (v.paradoS > 1) m.Regulador = 1;                 // con mucho peso, el regulador a medias no basta para arrancar
            if (v.paradoS > AtascadoS) { m.Regulador = 0; Acabar(m, $"La {quien} no puede seguir: pesa demasiado lo que lleva o algo le corta el paso", true); }
        }

        // Mientras espera no se guarda nada para él: solo ocupa el sitio donde está.
        static void Esperar(Marcha m, string aQue, List<Vehiculo> aQuien = null, HashSet<Tramo> quiere = null) { m.Viaje.quiere = quiere ?? new HashSet<Tramo>(); m.SoltarCamino(); m.Viaje.Espera = aQue; m.Viaje.aQuien = aQuien ?? new List<Vehiculo>(); m.Viaje.Hacia = 0; }

        void Llegar(Partida partida, Marcha m, Corte tren)
        {
            var v = m.Viaje; var p = partida.Patio; string quien = p.NombreDe(v.Locomotora), donde = $"«{v.Via.Nombre}»";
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
            Acabar(m, aviso, !dentro);
        }
    }
}
