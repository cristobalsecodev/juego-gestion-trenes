using System;
using System.Collections.Generic;
using System.Linq;
using Newtonsoft.Json.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>Los pedidos de trenes de viajeros, que se forman con coches sueltos.</summary>
    public class PruebasCoches
    {
        static Catalogo Cat => Datos.Catalogo;
        static readonly Vehiculo L = Datos.Loco("L", "renfe_319", false), B1 = Coche("b1", "renfe_b11x_azul"), B2 = Coche("b2", "renfe_bb8500"), A = Coche("a", "renfe_a10x_estrella"), C = Coche("c", "renfe_br4x_estrella");
        static Vehiculo Coche(string id, string ficha) => Vehiculo.SinCarga(id, Cat.Remolque(ficha));
        static Pedido DosYUno(OrdenPedido orden) => new Pedido { Orden = orden, RampaMilesimas = 15, Lineas = { new LineaPedido { Coche = "segunda", Cantidad = 2 }, new LineaPedido { Coche = "primera", Cantidad = 1 } } };
        static List<string> Revisar(OrdenPedido o, params Vehiculo[] tren) => DosYUno(o).Revisar(tren, Cat);
        /// <summary>Una partida en la que ya se han hecho esos pedidos. Con dos, toca uno de viajeros.</summary>
        static Partida Con(int hechos, ulong semilla = 1) => Partida.Nueva(Cat, Datos.Trazado(1), semilla, pedidosCumplidos: hechos);

        [Test]
        public void Hay_coches_de_todos_los_tipos()
        {
            foreach (string tipo in new[] { "primera", "segunda", "cafeteria" }) Assert.That(Cat.Coches.Values.Count(c => c.TipoDeCoche == tipo), Is.GreaterThanOrEqualTo(2), tipo);
            foreach (string tipo in new[] { "literas", "camas" }) Assert.That(Cat.Coches.Values.Count(c => c.TipoDeCoche == tipo), Is.GreaterThanOrEqualTo(1), tipo);
            Assert.That(Cat.Vagones.Values.Select(v => v.TipoDeCoche), Is.All.Null);
        }

        [Test]
        public void Un_coche_vale_por_su_clase_y_no_por_su_color()
        {
            Assert.That(Revisar(OrdenPedido.Libre, L, B1, A, B2), Is.Empty); Assert.That(Revisar(OrdenPedido.PorGrupos, L, A, B2, B1), Is.Empty); Assert.That(Revisar(OrdenPedido.Exacto, L, B2, B1, A), Is.Empty);
            Assert.That(DosYUno(OrdenPedido.Libre).Texto(Cat), Is.EqualTo("2 coches de segunda, 1 de primera"));
        }

        [Test]
        public void Las_literas_y_las_camas_no_valen_por_segunda_ni_por_primera()
        {
            var literas = Vehiculo.SinCarga("l", Cat.Coches["renfe_bc10x_estrella"]); var camas = Vehiculo.SinCarga("k", Cat.Coches["renfe_wl7100"]);
            Assert.That(Revisar(OrdenPedido.Libre, L, B1, literas, A), Is.EqualTo(new[] { "Falta 1 coche de segunda", "Sobra 1 coche de literas, que no se ha pedido" }));
            Assert.That(Revisar(OrdenPedido.Libre, L, B1, B2, camas), Is.EqualTo(new[] { "Falta 1 coche de primera", "Sobra 1 coche de camas, que no se ha pedido" }));
        }

        [Test]
        public void Dice_que_falla_con_palabras_de_coches()
        {
            Assert.That(Revisar(OrdenPedido.Libre, L, B1, A), Is.EqualTo(new[] { "Falta 1 coche de segunda" }));
            Assert.That(Revisar(OrdenPedido.Libre, L, B1, B2, A, C), Is.EqualTo(new[] { "Sobra 1 coche con cafetería, que no se ha pedido" }));
            Assert.That(Revisar(OrdenPedido.Libre, L, B1, B2, A, Datos.Vagon("v"), Vehiculo.SinCarga("w", Cat.Vagones["renfe_tt4"])), Is.EqualTo(new[] { "Los vagones de mercancías no van en este tren: hay que soltarlos" }));
            Assert.That(Revisar(OrdenPedido.PorGrupos, L, B1, A, B2), Is.EqualTo(new[] { "Los coches de cada clase tienen que ir seguidos" }));
            Assert.That(Revisar(OrdenPedido.Exacto, L, A, B1, B2), Is.EqualTo(new[] { "El orden, desde la locomotora, tiene que ser: de segunda, de primera" }));
            Assert.That(Revisar(OrdenPedido.Libre, B1, B2, A).Single(), Does.Contain("locomotora de línea"));
        }

        [Test]
        public void Los_pedidos_son_trenes_que_podrian_existir()
        {
            int deNoche = 0;
            for (int nivel = 1; nivel <= GeneradorPedidos.NivelMaximo; nivel++)
                for (ulong s = 1; s <= 200; s++)
                {
                    var p = GeneradorPedidos.DeViajeros(3, nivel, 26.4, 300, new Azar(s)); int De(string t) => p.Lineas.Where(l => l.Coche == t).Sum(l => l.Cantidad); int total = p.Lineas.Sum(l => l.Cantidad); string que = $"nivel {nivel}, semilla {s}: {p.Texto(Cat)}";
                    Assert.That(p.DeViajeros && p.Lineas.All(l => l.Mercancia == null && l.Cantidad > 0) && p.Lineas.Select(l => l.Coche).Distinct().Count() == p.Lineas.Count, que);
                    Assert.That(total, Is.InRange(2, 7), que); Assert.That(De("segunda"), Is.GreaterThanOrEqualTo(1), que); Assert.That(De("primera"), Is.LessThanOrEqualTo(2), que); Assert.That(De("cafeteria"), Is.LessThanOrEqualTo(1), que); Assert.That(p.Lineas.Count, Is.InRange(2, 3), que);
                    bool noche = De("literas") > 0; if (noche) deNoche++; Assert.That(De("literas"), Is.LessThanOrEqualTo(2), que); Assert.That(De("camas"), Is.LessThanOrEqualTo(noche ? 1 : 0), que); if (noche) Assert.That(De("primera") + De("cafeteria"), Is.Zero, que);
                    var corto = GeneradorPedidos.DeViajeros(3, nivel, 26.4, 100, new Azar(s)); Assert.That(27 + 26.4 * corto.Lineas.Sum(l => l.Cantidad), Is.LessThanOrEqualTo(100), que);
                    Assert.That(GeneradorPedidos.DeViajeros(3, nivel, 26.4, -20, new Azar(s)).Lineas.Sum(l => l.Cantidad), Is.EqualTo(1), "aunque las vías sean muy cortas, se pide uno");
                }
            Assert.That(deNoche / (200.0 * GeneradorPedidos.NivelMaximo), Is.InRange(.18, .32), "uno de cada cuatro es de noche");
        }

        [Test]
        public void Uno_de_cada_tres_pedidos_es_de_viajeros_si_hay_pueblo_o_se_juega_solo_en_la_playa()
        {
            Assert.That(Enumerable.Range(0, 9).Select(n => Con(n).Pedido.DeViajeros), Is.EqualTo(new[] { false, false, true, false, false, true, false, false, true }));
            Partida En(params string[] zonas) { var (mundo, trazado) = Mundo.Inventar(Cat, Datos.Trazado(2), zonas, "pequeno", 7); return Partida.Nueva(Cat, trazado, 1, pedidosCumplidos: 2, mundo: mundo); }
            Assert.That(En("pueblo", "mina").Pedido.DeViajeros); Assert.That(En("aceria", "mina").Pedido.DeViajeros, Is.False);
        }

        [Test]
        public void Llegan_los_coches_que_hacen_falta_y_dos_mas_mezclados()
        {
            int revueltos = 0;
            for (ulong s = 1; s <= 150; s++)
            {
                var p = Con(new[] { 2, 5, 8, 11, 14, 17 }[s % 6], s); var tren = p.Esperan.Single(t => t.DeCoches); var coches = tren.Vehiculos.Skip(1).ToList(); int pide = p.Pedido.Lineas.Sum(l => l.Cantidad);
                Assert.That(tren.DeViajeros, Is.False); Assert.That(coches.All(v => v.EsCoche)); Assert.That(tren.LongitudM, Is.LessThanOrEqualTo(250)); Assert.That(coches.Count, Is.EqualTo(pide + 2).Or.EqualTo(8).And.LessThanOrEqualTo(pide + 2));
                foreach (var l in p.Pedido.Lineas) Assert.That(coches.Count(l.Vale), Is.GreaterThanOrEqualTo(l.Cantidad)); if (p.Pedido.Revisar(tren.Vehiculos, Cat).Count > 0) revueltos++;
                // Ninguno de los trenes de viajeros que se pueden traer lo resuelve sin maniobrar.
                foreach (var f in Cat.TrenesViajeros) Assert.That(p.Pedido.Revisar(new[] { L }.Concat(f.Coches.Select((c, i) => Coche("x" + i, c))).ToList(), Cat), Is.Not.Empty, $"{p.Pedido.Texto(Cat)} es {f.Id}");
            }
            Assert.That(revueltos, Is.EqualTo(150));
        }

        [Test]
        public void Con_un_pedido_de_viajeros_se_piden_coches_y_se_guardan_con_la_partida()
        {
            var p = Con(2); int antes = p.Esperan.Count(t => t.DeCoches); while (p.PedirTren()) { }
            Assert.That(p.Esperan.Count, Is.EqualTo(Partida.EsperaMaxima)); if (antes == p.Esperan.Count(t => t.DeCoches)) p.DarEntrada(p.Esperan[0].Numero); Assert.That(p.PedirTren() || p.Esperan.Count(t => t.DeCoches) > antes);
            foreach (var l in p.Pedido.Lineas) Assert.That(p.Esperan.Last().Vehiculos.Count(l.Vale), Is.GreaterThanOrEqualTo(1)); Assert.That(p.Esperan.Last().Vehiculos.Skip(1).All(v => v.EsCoche));
            var q = Partida.Cargar(Cat, p.Guardar()); Assert.That(q.Guardar(), Is.EqualTo(p.Guardar())); Assert.That(q.Pedido.Texto(Cat), Is.EqualTo(p.Pedido.Texto(Cat))); Assert.That(q.Esperan.Select(t => t.DeCoches), Is.EqualTo(p.Esperan.Select(t => t.DeCoches)));
            // Las partidas de antes no dicen nada de coches.
            var j = JObject.Parse(Con(0).Guardar()); foreach (var l in j["pedido"]["lineas"]) ((JObject)l).Remove("coche"); foreach (var t in j["esperan"]) ((JObject)t).Remove("de_coches"); Assert.That(Partida.Cargar(Cat, j.ToString()).Pedido.DeViajeros, Is.False);
        }

        [Test]
        public void Un_tren_de_coches_que_no_es_el_pedido_solo_se_va_si_se_dice()
        {
            var p = Con(2); var tren = p.Esperan.First(t => t.DeCoches); Assert.That(p.DarEntrada(tren.Numero), Is.Null); var pedido = p.Pedido;
            Assert.That(p.DarSalida(), Is.Not.Empty); Assert.That(p.RevisionesFallidas, Is.EqualTo(1)); Assert.That(p.Patio.Vehiculos, Has.Member(tren.Vehiculos[1]));
            Assert.That(p.DarSalida(true), Is.Empty); Assert.That(p.Patio.Vehiculos.Any(v => v.EsCoche), Is.False); Assert.That((p.RevisionesFallidas, p.PedidosCumplidos, p.Estrellas), Is.EqualTo((0, 2, 0))); Assert.That(p.Pedido, Is.SameAs(pedido));
            Assert.That(p.Esperan.Any(t => t.Vehiculos.Any(v => v.EsLocomotora)), "siempre queda una locomotora"); Assert.That(p.PedirTren());
        }

        [Test]
        public void El_tren_del_pueblo_no_sirve_para_contar_con_sus_coches()
        {
            var p = Con(1); p.PedirTrenDeViajeros("estrella"); p.PedirTrenDeViajeros("coches_azules"); var hechos = p.Esperan.Where(t => t.DeViajeros).SelectMany(t => t.Vehiculos).ToList();
            // Se forma el pedido que toca con vagones nuevos, para llegar al de viajeros.
            var vagones = p.Pedido.Lineas.SelectMany(l => p.Esperan.SelectMany(t => t.Vehiculos).Where(l.Vale).Take(l.Cantidad)).ToList(); foreach (var t in p.Esperan) t.Vehiculos.RemoveAll(vagones.Contains);
            p.Patio.Colocar(vagones.Concat(new[] { Datos.Loco("E", "renfe_333", false) }), "linea", 100); p.Patio.Conducir(p.Patio.Vehiculos.First(x => x.Id == "E")); Assert.That(p.DarSalida(), Is.Empty);
            Assert.That(p.Pedido.DeViajeros); var libres = p.Esperan.Where(t => t.DeCoches).SelectMany(t => t.Vehiculos).ToList(); foreach (var l in p.Pedido.Lineas) Assert.That(libres.Count(l.Vale), Is.GreaterThanOrEqualTo(l.Cantidad)); Assert.That(libres.Intersect(hechos), Is.Empty);
        }
    }
}
