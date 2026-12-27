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
        /// <summary>La locomotora que lleva el jugador ha acabado de repostar.</summary>
        RepostajeTerminado,
        /// <summary>Un tren al que se le dio la salida ya está dentro de su túnel: no se le vuelve a ver.</summary>
        TrenFuera,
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
        /// <summary>Si las locomotoras echan arena cuando les cuesta arrancar.</summary>
        internal bool EchanArena;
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
        /// <summary>Se le ha dado la salida y va hacia el túnel. Ya no es del jugador.</summary>
        public bool SeVa(Corte c) => Sola(c)?.Viaje.SeVa == true;
        /// <summary>La locomotora que va a pasar sola por un desvío o por una vía, y que por eso no se pueden tocar. Null si ninguna.</summary>
        public Vehiculo ReservadoPor(Nodo n) => marchas.FirstOrDefault(m => m.Reserva(n))?.Locomotora;
        public Vehiculo ReservadoPor(Tramo t) => marchas.FirstOrDefault(m => m.Reserva(t))?.Locomotora;
        public Vehiculo ReservadoPor(Cruce x) => marchas.FirstOrDefault(m => m.Reserva(x))?.Locomotora;
        /// <summary>Si hay algo encima de un cruce, por cualquiera de las dos vías.</summary>
        public bool Ocupado(Cruce x) => cortes.Any(x.Pisa);
        /// <summary>Si un tren va a dejar libre un cruce sin que nadie tenga que hacer nada: va solo, tiene su camino reservado y no acaba encima.</summary>
        internal bool DePaso(Corte c, Cruce x) => Sola(c) is Marcha m && (m.CrucesDespues.Contains(x) || m.PorPasar.Any(q => q.Cruce == x)) && !m.PorPasar.Any(q => q.Cruce == x && q.SeQueda);
        /// <summary>
        /// Un tren que va solo se queda con unos cruces, si puede ser con todos. Si no, dice quién lo impide (null si son vagones sueltos) y si se va a quitar
        /// solo. «Luego» son los que le harán falta después.
        /// </summary>
        internal (bool suyos, Vehiculo quien, bool dePaso) PedirCruces(Marcha m, List<Pasada> grupo, IEnumerable<Cruce> luego)
        {
            var tren = CorteDe(m.Locomotora); var mios = luego.Concat(grupo.Select(q => q.Cruce)).Distinct().ToList(); (bool, Vehiculo, bool)? espera = null;
            foreach (var x in mios)
            {
                if (marchas.FirstOrDefault(o => o != m && o.Reserva(x)) is Marcha otra) { if (otra.PorPasar.Any(q => q.Cruce == x && q.SeQueda)) return (false, otra.Locomotora, false); espera = (false, otra.Locomotora, true); continue; }
                // Si ya lo pisa él, no hay nada que esperar: tiene que quitarse.
                if (x.Pisa(tren) || !(cortes.FirstOrDefault(c => c != tren && x.Pisa(c)) is Corte encima)) continue;
                var quien = encima.lista.FirstOrDefault(v => Sola(encima)?.Locomotora == v) ?? encima.lista.FirstOrDefault(v => v == Conducida) ?? encima.lista.FirstOrDefault(v => v.EsLocomotora); if (!DePaso(encima, x)) return (false, quien, false); espera = (false, quien, true);
            }
            if (espera is var (a, b, c1)) return (a, b, c1);
            foreach (var q in grupo) q.Suyo = true; m.CrucesDespues.UnionWith(luego); return (true, null, false);
        }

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

        /// <summary>Con otras vías puede haber cruces nuevos en el camino de un tren que va solo. Los que ya tenía reservados los conserva.</summary>
        internal void RehacerCruces(Marcha m)
        {
            var antes = m.PorPasar.Where(q => q.Suyo).ToList(); bool luego = m.CrucesDespues.Count > 0; m.Cruces.Clear(); m.CrucesDespues.Clear(); if (luego) m.CrucesDespues.UnionWith(m.Despues.SelectMany(t => t.Cruces).Select(x => x.cruce)); if (m.Viaje?.etapa == null || m.Camino.Count == 0) return;
            var c = DeCabeza(m, m.Sentido); int i = m.Camino.FindIndex(p => p.Tramo == c.camino[0].Tramo && p.Directo == c.camino[0].Directo); if (i < 0) return; var e = m.Viaje.etapa; double falta = e.MetrosM - (m.RecorridoM - m.Viaje.desdeM);
            foreach (var (x, entra, libre) in Cruce.EnCamino(m.Camino.Skip(i), c.InicioM, c.LongitudM, falta)) m.Cruces.Add(new Pasada { Cruce = x, EntraM = m.RecorridoM + entra, LibreM = m.RecorridoM + libre, SeQueda = e.Ultima && libre > falta, Suyo = antes.Any(q => Math.Abs(q.EntraM - m.RecorridoM - entra) < 1) });
        }

        public bool Libre(string tramo, double desdeM, double hastaM) =>
            !cortes.SelectMany(c => c.Ocupacion()).Any(o => o.tramo.Id == tramo && o.desde < hastaM - Corte.Eps && o.hasta > desdeM + Corte.Eps)
            && !Red.Tramos[tramo].Cruces.Any(x => x.metros - x.cruce.MargenM < hastaM && x.metros + x.cruce.MargenM > desdeM && cortes.Any(c => x.cruce.Pisa(c, !x.otra)));

        public Corte CorteDe(Vehiculo v) => cortes.First(c => c.lista.Contains(v));
        public IEnumerable<Vehiculo> Vehiculos => cortes.SelectMany(c => c.lista);

        // ---- órdenes del jugador. Devuelven falso si ahora no se puede

        public bool Conducir(Vehiculo locomotora)
        {
            if (AMano || !locomotora.EsLocomotora || !Vehiculos.Contains(locomotora) || SeVa(CorteDe(locomotora))) return false;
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
                    double dt = Math.Min(t, paso), masa = c.MasaT, v = m.VelocidadMs; var tiran = Tiran(m.Locomotora, c);
                    double empuje = m.Regulador * tiran.Sum(l => Fisica.EsfuerzoN(l.Locomotora, v));
                    double resistencia = masa * (v > 0 ? Fisica.ResistenciaRodarNt : Fisica.ResistenciaArranqueNt) + m.Freno * Fisica.FrenadaMax * masa * 1000;
                    double sube = EnCuesta(m, (empuje - resistencia) / (masa * 1000), v);
                    if (EchanArena && m.Freno == 0 && m.Regulador > 0.5 && v < Depositos.HastaMs && sube < Depositos.LeCuestaMs2 && m.Locomotora.Depositos[Depositos.Arena] > 0)
                    { sube = EnCuesta(m, (m.Regulador * tiran.Sum(l => Fisica.EsfuerzoN(l.Locomotora, v, l.Depositos[Depositos.Arena] > 0)) - resistencia) / (masa * 1000), v); m.ArenaS += dt; }
                    if (m.Locomotora.Agotada && v > Depositos.AgotadaKmh / 3.6) sube = Math.Min(sube, 0);
                    double tope = Math.Max(Tope(m, Fisica.FrenadaMax, v + 0.1), v - Fisica.FrenadaDeApuro * dt);
                    m.VelocidadMs = Math.Max(0, Math.Min(tope, v + sube * dt));
                    if (m.VelocidadMs > 0) Desplazar(m, m.Sentido * m.VelocidadMs * dt, eventos);
                }
            return eventos;
        }

        /// <summary>Las que hacen fuerza en un tren: la que se conduce y, si es de línea, las demás de línea que lleve. La de maniobras solo arrastra.</summary>
        internal static List<Vehiculo> Tiran(Vehiculo conducida, Corte tren) => tren.lista.Where(v => v == conducida || !conducida.DeManiobras && v.EsLocomotora && !v.DeManiobras && !v.Agotada).ToList();

        // Lo que cambia la velocidad con la cuesta, sabiendo lo que cambiaría en llano. Al frenar, los frenos de todo el tren ya cuentan con ella: se para
        // en los mismos metros. Y subiendo, un tren que arranca en llano no se queda nunca parado: como poco, coge poco a poco la velocidad mínima.
        double EnCuesta(Marcha m, double enLlano, double v)
        {
            if (m.Freno > 0) return enLlano; double sube = CuestaDe(m) * Fisica.G, r = enLlano - sube;
            return sube > 0 && m.Regulador > 0 && enLlano > 0 && v < Fisica.VelocidadMinRampaKmh / 3.6 ? Math.Max(r, enLlano * 0.35) : r;
        }
        /// <summary>La cuesta que tiene un tren hacia donde va, en metros que sube por cada metro. Negativa si baja.</summary>
        internal double CuestaDe(Marcha m) { double p = CorteDe(m.Locomotora).Pendiente(); return m.Locomotora.Girado == (m.Sentido > 0) ? -p : p; }
        /// <summary>La del tren que se conduce, en milésimas.</summary>
        public double CuestaMilesimas => Conducida == null ? 0 : CuestaDe(actual) * 1000;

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
                eventos.Add(new Evento((obs.motivo == Motivo.Topera || obs.motivo == Motivo.Cruce) && v > EngancheSuaveKmh ? TipoEvento.ChoqueTopera : TipoEvento.Parada, obs.motivo, v));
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

        /// <summary>Lo que le falta a un tren para entrar en una vía o en un cruce que otro tiene reservado, y quién. Lo que ya pisa no cuenta.</summary>
        internal (double? metros, Marcha quien) HastaLoReservado(Marcha m, double hastaM)
        {
            if (!marchas.Any(o => o != m && o.Viaje != null)) return (null, null);
            var (c, camino) = PorDelante(m, hastaM); double s = -c.InicioM - c.LongitudM;
            foreach (var p in camino)
            {
                if (s > hastaM) break;
                if (s >= -Corte.Eps && marchas.FirstOrDefault(o => o != m && o.Reserva(p.Tramo)) is Marcha otra) return (Math.Max(0, s), otra);
                foreach (var (x, metros, _) in p.Cruces) { double h = s + metros - x.MargenM; if (h >= -1e-3 && h <= hastaM && marchas.FirstOrDefault(o => o != m && o.Reserva(x)) is Marcha cruza) return (Math.Max(0, h), cruza); }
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
                // Un cruce con algo encima por la otra vía. Si ya está dentro, que salga.
                double cruce = double.MaxValue; foreach (var (x, metros, otra) in p.Cruces) { double d = recorrido - dentro + metros - x.MargenM; if (d >= -1e-3 && d < cruce && cortes.Any(o => o != c && x.Pisa(o, !otra))) cruce = d; }
                if (cruce < (otro == null ? double.MaxValue : recorrido + cerca - dentro)) return Fin(cruce, Motivo.Cruce, null, p);
                if (otro != null) return Fin(recorrido + cerca - dentro, Motivo.Vehiculos, otro, p);
                if (!Red.Siguiente(p, out var sig, out var motivo)) return Fin(recorrido + l - dentro, motivo, null, p);
                recorrido += l - dentro;
                if (recorrido > hasta + Cruce.CierraM || !visto.Add((p.Tramo, p.Directo))) return Fin(double.MaxValue, Motivo.Ninguno, null, p);
                p = sig; dentro = 0;
            }
        }

        /// <summary>Si un corte puede irse por la salida tal como están las agujas; si no, qué se lo impide.</summary>
        public Motivo CaminoALaSalida(Corte c) => CaminoALaSalida(c, out _);
        /// <summary>También dice por qué lado del tren se sale. Si no se puede, el que mira hacia el lado del plano por el que se sale.</summary>
        public Motivo CaminoALaSalida(Corte c, out bool deCabeza)
        {
            var mejor = Motivo.Topera; deCabeza = c.LadoDeLaCabeza(c.lista[c.lista.Count / 2]) > 0 == Red.Definicion.Nodos.First(n => n.Tipo == TipoNodo.Salida).ALaDerecha;
            foreach (bool cabeza in new[] { true, false })
            {
                var p = cabeza ? c.camino[c.camino.Count - 1] : c.camino[0].Inverso; var visto = new HashSet<(Tramo, bool)> { (p.Tramo, p.Directo) }; Motivo m;
                var propio = c.Ocupacion().First(o => o.tramo == p.Tramo);
                bool Cruza(double desde) => p.Cruces.Any(x => x.metros - x.cruce.MargenM >= desde - 1e-3 && cortes.Any(o => o != c && x.cruce.Pisa(o, !x.otra)));
                if (cortes.Any(o => o != c && o.Ocupacion().Any(x => x.tramo == p.Tramo && (p.Directo ? x.desde >= propio.hasta - 1e-3 : x.hasta <= propio.desde + 1e-3)))) m = Motivo.Vehiculos;
                else if (Cruza(p.Directo ? propio.hasta : p.Tramo.LongitudM - propio.desde)) m = Motivo.Cruce;
                else
                    while (true)
                    {
                        if (!Red.Siguiente(p, out var sig, out m)) break;
                        p = sig;
                        if (!visto.Add((p.Tramo, p.Directo))) { m = Motivo.Topera; break; }
                        if (cortes.Any(o => o != c && o.Ocupacion().Any(x => x.tramo == p.Tramo))) { m = Motivo.Vehiculos; break; }
                        if (Cruza(0)) { m = Motivo.Cruce; break; }
                        if (!p.Tramo.Electrificado && c.lista.Any(v => v.EsLocomotora && v.Locomotora.EsElectrica)) { m = Motivo.SinCatenaria; break; }
                    }
                if (m == Motivo.FinDeLinea) { deCabeza = cabeza; return Motivo.Ninguno; }
                if (m != Motivo.Topera && m != Motivo.SoloLlegada) mejor = m;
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

        internal double HastaSinHilo(Marcha m) => DistanciaSinCatenaria(DeCabeza(m, m.Sentido), m.Locomotora);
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
