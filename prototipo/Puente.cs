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
        static string patio;
        static Partida partida;
        static Conductor conductor = new Conductor();
        static List<string> eventos = new List<string>();

        /// <summary>Agujas que llevan a cada vía. Solo valen para la playa 1.</summary>
        static readonly Dictionary<string, (string, bool)[]> Rutas = new Dictionary<string, (string, bool)[]>
        {
            ["v1"] = new[] { ("d1", false), ("d5", false), ("d6", false) },
            ["v2"] = new[] { ("d1", true), ("d2", true) },
            ["v3"] = new[] { ("d1", true), ("d2", false), ("d3", true) },
            ["v4"] = new[] { ("d1", true), ("d2", false), ("d3", false), ("d4", true) },
            ["v5"] = new[] { ("d1", true), ("d2", false), ("d3", false), ("d4", false) },
            ["apartadero"] = new[] { ("d6", true) },
        };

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
                else if (n.StartsWith("cargas/")) catalogo.AnadirCarga(json);
                else if (n == "mercancias") catalogo.AnadirMercancias(json);
                else if (n.StartsWith("patios/")) patio = json;
            }
        }

        static Patio P => partida.Patio;
        static IEnumerable<Vehiculo> EnOrden => P.Vehiculos.OrderBy(v => v.Id, StringComparer.Ordinal);
        static Vehiculo V(string id) => P.Vehiculos.FirstOrDefault(v => v.Id == id);

        [JSExport] public static void Nueva(int semilla) { partida = Partida.Nueva(catalogo, Red.DesdeJson(patio), (ulong)semilla); conductor.Hacia = 0; }
        [JSExport] public static string Guardar() => partida.Guardar();
        [JSExport] public static bool Cargar(string json)
        {
            try { partida = Partida.Cargar(catalogo, Red.DesdeJson(patio), json); conductor.Hacia = 0; return true; }
            catch (Exception) { return false; }     // guardada con otra versión de las fichas o de las reglas
        }
        /// <summary>De una partida que ya no se puede seguir, conserva las estrellas y el nivel. Falso si no se entiende.</summary>
        [JSExport] public static bool Rescatar(string json, int semilla)
        {
            try
            {
                var g = Newtonsoft.Json.Linq.JObject.Parse(json);
                partida = Partida.Nueva(catalogo, Red.DesdeJson(patio), (ulong)semilla, pedidosCumplidos: (int)g["pedidos_cumplidos"], estrellas: (int)g["estrellas"]);
                conductor.Hacia = 0; return true;
            }
            catch (Exception) { return false; }
        }

        [JSExport] public static void Marcha(int hacia, double velocidadKmh, bool ayuda) { conductor.Hacia = hacia; conductor.VelocidadKmh = velocidadKmh; conductor.Ayuda = ayuda; }

        /// <summary>
        /// Hace pasar el tiempo. Devuelve velocidad, metros libres por delante y, de cada vehículo, en el mismo orden
        /// que Estado: tramo y metros desde A de su extremo 2 y de su extremo 1. Ese orden es el del id, porque el de
        /// dentro del corte se da la vuelta al cambiar de sentido.
        /// </summary>
        [JSExport]
        public static double[] Avanzar(double segundos)
        {
            for (double t = segundos; t > 1e-9; t -= 0.05)
            {
                conductor.Mandar(P);
                foreach (var e in partida.Avanzar(Math.Min(t, 0.05))) eventos.Add($"{e.Tipo}:{e.Motivo}:{e.VelocidadKmh.ToString("0.0", System.Globalization.CultureInfo.InvariantCulture)}");
            }
            var r = new List<double> { P.VelocidadKmh, conductor.Hacia != 0 ? P.Visibilidad(300).metros : -1 };
            foreach (var v in EnOrden)
            {
                var c = P.CorteDe(v); double x = c.InicioDe(v), y = x + v.LongitudM;
                foreach (double d in v.Girado ? new[] { y, x } : new[] { x, y })
                {
                    var (paso, m) = c.Punto(d);
                    r.Add(P.Red.Definicion.Tramos.IndexOf(paso.Tramo)); r.Add(paso.Directo ? m : paso.Tramo.LongitudM - m);
                }
            }
            return r.ToArray();
        }

        [JSExport] public static string Eventos() { string s = string.Join(";", eventos); eventos.Clear(); return s; }
        [JSExport] public static bool Conducir(string id) { conductor.Hacia = 0; return P.Conducir(V(id)); }
        [JSExport] public static bool Soltar(string uno, string otro) => P.Desenganchar(V(uno), V(otro));
        [JSExport] public static bool Aguja(string id) => P.PonerAguja(id, !P.Red.Nodos[id].ADesviada);

        /// <summary>Pone todas las agujas hacia una vía. Devuelve las que no se han podido mover por estar ocupadas.</summary>
        [JSExport] public static string Ruta(string via) => string.Join(",", Rutas[via].Where(a => !P.PonerAguja(a.Item1, a.Item2)).Select(a => a.Item1));

        /// <summary>Lo que falla, una cosa por línea; vacío si el tren ha salido.</summary>
        [JSExport] public static string DarSalida() => string.Join("\n", partida.DarSalida());

        /// <summary>Todo lo que no cambia en cada fotograma.</summary>
        [JSExport]
        public static string Estado()
        {
            var via1 = P.Cortes.SelectMany(c => c.Ocupacion().Any(o => o.tramo.Id == "v1") ? c.Vehiculos : new Vehiculo[0]).ToList();
            return Json.Escribir(new
            {
                vehiculos = EnOrden.Select(v => new
                {
                    id = v.Id, corte = P.CorteDe(v).Vehiculos.Min(o => o.Id), loco = v.EsLocomotora, maniobras = v.DeManiobras, traccion = v.Locomotora?.Tipo, tipo = v.Vagon?.Tipo, ficha = v.FichaId,
                    nombre = v.EsLocomotora ? v.Locomotora.Nombre : v.Vagon.Nombre, mercancia = v.Mercancia, subtipo = v.Subtipo, cargas = v.Cargas,
                    carga = v.EsLocomotora ? null : catalogo.NombreMercancia(v.Mercancia, v.Subtipo),
                    largo = v.LongitudM, masa = v.MasaT, sirve = partida.Pedido == null ? 0 : partida.Pedido.Lineas.FindIndex(l => l.Vale(v)) + 1,
                }),
                enganches = P.Cortes.SelectMany(c => c.Vehiculos.Zip(c.Vehiculos.Skip(1), (a, b) => new[] { a.Id, b.Id })),
                conducida = P.Conducida?.Id,
                agujas = P.Red.Definicion.Nodos.Where(n => n.Tipo == TipoNodo.Desvio).ToDictionary(n => n.Id, n => n.ADesviada),
                pedido = partida.Pedido == null ? null : new
                {
                    numero = partida.Pedido.Numero, destino = partida.Pedido.Destino, orden = partida.Pedido.Orden.ToString(), locomotora = partida.Pedido.Locomotora,
                    lineas = partida.Pedido.Lineas.Select(l => new { mercancia = l.Mercancia, subtipo = l.Subtipo, nombre = catalogo.NombreMercancia(l.Mercancia, l.Subtipo), cantidad = l.Cantidad, hay = via1.Count(l.Vale) }),
                },
                sobran = partida.Pedido == null ? 0 : via1.Count(v => !v.EsLocomotora && !partida.Pedido.Lineas.Any(l => l.Vale(v))),
                nivel = partida.Nivel, cumplidos = partida.PedidosCumplidos, estrellas = partida.Estrellas, golpes = partida.GolpesEnEstePedido, fallos = partida.RevisionesFallidas,
            });
        }

        [JSExport] public static string Tramos() => Json.Escribir(Red.DesdeJson(patio).Definicion.Tramos.Select(t => new { id = t.Id, largo = t.LongitudM, hilo = t.Electrificado }));
    }
}
