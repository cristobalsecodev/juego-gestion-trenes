using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices.JavaScript;
using System.Text;
using Trenes.Logica;

namespace Trenes.Prototipo
{
    /// <summary>Lo que la página puede pedirle al juego.</summary>
    public static partial class Puente
    {
        static Catalogo catalogo;
        static string patio, soloLinea;
        /// <summary>El último mundo que se ha enseñado en la pantalla de elegirlo. Es el que se juega si se acepta.</summary>
        static (Mundo mundo, Trazado trazado) boceto;
        static Partida partida;
        static Conductor conductor = new Conductor();
        static List<string> eventos = new List<string>();
        /// <summary>Las vías de antes de cada obra, para deshacerla.</summary>
        static readonly List<Trazado> obras = new List<Trazado>();

        public static void Main()
        {
            catalogo = new Catalogo();
            var asm = typeof(Puente).Assembly;
            foreach (var n in asm.GetManifestResourceNames().OrderBy(n => n, StringComparer.Ordinal))
            {
                using var r = new StreamReader(asm.GetManifestResourceStream(n), Encoding.UTF8);
                string json = r.ReadToEnd();
                if (n.StartsWith("locomotoras/")) catalogo.AnadirLocomotora(json);
                else if (n.StartsWith("vagones/")) catalogo.AnadirVagon(json);
                else if (n.StartsWith("unidades/")) catalogo.AnadirUnidad(json);
                else if (n.StartsWith("coches/")) catalogo.AnadirCoche(json);
                else if (n == "trenes_viajeros") catalogo.AnadirTrenesViajeros(json);
                else if (n.StartsWith("cargas/")) catalogo.AnadirCarga(json);
                else if (n == "mercancias") catalogo.AnadirMercancias(json);
                else if (n == "construcciones") catalogo.AnadirConstrucciones(json);
                else if (n == "mundo") catalogo.AnadirMundo(json);
                else if (n == "patios/patio_linea") soloLinea = json;
                else if (n.StartsWith("patios/")) patio = json;
            }
        }

        static Patio P => partida.Patio;
        static Trazado Leer(string json) => Trazado.DesdeJson(json, catalogo.Construcciones);
        static IEnumerable<Vehiculo> EnOrden => P.Vehiculos.OrderBy(v => v.Id, StringComparer.Ordinal);
        static Vehiculo V(string id) => P.Vehiculos.FirstOrDefault(v => v.Id == id);

        /// <summary>Las partidas de antes de que el terreno creciera ganan el sitio que les falta.</summary>
        static bool gastan;
        /// <summary>Si las locomotoras gastan agua y combustible. Vale para todas las partidas.</summary>
        [JSExport] public static void Gastan(bool si) { gastan = si; if (partida != null) partida.Gastan = si; }
        static void Empezar(Partida p) { partida = p; p.Gastan = gastan; conductor = new Conductor(); cede = null; obras.Clear(); if (p.Mundo == null && p.Trazado.Llegada == null) p.Construir(p.Trazado.ConTerreno(Leer(patio).Limites)); }

        [JSExport] public static void Nueva(int semilla) => Empezar(Partida.Nueva(catalogo, Leer(patio).ConTuneles((ulong)semilla).SinUnir(), (ulong)semilla));

        // ---- el mundo

        /// <summary>Qué se puede elegir: los tamaños y las zonas.</summary>
        [JSExport]
        public static string Zonas() => Json.Escribir(new
        {
            tamanos = catalogo.Mundo.Tamanos.Select(t => new { id = t.Id, nombre = t.Nombre, zonas = t.Zonas, pueblos = t.Pueblos, ancho = t.Celdas * Trazado.CeldaM, alto = t.Filas * Trazado.SeparacionM }),
            zonas = catalogo.Mundo.Zonas.Select(z => new { id = z.Id, nombre = z.Nombre, viajeros = z.Viajeros, mercancias = z.Mercancias.Select(m => new { id = m, nombre = catalogo.NombreMercancia(m) }) }),
        });
        /// <summary>Inventa un mundo y lo enseña, sin tocar la partida. Las zonas van separadas por comas. «Escarpado» va de 0 a 100.</summary>
        [JSExport]
        public static string Boceto(string zonas, string tamano, int semilla, int escarpado, bool conRio, bool conPlaya)
        {
            boceto = Mundo.Inventar(catalogo, Leer(conPlaya ? patio : soloLinea), zonas.Split(',', StringSplitOptions.RemoveEmptyEntries), tamano, (ulong)semilla, escarpado, conRio); var t = boceto.trazado;
            return Json.Escribir(new { celda = Trazado.CeldaM, fila = Trazado.SeparacionM, terreno = t.Limites, bocas = Bocas(t), playa = t.Piezas.Where(p => p.Curva == null && p.Fila != t.Salida.Fila && p.Fila != t.Llegada.Fila).Average(p => p.X) * Trazado.CeldaM, mundo = Paisaje(boceto.mundo, t), lineas = t.Piezas.Select(Linea), huellas = t.Objetos.SelectMany(o => t.Huella(o)).Select(Lados) });
        }
        // Dónde se mete en su túnel cada una de las dos líneas, y si es por la que se llega. Vacío en las partidas de antes de que las hubiera.
        static object Bocas(Trazado t) => t.Llegada == null ? new object[0] : new[] { t.Llegada, t.Salida }.Select(b => (object)new { llegada = b == t.Llegada, x = Math.Round((b.X > b.ProtegidaDesdeX ? t.Limites.XMax : t.Limites.XMin) * Trazado.CeldaM, 2), y = Math.Round(b.Fila * Trazado.SeparacionM, 2), derecha = b.X > b.ProtegidaDesdeX }).ToArray();
        /// <summary>Empieza a jugar en el mundo del último boceto.</summary>
        [JSExport] public static void NuevaEnMundo(int semilla) => Empezar(Partida.Nueva(catalogo, boceto.trazado, (ulong)semilla, mundo: boceto.mundo));

        /// <summary>
        /// Los montes, del último boceto o de la partida: la columna y la fila del primer punto, cuántas hay, y la altura de cada punto
        /// en metros, de izquierda a derecha y de arriba abajo. Hay uno cada <see cref="Trazado.CeldaM"/> metros. Vacío si es llano.
        /// </summary>
        [JSExport]
        public static double[] Relieve(bool delBoceto)
        {
            var r = (delBoceto ? boceto.mundo?.Relieve : partida.Trazado.Relieve)?.Alturas(); return r == null ? new double[0] : EnLista(r);
        }

        /// <summary>Lo mismo con el suelo sobre el que va todo. También puede bajar de cero, que es la altura de la playa.</summary>
        [JSExport]
        public static double[] Cuestas(bool delBoceto)
        {
            var r = (delBoceto ? boceto.mundo : partida.Mundo)?.Relieve?.Cuestas?.Alturas(); return r == null || r.Alturas.All(a => a == 0) ? new double[0] : EnLista(r);
        }
        /// <summary>La línea del río, de donde acaba a donde viene: de cada punto, dónde está en el plano y lo hondo que es ahí su valle. Vacío si no hay.</summary>
        [JSExport]
        public static double[] Rio(bool delBoceto) => (delBoceto ? boceto.mundo : partida.Mundo)?.Relieve?.Rio?.Cauce.SelectMany(p => new[] { p.x, p.y, p.hondo }).ToArray() ?? new double[0];
        static double[] EnLista(Relieve.Rejilla r) => new double[] { r.X, r.Y, r.Columnas, r.Filas }.Concat(r.Alturas.Select(a => (double)a)).ToArray();

