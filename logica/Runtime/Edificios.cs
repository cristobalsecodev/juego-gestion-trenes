using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>Un vagón que se está cargando o descargando, un tren al que sube la gente o una locomotora que reposta.</summary>
    public sealed class Faena
    {
        public Trazado.Objeto Edificio { get; internal set; }
        public Vehiculo Vagon { get; internal set; }
        /// <summary>Lo que se le mete; null si se está vaciando.</summary>
        public Contenido Contenido { get; internal set; }
        /// <summary>Lo que se le echa a una locomotora; null si no es eso.</summary>
        public IReadOnlyList<string> Repone { get; internal set; }
        /// <summary>Está subiendo y bajando gente.</summary>
        public bool Gente => Repone == null && Vagon.Plazas > 0;
        public double FaltaS { get; internal set; }
        public double TotalS { get; internal set; }
        /// <summary>Del centro del vagón al punto de carga. Si cambia, es que el vagón se ha movido.</summary>
        internal double DesvioM;
    }

    /// <summary>Algo que un edificio puede hacer ahora mismo con el vagón que tiene delante.</summary>
    public sealed class Oferta
    {
        public Trazado.Objeto Edificio;
        public Vehiculo Vagon;
        /// <summary>Null si es para vaciarlo.</summary>
        public string Mercancia;
        public string Subtipo;
    }

    /// <summary>Media vuelta en marcha.</summary>
    public sealed class GiroEnMarcha
    {
        public Trazado.Objeto Puente { get; internal set; }
        public double FaltaS { get; internal set; }
        public double TotalS { get; internal set; }
        /// <summary>Lo girado, de 0 a 180, en grados y con suavidad al empezar y al acabar.</summary>
        public double Grados { get { double u = 1 - FaltaS / TotalS; return 180 * u * u * (3 - 2 * u); } }
        internal Corte Tren;
    }

    // Lo que hacen los edificios: cargar y descargar vagones, dar la vuelta a una locomotora y guardarla.
    public sealed partial class Partida
    {
        /// <summary>Los vagones vacíos empiezan a llegar cuando ya se ha formado este número de trenes.</summary>
        const int PedidosSinVacios = 1;
        /// <summary>Lo más lejos que puede quedar el tren del final de la vía para que una rampa lo alcance.</summary>
        const double AlcanceRampaM = 3;
        const double PasoM = 0.5, MargenParadaM = 0.3;

        readonly List<Faena> faenas = new List<Faena>();
        readonly List<(Trazado.Objeto cochera, Vehiculo locomotora)> guardadas = new List<(Trazado.Objeto, Vehiculo)>();

        public IReadOnlyList<Faena> Faenas => faenas;
        public GiroEnMarcha Giro { get; private set; }
        /// <summary>Las locomotoras que hay dentro de las cocheras.</summary>
        public IEnumerable<Vehiculo> Guardadas => guardadas.Select(g => g.locomotora);

        int IndiceDe(Trazado.Objeto o) => Trazado.Objetos.ToList().IndexOf(o);

        // ---- cargar y descargar

        /// <summary>Los edificios que cargan vagones y tienen la vía puesta en su sitio.</summary>
        public IReadOnlyList<Trazado.Objeto> Cargaderos => ConEstasVias.Cargaderos;

        /// <summary>
        /// Lo que solo cambia al construir. Se pregunta por cada vagón y varias veces por segundo, y calcularlo recorre todas las vías: se guarda, y se
        /// tira entero cuando hay otro trazado, que nunca se modifica, sino que se cambia por otro.
        /// </summary>
        sealed class SegunLasVias
        {
            public Trazado Trazado;
            public List<Trazado.Objeto> Cargaderos;
            public readonly Dictionary<FichaVagon, List<(string mercancia, string subtipo)>> SePodraCargar = new Dictionary<FichaVagon, List<(string, string)>>();
        }
        SegunLasVias segunLasVias;
        SegunLasVias ConEstasVias
        {
            get
            {
                if (segunLasVias?.Trazado == Trazado) return segunLasVias;
                var cargaderos = Trazado.Objetos.Where(o => Trazado.Ficha(o).Carga != null && EnSuVia(o)).ToList();
                return segunLasVias = new SegunLasVias { Trazado = Trazado, Cargaderos = cargaderos };
            }
        }

        /// <summary>Las mercancías que un edificio puede cargar donde está. En un mundo, y si no se ha elegido otra cosa, solo las que da su zona.</summary>
        public IEnumerable<string> LoQueCarga(Trazado.Objeto o) => Trazado.Ficha(o).Carga.Mercancias.Where(m => Mundo == null || Mundo.Da(Catalogo, o.X, o.Fila, m));

        /// <summary>Lo que un edificio le puede meter a un vagón.</summary>
        IEnumerable<(string mercancia, string subtipo)> Cabe(Trazado.Objeto o, FichaVagon v) => Cabe(LoQueCarga(o), v);
        IEnumerable<(string mercancia, string subtipo)> Cabe(IEnumerable<string> mercancias, FichaVagon v) =>
            mercancias.Where(v.Mercancias.Contains).SelectMany(m => Catalogo.Mercancias[m].Subtipos.Count == 0 ? new[] { (m, (string)null) }
                : Catalogo.Mercancias[m].Subtipos.Keys.Where(s => Cargador.Elegir(v, m, s, Catalogo, new Azar(1)) != null).Select(s => (m, s)));

        /// <summary>Lo que se le puede meter a un vagón con los edificios que hay en la playa.</summary>
        public IEnumerable<(string mercancia, string subtipo)> SePuedeCargar(FichaVagon v) => Cargaderos.SelectMany(o => Cabe(o, v)).Distinct();
        /// <summary>También lo que dan las zonas, aunque el jugador todavía no haya puesto en ellas con qué cargarlo: construir es gratis.</summary>
        public IReadOnlyList<(string mercancia, string subtipo)> SePodraCargar(FichaVagon v)
        {
            var hechos = ConEstasVias.SePodraCargar;
            if (hechos.TryGetValue(v, out var puede)) return puede;
            return hechos[v] = SePuedeCargar(v).Union(Cabe(DeLasZonas(), v)).ToList();
        }

        /// <summary>
        /// Los vagones a los que llega un edificio. Normalmente es solo el que está en su punto de carga. Una rampa está al final de
        /// la vía, y los vehículos pasan de un vagón a otro: llega a varios, empezando por el más cercano.
        /// </summary>
        List<Vehiculo> AlAlcance(Trazado.Objeto o)
        {
            var f = Trazado.Ficha(o);
            foreach (var c in Patio.Cortes)
            {
                if (Patio.EnMarcha(c) || !(c.MetrosHasta(o.X, o.Fila) is double s) || s < -AlcanceRampaM || s > c.LongitudM + AlcanceRampaM) continue;
                if (f.AlFinal) return (s <= 0 ? c.Vehiculos : c.Vehiculos.Reverse()).TakeWhile(v => !v.EsLocomotora && v.Vagon.Mercancias.Any(f.Carga.Mercancias.Contains)).ToList();
                double desde = 0;
                foreach (var v in c.Vehiculos) { if (s >= desde && s <= desde + v.LongitudM && !v.EsLocomotora) return new List<Vehiculo> { v }; desde += v.LongitudM; }
            }
            return new List<Vehiculo>();
        }

        /// <summary>Todo lo que se puede cargar o descargar ahora, con los vagones donde están.</summary>
        public List<Oferta> Ofertas()
        {
            var r = new List<Oferta>();
            foreach (var o in Cargaderos.Where(o => !faenas.Any(f => f.Edificio == o)))
            {
                var e = Trazado.Ficha(o).Carga; var alcance = AlAlcance(o).Where(v => !faenas.Any(f => f.Vagon == v)).ToList();
                // En una rampa se llena primero el vagón del fondo y se vacía primero el de delante: no se puede saltar por encima.
                var vacio = alcance.TakeWhile(v => v.Vacio).LastOrDefault(); var lleno = alcance.FirstOrDefault(v => !v.Vacio);
                if (vacio != null) r.AddRange(Cabe(o, vacio.Vagon).Select(x => new Oferta { Edificio = o, Vagon = vacio, Mercancia = x.mercancia, Subtipo = x.subtipo }));
                if (lleno != null && e.Mercancias.Contains(lleno.Mercancia)) r.Add(new Oferta { Edificio = o, Vagon = lleno });
            }
            return r;
        }

        /// <summary>Empieza a cargar, o a vaciar si la mercancía es null. Lleva un tiempo, y el vagón no se puede mover. Devuelve por qué no puede, o null.</summary>
        public string Cargar(Vehiculo vagon, string mercancia, string subtipo = null)
        {
            var o = Ofertas().FirstOrDefault(x => x.Vagon == vagon && x.Mercancia == mercancia && x.Subtipo == subtipo);
            if (o == null) return mercancia == null ? "Aquí no se puede vaciar ese vagón" : "Aquí no se puede cargar eso en ese vagón";
            double s = Trazado.Ficha(o.Edificio).Carga.Segundos;
            faenas.Add(new Faena { Edificio = o.Edificio, Vagon = vagon, Contenido = mercancia == null ? null : Cargador.Elegir(vagon.Vagon, mercancia, subtipo, Catalogo, azar), FaltaS = s, TotalS = s, DesvioM = Desvio(vagon, o.Edificio) ?? 0 });
            return null;
        }

        // ---- lo que hace en ellos un tren que va solo

        /// <summary>Los que hay en una vía, funcionen allí o no para cargar.</summary>
        public IEnumerable<Trazado.Objeto> CargaderosEn(Tramo via) => Cargaderos.Where(o => Corte.MetrosHasta(new[] { new Paso(via, true) }, 0, o.X, o.Fila).HasValue);
        /// <summary>Lo que se puede cargar en una vía, y lo que se puede vaciar. Con un tren, solo lo que cabe en sus vagones.</summary>
        public IEnumerable<(string mercancia, string subtipo)> SeCargaEn(Tramo via, Corte tren = null) =>
            CargaderosEn(via).SelectMany(o => (tren == null ? Catalogo.Vagones.Values : tren.Vehiculos.Where(v => !v.EsLocomotora).Select(v => v.Vagon).Distinct()).SelectMany(v => Cabe(o, v))).Distinct();
        public IEnumerable<string> SeVaciaEn(Tramo via, Corte tren = null) =>
            CargaderosEn(via).SelectMany(o => Trazado.Ficha(o).Carga.Mercancias).Where(m => tren == null || tren.Vehiculos.Any(v => !v.EsLocomotora && v.Vagon.Mercancias.Contains(m))).Distinct();

        /// <summary>
        /// Los vagones que le faltan por cargar o vaciar a un tren en la vía a la que ha ido, y cuánto hay que moverlo para dejar cada
        /// uno en su sitio: hacia la cabeza si es positivo. De una rampa, solo el que toca ahora.
        /// </summary>
        internal List<(Oferta que, double metros)> PorHacer(IReadOnlyList<Vehiculo> tren, List<Paso> camino, double inicioM, Viaje v)
        {
            var r = new List<(Oferta, double)>(); bool vaciar = v.Luego == AlLlegar.Vaciar; double largo = tren.Sum(x => x.LongitudM);
            if (v.Luego == AlLlegar.Viajeros)
            {
                // El tren entero, con su centro en el del andén.
                if (v.hechos == 0 && EstacionDe(v.Estacion) is Estacion e && tren.FirstOrDefault(x => x.Plazas > 0) is Vehiculo coche && AndenEn(camino, inicioM, e) is var (centro, _)) r.Add((new Oferta { Edificio = e.Edificio, Vagon = coche }, centro - largo / 2));
                return r;
            }
            if (v.Luego == AlLlegar.Repostar)
            {
                double antes = tren.TakeWhile(x => x != v.Locomotora).Sum(x => x.LongitudM); var puesto = new HashSet<string>();
                foreach (var (o, d) in TomasEn(v.Via).Select(o => (o, d: Corte.MetrosHasta(camino, inicioM, o.X, o.Fila) - antes - Boca(v.Locomotora, Trazado.Ficha(o)))).Where(x => x.d.HasValue).OrderBy(x => Math.Abs(x.d.Value)).ToList())
                { var que = LeRepone(o, v.Locomotora, Depositos.Lleno).Where(q => !puesto.Contains(q)).ToList(); if (que.Count == 0) continue; puesto.UnionWith(que); r.Add((new Oferta { Edificio = o, Vagon = v.Locomotora }, d.Value)); }
                return r;
            }
            if (v.mejor == null) v.mejor = new HashSet<string>(v.Recorrido == null ? Enumerable.Empty<string>() : v.Recorrido.Paradas.Where(x => x.Luego == AlLlegar.Vaciar).SelectMany(x => SeVaciaEn(x.Via)));
            foreach (var o in CargaderosEn(v.Via))
            {
                if (!(Corte.MetrosHasta(camino, inicioM, o.X, o.Fila) is double s)) continue;
                var ficha = Trazado.Ficha(o);
                Oferta Para(Vehiculo w)
                {
                    if (w.EsLocomotora || w.Vacio == vaciar) return null;
                    if (vaciar) return ficha.Carga.Mercancias.Contains(w.Mercancia) && (v.Mercancia == null || v.Mercancia == w.Mercancia) ? new Oferta { Edificio = o, Vagon = w } : null;
                    return Cabe(o, w.Vagon).Where(x => v.Mercancia == null || x.mercancia == v.Mercancia && (v.Subtipo == null || x.subtipo == v.Subtipo)).OrderBy(x => v.mejor.Contains(x.mercancia) ? 0 : 1)
                        .Select(x => new Oferta { Edificio = o, Vagon = w, Mercancia = x.mercancia, Subtipo = x.subtipo }).FirstOrDefault();
                }
                if (ficha.AlFinal)
                {
                    bool enCabeza = s > largo / 2; var alcance = (enCabeza ? tren.Reverse() : tren).TakeWhile(w => !w.EsLocomotora && w.Vagon.Mercancias.Any(ficha.Carga.Mercancias.Contains)).ToList();
                    var w = vaciar ? alcance.FirstOrDefault(x => !x.Vacio) : alcance.TakeWhile(x => x.Vacio).LastOrDefault(); double lejos = enCabeza ? s - largo : -s;
                    if (w != null && Para(w) is Oferta q) r.Add((q, lejos <= AlcanceRampaM ? 0 : (enCabeza ? 1 : -1) * (lejos - AlcanceRampaM + 1)));
                    continue;
                }
                double desde = 0; foreach (var w in tren) { if (Para(w) is Oferta q) r.Add((q, s - desde - w.LongitudM / 2)); desde += w.LongitudM; }
            }
            return r;
        }

        /// <summary>Lo que falta, en el sentido de la marcha, para dejar en su sitio el primer vagón que haya que cargar o vaciar en la vía a la que va.</summary>
        internal double? HastaElTrabajo(Marcha marcha, double hastaM, Viaje v)
        {
            var (tren, camino) = Patio.PorDelante(marcha, hastaM); double? mejor = null;
            foreach (var (que, d) in PorHacer(tren.Vehiculos, camino, tren.InicioM, v)) if (!Trazado.Ficha(que.Edificio).AlFinal && d > MargenParadaM && d <= hastaM && !(mejor < d)) mejor = d;
            return mejor;
        }

        double? Desvio(Vehiculo v, Trazado.Objeto o) { var c = Patio.CorteDe(v); return c.MetrosHasta(o.X, o.Fila) is double s ? Math.Abs(s - c.InicioDe(v) - v.LongitudM / 2) : (double?)null; }

        void AvanzarEdificios(double segundos, List<Evento> eventos)
        {
            void Paso(TipoEvento t) => eventos.Add(new Evento(t, Motivo.Ninguno, 0));
            foreach (var f in faenas.ToList())
            {
                if (!Patio.Vehiculos.Contains(f.Vagon) || !(Desvio(f.Vagon, f.Edificio) is double d) || Math.Abs(d - f.DesvioM) > PasoM) { faenas.Remove(f); if (f.Repone == null) Paso(f.Gente ? TipoEvento.SalidaAntesDeTiempo : TipoEvento.CargaInterrumpida); continue; }
                if (f.Repone != null) foreach (var q in f.Repone) f.Vagon.Poner(q, f.FaltaS <= segundos ? 1 : f.Vagon.Depositos[q] + (1 - f.Vagon.Depositos[q]) * segundos / f.FaltaS);      // poco a poco: si se va antes, se lleva lo que haya
                if ((f.FaltaS -= segundos) > 0) continue;
                faenas.Remove(f); var suyo = Patio.Sola(Patio.CorteDe(f.Vagon))?.Viaje;
                if (f.Repone != null) { Paso(suyo != null ? TipoEvento.TrabajoDeOtro : TipoEvento.RepostajeTerminado); continue; }
                if (f.Gente)
                {
                    if (EstacionDe(f.Edificio) is Estacion e)
                    {
                        var (bajan, suben) = Mover(Patio.CorteDe(f.Vagon), e); if (suyo != null) { suyo.bajan = bajan; suyo.suben = suben; if (suyo.Recorrido != null) suyo.Recorrido.Viajeros += bajan; }
                        else noticias.Enqueue(CuentaDe(bajan, suben, e));
                    }
                    Paso(suyo != null ? TipoEvento.TrabajoDeOtro : TipoEvento.ViajerosListos); continue;
                }
                if (f.Contenido == null) Entregar(f.Edificio, f.Vagon.Mercancia, eventos);
                if (f.Contenido == null && suyo?.Recorrido != null) suyo.Recorrido.LlevadoT += f.Vagon.MasaCargaT;
                if (f.Contenido != null) f.Vagon.Cargar(f.Contenido); else f.Vagon.Vaciar();
                Paso(suyo != null ? TipoEvento.TrabajoDeOtro : f.Contenido != null ? TipoEvento.CargaTerminada : TipoEvento.DescargaTerminada);
            }
            if (Giro != null && (Giro.FaltaS = Math.Max(0, Giro.FaltaS - segundos)) <= 0) { Giro.Tren.MediaVuelta(); Giro = null; Paso(TipoEvento.GiroTerminado); }
        }

        /// <summary>
        /// Metros que faltan, en el sentido de la marcha, para dejar bien puesto el siguiente vagón vacío que hace falta cargar, la
        /// locomotora en el centro del puente giratorio o delante de la toma de lo que le va faltando, o un tren de viajeros en el centro del andén. Sirve para ayudar a parar en el sitio. Null si no hay ninguno.
        /// Con una vía, solo cuentan los edificios que están en ella.
        /// </summary>
        public double? HastaElSitio(double hastaM, Tramo en = null) => Patio.Conducida == null ? null : HastaElSitio(Patio.Actual, hastaM, en);
        internal double? HastaElSitio(Marcha marcha, double hastaM, Tramo en)
        {
            var sitios = Cargaderos.Where(o => !Trazado.Ficha(o).AlFinal).ToList(); var puentes = Trazado.Objetos.Where(o => Trazado.Ficha(o).RadioM.HasValue).ToList();
            if (en != null) { bool Aqui(Trazado.Objeto o) => Corte.MetrosHasta(new[] { new Paso(en, true) }, 0, o.X, o.Fila).HasValue; sitios = sitios.Where(Aqui).ToList(); puentes = puentes.Where(Aqui).ToList(); }
            var andenes = Patio.CorteDe(marcha.Locomotora).Vehiculos.Any(v => v.Plazas > 0) ? Estaciones.Where(e => e.Sirve && (en == null || e.Via == en)).ToList() : new List<Estacion>();
            var suya = marcha.Locomotora; var tomas = suya.Depositos.All(d => d.Value >= Depositos.Conviene) ? new List<Trazado.Objeto>() : (en == null ? Tomas : TomasEn(en)).Where(o => LeRepone(o, suya, Depositos.Conviene).Any()).ToList();
            if (sitios.Count + puentes.Count + andenes.Count + tomas.Count == 0) return null;
            var (tren, camino) = Patio.PorDelante(marcha, hastaM); double? mejor = null;
            void Apuntar(double d) { if (d > MargenParadaM && d <= hastaM && !(mejor < d)) mejor = d; }
            foreach (var o in sitios)
            {
                if (!(Corte.MetrosHasta(camino, tren.InicioM, o.X, o.Fila) is double s)) continue;
                var util = Pedido.Lineas.Where(l => Patio.Vehiculos.Count(l.Vale) < l.Cantidad).ToList(); double desde = 0;
                foreach (var v in tren.Vehiculos) { if (v.Vacio && Cabe(o, v.Vagon).Any(x => util.Any(l => l.Mercancia == x.mercancia && l.Subtipo == x.subtipo))) Apuntar(s - desde - v.LongitudM / 2); desde += v.LongitudM; }
            }
            if (tren.Vehiculos.All(v => v.EsLocomotora) && tren.LongitudM <= LargoPuenteM)
                foreach (var o in puentes) if (Corte.MetrosHasta(camino, tren.InicioM, o.X, o.Fila) is double s) Apuntar(s - tren.LongitudM / 2);
            foreach (var o in tomas) if (Corte.MetrosHasta(camino, tren.InicioM, o.X, o.Fila) is double s) Apuntar(s - tren.InicioDe(suya) - Boca(suya, Trazado.Ficha(o)));
            foreach (var e in andenes) if (AndenEn(camino, tren.InicioM, e) is var (centro, _)) Apuntar(centro - tren.LongitudM / 2);
            return mejor;
        }

        // ---- los vagones que llegan vacíos

        // Las mercancías de un tren que llega cuyos vagones vienen vacíos. En un mundo, todo lo que dan sus zonas: hay que ir allí a cargarlo. Y, con un cargadero en la
        // playa, casi siempre viene alguna que se carga en él.
        HashSet<string> LlegaranVacios(List<string> mercancias)
        {
            var r = new HashSet<string>(mercancias.Where(DeLasZonas().Contains)); if (PedidosCumplidos < PedidosSinVacios || Mundo?.CargarEnTodas == false) return r;
            var aqui = Cargaderos.SelectMany(LoQueCarga).Distinct().Where(m => DeLinea.Any(v => v.Mercancias.Contains(m))).ToList();
            if (aqui.Count == 0) return r;
            if (!mercancias.Any(aqui.Contains) && azar.Entre(0, 3) > 0) mercancias[mercancias.Count - 1] = azar.Elegir(aqui);
            foreach (var m in mercancias.Where(aqui.Contains)) if (azar.Entre(0, 2) > 0) r.Add(m);
            return r;
        }

        // Para inventar el pedido, un vagón vacío cuenta como si ya llevara lo que se le puede cargar, y lo más pesado que puede ir.
        IEnumerable<Vehiculo> ComoSiCargados()
        {
            var vacios = Disponibles.Where(v => v.Vacio).ToList(); if (vacios.Count == 0) return Disponibles;
            var cuantos = Disponibles.Where(v => !v.Vacio).GroupBy(v => (v.Mercancia, v.Subtipo)).ToDictionary(g => g.Key, g => g.Count()); var r = Disponibles.Where(v => !v.Vacio).ToList();
            foreach (var v in vacios)
            {
                var puede = SePodraCargar(v.Vagon).ToList(); if (puede.Count == 0) continue;       // se ha quitado su cargadero: no se cuenta con él
                // Con la mercancía de la que ya hay más, salvo que falten mercancías distintas para el nivel.
                bool otra = cuantos.Count < GeneradorPedidos.Mercancias(Nivel);
                var k = puede.OrderByDescending(x => (cuantos.TryGetValue(x, out int n) ? otra ? -1 : n : 0)).First(); cuantos[k] = cuantos.TryGetValue(k, out int hay) ? hay + 1 : 1;
                r.Add(Vehiculo.Nuevo(v.Id, v.Vagon, k.mercancia, k.subtipo, v.Vagon.CargaMaxT, Array.Empty<string>()));
            }
            return r;
        }

        // ---- puente giratorio

        /// <summary>De extremo a extremo del puente, en la cuadrícula.</summary>
        const double LargoPuenteM = 2 * Trazado.CeldaM;

        /// <summary>El puente giratorio en el que está entero el tren que se conduce, o null.</summary>
        public Trazado.Objeto PuenteDelTren()
        {
            if (Patio.Conducida == null) return null; var camino = Patio.CorteDe(Patio.Conducida).Camino;
            return camino.Count != 1 ? null : Trazado.Objetos.FirstOrDefault(o => Trazado.Ficha(o).RadioM.HasValue && Trazado.IdPuente(o) == camino[0].Tramo.Id);
        }

        /// <summary>Da media vuelta a lo que hay en el puente. Mientras gira, no se mueve; los demás trenes siguen. Devuelve por qué no puede, o null.</summary>
        public string Girar()
        {
            if (Giro != null) return "El puente ya está girando";
            if (Patio.VelocidadMs > 0) return "Primero para el tren";
            var o = PuenteDelTren(); if (o == null) return "Pon la locomotora entera encima del puente giratorio";
            double s = Trazado.Ficha(o).SegundosGiro ?? 20; Giro = new GiroEnMarcha { Puente = o, FaltaS = s, TotalS = s, Tren = Patio.CorteDe(Patio.Conducida) }; return null;
        }

        /// <summary>Dónde va cada modelo de un corte, contando con el puente que esté girando.</summary>
        public IEnumerable<(Vehiculo vehiculo, List<CuerpoColocado> cuerpos)> Posturas(Corte c)
        {
            foreach (var x in Colocacion.De(Patio.Red, c))
            {
                if (Giro?.Tren == c)
                {
                    var centro = Malla.Postura(Giro.Puente.X, Giro.Puente.Fila, 0);
                    foreach (var q in x.cuerpos) { var (de, av, gi) = centro.Relativa(q.Postura); q.Postura = centro.Mover(0, 0, Giro.Grados).Mover(de, av, gi); }
                }
                yield return x;
            }
        }

        // ---- cochera

        // Los sitios que quedan dentro de una cochera: de la puerta al fondo, en sus dos vías.
        static bool Dentro(FichaConstruccion f, Trazado.Objeto o, (double x, double y) sitio)
        {
            var (lado, m, _) = Montaje.Mira(o).Relativa(new Postura(sitio.x, -sitio.y, 0));
            return m >= -1 && m <= f.DentroM && (Math.Abs(lado) < 0.05 || Math.Abs(lado - Trazado.SeparacionM) < 0.05);
        }

        static (double x, double y) EnElPlano(Tramo t, double metros)
        {
            foreach (var z in t.Piezas) { if (metros <= z.LargoM + Corte.Eps) return z.En(metros); metros -= z.LargoM; }
            var u = t.Piezas[t.Piezas.Count - 1]; return Malla.Metros(u.FinX, u.FinFila);
        }

        /// <summary>La cochera en la que está entero el tren que se conduce, o null.</summary>
        public Trazado.Objeto CocheraDelTren()
        {
            if (Patio.Conducida == null) return null;
            var puntas = Patio.CorteDe(Patio.Conducida).Ocupacion().SelectMany(o => new[] { EnElPlano(o.tramo, o.desde), EnElPlano(o.tramo, o.hasta) }).ToList();
            return Trazado.Objetos.FirstOrDefault(o => Trazado.Ficha(o).DentroM.HasValue && puntas.All(p => Dentro(Trazado.Ficha(o), o, p)));
        }

        /// <summary>Guarda la locomotora que se conduce, y se pasa a la de maniobras. Deja libre la vía. Devuelve por qué no puede, o null.</summary>
        public string GuardarLocomotora()
        {
            if (Patio.VelocidadMs > 0) return "Primero para el tren";
            var o = CocheraDelTren(); if (o == null) return "Mete la locomotora entera en la cochera";
            var c = Patio.CorteDe(Patio.Conducida);
            if (c.Vehiculos.Any(v => !v.EsLocomotora)) return "Suelta antes los vagones";
            if (c.Vehiculos.Any(v => v.DeManiobras)) return "La de maniobras hace falta fuera";
            Patio.Quitar(c); foreach (var v in c.Vehiculos) guardadas.Add((o, v)); Patio.Conducir(Maniobras); return null;
        }

        /// <summary>Saca una locomotora a la vía de su cochera, y se conduce. Devuelve por qué no puede, o null.</summary>
        public string SacarLocomotora(Vehiculo locomotora)
        {
            if (Patio.AMano) return "Primero para el tren";
            int i = guardadas.FindIndex(g => g.locomotora == locomotora); if (i < 0) return "Esa locomotora no está en la cochera";
            var o = guardadas[i].cochera; var f = Trazado.Ficha(o);
            foreach (var t in Patio.Red.Definicion.Tramos)
                foreach (bool alFinal in new[] { true, false })
                {
                    if ((alFinal ? t.NodoB : t.NodoA).Tipo != TipoNodo.Topera) continue;
                    double desde = alFinal ? t.LongitudM - locomotora.LongitudM : 0, hasta = desde + locomotora.LongitudM; if (desde < 0 || hasta > t.LongitudM) continue;
                    var a = EnElPlano(t, desde); var b = EnElPlano(t, hasta);
                    if (!Dentro(f, o, a) || !Dentro(f, o, b) || !Patio.Libre(t.Id, desde, hasta)) continue;
                    guardadas.RemoveAt(i); locomotora.Girado = Math.Abs(Postura.Normal(Postura.Entre((a.x, -a.y), (b.x, -b.y)).Rumbo - Montaje.Mira(o).Rumbo)) < 90;       // con el extremo 1 hacia la puerta
                    Patio.Colocar(new[] { locomotora }, t.Id, desde); Patio.Conducir(locomotora); return null;
                }
            return "No hay sitio dentro de la cochera: deja libre una de sus vías";
        }

        // ---- obras

        // Los edificios que no se pueden quitar ahora.
        string EdificiosEnUso(Trazado nuevo)
        {
            if (Giro != null) return "Espera a que el puente acabe de girar";
            if (faenas.FirstOrDefault(f => !nuevo.Objetos.Contains(f.Edificio)) is Faena q) return q.Repone != null ? "Ahí está repostando una locomotora" : q.Gente ? "En esa estación está subiendo gente a un tren" : "Ese edificio está cargando un vagón";
            if (guardadas.Any(g => !nuevo.Objetos.Contains(g.cochera))) return "Hay locomotoras guardadas dentro: sácalas antes";
            return null;
        }
    }
}
