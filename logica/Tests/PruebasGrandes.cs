using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.Json.Nodes;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>Los pedidos de trenes largos, de hasta 750 m.</summary>
    public class PruebasGrandes
    {
        static readonly Catalogo Cat = Datos.Catalogo;
        static Partida Nueva(ulong semilla, int hechos = 7, string tamano = null)
        {
            if (tamano == null) return Partida.Nueva(Cat, Datos.Trazado(2).ConTuneles(semilla), semilla, pedidosCumplidos: hechos);
            var (m, t) = Mundo.Inventar(Cat, Datos.Trazado(2), new[] { "monte", "mina" }, tamano, semilla, 40, true).Unidos(); return Partida.Nueva(Cat, t, semilla, pedidosCumplidos: hechos, mundo: m);
        }
        static double Arrastra(Vehiculo l) => Fisica.MasaMaxRemolcadaT(l.Locomotora, GeneradorPedidos.RampaMaxima);

        [Test]
        public void Son_uno_de_cada_seis_y_nunca_de_viajeros()
        {
            var cuales = Enumerable.Range(1, 60).Where(GeneradorPedidos.TocaGrande).ToList(); Assert.That(cuales.Take(3), Is.EqualTo(new[] { 8, 14, 20 })); Assert.That(cuales.All(n => n % GeneradorPedidos.CadaCuantos != 0)); Assert.That(cuales.Count, Is.LessThanOrEqualTo(10));
            for (int hechos = 0; hechos < 20; hechos++) Assert.That(Nueva(3, hechos).Pedido.Grande, Is.EqualTo(cuales.Contains(hechos + 1)), $"pedido {hechos + 1}");
        }

        /// <summary>Con los vagones más largos y las locomotoras más largas no pasa de 750 m. Dos de las que hay pueden con él, y están todos los vagones.</summary>
        [Test]
        public void Miden_como_mucho_750_metros_y_dos_locomotoras_pueden_con_ellos()
        {
            var largos = new List<double>(); var masas = new List<double>(); var trenes = new List<int>(); var vistas = new HashSet<string>(); int conUna = 0;
            for (ulong s = 1; s <= 300; s++)
            {
                var p = Nueva(s, new[] { 7, 13, 19 }[s % 3]); var o = p.Pedido; Assert.That(o.Grande && !o.DeViajeros); var hay = p.Esperan.SelectMany(t => t.Vehiculos).ToList(); string que = $"semilla {s}: {o.Texto(Cat)}";
                foreach (var l in o.Lineas) { Assert.That(hay.Count(l.Vale), Is.GreaterThanOrEqualTo(l.Cantidad), que); Assert.That(l.Cantidad, Is.GreaterThanOrEqualTo(4), que); vistas.Add(l.Mercancia); }
                var locos = hay.Where(v => v.EsLocomotora).OrderByDescending(Arrastra).Take(2).ToList(); var (largo, masa) = GeneradorPedidos.Medidas(o, Cat);
                Assert.That(largo + 2 * Cat.Locomotoras.Values.Where(l => !l.EsUnidad).Max(l => l.LongitudM), Is.LessThanOrEqualTo(750), que); Assert.That(locos.Sum(Arrastra), Is.GreaterThanOrEqualTo(masa), que); Assert.That(p.Esperan.All(t => t.LongitudM <= 250), que);
                double real = locos.Sum(l => l.LongitudM) + o.Lineas.Sum(l => hay.Where(l.Vale).Take(l.Cantidad).Sum(v => v.LongitudM)); Assert.That(real, Is.InRange(450, 750), que); largos.Add(real); masas.Add(masa); trenes.Add(p.Esperan.Count);
                // De las que vienen con sus vagones, si alguna puede sola en su camino.
                if (p.Esperan.Where(t => t.Vehiculos.Skip(1).Count(v => !o.Lineas.Any(l => l.Vale(v))) <= 1).Select(t => t.Vehiculos[0]).Any(l => Fisica.MasaMaxRemolcadaT(l.Locomotora, o.RampaMilesimas) >= o.Lineas.Sum(l => hay.Where(l.Vale).Take(l.Cantidad).Sum(v => v.MasaT)))) conUna++; if (s <= 12) TestContext.WriteLine($"{que} ({o.Orden}): {real:0} m, {masa:0} t, {p.Esperan.Count} trenes");
            }
            TestContext.WriteLine($"de {largos.Min():0} a {largos.Max():0} m, media {largos.Average():0}; de {masas.Min():0} a {masas.Max():0} t, media {masas.Average():0}; de {trenes.Min()} a {trenes.Max()} trenes; {conUna} con una locomotora; {string.Join(", ", vistas)}");
            Assert.That(vistas.Count, Is.GreaterThan(10)); Assert.That(largos.Count(l => l > 650), Is.GreaterThan(30)); Assert.That(conUna, Is.LessThan(90), "lo normal es que hagan falta dos");
        }

        [Test]
        public void El_jugador_automatico_los_forma([Values(0, 1, 2, 3)] int parte)
        {
            var esquinas = new HashSet<string>(); double max = 0;
            for (int s = 1 + parte * 5; s <= 5 + parte * 5; s++)
            {
                var p = Nueva((ulong)s, new[] { 7, 13, 19 }[s % 3], new[] { null, "pequeno", null, "mediano" }[s % 4]); string que = $"semilla {s}: {p.Pedido.Texto(Cat)}"; var m = new Maniobrista(p); esquinas.Add(p.Trazado.Donde(p.Trazado.Salida));
                try { m.Formar(); max = Math.Max(max, m.LargoGrande); Assert.That(p.Pedido.Grande, Is.False); for (int i = 0; i < 2; i++) { que = $"semilla {s}, después: {p.Pedido.Texto(Cat)}"; m.Formar(); } } catch (Exception e) { throw new Exception(que, e); }
                Assert.That(p.Estrellas, Is.EqualTo(9), que);
            }
            TestContext.WriteLine($"hasta {max:0} m; salidas: {string.Join(", ", esquinas)}");
        }

        [Test]
        public void Donde_no_hay_una_via_larga_no_se_piden() { for (ulong s = 1; s < 20; s++) { var p = Partida.Nueva(Cat, Datos.Trazado(2), s, pedidosCumplidos: 7); Assert.That(p.Pedido.Grande, Is.False); Assert.That(p.Pedido.Lineas, Is.Not.Empty); } }

        [Test]
        public void Si_se_pierden_vagones_se_pueden_pedir_otros()
        {
            var p = Nueva(4); var l = p.Pedido.Lineas[0]; int espera = p.Esperan.Count; while (p.Esperan.Count >= Partida.EsperaMaxima) { Assert.That(p.PedirTren(), Is.False); var t = p.Esperan[0]; p.DarEntrada(t.Numero); foreach (var c in p.Patio.Cortes.Where(c => c.Vehiculos.Contains(t.Vehiculos[0])).ToList()) p.Patio.Quitar(c); }
            Assert.That(p.PedirTren(), Is.True); foreach (var x in p.Pedido.Lineas) Assert.That(p.Esperan.SelectMany(t => t.Vehiculos).Count(x.Vale), Is.GreaterThanOrEqualTo(x.Cantidad));
        }

        [Test]
        public void Guardar_y_seguir_da_la_misma_partida() { string g = Nueva(6).Guardar(); var q = Partida.Cargar(Cat, g); Assert.That(q.Pedido.Grande); Assert.That(q.Guardar(), Is.EqualTo(g)); }

        /// <summary>El tren más largo que se puede pedir se va entero por el túnel, y no se quita mientras se vea algo de él.</summary>
        [Test]
        public void Uno_de_750_metros_se_va_sin_desaparecer_a_la_vista([Values(1, 2, 3, 4)] int semilla)
        {
            var p = Nueva((ulong)semilla, 7, "pequeno"); var ficha = Cat.Vagones.Values.Where(v => v.Mercancias.Contains("carbon") && !v.SoloAPeticion).OrderByDescending(v => v.LongitudM).First(); var maq = Cat.Locomotoras["renfe_333"];
            var tren = new List<Vehiculo> { Vehiculo.Nueva("a", maq, false), Vehiculo.Nueva("b", maq, false) }; double cabe = Math.Min(750, p.Patio.Red.Tramos["via_salida"].LongitudM - 10); while (tren.Sum(v => v.LongitudM) + ficha.LongitudM <= cabe) tren.Add(Vehiculo.Nuevo("c" + tren.Count, ficha, "carbon", null, 40, new string[0]));
            var via = p.Patio.Red.Tramos["via_salida"]; bool alFinal = via.Piezas[via.Piezas.Count - 1] is var u && Math.Max(Math.Abs(u.X), Math.Abs(u.FinX)) >= Math.Abs(p.Trazado.Salida.ProtegidaDesdeX) - 1; double largo = tren.Sum(v => v.LongitudM); if (alFinal) tren.Reverse();
            Assert.That(largo, Is.GreaterThan(700)); var l = tren.Single(v => v.Id == "a"); p.Patio.Colocar(tren, "via_salida", alFinal ? via.LongitudM - largo - 5 : 5); Assert.That(p.Patio.Conducir(l), Is.True);
            Assert.That(p.DarSalida(), Is.Not.Empty, "no es lo que se ha pedido"); var c = new Conductor(); p.Pedido.Lineas.Clear(); p.Pedido.Lineas.Add(new LineaPedido { Mercancia = "carbon", Cantidad = tren.Count - 2 }); Assert.That(p.DarSalida(), Is.Empty);
            double visto = 1e9; var tunel = p.Trazado.Tuneles(p.Linea).Single(); for (int i = 0; i < 9000 && p.Patio.Vehiculos.Contains(l); i++)
            {
                visto = p.Patio.CorteDe(l).Ocupacion().Sum(o => o.tramo != p.Linea ? o.hasta - o.desde : Math.Max(0, tunel.desde - o.desde) + Math.Max(0, o.hasta - tunel.hasta)); c.Mandar(p); p.Avanzar(0.1);
            }
            Assert.That(p.Patio.Vehiculos, Does.Not.Contain(l)); Assert.That(visto, Is.LessThan(2), "metros que se veían al quitarlo"); Assert.That(p.PedidosCumplidos, Is.EqualTo(8));
        }

        /// <summary>Los túneles de las primeras partidas que los tuvieron eran de 30 celdas. Al cargarlas se alargan.</summary>
        [Test]
        public void Las_partidas_con_tuneles_cortos_se_cargan_con_los_de_ahora([Values(1, 2, 3)] int semilla)
        {
            var p = Nueva((ulong)semilla, 2, "pequeno"); string bueno = p.Guardar(); var g = JsonNode.Parse(bueno); var t = JsonNode.Parse(g["trazado"].GetValue<string>()); int Num(JsonNode n, string que) => n[que]?.GetValue<int>() ?? 0;     // los ceros no se escriben
            foreach (var b in new[] { t["salida"], t["llegada"] })
            {
                int x = Num(b, "x"), corto = x - Math.Sign(x) * 28; b["x"] = corto;
                foreach (var z in t["trazos"].AsArray()) if (Num(z, "fila") == Num(b, "fila")) foreach (string k in new[] { "x", "hasta_x" }) if (Num(z, k) == x) z[k] = corto;
            }
            g["trazado"] = t.ToJsonString(); foreach (var b in g["mundo"]["relieve"]["bocas"].AsArray()) b["largo_m"] = 405;
            string viejo = g.ToJsonString(); var q = Partida.Cargar(Cat, viejo); Assert.That(q.Trazado.Salida.X, Is.EqualTo(p.Trazado.Salida.X)); Assert.That(q.Trazado.Llegada.X, Is.EqualTo(p.Trazado.Llegada.X)); Assert.That(q.Trazado.Error(), Is.Null);
            Assert.That(q.Guardar(), Is.EqualTo(bueno)); foreach (var v in new[] { q.Linea, q.TunelDeLlegada }) Assert.That(q.Trazado.Tuneles(v).Sum(x => x.hasta - x.desde), Is.GreaterThan(750));
        }

        /// <summary>Dos locomotoras de línea tiran las dos. La de maniobras arrastra a otra sin que le ayude.</summary>
        [Test]
        public void Dos_locomotoras_tiran_el_doble()
        {
            double Corre(bool dos, bool deManiobras)
            {
                var p = new Patio(new Red(Datos.Trazado(2).ConTuneles(1).Compilar())); var ficha = Cat.Locomotoras["renfe_333"]; var uno = Vehiculo.Nueva("a", ficha, deManiobras); var tren = new List<Vehiculo> { uno }; if (dos) tren.Insert(0, Vehiculo.Nueva("b", ficha, false));
                for (int i = 0; i < 12; i++) tren.Insert(0, Vehiculo.Nuevo("c" + i, Cat.Vagones["renfe_tt4"], "carbon", null, 57, new string[0])); p.Colocar(tren, "v1", 1); p.Conducir(uno); p.CambiarSentido(1); p.Regulador = 1; p.Avanzar(12); return p.VelocidadMs;
            }
            Assert.That(Corre(true, false) / Corre(false, false), Is.GreaterThan(1.6)); Assert.That(Corre(true, true), Is.LessThan(Corre(false, true)));
        }
    }
}