        static object Paisaje(Mundo m, Trazado t) => m == null ? null : Paisaje(m, t, m.Necesidades(catalogo));
        static object Paisaje(Mundo m, Trazado t, Dictionary<Zona, List<Peticion>> necesita) => new
        {
            tamano = m.Tamano, libre = m.CargarEnTodas, semilla = m.Semilla, escarpado = m.Relieve?.Escarpado ?? 0, rio = m.Relieve?.Rio != null, mar = m.Mar(catalogo), suelos = m.Suelos(catalogo),
            zonas = m.Zonas.Select(z => new { tipo = z.Tipo, nombre = z.Nombre, x = z.X, fila = z.Fila, hasta_x = z.HastaX, hasta_fila = z.HastaFila, girada = z.Girada, alto = Math.Round(m.Relieve?.Suelo((z.X + z.HastaX) * Trazado.CeldaM / 2, (z.Fila + z.HastaFila) * Trazado.SeparacionM / 2) ?? 0), mercancias = catalogo.Mundo.Zona(z.Tipo).Mercancias.Select(q => new { id = q, nombre = catalogo.NombreMercancia(q) }), necesita = necesita[z].Select(q => new { id = q.Mercancia, nombre = catalogo.NombreMercancia(q.Mercancia) }) }),
        };

        [JSExport] public static string Guardar() => partida.Guardar();
        [JSExport] public static bool Cargar(string json)
        {
            try { Empezar(Partida.Cargar(catalogo, json)); return true; }
            catch (Exception) { return false; }     // guardada con otra versión de las fichas o de las reglas
        }
        /// <summary>Vuelve a una partida guardada antes, pero con las vías de ahora. Devuelve si las vías se han podido conservar.</summary>
        [JSExport] public static bool Repetir(string json) { var vias = partida.Trazado; return Cargar(json) && partida.Construir(vias) == null; }
        /// <summary>De una partida que ya no se puede seguir, conserva las estrellas, el nivel y, si las tiene, las vías. Falso si no se entiende.</summary>
        [JSExport] public static bool Rescatar(string json, int semilla)
        {
            try
            {
                var g = Newtonsoft.Json.Linq.JObject.Parse(json); Trazado vias = null; Mundo mundo = null;
                try { if (g["trazado"] != null) { vias = Leer((string)g["trazado"]); if (g["mundo"] != null) mundo = Json.Leer<Mundo>(g["mundo"].ToString()); } } catch (Exception) { }
                Empezar(Partida.Nueva(catalogo, vias ?? Leer(patio).ConTuneles((ulong)semilla).SinUnir(), (ulong)semilla, pedidosCumplidos: (int)g["pedidos_cumplidos"], estrellas: (int)g["estrellas"], mundo: mundo));
                return true;
            }
            catch (Exception) { return false; }
        }

        /// <summary>Lo que pide el jugador con los botones. Al pulsar uno, el tren que lleva deja de ir solo.</summary>
        [JSExport] public static void Marcha(int hacia, double velocidadKmh, bool ayuda) { if (hacia != 0) conductor.Cancelar(); conductor.Hacia = hacia; conductor.VelocidadKmh = velocidadKmh; conductor.Ayuda = ayuda; }

        /// <summary>
        /// Hace pasar el tiempo. Devuelve velocidad, metros libres por delante, el sentido de la que se conduce (1 si va hacia su extremo 1), la cuesta que lleva, en milésimas, y, de cada vehículo, en el mismo orden
        /// que Estado: cuántos puntos y, de cada uno, tramo y metros desde A. Son su extremo 2, las uniones de sus coches si es una
        /// unidad o una rama, y su extremo 1. Ese orden es el del id, porque el de dentro del corte se da la vuelta al cambiar de sentido.
        /// </summary>
        [JSExport]
        public static double[] Avanzar(double segundos)
        {
            for (double t = segundos; t > 1e-9; t -= 0.05)
            {
                int hechos = partida.PedidosCumplidos, idos = SeVan(); conductor.Mandar(partida, Math.Min(t, 0.05));
                // El jugador ha metido un tren en el túnel de salida, o uno que iba a irse al acabar ya se va.
                if (conductor.Faltas != null) { faltas = string.Join("\n", conductor.Faltas); conductor.Faltas = null; eventos.Add("Faltas:Ninguno:0"); } else if (partida.PedidosCumplidos > hechos) eventos.Add("Cumplido:Ninguno:0"); else if (SeVan() > idos && conductor.Aviso == null) eventos.Add("SeVa:Ninguno:0");
                if (conductor.Aviso != null) { avisos.Enqueue((conductor.AvisoMal ? "!" : "") + conductor.Aviso); conductor.Aviso = null; eventos.Add("FinViaje:Ninguno:0"); }
                // Al frenar se deja de ceder y se vuelve a ceder varias veces: se avisa una.
                string dicho = conductor.Cede != null ? $"Por aquí va a pasar la {P.NombreDe(conductor.Cede)}. Tu tren espera y sigue cuando haya pasado" : conductor.AnteCruce ? "Hay algo encima del cruce. Tu tren espera y sigue cuando se quite" : null;
                if (dicho == null) sinCeder += Math.Min(t, 0.05); else { if (dicho != cede || sinCeder > 5) { avisos.Enqueue(dicho); eventos.Add("Cede:Ninguno:0"); } cede = dicho; sinCeder = 0; }
                if (conductor.EnSitio) { conductor.EnSitio = false; eventos.Add("EnSitio:Ninguno:0"); }
                bool servido = false; foreach (var e in partida.Avanzar(Math.Min(t, 0.05))) if (e.Tipo == TipoEvento.PedidoServido) servido = true; else eventos.Add($"{e.Tipo}:{e.Motivo}:{e.VelocidadKmh.ToString("0.0", System.Globalization.CultureInfo.InvariantCulture)}");
                while (partida.Noticia() is string dice) { avisos.Enqueue(dice); eventos.Add($"{(servido ? "Servido" : "Noticia")}:Ninguno:0"); }
            }
            var r = new List<double> { P.VelocidadKmh, conductor.Hacia != 0 || conductor.Viaje?.Espera == null && conductor.Viaje != null ? P.Visibilidad(300).metros : -1, P.Sentido, P.CuestaMilesimas };
            foreach (var v in EnOrden)
            {
                var c = P.CorteDe(v); double x = c.InicioDe(v), y = x + v.LongitudM;
                var puntos = new List<double> { 0 }; if (v.Coches != null) foreach (var q in v.Coches.Reverse()) puntos.Add(puntos[puntos.Count - 1] + q.Ficha.LongitudM); else puntos.Add(v.LongitudM);
                r.Add(puntos.Count);
                foreach (double d in puntos.Select(p => v.Girado ? y - p : x + p))
                {
                    var (paso, m) = c.Punto(d);
                    r.Add(P.Red.Definicion.Tramos.IndexOf(paso.Tramo)); r.Add(paso.Directo ? m : paso.Tramo.LongitudM - m);
                }
            }
            return r.ToArray();
        }

        static int SeVan() => P.Viajes.Count(v => v.SeVa);
        static string faltas = "";
        /// <summary>Lo que le falta al tren que el jugador ha llevado hasta el túnel de salida, una cosa por línea.</summary>
        [JSExport] public static string Faltas() => faltas;

        [JSExport] public static string Eventos() { string s = string.Join(";", eventos); eventos.Clear(); return s; }
        /// <summary>Pasa a otra locomotora. Las que van solas siguen su viaje.</summary>
        [JSExport] public static bool Conducir(string id) => conductor.Llevar(partida, V(id));
        static bool VaSolo(Corte c) => P.Viajes.Any(v => c.Vehiculos.Contains(v.Locomotora));
        [JSExport] public static bool Soltar(string uno, string otro) => !VaSolo(P.CorteDe(V(uno))) && P.Desenganchar(V(uno), V(otro));
        /// <summary>Cambia una aguja. Devuelve por qué no se puede, o vacío.</summary>
        [JSExport]
        public static string Aguja(string id)
        {
            var n = P.Red.Nodos[id]; if (P.PonerAguja(id, !n.ADesviada)) return "";
            return P.ReservadoPor(n) is Vehiculo l ? $"No se puede mover la aguja: por ahí va a pasar la {P.NombreDe(l)}" : "No se puede mover la aguja: hay un vehículo encima";
        }

