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
        /// <summary>Con lo que se frena, en m/s². Yendo a más de 60 km/h, algo más fuerte: si no, una recta no daría para correr.</summary>
        const double FrenadaMs2 = 0.35, FrenadaRapidaMs2 = 0.5, RapidoMs = 60 / 3.6;
        const double LlegadaKmh = 3.5, MargenSitioM = 0.05;
        /// <summary>Un viaje nunca necesita tantos cambios de sentido, y un tren que puede arrancar no tarda tanto.</summary>
        const int EtapasMaximas = 20;
        const double AtascadoS = 6;
        /// <summary>Lo que se mira por delante como poco: más deprisa, más lejos. Lo que se deja antes de una vía reservada, para no estorbar en el desvío. Y cada cuánto mira un tren que espera si ya puede salir.</summary>
        const double HorizonteM = 330, AntesDeReservadaM = 42, MirarS = 1;
        /// <summary>Las veces que un tren se aparta en un viaje, y lo que se queda quieto después, para que pase el otro.</summary>
        const int ApartesMaximos = 3; const double DejarPasarS = 3;
        /// <summary>Lo que para un recorrido en una vía en la que no tiene nada que hacer, y lo centrado que hay que dejar un vagón para cargarlo.</summary>
        const double PausaS = 10, BienPuestoM = 0.6;
        /// <summary>1 a la derecha de la pantalla, -1 a la izquierda, 0 parar. No cuenta mientras ese tren va solo.</summary>
        public int Hacia;
        /// <summary>A la que va el tren que lleva el jugador, y a la que salen los que se mandan. Los que ya van solos tienen la suya.</summary>
        public double VelocidadKmh = 15;
        public bool Ayuda = true;
        /// <summary>Se ha parado solo en un cargadero o en el puente giratorio. Se borra al leerlo.</summary>
        public bool EnSitio;

        /// <summary>La que va por delante y tiene la vía reservada. El tren que lleva el jugador la espera, y sigue solo cuando ha pasado. Null si no espera.</summary>
        public Vehiculo Cede { get; private set; }
        /// <summary>El tren que lleva el jugador está parado ante un cruce porque hay algo encima. Sigue solo cuando se quite.</summary>
        public bool AnteCruce { get; private set; }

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

        /// <summary>El jugador ha metido él mismo su tren en el túnel de salida, y no puede irse así: lo que le falta. Se borra al leerlo. Null si no ha pasado.</summary>
        public List<string> Faltas;

        // Si en este paso ya ha buscado camino algún tren.
        bool yaHaBuscado;
        /// <summary>Hay que llamarlo antes de cada trozo de tiempo, que no debe pasar de 0,05 segundos.</summary>
        public void Mandar(Partida partida, double segundos = 0.05)
        {
            this.partida = partida; var p = partida.Patio; Cede = null; AnteCruce = false; yaHaBuscado = false;
            foreach (var x in p.Marchas.Where(x => x.Viaje != null).ToList()) { x.PararAlEnganchar = true; Seguir(partida, x, segundos); }
            if (p.Conducida == null || p.Sola(p.CorteDe(p.Conducida)) != null) return;
            var m = p.Actual; m.PararAlEnganchar = false;
            double objetivo = 0; if (Hacia == 0 && m.VelocidadMs == 0) elegidoHacia = 0;
            if (Hacia != 0)
            {
                int s = Elegido(p);
                if (m.Sentido == s || Patio.CambiarSentido(m, s)) objetivo = Pedida(p, m, VelocidadKmh);
                if (Ayuda && objetivo > 0)
                {
                    var (metros, motivo) = p.Visibilidad(m, Vista(m, 200));
                    if (motivo == Motivo.Cruce) { if (HayQueFrenar(m, metros - 2)) { objetivo = 0; AnteCruce = true; } else objetivo = Math.Min(objetivo, Acercandose(metros - 2, 1)); }
                    else if (motivo != Motivo.Ninguno) objetivo = Math.Min(objetivo, Acercandose(metros - 1, LlegadaKmh));
                    // Donde va a pasar un tren solo no se entra: se espera antes del desvío.
                    var (hasta, quien) = p.HastaLoReservado(m, Vista(m, HorizonteM));
                    if (hasta is double h) { if (HayQueFrenar(m, h - AntesDeReservadaM)) { objetivo = 0; Cede = quien.Locomotora; } else if (objetivo > 0) objetivo = Math.Min(objetivo, Acercandose(h - AntesDeReservadaM, 1)); }
                }
            }
            if (Ayuda && Hacia != 0 && objetivo > 0 && partida.HastaElSitio(Vista(m, 60)) is double sitio)
            {
                // Se para solo donde hay que cargar. Para seguir, se vuelve a pulsar.
                if (HayQueFrenar(m, sitio)) { Hacia = 0; objetivo = 0; EnSitio = true; }
                else objetivo = Math.Min(objetivo, Acercandose(sitio, 1));
            }
            if (Hacia != 0 && partida.AsomaAlTunel(m) is double falta) { SaleAMano(partida, m, falta); return; }
            Mandos(m, objetivo);
        }

        // El tren que lleva el jugador llega a la boca del túnel de salida: se revisa y, si está bien, sigue él solo sin pararse.
        void SaleAMano(Partida partida, Marcha m, double falta)
        {
            var tren = partida.Patio.CorteDe(m.Locomotora); Hacia = 0; var faltas = partida.DarSalida(m.Locomotora, false, true); if (faltas.Count > 0) { Faltas = faltas; Mandos(m, 0); return; }
            if (Planificador.Mover(partida.Patio, m.Locomotora, partida.HaciaFuera(tren) ? falta : -falta) is Etapa e) Arrancar(partida, m, tren, e);
        }

        // La velocidad para llegar frenando con suavidad a algo que está a esos metros, sin bajar de una mínima.
        static double Acercandose(double metros, double minimaKmh) => Math.Max(minimaKmh / 3.6, metros <= ParaPararM(RapidoMs) ? Math.Sqrt(2 * FrenadaMs2 * Math.Max(0, metros)) : Math.Sqrt(RapidoMs * RapidoMs + 2 * FrenadaRapidaMs2 * (metros - ParaPararM(RapidoMs))));
        // Los metros que hacen falta para llegar así a cero.
        static double ParaPararM(double v) => v <= RapidoMs ? v * v / (2 * FrenadaMs2) : ParaPararM(RapidoMs) + (v * v - RapidoMs * RapidoMs) / (2 * FrenadaRapidaMs2);
        // Hasta dónde hay que mirar para poder parar así. Con holgura, para no perder de vista algo al ir frenando.
        static double Vista(Marcha m, double comoPocoM) => Math.Max(comoPocoM, 10 + 1.3 * ParaPararM(m.VelocidadMs));
        // La velocidad que se le ha pedido, o la que le dejan las vías que tiene delante.
        static double Pedida(Patio p, Marcha m, double kmh) { if (m.Locomotora.Agotada) kmh = Math.Min(kmh, Depositos.AgotadaKmh); return Math.Min(kmh / 3.6, p.Tope(m, FrenadaRapidaMs2, kmh / 3.6)); }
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
        public string Enviar(Partida partida, Vehiculo locomotora, string via, AlLlegar luego, bool esperar = false, string mercancia = null, string subtipo = null)
        {
            this.partida = partida; var p = partida.Patio; PodriaEsperar = false;
            string no = NoPuede(partida, locomotora); if (no != null) return no;
            if (!p.Red.Tramos.TryGetValue(via, out var meta) || meta.Nombre == null) return "Esa vía no existe"; if (luego == AlLlegar.Viajeros) return "Para llevar viajeros hay que decir a qué estación"; if (partida.EsTunel(meta)) return SoloParaIrse(partida, meta);
            return Salir(partida, new Viaje { Locomotora = locomotora, Via = meta, Luego = luego, Mercancia = mercancia, Subtipo = subtipo, VelocidadKmh = VelocidadKmh }, esperar);
        }

        /// <summary>Manda un tren de viajeros a una estación: para en el andén, y baja y sube la gente. Lo demás es igual. Con «ySale», cuando ha subido se le da la salida.</summary>
        public string Enviar(Partida partida, Vehiculo locomotora, Estacion estacion, bool esperar = false, bool ySale = false)
        {
            this.partida = partida; PodriaEsperar = false; string no = NoPuede(partida, locomotora) ?? SinEstacion(partida, partida.Patio.CorteDe(locomotora), estacion); if (no != null) return no;
            return Salir(partida, new Viaje { Locomotora = locomotora, Via = estacion.Via, Luego = AlLlegar.Viajeros, Estacion = estacion.Id, nombreEstacion = estacion.Nombre, VelocidadKmh = VelocidadKmh, YSale = ySale }, esperar);
        }
        /// <summary>
        /// Da entrada a un tren que espera y lo manda derecho a una vía, sin que se pare antes en la de llegada. Qué hace al llegar y todo lo demás es como en
        /// <see cref="Enviar(Partida, Vehiculo, string, AlLlegar, bool, string, string)"/>. Si no puede, el tren sigue esperando fuera, y devuelve por qué.
        /// </summary>
        public string DarEntrada(Partida partida, int numero, string via, AlLlegar luego = AlLlegar.Parar, bool esperar = false, string mercancia = null, string subtipo = null) =>
            Entrar(partida, numero, l => Enviar(partida, l, via, luego, esperar, mercancia, subtipo));
        /// <summary>Lo mismo, a una estación.</summary>
        public string DarEntrada(Partida partida, int numero, Estacion estacion, bool esperar = false, bool ySale = false) => Entrar(partida, numero, l => Enviar(partida, l, estacion, esperar, ySale));
        string Entrar(Partida partida, int numero, Func<Vehiculo, string> mandar)
        {
            this.partida = partida; PodriaEsperar = false; string no = null, mal = partida.DarEntrada(numero, l => (no = mandar(l)) == null); return mal ?? no;
        }

        // Por qué un tren no puede llevar viajeros a una estación, o null. Sin tren, vale para cualquiera.
        static string SinEstacion(Partida partida, Corte tren, Estacion e) =>
            e == null || !partida.Estaciones.Contains(e) ? "Esa estación ya no está" : !e.Sirve ? Partida.PorQueNoSirve(e) : tren != null && tren.Vehiculos.All(v => v.Plazas == 0) ? "Ese tren no lleva viajeros" : null;
        // El planificador habla de vías; si se va a una estación, el jugador espera ver su nombre.
        static string ConSuNombre(Viaje v, string texto) => v.nombreEstacion == null ? texto : texto?.Replace($"«{v.Via.Nombre}»", $"«{v.nombreEstacion}»");

        string Salir(Partida partida, Viaje v, bool esperar)
        {
            var p = partida.Patio; var tren = p.CorteDe(v.Locomotora); var luego = v.Luego; var meta = v.Via; string no;
            if (v.EnCargadero)
            {
                no = SinCargadero(partida, tren, meta, luego); if (no != null) return no;
                if (luego == AlLlegar.Cargar && !tren.Vehiculos.Any(x => !x.EsLocomotora && x.Vacio)) return "Todos los vagones de ese tren van ya cargados";
                if (luego == AlLlegar.Vaciar && !partida.SeVaciaEn(meta).Any(q => tren.Vehiculos.Any(x => x.Mercancia == q))) return $"Lo que lleva ese tren no se vacía en «{meta.Nombre}»";
            }
            if (luego == AlLlegar.Repostar) { no = SinToma(partida, v.Locomotora, meta); if (no != null) return no; }
            var turno = Turnos.Pedir(p, v.Locomotora, meta, ModoDe(partida, v));
            if (turno.Error != null) { PodriaEsperar = ConTodoLibre(partida, v) != null; if (!esperar || !PodriaEsperar) return ConSuNombre(v, turno.Error); turno.Espera = EnMedio; }
            if (turno.Etapa == null && turno.Espera == null && luego != AlLlegar.Soltar && !v.ConTrabajo) return $"Ya está en «{meta.Nombre}»";
            if (turno.Etapa?.Encerrada == true && Tapa(partida, tren, v) && ConTodoLibre(partida, v)?.Encerrada != false) return Encerrada(p, v);
            v.Espera = turno.Espera; Salir(p, tren, v); return null;
        }

        static string SoloParaIrse(Partida partida, Tramo tunel) => tunel == partida.Linea ? "Por ese túnel solo se va uno: da la salida al tren" : "Por ese túnel solo se llega";
        // Por qué ahora no se puede mandar un tren a ningún sitio, o null.
        static string NoPuede(Partida partida, Vehiculo locomotora)
        {
            var p = partida.Patio; if (!locomotora.EsLocomotora || !p.Vehiculos.Contains(locomotora)) return "Esa locomotora no está en las vías";
            var tren = p.CorteDe(locomotora); if (p.SeVa(tren)) return "Ese tren ya se va"; if (partida.Giro?.Tren == tren) return "Espera a que el puente acabe de girar";
            if (partida.Ocupado(tren) is string no) return no;
            var otra = p.Marchas.FirstOrDefault(x => x.Locomotora != locomotora && x.VelocidadMs > 0 && tren.Vehiculos.Contains(x.Locomotora)); return otra == null ? null : $"Primero para la {p.NombreDe(otra.Locomotora)}, que lleva ese tren";
        }
        void Salir(Patio p, Corte tren, Viaje v)
        {
            var m = p.MarchaDe(v.Locomotora); if (p.Sola(tren) is Marcha antes && antes != m) Dejar(antes);      // si ya iba a otro sitio, frena con su camino guardado y busca el nuevo
            m.Cortada = false; m.Viaje = v; if (p.Conducida == v.Locomotora) Hacia = 0;
        }

        // Por qué no se puede cargar o vaciar en una vía. Sin tren, vale para cualquier vagón.
        static string SinCargadero(Partida partida, Corte tren, Tramo via, AlLlegar luego)
        {
            if (!partida.CargaderosEn(via).Any()) return $"En «{via.Nombre}» no hay ningún cargadero";
            bool cargar = luego == AlLlegar.Cargar; if (tren != null && tren.Vehiculos.All(v => v.EsLocomotora)) return "Ese tren no lleva vagones";
            if (cargar && !partida.SeCargaEn(via).Any()) return $"El cargadero de «{via.Nombre}» está fuera de su zona: ahí solo vacía";
            return tren == null || (cargar ? partida.SeCargaEn(via, tren).Any() : partida.SeVaciaEn(via, tren).Any()) ? null : $"Los vagones de ese tren no se pueden {(cargar ? "cargar" : "vaciar")} en «{via.Nombre}»";
        }

        // Por qué una locomotora no puede repostar en una vía, o null.
        static string SinToma(Partida partida, Vehiculo l, Tramo via) =>
            !partida.TomasEn(via).Any() ? $"En «{via.Nombre}» no hay dónde repostar" : partida.SeReponeEn(via, l).Any() ? null : $"Lo que hay en «{via.Nombre}» no le sirve a la {partida.Patio.NombreDe(l)}: necesita {Depositos.Lista(Depositos.De(l.Locomotora))}";

        /// <summary>
        /// Manda a un tren repetir unas paradas, una detrás de otra, hasta que se le diga. Empieza por la primera. Si en alguna no puede
        /// seguir porque falta algo, espera; y si no tiene arreglo, se para y lo dice. Devuelve por qué no puede, o null.
        /// </summary>
        public string Repetir(Partida partida, Vehiculo locomotora, IReadOnlyList<Parada> paradas)
        {
            this.partida = partida; var p = partida.Patio; string no = NoPuede(partida, locomotora); if (no != null) return no;
            if (paradas.Any(x => !p.Red.Tramos.TryGetValue(x.Via.Id, out var t) || t != x.Via || t.Nombre == null && x.Estacion == null)) return "Alguna de esas vías ya no está";
            if (paradas.FirstOrDefault(x => partida.EsTunel(x.Via)) is Parada fuera) return SoloParaIrse(partida, fuera.Via);
            if (paradas.Select(x => (object)x.Estacion ?? x.Via).Distinct().Count() < 2) return "Un recorrido tiene que pasar por dos vías por lo menos";
            // Si por el camino cambia de vagones, no se sabe cuáles llevará.
            var tren = p.CorteDe(locomotora); bool cambia = paradas.Any(x => x.Luego == AlLlegar.Enganchar || x.Luego == AlLlegar.Soltar), engancha = paradas.Any(x => x.Luego == AlLlegar.Enganchar);
            var estaciones = paradas.Where(x => x.Luego == AlLlegar.Viajeros).Select(x => x.Estacion).Distinct().ToList();
            foreach (var x in estaciones) { no = SinEstacion(partida, engancha ? null : tren, partida.EstacionDe(x)); if (no != null) return no; }
            if (estaciones.Count == 1) return "Para llevar viajeros, el recorrido tiene que pasar por dos estaciones por lo menos";
            foreach (var x in paradas.Where(x => x.Luego == AlLlegar.Cargar || x.Luego == AlLlegar.Vaciar)) { no = SinCargadero(partida, engancha ? null : tren, x.Via, x.Luego); if (no != null) return no; }
            foreach (var x in paradas.Where(x => x.Luego == AlLlegar.Repostar)) { no = SinToma(partida, locomotora, x.Via); if (no != null) return no; }
            var carga = paradas.Where(x => x.Luego == AlLlegar.Cargar).SelectMany(x => partida.SeCargaEn(x.Via, engancha ? null : tren).Select(q => q.mercancia).Where(q => x.Mercancia == null || x.Mercancia == q)).ToList();
            if (carga.Count > 0 && !cambia && paradas.FirstOrDefault(x => x.Luego == AlLlegar.Vaciar && !partida.SeVaciaEn(x.Via).Any(carga.Contains)) is Parada mala) return $"En «{mala.Via.Nombre}» no se vacía {partida.Catalogo.NombreMercancia(carga[0])}: pon allí un cargadero de esa mercancía";
            if (paradas.Any(x => x.Luego == AlLlegar.Soltar) && !engancha) return "Si suelta los vagones, también tiene que enganchar otros en alguna parada";
            foreach (var x in paradas)
            {
                var (etapa, error) = Planificador.Buscar(p, locomotora, x.Via, Modo.SinEncerrarse, p.Cortes.Where(c => c != tren).ToList()); if (etapa == null && error != null) return x.Estacion == null ? error : error.Replace($"«{x.Via.Nombre}»", $"«{partida.EstacionDe(x.Estacion).Nombre}»");
                var v = new Viaje { Locomotora = locomotora, Via = x.Via, Luego = x.Luego }; if (!cambia && etapa?.Encerrada == true && v.EnCargadero && Tapa(partida, tren, v)) return Encerrada(p, v);
            }
            var r = new Recorrido { Locomotora = locomotora, Paradas = paradas.ToList(), VelocidadKmh = VelocidadKmh }; partida.Apuntar(r); Salir(p, tren, Viaje.De(r)); return null;
        }

        /// <summary>Un tren sigue con el recorrido que tenía, por la parada a la que iba. Devuelve por qué no puede, o null.</summary>
        public string Seguir(Partida partida, Recorrido r)
        {
            this.partida = partida; string no = NoPuede(partida, r.Locomotora); if (no != null) return no;
            r.Parado = null; Salir(partida.Patio, partida.Patio.CorteDe(r.Locomotora), Viaje.De(r)); return null;
        }

        /// <summary>Al último tren que no se ha podido mandar solo se lo impide lo que hay parado en medio: podría esperar a que se quite.</summary>
        public bool PodriaEsperar { get; private set; }
        const string EnMedio = "Espera a que quites lo que hay en medio";
        // Cómo iría si no hubiera nada más en las vías; null si ni así puede. Para enganchar, lo que hay en la vía de destino sí cuenta.
        static Etapa ConTodoLibre(Partida partida, Viaje v)
        {
            var p = partida.Patio; var tren = p.CorteDe(v.Locomotora);
            return Planificador.Buscar(p, v.Locomotora, v.Via, ModoDe(partida, v), p.Cortes.Where(c => c != tren && !(v.Luego == AlLlegar.Enganchar && c.Ocupacion().Any(o => o.tramo == v.Via))).ToList()).etapa;
        }
        // Un recorrido solo engancha vagones sueltos. Para soltarlos, o en una rampa, la locomotora tiene que quedar del lado por el que se sale.
        static Modo ModoDe(Partida partida, Viaje v) =>
            v.Luego == AlLlegar.Enganchar ? Modo.Enganchar | (v.Recorrido != null ? Modo.SoloVagones | PorDonde(partida, v) : 0)
            : v.SeVa ? Modo.DeFrente : EntraEmpujando(partida, v.Via, v.Luego) ? Modo.SinEncerrarse : Modo.Parar;
        static bool EntraEmpujando(Partida partida, Tramo via, AlLlegar luego) => luego == AlLlegar.Soltar || (luego == AlLlegar.Cargar || luego == AlLlegar.Vaciar) && partida.CargaderosEn(via).Any(o => partida.Trazado.Ficha(o).AlFinal);
        // Si llegar así no sirve de nada: con la locomotora por delante, a una rampa no llega ningún vagón, y los que se sueltan la dejan sin salida.
        static bool Tapa(Partida partida, Corte tren, Viaje v) =>
            v.EnCargadero ? partida.CargaderosEn(v.Via).All(o => partida.Trazado.Ficha(o).AlFinal) && (tren.Vehiculos[0].EsLocomotora || tren.Vehiculos[tren.Vehiculos.Count - 1].EsLocomotora) : v.Recorrido != null;
        static string Encerrada(Patio p, Viaje v)
        {
            string quien = p.NombreDe(v.Locomotora), via = $"«{v.Donde}»";
            return v.Luego == AlLlegar.Enganchar ? $"La {quien} no engancha en {via}: solo llega por un lado, y después se quedaría encerrada al soltar los vagones. Para que cambie de lado, que los suelte y los enganche antes en una vía con dos salidas"
                : v.EnCargadero ? $"La {quien} llegaría a {via} por delante de sus vagones, y taparía la rampa. Para que cambie de lado, que los suelte y los enganche antes en una vía con dos salidas"
                : $"La {quien} no suelta los vagones en {via}: se quedaría encerrada detrás de ellos. Para que cambie de lado, que los suelte y los enganche antes en una vía con dos salidas";
        }
        // Antes de enganchar, por qué lado hay que hacerlo para poder entrar empujando después donde haga falta. Se mira cómo iría con la locomotora a cada lado.
        static Modo PorDonde(Partida partida, Viaje v)
        {
            var p = partida.Patio; var r = v.Recorrido; var tren = p.CorteDe(v.Locomotora); if (tren.Vehiculos.Any(x => !x.EsLocomotora)) return Modo.Parar;
            var luego = Enumerable.Range(1, r.Paradas.Count - 1).Select(i => r.Paradas[(r.Indice + i) % r.Paradas.Count]).TakeWhile(x => x.Luego != AlLlegar.Enganchar).FirstOrDefault(x => EntraEmpujando(partida, x.Via, x.Luego)); if (luego == null) return Modo.Parar;
            var vagones = p.Cortes.FirstOrDefault(c => c != tren && c.Vehiculos.All(x => !x.EsLocomotora) && c.Ocupacion().Any(o => o.tramo == v.Via)); if (vagones == null) return Modo.Parar;
            double sobra = v.Via.LongitudM - tren.LongitudM - vagones.LongitudM; if (sobra < 0) return Modo.Parar;
            bool Vale(IEnumerable<Vehiculo> asi) => Planificador.Buscar(p, v.Locomotora, luego.Via, Modo.SinEncerrarse, p.Cortes.ToList(), null, new Corte(asi, new[] { new Paso(v.Via, true) }, sobra / 2)).etapa is Etapa e && !e.Encerrada;
            bool a = Vale(tren.Vehiculos.Concat(vagones.Vehiculos)), b = Vale(vagones.Vehiculos.Concat(tren.Vehiculos)); return a == b ? Modo.Parar : a ? Modo.DesdeA : Modo.DesdeB;
        }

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
            var p = partida?.Patio; var m = p?.Sola(p.CorteDe(locomotora)); if (m == null || m.Viaje.SeVa) return;
            if (m == p.Actual || m.VelocidadMs == 0) Dejar(m); else m.Viaje.parando = true;
        }

        static void Dejar(Marcha m) { m.Viaje = null; m.Cortada = false; m.SoltarCamino(); }
        void Avisar(string aviso, bool mal) { Aviso = Aviso == null ? aviso : Aviso + ". " + aviso; AvisoMal |= mal; }
        void Acabar(Marcha m, string aviso, bool mal = false)
        {
            if (m.Viaje.Recorrido is Recorrido r) { if (!mal) { Siguiente(m, r); return; } r.Parado = aviso; }
            if (Aviso == null) AvisoMal = false; var v = m.Viaje; Dejar(m); Avisar(aviso, mal);
            if (mal || !v.YSale) return; var faltas = partida.DarSalida(v.Locomotora); if (faltas.Count == 0) Avisar("Ahora se va por el túnel de salida", false); else Avisar("No se va todavía: " + faltas[0].Substring(0, 1).ToLowerInvariant() + faltas[0].Substring(1), true);
        }
        void Siguiente(Marcha m, Recorrido r)
        {
            var antes = m.Viaje; r.VelocidadKmh = antes.VelocidadKmh;
            // A repostar solo va si le hace falta.
            for (int i = 0; i < r.Paradas.Count; i++) { if (++r.Indice >= r.Paradas.Count) { r.Indice = 0; r.Vueltas++; } if (r.Ahora.Luego != AlLlegar.Repostar || partida.LeConviene(r.Locomotora, r.Ahora.Via)) break; }
            Dejar(m); m.Viaje = Viaje.De(r); if (antes.Luego == AlLlegar.Parar) m.Viaje.mirarS = PausaS;
        }

        void Seguir(Partida partida, Marcha m, double segundos)
        {
            var p = partida.Patio; var v = m.Viaje; string quien = p.NombreDe(v.Locomotora);
            if (v.parando) { Mandos(m, 0); if (m.VelocidadMs == 0) Dejar(m); return; }
            if (v.Luego == AlLlegar.Viajeros)
            {
                // Al hacer obras puede cambiar la vía que pasa por la estación, y su nombre.
                var e = partida.EstacionDe(v.Estacion); v.nombreEstacion = e?.Nombre ?? v.nombreEstacion ?? "la estación";
                if (e?.Sirve != true) { if (Aviso == null) AvisoMal = false; string no = $"La {quien} se para: " + (e == null ? "la estación a la que iba ya no está" : Partida.PorQueNoSirve(e).ToLowerInvariant()[0] + Partida.PorQueNoSirve(e).Substring(1)); Avisar(no, true); if (v.Recorrido != null) v.Recorrido.Parado = no; v.parando = true; return; }
                if (v.Via != e.Via) { v.Via = e.Via; v.etapa = null; v.mirarS = 0; m.SoltarCamino(); }
            }
            if (m.Cortada) { Acabar(m, $"La {quien} se ha parado: otro tren se le ha enganchado", true); return; }
            if (!p.Red.Tramos.TryGetValue(v.Via.Id, out var meta) || meta != v.Via)
            {
                if (Aviso == null) AvisoMal = false; string no = $"La {quien} se para: la vía a la que iba ya no está"; Avisar(no, true); if (v.Recorrido != null) v.Recorrido.Parado = no; v.parando = true; return;
            }
            var tren = p.CorteDe(v.Locomotora);
            if (v.etapa == null)
            {
                if (m.VelocidadMs > 0) { Mandos(m, 0); return; }
                Mandos(m, 0); if ((v.mirarS -= segundos) > 0) return;
                // Buscar camino es lo más caro de todo. Si esperan varios, uno en cada paso: todos en el mismo se notaría como un tirón. Y ninguno repite
                // hasta que han tenido tiempo los demás, para que los últimos no se queden sin buscar.
                if (yaHaBuscado && v.Espera != null) return;
                yaHaBuscado = true;
                v.mirarS = Math.Max(MirarS, p.Viajes.Count() * segundos);
                if (partida.Giro?.Tren == tren || partida.Faenas.Any(f => tren.Vehiculos.Contains(f.Vagon))) { if (v.Trabajando) v.Espera = null; else Esperar(m, partida.Ocupado(tren) ?? "Espera a que acabe de girar el puente"); return; }
                if (v.Trabajando) { Trabajar(partida, m, tren); return; }
                if (v.Recorrido != null && v.Luego == AlLlegar.Enganchar && v.aparte == null && !p.Cortes.Any(c => c != tren && c.Vehiculos.All(x => !x.EsLocomotora) && c.Ocupacion().Any(o => o.tramo == v.Via))) { Aguardar(m, $"Espera a que haya vagones en «{v.Via.Nombre}»"); return; }
                var turno = Turnos.Pedir(p, v.Locomotora, v.aparte ?? v.Via, v.aparte == null ? ModoDe(partida, v) : Modo.Parar, v.aparte == null && v.apartes < ApartesMaximos);
                if (v.aparte != null && (turno.Etapa == null || turno.Etapa.NoCabe)) { v.aparte = null; return; }        // ya está apartado, o ya no hace falta
                if (turno.Espera != null) { Esperar(m, turno.Espera, turno.AQuien, turno.Quiere); return; }
                if (turno.Aparte != null) { v.aparte = turno.Aparte; v.apartes++; }
                // Si ya había salido y ahora hay algo en medio, espera a que lo quiten.
                if (turno.Error != null && (v.etapas > 0 || v.Espera != null) && ConTodoLibre(partida, v) != null) { Aguardar(m, EnMedio); return; }
                // Un recorrido no deja los vagones de cualquier manera: espera a que haya sitio y a poder salir después.
                if (v.Recorrido != null && v.aparte == null && turno.Etapa is Etapa e && (e.NoCabe && !v.ConTrabajo || e.Encerrada && Tapa(partida, tren, v)))
                {
                    var mejor = ConTodoLibre(partida, v); if (mejor != null && (e.NoCabe && !mejor.NoCabe || e.Encerrada && !mejor.Encerrada)) { Aguardar(m, e.NoCabe ? $"Espera a que haya sitio en «{v.Donde}»" : EnMedio); return; }
                    if (e.Encerrada) { Acabar(m, Encerrada(p, v), true); return; }
                }
                if (v.SeVa && turno.Error != null) { Aguardar(m, "Espera a que haya vía libre hasta el túnel de salida"); return; }
                // Ya está entero en la vía del túnel: solo le queda seguir hasta el fondo.
                if (v.SeVa && turno.Etapa == null) { turno.Etapa = partida.HastaElFondo(tren) is double fondo ? Planificador.Mover(p, v.Locomotora, fondo) : null; if (turno.Etapa == null) { Esperar(m, "Espera a que quede libre el túnel de salida"); return; } }
                if (v.SeVa) v.etapas = 1;
                if (turno.Error == null && ++v.etapas > EtapasMaximas) turno.Error = $"No encuentra cómo llegar a «{v.Donde}»";
                if (turno.Error != null) { Acabar(m, ConSuNombre(v, turno.Error), true); return; }
                if (turno.Etapa == null) { v.Espera = null; v.aQuien.Clear(); Llegar(partida, m, tren); return; }
                if (!Arrancar(partida, m, tren, turno.Etapa)) { v.etapas--; return; }
            }
            // Lo que deja atrás queda libre para otros.
            while (m.Camino.Count > 1 && !tren.Camino.Any(x => x.Tramo == m.Camino[0].Tramo)) m.Camino.RemoveAt(0);
            double falta = v.etapa.MetrosM - (m.RecorridoM - v.desdeM), minima = 1, fin = falta; bool enganchado = tren.Vehiculos.Count > v.vehiculos;
            // El que se va no frena al final: sigue hasta que desaparece dentro del túnel.
            if (v.SeVa && v.etapa.Ultima) falta = fin = falta + 1e4;
            // Si en la vía de destino hay un cargadero que le sirve, se para en él.
            else if (v.etapa.Ultima && v.aparte == null && !v.Trabajando && (v.ConTrabajo ? partida.HastaElTrabajo(m, Vista(m, 60), v) : v.Luego != AlLlegar.Enganchar && v.Recorrido == null ? partida.HastaElSitio(m, Vista(m, 60), v.Via) : null) is double sitio) falta = Math.Min(falta, sitio);
            if (v.etapa.Ultima && v.aparte == null && v.Luego == AlLlegar.Enganchar) { minima = LlegadaKmh; falta -= 1.5; }
            // El camino es suyo, pero el jugador puede meter algo sin querer, o cambiar una aguja. Se para antes y busca otra vez.
            if (!v.frenando && !enganchado && m.VelocidadMs > 0 && p.Visibilidad(m, Math.Min(Vista(m, HorizonteM), fin)) is var (libre, que) && (que == Motivo.Vehiculos || que == Motivo.AgujaEnContra || que == Motivo.Cruce && m.PorPasar.Any(q => q.Suyo && Math.Abs(q.EntraM - m.RecorridoM - libre) < 0.5)) && libre < fin - 3)
            {
                if (HayQueFrenar(m, libre - 5)) { v.etapa = null; v.mirarS = 0; Mandos(m, 0); return; }
                falta = Math.Min(falta, libre - 5);
            }
            if (!v.frenando && !enganchado && Cruzar(p, m, v) is double cruce)
            {
                if (v.etapa == null || HayQueFrenar(m, cruce)) { Mandos(m, 0); v.paradoS = 0; return; }
                if (cruce < falta) { v.Espera = null; Mandos(m, Math.Min(Pedida(p, m, v.VelocidadKmh), Acercandose(cruce, 1))); return; }
            }
            v.Espera = null;
            v.frenando |= enganchado || v.etapa.MetrosM < MargenSitioM || (minima == 1 && HayQueFrenar(m, falta));
            if (v.frenando)
            {
                Mandos(m, 0); if (m.VelocidadMs > 0) return;
                if (v.Trabajando) { v.etapa = null; v.mirarS = 0; m.SoltarCamino(); return; }
                if (v.etapa.Ultima && v.aparte == null) { Llegar(partida, m, tren); return; }
                v.mirarS = v.etapa.Ultima ? DejarPasarS : 0; if (v.etapa.Ultima) { v.aparte = null; m.SoltarCamino(); } v.etapa = null;
                return;
            }
            Mandos(m, Math.Min(Pedida(p, m, v.VelocidadKmh), Acercandose(falta, minima)));
            v.paradoS = m.VelocidadMs > 0 ? 0 : v.paradoS + segundos;
            if (v.paradoS > 1) m.Regulador = 1;                 // con mucho peso, el regulador a medias no basta para arrancar
            if (v.paradoS > AtascadoS) { m.Regulador = 0; Acabar(m, $"La {quien} no puede seguir: pesa demasiado lo que lleva o algo le corta el paso", true); }
        }

        // Pide los cruces a los que está llegando. Si alguno es de otro que va a pasar, devuelve hasta dónde puede acercarse para esperarlo. Si lo que hay encima no
        // se va a quitar solo, deja el viaje como está para buscar otro camino, o para esperar a lo que toque. Null si puede seguir.
        double? Cruzar(Patio p, Marcha m, Viaje v)
        {
            while (m.SiguienteCruce() is var (grupo, hasta))
            {
                double falta = hasta - m.RecorridoM; if (falta > 15 + 1.3 * ParaPararM(m.VelocidadMs)) return null;
                var (suyos, quien, dePaso) = p.PedirCruces(m, grupo, v.etapa.Ultima || grupo.All(q => q.LibreM <= v.desdeM + v.etapa.MetrosM) ? Enumerable.Empty<Cruce>() : v.etapa.CrucesDespues); if (suyos) continue;
                if (HayQueFrenar(m, falta)) { if (dePaso) { v.Espera = $"Espera en el cruce a que pase la {p.NombreDe(quien)}"; v.aQuien = new List<Vehiculo> { quien }; } else { v.etapa = null; v.mirarS = 0; } }
                return falta;
            }
            return null;
        }

        // Pone las agujas, reserva el camino y sale. Falso si alguna aguja no se puede mover ahora, o si no puede ir.
        bool Arrancar(Partida partida, Marcha m, Corte tren, Etapa etapa)
        {
            var p = partida.Patio; var v = m.Viaje; m.SoltarCamino(); m.Cruces.AddRange(etapa.Cruces.Select(x => new Pasada { Cruce = x.cruce, EntraM = m.RecorridoM + x.entra, LibreM = m.RecorridoM + x.libre, SeQueda = etapa.Ultima && x.libre > etapa.MetrosM }));
            // Si está encima de un cruce, no sale hasta tener también los que lleva pegados: se quedaría tapando ese mientras espera otro.
            if (m.SiguienteCruce() is var (grupo, _) && grupo[0].EntraM < m.RecorridoM && p.PedirCruces(m, grupo, etapa.Ultima || grupo.All(q => q.LibreM <= m.RecorridoM + etapa.MetrosM) ? Enumerable.Empty<Cruce>() : etapa.CrucesDespues) is var (suyos, quien, _) && !suyos)
            { Esperar(m, quien == null ? EnMedio : $"Espera a que pase la {p.NombreDe(quien)}", quien == null ? null : new List<Vehiculo> { quien }); return false; }
            if (etapa.Agujas.Any(a => !p.PonerAguja(a.desvio, a.aDesviada, m))) { Esperar(m, "Espera a que quede libre una aguja"); return false; }
            v.Espera = null; v.aQuien.Clear(); m.Camino.AddRange(etapa.Camino); m.Despues.UnionWith(etapa.Despues);
            Patio.CambiarSentido(m, Sentido(v.Locomotora, etapa.DeCabeza)); v.etapa = etapa; v.Hacia = tren.LadoDeLaCabeza(v.Locomotora) * (etapa.DeCabeza ? 1 : -1); v.desdeM = m.RecorridoM; v.vehiculos = tren.Vehiculos.Count; v.paradoS = 0; v.frenando = false;
            // Una eléctrica se queda donde acaba el hilo, aunque los vagones que empuja sigan más allá.
            var (metros, motivo) = p.Visibilidad(m, etapa.MetrosM); if (motivo == Motivo.Cruce) metros = p.HastaSinHilo(m);        // puede que ahora esté pasando otro por un cruce de antes
            if (motivo == Motivo.SinCatenaria || motivo == Motivo.Cruce && metros <= etapa.MetrosM)
            {
                if (!etapa.Ultima) { Acabar(m, $"La {p.NombreDe(v.Locomotora)} es eléctrica y se queda sin catenaria por el camino", true); return false; }
                etapa.MetrosM = Math.Min(etapa.MetrosM, metros - 0.3); double fin = m.RecorridoM + etapa.MetrosM; m.Cruces.RemoveAll(q => q.EntraM >= fin); foreach (var q in m.Cruces) q.SeQueda = q.LibreM > fin;
            }
            return true;
        }

        // Mientras espera no se guarda nada para él: solo ocupa el sitio donde está.
        static void Esperar(Marcha m, string aQue, List<Vehiculo> aQuien = null, HashSet<IReservable> quiere = null) { m.Viaje.quiere = quiere ?? new HashSet<IReservable>(); m.SoltarCamino(); m.Viaje.Espera = aQue; m.Viaje.aQuien = aQuien ?? new List<Vehiculo>(); m.Viaje.Hacia = 0; }

        // Espera a algo que tiene que hacer el jugador, y puede tardar. Si mientras tanto le corta el paso a otro, se aparta.
        void Aguardar(Marcha m, string aQue)
        {
            var p = partida.Patio; var v = m.Viaje;
            if (p.Viajes.Any(o => o.Espera != null && o.aQuien.Contains(v.Locomotora)) && Turnos.Apartar(p, v.Locomotora, v.Via) is var t && t.Etapa != null) { v.aparte = t.Aparte; if (Arrancar(partida, m, p.CorteDe(v.Locomotora), t.Etapa)) return; }
            Esperar(m, aQue);
        }

        // Carga o vacía sus vagones, uno detrás de otro, moviendo el tren para poner cada uno en su sitio. Cada vez que acaba con uno vuelve a mirar.
        void Trabajar(Partida partida, Marcha m, Corte tren)
        {
            var p = partida.Patio; var v = m.Viaje; bool vaciar = v.Luego == AlLlegar.Vaciar, gente = v.Luego == AlLlegar.Viajeros, reposta = v.Luego == AlLlegar.Repostar; string quien = p.NombreDe(v.Locomotora), donde = $"«{v.Donde}»";
            var faltan = partida.PorHacer(tren.Vehiculos, tren.Camino.ToList(), tren.InicioM, v).OrderBy(x => Math.Abs(x.metros)).ToList(); v.DeCuantos = v.hechos + faltan.Select(x => x.que.Vagon).Distinct().Count();
            bool Empezar(IEnumerable<(Oferta que, double metros)> cuales)
            {
                bool alguno = false; foreach (var (q, _) in cuales.ToList()) if ((gente ? partida.Subir(tren, partida.EstacionDe(v.Estacion)) : reposta ? partida.Repostar(q.Vagon) : partida.Cargar(q.Vagon, q.Mercancia, q.Subtipo)) == null) { alguno = true; v.hechos++; }
                if (alguno) { v.Espera = null; v.aQuien.Clear(); m.SoltarCamino(); } return alguno;
            }
            if (Empezar(faltan.Where(x => Math.Abs(x.metros) <= BienPuestoM))) return;
            Turnos.Turno espera = default; bool tapado = false;
            if (v.recolocado < 10 + 4 * tren.Vehiculos.Count)
                foreach (var (_, metros) in faltan.Where(x => Math.Abs(x.metros) > BienPuestoM))
                {
                    var t = Turnos.Mover(p, v.Locomotora, v.Via, metros, v.apartes < ApartesMaximos);
                    if (t.Etapa != null) { if (t.Aparte != null) { v.aparte = t.Aparte; v.apartes++; v.Trabajando = false; } if (Arrancar(partida, m, tren, t.Etapa)) v.recolocado++; return; }
                    if (t.Espera != null && espera.Espera == null) espera = t;
                    tapado |= t.Error != null && Planificador.Mover(p, v.Locomotora, metros, p.Cortes.Where(c => c != tren).ToList()) != null;
                }
            if (Empezar(faltan)) return;                        // no se puede poner mejor, pero llega
            if (espera.Espera != null) { Esperar(m, espera.Espera, espera.AQuien, espera.Quiere); return; }
            if (tapado) { Esperar(m, EnMedio); return; }
            if (gente)
            {
                if (v.hechos > 0) Acabar(m, $"La {quien} ha parado. " + partida.CuentaDe(v.bajan, v.suben, partida.EstacionDe(v.Estacion)));
                else Acabar(m, tren.Vehiculos.All(x => x.Plazas == 0) ? $"La {quien} ya no lleva coches de viajeros" : v.Locomotora.Locomotora.EsElectrica && !v.Via.Electrificado ? $"La {quien} no llega al andén de {donde}: es eléctrica y ahí no hay catenaria" : $"La {quien} no llega al andén de {donde}: falta vía para moverse", true);
                return;
            }
            if (reposta)
            {
                string no = SinToma(partida, v.Locomotora, v.Via);
                if (no != null && v.hechos == 0) Acabar(m, no, true);
                else if (faltan.Count > 0 && v.hechos == 0) Acabar(m, $"La {quien} no puede ponerse delante de la toma de {donde}: falta vía para avanzar o retroceder", true);
                else Acabar(m, v.hechos == 0 ? $"La {quien} está en {donde}, y no le hacía falta repostar" : $"La {quien} ha repostado en {donde}" + (faltan.Count == 0 ? "" : $". No llega a la toma de {Depositos.Lista(faltan.SelectMany(x => partida.Trazado.Ficha(x.que.Edificio).Repone.Que).Distinct())}: falta vía para moverse"));
                return;
            }
            var vagones = tren.Vehiculos.Where(x => !x.EsLocomotora).ToList();
            if (v.hechos == 0)
            {
                string mal = !partida.CargaderosEn(v.Via).Any() ? $"En {donde} ya no hay cargadero"
                    : faltan.Count > 0 ? $"La {quien} no puede poner sus vagones en el cargadero de {donde}: falta vía para avanzar o retroceder"
                    : !vaciar && !vagones.Any(x => !x.Vacio) ? $"La {quien} no lleva vagones que se puedan cargar en {donde}"
                    : vaciar && vagones.Any(x => !x.Vacio) ? $"Lo que lleva la {quien} no se vacía en {donde}" : null;
                if (mal != null) { Acabar(m, mal, true); return; }
            }
            string cuantos = v.hechos == 1 ? "1 vagón" : $"{v.hechos} vagones";
            Acabar(m, $"La {quien} ha {(vaciar ? "vaciado" : "cargado")} {cuantos} en {donde}" + (faltan.Count == 0 ? "" : ". A los demás no llega el cargadero: falta vía para moverse"));
        }

        void Llegar(Partida partida, Marcha m, Corte tren)
        {
            var v = m.Viaje; var p = partida.Patio; string quien = p.NombreDe(v.Locomotora), donde = $"«{v.Donde}»";
            bool entero = tren.Ocupacion().All(o => o.tramo == v.Via), dentro = tren.Ocupacion().Any(o => o.tramo == v.Via);
            if (v.ConTrabajo && dentro) { v.Trabajando = true; v.etapa = null; v.mirarS = 0; m.SoltarCamino(); return; }
            string aviso = v.Luego == AlLlegar.Enganchar ? $"La {quien} ha enganchado en {donde}" : $"La {quien} está en {donde}";
            if (v.Luego == AlLlegar.Soltar)
            {
                int i = tren.Vehiculos.ToList().IndexOf(v.Locomotora); var otros = new[] { i - 1, i + 1 }.Where(k => k >= 0 && k < tren.Vehiculos.Count).Select(k => tren.Vehiculos[k]).Where(o => !o.EsLocomotora).ToList();
                double carga = tren.Vehiculos.Where(o => !o.EsLocomotora).Sum(o => o.MasaCargaT); foreach (var o in otros) p.Desenganchar(v.Locomotora, o); if (v.Recorrido != null) v.Recorrido.LlevadoT += carga;
                if (otros.Count > 0) aviso = $"La {quien} ha soltado sus vagones en {donde}";
            }
            if (!dentro) aviso = $"La {quien} se ha quedado antes de {donde}: no hay sitio";
            else if (!entero && v.Luego != AlLlegar.Enganchar) aviso += ", pero el tren no cabe entero";
            Acabar(m, aviso, !dentro);
        }
    }
}
