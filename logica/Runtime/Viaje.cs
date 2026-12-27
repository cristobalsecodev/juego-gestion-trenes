using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>Qué hace un tren al llegar a la vía a la que se le ha mandado.</summary>
    public enum AlLlegar
    {
        Parar, Enganchar, Soltar, Cargar, Vaciar,
        /// <summary>Para en el andén de una estación, y sube y baja la gente.</summary>
        Viajeros,
        /// <summary>Llena los depósitos de la locomotora en las tomas que haya en la vía.</summary>
        Repostar,
    }

    /// <summary>Un tren que va solo a una vía. Lo lleva el <see cref="Conductor"/>.</summary>
    public sealed class Viaje
    {
        public Vehiculo Locomotora { get; internal set; }
        /// <summary>La vía de destino.</summary>
        public Tramo Via { get; internal set; }
        public AlLlegar Luego { get; internal set; }
        /// <summary>Se va del mapa: ya no se le puede mandar nada, y desaparece al meterse en el túnel.</summary>
        public bool SeVa { get; internal set; }
        /// <summary>Cuando acabe lo que va a hacer en una estación, se le da la salida.</summary>
        public bool YSale { get; internal set; }
        /// <summary>Lo que carga o vacía allí; null si vale cualquier cosa. Si puede elegir, mejor lo que después pueda vaciar.</summary>
        public string Mercancia { get; internal set; }
        public string Subtipo { get; internal set; }
        internal HashSet<string> mejor;
        /// <summary>La estación a la que va, si es para llevar viajeros, y cómo se llama; null en los demás.</summary>
        public string Estacion { get; internal set; }
        internal string nombreEstacion;
        /// <summary>El nombre de a donde va: el de la estación o el de la vía.</summary>
        public string Donde => nombreEstacion ?? Via.Nombre ?? "su vía";
        /// <summary>Los que han bajado y subido al llegar.</summary>
        internal int bajan, suben;
        /// <summary>El recorrido del que es parte, o null si es un viaje suelto.</summary>
        public Recorrido Recorrido { get; internal set; }
        /// <summary>Ya ha llegado y está cargando o vaciando sus vagones, o moviéndose para poner el siguiente en su sitio.</summary>
        public bool Trabajando { get; internal set; }
        /// <summary>El de la parada que le toca a un recorrido.</summary>
        internal static Viaje De(Recorrido r) => new Viaje { Locomotora = r.Locomotora, Recorrido = r, Via = r.Ahora.Via, Luego = r.Ahora.Luego, Mercancia = r.Ahora.Mercancia, Subtipo = r.Ahora.Subtipo, Estacion = r.Ahora.Estacion, VelocidadKmh = r.VelocidadKmh, etapas = 1 };
        internal bool EnCargadero => Luego == AlLlegar.Cargar || Luego == AlLlegar.Vaciar;
        /// <summary>Al llegar tiene que ponerse en un sitio concreto y esperar a que acaben.</summary>
        internal bool ConTrabajo => EnCargadero || Luego == AlLlegar.Viajeros || Luego == AlLlegar.Repostar;
        /// <summary>Los vagones que ha cargado o vaciado ya, y las veces que se ha movido para ponerlos en su sitio.</summary>
        internal int hechos, recolocado;
        public int Hechos => hechos;
        /// <summary>Los que va a cargar o vaciar en total, con los que ya ha hecho.</summary>
        public int DeCuantos { get; internal set; }
        /// <summary>Hacia qué lado de la pantalla ha salido en esta etapa: 1 a la derecha, -1 a la izquierda, 0 si aún no ha salido.</summary>
        public int Hacia { get; internal set; }
        /// <summary>A la que va. Se puede cambiar por el camino.</summary>
        public double VelocidadKmh = 30;
        /// <summary>A qué está esperando para salir o para seguir, o null si no espera.</summary>
        public string Espera { get; internal set; }
        /// <summary>De quién es el turno mientras espera, y las vías por las que pasaría si no hubiera nadie.</summary>
        internal List<Vehiculo> aQuien = new List<Vehiculo>(); internal HashSet<IReservable> quiere = new HashSet<IReservable>();
        /// <summary>La vía a la que se aparta un momento para dejar pasar a otro, y cuántas veces lo ha hecho.</summary>
        public Tramo Aparte => aparte; internal Tramo aparte; internal int apartes;
        /// <summary>«parando»: ya no va a ningún sitio, solo le falta frenar.</summary>
        internal bool frenando, parando;
        /// <summary>Se le ha dicho que pare y está frenando.</summary>
        public bool Parando => parando;
        /// <summary>«mirarS» es lo que falta para volver a buscar camino, mientras espera.</summary>
        internal Etapa etapa; internal double desdeM, paradoS, mirarS; internal int etapas, vehiculos;
    }

    /// <summary>Un trozo de viaje sin cambiar de sentido.</summary>
    internal sealed class Etapa
    {
        /// <summary>Si avanza hacia la cabeza del tren, tal como está al planearla, o hacia la cola.</summary>
        public bool DeCabeza;
        public double MetrosM;
        /// <summary>Con ella se llega. Si no, acaba al dejar atrás una aguja, para volver por la otra rama.</summary>
        public bool Ultima;
        public readonly List<(string desvio, bool aDesviada)> Agujas = new List<(string, bool)>();
        /// <summary>Por dónde va, desde su cola, y las vías que le harán falta en las etapas que vengan detrás.</summary>
        public List<Paso> Camino; public readonly HashSet<Tramo> Despues = new HashSet<Tramo>();
        /// <summary>Lo que cuesta el viaje entero, en metros más lo que se suma por cada vuelta.</summary>
        public double Coste;
        /// <summary>En la vía de destino no hay sitio para el tren entero.</summary>
        public bool NoCabe;
        /// <summary>Si suelta allí los vagones, la locomotora se queda encerrada detrás de ellos. Al enganchar, que se quedará después, por hacerlo por el lado malo.</summary>
        public bool Encerrada;
        /// <summary>Si al llegar al final del viaje va por delante la cabeza del tren, tal como está al planearla, o la cola.</summary>
        public bool LlegaDeCabeza;
        /// <summary>Los cruces por los que pasa, y si se queda encima. Y todos los de las vías de después.</summary>
        public List<(Cruce cruce, double entra, double libre)> Cruces = new List<(Cruce, double, double)>();
        public IEnumerable<Cruce> CrucesDespues => Despues.SelectMany(t => t.Cruces).Select(x => x.cruce).Distinct();
        public IEnumerable<Cruce> Encima => Ultima ? Cruces.Where(x => x.libre > MetrosM).Select(x => x.cruce) : Enumerable.Empty<Cruce>();
        public IEnumerable<IReservable> Todas => Camino.Select(p => (IReservable)p.Tramo).Concat(Despues).Concat(Cruces.Select(x => x.cruce)).Concat(CrucesDespues);
    }

    /// <summary>Lo que se busca al planear un viaje, además de llegar.</summary>
    [Flags]
    internal enum Modo
    {
        Parar = 0, Enganchar = 1,
        /// <summary>Solo vale enganchar vagones sueltos, no un tren con su locomotora.</summary>
        SoloVagones = 2,
        /// <summary>Mejor entrar empujando, para que la locomotora pueda salir después de soltar los vagones.</summary>
        SinEncerrarse = 4,
        /// <summary>Mejor llegar por ese extremo de la vía, para que la locomotora quede del lado que hará falta después.</summary>
        DesdeA = 8, DesdeB = 16,
        /// <summary>Hay que llegar con una locomotora de línea por delante, si hay alguna manera. Es como se va un tren.</summary>
        DeFrente = 32,
    }

    /// <summary>
    /// Busca cómo llevar un tren a una vía sin tocar nada por el camino. A diferencia de <see cref="Ruta"/>, que solo dice qué agujas
    /// poner, comprueba que el tren cabe donde tiene que dar la vuelta. Solo hace falta la primera etapa: al acabarla se vuelve a
    /// buscar desde donde haya quedado el tren. A qué trenes hay que esperar lo decide <see cref="Turnos"/>.
    /// </summary>
    internal sealed class Planificador
    {
        /// <summary>Lo que se deja entre la cola y la aguja antes de volver, y entre el tren y lo que tenga delante al llegar.</summary>
        const double TrasAgujaM = 3, AntesDeVagonesM = 1, AntesDelFinalM = 2;
        /// <summary>Desde un desvío, lo que tarda la vía de al lado en quedar bastante separada. Si hay sitio, se para más atrás.</summary>
        const double LibreDeDesvioM = 40;
        /// <summary>Cada cambio de sentido cuenta como estos metros de más, llegar a una vía donde no se cabe, como estos otros, y quedarse encerrado, como los últimos.</summary>
        const double CosteVueltaM = 300, CosteNoCabeM = 3000, CosteEncerradaM = 2000, CosteDeEspaldasM = 1e5;
        /// <summary>Con menos vagones delante de una eléctrica, no hay forma de que entre en una vía sin catenaria.</summary>
        const double DelanteMinimoM = 5;

        sealed class Estado
        {
            public Paso Paso; public double Dentro, Coste; public bool Inicio, Hecho, Fin, Parado, DeCabeza, NoCabe, Encerrada; public Estado Antes;
            /// <summary>Si se llega dando la vuelta: los pasos de antes de la aguja que ya pisaba el tren, y los de después.</summary>
            public List<Paso> Tras; public int Pisados = -1;
            public List<Paso> Camino; public double InicioM;         // solo en los dos de salida
        }

        readonly Red red; readonly Corte tren; readonly Tramo meta; readonly bool enganchar, soloVagones, sinEncerrarse, electrica; readonly Modo modo;
        readonly List<(Corte corte, Tramo tramo, double desde, double hasta)> ocupado; readonly double largo, delanteCabeza, delanteCola;
        readonly HashSet<IReservable> prohibidos; readonly HashSet<Corte> enMeta; readonly HashSet<Nodo> pisados; readonly List<Estado> estados = new List<Estado>();

        Planificador(Patio patio, Vehiculo locomotora, Tramo meta, Modo modo, ICollection<Corte> sinContar, HashSet<IReservable> prohibidos, Corte supuesto = null)
        {
            this.modo = modo; this.prohibidos = prohibidos ?? new HashSet<IReservable>(); var otros = patio.Cortes.Where(c => c.Vehiculos.Contains(locomotora) == false && sinContar?.Contains(c) != true).ToList();
            red = patio.Red; tren = supuesto ?? patio.CorteDe(locomotora); this.meta = meta; enganchar = modo.HasFlag(Modo.Enganchar); soloVagones = modo.HasFlag(Modo.SoloVagones); sinEncerrarse = modo.HasFlag(Modo.SinEncerrarse); largo = tren.LongitudM; electrica = locomotora.Locomotora.EsElectrica;
            ocupado = otros.SelectMany(c => c.Ocupacion().Select(o => (c, o.tramo, o.desde, o.hasta))).ToList();
            enMeta = new HashSet<Corte>(ocupado.Where(o => o.tramo == meta && !(soloVagones && o.corte.Vehiculos.Any(v => v.EsLocomotora))).Select(o => o.corte));
            // Un cruce con algo encima que no se va a quitar solo es como tenerlo en medio de la otra vía. Va sin corte: no es nada que se pueda enganchar.
            foreach (var x in red.Definicion.Cruces)
                for (int lado = 0; lado < 2; lado++)
                    if (this.prohibidos.Contains(x) || otros.Any(c => x.Pisa(c, lado == 0) && !patio.DePaso(c, x))) ocupado.AddRange(x.alcance[lado].Select(l => ((Corte)null, l.tramo, l.metros - x.MargenM, l.metros + x.MargenM)));
            pisados = new HashSet<Nodo>(otros.SelectMany(c => c.Camino.Take(c.Camino.Count - 1)).Select(p => p.NodoFinal));
            delanteCola = tren.InicioDe(locomotora); delanteCabeza = largo - delanteCola - locomotora.LongitudM;
        }

        /// <summary>
        /// La primera etapa; null si ya está allí. Si no se puede, dice por qué. Se puede buscar como si algunos trenes no estuvieran
        /// («sinContar») y sin pasar por unas vías («prohibidos»), aunque estén vacías. Y como si el tren fuera otro («supuesto»).
        /// </summary>
        public static (Etapa etapa, string error) Buscar(Patio patio, Vehiculo locomotora, Tramo meta, Modo modo, ICollection<Corte> sinContar = null, HashSet<IReservable> prohibidos = null, Corte supuesto = null)
        {
            var b = new Planificador(patio, locomotora, meta, modo, sinContar, prohibidos, supuesto); bool enganchar = b.enganchar; var pisa = b.tren.Ocupacion().ToList();
            if (enganchar && b.enMeta.Count == 0) return (null, $"En «{meta.Nombre}» no hay nada que enganchar");
            if (!enganchar && pisa.All(o => o.tramo == meta)) return (null, null);
            if (pisa.Any(o => o.tramo == meta && o.hasta - o.desde > meta.LongitudM - Corte.Eps)) return (null, enganchar ? $"El tren ya ocupa «{meta.Nombre}» entera" : null);
            var e = b.Primera(); if (e != null) return (e, null);
            // La ruta sencilla solo da la vuelta una vez. Antes de decir que no hay vías, se mira si se llegaría con todo despejado.
            bool Despejado() => sinContar == null && Buscar(patio, locomotora, meta, modo, patio.Cortes.Where(c => c != b.tren).ToList()).etapa != null;
            if (Ruta.Buscar(patio, b.tren, meta.Id) == null && !Despejado()) return (null, $"Desde aquí no hay vías que lleven a «{meta.Nombre}»");
            if (b.electrica && !meta.Electrificado && b.delanteCabeza < DelanteMinimoM && b.delanteCola < DelanteMinimoM) return (null, $"«{meta.Nombre}» no tiene catenaria y la locomotora es eléctrica");
            return (null, $"Ahora no puede llegar a «{meta.Nombre}»: hay vehículos en medio o no tiene sitio para dar la vuelta" + (b.electrica ? " por vías con catenaria" : ""));
        }

        /// <summary>Mover el tren unos metros hacia su cabeza, o hacia su cola si son negativos, para poner un vagón en su sitio. Null si no hay vía libre.</summary>
        public static Etapa Mover(Patio patio, Vehiculo locomotora, double metros, ICollection<Corte> sinContar = null, HashSet<IReservable> prohibidos = null)
        {
            var b = new Planificador(patio, locomotora, null, Modo.Parar, sinContar, prohibidos); var tren = b.tren; bool deCabeza = metros > 0; metros = Math.Abs(metros);
            var camino = deCabeza ? tren.Camino.ToList() : tren.Camino.Reverse().Select(p => p.Inverso).ToList(); double inicio = deCabeza ? tren.InicioM : tren.LargoCamino - tren.InicioM - b.largo;
            var u = camino[camino.Count - 1]; double dentro = u.Tramo.LongitudM - (tren.LargoCamino - inicio - b.largo);
            var sitio = b.Sitio(u, dentro + metros, dentro, false); if (sitio == null) return null;
            int morro = b.DondeEsta(camino, inicio, deCabeza); camino.AddRange(sitio.Skip(1));
            if (b.electrica && !camino.Skip(morro).Take(b.DondeEsta(camino, inicio + metros, deCabeza) - morro + 1).All(b.ConHilo)) return null;
            var r = new Etapa { DeCabeza = deCabeza, LlegaDeCabeza = deCabeza, MetrosM = metros, Ultima = true, Camino = camino }; b.Agujas(r); r.Cruces = Cruce.EnCamino(camino, inicio, b.largo, metros); return r;
        }

        // Metros libres de un tramo desde donde se entra, o desde donde está la cabeza del tren.
        double Libre(Paso p, double dentro = 0) => ocupado.Where(o => o.tramo == p.Tramo).Select(o => p.Directo ? o.desde : p.Tramo.LongitudM - o.hasta).Where(x => x >= dentro - 1e-3).DefaultIfEmpty(p.Tramo.LongitudM).Min();
        bool Vacio(Paso p, double dentro = 0) => Libre(p, dentro) >= p.Tramo.LongitudM;
        bool ConHilo(Paso p) => !electrica || p.Tramo.Electrificado;
        // Lo que lleva la locomotora por delante, según hacia qué lado del tren se avance.
        double Delante(bool deCabeza) => deCabeza ? delanteCabeza : delanteCola;
        bool PuedeAcabarEn(Paso p, bool deCabeza) => ConHilo(p) || Delante(deCabeza) >= DelanteMinimoM;

        // De un paso al siguiente. Una aguja con algo encima no se puede mover: solo vale si ya está puesta para pasar.
        bool Pasa(Paso antes, Paso p) { var n = antes.NodoFinal; return n.Tipo != TipoNodo.Desvio || n.ADesviada == red.EsDesviada(n, antes, p) || !pisados.Contains(n); }

        // Por dónde seguir para tener esos metros libres, contando el paso con el que se empieza. Null si no hay sitio.
        List<Paso> Sitio(Paso p, double metros, double dentro = 0, bool hilo = true)
        {
            if (hilo && !ConHilo(p) || prohibidos.Contains(p.Tramo) && !tren.Camino.Any(x => x.Tramo == p.Tramo)) return null;
            double l = p.Tramo.LongitudM, libre = Libre(p, dentro); bool final = p.NodoFinal.EsFinal;
            if (libre < l) return libre - AntesDeVagonesM >= metros ? new List<Paso> { p } : null;
            if (l - (final ? AntesDelFinalM : 0) >= metros) return new List<Paso> { p };
            foreach (var s in red.Salidas(p)) if (Pasa(p, s) && Sitio(s, metros - l, 0, hilo) is List<Paso> r) { r.Insert(0, p); return r; }
            return null;
        }

        // En qué paso del camino está el morro de la locomotora.
        int DondeEsta(List<Paso> camino, double inicio, bool deCabeza)
        {
            double m = inicio + largo - Delante(deCabeza); int i = 0;
            while (i + 1 < camino.Count && m > camino[i].Tramo.LongitudM + Corte.Eps) m -= camino[i++].Tramo.LongitudM;
            return i;
        }

        void Anadir(Estado e)
        {
            var igual = estados.FirstOrDefault(x => x.Paso.Tramo == e.Paso.Tramo && x.Paso.Directo == e.Paso.Directo && x.Inicio == e.Inicio && x.DeCabeza == e.DeCabeza);
            if (igual == null) estados.Add(e);
            else if (!igual.Hecho && e.Coste < igual.Coste) estados[estados.IndexOf(igual)] = e;
        }

        // Si lo primero que hay en ese paso es algo que llega hasta la vía de destino.
        bool TocaMeta(Paso p, double libre) => libre < p.Tramo.LongitudM && ocupado.Any(o => o.tramo == p.Tramo && enMeta.Contains(o.corte) && Math.Abs((p.Directo ? o.desde : p.Tramo.LongitudM - o.hasta) - libre) < 1e-3);

        // Si lo primero que hay en ese paso es un cruce ocupado: ahí no se engancha nada.
        bool TocaCruce(Paso p, double libre) => libre < p.Tramo.LongitudM && ocupado.Any(o => o.corte == null && o.tramo == p.Tramo && Math.Abs((p.Directo ? o.desde : p.Tramo.LongitudM - o.hasta) - libre) < 1e-3);

        // Si al soltar los vagones en ese paso, la locomotora se queda entre ellos y algo por donde no se puede salir.
        bool Encierra(Paso p, double libre, bool deCabeza) => p.Tramo == meta && modo.HasFlag(p.Directo ? Modo.DesdeB : Modo.DesdeA) || sinEncerrarse && Delante(!deCabeza) > DelanteMinimoM && (libre < p.Tramo.LongitudM || p.NodoFinal.EsFinal);

        // Si por el lado hacia el que avanza no lleva delante una locomotora de línea, y hacía falta.
        bool DeEspaldas(bool deCabeza) => modo.HasFlag(Modo.DeFrente) && !(tren.Vehiculos[deCabeza ? tren.Vehiculos.Count - 1 : 0] is Vehiculo v && v.EsLocomotora && !v.DeManiobras);

        // Un tramo al que se puede pasar: vacío, o el último si es la vía de destino o lo que hay en él llega hasta allí.
        void Pasar(Estado antes, Paso p, double coste, List<Paso> tras = null, int pisados = -1)
        {
            if (prohibidos.Contains(p.Tramo)) return;
            double l = p.Tramo.LongitudM, libre = Libre(p); bool deCabeza = antes.DeCabeza == (tras == null);
            bool fin = p.Tramo == meta || TocaMeta(p, libre);
            if (fin ? !PuedeAcabarEn(p, deCabeza) || soloVagones && !TocaMeta(p, libre) || enganchar && TocaCruce(p, libre) : libre < l || !ConHilo(p)) return;
            bool noCabe = fin && !enganchar && (p.Tramo != meta || Math.Min(libre - AntesDeVagonesM, l) < largo); if (noCabe) coste += CosteNoCabeM; bool encerrada = fin && Encierra(p, libre, deCabeza); if (encerrada) coste += CosteEncerradaM; if (fin && DeEspaldas(deCabeza)) coste += CosteDeEspaldasM;
            Anadir(new Estado { Paso = p, Coste = coste + (fin ? 0 : l), Fin = fin, Antes = antes, Tras = tras, Pisados = pisados, DeCabeza = deCabeza, NoCabe = noCabe, Encerrada = encerrada });
        }

        Etapa Primera()
        {
            var dos = new[] { (camino: tren.Camino.ToList(), inicio: tren.InicioM, deCabeza: true), (camino: tren.Camino.Reverse().Select(p => p.Inverso).ToList(), inicio: tren.LargoCamino - tren.InicioM - largo, deCabeza: false) };
            foreach (var (camino, inicio, deCabeza) in dos)
            {
                var u = camino[camino.Count - 1]; double dentro = u.Tramo.LongitudM - (tren.LargoCamino - inicio - largo);
                var e = new Estado { Paso = u, Dentro = dentro, Inicio = true, Camino = camino, InicioM = inicio, DeCabeza = deCabeza };
                e.Fin = (u.Tramo == meta || TocaMeta(u, Libre(u, dentro))) && PuedeAcabarEn(u, deCabeza) && (!enganchar || !Vacio(u, dentro) && !TocaCruce(u, Libre(u, dentro))) && (!soloVagones || TocaMeta(u, Libre(u, dentro)));
                if (e.Fin && Encierra(u, Libre(u, dentro), deCabeza)) { e.Encerrada = true; e.Coste = CosteEncerradaM; } if (e.Fin && DeEspaldas(deCabeza)) e.Coste += CosteDeEspaldasM; Anadir(e);
                // Una eléctrica no se mueve hacia donde, entre ella y la punta del tren, falte el hilo. Los vagones de delante sí pueden acabar de entrar.
                e.Parado = electrica && !camino.Skip(DondeEsta(camino, inicio, deCabeza)).All(ConHilo); if (e.Parado) continue;
                // Las agujas que ya pisa: basta con seguir hasta dejarlas atrás.
                for (int i = 0; i + 1 < camino.Count; i++)
                    if (red.Otra(camino[i]) is Paso otra)
                    {
                        double pisado = camino.Skip(i + 1).Take(camino.Count - i - 2).Sum(p => p.Tramo.LongitudM);
                        if (Sitio(u, largo + TrasAgujaM - pisado, dentro) is List<Paso> s) Pasar(e, otra, CosteVueltaM + largo, camino.Skip(i + 1).Take(camino.Count - i - 2).Concat(s).ToList(), i + 1);
                    }
            }
            while (true)
            {
                var e = estados.Where(x => !x.Hecho).OrderBy(x => x.Coste).FirstOrDefault(); if (e == null) return null;
                e.Hecho = true; if (e.Fin) return Montar(e); if (e.Parado) continue;
                if (!Vacio(e.Paso, e.Dentro)) continue;
                foreach (var s in red.Salidas(e.Paso)) if (Pasa(e.Paso, s)) Pasar(e, s, e.Coste);
                if (red.Otra(e.Paso) is Paso otra && red.Salidas(e.Paso).Where(s => Pasa(e.Paso, s) && !pisados.Contains(e.Paso.NodoFinal)).Select(s => Sitio(s, largo + TrasAgujaM)).FirstOrDefault() is List<Paso> tras) Pasar(e, otra, e.Coste + CosteVueltaM + 2 * largo, tras);
            }
        }

        Etapa Montar(Estado fin)
        {
            var pasos = new List<Estado>(); for (var e = fin; e != null; e = e.Antes) pasos.Insert(0, e);
            var salida = pasos[0]; int v = pasos.FindIndex(e => e.Tras != null); var antes = salida.Camino.Concat(pasos.Skip(1).Take((v < 0 ? pasos.Count : v) - 1).Select(e => e.Paso)).ToList();
            var r = new Etapa { DeCabeza = salida.DeCabeza, Ultima = v < 0, Coste = fin.Coste, NoCabe = fin.NoCabe, Encerrada = fin.Encerrada, LlegaDeCabeza = fin.DeCabeza }; List<Paso> via;
            if (v >= 0)
            {
                if (pasos[v].Pisados > 0) antes = salida.Camino.Take(pasos[v].Pisados).ToList();
                via = antes.Concat(pasos[v].Tras).ToList(); r.MetrosM = antes.Sum(p => p.Tramo.LongitudM) - salida.InicioM + TrasAgujaM;
            }
            else
            {
                via = antes; double l = fin.Paso.Tramo.LongitudM, libre = Libre(fin.Paso, fin.Dentro), hasta;
                if (libre < l) hasta = enganchar ? libre + 0.5 : libre - AntesDeVagonesM;
                else
                {
                    double sobra = l - largo;
                    hasta = l - (fin.Paso.NodoFinal.EsFinal ? AntesDelFinalM : sobra >= 2 * LibreDeDesvioM ? LibreDeDesvioM : Math.Max(AntesDelFinalM, sobra / 2));
                }
                double antesDe = via.Take(via.Count - 1).Sum(p => p.Tramo.LongitudM); if (!enganchar) hasta = FueraDeCruces(fin.Paso, hasta, libre < l ? libre - AntesDeVagonesM : l - AntesDelFinalM, salida.InicioM + largo - antesDe);
                r.MetrosM = Math.Max(0, antesDe + hasta - salida.InicioM - largo);
            }
            r.Camino = via; if (v >= 0) foreach (var e in pasos.Skip(v)) { r.Despues.Add(e.Paso.Tramo); if (e != pasos[v] && e.Tras != null) r.Despues.UnionWith(e.Tras.Select(p => p.Tramo)); }
            Agujas(r); r.Cruces = Cruce.EnCamino(r.Camino, salida.InicioM, largo, r.MetrosM); return r;
        }

        // Dónde dejar la cabeza en la vía de destino para no quedarse encima de un cruce, que cerraría la otra vía. Lo más cerca posible de donde iba; ahí mismo, si no hay sitio.
        double FueraDeCruces(Paso p, double hasta, double tope, double comoPoco)
        {
            var cruces = p.Cruces.Select(x => (desde: x.metros - x.cruce.MargenM, hasta: x.metros + x.cruce.MargenM)).ToList();
            bool Vale(double h) => h >= Math.Max(largo, comoPoco) - Corte.Eps && h <= tope + Corte.Eps && !cruces.Any(x => h > x.desde && h - largo < x.hasta);
            return cruces.Count == 0 || Vale(hasta) ? hasta : cruces.SelectMany(x => new[] { x.desde - 1, x.hasta + 1 + largo }).Where(Vale).OrderBy(h => Math.Abs(h - hasta)).DefaultIfEmpty(hasta).First();
        }

        void Agujas(Etapa e) { for (int i = 0; i + 1 < e.Camino.Count; i++) if (e.Camino[i].NodoFinal is Nodo n && n.Tipo == TipoNodo.Desvio) e.Agujas.Add((n.Id, red.EsDesviada(n, e.Camino[i], e.Camino[i + 1]))); }
    }
}