        /// <summary>Pone las agujas para ir a una vía desde donde está el tren.</summary>
        [JSExport]
        public static string Ruta(string via)
        {
            var r = Trenes.Logica.Ruta.Buscar(P, P.CorteDe(P.Conducida), via);
            if (r == null) return Json.Escribir(new { hay = false });
            var ocupadas = r.Agujas.Where(a => !P.PonerAguja(a.desvio, a.aDesviada)).Select(a => a.desvio).ToList();
            string reservada = ocupadas.Select(a => P.ReservadoPor(P.Red.Nodos[a])).Where(l => l != null).Select(P.NombreDe).FirstOrDefault();
            return Json.Escribir(new { hay = true, hacia = r.Hacia, vuelta = r.ConVuelta, ocupadas, reservada, ultima = r.Agujas.Select(a => a.desvio).LastOrDefault() });
        }

        /// <summary>Manda a una vía el tren de una locomotora, que va solo. «Luego» es Parar, Enganchar, Soltar, Cargar o Vaciar; al cargar, vacío si vale cualquier mercancía. Devuelve por qué no puede, o vacío; empieza por «?» si podría quedarse esperando.</summary>
        [JSExport] public static string Enviar(string loco, string via, string luego, string mercancia, string subtipo, bool esperar) => conductor.Enviar(partida, V(loco), via, Enum.Parse<AlLlegar>(luego), esperar, Algo(mercancia), Algo(subtipo)) is string mal ? (conductor.PodriaEsperar ? "?" : "") + mal : "";
        /// <summary>Manda un tren de viajeros a una estación y, con «ySale», que se vaya cuando haya subido la gente. Lo demás, como Enviar.</summary>
        [JSExport] public static string EnviarAEstacion(string loco, string estacion, bool esperar, bool ySale) => conductor.Enviar(partida, V(loco), partida.EstacionDe(estacion), esperar, ySale) is string mal ? (conductor.PodriaEsperar ? "?" : "") + mal : "";
        static string Algo(string s) => string.IsNullOrEmpty(s) ? null : s;
        sealed class UnaParada { public string Estacion { get; set; } public string Via { get; set; } public string Luego { get; set; } public string Mercancia { get; set; } public string Subtipo { get; set; } }
        /// <summary>Un tren repite unas paradas hasta que se le diga. Devuelve por qué no puede, o vacío.</summary>
        [JSExport]
        public static string MandarRecorrido(string loco, string paradas)
        {
            var p = Json.Leer<List<UnaParada>>(paradas); if (p.Any(x => x.Estacion != null ? partida.EstacionDe(x.Estacion)?.Via == null : !P.Red.Tramos.ContainsKey(x.Via))) return "Alguna de esas paradas ya no está. Quítala";
            return conductor.Repetir(partida, V(loco), p.Select(x => x.Estacion != null ? new Parada(partida.EstacionDe(x.Estacion)) : new Parada(P.Red.Tramos[x.Via], Enum.Parse<AlLlegar>(x.Luego), Algo(x.Mercancia), Algo(x.Subtipo))).ToList()) ?? "";
        }
        static Recorrido R(string loco) => partida.Recorridos.First(r => r.Locomotora.Id == loco);
        /// <summary>El tren sigue con su recorrido por donde iba.</summary>
        [JSExport] public static string SeguirRecorrido(string loco) => conductor.Seguir(partida, R(loco)) ?? "";
        [JSExport] public static void OlvidarRecorrido(string loco) => partida.Olvidar(R(loco));
        /// <summary>Lo que un tren puede cargar y vaciar en una vía. Sin locomotora, lo que se puede en general; y con el número de uno que espera, detrás de «#», ese.</summary>
        [JSExport]
        public static string EnVia(string via, string loco)
        {
            var v = P.Red.Tramos[via]; var espera = loco.StartsWith("#") ? partida.Esperan.FirstOrDefault(t => "#" + t.Numero == loco) : null; var l = espera?.Vehiculos[0] ?? V(loco); var tren = espera != null ? new Corte(espera.Vehiculos, new[] { new Paso(v, true) }, 0) : l != null ? P.CorteDe(l) : null;
            return Json.Escribir(new { carga = partida.SeCargaEn(v, tren).Select(x => new { mercancia = x.mercancia, subtipo = x.subtipo, nombre = catalogo.NombreMercancia(x.mercancia, x.subtipo) }), vacia = partida.SeVaciaEn(v, tren).Select(m => new { mercancia = m, nombre = catalogo.NombreMercancia(m) }), repone = partida.SeReponeEn(v, l).Select(Depositos.Nombre) });
        }
        /// <summary>Empieza a llenar los depósitos de una locomotora con lo que tenga al lado. Devuelve por qué no puede, o vacío.</summary>
        [JSExport] public static string Repostar(string loco) => partida.Repostar(V(loco)) ?? "";
        /// <summary>Uno de los trenes que van solos deja de hacerlo: frena y se queda donde esté.</summary>
        [JSExport] public static void Cancelar(string loco) => conductor.Cancelar(V(loco));
        /// <summary>Cambia la velocidad del tren que se mira, si va solo.</summary>
        [JSExport] public static void VelocidadDelViaje(double kmh) { if (conductor.Viaje != null) conductor.Viaje.VelocidadKmh = kmh; }
        static readonly Queue<string> avisos = new Queue<string>(); static string cede; static double sinCeder;
        /// <summary>El siguiente aviso: cómo ha acabado un viaje, o a quién hay que esperar. Empieza por «!» si algo ha ido mal.</summary>
        [JSExport] public static string AvisoViaje() => avisos.Count > 0 ? avisos.Dequeue() : "";

        /// <summary>Da entrada a un tren. Se para solo antes de la playa. Devuelve por qué no puede, o vacío.</summary>
        [JSExport] public static string Entrada(int tren) => Entra(partida.DarEntrada(tren));
        /// <summary>Le da entrada y va derecho a una vía. Si no puede, sigue esperando. Lo demás, como Enviar.</summary>
        [JSExport] public static string EntradaA(int tren, string via, string luego, string mercancia, string subtipo, bool esperar) => Entra(conductor.DarEntrada(partida, tren, via, Enum.Parse<AlLlegar>(luego), esperar, Algo(mercancia), Algo(subtipo)), true);
        /// <summary>Lo mismo, a una estación.</summary>
        [JSExport] public static string EntradaAEstacion(int tren, string estacion, bool esperar, bool ySale) => Entra(conductor.DarEntrada(partida, tren, partida.EstacionDe(estacion), esperar, ySale), true);
        static string Entra(string mal, bool conDestino = false) { if (mal == null) { conductor.Hacia = 0; return ""; } return (conDestino && conductor.PodriaEsperar ? "?" : "") + mal; }
        [JSExport] public static bool PedirTren() => partida.PedirTren();
        /// <summary>Los trenes de viajeros que se pueden traer.</summary>
        [JSExport]
        public static string TrenesDeViajeros() => Json.Escribir(catalogo.TrenesViajeros.Select(t =>
        {
            var l = t.Unidad != null ? catalogo.Unidades[t.Unidad] : catalogo.Locomotoras[t.Locomotora]; var c = t.Coches.Select(catalogo.Remolque).ToList();
            return new { id = t.Id, nombre = t.Nombre, grupo = t.Grupo, plazas = l.Plazas + c.Sum(x => x.Plazas), largo = l.LongitudM + c.Sum(x => x.LongitudM), electrica = l.EsElectrica };
        }));
        [JSExport] public static bool PedirTrenDeViajeros(string id) => partida.PedirTrenDeViajeros(id);
        /// <summary>Un tren de vagones vacíos para llevar esa mercancía. Devuelve cuántos trae; 0 si ya esperan demasiados trenes.</summary>
        [JSExport] public static int PedirVagones(string mercancia, int cuantos) => partida.PedirVagones(mercancia, cuantos) ? partida.Esperan.Last().Vehiculos.Count - 1 : 0;
        /// <summary>El tren que se conduce abre las puertas en la estación en la que está. Devuelve por qué no puede, o vacío.</summary>
        [JSExport] public static string Subir() { var c = P.CorteDe(P.Conducida); return partida.EnEstacion(c) is Estacion e ? partida.Subir(c, e) ?? "" : "El tren no está en ningún andén"; }
        /// <summary>El nombre que va en los carteles de cada estación, por su número de edificio.</summary>
        [JSExport] public static string Rotulos() => Json.Escribir(partida.Estaciones.ToDictionary(e => Indice(e.Edificio).ToString(), e => (e.Nombre.StartsWith("Estación de ") ? e.Nombre.Substring(12) : e.Nombre).ToUpperInvariant()));
        /// <summary>De cada estación, dónde se pone cada persona que espera: modelo, X, Z, rumbo y altura.</summary>
        [JSExport] public static string Personas() => Json.Escribir(partida.Estaciones.ToDictionary(e => e.Id, e => Montaje.Personas(partida.Trazado, e.Edificio).Select(m => new object[] { m.Modelo, Math.Round(m.Postura.X, 2), Math.Round(m.Postura.Z, 2), Math.Round(m.Postura.Rumbo, 1), m.AlturaM })));

