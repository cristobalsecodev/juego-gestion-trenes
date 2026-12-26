using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Newtonsoft.Json;
using Newtonsoft.Json.Serialization;

namespace Trenes.Logica
{
    /// <summary>Ficha de una locomotora, de datos/locomotoras.</summary>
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

        [JsonIgnore] public bool EsElectrica => Tipo == "electrica";

        /// <summary>Si la ficha no trae el esfuerzo, se estima con una adherencia prudente de 0,22.</summary>
        [JsonIgnore] public double EsfuerzoN => 1000 * (EsfuerzoArranqueKn ?? 0.22 * Fisica.G * (MasaAdherenteT ?? MasaT));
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
    }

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
