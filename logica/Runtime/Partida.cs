using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>Una partida del modo «Formar trenes»: pedidos uno detrás de otro en la misma playa de vías.</summary>
    public sealed class Partida
    {
        const int VersionGuardado = 2;
        /// <summary>Parte de las vías de clasificación y llegada que se llena de vagones. El resto hace falta para maniobrar.</summary>
        const double Ocupacion = 0.6;
        /// <summary>Mercancías distintas entre las que se elige al traer vagones. Con pocas, hay varios vagones de cada una.</summary>
        const int Surtido = 6;
        const int PedidosPorNivel = 2;

        public readonly Catalogo Catalogo;
        public readonly Patio Patio;
        readonly Azar azar;
        int siguienteId = 1;

        /// <summary>El tren que se pide ahora. Es null si el apartadero está ocupado y no puede llegar la locomotora: ver <see cref="PrepararPedido"/>.</summary>
        public Pedido Pedido { get; private set; }
        public int PedidosCumplidos { get; private set; }
        public int Estrellas { get; private set; }
        public int GolpesEnEstePedido { get; private set; }
        public int RevisionesFallidas { get; private set; }
        public int Nivel => Math.Min(1 + PedidosCumplidos / PedidosPorNivel, GeneradorPedidos.NivelMaximo);

        Tramo Via(string uso) => Patio.Red.Definicion.Tramos.First(t => t.Uso == uso);
        IEnumerable<Vehiculo> Vagones => Patio.Vehiculos.Where(v => !v.EsLocomotora);
        public Vehiculo Maniobras => Patio.Vehiculos.First(v => v.DeManiobras);

        Partida(Catalogo cat, Patio patio, Azar azar) { Catalogo = cat; Patio = patio; this.azar = azar; }

        /// <summary>Con pedidos cumplidos y estrellas, se empieza de cero en la playa pero sin perder lo ganado.</summary>
        public static Partida Nueva(Catalogo cat, Red red, ulong semilla, string maniobras = "renfe_310", int pedidosCumplidos = 0, int estrellas = 0)
        {
            var p = new Partida(cat, new Patio(red), new Azar(semilla)) { PedidosCumplidos = pedidosCumplidos, Estrellas = estrellas };
            var loco = Vehiculo.Nueva(p.NuevoId(), cat.Locomotoras[maniobras], true);
            p.Patio.Colocar(new[] { loco }, p.Via("mango").Id, p.Via("mango").LongitudM - 60);
            p.Patio.Conducir(loco);
            p.PrepararPedido();
            return p;
        }

        string NuevoId() => "v" + siguienteId++;

        // ---- jugar

        public List<Evento> Avanzar(double segundos)
        {
            var e = Patio.Avanzar(segundos);
            GolpesEnEstePedido += e.Count(x => x.Tipo == TipoEvento.EngancheBrusco || x.Tipo == TipoEvento.ChoqueTopera);
            return e;
        }

        /// <summary>
        /// El jugador da el tren por formado. Si está bien, sale y llega el siguiente pedido. Si no, devuelve lo que
        /// falla y no pasa nada más: se corrige y se vuelve a intentar.
        /// </summary>
        public List<string> DarSalida()
        {
            if (Pedido == null) return new List<string> { "No hay ningún pedido" };
            if (Patio.VelocidadMs > 0) return new List<string> { "El tren tiene que estar parado" };
            var via = Via("salida");
            var tren = Patio.Cortes.Where(c => c.Ocupacion().Any(o => o.tramo == via)).OrderByDescending(c => c.Vehiculos.Any(v => v.Id == Pedido.Locomotora)).ThenByDescending(c => c.Vehiculos.Count).FirstOrDefault();
            if (tren == null) return new List<string> { $"No hay ningún tren en {via.Nombre}" };

            var faltas = Pedido.Revisar(DesdeSalida(tren, via), Catalogo);
            if (faltas.Count > 0) { RevisionesFallidas++; return faltas; }

            Patio.Quitar(tren);
            Estrellas += 1 + (RevisionesFallidas == 0 ? 1 : 0) + (GolpesEnEstePedido == 0 ? 1 : 0);
            PedidosCumplidos++; Pedido = null;
            PrepararPedido();
            return faltas;
        }

        // La salida está en el extremo B de la vía.
        static IReadOnlyList<Vehiculo> DesdeSalida(Corte tren, Tramo via) =>
            tren.Camino.First(p => p.Tramo == via).Directo ? tren.Vehiculos.Reverse().ToList() : tren.Vehiculos;

        /// <summary>Trae la locomotora de línea y vagones nuevos, y escribe el pedido. Falso si no hay sitio.</summary>
        public bool PrepararPedido()
        {
            if (Pedido != null) return true;
            var apartadero = Via("locomotora");
            if (!Patio.Libre(apartadero.Id, 0, apartadero.LongitudM)) return false;
            foreach (var via in Patio.Red.Definicion.Tramos.Where(t => t.Uso == "llegada" || t.Uso == "clasificacion").OrderByDescending(t => t.Uso == "llegada")) Llenar(via);
            if (!Vagones.Any()) return false;

            var ficha = azar.Elegir(Catalogo.Locomotoras.Values.Where(l => Fisica.MasaMaxRemolcadaT(l, 15) >= Math.Max(700, 70 * GeneradorPedidos.VagonesMax(Nivel)) && l.LongitudM + 5 + Piquete(apartadero, false) <= apartadero.LongitudM && (!l.EsElectrica || apartadero.Electrificado)).ToList());
            // Extremo 1 hacia la salida: el tramo se recorre de A (topera) a B.
            var loco = Vehiculo.Nueva(NuevoId(), ficha, false);
            Patio.Colocar(new[] { loco }, apartadero.Id, 5);
            Pedido = GeneradorPedidos.Generar(PedidosCumplidos + 1, Nivel, Vagones, loco, LargoUtil(Via("salida")), azar);
            GolpesEnEstePedido = 0; RevisionesFallidas = 0;
            return true;
        }

        /// <summary>Lo que cabe en una vía sin pisar los piquetes de sus dos extremos, con un margen para maniobrar.</summary>
        double LargoUtil(Tramo t) => t.LongitudM - Piquete(t, true) - Piquete(t, false) - 20;

        double Piquete(Tramo t, bool enA) => Patio.Red.Definicion.Nodos
            .Where(n => n.Tipo == TipoNodo.Desvio && (n.Recta == t.Id + (enA ? ".A" : ".B") || n.Desviada == t.Id + (enA ? ".A" : ".B"))).Select(n => n.PiqueteM).DefaultIfEmpty(0).First();

        /// <summary>Añade vagones en el hueco más grande de una vía hasta la parte que le toca.</summary>
        void Llenar(Tramo via)
        {
            var hay = Patio.Cortes.SelectMany(c => c.Ocupacion()).Where(o => o.tramo == via).ToList();
            double desde = 0, hueco = 0, x = Piquete(via, true) + 10;
            foreach (double fin in hay.OrderBy(o => o.desde).Select(o => o.desde - 5).Append(via.LongitudM - Piquete(via, false) - 5).ToList())
            {
                if (fin - x > hueco) { desde = x; hueco = fin - x; }
                x = Math.Max(x, hay.Where(o => o.desde - 5 <= fin).Select(o => o.hasta + 5).DefaultIfEmpty(x).Max());
            }
            double tope = Math.Min(LargoUtil(via) * Ocupacion - hay.Sum(o => o.hasta - o.desde), hueco), largo = 0;
            var tren = new List<Vehiculo>();
            // Primero las que ya hay en la playa y, si faltan hasta completar el surtido, otras nuevas.
            var otras = Catalogo.Vagones.Values.SelectMany(v => v.Mercancias).Distinct().ToList(); azar.Barajar(otras);
            var mercancias = Vagones.GroupBy(v => v.Mercancia).OrderByDescending(g => g.Count()).Select(g => g.Key).Take(Surtido - 1).Union(otras).Take(Surtido).ToList();
            string mercancia = null;
            while (true)
            {
                // Cada mercancía suele venir en varios vagones, y luego se barajan todos. La mitad de las veces toca la más escasa.
                if (mercancia == null || azar.Entre(1, 3) == 1) mercancia = azar.Entre(0, 1) == 0 ? azar.Elegir(mercancias) : mercancias.OrderBy(m => Vagones.Concat(tren).Count(v => v.Mercancia == m)).First();
                var ficha = azar.Elegir(Catalogo.Vagones.Values.Where(v => v.Mercancias.Contains(mercancia)).ToList());
                var vagon = Cargador.Cargar(NuevoId(), ficha, mercancia, Catalogo, azar);
                if (vagon == null) { mercancia = null; continue; }
                if (largo + vagon.LongitudM > tope) break;
                tren.Add(vagon); largo += vagon.LongitudM;
            }
            azar.Barajar(tren);
            if (tren.Count > 0) Patio.Colocar(tren, via.Id, desde);
        }

        // ---- guardar y cargar

        public string Guardar() => Json.Escribir(new Guardado
        {
            Version = VersionGuardado, Azar = azar.Estado.ToString(), SiguienteId = siguienteId, Pedido = Pedido,
            PedidosCumplidos = PedidosCumplidos, Estrellas = Estrellas, Golpes = GolpesEnEstePedido, RevisionesFallidas = RevisionesFallidas,
            Patio = Patio.Red.Definicion.Id, Conducida = Patio.Conducida?.Id,
            Desviadas = Patio.Red.Definicion.Nodos.Where(n => n.ADesviada).Select(n => n.Id).ToList(),
            Cortes = Patio.Cortes.Select(c => new CorteGuardado
            {
                InicioM = c.InicioM,
                Camino = c.Camino.Select(p => p.ToString()).ToList(),
                Vehiculos = c.Vehiculos.Select(v => new VehiculoGuardado { Id = v.Id, Ficha = v.FichaId, DeManiobras = v.DeManiobras, Girado = v.Girado, Mercancia = v.Mercancia, Subtipo = v.Subtipo, MasaCargaT = v.MasaCargaT, Cargas = v.Cargas.ToList() }).ToList(),
            }).ToList(),
        });

        /// <summary>Sigue una partida guardada. Un tren que estuviera en marcha queda parado.</summary>
        public static Partida Cargar(Catalogo cat, Red red, string json)
        {
            var g = Json.Leer<Guardado>(json);
            if (g.Version != VersionGuardado) throw new NotSupportedException($"Partida guardada con la versión {g.Version}");
            if (g.Patio != red.Definicion.Id) throw new ArgumentException($"La partida es de {g.Patio}, no de {red.Definicion.Id}");
            foreach (var n in red.Nodos.Values) n.ADesviada = g.Desviadas.Contains(n.Id);
            var p = new Partida(cat, new Patio(red), new Azar(ulong.Parse(g.Azar)))
            { siguienteId = g.SiguienteId, Pedido = g.Pedido, PedidosCumplidos = g.PedidosCumplidos, Estrellas = g.Estrellas, GolpesEnEstePedido = g.Golpes, RevisionesFallidas = g.RevisionesFallidas };
            foreach (var c in g.Cortes)
                p.Patio.Reponer(new Corte(
                    c.Vehiculos.Select(v => cat.Locomotoras.TryGetValue(v.Ficha, out var l) ? Vehiculo.Nueva(v.Id, l, v.DeManiobras, v.Girado) : Vehiculo.Nuevo(v.Id, cat.Vagones[v.Ficha], v.Mercancia, v.Subtipo, v.MasaCargaT, v.Cargas, v.Girado)),
                    c.Camino.Select(s => new Paso(red.Tramos[s.Substring(0, s.Length - 1)], s.EndsWith(">"))), c.InicioM));
            if (g.Conducida != null) p.Patio.Conducir(p.Patio.Vehiculos.First(v => v.Id == g.Conducida));
            return p;
        }

        sealed class Guardado
        {
            public int Version, SiguienteId, PedidosCumplidos, Estrellas, Golpes, RevisionesFallidas;
            public string Azar, Patio, Conducida;
            public Pedido Pedido;
            public List<string> Desviadas;
            public List<CorteGuardado> Cortes;
        }
        sealed class CorteGuardado { public double InicioM; public List<string> Camino; public List<VehiculoGuardado> Vehiculos; }
        sealed class VehiculoGuardado { public string Id, Ficha, Mercancia, Subtipo; public bool DeManiobras, Girado; public double MasaCargaT; public List<string> Cargas; }
    }
}
