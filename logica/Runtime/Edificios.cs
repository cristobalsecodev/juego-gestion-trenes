using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>Un vagón que se está cargando o descargando.</summary>
    public sealed class Faena
    {
        public Trazado.Objeto Edificio { get; internal set; }
        public Vehiculo Vagon { get; internal set; }
        /// <summary>Lo que se le mete; null si se está vaciando.</summary>
        public Contenido Contenido { get; internal set; }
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
        public IEnumerable<Trazado.Objeto> Cargaderos => Trazado.Objetos.Where(o => Trazado.Ficha(o).Carga != null && Trazado.Piezas.Any(p => p.Inicio.Equals((o.X, o.Fila)) || p.Fin.Equals((o.X, o.Fila))));

        /// <summary>Las mercancías que un edificio puede cargar donde está. En un mundo, y si no se ha elegido otra cosa, solo las que da su zona.</summary>
        public IEnumerable<string> LoQueCarga(Trazado.Objeto o) => Trazado.Ficha(o).Carga.Mercancias.Where(m => Mundo == null || Mundo.Da(Catalogo, o.X, o.Fila, m));

        /// <summary>Lo que un edificio le puede meter a un vagón.</summary>
        IEnumerable<(string mercancia, string subtipo)> Cabe(Trazado.Objeto o, FichaVagon v) =>
            LoQueCarga(o).Where(v.Mercancias.Contains).SelectMany(m => Catalogo.Mercancias[m].Subtipos.Count == 0 ? new[] { (m, (string)null) }
                : Catalogo.Mercancias[m].Subtipos.Keys.Where(s => Cargador.Elegir(v, m, s, Catalogo, new Azar(1)) != null).Select(s => (m, s)));

        /// <summary>Lo que se le puede meter a un vagón con los edificios que hay en la playa.</summary>
        public IEnumerable<(string mercancia, string subtipo)> SePuedeCargar(FichaVagon v) => Cargaderos.SelectMany(o => Cabe(o, v)).Distinct();

        /// <summary>
        /// Los vagones a los que llega un edificio. Normalmente es solo el que está en su punto de carga. Una rampa está al final de
        /// la vía, y los vehículos pasan de un vagón a otro: llega a varios, empezando por el más cercano.
        /// </summary>
        List<Vehiculo> AlAlcance(Trazado.Objeto o)
        {
            var f = Trazado.Ficha(o);
            foreach (var c in Patio.Cortes)
            {
                if (!(c.MetrosHasta(o.X, o.Fila) is double s) || s < -AlcanceRampaM || s > c.LongitudM + AlcanceRampaM) continue;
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
            if (Patio.VelocidadMs > 0 && Patio.CorteDe(vagon).Vehiculos.Contains(Patio.Conducida)) return "Primero para el tren";
            double s = Trazado.Ficha(o.Edificio).Carga.Segundos;
            faenas.Add(new Faena { Edificio = o.Edificio, Vagon = vagon, Contenido = mercancia == null ? null : Cargador.Elegir(vagon.Vagon, mercancia, subtipo, Catalogo, azar), FaltaS = s, TotalS = s, DesvioM = Desvio(vagon, o.Edificio) ?? 0 });
            return null;
        }

        double? Desvio(Vehiculo v, Trazado.Objeto o) { var c = Patio.CorteDe(v); return c.MetrosHasta(o.X, o.Fila) is double s ? Math.Abs(s - c.InicioDe(v) - v.LongitudM / 2) : (double?)null; }

        void AvanzarEdificios(double segundos, List<Evento> eventos)
        {
            void Paso(TipoEvento t) => eventos.Add(new Evento(t, Motivo.Ninguno, 0));
            foreach (var f in faenas.ToList())
            {
                if (!Patio.Vehiculos.Contains(f.Vagon) || !(Desvio(f.Vagon, f.Edificio) is double d) || Math.Abs(d - f.DesvioM) > PasoM) { faenas.Remove(f); Paso(TipoEvento.CargaInterrumpida); continue; }
                if ((f.FaltaS -= segundos) > 0) continue;
                faenas.Remove(f);
                if (f.Contenido != null) f.Vagon.Cargar(f.Contenido); else f.Vagon.Vaciar();
                Paso(f.Contenido != null ? TipoEvento.CargaTerminada : TipoEvento.DescargaTerminada);
            }
            if (Giro != null && (Giro.FaltaS = Math.Max(0, Giro.FaltaS - segundos)) <= 0) { Giro.Tren.MediaVuelta(); Giro = null; Paso(TipoEvento.GiroTerminado); }
        }

        /// <summary>
        /// Metros que faltan, en el sentido de la marcha, para dejar bien puesto el siguiente vagón vacío que hace falta cargar, o la
        /// locomotora en el centro del puente giratorio. Sirve para ayudar a parar en el sitio. Null si no hay ninguno.
        /// Con una vía, solo cuentan los edificios que están en ella.
        /// </summary>
        public double? HastaElSitio(double hastaM, Tramo en = null)
        {
            if (Patio.Conducida == null || Giro != null) return null;
            var sitios = Cargaderos.Where(o => !Trazado.Ficha(o).AlFinal).ToList(); var puentes = Trazado.Objetos.Where(o => Trazado.Ficha(o).RadioM.HasValue).ToList();
            if (en != null) { bool Aqui(Trazado.Objeto o) => Corte.MetrosHasta(new[] { new Paso(en, true) }, 0, o.X, o.Fila).HasValue; sitios = sitios.Where(Aqui).ToList(); puentes = puentes.Where(Aqui).ToList(); }
            if (sitios.Count + puentes.Count == 0) return null;
            var (tren, camino) = Patio.PorDelante(hastaM); double? mejor = null;
            void Mirar(double d) { if (d > MargenParadaM && d <= hastaM && !(mejor < d)) mejor = d; }
            foreach (var o in sitios)
            {
                if (!(Corte.MetrosHasta(camino, tren.InicioM, o.X, o.Fila) is double s)) continue;
                var util = Pedido.Lineas.Where(l => Patio.Vehiculos.Count(l.Vale) < l.Cantidad).ToList(); double desde = 0;
                foreach (var v in tren.Vehiculos) { if (v.Vacio && Cabe(o, v.Vagon).Any(x => util.Any(l => l.Mercancia == x.mercancia && l.Subtipo == x.subtipo))) Mirar(s - desde - v.LongitudM / 2); desde += v.LongitudM; }
            }
            if (tren.Vehiculos.All(v => v.EsLocomotora) && tren.LongitudM <= LargoPuenteM)
                foreach (var o in puentes) if (Corte.MetrosHasta(camino, tren.InicioM, o.X, o.Fila) is double s) Mirar(s - tren.LongitudM / 2);
            return mejor;
        }

        // ---- los vagones que llegan vacíos

        // Las mercancías de un tren que llega cuyos vagones vienen vacíos. Con un cargadero en la playa, casi siempre viene alguna que se carga en él.
        HashSet<string> LlegaranVacios(List<string> mercancias)
        {
            var r = new HashSet<string>(); if (PedidosCumplidos < PedidosSinVacios) return r;
            var aqui = Cargaderos.SelectMany(LoQueCarga).Distinct().Where(m => Catalogo.Vagones.Values.Any(v => v.Mercancias.Contains(m))).ToList();
            if (aqui.Count == 0) return r;
            if (!mercancias.Any(aqui.Contains) && azar.Entre(0, 3) > 0) mercancias[mercancias.Count - 1] = azar.Elegir(aqui);
            foreach (var m in mercancias.Where(aqui.Contains)) if (azar.Entre(0, 2) > 0) r.Add(m);
            return r;
        }

        // Para inventar el pedido, un vagón vacío cuenta como si ya llevara lo que se le puede cargar, y lo más pesado que puede ir.
        IEnumerable<Vehiculo> ComoSiCargados()
        {
            var vacios = Vagones.Where(v => v.Vacio).ToList(); if (vacios.Count == 0) return Vagones;
            var cuantos = Vagones.Where(v => !v.Vacio).GroupBy(v => (v.Mercancia, v.Subtipo)).ToDictionary(g => g.Key, g => g.Count()); var r = Vagones.Where(v => !v.Vacio).ToList();
            foreach (var v in vacios)
            {
                var puede = SePuedeCargar(v.Vagon).ToList(); if (puede.Count == 0) continue;       // se ha quitado su cargadero: no se cuenta con él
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

        /// <summary>Da media vuelta a lo que hay en el puente. Mientras gira, no se mueve ningún tren. Devuelve por qué no puede, o null.</summary>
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
                    var (cx, cz) = Eje.Sitio(Giro.Puente.X, Giro.Puente.Fila); var centro = new Postura(cx, cz, 0);
                    foreach (var q in x.cuerpos) { var (de, av, gi) = centro.Relativa(q.Postura); q.Postura = new Postura(cx, cz, Giro.Grados).Mover(de, av, gi); }
                }
                yield return x;
            }
        }

        // ---- cochera

        // Los puntos de la cuadrícula que quedan dentro de una cochera: de la puerta al fondo, en sus dos vías.
        static bool Dentro(FichaConstruccion f, Trazado.Objeto o, double x, double fila)
        {
            double m = (x - o.X) * Trazado.CeldaM * (o.Girado ? -1 : 1), lado = (fila - o.Fila) * (o.Girado ? -1 : 1);
            return m >= -1 && m <= f.DentroM && (Math.Abs(lado) < 0.01 || Math.Abs(lado - 1) < 0.01);
        }

        static (double x, double fila) EnCuadricula(Tramo t, double metros)
        {
            foreach (var z in t.Piezas) { if (metros <= z.LargoM + Corte.Eps) { var (x, y) = z.En(metros); return (x / Trazado.CeldaM, y / Trazado.SeparacionM); } metros -= z.LargoM; }
            var u = t.Piezas[t.Piezas.Count - 1]; return (u.FinX, u.FinFila);
        }

        /// <summary>La cochera en la que está entero el tren que se conduce, o null.</summary>
        public Trazado.Objeto CocheraDelTren()
        {
            if (Patio.Conducida == null) return null;
            var puntas = Patio.CorteDe(Patio.Conducida).Ocupacion().SelectMany(o => new[] { EnCuadricula(o.tramo, o.desde), EnCuadricula(o.tramo, o.hasta) }).ToList();
            return Trazado.Objetos.FirstOrDefault(o => Trazado.Ficha(o).DentroM.HasValue && puntas.All(p => Dentro(Trazado.Ficha(o), o, p.x, p.fila)));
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
            if (Patio.VelocidadMs > 0) return "Primero para el tren";
            int i = guardadas.FindIndex(g => g.locomotora == locomotora); if (i < 0) return "Esa locomotora no está en la cochera";
            var o = guardadas[i].cochera; var f = Trazado.Ficha(o);
            foreach (var t in Patio.Red.Definicion.Tramos)
                foreach (bool alFinal in new[] { true, false })
                {
                    if ((alFinal ? t.NodoB : t.NodoA).Tipo != TipoNodo.Topera) continue;
                    double desde = alFinal ? t.LongitudM - locomotora.LongitudM : 0, hasta = desde + locomotora.LongitudM; if (desde < 0 || hasta > t.LongitudM) continue;
                    var (x0, f0) = EnCuadricula(t, desde); var (x1, f1) = EnCuadricula(t, hasta);
                    if (!Dentro(f, o, x0, f0) || !Dentro(f, o, x1, f1) || !Patio.Libre(t.Id, desde, hasta)) continue;
                    guardadas.RemoveAt(i); locomotora.Girado = new Paso(t, true).ALaDerecha(desde) != o.Girado;       // con el extremo 1 hacia la puerta
                    Patio.Colocar(new[] { locomotora }, t.Id, desde); Patio.Conducir(locomotora); return null;
                }
            return "No hay sitio dentro de la cochera: deja libre una de sus vías";
        }

        // ---- obras

        // Los edificios que no se pueden quitar ahora.
        string EdificiosEnUso(Trazado nuevo)
        {
            if (Giro != null) return "Espera a que el puente acabe de girar";
            if (faenas.Any(f => !nuevo.Objetos.Contains(f.Edificio))) return "Ese edificio está cargando un vagón";
            if (guardadas.Any(g => !nuevo.Objetos.Contains(g.cochera))) return "Hay locomotoras guardadas dentro: sácalas antes";
            return null;
        }
    }
}