        /// <summary>Lo que falla, una cosa por línea; vacío si el tren ha salido. Un tren de coches que no es el del pedido se puede ir sin contar.</summary>
        [JSExport]
        public static string DarSalida(bool sinContar)
        {
            if (partida.Trazado.Llegada != null) return string.Join("\n", partida.DarSalida(sinContar));      // se va él solo
            var c = P.CorteDe(P.Conducida); double largo = c.LongitudM; var tren = c.Vehiculos.Select(v => (v, centro: c.InicioDe(v) + v.LongitudM / 2, directo: !v.Girado)).ToList();
            var (camino, inicio, deCabeza) = P.HastaLaSalida(c); if (!deCabeza) tren = tren.Select(t => (t.v, largo - t.centro, !t.directo)).ToList();
            var (eje, cola) = Eje.De(P.Red, camino, inicio); var alzado = Colocacion.Alzado(camino, cola - inicio);
            string faltas = string.Join("\n", partida.DarSalida(sinContar));
            if (faltas == "") { ejeIda = eje; alzadoIda = alzado; ida = tren.Select(t => (t.v, cola + t.centro, t.directo)).ToList(); }
            return faltas;
        }

        // El último tren que se fue, para verlo marchar aunque las reglas ya lo hayan quitado.
        static Eje ejeIda; static Func<double, double> alzadoIda; static List<(Vehiculo v, double centro, bool directo)> ida = new List<(Vehiculo, double, bool)>();
        /// <summary>Como Posturas, del tren que se va, cuando ha avanzado esos metros. El orden es el del tren.</summary>
        [JSExport] public static double[] PosturasIda(double metros) { var r = new List<double>(); for (int i = 0; i < ida.Count; i++) Anadir(r, i, Colocacion.De(ida[i].v, ejeIda, ida[i].centro + metros, ida[i].directo, alzadoIda)); return r.ToArray(); }
        /// <summary>Lo mismo para el plano: de cada vehículo, en metros, dónde está su extremo 2 y dónde el 1.</summary>
        [JSExport] public static double[] ExtremosIda(double metros) => ida.SelectMany(t => new[] { -1, 1 }.Select(k => ejeIda.En(t.centro + metros + k * (t.directo ? 1 : -1) * t.v.LongitudM / 2)).SelectMany(p => new[] { p.X, -p.Z })).ToArray();
        [JSExport] public static string[] VehiculosIda() => ida.Select(t => t.v.Id).ToArray();

        // ---- para la vista en 3D. Todo sale de las reglas: la página solo coloca los modelos donde se le dice

        static void Anadir(List<double> r, int indice, List<CuerpoColocado> cuerpos)
        {
            r.Add(indice); r.Add(cuerpos.Count);
            foreach (var c in cuerpos)
            {
                r.Add(c.Postura.X); r.Add(c.Postura.Z); r.Add(c.Postura.Rumbo); r.Add(c.AlzadoM); r.Add(c.Cuesta); r.Add(c.Bogies.Length);
                foreach (var b in c.Bogies) { r.Add(b.derecha); r.Add(b.avance); r.Add(b.giro); }
            }
        }

        /// <summary>
        /// De cada vehículo: su número en el orden de Estado, cuántos modelos lo forman y, de cada uno, X, Z, rumbo, lo que se levanta del suelo, lo que sube por metro, cuántos
        /// bogies y lo que se desplaza y gira cada bogie. Sin «todos», solo de los que se pueden estar moviendo.
        /// </summary>
        [JSExport]
        public static double[] Posturas(bool todos)
        {
            var orden = EnOrden.Select((v, i) => (v, i)).ToDictionary(x => x.v, x => x.i); var r = new List<double>();
            foreach (var c in P.Cortes) if (todos || c.Vehiculos.Contains(P.Conducida) || VaSolo(c) || P.EnMarcha(c) || partida.Giro?.Tren == c) foreach (var (v, cuerpos) in partida.Posturas(c)) Anadir(r, orden[v], cuerpos);
            return r.ToArray();
        }

        /// <summary>De qué modelos está hecho cada vehículo y dónde lleva cada carga.</summary>
        [JSExport]
        public static string Figuras() => Json.Escribir(EnOrden.ToDictionary(v => v.Id, v => new
        {
            cuerpos = Colocacion.Cuerpos(v).Select(c => new { modelo = c.Modelo, radio = c.RadioRuedaM, libre = c.RadioRuedaLibreM }),
            cargas = (EnFaena(v)?.Contenido is Contenido q ? Colocacion.Cargas(v.Vagon, q.Cargas, catalogo) : Colocacion.Cargas(v, catalogo)).Select(c => new { modelo = catalogo.Cargas[c.Carga].Modelo, cuerpo = c.Cuerpo, altura = c.AlturaM, avance = c.AvanceM, girada = c.Girada }),
            cabina = v.Locomotora?.ModeloCabina, cola = v.Locomotora?.Coches?.Last().Ficha.ModeloCabina ?? (v.Locomotora?.Secciones != null ? v.Locomotora.ModeloCabina : null), cabinas = v.Locomotora?.Cabinas ?? 0, velocimetro = v.Locomotora?.VelocimetroKmh ?? 0,
        }));

        /// <summary>Vías, catenaria y edificios, pieza a pieza: modelo, X, Z, rumbo, altura, cuánto se estira a lo ancho y a lo largo, desvío y número de edificio. Los cruces llevan además por dónde van sus dos vías, y lo que está en cuesta sobre el suelo, lo que sube por metro.</summary>
        [JSExport]
        public static string Escena()
        {
            var t = partida.Trazado; var objetos = t.Objetos.ToList();
            var adornos = partida.Mundo == null ? new object[0][] : partida.Mundo.Adornos(catalogo).Select(a => new object[] { a.Modelo, a.DerechaM, -a.AbajoM, a.Rumbo, 0, 1, 1, null, -1 });
            double[][] Via(IEnumerable<Postura> l) => l.Select(p => new[] { Math.Round(p.X, 4), Math.Round(p.Z, 4), Math.Round(p.Rumbo, 4) }).ToArray();
            return Json.Escribir(Montaje.Todo(t).Select(m => new object[] { m.Modelo, Math.Round(m.Postura.X, 4), Math.Round(m.Postura.Z, 4), Math.Round(m.Postura.Rumbo, 4), Math.Round(m.AlturaM, 4), Math.Round(m.Ancho, 5), Math.Round(m.Largo, 5), m.Desvio, m.Objeto == null ? -1 : objetos.IndexOf(m.Objeto) }.Concat(m.Una != null ? new object[] { new[] { Via(m.Una), Via(m.Otra) } } : m.Cuesta != 0 ? new object[] { null, Math.Round(m.Cuesta, 6) } : new object[0])).Concat(partida.Senales.Todas.Select(s => new object[] { s.Modelo, Math.Round(s.Postura.X, 4), Math.Round(s.Postura.Z, 4), Math.Round(s.Postura.Rumbo, 4), 0, 1, 1, null, -1 })).Concat(adornos));
        }

