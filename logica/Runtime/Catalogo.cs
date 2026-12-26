using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Newtonsoft.Json;
using Newtonsoft.Json.Serialization;

namespace Trenes.Logica
{
    /// <summary>Ficha de una locomotora, de datos/locomotoras, o de un tren de viajeros que se mueve solo, de datos/unidades.</summary>
    public sealed class FichaLocomotora
    {
        public string Id, Nombre, Tipo, Modelo;
        public double PotenciaKw, VelocidadMaxKmh, MasaT, LongitudM;
        public double? EsfuerzoArranqueKn, MasaAdherenteT;
        // Para dibujarla: ver Colocacion. Las posiciones a lo largo crecen hacia el extremo 2, menos los apoyos de grupo.
        public double DistanciaPivotesM, RadioRuedaM;
        public double? RadioRuedaLibreM;
        [JsonProperty("enganche_1_m")] public double? Enganche1M;
        [JsonProperty("enganche_2_m")] public double? Enganche2M;
        public List<double> BogiesM, ApoyosGrupoM;
        public FichaTender Tender;
        /// <summary>Las locomotoras de dos secciones iguales (la ČS7): el modelo es una y va dos veces. Las demás no lo traen.</summary>
        public List<Mitad> Secciones;
        /// <summary>El puesto de conducción por dentro. Si hay dos cabinas, la del extremo 2 es el mismo modelo girado. Con dos secciones, cada una lleva la suya.</summary>
        public string ModeloCabina;
        public int Cabinas;
        /// <summary>Lo que marca el velocímetro con la aguja al final.</summary>
        public double VelocimetroKmh;
        /// <summary>Solo en las unidades, que son varios coches que no se separan: cada uno en su sitio, del extremo 1 al 2.</summary>
        [JsonIgnore] public List<CocheDeUnidad> Coches;
        [JsonIgnore] public int Plazas;

        [JsonIgnore] public bool EsUnidad => Coches != null;
        [JsonIgnore] public bool EsElectrica => Tipo == "electrica" || Tipo == "unidad_electrica";

        /// <summary>Si la ficha no trae el esfuerzo, se estima con una adherencia prudente de 0,22.</summary>
        [JsonIgnore] public double EsfuerzoN => 1000 * (EsfuerzoArranqueKn ?? 0.22 * Fisica.G * (MasaAdherenteT ?? MasaT));
    }

    public sealed class CocheDeUnidad
    {
        public FichaCoche Ficha;
        /// <summary>Del centro de la unidad al origen del coche, hacia el extremo 1.</summary>
        public double CentroM;
        public bool Girado;
    }

    /// <summary>Uno de los coches con los que se hace una unidad.</summary>
    public sealed class FichaCoche
    {
        public string Nombre, Modelo, ModeloCabina;
        public bool Motor, Cabina;
        public double MasaT, LongitudM, RadioRuedaM, VelocimetroKmh;
        public int Plazas;
        public double? DistanciaPivotesM, DistanciaEjesM;
        [JsonProperty("enganche_1_m")] public double Enganche1M;
        [JsonProperty("enganche_2_m")] public double Enganche2M;
    }

    /// <summary>Una unidad tal como viene en datos/unidades. En el juego es una <see cref="FichaLocomotora"/> con sus coches.</summary>
    public sealed class FichaUnidad
    {
        public string Id, Nombre, Tipo;
        public double PotenciaKw, VelocidadMaxKmh;
        public double? EsfuerzoArranqueKn;
        /// <summary>Los coches comparten bogie. Esas aún no se saben colocar en la vía.</summary>
        public bool Articulada;
        public Dictionary<string, FichaCoche> Coches = new Dictionary<string, FichaCoche>();
        public List<Composicion> Composiciones = new List<Composicion>();

        public sealed class Composicion { public string Nombre; public List<Puesto> Coches = new List<Puesto>(); }
        public sealed class Puesto { public string Coche; public bool Girado; }

