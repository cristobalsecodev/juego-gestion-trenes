using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>Gente que va junta en un tren.</summary>
    public sealed class Grupo
    {
        /// <summary>La estación en la que subió, y en la que se baja; null si en la primera que venga.</summary>
        public string Origen, Destino;
        public int Cuantos;
    }

    /// <summary>Un sitio en el que paran los trenes de viajeros. Es un edificio con andén.</summary>
    public sealed class Estacion
    {
        /// <summary>No cambia mientras el edificio siga en su sitio.</summary>
        public string Id { get; internal set; }
        public string Nombre { get; internal set; }
        public Trazado.Objeto Edificio { get; internal set; }
        /// <summary>El pueblo en el que está, o null.</summary>
        public Cliente Pueblo { get; internal set; }
        /// <summary>La vía que pasa por ella, o null si aún no pasa ninguna.</summary>
        public Tramo Via { get; internal set; }
        /// <summary>De dónde a dónde va el andén, desde el edificio y hacia donde mira; null si no le queda sitio.</summary>
        public (double desde, double hasta)? Anden { get; internal set; }
        public bool Sirve => Via != null && Anden != null;
        /// <summary>La gente que hay en el andén esperando un tren.</summary>
        public int Esperan => (int)(gente.Esperan + 1e-6);
        /// <summary>Los que han venido en tren y aún no han acabado lo que venían a hacer.</summary>
        public int DePaso => (int)Math.Ceiling(gente.Vuelven - 1e-6);
        internal Gente gente;
        internal static string IdDe(Trazado.Objeto o) => $"{o.X},{o.Fila}{(o.Girado ? "g" : "")}";
    }

    internal sealed class Gente { public string Id; public double Esperan, Vuelven; }

    // La gente: espera en las estaciones y viaja. Es lo que da un pueblo, como una mina da carbón. Nadie se enfada ni se va: no se pierde nada por tardar.
    public sealed partial class Partida
    {
        /// <summary>De cada cien habitantes, los que salen de viaje cada minuto; y lo que tardan en querer volver.</summary>
        const double SalenPorMinuto = 12, VueltaS = 120;
        /// <summary>Esperan como mucho tantos como viven en el pueblo, que llenan un tren de cercanías; si es muy pequeño, estos.</summary>
        const int EsperanMinimo = 40;
        /// <summary>Lo que para un tren: un rato fijo y algo más por cada uno que sube o baja.</summary>
        const double ParadaS = 8, PorViajeroS = 0.12, ParadaMaximaS = 40;
        /// <summary>El trozo de tren que tiene que quedar junto al andén para que se pueda subir.</summary>
        const double JuntoAlAndenM = 10;

        List<Estacion> estaciones = new List<Estacion>(); readonly Dictionary<string, Gente> gente = new Dictionary<string, Gente>();
        Trazado miradas; Patio miradasEn; double relojGente;
        readonly Queue<string> noticias = new Queue<string>();

        public IReadOnlyList<Estacion> Estaciones { get { Mirar(); return estaciones; } }
        public Estacion EstacionDe(string id) { Mirar(); return id == null ? null : estaciones.FirstOrDefault(e => e.Id == id); }
        Estacion EstacionDe(Trazado.Objeto o) { Mirar(); return estaciones.FirstOrDefault(e => e.Edificio == o); }
        /// <summary>Lo que ha pasado en las zonas desde la última vez, para contarlo.</summary>
        public string Noticia() => noticias.Count > 0 ? noticias.Dequeue() : null;

        // Vuelve a mirar qué estaciones y qué casas hay, si se ha construido algo.
        void Mirar()
        {
            if (miradas == Trazado && miradasEn == Patio) return; miradas = Trazado; miradasEn = Patio; var nuevas = new List<Estacion>(); var nombres = new Dictionary<string, int>();
            foreach (var o in Trazado.Objetos.Where(o => Trazado.Ficha(o).Anden != null))
            {
                string id = Estacion.IdDe(o); if (!gente.TryGetValue(id, out var g)) gente.Add(id, g = new Gente { Id = id }); var zona = Mundo?.ZonaEn(o.X, o.Fila);
                var via = Patio.Red.Definicion.Tramos.Where(t => t.Piezas.Any(p => p.Recta && (p.Inicio.Equals((o.X, o.Fila)) || p.Fin.Equals((o.X, o.Fila))))).OrderBy(t => t.Nombre == null ? 1 : 0).FirstOrDefault();
                string nombre = zona?.Nombre ?? (via?.Nombre is string v ? $"Estación de {v}" : "Estación"); nombres[nombre] = nombres.TryGetValue(nombre, out int n) ? ++n : n = 1;
                var e = estaciones.FirstOrDefault(x => x.Id == id) ?? new Estacion { Id = id, gente = g }; nuevas.Add(e);
                e.Edificio = o; e.Nombre = n > 1 ? $"{nombre} {n}" : nombre; e.Via = via; e.Anden = Trazado.Anden(o); e.Pueblo = clientes.FirstOrDefault(p => p.EsPueblo && p.Zona == zona);
            }
            estaciones = nuevas;
            foreach (var c in clientes.Where(c => c.EsPueblo)) c.Habitantes = Trazado.Objetos.Where(o => c.Zona.Contiene(o.X, o.Fila)).Sum(o => Trazado.Ficha(o).Habitantes);
        }

        // ---- subir y bajar

        // Dónde queda el centro del andén, en metros desde la cola del tren, y la mitad de lo que mide. Null si el camino no pasa por él.
        (double centro, double medio)? AndenEn(IEnumerable<Paso> camino, double inicioM, Estacion e)
        {
            if (!e.Sirve) return null; double s = -inicioM; var o = e.Edificio; var (desde, hasta) = e.Anden.Value;
            foreach (var p in camino)
                foreach (var z in p.Piezas)
                {
                    bool empieza = z.Recta && (p.Directo ? z.Inicio : z.Fin).Equals((o.X, o.Fila)), acaba = z.Recta && (p.Directo ? z.Fin : z.Inicio).Equals((o.X, o.Fila));
                    if (empieza || acaba) return ((empieza ? s : s + z.LargoM) + (p.Directo != o.Girado ? 1 : -1) * (desde + hasta) / 2, (hasta - desde) / 2);
                    s += z.LargoM;
                }
            return null;
        }
        double Junto(Corte tren, Estacion e) => AndenEn(tren.Camino, tren.InicioM, e) is var (centro, medio) ? Math.Min(tren.LongitudM, centro + medio) - Math.Max(0, centro - medio) : 0;

        /// <summary>La estación en la que está parado un tren de viajeros, o null.</summary>
        public Estacion EnEstacion(Corte tren) => tren.Vehiculos.All(v => v.Plazas == 0) || Patio.EnMarcha(tren) ? null : Estaciones.Select(e => (e, m: Junto(tren, e))).Where(x => x.m >= Math.Min(JuntoAlAndenM, tren.LongitudM)).OrderByDescending(x => x.m).Select(x => x.e).FirstOrDefault();

        // Las estaciones por las que pasa el recorrido que está haciendo ese tren; null si no hace ninguno.
        List<Estacion> Siguen(Corte tren) => recorridos.FirstOrDefault(r => tren.Vehiculos.Contains(r.Locomotora) && EnMarcha(r)) is Recorrido r ? r.Paradas.Select(x => EstacionDe(x.Estacion)).Where(e => e != null).Distinct().ToList() : null;
        static bool Baja(Grupo g, Estacion e, List<Estacion> siguen) => g.Origen != e.Id && (g.Destino == null || g.Destino == e.Id || siguen == null || !siguen.Any(x => x.Id == g.Destino));

        /// <summary>Cuántos bajarían y subirían si ese tren parara en una estación.</summary>
        public (int bajan, int suben) Moverian(Corte tren, Estacion e)
        {
            var siguen = Siguen(tren); int bajan = tren.Vehiculos.SelectMany(v => v.grupos).Where(g => Baja(g, e, siguen)).Sum(g => g.Cuantos);
            return (bajan, !HayOtra(e) ? 0 : Math.Min(e.Esperan, tren.Vehiculos.Sum(v => v.Plazas - v.Viajeros) + bajan));
        }
        /// <summary>Para contar lo que ha pasado en una parada.</summary>
        internal string CuentaDe(int bajan, int suben, Estacion e)
        {
            var r = new List<string>(); if (bajan > 0) r.Add($"{(bajan == 1 ? "ha" : "han")} bajado {bajan}"); if (suben > 0) r.Add($"{(suben == 1 ? "ha" : "han")} subido {suben}");
            return $"En «{e.Nombre}» " + (r.Count == 0 ? "no ha subido nadie" : string.Join(" y ", r) + ((suben > 0 ? suben : bajan) == 1 ? " viajero" : " viajeros")) + (suben == 0 && !HayOtra(e) ? ": hace falta otra estación a la que ir" : "");
        }
        // Si hay túneles, siempre hay a dónde ir: a otra ciudad.
        bool HayOtra(Estacion e) => Trazado.Llegada != null || Estaciones.Any(x => x != e && x.Sirve);

        /// <summary>
        /// La gente empieza a subir y bajar del tren que está parado en una estación. Lleva un rato, y al acabar puede seguir. Los que
        /// suben van a otra estación de su recorrido o, si no hace ninguno, a la primera distinta en la que pare. Devuelve por qué no puede, o null.
        /// </summary>
        public string Subir(Corte tren, Estacion e)
        {
            if (!e.Sirve) return PorQueNoSirve(e); if (tren.Vehiculos.All(v => v.Plazas == 0)) return "Ese tren no lleva viajeros"; if (Patio.EnMarcha(tren)) return "Primero para el tren";
            if (Junto(tren, e) < Math.Min(JuntoAlAndenM, tren.LongitudM)) return $"El tren no está en el andén de «{e.Nombre}»"; if (faenas.FirstOrDefault(f => tren.Vehiculos.Contains(f.Vagon)) is Faena q) return q.Gente ? "Ya está subiendo la gente" : Ocupado(tren);
            var (bajan, suben) = Moverian(tren, e); double s = Math.Min(ParadaMaximaS, ParadaS + PorViajeroS * (bajan + suben)); var v = tren.Vehiculos.First(x => x.Plazas > 0);
            faenas.Add(new Faena { Edificio = e.Edificio, Vagon = v, FaltaS = s, TotalS = s, DesvioM = Desvio(v, e.Edificio) ?? 0 }); return null;
        }
        internal static string PorQueNoSirve(Estacion e) => e.Via == null ? $"Por la estación de «{e.Nombre}» no pasa ninguna vía" : $"A la estación de «{e.Nombre}» no le queda sitio para el andén";

        // Bajan los que han llegado y suben los que caben.
        (int bajan, int suben) Mover(Corte tren, Estacion e)
        {
            var siguen = Siguen(tren); int bajan = 0, suben = 0;
            foreach (var v in tren.Vehiculos)
                foreach (var g in v.grupos.Where(g => Baja(g, e, siguen)).ToList())
                {
                    v.grupos.Remove(g); bajan += g.Cuantos; if (e.Pueblo == null) e.gente.Vuelven += g.Cuantos;
                    foreach (var p in new[] { e.Pueblo, EstacionDe(g.Origen)?.Pueblo }.Where(p => p != null).Distinct()) p.Viajeros += g.Cuantos;
                }
            if (!HayOtra(e)) return (bajan, 0);
            // El que sale de un pueblo va fuera de él, y el que está fuera vuelve a un pueblo. Si no se puede, a donde sea.
            var otras = siguen?.Where(x => x != e && x.Sirve).ToList(); if (otras != null && otras.Any(x => x.Pueblo != e.Pueblo)) otras.RemoveAll(x => x.Pueblo == e.Pueblo);
            var destinos = otras == null || otras.Count == 0 ? new List<string> { null } : otras.Select(x => x.Id).ToList();
            foreach (var v in tren.Vehiculos.Where(v => v.Plazas > v.Viajeros))
            {
                int n = Math.Min(v.Plazas - v.Viajeros, e.Esperan); if (n == 0) continue; e.gente.Esperan -= n;
                for (int i = 0; i < destinos.Count; i++)
                {
                    int parte = n * (i + 1) / destinos.Count - n * i / destinos.Count; if (parte == 0) continue; var g = v.grupos.FirstOrDefault(x => x.Origen == e.Id && x.Destino == destinos[i]);
                    if (g == null) v.grupos.Add(g = new Grupo { Origen = e.Id, Destino = destinos[i] }); g.Cuantos += parte;
                }
                suben += n;
            }
            return (bajan, suben);
        }

        // ---- el paso del tiempo

        void AvanzarGente(double segundos)
        {
            if ((relojGente += segundos) < 1) return; double dt = relojGente; relojGente = 0; if (clientes.Count == 0) return; Mirar();
            foreach (var p in clientes.Where(c => c.EsPueblo))
            {
                var suyas = estaciones.Where(e => e.Pueblo == p && e.Sirve).ToList(); if (suyas.Count == 0) continue; double tope = (double)Math.Max(EsperanMinimo, p.Habitantes) / suyas.Count;
                foreach (var e in suyas) if (e.gente.Esperan < tope) e.gente.Esperan = Math.Min(tope, e.gente.Esperan + p.Habitantes * SalenPorMinuto / 6000 * dt / suyas.Count);
            }
            foreach (var g in estaciones.Where(e => e.Pueblo == null).Select(e => e.gente)) { double n = Math.Min(g.Vuelven, Math.Max(g.Vuelven, 10) * dt / VueltaS); g.Vuelven -= n; g.Esperan += n; }
        }

        // ---- pedir trenes

        /// <summary>El jugador quiere un tren de viajeros, de los de <see cref="Catalogo.TrenesViajeros"/>. Espera fuera, como los demás. Falso si ya esperan demasiados.</summary>
        public bool PedirTrenDeViajeros(string id)
        {
            if (esperan.Count(t => t.DeViajeros) >= EsperaMaxima) return false; Llega(Catalogo.TrenesViajeros.First(x => x.Id == id)); return true;
        }
        void Llega(FichaTrenViajeros f)
        {
            var tren = new TrenEntrante { Numero = siguienteTren++ };
            tren.Vehiculos.Add(Vehiculo.Nueva(NuevoId(), f.Unidad != null ? Catalogo.Unidades[f.Unidad] : Catalogo.Locomotoras[f.Locomotora], false, true));
            foreach (string c in f.Coches) tren.Vehiculos.Add(Vehiculo.SinCarga(NuevoId(), Catalogo.Remolque(c), true));
            esperan.Add(tren);
        }
    }
}
