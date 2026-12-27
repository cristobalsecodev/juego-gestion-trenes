using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>Un tren que espera fuera a que le den entrada. El primer vehículo es su locomotora.</summary>
    public sealed class TrenEntrante
    {
        public int Numero;
        public List<Vehiculo> Vehiculos = new List<Vehiculo>();
        /// <summary>Trae coches sueltos para un pedido, igual que otros traen vagones.</summary>
        public bool DeCoches;
        public double LongitudM => Vehiculos.Sum(v => v.LongitudM);
        /// <summary>Un tren ya hecho, de los que se piden para llevar a la gente.</summary>
        public bool DeViajeros => !DeCoches && Vehiculos.Any(v => v.Plazas > 0);
    }

    /// <summary>
    /// Una partida del modo «Formar trenes». Llegan trenes con vagones al azar, el jugador decide en qué vía los deja,
    /// y de los vagones que hay sale el pedido. Las vías también las puede cambiar.
    /// </summary>
    public sealed partial class Partida
    {
        const int VersionGuardado = 3;
        /// <summary>Parte de las vías que se llena sola de vagones. El resto hace falta para maniobrar. El jugador puede pedir más trenes.</summary>
        const double Ocupacion = 0.3;
        /// <summary>Con un pedido grande, la parte de ese sitio que pueden ocupar los vagones que no le sirven. Si hay más, toca uno normal: no cabría todo.</summary>
        const double SobraConGrande = 0.6;
        /// <summary>Mercancías distintas entre las que se elige al traer vagones. Con pocas, hay varios vagones de cada una.</summary>
        const int Surtido = 6;
        const int PedidosPorNivel = 2;
        /// <summary>Coches que sobran en un pedido de viajeros, contando los que quedaron del anterior. Son largos: con más, no quedaría sitio para maniobrar.</summary>
        const int CochesDeMas = 2;
        /// <summary>Trenes que pueden esperar fuera a la vez.</summary>
        public const int EsperaMaxima = 3;
        const double TrenMaximoM = 250, MargenEntradaM = 2, AntesDeAsomarM = 12;

        public readonly Catalogo Catalogo;
        public Trazado Trazado { get; private set; }
        /// <summary>Cambia por otro al construir: ver <see cref="Construir"/>.</summary>
        public Patio Patio { get; private set; }
        /// <summary>Sus zonas, o null si se juega solo en la playa.</summary>
        public Mundo Mundo { get; private set; }
        readonly Azar azar;
        readonly List<TrenEntrante> esperan = new List<TrenEntrante>();
        int siguienteId = 1, siguienteTren = 1;

        public IReadOnlyList<TrenEntrante> Esperan => esperan;
        public Pedido Pedido { get; private set; }
        public int PedidosCumplidos { get; private set; }
        public int Estrellas { get; private set; }
        public int GolpesEnEstePedido { get; private set; }
        public int RevisionesFallidas { get; private set; }
        public int Nivel => Math.Min(1 + PedidosCumplidos / PedidosPorNivel, GeneradorPedidos.NivelMaximo);

        /// <summary>La vía por la que salen los trenes y, si no hay otra para eso, también llegan. En los mapas con túneles es la que va por dentro del suyo.</summary>
        public Tramo Linea => FinDe(TipoNodo.Salida);
        /// <summary>La del túnel por el que llegan, o null si llegan por la de salida.</summary>
        public Tramo TunelDeLlegada => Trazado.Llegada == null ? null : FinDe(TipoNodo.Llegada);
        /// <summary>Si es una de las dos que van por dentro de un túnel hacia fuera del mapa. Ahí no se puede mandar ningún tren.</summary>
        public bool EsTunel(Tramo t) => Trazado.Llegada != null && (Es(t, TipoNodo.Salida) || Es(t, TipoNodo.Llegada));
        static bool Es(Tramo t, TipoNodo fin) => t.NodoA.Tipo == fin || t.NodoB.Tipo == fin;
        Tramo FinDe(TipoNodo fin) => Patio.Red.Definicion.Tramos.First(t => Es(t, fin));
        /// <summary>Todos los vehículos que hay, menos los de los trenes que ya se están yendo.</summary>
        IEnumerable<Vehiculo> Todos => Patio.Cortes.Where(c => !Patio.SeVa(c)).SelectMany(c => c.Vehiculos).Concat(guardadas.Select(g => g.locomotora)).Concat(esperan.SelectMany(t => t.Vehiculos));
        IEnumerable<Vehiculo> Vagones => Todos.Where(v => !v.EsLocomotora && !v.EsCoche);
        /// <summary>Los que no están dando vueltas en un recorrido: con esos no se cuenta para los pedidos.</summary>
        IEnumerable<Vehiculo> Disponibles => SinServicio.Where(v => !v.Vagon.SoloAPeticion);
        IEnumerable<Vehiculo> SinServicio { get { var otros = new HashSet<Vehiculo>(EnServicio()); return Vagones.Where(v => !otros.Contains(v)); } }
        /// <summary>Los vagones que pueden venir en cualquier tren.</summary>
        IEnumerable<FichaVagon> DeLinea => Catalogo.Vagones.Values.Where(v => !v.SoloAPeticion);
        /// <summary>Los vehículos de los trenes que están haciendo un recorrido, y los de los que se van.</summary>
        public IEnumerable<Vehiculo> EnServicio() => Patio.Viajes.Where(v => v.Recorrido != null || v.SeVa).SelectMany(v => Patio.CorteDe(v.Locomotora).Vehiculos);

        readonly List<Recorrido> recorridos = new List<Recorrido>();
        /// <summary>El último de cada locomotora, también si está parado: se puede seguir por donde iba.</summary>
        public IReadOnlyList<Recorrido> Recorridos => recorridos;
        public Recorrido RecorridoDe(Vehiculo locomotora) => recorridos.FirstOrDefault(r => r.Locomotora == locomotora);
        /// <summary>Si el tren lo está haciendo ahora.</summary>
        public bool EnMarcha(Recorrido r) => Patio.Viajes.Any(v => v.Recorrido == r && !v.Parando);
        internal void Apuntar(Recorrido r) { recorridos.RemoveAll(x => x.Locomotora == r.Locomotora); recorridos.Add(r); }
        /// <summary>Lo olvida, si está parado. Falso si no.</summary>
        public bool Olvidar(Recorrido r) => !EnMarcha(r) && recorridos.Remove(r);
        public Vehiculo Maniobras => Patio.Vehiculos.First(v => v.DeManiobras);

        Partida(Catalogo cat, Trazado trazado, Azar azar, Mundo mundo) { Catalogo = cat; Mundo = mundo; Trazado = trazado = trazado.ConRelieve(mundo?.Relieve); Patio = new Patio(new Red(trazado.Compilar())); this.azar = azar; Fundar(); }

        /// <summary>Con pedidos cumplidos y estrellas, se empieza de cero en la playa pero sin perder lo ganado.</summary>
        public static Partida Nueva(Catalogo cat, Trazado trazado, ulong semilla, string maniobras = "renfe_310", int pedidosCumplidos = 0, int estrellas = 0, Mundo mundo = null)
        {
            var p = new Partida(cat, trazado, new Azar(semilla), mundo) { PedidosCumplidos = pedidosCumplidos, Estrellas = estrellas };
            var loco = Vehiculo.Nueva(p.NuevoId(), cat.Locomotoras[maniobras], true);
            var aqui = new Pieza(trazado.Maniobras.X, trazado.Maniobras.Fila, 0);
            var via = p.Patio.Red.Definicion.Tramos.First(t => t.Piezas.Contains(aqui));
            p.Patio.Colocar(new[] { loco }, via.Id, via.Piezas.TakeWhile(z => !z.Equals(aqui)).Sum(z => z.LargoM));
            p.Patio.Conducir(loco);
            p.LlegaTren(); p.LlegaTren(); p.Preparar();
            return p;
        }

        Senales senales; Patio conSenales;
        /// <summary>Las señales de las vías de ahora. Cambian al construir.</summary>
        public Senales Senales { get { if (conSenales != Patio) { senales = new Senales(Trazado, Patio.Red); conSenales = Patio; } return senales; } }

        string NuevoId() => "v" + siguienteId++;

        // ---- jugar

        public List<Evento> Avanzar(double segundos)
        {
            var antes = Patio.Marchas.ToDictionary(m => m, m => m.RecorridoM); var e = Patio.Avanzar(segundos, Giro?.Tren); Gastar(antes);
            if (Trazado.Llegada != null) QuitarLosQueSeHanIdo(e); AvanzarEdificios(segundos, e); AvanzarGente(segundos);
            GolpesEnEstePedido += e.Count(x => x.Tipo == TipoEvento.EngancheBrusco || x.Tipo == TipoEvento.ChoqueTopera);
            return e;
        }

        /// <summary>
        /// Un tren que esperaba entra. Si hay túneles, sale solo del de llegada y se para en su vía, antes del primer desvío; si no, aparece en la línea. Pasa a
        /// ser el que se lleva, salvo que el jugador esté moviendo otro. Devuelve por qué no puede, o null.
        /// </summary>
        public string DarEntrada(int numero) => DarEntrada(numero, null);
        // «Mandar» le pone otro destino en cuanto está dentro. Si dice que no, el tren vuelve a esperar fuera, como si no hubiera pasado nada.
        internal string DarEntrada(int numero, Func<Vehiculo, bool> mandar)
        {
            var t = esperan.FirstOrDefault(x => x.Numero == numero);
            if (t == null) return "Ese tren ya no espera";
            if (Trazado.Llegada != null) return Entra(t, mandar); if (Patio.AMano) return "Primero para el tren que llevas";
            double desde = Linea.LongitudM - MargenEntradaM - t.LongitudM;
            if (!Patio.Libre(Linea.Id, desde, Linea.LongitudM)) return "La entrada está ocupada: aparta antes lo que hay en la línea";
            if (Patio.ReservadoPor(Linea) is Vehiculo otra) return $"Espera a que pase la {Patio.NombreDe(otra)}: va sola por la línea";
            int puesto = esperan.IndexOf(t); var antes = Patio.Conducida; esperan.Remove(t); Patio.Colocar(t.Vehiculos, Linea.Id, desde); Patio.Conducir(t.Vehiculos[0]);
            if (mandar?.Invoke(t.Vehiculos[0]) == false) Fuera(t, puesto, antes); return null;
        }

        void Fuera(TrenEntrante t, int puesto, Vehiculo conducida) { Patio.Quitar(Patio.CorteDe(t.Vehiculos[0])); esperan.Insert(puesto, t); if (conducida != null) Patio.Conducir(conducida); }

        // El tren ya está dentro del túnel, con la locomotora a punto de asomar, y viene solo hasta donde empiezan los desvíos.
        string Entra(TrenEntrante t, Func<Vehiculo, bool> mandar)
        {
            var linea = LineaDeLlegada(); var tunel = linea[0].Tramo; if (linea.Count == 1 && linea[0].NodoFinal.EsFinal) return "El túnel de llegada no está unido a la playa: tiende su vía en «Construir»";
            foreach (var p in linea)
            {
                if (Patio.ReservadoPor(p.Tramo) is Vehiculo otra) return $"Espera a que pase la {Patio.NombreDe(otra)}: va sola por la vía de llegada";
                if (!Patio.Libre(p.Tramo.Id, 0, p.Tramo.LongitudM)) return "La vía de llegada está ocupada: aparta antes lo que hay en ella";
            }
            if (t.Vehiculos[0].Locomotora.EsElectrica && linea.Count > 1 && !linea[1].Tramo.Electrificado) return "La vía de llegada no tiene catenaria, y la locomotora de ese tren es eléctrica: pónsela en «Construir»";
            // La última en la que cabe, que es la que queda más cerca de la playa; si no cabe en ninguna, la más larga.
            var vias = linea.Skip(1).Select(p => p.Tramo).ToList(); var via = vias.LastOrDefault(x => x.LongitudM >= t.LongitudM + 2 * MargenEntradaM) ?? vias.OrderByDescending(x => x.LongitudM).FirstOrDefault() ?? tunel;
            int puesto = esperan.IndexOf(t); var antes = Patio.Conducida; esperan.Remove(t); Patio.Reponer(new Corte(t.Vehiculos, new[] { linea[0].Inverso }, tunel.LongitudM - Math.Max(MargenEntradaM + t.LongitudM, Trazado.BajoTierraM - AntesDeAsomarM))); var loco = t.Vehiculos[0];
            Patio.MarchaDe(loco).Viaje = new Viaje { Locomotora = loco, Via = via, Luego = AlLlegar.Parar, VelocidadKmh = Trazado.VelocidadRectaKmh, etapas = 1 }; Patio.Conducir(loco);
            if (mandar?.Invoke(loco) == false) Fuera(t, puesto, antes); return null;
        }

        // Desde el fondo del túnel de llegada hasta el primer desvío, tal como lo recorre un tren al entrar.
        List<Paso> LineaDeLlegada()
        {
            var tunel = TunelDeLlegada; var r = new List<Paso> { new Paso(tunel, tunel.NodoA.Tipo == TipoNodo.Llegada) };
            while (r[r.Count - 1].NodoFinal.Tipo == TipoNodo.Union && Patio.Red.Siguiente(r[r.Count - 1], out var s, out _) && r.All(p => p.Tramo != s.Tramo)) r.Add(s);
            return r;
        }

        // Un tren que se va desaparece cuando está entero bajo tierra o, si es más largo que el túnel, cuando llega al final.
        void QuitarLosQueSeHanIdo(List<Evento> eventos)
        {
            foreach (var v in Patio.Viajes.Where(v => v.SeVa).ToList())
            {
                var c = Patio.CorteDe(v.Locomotora); var o = c.Ocupacion().ToList(); if (!o.Any(x => x.tramo == v.Via)) continue; bool alFinal = v.Via.NodoB.Tipo == TipoNodo.Salida; double Falta(double m) => alFinal ? v.Via.LongitudM - m : m;
                if (o.Count == 1 && Math.Max(Falta(o[0].desde), Falta(o[0].hasta)) < Trazado.BajoTierraM || o.Where(x => x.tramo == v.Via).Min(x => Math.Min(Falta(x.desde), Falta(x.hasta))) < 1) { Patio.Quitar(c); eventos.Add(new Evento(TipoEvento.TrenFuera, Motivo.Ninguno, 0)); }
            }
        }

        /// <summary>El jugador quiere más vagones, o más coches si el pedido es de viajeros. Falso si ya esperan demasiados trenes.</summary>
        public bool PedirTren() { if (ParaPedidos >= EsperaMaxima) return false; if (Pedido.DeViajeros && Pedido.Unidad == null) LleganCoches(Pedido.Lineas.Select(l => l.Coche), CochesDeMas); else if (!Pedido.Grande || !LleganParaElGrande()) LlegaTren(); return true; }

        /// <summary>
        /// Se va el tren que se conduce. Si es el del pedido y está bien, cuenta y llega el siguiente pedido. Una locomotora
        /// sola se puede ir siempre, y un tren de viajeros también. Si algo falla, lo devuelve y no pasa nada más: se corrige y se vuelve a intentar.
        /// Si hay túneles, el tren se va solo hasta el suyo y el jugador vuelve a la de maniobras; para el pedido ya cuenta como que se ha ido.
        /// Cuando el pedido es de viajeros, un tren de coches se revisa como si fuera el suyo; con <paramref name="sinContar"/> se va de todas formas, y no cuenta ni como fallo.
        /// </summary>
        public List<string> DarSalida(bool sinContar = false) => DarSalida(Patio.Conducida, sinContar);
        /// <summary>
        /// Lo mismo con cualquier tren. Si hay túneles, da igual dónde esté: va él solo hasta el de salida, poniendo sus agujas y esperando a quien haga falta. «AlPaso» es
        /// que lo lleva el jugador, y se revisa sin pararlo cuando va a entrar en él.
        /// </summary>
        public List<string> DarSalida(Vehiculo locomotora, bool sinContar = false, bool alPaso = false)
        {
            if (!alPaso && Patio.VelocidadMs > 0 && locomotora == Patio.Conducida) return new List<string> { "El tren tiene que estar parado" };
            if (locomotora == null || locomotora.DeManiobras) return new List<string> { "Sube a la locomotora de línea del tren que va a salir" };
            var tren = Patio.CorteDe(locomotora); if (!alPaso && (Patio.EnMarcha(tren) || Patio.Sola(tren) != null && Trazado.Llegada != null)) return new List<string> { "El tren tiene que estar parado" };
            if (Ocupado(tren) is string no) return new List<string> { no }; bool deCabeza;
            if (Trazado.Llegada == null) Patio.CaminoALaSalida(tren, out deCabeza);
            else if (alPaso) deCabeza = HaciaFuera(tren);
            else if (HastaElTunel(tren, locomotora, out deCabeza) is string mal) return new List<string> { mal };
            bool sola = NoEsDelPedido(tren, sinContar);
            if (!sola)
            {
                // El pedido se cuenta desde el lado por el que sale.
                var faltas = Pedido.Revisar(deCabeza ? tren.Vehiculos.Reverse().ToList() : tren.Vehiculos, Catalogo);
                if (faltas.Count > 0) { RevisionesFallidas++; return faltas; }
            }
            if (Trazado.Llegada == null)
            {
                switch (Patio.CaminoALaSalida(tren))
                {
                    case Motivo.Ninguno: break;
                    case Motivo.Vehiculos: return new List<string> { "Hay vehículos entre el tren y la salida" };
                    case Motivo.Cruce: return new List<string> { "Hay vehículos encima de un cruce entre el tren y la salida" };
                    case Motivo.SinCatenaria: return new List<string> { "Falta catenaria entre el tren y la salida" };
                    default: return new List<string> { "Las agujas no llevan a la salida" };
                }
                var (camino, inicio, _) = Patio.HastaLaSalida(tren);
                if (camino.Select(p => Patio.ReservadoPor(p.Tramo)).Concat(Cruce.EnCamino(camino, inicio, tren.LongitudM, double.MaxValue).Select(x => Patio.ReservadoPor(x.cruce))).FirstOrDefault(l => l != null && !tren.Vehiculos.Contains(l)) is Vehiculo otra) return new List<string> { $"Espera a que pase la {Patio.NombreDe(otra)}, que va sola por el camino de salida" };
            }
            foreach (var q in tren.Vehiculos.SelectMany(v => v.grupos)) if (EstacionDe(q.Origen)?.Pueblo is Cliente de) de.Viajeros += q.Cuantos;      // los que van dentro, a otra ciudad
            if (Trazado.Llegada == null) Patio.Quitar(tren);
            else
            {
                var m = Patio.MarchaDe(locomotora); m.Cortada = false; m.Viaje = new Viaje { Locomotora = locomotora, Via = Linea, Luego = AlLlegar.Parar, SeVa = true, VelocidadKmh = Trazado.VelocidadRectaKmh, etapas = 1 };
                if (tren.Vehiculos.Contains(Patio.Conducida) && Patio.Vehiculos.FirstOrDefault(v => v.DeManiobras) is Vehiculo mia) Patio.Conducir(mia);
            }
            recorridos.RemoveAll(r => tren.Vehiculos.Contains(r.Locomotora));
            if (sola && sinContar && RevisionesFallidas > 0) RevisionesFallidas--;
            if (!sola)
            {
                Estrellas += 1 + (RevisionesFallidas == 0 ? 1 : 0) + (GolpesEnEstePedido == 0 ? 1 : 0);
                PedidosCumplidos++; Pedido = null;
            }
            Preparar();
            return new List<string>();
        }

        // Lo que se puede ir sin mirar el pedido: locomotoras solas y trenes de viajeros, si no son lo que se ha pedido o si el jugador dice que no cuente.
        bool NoEsDelPedido(Corte tren, bool sinContar) => tren.Vehiculos.All(v => v.EsCoche || v.EsLocomotora && !v.DeManiobras)
            && (sinContar || (Pedido.Unidad != null ? !tren.Vehiculos.Any(v => v.FichaId == Pedido.Unidad) : !Pedido.DeViajeros || !tren.Vehiculos.Any(v => v.EsCoche && !v.EsRama)));

        // Por qué no puede ir un tren él solo hasta el túnel de salida, o null; y con qué lado por delante llega. Los que se están moviendo no le estorban: se les espera.
        string HastaElTunel(Corte tren, Vehiculo locomotora, out bool deCabeza)
        {
            deCabeza = false; if (!Trazado.SalidaUnida) return "El túnel de salida no está unido a la playa: tiende su vía en «Construir»";
            var (e, no) = Planificador.Buscar(Patio, locomotora, Linea, Modo.DeFrente, Patio.Cortes.Where(c => c != tren && Patio.Marchas.Any(m => (m.Viaje != null || m.VelocidadMs > 0) && c.Vehiculos.Contains(m.Locomotora))).ToList());
            deCabeza = e?.LlegaDeCabeza ?? HaciaFuera(tren); return e != null ? null : no;
        }
        bool SaleDirecto => Linea.NodoB.Tipo == TipoNodo.Salida;
        // Si de un tren que está en la vía del túnel de salida, aunque sea en parte, lo que está más hacia fuera es la cabeza.
        internal bool HaciaFuera(Corte tren) => tren.Camino.FirstOrDefault(p => p.Tramo == Linea).Directo == SaleDirecto;
        // Lo que hay de lo más adelantado que tiene en ella hasta el final.
        double Falta(Corte tren) => tren.Ocupacion().Where(o => o.tramo == Linea).Min(o => SaleDirecto ? Linea.LongitudM - o.hasta : o.desde);
        /// <summary>Lo que tiene que moverse un tren para llegar al final del túnel de salida, hacia su cabeza si es positivo; null si no está en él.</summary>
        internal double? HastaElFondo(Corte tren) => tren.Camino.All(p => p.Tramo != Linea) ? (double?)null : (HaciaFuera(tren) ? 1 : -1) * Math.Max(0, Falta(tren) - 3);
        /// <summary>Si el tren que lleva el jugador está entrando en el túnel de salida, los metros que le quedan hasta el fondo. Con la de maniobras se puede entrar y volver.</summary>
        internal double? AsomaAlTunel(Marcha m)
        {
            if (Trazado.Llegada == null || m.Locomotora.DeManiobras || m.VelocidadMs <= 0) return null; var tren = Patio.CorteDe(m.Locomotora);
            if (!(HastaElFondo(tren) is double falta) || Math.Abs(falta) > Trazado.LargoDeTunelM || (m.Sentido > 0) == m.Locomotora.Girado == (falta > 0)) return null; return Math.Abs(falta);
        }

        /// <summary>A qué tiene que esperar un tren para moverse porque se está cargando algo o subiendo gente; null si a nada.</summary>
        internal string Ocupado(Corte tren) => !(faenas.FirstOrDefault(f => tren.Vehiculos.Contains(f.Vagon)) is Faena q) ? null : q.Repone != null ? "Espera a que acabe de repostar" : q.Gente ? "Espera a que suba y baje la gente" : "Espera a que acabe la carga";

        // ---- lo que llega

        int ParaPedidos => esperan.Count(t => !t.DeViajeros);

        /// <summary>Si ese pedido es de un tren de viajeros. En un mundo sin pueblo, ninguno.</summary>
        public bool TocanViajeros(int numero) => numero % GeneradorPedidos.CadaCuantos == 0 && (Mundo == null || clientes.Any(c => c.EsPueblo));

        void Preparar()
        {
            double sitio = SitioParaVagones();
            int quiero = Nivel < 3 ? 1 : Nivel < 6 ? 2 : EsperaMaxima;
            // Los trenes de viajeros ya hechos, estén aquí o esperando: ni sus coches ni su locomotora cuentan para los pedidos.
            var suyas = new HashSet<Vehiculo>(Patio.Cortes.Select(c => c.Vehiculos).Where(c => c.Any(v => v.Plazas > 0) && c.Any(v => v.EsLocomotora && !v.DeManiobras)).Concat(esperan.Where(t => t.DeViajeros).Select(t => t.Vehiculos)).SelectMany(c => c));
            var sueltos = Todos.Where(v => v.EsCoche && !suyas.Contains(v)).ToList(); var coches = sueltos.Where(v => !v.EsRama).ToList();
            if (Pedido == null)
            {
                double cabe = Patio.Red.Definicion.Tramos.Where(t => t != Linea && !EsTunel(t)).Select(t => t.LongitudM).DefaultIfEmpty(0).Max() - 20, largo = Math.Min(300, cabe); int numero = PedidosCumplidos + 1;
                if (TocanViajeros(numero) && Mundo != null && GeneradorPedidos.TocaUnidad(numero))
                {
                    // Los más largos, como un AVE, cuando ya se han hecho unos cuantos.
                    var unidades = Catalogo.TrenesViajeros.Where(t => t.Unidad != null && (t.Grupo == "cercanias" || Nivel > 3)).Select(t => t.Unidad).ToList(); Pedido = GeneradorPedidos.DeUnidad(numero, azar.Elegir(unidades), azar);
                }
                else if (TocanViajeros(numero))
                {
                    // Que no sea igual que uno de los trenes de viajeros que se pueden pedir: vendría hecho.
                    int veces = 0; do Pedido = GeneradorPedidos.DeViajeros(numero, Nivel, Catalogo.Coches.Values.Max(c => c.LongitudM), largo, azar); while (VieneHecho(Pedido) && ++veces < 50); Pedido.ConViajeros = Mundo != null;
                    var faltan = Pedido.Lineas.SelectMany(l => Enumerable.Repeat(l.Coche, Math.Max(0, l.Cantidad - coches.Count(l.Vale)))).ToList(); if (faltan.Count > 0) LleganCoches(faltan, CochesDeMas - (coches.Count + faltan.Count - Pedido.Lineas.Sum(l => l.Cantidad)));
                }
                else if (GeneradorPedidos.TocaGrande(numero) && GeneradorPedidos.DeLosGrandes(numero, Nivel, Catalogo, cabe, azar, LasQueSobran(), Disponibles, x => Disponibles.Where(v => !x.Lineas.Any(l => l.Vale(v))).Sum(v => v.LongitudM) <= sitio * SobraConGrande) is Pedido grande) { Pedido = grande; LleganParaElGrande(); }
                else
                {
                    while (ParaPedidos < quiero && SinServicio.Concat(sueltos).Sum(v => v.LongitudM) < sitio || Disponibles.Count() < GeneradorPedidos.VagonesMax(Nivel) || !GeneradorPedidos.Alcanza(Nivel, ComoSiCargados())) LlegaTren();
                    Pedido = GeneradorPedidos.Generar(numero, Nivel, ComoSiCargados(), largo, azar, DeLasZonas());
                }
                GolpesEnEstePedido = 0; RevisionesFallidas = 0;
            }
            // La unidad que se pide viene de fuera, y si se ha ido sin contar, viene otra.
            if (Pedido.Unidad != null) { if (!Todos.Any(v => v.FichaId == Pedido.Unidad)) Llega(Catalogo.TrenesViajeros.First(t => t.Unidad == Pedido.Unidad)); return; }
            // Siempre tiene que haber una locomotora que pueda con el pedido. Con uno grande, entre dos.
            var deLinea = Todos.Where(v => v.EsLocomotora && !v.Locomotora.EsUnidad && !v.DeManiobras && !suyas.Contains(v)).Select(v => v.Locomotora).ToList();
            if (Pedido.Grande) for (int i = 0; i < 2 && deLinea.Select(Arrastra).OrderByDescending(t => t).Take(2).Sum() < GeneradorPedidos.Medidas(Pedido, Catalogo).masaT; i++) { var otra = NuevaLocomotora(); deLinea.Add(otra.Locomotora); esperan.Add(new TrenEntrante { Numero = siguienteTren++, Vehiculos = { otra } }); }
            else if (!deLinea.Any(Puede)) esperan.Add(new TrenEntrante { Numero = siguienteTren++, Vehiculos = { NuevaLocomotora() } });
        }

        bool VieneHecho(Pedido p) => p.Orden == OrdenPedido.Libre && Catalogo.TrenesViajeros.Any(t => t.Coches.Count == p.Lineas.Sum(l => l.Cantidad) && p.Lineas.All(l => t.Coches.Count(c => Catalogo.Remolque(c).TipoDeCoche == l.Coche) == l.Cantidad));

        // Esos coches y alguno de más, mezclados, para que haya que elegirlos.
        void LleganCoches(IEnumerable<string> hacenFalta, int deMas)
        {
            var tren = new TrenEntrante { Numero = siguienteTren++, DeCoches = true, Vehiculos = { NuevaLocomotora() } };
            var tipos = hacenFalta.ToList(); bool deNoche = tipos.Contains("literas") || tipos.Contains("camas"); for (; deMas > 0; deMas--) tipos.Add(azar.Elegir(deNoche ? new[] { "segunda", "primera", "literas", "camas" } : new[] { "segunda", "segunda", "primera", "cafeteria" }));
            var vienen = new List<Vehiculo>(); double largo = tren.LongitudM;
            foreach (string tipo in tipos)
            {
                var coche = Vehiculo.SinCarga(NuevoId(), azar.Elegir(Catalogo.Coches.Values.Where(c => c.TipoDeCoche == tipo).ToList()), azar.Entre(0, 1) == 1); if (largo + coche.LongitudM > TrenMaximoM) break;
                vienen.Add(coche); largo += coche.LongitudM;
            }
            azar.Barajar(vienen); tren.Vehiculos.AddRange(vienen); esperan.Add(tren);
        }

        // Las mercancías de los vagones que ya hay, primero las que más ocupan, y luego las de las zonas: un pedido grande se lleva lo que ha ido sobrando, y así cabe el resto.
        List<string> LasQueSobran() => Disponibles.Where(v => v.Mercancia != null).GroupBy(v => (v.Mercancia, v.Subtipo)).OrderByDescending(g => g.Sum(v => v.LongitudM)).Select(g => g.Key.Mercancia).Concat(DeLasZonas()).Distinct().ToList();

        // Los vagones que faltan para un pedido grande, repartidos en trenes. Los de cada mercancía vienen seguidos y en el orden del pedido, para que no haya que guardar
        // tantos mientras se forma. En la mitad de los trenes hay uno que no se ha pedido. Falso si no falta ninguno.
        bool LleganParaElGrande()
        {
            var vienen = new List<Vehiculo>();
            foreach (var l in Pedido.Lineas)
                for (int i = l.Cantidad - Disponibles.Count(l.Vale); i > 0; i--)
                {
                    var (ficha, lleva) = azar.Elegir(GeneradorPedidos.LosLargos(Catalogo, l.Mercancia).Select(f => (f, lleva: Cargador.Elegir(f, l.Mercancia, l.Subtipo, Catalogo, azar))).Where(x => x.lleva != null).ToList());
                    vienen.Add(Vehiculo.Nuevo(NuevoId(), ficha, lleva.Mercancia, lleva.Subtipo, lleva.MasaT, lleva.Cargas, azar.Entre(0, 1) == 1));
                }
            if (vienen.Count == 0) return false; var otras = DeLinea.SelectMany(v => v.Mercancias).Distinct().Where(m => Pedido.Lineas.All(l => l.Mercancia != m)).ToList();
            for (int i = 0; i < vienen.Count;)
            {
                Vehiculo suelto = null; bool conOtro = azar.Entre(0, 1) == 0; while (conOtro && suelto == null) { string m = azar.Elegir(otras); suelto = Cargador.Cargar(NuevoId(), azar.Elegir(DeLinea.Where(v => v.Mercancias.Contains(m)).ToList()), m, Catalogo, azar); }
                var tren = new TrenEntrante { Numero = siguienteTren++, Vehiculos = { NuevaLocomotora() } }; double largo = tren.LongitudM + (suelto?.LongitudM ?? 0); int desde = i;
                while (i < vienen.Count && (i == desde || largo + vienen[i].LongitudM <= TrenMaximoM)) { tren.Vehiculos.Add(vienen[i]); largo += vienen[i++].LongitudM; }
                if (conOtro) tren.Vehiculos.Insert(azar.Entre(1, tren.Vehiculos.Count), suelto); esperan.Add(tren);
            }
            return true;
        }

        static double Arrastra(FichaLocomotora l) => Fisica.MasaMaxRemolcadaT(l, GeneradorPedidos.RampaMaxima);
        // Las que llegan pueden solas con el pedido o, si es de los grandes, con la mitad.
        bool Puede(FichaLocomotora l) => Arrastra(l) >= (Pedido?.Grande == true ? Math.Max(GeneradorPedidos.MasaMaxT(Nivel), GeneradorPedidos.Medidas(Pedido, Catalogo).masaT / 2) : GeneradorPedidos.MasaMaxT(Nivel));

        // Llegan mirando a la playa. Para un pedido grande vienen, si las hay, de las que no pueden solas con él ni aunque pese algo menos de lo previsto: así suele haber que poner dos.
        Vehiculo NuevaLocomotora()
        {
            var pueden = Catalogo.Locomotoras.Values.Where(Puede).ToList(); if (Pedido?.Grande == true) { double masa = GeneradorPedidos.Medidas(Pedido, Catalogo).masaT; var justas = pueden.Where(l => Fisica.MasaMaxRemolcadaT(l, Pedido.RampaMilesimas) < 0.8 * masa).ToList(); if (justas.Count > 0) pueden = justas; }
            return Vehiculo.Nueva(NuevoId(), azar.Elegir(pueden), false, true);
        }

        double SitioParaVagones()
        {
            // Sin contar la línea, las curvas, las vías de los edificios que cargan, las de las estaciones ni las dos más largas, que hacen falta para moverse y para formar el tren. La vía larga, si la hay, tampoco: es para los trenes grandes.
            var conEdificio = new HashSet<Tramo>(Cargaderos.SelectMany(o => Patio.Red.Definicion.Tramos.Where(t => Corte.MetrosHasta(new[] { new Paso(t, true) }, 0, o.X, o.Fila).HasValue)).Concat(Estaciones.Where(e => e.Sirve).Select(e => e.Via)));
            var vias = Patio.Red.Definicion.Tramos.Where(t => t != Linea && !EsTunel(t) && t.Id != "via_llegada" && t.Id != "via_salida" && t.Id != "fondo" && t.Id != "fondo2" && t.Piezas[0].Curva == null && !conEdificio.Contains(t)).Select(t => t.LongitudM).OrderByDescending(l => l).ToList();
            return vias.Skip(vias.Count > 0 && vias[0] >= GeneradorPedidos.LargoMaxM ? 3 : 2).Sum() * Ocupacion;
        }

        List<string> DeLasZonas() => Mundo == null ? new List<string>() : Mundo.Zonas.SelectMany(z => Catalogo.Mundo.Zona(z.Tipo).Mercancias).ToList();

        void LlegaTren()
        {
            var tren = new TrenEntrante { Numero = siguienteTren++, Vehiculos = { NuevaLocomotora() } };
            // Primero las mercancías que ya hay en la playa y, si faltan hasta completar el surtido, otras nuevas.
            var otras = DeLinea.SelectMany(v => v.Mercancias).Distinct().ToList(); azar.Barajar(otras);
            // En un mundo, lo que dan sus zonas va por delante: todos los trenes traen algo de ellas.
            var suyas = DeLasZonas(); otras = otras.OrderBy(m => suyas.Contains(m) ? 0 : 1).ToList();
            // Los que están por cargar también cuentan: si no, vendrían siempre mercancías nuevas y sobrarían vagones.
            var hay = Mundo == null ? Vagones.Where(v => !v.Vacio && !v.Vagon.SoloAPeticion) : ComoSiCargados(); var surtido = hay.GroupBy(v => v.Mercancia).OrderByDescending(g => g.Count()).Select(g => g.Key).Take(Surtido - 1).Union(otras).Take(Surtido).ToList();
            azar.Barajar(surtido); var mercancias = surtido.OrderBy(m => suyas.Contains(m) ? 0 : 1).ToList();
            // Si con lo que hay no salen tantas mercancías como pide el nivel, detrás de la primera van las nuevas. Si no, seguirían viniendo trenes de lo mismo hasta que saliera alguna.
            var tengo = hay.Select(v => v.Mercancia).Distinct().ToList(); if (Mundo != null && tengo.Count < GeneradorPedidos.Mercancias(Nivel)) mercancias = mercancias.Take(1).Concat(otras.Where(m => !tengo.Contains(m) && !suyas.Contains(m)).Take(2)).Concat(mercancias.Skip(1)).Distinct().ToList();
            mercancias = mercancias.Take(azar.Entre(2, 4)).ToList();
            var vacias = LlegaranVacios(mercancias);
            int cuantos = azar.Entre(4 + Nivel / 2, 6 + Nivel / 2); var vagones = new List<Vehiculo>(); double largo = tren.LongitudM;
            string mercancia = null; var traen = new List<string>();
            while (vagones.Count < cuantos)
            {
                // La mitad de las veces toca la más escasa de este tren.
                mercancia = azar.Entre(0, 1) == 0 ? azar.Elegir(mercancias) : mercancias.OrderBy(m => traen.Count(x => x == m)).First();
                var vagon = Cargador.Cargar(NuevoId(), azar.Elegir(DeLinea.Where(v => v.Mercancias.Contains(mercancia)).ToList()), mercancia, Catalogo, azar);
                if (vagon == null) continue;
                if (vacias.Contains(mercancia)) vagon.Vaciar();
                if (largo + vagon.LongitudM > TrenMaximoM) break;
                vagones.Add(vagon); if (suyas.Count > 0 || !vagon.Vacio) traen.Add(mercancia); largo += vagon.LongitudM;
            }
            azar.Barajar(vagones); tren.Vehiculos.AddRange(vagones); esperan.Add(tren);
        }

        // ---- construir

        /// <summary>
        /// Cambia las vías por otras, con todo lo que hay encima en su sitio. Devuelve por qué no se puede, o null.
        /// Lo que no se puede es tocar una vía que tiene un vehículo encima, ni el camino de un tren que va solo. Los que van solos siguen su viaje.
        /// </summary>
        public string Construir(Trazado nuevo)
        {
            if (Patio.AMano) return "Primero para el tren";
            nuevo = nuevo.ConRelieve(Mundo?.Relieve); string error = nuevo.Error(); if (error != null) return error;
            error = EdificiosEnUso(nuevo); if (error != null) return error;
            var red = new Red(nuevo.Compilar()); var antes = Trazado.ConPuentes().Uniones(); var ahora = nuevo.ConPuentes().Uniones();
            var donde = new Dictionary<Pieza, (Tramo tramo, double desde)>();
            foreach (var t in red.Definicion.Tramos) { double s = 0; foreach (var z in t.Piezas) { donde.Add(z, (t, s)); s += z.LargoM; } }

            // El mismo camino en las vías nuevas, o null si alguna de sus piezas ya no está o se une de otra forma.
            bool Igual((int, int) p) => new HashSet<Pieza>(antes[p].Todas.Select(x => x.Pieza)).SetEquals(ahora[p].Todas.Select(x => x.Pieza));
            List<Paso> Mismo(List<(Pieza pieza, bool directo)> piezas)
            {
                if (piezas.Any(z => !donde.ContainsKey(z.pieza)) || piezas.Skip(1).Any(z => !Igual(z.directo ? z.pieza.Inicio : z.pieza.Fin))) return null;
                var camino = new List<Paso>();
                foreach (var (z, directo) in piezas) { var t = donde[z].tramo; if (camino.Count == 0 || camino[camino.Count - 1].Tramo != t) camino.Add(new Paso(t, directo)); }
                return camino;
            }

            var cortes = new List<Corte>();
            foreach (var c in Patio.Cortes)
            {
                var (piezas, metros) = c.Pisadas(); var camino = Mismo(piezas); if (camino == null) return "Hay un vehículo encima de esa vía";
                var (primera, alDerecho) = piezas[0]; var (tramo, desde) = donde[primera];
                cortes.Add(new Corte(c.Vehiculos, camino, (alDerecho ? desde : tramo.LongitudM - desde - primera.LargoM) + metros));
            }
            // Al bajar una vía que pasaba por encima, los que estén uno sobre otro se quedarían en el mismo sitio.
            if (red.Definicion.Cruces.Any(x => !Patio.Red.Definicion.Cruces.Any(y => Math.Abs(x.PorUna.X - y.PorUna.X) + Math.Abs(x.PorUna.Z - y.PorUna.Z) < 1) && cortes.Any(c => x.Pisa(c, false)) && cortes.Any(c => x.Pisa(c, true)))) return "Hay vehículos en las dos vías, justo donde se cruzan";
            var caminos = new List<(Marcha m, List<Paso> camino)>();
            foreach (var m in Patio.Marchas)
            {
                var camino = Mismo(m.Camino.SelectMany(p => p.Piezas.Select(z => (z, p.Directo))).ToList()); if (camino == null) return $"Por ahí va a pasar la {Patio.NombreDe(m.Locomotora)}";
                caminos.Add((m, camino));
            }
            foreach (var (m, camino) in caminos)
            {
                m.Camino.Clear(); m.Camino.AddRange(camino); var luego = m.Despues.SelectMany(t => t.Piezas).Where(donde.ContainsKey).Select(z => donde[z].tramo).ToList(); m.Despues.Clear(); m.Despues.UnionWith(luego);
            }
            foreach (var n in red.Nodos.Values) n.ADesviada = n.Tipo == TipoNodo.Desvio && Patio.Red.Nodos.TryGetValue(n.Id, out var viejo) && viejo.ADesviada;
            var deAntes = Patio; Trazado = nuevo; Patio = new Patio(red) { EchanArena = gastan };
            foreach (var c in cortes) Patio.Reponer(c);
            Patio.Traer(deAntes); foreach (var (m, _) in caminos) Patio.RehacerCruces(m);
            // La misma vía de antes: si se ha partido, el trozo con el cargadero o el que conserva el nombre. Si ya no está, se queda la vieja y el tren se parará.
            Tramo Ahora(Tramo via, AlLlegar luego)
            {
                var trozos = via.Piezas.Where(donde.ContainsKey).Select(z => donde[z].tramo).Distinct().Where(t => t.Nombre != null).ToList();
                return (luego == AlLlegar.Cargar || luego == AlLlegar.Vaciar ? trozos.FirstOrDefault(t => CargaderosEn(t).Any()) : luego == AlLlegar.Repostar ? trozos.FirstOrDefault(t => TomasEn(t).Any()) : null) ?? trozos.FirstOrDefault(t => t.Nombre == via.Nombre) ?? trozos.FirstOrDefault() ?? via;
            }
            Tramo DeEstacion(string id, Tramo via) => EstacionDe(id)?.Via ?? via;
            foreach (var r in recorridos) foreach (var x in r.Paradas) x.Via = x.Estacion != null ? DeEstacion(x.Estacion, x.Via) : Ahora(x.Via, x.Luego);
            foreach (var v in Patio.Viajes) v.Via = v.Recorrido?.Ahora.Via ?? (v.Estacion != null ? DeEstacion(v.Estacion, v.Via) : Ahora(v.Via, v.Luego));
            return null;
        }

        // ---- guardar y cargar

        public string Guardar() => Json.Escribir(new Guardado
        {
            Version = VersionGuardado, Azar = azar.Estado.ToString(), SiguienteId = siguienteId, SiguienteTren = siguienteTren, Pedido = Pedido,
            PedidosCumplidos = PedidosCumplidos, Estrellas = Estrellas, Golpes = GolpesEnEstePedido, RevisionesFallidas = RevisionesFallidas,
            Trazado = Trazado.AJson(), Mundo = Mundo, Conducida = Patio.Conducida?.Id,
            Viajes = !Patio.Viajes.Any() ? null : Patio.Viajes.Select(v => new ViajeGuardado { Locomotora = v.Locomotora.Id, Via = v.Via.Id, Luego = v.Luego, Mercancia = v.Mercancia, Subtipo = v.Subtipo, Estacion = v.Estacion, VelocidadKmh = v.VelocidadKmh, DelRecorrido = v.Recorrido != null, SeVa = v.SeVa, YSale = v.YSale, Hechos = v.hechos }).ToList(),
            Recorridos = recorridos.Count == 0 ? null : recorridos.Select(r => new RecorridoGuardado { Locomotora = r.Locomotora.Id, Paradas = r.Paradas.Select(x => new ParadaGuardada { Via = x.Via.Id, Luego = x.Luego, Mercancia = x.Mercancia, Subtipo = x.Subtipo, Estacion = x.Estacion }).ToList(), Indice = r.Indice, Vueltas = r.Vueltas, LlevadoT = r.LlevadoT, Viajeros = r.Viajeros, VelocidadKmh = r.VelocidadKmh, Parado = r.Parado }).ToList(),
            Desviadas = Patio.Red.Definicion.Nodos.Where(n => n.ADesviada).Select(n => n.Id).ToList(),
            Cortes = Patio.Cortes.Select(c => new CorteGuardado { InicioM = c.InicioM, Camino = c.Camino.Select(p => p.ToString()).ToList(), Vehiculos = c.Vehiculos.Select(VehiculoGuardado.De).ToList() }).ToList(),
            Faenas = faenas.Count == 0 ? null : faenas.Select(f => new FaenaGuardada { Edificio = IndiceDe(f.Edificio), Vagon = f.Vagon.Id, Contenido = f.Contenido, Repone = f.Repone?.ToList(), FaltaS = f.FaltaS, TotalS = f.TotalS, DesvioM = f.DesvioM }).ToList(),
            Pueblos = clientes.Count == 0 ? null : clientes.Select(c => new ClienteGuardado { X = c.Zona.X, Fila = c.Zona.Fila, Viajeros = c.Viajeros, Pide = c.Pide, PideVagones = c.PideVagones, Llevados = c.Llevados, Guarda = c.guarda, PedidosCumplidos = c.PedidosCumplidos }).ToList(),
            Gente = Estaciones.Count == 0 ? null : Estaciones.Select(x => x.gente).ToList(),
            Guardadas = guardadas.Count == 0 ? null : guardadas.Select(g => new LocomotoraGuardada { Cochera = IndiceDe(g.cochera), Locomotora = VehiculoGuardado.De(g.locomotora) }).ToList(),
            Esperan = esperan.Select(t => new TrenGuardado { Numero = t.Numero, DeCoches = t.DeCoches, Vehiculos = t.Vehiculos.Select(VehiculoGuardado.De).ToList() }).ToList(),
        });

        /// <summary>Sigue una partida guardada. Un tren que estuviera en marcha queda parado, y los que iban solos vuelven a salir.</summary>
        public static Partida Cargar(Catalogo cat, string json)
        {
            var g = Json.Leer<Guardado>(json); foreach (var b in g.Mundo?.Relieve?.Bocas ?? new List<Boca>()) b.LargoM = Trazado.LargoDeTunelM;
            if (g.Version != VersionGuardado) throw new NotSupportedException($"Partida guardada con la versión {g.Version}");
            var p = new Partida(cat, Trazado.DesdeJson(g.Trazado, cat.Construcciones), new Azar(ulong.Parse(g.Azar)), g.Mundo)
            { siguienteId = g.SiguienteId, siguienteTren = g.SiguienteTren, Pedido = g.Pedido, PedidosCumplidos = g.PedidosCumplidos, Estrellas = g.Estrellas, GolpesEnEstePedido = g.Golpes, RevisionesFallidas = g.RevisionesFallidas };
            var red = p.Patio.Red;
            foreach (var n in red.Nodos.Values) n.ADesviada = g.Desviadas.Contains(n.Id);
            foreach (var c in g.Cortes) p.Patio.Reponer(new Corte(c.Vehiculos.Select(v => v.Hacer(cat)), c.Camino.Select(s => new Paso(red.Tramos[s.Substring(0, s.Length - 1)], s.EndsWith(">"))), c.InicioM));
            foreach (var t in g.Esperan) p.esperan.Add(new TrenEntrante { Numero = t.Numero, DeCoches = t.DeCoches, Vehiculos = t.Vehiculos.Select(v => v.Hacer(cat)).ToList() });
            foreach (var f in g.Faenas ?? new List<FaenaGuardada>()) p.faenas.Add(new Faena { Edificio = p.Trazado.Objetos[f.Edificio], Vagon = p.Patio.Vehiculos.First(v => v.Id == f.Vagon), Contenido = f.Contenido, Repone = f.Repone, FaltaS = f.FaltaS, DesvioM = f.DesvioM, TotalS = f.TotalS > 0 ? f.TotalS : p.Trazado.Ficha(p.Trazado.Objetos[f.Edificio]).Carga.Segundos });
            foreach (var x in g.Pueblos ?? new List<ClienteGuardado>())
            {
                if (!(p.clientes.FirstOrDefault(q => q.Zona.X == x.X && q.Zona.Fila == x.Fila) is Cliente c)) continue;
                c.Viajeros = x.Viajeros; c.PedidosCumplidos = x.PedidosCumplidos; if (x.Pide != null) { c.Pide = x.Pide; c.PideVagones = x.PideVagones; }
                foreach (var k in x.Guarda ?? new Dictionary<string, int>()) c.guarda[k.Key] = k.Value; if (x.Guarda == null && x.Pide != null) c.guarda[x.Pide] = x.Llevados;
            }
            foreach (var x in g.Gente ?? new List<Gente>()) p.gente[x.Id] = x;
            foreach (var l in g.Guardadas ?? new List<LocomotoraGuardada>()) p.guardadas.Add((p.Trazado.Objetos[l.Cochera], l.Locomotora.Hacer(cat)));
            // De un recorrido que pasaba por una vía que ya no está, no se puede saber por dónde seguía: se olvida.
            foreach (var r in g.Recorridos ?? new List<RecorridoGuardado>())
                if (r.Paradas.All(x => red.Tramos.ContainsKey(x.Via)) && p.Todos.FirstOrDefault(x => x.Id == r.Locomotora) is Vehiculo l)
                    p.recorridos.Add(new Recorrido { Locomotora = l, Paradas = r.Paradas.Select(x => x.Estacion != null ? new Parada(red.Tramos[x.Via], x.Estacion) : new Parada(red.Tramos[x.Via], x.Luego, x.Mercancia, x.Subtipo)).ToList(), Indice = r.Indice, Vueltas = r.Vueltas, LlevadoT = r.LlevadoT, Viajeros = r.Viajeros, VelocidadKmh = r.VelocidadKmh, Parado = r.Parado });
            foreach (var v in g.Viajes ?? new List<ViajeGuardado>())
            {
                if (!red.Tramos.TryGetValue(v.Via, out var via) || !(p.Patio.Vehiculos.FirstOrDefault(x => x.Id == v.Locomotora) is Vehiculo l)) continue;
                var r = v.DelRecorrido ? p.RecorridoDe(l) : null; if (v.DelRecorrido && r == null) continue;
                p.Patio.MarchaDe(l).Viaje = r != null ? Viaje.De(r) : new Viaje { Locomotora = l, Via = via, Luego = v.Luego, Mercancia = v.Mercancia, Subtipo = v.Subtipo, Estacion = v.Estacion, VelocidadKmh = v.VelocidadKmh, SeVa = v.SeVa, YSale = v.YSale, etapas = 1 }; p.Patio.MarchaDe(l).Viaje.hechos = v.Hechos;
            }
            if (g.Conducida != null) p.Patio.Conducir(p.Patio.Vehiculos.First(v => v.Id == g.Conducida));
            var largos = p.Trazado.ConTunelesLargos(); if (largos != p.Trazado) p.Construir(largos);
            return p;
        }

        sealed class Guardado
        {
            public int Version, SiguienteId, SiguienteTren, PedidosCumplidos, Estrellas, Golpes, RevisionesFallidas;
            public string Azar, Trazado, Conducida;
            public Pedido Pedido;
            public Mundo Mundo;
            public List<string> Desviadas;
            public List<CorteGuardado> Cortes;
            public List<TrenGuardado> Esperan;
            public List<FaenaGuardada> Faenas;
            public List<LocomotoraGuardada> Guardadas;
            public List<ViajeGuardado> Viajes;
            public List<RecorridoGuardado> Recorridos;
            /// <summary>Todas las zonas. Se llama así porque al principio solo pedían los pueblos.</summary>
            public List<ClienteGuardado> Pueblos;
            public List<Gente> Gente;
        }
        // «Llevados» también está en «Guarda», que falta en las partidas en las que solo se contaba lo que se estaba pidiendo.
        sealed class ClienteGuardado { public int X, Fila, Viajeros, PideVagones, Llevados, PedidosCumplidos; public string Pide; public Dictionary<string, int> Guarda; }
        sealed class ViajeGuardado { public string Locomotora, Via, Mercancia, Subtipo, Estacion; public AlLlegar Luego; public double VelocidadKmh; public bool DelRecorrido, SeVa, YSale; public int Hechos; }
        sealed class RecorridoGuardado { public string Locomotora, Parado; public List<ParadaGuardada> Paradas; public int Indice, Vueltas, Viajeros; public double LlevadoT, VelocidadKmh; }
        sealed class ParadaGuardada { public string Via, Mercancia, Subtipo, Estacion; public AlLlegar Luego; }
        sealed class FaenaGuardada { public int Edificio; public string Vagon; public Contenido Contenido; public List<string> Repone; public double FaltaS, TotalS, DesvioM; }
        sealed class LocomotoraGuardada { public int Cochera; public VehiculoGuardado Locomotora; }
        sealed class CorteGuardado { public double InicioM; public List<string> Camino; public List<VehiculoGuardado> Vehiculos; }
        sealed class TrenGuardado { public int Numero; public bool DeCoches; public List<VehiculoGuardado> Vehiculos; }
        sealed class VehiculoGuardado
        {
            public string Id, Ficha, Mercancia, Subtipo; public bool DeManiobras, Girado; public double MasaCargaT; public List<string> Cargas; public List<Grupo> Viajeros;
            /// <summary>Solo si le falta algo: sin esto, va llena.</summary>
            public Dictionary<string, double> Depositos;
            public static VehiculoGuardado De(Vehiculo v) => new VehiculoGuardado { Id = v.Id, Ficha = v.FichaId, DeManiobras = v.DeManiobras, Girado = v.Girado, Mercancia = v.Mercancia, Subtipo = v.Subtipo, MasaCargaT = v.MasaCargaT, Cargas = v.Cargas.ToList(), Viajeros = v.grupos.Count == 0 ? null : v.grupos, Depositos = v.Depositos.All(d => d.Value >= 1) ? null : v.Depositos.ToDictionary(d => d.Key, d => d.Value) };
            public Vehiculo Hacer(Catalogo cat) { var v = Vacio(cat); if (Viajeros != null) v.grupos.AddRange(Viajeros); if (Depositos != null) foreach (var d in Depositos) v.Poner(d.Key, d.Value); return v; }
            Vehiculo Vacio(Catalogo cat) => cat.Unidades.TryGetValue(Ficha, out var u) ? Vehiculo.Nueva(Id, u, false, Girado) : cat.Coches.TryGetValue(Ficha, out var c) || cat.Ramas.TryGetValue(Ficha, out c) ? Vehiculo.SinCarga(Id, c, Girado) : cat.Locomotoras.TryGetValue(Ficha, out var l) ? Vehiculo.Nueva(Id, l, DeManiobras, Girado) : Mercancia == null ? Vehiculo.SinCarga(Id, cat.Vagones[Ficha], Girado) : Vehiculo.Nuevo(Id, cat.Vagones[Ficha], Mercancia, Subtipo, MasaCargaT, Cargas, Girado);
        }
    }
}