        internal FichaLocomotora Montar()
        {
            var c = Composiciones[0].Coches.Select(x => (ficha: Coches[x.Coche], x.Girado)).ToList(); double largo = c.Sum(x => x.ficha.LongitudM), s = largo / 2; var primero = c[0].ficha;
            var r = new FichaLocomotora
            {
                Id = Id, Nombre = Nombre, Tipo = Tipo, Modelo = primero.Modelo, PotenciaKw = PotenciaKw, VelocidadMaxKmh = VelocidadMaxKmh, EsfuerzoArranqueKn = EsfuerzoArranqueKn, LongitudM = largo,
                MasaT = c.Sum(x => x.ficha.MasaT), MasaAdherenteT = c.Where(x => x.ficha.Motor).Sum(x => x.ficha.MasaT), Plazas = c.Sum(x => x.ficha.Plazas), RadioRuedaM = primero.RadioRuedaM,
                ModeloCabina = primero.ModeloCabina, VelocimetroKmh = primero.VelocimetroKmh, Cabinas = c.Count(x => x.ficha.Cabina), Coches = new List<CocheDeUnidad>(),
            };
            foreach (var (f, girado) in c) { r.Coches.Add(new CocheDeUnidad { Ficha = f, Girado = girado, CentroM = s - (girado ? f.Enganche2M : f.Enganche1M) }); s -= f.LongitudM; }
            return r;
        }
    }

    /// <summary>Un tren de viajeros que se puede pedir, de datos/trenes_viajeros.json: una unidad, o una locomotora con coches.</summary>
    public sealed class FichaTrenViajeros
    {
        public string Id, Nombre, Unidad, Locomotora;
        public List<string> Coches = new List<string>();
    }

    public sealed class FichaTender
    {
        public string Modelo;
        public double DistanciaPivotesM, RadioRuedaM;
        [JsonProperty("enganche_1_m")] public double Enganche1M;
    }

    /// <summary>Ficha de un vagón, de datos/vagones. Las medidas opcionales dicen cómo se carga cada tipo.</summary>
    public sealed class FichaVagon
    {
        public string Id, Nombre, Tipo, Modelo;
        /// <summary>Solo en los coches de viajeros, de datos/coches.</summary>
        public int Plazas, Clase;
        public bool Cafeteria;
        /// <summary>Cómo se pide un coche: «primera», «segunda» o «cafeteria». Null si es un vagón.</summary>
        [JsonIgnore] public string TipoDeCoche => Plazas == 0 ? null : Cafeteria ? "cafeteria" : Clase == 1 ? "primera" : "segunda";
        public List<string> Mercancias = new List<string>();
        public double TaraT, CargaMaxT, VelocidadMaxKmh, LongitudM;
        public double? VolumenM3, LargoUtilM, SeparacionCochesM, DistanciaPivotesM, DistanciaEjesM;
        public double RadioRuedaM;
        public int? CapacidadTeu;
        public List<double> HuecosCargaM;
        public List<Cuna> Cunas;
        public List<Piso> Pisos;
        public List<Mitad> Mitades;
    }

    public sealed class Cuna { public double CargaMaxT, PosicionM; public Dictionary<string, double> AlturaM = new Dictionary<string, double>(); }
    public sealed class Piso { public double DesdeM, HastaM, AlturaM; public double? AltoLibreM; }
    public sealed class Mitad { public double CentroM; public bool Girado; }

    /// <summary>Ficha de una carga suelta, de datos/cargas.</summary>
    public sealed class FichaCarga
    {
        public string Id, Nombre, Mercancia, Subtipo, Modelo;
        public double LongitudM, AlturaM;
        public double? MasaT, MasaMaxT;
        public int? Teu;

        /// <summary>Un contenedor no tiene masa fija: se cuenta lleno a tres cuartos de su máximo.</summary>
        [JsonIgnore] public double MasaEnVagonT => MasaT ?? 0.75 * (MasaMaxT ?? 0);
    }

    /// <summary>Nombre y densidad de una mercancía, de datos/mercancias.json.</summary>
    public sealed class FichaMercancia
    {
        public string Id, Nombre;
        [JsonProperty("densidad_t_m3")] public double? DensidadTM3;
        public Dictionary<string, string> Subtipos = new Dictionary<string, string>();
    }