        /// <summary>Los puentes de piedra, que se doblan con la vía. Los metálicos ya van con las piezas de Escena().</summary>
        [JSExport]
        public static string Puentes() => Json.Escribir(Montaje.Puentes(partida.Trazado).Where(p => !p.Metalico).Select(p => new { modelo = p.Modelo, vanos = p.Vanos, vano = Math.Round(p.VanoM, 4), mide = p.ModeloM, linea = p.Linea.Select(q => new[] { Math.Round(q.X, 3), Math.Round(q.Z, 3), Math.Round(q.Rumbo, 3) }) }));

        /// <summary>Las vías que pasan por encima de otras: por dónde van desde que dejan el suelo, lo que se levantan, y dónde se apoya cada viaducto.</summary>
        [JSExport]
        public static string Alzadas() => Json.Escribir(Montaje.Alzadas(partida.Trazado).Select(a => new { modelo = a.Modelo, mide = a.ModeloM, canto = a.CantoM, largo = Math.Round(a.LargoM, 3), linea = a.Linea.Select(q => new[] { Math.Round(q.X, 3), Math.Round(q.Z, 3), Math.Round(q.Rumbo, 3) }), altos = a.AltosM.Select(h => Math.Round(h, 3)), viaductos = a.Viaductos }));

        /// <summary>La punta del tren que se conduce, hacia donde avanza: X, Z, rumbo, lo que se levanta del suelo y lo que sube por metro. Es donde va la cámara de delante.</summary>
        [JSExport]
        public static double[] Punta()
        {
            var c = P.CorteDe(P.Conducida); var (eje, cola) = Eje.De(P.Red, c.Camino, c.InicioM); bool cabeza = P.Conducida.Girado != (P.Sentido > 0);
            double s = cabeza ? cola + c.LongitudM + 0.6 : cola - 0.6, hacia = cabeza ? 1 : -1; var alzado = Colocacion.Alzado(c.Camino, cola - c.InicioM); double Alto(double m) => alzado?.Invoke(m) ?? 0;
            var p = eje.En(s); return new[] { p.X, p.Z, cabeza ? p.Rumbo : p.Rumbo + 180, Alto(s), (Alto(s) - Alto(s - 6 * hacia)) / 6 };
        }

        /// <summary>Cómo están los mandos de la locomotora que se conduce: regulador y freno, de 0 a 1, y sentido.</summary>
        [JSExport] public static double[] Mandos() => new[] { P.Regulador, P.Freno, P.Sentido };

        // ---- lo que hacen los edificios. Los textos son por qué no se puede, o vacíos si se ha podido

        static Faena EnFaena(Vehiculo v) => partida.Faenas.FirstOrDefault(f => f.Vagon == v);
        static int Indice(Trazado.Objeto o) => partida.Trazado.Objetos.ToList().IndexOf(o);
        [JSExport] public static string CargarVagon(string id, string mercancia, string subtipo) => partida.Cargar(V(id), mercancia == "" ? null : mercancia, subtipo == "" ? null : subtipo) ?? "";
        [JSExport] public static string Girar() { conductor.Cancelar(); return partida.Girar() ?? ""; }
        [JSExport] public static string GuardarLocomotora() { conductor.Cancelar(); return partida.GuardarLocomotora() ?? ""; }
        [JSExport] public static string SacarLocomotora(string id) { conductor.Hacia = 0; return partida.SacarLocomotora(partida.Guardadas.First(v => v.Id == id)) ?? ""; }
        /// <summary>De cada edificio que está haciendo algo: su número y por dónde va. En el puente giratorio son los grados; en los demás, de 0 a 1.</summary>
        [JSExport]
        public static double[] Trabajando()
        {
            var r = new List<double>(); foreach (var f in partida.Faenas) { r.Add(Indice(f.Edificio)); r.Add(1 - f.FaltaS / f.TotalS); }
            if (partida.Giro != null) { r.Add(Indice(partida.Giro.Puente)); r.Add(partida.Giro.Grados); }
            return r.ToArray();
        }

        // ---- obras

        /// <summary>
        /// Tender, quitar o electrificar. Con «hacer» en falso solo dice cómo quedaría. Las coordenadas son puntos de alguna
        /// de las cuadrículas de <see cref="Malla"/>. Entre las formas que puede tener una curva, «variante» elige cuál; y «encima», que pase por encima de las vías que cruce.
        /// </summary>
        [JSExport]
        public static string Obra(string que, int x0, int fila0, int x1, int fila1, bool hilo, int variante, bool encima, bool hacer)
        {
            var t = partida.Trazado; return Hacer(que == "tender" ? t.Tender(x0, fila0, x1, fila1, hilo) : que == "curva" ? t.Unir(x0, fila0, x1, fila1, hilo, variante, encima) : t.Levantar(x0, fila0, x1, fila1), hacer);
        }
        /// <summary>Quitar, electrificar o levantar por encima de otras la vía entera que pasa por una pieza, de desvío a desvío. Lo que ya lo estaba, vuelve a como era.</summary>
        [JSExport]
        public static string ObraEnVia(string que, string pieza)
        {
            var t = partida.Trazado; var via = P.Red.Definicion.Tramos.FirstOrDefault(v => v.Piezas.Any(p => p.ToString() == pieza))?.Piezas ?? new Pieza[0];
            return Hacer(que == "quitar" ? t.Levantar(via) : que == "alzar" ? t.Alzar(via, !via.Any(p => t.Nivel(p) > 0)) : t.Electrificar(via, !via.Any(t.Electrificada)), true);
        }
        static double[] Linea(Pieza p) => p.Esquinas.SelectMany(e => new[] { Math.Round(e.x, 3), Math.Round(e.y, 3) }).ToArray();
        static string Hacer(Trazado.Cambio c, bool hacer)
        {
            var t = partida.Trazado; string error = c.Error;
            if (error == null && hacer) { error = partida.Construir(c.Resultado); if (error == null) obras.Add(t); }
            var con = c.Resultado ?? t; return Json.Escribir(new { error, lineas = c.Piezas.Select(Linea), hilo = c.Resultado != null && c.Piezas.Any(c.Resultado.Electrificada), tunel = Math.Round(t.MetrosDeTunel(c.Piezas)), puente = Math.Round(t.Puentes(c.Piezas).Sum(x => x.hasta - x.desde)), largo = c.Piezas.Sum(p => p.LargoM), perfil = con.Perfil(c.Piezas), altos = c.Piezas.Count == 1 ? Altos(con, c.Piezas[0]) : null, pasa = c.Piezas.SelectMany(p => Pasos(con, p)).Count() });
        }
        /// <summary>Lo que se levanta del suelo una pieza, a trozos iguales de unos 8 metros. Null si va por él.</summary>
        /// <summary>Lo que medirá y pesará más o menos un pedido grande, sin las locomotoras, y en qué vía cabe entero, si hay alguna.</summary>
        static object Grande(Pedido p) { var (largo, masa) = GeneradorPedidos.Medidas(p, catalogo); return new { largo = Math.Round(largo / 50) * 50, masa = Math.Round(masa / 100) * 100, donde = partida.Patio.Red.Definicion.Tramos.FirstOrDefault(t => t.Id == "larga" && t.LongitudM > GeneradorPedidos.LargoMaxM)?.Nombre }; }
        static double[] Altos(Trazado t, Pieza p) { if (t.Nivel(p) == 0) return null; int n = (int)Math.Ceiling(p.LargoM / 8); var h = Enumerable.Range(0, n + 1).Select(i => Math.Round(t.AltoSobreElSuelo(p, p.LargoM * i / n), 2)).ToArray(); return h.All(x => x == 0) ? null : h; }
        /// <summary>Dónde pasa una curva por encima de otras vías, o de sí misma: X, Y del plano y a qué altura.</summary>
        static IEnumerable<double[]> Pasos(Trazado t, Pieza p) => t.Nivel(p) == 0 ? new double[0][] : Alzado.Cruces(p, t.Piezas.Where(z => t.Nivel(z) < t.Nivel(p))).Select(x => x.donde).Concat(Alzado.Bucles(p).Select(q => t.AltoSobreElSuelo(p, q.a) > t.AltoSobreElSuelo(p, q.b) ? q.a : q.b))
            .Select(s => { var q = new Eje(p.Esquinas.Select(e => (e.x, -e.y))).En(s); return new[] { Math.Round(q.X, 2), Math.Round(-q.Z, 2), Math.Round(t.AltoSobreElSuelo(p, s), 2) }; });
        /// <summary>Le pone nombre a la vía que pasa por una pieza. Devuelve por qué no se puede, o vacío.</summary>
        [JSExport]
        public static string Renombrar(string pieza, string nombre)
        {
            var t = partida.Trazado; var c = t.Renombrar(t.Piezas.First(p => p.ToString() == pieza), nombre); string error = c.Error ?? partida.Construir(c.Resultado);
            if (error == null) obras.Add(t); return error ?? "";
        }

