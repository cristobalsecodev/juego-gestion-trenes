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
                else if (n.StartsWith("cargas/")) catalogo.AnadirCarga(json);
                else if (n == "mercancias") catalogo.AnadirMercancias(json);
                else if (n.StartsWith("patios/")) patio = json;
            }
        }

        static Patio P => partida.Patio;
        static IEnumerable<Vehiculo> EnOrden => P.Vehiculos.OrderBy(v => v.Id, StringComparer.Ordinal);
        static Vehiculo V(string id) => P.Vehiculos.FirstOrDefault(v => v.Id == id);

        static void Empezar(Partida p) { partida = p; conductor.Hacia = 0; obras.Clear(); }

        [JSExport] public static void Nueva(int semilla) => Empezar(Partida.Nueva(catalogo, Trazado.DesdeJson(patio), (ulong)semilla));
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
                var g = Newtonsoft.Json.Linq.JObject.Parse(json); Trazado vias = null;
                try { if (g["trazado"] != null) vias = Trazado.DesdeJson((string)g["trazado"]); } catch (Exception) { }
                Empezar(Partida.Nueva(catalogo, vias ?? Trazado.DesdeJson(patio), (ulong)semilla, pedidosCumplidos: (int)g["pedidos_cumplidos"], estrellas: (int)g["estrellas"]));
                return true;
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

        /// <summary>Pone las agujas para ir a una vía desde donde está el tren.</summary>
        [JSExport]
        public static string Ruta(string via)
        {
            var r = Trenes.Logica.Ruta.Buscar(P, P.CorteDe(P.Conducida), via);
            if (r == null) return Json.Escribir(new { hay = false });
            var ocupadas = r.Agujas.Where(a => !P.PonerAguja(a.desvio, a.aDesviada)).Select(a => a.desvio).ToList();
            return Json.Escribir(new { hay = true, hacia = r.Hacia, vuelta = r.ConVuelta, ocupadas, ultima = r.Agujas.Select(a => a.desvio).LastOrDefault() });
        }

        [JSExport] public static string Entrada(int tren) { conductor.Hacia = 0; return partida.DarEntrada(tren) ?? ""; }
        [JSExport] public static bool PedirTren() => partida.PedirTren();

        /// <summary>Lo que falla, una cosa por línea; vacío si el tren ha salido.</summary>
        [JSExport] public static string DarSalida() => string.Join("\n", partida.DarSalida());

        /// <summary>Los tramos por los que pasa el tren que se conduce hasta la salida, contando los que pisa. Para verlo salir.</summary>
        [JSExport]
        public static int[] CaminoSalida()
        {
            var c = P.CorteDe(P.Conducida); var r = c.Camino.Select(p => p.Directo ? p : p.Inverso).ToList(); if (!c.Camino[0].Directo) r.Reverse();
            while (r.Count < 200 && P.Red.Siguiente(r[r.Count - 1], out var s, out _)) r.Add(s);
            return r.Select(p => P.Red.Definicion.Tramos.IndexOf(p.Tramo)).ToArray();
        }

        // ---- obras

        /// <summary>
        /// Tender, quitar o electrificar. Con «hacer» en falso solo dice cómo quedaría. Las coordenadas son puntos de la
        /// cuadrícula, y tocar una vía sin arrastrar («via») se refiere a todo su tramo, de desvío a desvío.
        /// </summary>
        [JSExport]
        public static string Obra(string que, int x0, int fila0, int x1, int fila1, bool hilo, bool hacer)
        {
            var t = partida.Trazado; Trazado.Cambio c;
            if (que == "tender") c = t.Tender(x0, fila0, x1, fila1, hilo);
            else if (que == "quitar") c = t.Levantar(x0, fila0, x1, fila1);
            else
            {
                var tocada = new Pieza(x0, fila0, fila1 - fila0); var via = P.Red.Definicion.Tramos.FirstOrDefault(v => v.Piezas.Contains(tocada))?.Piezas ?? new Pieza[0];
                c = que == "quitar_via" ? t.Levantar(via) : t.Electrificar(via, !via.Any(t.Electrificada));
            }
            string error = c.Error;
            if (error == null && hacer) { error = partida.Construir(c.Resultado); if (error == null) obras.Add(t); }
            return Json.Escribir(new { error, piezas = c.Piezas.Select(p => new[] { p.X, p.Fila, p.Baja }), hilo = que == "electrificar" && c.Resultado != null && c.Piezas.Any(c.Resultado.Electrificada) });
        }
        [JSExport] public static bool Deshacer() { if (obras.Count == 0 || partida.Construir(obras[obras.Count - 1]) != null) return false; obras.RemoveAt(obras.Count - 1); return true; }
        /// <summary>Al volver a mover trenes, las obras hechas ya no se pueden deshacer.</summary>
        [JSExport] public static void FinObras() => obras.Clear();
        [JSExport] public static int ObrasHechas() => obras.Count;

        /// <summary>La forma de las vías. Cambia al construir y al cargar.</summary>
        [JSExport]
        public static string Vias()
        {
            var d = P.Red.Definicion; var t = partida.Trazado;
            return Json.Escribir(new
            {
                celda = Trazado.CeldaM, diagonal = Trazado.DiagonalM, terreno = t.Limites, salida = t.Salida, linea = partida.Linea.Id,
                tramos = d.Tramos.Select(v => new { id = v.Id, nombre = v.Nombre, largo = v.LongitudM, hilo = v.Electrificado, piezas = v.Piezas.Select(p => new[] { p.X, p.Fila, p.Baja }) }),
                desvios = d.Nodos.Where(n => n.Tipo == TipoNodo.Desvio).Select(n => new { id = n.Id, x = n.X, fila = n.Fila, tronco = n.Tronco.Split('.'), recta = n.Recta.Split('.'), desviada = n.Desviada.Split('.') }),
                toperas = d.Nodos.Where(n => n.Tipo == TipoNodo.Topera).Select(n => new { x = n.X, fila = n.Fila, derecha = n.Tronco.EndsWith(".B") }),
            });
        }

        static int Sirve(Vehiculo v) => partida.Pedido == null ? 0 : partida.Pedido.Lineas.FindIndex(l => l.Vale(v)) + 1;

        /// <summary>Todo lo que no cambia en cada fotograma.</summary>
        [JSExport]
        public static string Estado()
        {
            var p = partida.Pedido;
            int Buenos(Corte c) => p.Lineas.Sum(l => Math.Min(l.Cantidad, c.Vehiculos.Count(l.Vale)));
            int Sobran(Corte c) => c.Vehiculos.Count(v => !v.EsLocomotora) - Buenos(c);
            // El tren a medio formar: el corte con más vagones del pedido y menos de los otros.
            var tren = P.Cortes.Where(c => Buenos(c) > Sobran(c)).OrderByDescending(c => Buenos(c) - Sobran(c)).FirstOrDefault();
            return Json.Escribir(new
            {
                vehiculos = EnOrden.Select(v => new
                {
                    id = v.Id, corte = P.CorteDe(v).Vehiculos.Min(o => o.Id), loco = v.EsLocomotora, maniobras = v.DeManiobras, traccion = v.Locomotora?.Tipo, tipo = v.Vagon?.Tipo, ficha = v.FichaId,
                    nombre = v.EsLocomotora ? v.Locomotora.Nombre : v.Vagon.Nombre, mercancia = v.Mercancia, subtipo = v.Subtipo, cargas = v.Cargas,
                    carga = v.EsLocomotora ? null : catalogo.NombreMercancia(v.Mercancia, v.Subtipo),
                    largo = v.LongitudM, masa = v.MasaT, sirve = Sirve(v),
                }),
                enganches = P.Cortes.SelectMany(c => c.Vehiculos.Zip(c.Vehiculos.Skip(1), (a, b) => new[] { a.Id, b.Id })),
                conducida = P.Conducida?.Id,
                agujas = P.Red.Definicion.Nodos.Where(n => n.Tipo == TipoNodo.Desvio).ToDictionary(n => n.Id, n => n.ADesviada),
                esperan = partida.Esperan.Select(t => new
                {
                    numero = t.Numero, largo = t.LongitudM, loco = t.Vehiculos[0].Locomotora.Nombre, electrica = t.Vehiculos[0].Locomotora.EsElectrica,
                    vagones = t.Vehiculos.Skip(1).Select(v => new { mercancia = v.Mercancia, subtipo = v.Subtipo, nombre = catalogo.NombreMercancia(v.Mercancia, v.Subtipo), sirve = Sirve(v) }),
                }),
                caben = partida.Esperan.Count < Partida.EsperaMaxima,
                pedido = new
                {
                    numero = p.Numero, destino = p.Destino, orden = p.Orden.ToString(),
                    lineas = p.Lineas.Select(l => new { mercancia = l.Mercancia, subtipo = l.Subtipo, nombre = catalogo.NombreMercancia(l.Mercancia, l.Subtipo), cantidad = l.Cantidad, hay = tren?.Vehiculos.Count(l.Vale) ?? 0, playa = P.Vehiculos.Count(l.Vale) }),
                },
                sobran = tren == null ? 0 : tren.Vehiculos.Count(v => !v.EsLocomotora && Sirve(v) == 0),
                nivel = partida.Nivel, cumplidos = partida.PedidosCumplidos, estrellas = partida.Estrellas, golpes = partida.GolpesEnEstePedido, fallos = partida.RevisionesFallidas,
            });
        }
    }
}
