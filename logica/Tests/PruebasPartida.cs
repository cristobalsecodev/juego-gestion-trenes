using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>Un jugador automático que solo usa las órdenes del jugador. Si él puede, el pedido se puede cumplir.</summary>
    sealed class Maniobrista
    {
        readonly Partida p; readonly Patio t;
        static readonly string[] Origen = { "v2", "v3", "v4", "v5" };
        static readonly Dictionary<string, (string, bool)[]> Rutas = new Dictionary<string, (string, bool)[]>
        {
            ["v1"] = new[] { ("d1", false) }, ["v2"] = new[] { ("d1", true), ("d2", true) }, ["v3"] = new[] { ("d1", true), ("d2", false), ("d3", true) },
            ["v4"] = new[] { ("d1", true), ("d2", false), ("d3", false), ("d4", true) }, ["v5"] = new[] { ("d1", true), ("d2", false), ("d3", false), ("d4", false) },
        };
        public int Viajes;
        public Maniobrista(Partida partida) { p = partida; t = p.Patio; }

        void Agujas(string via) { foreach (var (d, desv) in Rutas[via]) Assert.That(t.PonerAguja(d, desv), Is.True, $"aguja {d}"); }
        Corte Mio => t.CorteDe(t.Conducida);
        // De la locomotora hacia las vías.
        List<Vehiculo> Llevo() { var l = Mio.Vehiculos.ToList(); if (l[0] != t.Conducida) l.Reverse(); Assert.That(l[0], Is.EqualTo(t.Conducida)); return l; }
        double Hasta(string via) => Mio.Ocupacion().Where(o => o.tramo.Id == via).Select(o => o.hasta).DefaultIfEmpty(0).Max();
        void AlMango()
        {
            t.Desplazar(-2000);
            Assert.That(Mio.Ocupacion().All(o => o.tramo.Id == "mango"), $"no cabe en el mango: {Mio}");
        }
        // Avanza hasta que lo más adelantado que lleva queda a esos metros del extremo A de la vía.
        void Meter(string via, double hasta)
        {
            double antes; do { antes = Hasta(via); t.Desplazar(antes > 0 ? hasta - antes : 5); } while (Hasta(via) < hasta - 0.01 && (antes == 0 || Hasta(via) > antes));
        }
        // Hasta tocar y un centímetro más: engancha sin empujar.
        void Acercarse(int sentido) { t.CambiarSentido(sentido); var (metros, motivo) = t.Visibilidad(); Assert.That(motivo, Is.EqualTo(Motivo.Vehiculos)); t.Desplazar(sentido * (metros + 0.01)); }
        void Coger(string via) { int n = Mio.Vehiculos.Count; Acercarse(1); Assert.That(Mio.Vehiculos.Count, Is.GreaterThan(n), $"nada que coger en {via}"); }
        List<Vehiculo> En(string via) => t.Cortes.SelectMany(c => { var tr = c.Ocupacion().First(); var ids = c.Camino[0].Directo ? c.Vehiculos : c.Vehiculos.Reverse(); return tr.tramo.Id == via ? ids.Select((v, i) => (v, tr.desde, i)) : Enumerable.Empty<(Vehiculo, double, int)>(); }).OrderBy(x => x.Item2).ThenBy(x => x.Item3).Select(x => x.Item1).ToList();

        public void Formar()
        {
            var pedidos = p.Pedido.Lineas.SelectMany(l => Enumerable.Repeat(l, l.Cantidad)).ToList();
            double sitio = t.Red.Tramos["v1"].LongitudM - t.Red.Nodos["d5"].PiqueteM - 5;
            bool primero = true;
            foreach (var linea in pedidos)
            {
                Viajes++;
                // El vagón que sirve con menos vehículos delante.
                var (via, n) = Origen.Select(o => (o, En(o).FindIndex(v => linea.Vale(v)))).Where(x => x.Item2 >= 0).OrderBy(x => x.Item2).First();
                var quiero = En(via)[n];
                Agujas(via); while (!Llevo().Contains(quiero)) Coger(via);
                var llevo = Llevo(); int i = llevo.IndexOf(quiero);
                if (i + 1 < llevo.Count) Assert.That(t.Desenganchar(quiero, llevo[i + 1]), Is.True);
                AlMango();
                Agujas("v1"); if (primero) Meter("v1", sitio); else Coger("v1");
                primero = false;
                llevo = Llevo(); Assert.That(t.Desenganchar(llevo[i - 1], quiero), Is.True);
                AlMango();
                if (i > 1)                                  // devolver los que estorbaban
                {
                    Agujas(via);
                    if (En(via).Count > 0) Coger(via); else Meter(via, t.Red.Nodos["d1"].PiqueteM + 15 + Llevo().Skip(1).Sum(v => v.LongitudM));
                    llevo = Llevo(); Assert.That(t.Desenganchar(llevo[0], llevo[1]), Is.True);
                    AlMango();
                }
            }
            // La locomotora de línea sale del apartadero y retrocede hasta el tren.
            var linea1 = t.Vehiculos.First(v => v.Id == p.Pedido.Locomotora);
            Assert.That(t.Conducir(linea1), Is.True);
            Assert.That(t.PonerAguja("d6", true) && t.PonerAguja("d5", false), Is.True);
            t.Desplazar(200); Assert.That(t.PonerAguja("d6", false), Is.True);
            Acercarse(-1); Assert.That(Mio.Vehiculos.Count, Is.EqualTo(pedidos.Count + 1));
            Assert.That(p.DarSalida(), Is.Empty);
            Assert.That(t.Conducir(p.Maniobras), Is.True);
        }
    }

    public class PruebasPartida
    {
        static Partida Nueva(ulong semilla) => Partida.Nueva(Datos.Catalogo, Datos.Red(), semilla);

        [Test]
        public void Los_pedidos_de_todos_los_niveles_se_pueden_cumplir()
        {
            int viajes = 0, pedidos = 0; double maxLargo = 0;
            for (ulong s = 1; s <= 100; s++)
            {
                var p = Nueva(s); var m = new Maniobrista(p);
                for (int i = 0; i < 2 * GeneradorPedidos.NivelMaximo + 2; i++)
                {
                    Assert.That(p.Pedido, Is.Not.Null, $"semilla {s}, pedido {i + 1}: sin sitio");
                    Assert.That(p.Pedido.Lineas.Count, Is.EqualTo(new[] { 1, 2, 3, 2, 3, 2, 3, 4 }[p.Nivel - 1]), $"semilla {s}, nivel {p.Nivel}: {p.Pedido.Texto(p.Catalogo)}");
                    Assert.That(p.Pedido.Lineas.Sum(l => l.Cantidad), Is.GreaterThanOrEqualTo(new[] { 2, 3, 5, 4, 6, 4, 6, 8 }[p.Nivel - 1]), $"semilla {s}, nivel {p.Nivel}: {p.Pedido.Texto(p.Catalogo)}");
                    try { m.Formar(); } catch (Exception e) { throw new Exception($"semilla {s}, pedido {i + 1}: {p.Pedido?.Texto(p.Catalogo)}", e); }
                    pedidos++;
                    maxLargo = Math.Max(maxLargo, p.Patio.Vehiculos.Sum(v => v.LongitudM));
                }
                Assert.That(p.Estrellas, Is.EqualTo(3 * p.PedidosCumplidos));
                viajes += m.Viajes;
            }
            TestContext.WriteLine($"{pedidos} pedidos, {viajes} vagones movidos, hasta {maxLargo:0} m de vehículos en la playa");
        }

        [Test]
        public void La_dificultad_sube()
        {
            var p = Nueva(3); var m = new Maniobrista(p); var totales = new List<int>(); var ordenes = new List<OrdenPedido>();
            for (int i = 0; i < 16; i++) { totales.Add(p.Pedido.Lineas.Sum(l => l.Cantidad)); ordenes.Add(p.Pedido.Orden); TestContext.WriteLine($"{p.Nivel}: {p.Pedido.Texto(p.Catalogo)} ({p.Pedido.Orden}) con {p.Patio.Vehiculos.First(v => v.Id == p.Pedido.Locomotora).FichaId}, a {p.Pedido.Destino}"); m.Formar(); }
            Assert.That(totales.Take(4).Average(), Is.LessThan(totales.Skip(12).Average()));
            Assert.That(ordenes.First(), Is.EqualTo(OrdenPedido.Libre)); Assert.That(ordenes.Last(), Is.EqualTo(OrdenPedido.Exacto));
        }

        [Test]
        public void Un_tren_mal_formado_no_sale_y_cuesta_una_estrella()
        {
            var p = Nueva(5); var antes = p.Pedido;
            Assert.That(p.DarSalida().Single(), Does.StartWith("No hay ningún tren"));    // no cuenta como fallo
            p.Patio.PonerAguja("d1", false); p.Patio.Desplazar(300);
            Assert.That(p.DarSalida(), Has.Count.GreaterThan(1)); p.Patio.Desplazar(-300);
            Assert.That(p.Pedido, Is.SameAs(antes));
            new Maniobrista(p).Formar();
            Assert.That(p.Estrellas, Is.EqualTo(2));
        }

        [Test]
        public void Guardar_y_seguir_da_la_misma_partida()
        {
            var p = Nueva(7); new Maniobrista(p).Formar(); p.Patio.PonerAguja("d1", false); p.Patio.Desplazar(150);
            string g = p.Guardar(); var q = Partida.Cargar(Datos.Catalogo, Datos.Red(), g);
            Assert.That(q.Guardar(), Is.EqualTo(g));
            p.Patio.Desplazar(-150); q.Patio.Desplazar(-150);
            new Maniobrista(p).Formar(); new Maniobrista(q).Formar();
            Assert.That(q.Guardar(), Is.EqualTo(p.Guardar()));
        }

        [Test]
        public void Se_puede_empezar_en_otra_playa_sin_perder_lo_ganado()
        {
            var p = Partida.Nueva(Datos.Catalogo, Datos.Red(), 4, pedidosCumplidos: 9, estrellas: 25);
            Assert.That((p.Nivel, p.Estrellas, p.Pedido.Numero), Is.EqualTo((5, 25, 10)));
        }

        [Test]
        public void La_misma_semilla_da_la_misma_partida() => Assert.That(Nueva(9).Guardar(), Is.EqualTo(Nueva(9).Guardar()).And.Not.EqualTo(Nueva(10).Guardar()));
    }
}