    /// <summary>
    /// Un edificio o una instalación que el jugador puede poner, de datos/construcciones.json. La huella son rectángulos
    /// [derecha, avance, derecha, avance] en metros desde su origen: por ahí no puede pasar una vía ni haber otra cosa.
    /// </summary>
    public sealed class FichaConstruccion
    {
        public string Id, Nombre, Grupo, Modelo;
        public List<double[]> HuellaM = new List<double[]>();
        /// <summary>Solo en el puente giratorio: la huella es un círculo.</summary>
        public double? RadioM;
        /// <summary>Va donde acaba una vía, en lugar de la topera.</summary>
        public bool AlFinal;
        /// <summary>Metros de vía que caben dentro, desde su origen. Las que acaban ahí no llevan topera, sino calzos.</summary>
        public double? DentroM;
        /// <summary>Solo en los que cargan vagones.</summary>
        public FichaCargadero Carga;
        /// <summary>Solo en el puente giratorio: lo que tarda en dar media vuelta.</summary>
        public double? SegundosGiro;
        /// <summary>Solo en las estaciones: el andén, que va a su lado de la vía y en el que paran los trenes de viajeros.</summary>
        public FichaAnden Anden;
        /// <summary>La gente que vive en él. Los habitantes de un pueblo son los de sus casas.</summary>
        public int Habitantes;
    }

    /// <summary>
    /// Un andén. Se hace con módulos de 6 m y una rampa en cada punta, y es todo lo largo que se puede: si por su lado pasa otra
    /// vía o hay un edificio, llega hasta allí. Así nunca impide construir.
    /// </summary>
    public sealed class FichaAnden
    {
        /// <summary>Lo que mide sin las rampas, si nada lo corta. El edificio queda en el centro.</summary>
        public double LargoM;
        /// <summary>Bancos, farolas y carteles: los que caen en el trozo que hay.</summary>
        public List<CosaDeAnden> Cosas = new List<CosaDeAnden>();
    }

    public sealed class CosaDeAnden { public string Modelo; public double DerechaM, Giro, AlturaM = Montaje.AltoAndenM; public List<double> AvancesM = new List<double>(); }

    /// <summary>
    /// Qué carga un edificio, y también vacía: así una carga equivocada tiene arreglo. El punto de carga es su origen, en el eje de la vía.
    /// </summary>
    public sealed class FichaCargadero
    {
        public List<string> Mercancias = new List<string>();
        /// <summary>Lo que tarda con cada vagón.</summary>
        public double Segundos;
    }

    /// <summary>Todas las fichas que necesita el juego.</summary>
    public sealed class Catalogo
    {
        public readonly Dictionary<string, FichaLocomotora> Locomotoras = new Dictionary<string, FichaLocomotora>();
        public readonly Dictionary<string, FichaVagon> Vagones = new Dictionary<string, FichaVagon>();
        public readonly Dictionary<string, FichaCarga> Cargas = new Dictionary<string, FichaCarga>();
        public readonly Dictionary<string, FichaMercancia> Mercancias = new Dictionary<string, FichaMercancia>();

        /// <summary>Los trenes de viajeros que se mueven solos y los coches que lleva una locomotora. Van aparte porque no llegan con las mercancías: los pide el jugador.</summary>
        public readonly Dictionary<string, FichaLocomotora> Unidades = new Dictionary<string, FichaLocomotora>();
        public readonly Dictionary<string, FichaVagon> Coches = new Dictionary<string, FichaVagon>();
        public readonly List<FichaTrenViajeros> TrenesViajeros = new List<FichaTrenViajeros>();

        public readonly Dictionary<string, FichaConstruccion> Construcciones = new Dictionary<string, FichaConstruccion>();
        /// <summary>Con qué se hacen los mundos por zonas.</summary>
        public FichaMundo Mundo { get; private set; } = new FichaMundo();

