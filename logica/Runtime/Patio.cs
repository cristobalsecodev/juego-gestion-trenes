using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    public enum TipoEvento
    {
        Enganche, EngancheBrusco, ChoqueTopera, Parada, CargaTerminada, DescargaTerminada, CargaInterrumpida, GiroTerminado,
        /// <summary>Un tren que va solo ha acabado de cargar o vaciar uno de sus vagones.</summary>
        TrabajoDeOtro,
        /// <summary>Ha acabado de subir y bajar la gente del tren que lleva el jugador; o se ha ido antes de que acabara.</summary>
        ViajerosListos, SalidaAntesDeTiempo,
        /// <summary>Una zona ya tiene lo que pedía.</summary>
        PedidoServido,
    }

    /// <summary>Algo que ha pasado y que el juego puede contar o hacer sonar.</summary>
    public readonly struct Evento
    {
        public readonly TipoEvento Tipo; public readonly Motivo Motivo; public readonly double VelocidadKmh;
        public Evento(TipoEvento tipo, Motivo motivo, double velocidadKmh) { Tipo = tipo; Motivo = motivo; VelocidadKmh = velocidadKmh; }
        public override string ToString() => $"{Tipo} ({Motivo}, {VelocidadKmh:0.0} km/h)";
    }

    /// <summary>La playa de vías con todo lo que hay encima, y los mandos de las locomotoras que se mueven: la que se conduce y las que van solas.</summary>
    public sealed class Patio
    {
        /// <summary>Hasta aquí, un enganche es suave. Por encima cuenta como golpe.</summary>
        public const double EngancheSuaveKmh = 5;

        public readonly Red Red;
        readonly List<Corte> cortes = new List<Corte>();
        public IReadOnlyList<Corte> Cortes => cortes;

        // La que se conduce y las que van solas, en el orden en que empezaron.
        readonly List<Marcha> marchas = new List<Marcha>(); Marcha actual = new Marcha(null);
        public IReadOnlyList<Marcha> Marchas => marchas;
        /// <summary>La de la locomotora que se conduce, que también puede ir sola mientras se la mira.</summary>
        internal Marcha Actual => actual;

        public Vehiculo Conducida => actual.Locomotora;
        public double VelocidadMs => actual.VelocidadMs;
        public double VelocidadKmh => VelocidadMs * 3.6;
        public int Sentido => actual.Sentido;
        public double RecorridoM => actual.RecorridoM;
        public double Regulador { get => actual.Regulador; set => actual.Regulador = value; }
        public double Freno { get => actual.Freno; set => actual.Freno = value; }
        /// <summary>El jugador está moviendo su tren. Hasta que lo pare, no puede coger otro.</summary>
        public bool AMano => actual.VelocidadMs > 0 && actual.Viaje == null;
        /// <summary>Los trenes que van solos, también los que están esperando.</summary>
        public IEnumerable<Viaje> Viajes => marchas.Where(m => m.Viaje != null).Select(m => m.Viaje);
        public bool EnMarcha(Corte c) => marchas.Any(m => m.VelocidadMs > 0 && c.lista.Contains(m.Locomotora));
        /// <summary>La que mueve un corte sola, o null.</summary>
        internal Marcha Sola(Corte c) => marchas.FirstOrDefault(m => m.Viaje != null && c.lista.Contains(m.Locomotora));
        /// <summary>La locomotora que va a pasar sola por un desvío o por una vía, y que por eso no se pueden tocar. Null si ninguna.</summary>
        public Vehiculo ReservadoPor(Nodo n) => marchas.FirstOrDefault(m => m.Reserva(n))?.Locomotora;
        public Vehiculo ReservadoPor(Tramo t) => marchas.FirstOrDefault(m => m.Reserva(t))?.Locomotora;

        /// <summary>Cómo llamar a una locomotora. Si hay otra igual en las vías, lleva también su número, para saber de cuál se habla.</summary>
        public string NombreDe(Vehiculo l) => Vehiculos.Any(o => o != l && o.EsLocomotora && o.Locomotora.Nombre == l.Locomotora.Nombre) ? $"{l.Locomotora.Nombre} n.º {l.Id.TrimStart('v')}" : l.Locomotora.Nombre;

        public Patio(Red red) { Red = red; }

        // ---- poner y quitar

        /// <summary>Coloca un corte parado en un tramo. El primer vehículo es el más cercano al extremo A.</summary>
        public Corte Colocar(IEnumerable<Vehiculo> vehiculos, string tramo, double desdeM)
        {
            var c = new Corte(vehiculos, new[] { new Paso(Red.Tramos[tramo], true) }, desdeM);
            if (c.lista.Count == 0) throw new ArgumentException("El corte está vacío");
            if (desdeM < 0 || desdeM + c.LongitudM > Red.Tramos[tramo].LongitudM) throw new ArgumentException($"No cabe en {tramo}");
            if (!Libre(tramo, desdeM, desdeM + c.LongitudM)) throw new ArgumentException($"{tramo} está ocupado");
            cortes.Add(c); return c;
        }

        public void Quitar(Corte c)
        {
            marchas.RemoveAll(m => c.lista.Contains(m.Locomotora)); if (c.lista.Contains(Conducida)) actual = new Marcha(null);
            cortes.Remove(c);
        }

        internal void Reponer(Corte c) => cortes.Add(c);
        /// <summary>Al cambiar las vías, siguen los mismos trenes con los mismos mandos.</summary>
        internal void Traer(Patio antes) { marchas.AddRange(antes.marchas); actual = antes.actual; }

        public bool Libre(string tramo, double desdeM, double hastaM) =>
            !cortes.SelectMany(c => c.Ocupacion()).Any(o => o.tramo.Id == tramo && o.desde < hastaM - Corte.Eps && o.hasta > desdeM + Corte.Eps);

        public Corte CorteDe(Vehiculo v) => cortes.First(c => c.lista.Contains(v));
        public IEnumerable<Vehiculo> Vehiculos => cortes.SelectMany(c => c.lista);

        // ---- órdenes del jugador. Devuelven falso si ahora no se puede

        public bool Conducir(Vehiculo locomotora)
        {
            if (AMano || !locomotora.EsLocomotora || !Vehiculos.Contains(locomotora)) return false;
            var m = MarchaDe(locomotora); if (m.Viaje == null) { m.Sentido = 1; m.Parar(); }
            actual = m; marchas.RemoveAll(x => x != actual && x.Viaje == null); return true;
        }

        internal Marcha MarchaDe(Vehiculo locomotora) { var m = marchas.FirstOrDefault(x => x.Locomotora == locomotora); if (m == null) marchas.Add(m = new Marcha(locomotora)); return m; }

        public bool CambiarSentido(int sentido)
        {
            if (sentido != 1 && sentido != -1) throw new ArgumentOutOfRangeException(nameof(sentido));
            return CambiarSentido(actual, sentido);
        }
        internal static bool CambiarSentido(Marcha m, int sentido) { if (m.VelocidadMs > 0) return false; m.Sentido = sentido; return true; }

        /// <summary>Falso si hay algún vehículo encima, o si va a pasar por él un tren que va solo.</summary>
        public bool PonerAguja(string desvio, bool aDesviada) => PonerAguja(desvio, aDesviada, null);
        internal bool PonerAguja(string desvio, bool aDesviada, Marcha quien)
        {
            var n = Red.Nodos[desvio];
            if (n.Tipo != TipoNodo.Desvio) throw new ArgumentException($"{desvio} no es un desvío");
            if (n.ADesviada == aDesviada) return true;
            if (cortes.Any(c => c.camino.Take(c.camino.Count - 1).Any(p => p.NodoFinal == n)) || marchas.Any(m => m != quien && m.Reserva(n))) return false;
            n.ADesviada = aDesviada; return true;
        }

        /// <summary>Suelta el enganche entre dos vehículos seguidos. Solo en parado.</summary>
        public bool Desenganchar(Vehiculo uno, Vehiculo otro)
        {
            var c = CorteDe(uno); int i = Math.Min(c.lista.IndexOf(uno), c.lista.IndexOf(otro));
            if (EnMarcha(c) || i < 0 || Math.Abs(c.lista.IndexOf(uno) - c.lista.IndexOf(otro)) != 1) return false;
            double corte = c.InicioM + c.lista.Take(i + 1).Sum(v => v.LongitudM);
            var cola = new Corte(c.lista.Take(i + 1), c.camino, c.InicioM);
            var cabeza = new Corte(c.lista.Skip(i + 1), c.camino, corte);
            cortes.Remove(c); cortes.Add(cola); cortes.Add(cabeza); return true;
        }

        // ---- movimiento

        /// <summary>Hace pasar el tiempo para todos los trenes. Devuelve lo que ha ocurrido.</summary>
        public List<Evento> Avanzar(double segundos) => Avanzar(segundos, null);
        /// <summary>«Quieto» es un corte que ahora no se puede mover: el que está girando en el puente.</summary>
        internal List<Evento> Avanzar(double segundos, Corte quieto)
        {
            var eventos = new List<Evento>();
            const double paso = 0.05;                       // trozos cortos: el resultado no depende de los fotogramas por segundo
            for (double t = segundos; t > 1e-9; t -= paso)
                foreach (var m in marchas.ToList())
                {
                    if (m.VelocidadMs == 0 && m.Regulador == 0) continue;
                    var c = CorteDe(m.Locomotora); if (c == quieto) continue;
                    double dt = Math.Min(t, paso), masa = c.MasaT, v = m.VelocidadMs; var l = m.Locomotora.Locomotora;
                    double empuje = m.Regulador * Fisica.EsfuerzoN(l, v);
                    double resistencia = masa * (v > 0 ? Fisica.ResistenciaRodarNt : Fisica.ResistenciaArranqueNt) + m.Freno * Fisica.FrenadaMax * masa * 1000;
                    double tope = Math.Max(Tope(m, Fisica.FrenadaMax, v + 0.1), v - Fisica.FrenadaDeApuro * dt);
                    m.VelocidadMs = Math.Max(0, Math.Min(tope, v + (empuje - resistencia) / (masa * 1000) * dt));
                    if (m.VelocidadMs > 0) Desplazar(m, m.Sentido * m.VelocidadMs * dt, eventos);
                }
            return eventos;
        }

        /// <summary>
        /// Lo más deprisa que puede ir ahora un tren, en m/s. En cualquier vía, lo que permitan ellas y el más lento de sus vehículos.
        /// Cuando está entero en una recta larga puede ir a más, lo justo para que al frenar así llegue bien a donde se acaba. Las curvas
        /// se respetan siempre, también a mano y sin ayuda. «Pedida» es a la que se quiere ir: si no es más que la de todas las vías, no hay que mirar la recta.
        /// </summary>
        internal double Tope(Marcha m, double frenadaMs2, double pedidaMs)
        {
            var c = CorteDe(m.Locomotora); double suya = c.lista.Min(v => v.VelocidadMaxKmh) / 3.6, normal = Red.Definicion.VelocidadMaxKmh / 3.6, recta = Math.Min(suya, Red.Definicion.VelocidadRectaKmh / 3.6);
            if (recta <= normal || pedidaMs <= normal) return Math.Min(suya, normal);
            if (!c.Ocupacion().All(o => o.tramo.Rectas.Any(r => r.desde <= o.desde + Corte.Eps && r.hasta >= o.hasta - Corte.Eps))) return normal;
            double hasta = (recta * recta - normal * normal) / (2 * frenadaMs2); var (tren, camino) = PorDelante(m, hasta); double s = -tren.InicioM - tren.LongitudM;      // de la cabeza al principio de cada tramo
            foreach (var p in camino)
            {
                if (s > hasta) break; double l = p.Tramo.LongitudM, desde = Math.Max(0, -s);
                if (desde < l - Corte.Eps)
                {
                    double sigue = desde; foreach (var r in p.Tramo.Rectas) { double a = p.Directo ? r.desde : l - r.hasta, b = p.Directo ? r.hasta : l - r.desde; if (a <= desde + Corte.Eps && b > sigue) sigue = b; }
                    if (sigue < l - Corte.Eps) return Math.Min(recta, Math.Sqrt(normal * normal + 2 * frenadaMs2 * Math.Max(0, s + sigue)));
                }
                s += l;
            }
            return recta;
        }

        /// <summary>
        /// Mueve la locomotora esos metros, hacia su extremo 1 si son positivos, y se para donde haya algo.
        /// Si toca otros vehículos, los engancha y sigue con ellos. Devuelve lo recorrido.
        /// </summary>
        public double Desplazar(double metros, List<Evento> eventos = null) => Conducida == null ? 0 : Desplazar(actual, metros, eventos);
        double Desplazar(Marcha m, double metros, List<Evento> eventos)
        {
            eventos = eventos ?? new List<Evento>();
            double falta = Math.Abs(metros);
            int sentido = metros < 0 ? -1 : 1;
            while (falta > Corte.Eps)
            {
                var c = DeCabeza(m, sentido);
                var obs = Obstaculo(m, c, falta);
                Mover(c, Math.Min(falta, obs.distancia)); falta -= Math.Min(falta, obs.distancia);
                if (obs.motivo == Motivo.Ninguno) break;
                double v = m.VelocidadMs * 3.6;
                if (obs.motivo == Motivo.Vehiculos)
                {
                    eventos.Add(new Evento(v > EngancheSuaveKmh ? TipoEvento.EngancheBrusco : TipoEvento.Enganche, obs.motivo, v));
                    double antes = c.MasaT; Enganchar(c, obs.otro, obs.paso);
                    m.VelocidadMs *= antes / c.MasaT;       // el empujón se reparte entre todos
                    foreach (var o in marchas) if (o != m && c.lista.Contains(o.Locomotora)) { o.Parar(); o.Cortada = o.Viaje != null; }
                    if (m.PararAlEnganchar) { m.Parar(); break; }
                    continue;
                }
                eventos.Add(new Evento(obs.motivo == Motivo.Topera && v > EngancheSuaveKmh ? TipoEvento.ChoqueTopera : TipoEvento.Parada, obs.motivo, v));
                m.Parar(); break;
            }
            m.RecorridoM += Math.Abs(metros) - falta; return Math.Abs(metros) - falta;
        }

        /// <summary>Metros libres hacia donde mira el sentido de marcha, y qué hay al final. Para avisar al jugador.</summary>
        public (double metros, Motivo motivo) Visibilidad(double hastaM = 1000)
        {
            if (Conducida == null) return (0, Motivo.Ninguno);
            var v = Visibilidad(actual, hastaM); return actual.Viaje == null && HastaLoReservado(actual, hastaM).metros is double r && r < v.metros ? (r, Motivo.Reservada) : v;
        }
        internal (double metros, Motivo motivo) Visibilidad(Marcha m, double hastaM) { var o = Obstaculo(m, DeCabeza(m, m.Sentido), hastaM); return (Math.Min(o.distancia, hastaM), o.motivo); }

        /// <summary>Lo que le falta a un tren para entrar en una vía que otro tiene reservada, y quién. Las que ya pisa no cuentan.</summary>
        internal (double? metros, Marcha quien) HastaLoReservado(Marcha m, double hastaM)
        {
            if (!marchas.Any(o => o != m && o.Viaje != null)) return (null, null);
            var (c, camino) = PorDelante(m, hastaM); double s = -c.InicioM - c.LongitudM;
            foreach (var p in camino)
            {
                if (s > hastaM) break;
                if (s >= -Corte.Eps && marchas.FirstOrDefault(o => o != m && o.Reserva(p.Tramo)) is Marcha otra) return (Math.Max(0, s), otra);
                s += p.Tramo.LongitudM;
            }
            // Si no puede seguir por una aguja que el otro necesita así, tampoco se acerca.
            if (s <= hastaM && marchas.FirstOrDefault(o => o != m && o.Reserva(camino[camino.Count - 1].NodoFinal)) is Marcha suya) return (Math.Max(0, s), suya);
            return (null, null);
        }

        /// <summary>Lo que le queda por andar a un tren que va solo antes de pararse o de dar la vuelta, para dibujarlo: de cada vía, qué trozo, en metros desde A y en el orden en que lo recorre.</summary>
        public List<(Tramo tramo, double desde, double hasta)> PorRecorrer(Viaje v)
        {
            var r = new List<(Tramo, double, double)>(); var m = marchas.FirstOrDefault(x => x.Viaje == v); if (v?.etapa == null || m == null) return r;
            double falta = v.etapa.MetrosM - (m.RecorridoM - v.desdeM); var (c, camino) = PorDelante(m, falta); double s = 0, a = c.InicioM + c.LongitudM, b = a + falta;
            foreach (var p in camino)
            {
                double l = p.Tramo.LongitudM, x = Math.Max(0, a - s), y = Math.Min(l, b - s); s += l;
                if (y > x) r.Add(p.Directo ? (p.Tramo, x, y) : (p.Tramo, l - x, l - y));
            }
            return r;
        }

        /// <summary>El tren de una locomotora, puesto en el sentido de la marcha, y la vía que pisa y la que tiene por delante.</summary>
        internal (Corte tren, List<Paso> camino) PorDelante(Marcha m, double hastaM)
        {
            var c = DeCabeza(m, m.Sentido); var camino = c.camino.ToList(); double queda = hastaM - (c.LargoCamino - c.InicioM - c.LongitudM);
            while (queda > 0 && camino.Count < 200 && Red.Siguiente(camino[camino.Count - 1], out var s, out _)) { camino.Add(s); queda -= s.Tramo.LongitudM; }
            return (c, camino);
        }

        // El corte de la locomotora, puesto de forma que su cabeza vaya delante en ese sentido.
        Corte DeCabeza(Marcha m, int sentido)
        {
            var c = CorteDe(m.Locomotora);
            if (m.Locomotora.Girado == (sentido > 0)) c.Invertir();
            return c;
        }

        (double distancia, Motivo motivo, Corte otro, Paso paso) Obstaculo(Marcha m, Corte c, double hasta)
        {
            var p = c.camino[c.camino.Count - 1];
            double recorrido = 0, dentro = c.InicioM + c.LongitudM - (c.LargoCamino - p.Tramo.LongitudM);   // metros ya pisados del último tramo
            double catenaria = DistanciaSinCatenaria(c, m.Locomotora);
            var visto = new HashSet<(Tramo, bool)>();

            (double, Motivo, Corte, Paso) Fin(double d, Motivo por, Corte otro, Paso en) =>
                catenaria < d ? (catenaria <= hasta ? (Math.Max(0, catenaria), Motivo.SinCatenaria, null, en) : (hasta, Motivo.Ninguno, null, en))
                : d <= hasta ? (Math.Max(0, d), por, otro, en) : (hasta, Motivo.Ninguno, null, en);

            while (true)
            {
                double l = p.Tramo.LongitudM, cerca = double.MaxValue; Corte otro = null;
                // El propio tren no cuenta ni en un anillo: su cola se aleja lo mismo que avanza la cabeza.
                foreach (var o in cortes)
                    foreach (var (tramo, desde, hasta1) in o.Ocupacion())
                    {
                        if (tramo != p.Tramo || o == c) continue;
                        double x = p.Directo ? desde : l - hasta1;
                        if (x >= dentro - 1e-3 && x < cerca) { cerca = x; otro = o; }
                    }
                if (otro != null) return Fin(recorrido + cerca - dentro, Motivo.Vehiculos, otro, p);
                if (!Red.Siguiente(p, out var sig, out var motivo)) return Fin(recorrido + l - dentro, motivo, null, p);
                recorrido += l - dentro;
                if (recorrido > hasta || !visto.Add((p.Tramo, p.Directo))) return Fin(double.MaxValue, Motivo.Ninguno, null, p);
                p = sig; dentro = 0;
            }
        }

        /// <summary>Si un corte puede irse por la salida tal como están las agujas; si no, qué se lo impide.</summary>
        public Motivo CaminoALaSalida(Corte c) => CaminoALaSalida(c, out _);
        /// <summary>También dice por qué lado del tren se sale. Si no se puede, el que mira a la derecha del plano.</summary>
        public Motivo CaminoALaSalida(Corte c, out bool deCabeza)
        {
            var mejor = Motivo.Topera; deCabeza = c.LadoDeLaCabeza(c.lista[c.lista.Count / 2]) > 0;
            foreach (bool cabeza in new[] { true, false })
            {
                var p = cabeza ? c.camino[c.camino.Count - 1] : c.camino[0].Inverso; var visto = new HashSet<(Tramo, bool)> { (p.Tramo, p.Directo) }; Motivo m;
                var propio = c.Ocupacion().First(o => o.tramo == p.Tramo);
                if (cortes.Any(o => o != c && o.Ocupacion().Any(x => x.tramo == p.Tramo && (p.Directo ? x.desde >= propio.hasta - 1e-3 : x.hasta <= propio.desde + 1e-3)))) m = Motivo.Vehiculos;
                else
                    while (true)
                    {
                        if (!Red.Siguiente(p, out var sig, out m)) break;
                        p = sig;
                        if (!visto.Add((p.Tramo, p.Directo))) { m = Motivo.Topera; break; }
                        if (cortes.Any(o => o != c && o.Ocupacion().Any(x => x.tramo == p.Tramo))) { m = Motivo.Vehiculos; break; }
                        if (!p.Tramo.Electrificado && c.lista.Any(v => v.EsLocomotora && v.Locomotora.EsElectrica)) { m = Motivo.SinCatenaria; break; }
                    }
                if (m == Motivo.FinDeLinea) { deCabeza = cabeza; return Motivo.Ninguno; }
                if (m != Motivo.Topera) mejor = m;
            }
            return mejor;
        }

        /// <summary>Por dónde sale el tren que se conduce: el camino que pisa y lo que le queda hasta donde lleven las agujas, y dónde está su cola, que es el otro extremo.</summary>
        public (List<Paso> camino, double inicioM, bool deCabeza) HastaLaSalida(Corte c)
        {
            CaminoALaSalida(c, out bool deCabeza); var camino = deCabeza ? c.camino.ToList() : c.camino.AsEnumerable().Reverse().Select(p => p.Inverso).ToList();
            double inicio = deCabeza ? c.InicioM : c.LargoCamino - c.InicioM - c.LongitudM;
            while (camino.Count < 200 && Red.Siguiente(camino[camino.Count - 1], out var s, out _)) camino.Add(s);
            return (camino, inicio, deCabeza);
        }

        // Una eléctrica no pasa de donde acaba el hilo. Los vagones que lleva delante sí.
        double DistanciaSinCatenaria(Corte c, Vehiculo loco)
        {
            if (!loco.Locomotora.EsElectrica) return double.MaxValue;
            double morro = c.InicioM + c.InicioDe(loco) + loco.LongitudM, s = 0;
            var p = c.camino[0]; var visto = new HashSet<(Tramo, bool)>();
            for (int i = 0; ; i++)
            {
                if (s + p.Tramo.LongitudM > morro + Corte.Eps || i >= c.camino.Count)
                    if (!p.Tramo.Electrificado) return Math.Max(0, s - morro);
                s += p.Tramo.LongitudM;
                if (i + 1 < c.camino.Count) p = c.camino[i + 1];
                else if (!visto.Add((p.Tramo, p.Directo)) || !Red.Siguiente(p, out p, out _)) return double.MaxValue;
            }
        }

        void Mover(Corte c, double metros)
        {
            c.InicioM += metros;
            while (c.InicioM + c.LongitudM > c.LargoCamino + Corte.Eps && Red.Siguiente(c.camino[c.camino.Count - 1], out var sig, out _)) c.camino.Add(sig);
            c.Recortar();
        }

        void Enganchar(Corte c, Corte otro, Paso contacto)
        {
            // El otro se pone mirando igual que este, de forma que lo que toca sea su cola.
            bool EsCola() => otro.camino[0].Tramo == contacto.Tramo && otro.camino[0].Directo == contacto.Directo;
            if (!EsCola()) otro.Invertir();
            if (!EsCola()) throw new InvalidOperationException($"No se puede enganchar {c} con {otro}");
            var ultimo = c.camino[c.camino.Count - 1];
            bool mismo = ultimo.Tramo == contacto.Tramo && ultimo.Directo == contacto.Directo;
            c.camino.AddRange(otro.camino.Skip(mismo ? 1 : 0));
            c.lista.AddRange(otro.lista);
            cortes.Remove(otro);
        }
    }
}