        /// <summary>Los edificios que se pueden poner.</summary>
        [JSExport] public static string Construcciones() => Json.Escribir(catalogo.Construcciones.Values.Select(c => new { id = c.Id, nombre = c.Nombre, grupo = c.Grupo, modelo = c.Modelo, anden = c.Anden != null, habitantes = c.Habitantes, carga = c.Carga?.Mercancias.Select(m => catalogo.NombreMercancia(m)), repone = c.Repone?.Que.Select(Depositos.Nombre), reserva = c.Reserva?.Select(Depositos.Nombre) }));

        /// <summary>Un rectángulo del suelo: sus cuatro metros y, si está girado, cuánto, en radianes.</summary>
        static double[] Lados(Rectangulo r) => r.malla == 0 ? new[] { r.x0, r.y0, r.x1, r.y1 } : new[] { r.x0, r.y0, r.x1, r.y1, Malla.Grados(r.malla) * Math.PI / 180 };
        static double[] Suelo(Trazado t, Trazado.Objeto o) => t?.SueloDeAnden(o) is Rectangulo r ? Lados(r) : null;
        static object Huella(Trazado t, Trazado.Objeto o) => t.Huella(o).Select(Lados);

        /// <summary>Poner un edificio. Con «hacer» en falso solo dice si cabe y qué ocuparía.</summary>
        [JSExport]
        public static string PonerObjeto(string tipo, int x, int fila, bool girado, bool hacer)
        {
            var t = partida.Trazado; var c = t.PonerObjeto(tipo, x, fila, girado); string error = c.Error;
            if (error == null && hacer) { error = partida.Construir(c.Resultado); if (error == null) obras.Add(t); }
            // Lo que podrá cargar ahí; null si no es de los que cargan.
            var carga = t.Ficha(c.Objeto).Carga == null ? null : partida.LoQueCarga(c.Objeto).Select(m => catalogo.NombreMercancia(m)).ToArray();
            // Y lo que le hace falta a la zona y se podrá vaciar ahí.
            var pide = carga == null ? null : partida.Clientes.Where(q => q.Zona.Contiene(c.Objeto.X, c.Objeto.Fila)).SelectMany(q => t.Ficha(c.Objeto).Carga.Mercancias.Where(q.LeSirve)).Select(m => catalogo.NombreMercancia(m)).ToArray();
            return Json.Escribir(new { error, x, fila, girado = c.Objeto.Girado, huella = Huella(t, c.Objeto), anden = Suelo(c.Resultado, c.Objeto), carga, pide });
        }
        [JSExport] public static bool QuitarObjeto(int cual) { var t = partida.Trazado; if (partida.Construir(t.QuitarObjeto(t.Objetos[cual]).Resultado) != null) return false; obras.Add(t); return true; }

        [JSExport] public static bool Deshacer() { if (obras.Count == 0 || partida.Construir(obras[obras.Count - 1]) != null) return false; obras.RemoveAt(obras.Count - 1); return true; }
        /// <summary>Al volver a mover trenes, las obras hechas ya no se pueden deshacer.</summary>
        [JSExport] public static void FinObras() => obras.Clear();
        [JSExport] public static int ObrasHechas() => obras.Count;

        /// <summary>Lo que dice una señal, con palabras.</summary>
        [JSExport]
        public static string PorQueSenal(int i)
        {
            var v = partida.Senales.Ver(P); if (i < 0 || i >= v.Count) return ""; var (aspecto, porque) = v[i];
            return aspecto == Aspecto.Cerrada ? "Señal cerrada: " + porque : aspecto == Aspecto.Precaucion ? "Se puede pasar, pero " + porque : "Señal abierta: se puede pasar";
        }

        /// <summary>La forma de las vías. Cambia al construir y al cargar.</summary>
        [JSExport]
        public static string Vias()
        {
            var d = P.Red.Definicion; var t = partida.Trazado;
            return Json.Escribir(new
            {
                celda = Trazado.CeldaM, fila = Trazado.SeparacionM, terreno = t.Limites, salida = t.Salida, llegada = t.Llegada, bocas = Bocas(t), linea = partida.Linea.Id, velocidad = t.VelocidadMaxKmh, recta = t.VelocidadRectaKmh, mundo = Paisaje(partida.Mundo, t),
                tramos = d.Tramos.Select(v => new { id = v.Id, nombre = v.Nombre, fuera = partida.EsTunel(v), largo = v.LongitudM, hilo = v.Electrificado, carga = v.Nombre == null ? null : partida.SeCargaEn(v).Select(x => catalogo.NombreMercancia(x.mercancia)).Distinct(), vacia = v.Nombre == null ? null : partida.SeVaciaEn(v).Select(m => catalogo.NombreMercancia(m)), repone = v.Nombre == null ? null : partida.SeReponeEn(v).Select(Depositos.Nombre), curva = v.Piezas[0].Curva != null, nivel = t.Nivel(v.Piezas[0]), altos = Altos(t, v.Piezas[0]), tuneles = t.Tuneles(v).Select(x => new[] { x.desde, x.hasta }), puentes = t.Puentes(v).Select(x => new[] { x.desde, x.hasta }), piezas = v.Piezas.Select(p => new { id = p.ToString(), linea = Linea(p) }) }),
                desvios = d.Nodos.Where(n => n.Tipo == TipoNodo.Desvio).Select(n => new { id = n.Id, x = n.X, fila = n.Fila, tronco = n.Tronco.Split('.'), recta = n.Recta.Split('.'), desviada = n.Desviada.Split('.') }),
                objetos = t.Objetos.Select(o => new { nombre = t.Ficha(o).Nombre, grupo = t.Ficha(o).Grupo, de_zona = t.Ficha(o).Grupo != "Para cargar y descargar" && partida.Mundo?.ZonaEn(o.X, o.Fila) != null, huella = Huella(t, o), anden = Suelo(t, o), foso = t.Ficha(o).RadioM, x = o.X, fila = o.Fila }),
                cruces = d.Cruces.Select(x => new[] { Math.Round(x.PorUna.X, 2), Math.Round(-x.PorUna.Z, 2) }),
                pasos = t.Curvas.SelectMany(p => Pasos(t, p)),
                // Dónde está cada señal en el plano, hacia dónde va el tren al que manda, y si es alta.
                senales = partida.Senales.Todas.Select(s => new object[] { Math.Round(s.Pie.X, 2), Math.Round(-s.Pie.Z, 2), Math.Round(s.Via.Rumbo, 2), s.Alta }),
                toperas = d.Nodos.Where(n => n.Tipo == TipoNodo.Topera).Select(n => new { x = n.X, fila = n.Fila, derecha = n.ALaDerecha }),
            });
        }