        /// <summary>Lee la carpeta «datos» del repositorio.</summary>
        public static Catalogo DesdeCarpeta(string datos)
        {
            var c = new Catalogo();
            foreach (var f in Fichas(datos, "locomotoras")) c.AnadirLocomotora(File.ReadAllText(f));
            foreach (var f in Fichas(datos, "vagones")) c.AnadirVagon(File.ReadAllText(f));
            foreach (var f in Fichas(datos, "cargas")) c.AnadirCarga(File.ReadAllText(f));
            foreach (var f in Fichas(datos, "unidades")) c.AnadirUnidad(File.ReadAllText(f));
            foreach (var f in Fichas(datos, "coches")) c.AnadirCoche(File.ReadAllText(f));
            c.AnadirTrenesViajeros(File.ReadAllText(Path.Combine(datos, "trenes_viajeros.json")));
            c.AnadirMercancias(File.ReadAllText(Path.Combine(datos, "mercancias.json")));
            c.AnadirConstrucciones(File.ReadAllText(Path.Combine(datos, "construcciones.json")));
            c.AnadirMundo(File.ReadAllText(Path.Combine(datos, "mundo.json")));
            return c;
        }

        // En orden fijo, para que una misma semilla dé siempre la misma partida.
        static IEnumerable<string> Fichas(string datos, string carpeta) =>
            Directory.GetFiles(Path.Combine(datos, carpeta), "*.json").OrderBy(f => f, StringComparer.Ordinal);

        // Con el texto de cada ficha, para cuando Unity las lea por su cuenta.
        public void AnadirLocomotora(string json) { var f = Json.Leer<FichaLocomotora>(json); Locomotoras.Add(f.Id, f); }
        public void AnadirVagon(string json) { var f = Json.Leer<FichaVagon>(json); Vagones.Add(f.Id, f); }
        public void AnadirCarga(string json) { var f = Json.Leer<FichaCarga>(json); Cargas.Add(f.Id, f); }
        /// <summary>Las articuladas no se añaden: ver <see cref="FichaUnidad.Articulada"/>.</summary>
        public void AnadirUnidad(string json) { var f = Json.Leer<FichaUnidad>(json); if (!f.Articulada) Unidades.Add(f.Id, f.Montar()); }
        public void AnadirCoche(string json) { var f = Json.Leer<FichaVagon>(json); if (f.Tipo == "coche_viajeros") Coches.Add(f.Id, f); }
        public void AnadirTrenesViajeros(string json) => TrenesViajeros.AddRange(Json.Leer<List<FichaTrenViajeros>>(json));
        public void AnadirMercancias(string json) { foreach (var f in Json.Leer<List<FichaMercancia>>(json)) Mercancias.Add(f.Id, f); }

        public void AnadirConstrucciones(string json) { foreach (var f in Json.Leer<List<FichaConstruccion>>(json)) Construcciones.Add(f.Id, f); }

        public void AnadirMundo(string json) => Mundo = Json.Leer<FichaMundo>(json);

        /// <summary>Nombre para enseñar al jugador. Con subtipo, el del subtipo: «carros de combate».</summary>
        public string NombreMercancia(string mercancia, string subtipo = null)
        {
            if (!Mercancias.TryGetValue(mercancia, out var m)) return mercancia;
            return subtipo != null && m.Subtipos.TryGetValue(subtipo, out var n) ? n : m.Nombre;
        }
    }

    /// <summary>JSON con los nombres como en las fichas: LongitudM es longitud_m.</summary>
    public static class Json
    {
        static readonly JsonSerializerSettings Ajustes = new JsonSerializerSettings
        {
            ContractResolver = new DefaultContractResolver { NamingStrategy = new SnakeCaseNamingStrategy() },
            NullValueHandling = NullValueHandling.Ignore,
            Formatting = Formatting.Indented,
        };

        public static T Leer<T>(string json) => JsonConvert.DeserializeObject<T>(json, Ajustes);
        public static string Escribir(object o) => JsonConvert.SerializeObject(o, Ajustes);
    }
}