        // Qué línea del pedido cumple un vagón. Uno vacío, la primera que le falte algo y que se pueda cargar en él.
        static int Sirve(Vehiculo v)
        {
            var l = partida.Pedido.Lineas; if (v.EsLocomotora) return 0; if (!v.Vacio) return l.FindIndex(x => x.Vale(v)) + 1;
            if (EnFaena(v)?.Contenido is Contenido q) return l.FindIndex(x => x.Mercancia == q.Mercancia && x.Subtipo == q.Subtipo) + 1;
            if (!puedeCargarse.TryGetValue(v.Vagon.Id, out var puede)) puedeCargarse[v.Vagon.Id] = puede = partida.SePodraCargar(v.Vagon).ToList();
            return l.FindIndex(x => puede.Contains((x.Mercancia, x.Subtipo)) && P.Vehiculos.Count(x.Vale) < x.Cantidad) + 1;
        }
        static readonly Dictionary<string, List<(string, string)>> puedeCargarse = new Dictionary<string, List<(string, string)>>();
        static string NombreDe(string mercancia, string subtipo) => mercancia == null ? "vacío" : catalogo.NombreMercancia(mercancia, subtipo);
        static object Pintado(Vehiculo v)
        {
            var q = EnFaena(v)?.Contenido; string m = q?.Mercancia ?? v.Mercancia, s = q?.Subtipo ?? v.Subtipo;
            return new
            {
                id = v.Id, corte = P.CorteDe(v).Vehiculos.Min(o => o.Id), loco = v.EsLocomotora, maniobras = v.DeManiobras, traccion = v.Locomotora?.Tipo, tipo = v.Vagon?.Tipo, ficha = v.FichaId,
                nombre = v.EsLocomotora ? P.NombreDe(v) : v.Vagon.Nombre, mercancia = m, subtipo = s, cargas = q?.Cargas ?? v.Cargas,
                vacio = v.Vacio, carga = v.EsLocomotora ? null : v.EsRama ? v.Vagon.Nombre : v.EsCoche ? "coche " + LineaPedido.DeCoche(v.Vagon.TipoDeCoche) : NombreDe(v.Mercancia, v.Subtipo), plazas = v.Plazas, viajeros = v.Viajeros, coches = v.Coches?.Select(c => c.Ficha.LongitudM),
                largo = v.LongitudM, masa = v.MasaT, sirve = Sirve(v),
            };
        }

        // En qué zonas se carga una mercancía, y si ya hay con qué; null si no la da ninguna.
        static object DondeSeCarga(string m)
        {
            var z = m == null || partida.Mundo == null ? null : partida.Mundo.Zonas.Where(q => catalogo.Mundo.Zona(q.Tipo).Mercancias.Contains(m)).Select(q => q.Nombre).ToList(); if (z == null || z.Count == 0) return null;
            return new { zonas = z, puesto = partida.Cargaderos.Any(o => partida.LoQueCarga(o).Contains(m)), con = catalogo.Construcciones.Values.Where(c => c.Carga != null && c.Carga.Mercancias.Contains(m)).Select(c => c.Nombre) };
        }

        /// <summary>Todo lo que no cambia en cada fotograma.</summary>
        [JSExport]
        public static string Estado()
        {
            var p = partida.Pedido; puedeCargarse.Clear();
            int Buenos(Corte c) => p.Lineas.Sum(l => Math.Min(l.Cantidad, c.Vehiculos.Count(l.Vale)));
            int Sobran(Corte c) => c.Vehiculos.Count(v => !v.EsLocomotora && (p.DeViajeros || !v.EsCoche)) - Buenos(c);
            // El tren a medio formar: el corte con más vagones del pedido y menos de los otros. Los que hacen un recorrido no cuentan para el pedido.
            var servicio = new HashSet<Vehiculo>(partida.EnServicio()); var libres = P.Vehiculos.Where(v => !servicio.Contains(v)).ToList();
            var tren = P.Cortes.Where(c => !servicio.Contains(c.Vehiculos[0]) && Buenos(c) > Sobran(c)).OrderByDescending(c => Buenos(c) - Sobran(c)).FirstOrDefault();
            return Json.Escribir(new
            {
                vehiculos = EnOrden.Select(Pintado),
                ofertas = P.AMano || partida.Giro != null ? null : partida.Ofertas().Where(o => !VaSolo(P.CorteDe(o.Vagon))).Select(o => new { edificio = Indice(o.Edificio), donde = partida.Trazado.Ficha(o.Edificio).Nombre, vagon = o.Vagon.Id, mercancia = o.Mercancia, subtipo = o.Subtipo, nombre = NombreDe(o.Mercancia, o.Subtipo), lleva = NombreDe(o.Vagon.Mercancia, o.Vagon.Subtipo), hace_falta = p.Lineas.Any(l => l.Mercancia == o.Mercancia && l.Subtipo == o.Subtipo && P.Vehiculos.Count(l.Vale) < l.Cantidad) }),
                // Las locomotoras paradas delante de una toma, y lo que se les puede echar.
                repostar = P.AMano || partida.Giro != null ? null : P.Vehiculos.Where(v => v.EsLocomotora && !VaSolo(P.CorteDe(v))).Select(v => (v, hay: partida.PuedeRepostar(v))).Where(x => x.hay.Count > 0).Select(x => new { loco = x.v.Id, nombre = P.NombreDe(x.v), que = x.hay.SelectMany(h => h.que).Select(Depositos.Nombre) }),
                faenas = partida.Faenas.Select(f => new { repone = f.Repone?.Select(Depositos.Nombre), gente = f.Gente, vagones = f.Gente ? P.CorteDe(f.Vagon).Vehiculos.Where(v => v.Plazas > 0).Select(v => v.Id) : null, suben = f.Gente && partida.Estaciones.FirstOrDefault(e => e.Edificio == f.Edificio) is Estacion q ? partida.Moverian(P.CorteDe(f.Vagon), q).suben : 0, edificio = Indice(f.Edificio), solo = P.Viajes.FirstOrDefault(v => P.CorteDe(v.Locomotora).Vehiculos.Contains(f.Vagon))?.Locomotora.Id, vagon = f.Vagon.Id, nombre = f.Repone != null ? P.NombreDe(f.Vagon) : NombreDe(f.Contenido?.Mercancia ?? f.Vagon.Mercancia, f.Contenido?.Subtipo ?? f.Vagon.Subtipo), mercancia = f.Contenido?.Mercancia ?? f.Vagon.Mercancia, descarga = f.Contenido == null && f.Repone == null }),
                // Los trenes que van solos: adónde, a qué esperan si esperan, y lo que les queda por andar antes de parar o de dar la vuelta.
                viajes = P.Viajes.OrderBy(w => w.Locomotora.Id, StringComparer.Ordinal).Select(w => new
                {
                    loco = w.Locomotora.Id, nombre = P.NombreDe(w.Locomotora), via = w.Donde, destino = w.Via.Id, estacion = w.Estacion, hacia = w.Hacia, luego = w.Luego.ToString(), se_va = w.SeVa, espera = w.Espera, para = w.Parando, aparte = w.Aparte?.Nombre, trabaja = w.Trabajando, hechos = w.Hechos, de_cuantos = w.DeCuantos, recorrido = w.Recorrido != null, velocidad = w.VelocidadKmh,
                    camino = P.PorRecorrer(w).Select(t => new object[] { t.tramo.Id, Math.Round(t.desde, 1), Math.Round(t.hasta, 1) }),
                }),
                recorridos = partida.Recorridos.Where(r => P.Vehiculos.Contains(r.Locomotora)).OrderBy(r => r.Locomotora.Id, StringComparer.Ordinal).Select(r => new
                {
                    loco = r.Locomotora.Id, nombre = P.NombreDe(r.Locomotora), marcha = partida.EnMarcha(r), indice = r.Indice, vueltas = r.Vueltas, llevado = Math.Round(r.LlevadoT), viajeros = r.Viajeros, parado = r.Parado,
                    paradas = r.Paradas.Select(x => new { via = x.Via.Id, estacion = x.Estacion, nombre = x.Estacion == null ? x.Via.Nombre : partida.EstacionDe(x.Estacion)?.Nombre ?? "una estación que ya no está", luego = x.Luego.ToString(), mercancia = x.Mercancia, subtipo = x.Subtipo, carga = x.Mercancia == null ? null : catalogo.NombreMercancia(x.Mercancia, x.Subtipo) }),
                }),
                cruces = P.Red.Definicion.Cruces.Select(x => P.Ocupado(x) || P.ReservadoPor(x) != null ? 1 : 0),
                senales = partida.Senales.Ver(P).Select(s => (int)s.aspecto),
                reservadas = P.Red.Definicion.Nodos.Where(n => n.Tipo == TipoNodo.Desvio && P.ReservadoPor(P.Red.Nodos[n.Id]) != null).Select(n => n.Id),
                // Cuántos vagones hay en cada vía con nombre, y dónde está cada locomotora, qué lleva y hasta cuánto puede correr.
                ocupadas = P.Cortes.SelectMany(c => c.Ocupacion().Where(o => o.tramo.Nombre != null).Select(o => (o.tramo.Id, n: c.Vehiculos.Where(v => !v.EsLocomotora).Sum(v => v.EsRama ? v.Coches.Count : 1)))).GroupBy(x => x.Id).ToDictionary(g => g.Key, g => g.Sum(x => x.n)),
                sitios = P.Vehiculos.Where(v => v.EsLocomotora).ToDictionary(v => v.Id, v => { var c = P.CorteDe(v); return new { via = c.Punto(c.InicioDe(v) + v.LongitudM / 2).paso.Tramo.Nombre, vagones = c.Vehiculos.Count(x => !x.EsLocomotora && !x.EsCoche), coches = c.Vehiculos.Count(x => x.EsCoche), plazas = c.Vehiculos.Sum(x => x.Plazas), viajeros = c.Vehiculos.Sum(x => x.Viajeros), corre = Math.Min(partida.Trazado.VelocidadRectaKmh, c.Vehiculos.Min(x => x.VelocidadMaxKmh)), depositos = v.Depositos.ToDictionary(d => Depositos.Nombre(d.Key), d => Math.Round(d.Value, 3)), agotada = v.Agotada }; }),
                estaciones = partida.Estaciones.Select(e => new { id = e.Id, nombre = e.Nombre, edificio = Indice(e.Edificio), via = e.Via?.Id, nombre_via = e.Via?.Nombre, sirve = e.Sirve, falta = e.Sirve ? null : e.Via == null ? "no pasa ninguna vía" : "no queda sitio para el andén", esperan = e.Esperan, de_paso = e.DePaso, pueblo = e.Pueblo?.Nombre }),
                zonas = partida.Clientes.Select(q => new
                {
                    nombre = q.Nombre, tipo = q.Zona.Tipo, pueblo = q.EsPueblo, habitantes = q.Habitantes, viajeros = q.Viajeros,
                    cumplidos = q.PedidosCumplidos, pide = q.Pide, vagones = q.PideVagones, llevados = q.Llevados,
                    // De cada cosa que necesita: para qué, cuánto guarda, y si ya hay dónde cargarla en su zona y dónde vaciarla en esta.
                    necesita = q.Necesita.Select(n => new
                    {
                        id = n.Mercancia, nombre = catalogo.NombreMercancia(n.Mercancia), para = n.Para, guarda = q.Guardados(n.Mercancia), con = catalogo.Construcciones.Values.Where(c => c.Carga != null && c.Carga.Mercancias.Contains(n.Mercancia)).Select(c => c.Nombre),
                        se_carga = partida.Cargaderos.Any(o => partida.LoQueCarga(o).Contains(n.Mercancia)), se_vacia = partida.Cargaderos.Any(o => q.Zona.Contiene(o.X, o.Fila) && partida.Trazado.Ficha(o).Carga.Mercancias.Contains(n.Mercancia)),
                    }),
                }),
                // Si el tren que se conduce está parado en un andén: quién bajaría y quién subiría.
                en_anden = P.Conducida == null || P.AMano || VaSolo(P.CorteDe(P.Conducida)) || partida.Faenas.Any(f => P.CorteDe(P.Conducida).Vehiculos.Contains(f.Vagon)) || !(partida.EnEstacion(P.CorteDe(P.Conducida)) is Estacion aqui) ? null : (object)new { nombre = aqui.Nombre, bajan = partida.Moverian(P.CorteDe(P.Conducida), aqui).bajan, suben = partida.Moverian(P.CorteDe(P.Conducida), aqui).suben, otra = partida.Trazado.Llegada != null || partida.Estaciones.Any(e => e != aqui && e.Sirve) },
                gira = partida.Giro != null, en_puente = partida.PuenteDelTren() != null, en_cochera = partida.CocheraDelTren() != null && P.CorteDe(P.Conducida).Vehiculos.All(v => v.EsLocomotora && !v.DeManiobras),
                guardadas = partida.Guardadas.Select(v => new { id = v.Id, nombre = v.Locomotora.Nombre }),
                enganches = P.Cortes.Where(c => !VaSolo(c) && !P.EnMarcha(c)).SelectMany(c => c.Vehiculos.Zip(c.Vehiculos.Skip(1), (a, b) => new[] { a.Id, b.Id })),
                conducida = P.Conducida?.Id,
                agujas = P.Red.Definicion.Nodos.Where(n => n.Tipo == TipoNodo.Desvio).ToDictionary(n => n.Id, n => n.ADesviada),
                esperan = partida.Esperan.Select(t => new
                {
                    numero = t.Numero, viajeros = t.DeViajeros, plazas = t.Vehiculos.Sum(v => v.Plazas), largo = t.LongitudM, loco = t.Vehiculos[0].Locomotora.Nombre, electrica = t.Vehiculos[0].Locomotora.EsElectrica, ficha = t.Vehiculos[0].FichaId, corre = Math.Min(partida.Trazado.VelocidadRectaKmh, t.Vehiculos.Min(x => x.VelocidadMaxKmh)), depositos = t.Vehiculos[0].Depositos.ToDictionary(d => Depositos.Nombre(d.Key), d => Math.Round(d.Value, 3)),
                    coches = t.DeCoches, vagones = t.Vehiculos.Skip(1).Select(v => new { mercancia = v.EsCoche ? v.Vagon.TipoDeCoche : v.Mercancia, subtipo = v.Subtipo, nombre = v.EsCoche ? LineaPedido.DeCoche(v.Vagon.TipoDeCoche) : "de " + (v.Vacio ? v.Vagon.Nombre + " (vacío)" : NombreDe(v.Mercancia, v.Subtipo)), vacio = v.Vacio, sirve = Sirve(v) }),
                }),
                // Si las vías que ha hecho el jugador llegan ya a cada túnel.
                sin_llegada = partida.Trazado.Llegada != null && !partida.Trazado.LlegadaUnida, sin_salida = !partida.Trazado.SalidaUnida,
                caben = partida.Esperan.Count(t => !t.DeViajeros) < Partida.EsperaMaxima, caben_viajeros = partida.Esperan.Count(t => t.DeViajeros) < Partida.EsperaMaxima,
                pedido = new
                {
                    numero = p.Numero, destino = p.Destino, orden = p.Orden.ToString(), viajeros = p.DeViajeros, unidad = p.Unidad, nombre_unidad = p.Unidad == null ? null : catalogo.Unidades[p.Unidad].Nombre, con_gente = p.ConViajeros, grande = p.Grande ? Grande(p) : null,
                    lineas = p.Lineas.Select(l => new { mercancia = l.Coche ?? l.Mercancia, subtipo = l.Subtipo, nombre = l.De(catalogo), cantidad = l.Cantidad, hay = tren?.Vehiculos.Count(l.Vale) ?? 0, playa = libres.Count(l.Vale), vacios = l.Cantidad <= libres.Count(l.Vale) ? 0 : libres.Concat(partida.Esperan.SelectMany(t => t.Vehiculos)).Count(v => v.Vacio && partida.SePodraCargar(v.Vagon).Contains((l.Mercancia, l.Subtipo))), llenos = partida.Esperan.SelectMany(t => t.Vehiculos).Count(l.Vale), cargan = DondeSeCarga(l.Mercancia) }),
                },
                sobran = tren == null ? 0 : tren.Vehiculos.Count(v => !v.EsLocomotora && (p.DeViajeros || !v.EsCoche) && Sirve(v) == 0),
                nivel = partida.Nivel, cumplidos = partida.PedidosCumplidos, estrellas = partida.Estrellas, golpes = partida.GolpesEnEstePedido, fallos = partida.RevisionesFallidas,
            });
        }
    }
}
