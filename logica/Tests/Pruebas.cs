using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    static class Datos
    {
        public static readonly string Carpeta = Buscar();
        public static readonly Catalogo Catalogo = Catalogo.DesdeCarpeta(Carpeta);
        public static Red Red() => Trenes.Logica.Red.DesdeJson(File.ReadAllText(Path.Combine(Carpeta, "patios", "patio_1.json")));

        // Sube desde donde se ejecuten las pruebas hasta encontrar la carpeta «datos» del repositorio.
        static string Buscar()
        {
            foreach (var inicio in new[] { AppContext.BaseDirectory, Directory.GetCurrentDirectory() })
                for (var d = new DirectoryInfo(inicio); d != null; d = d.Parent)
                    if (File.Exists(Path.Combine(d.FullName, "datos", "mercancias.json"))) return Path.Combine(d.FullName, "datos");
            throw new DirectoryNotFoundException("No se encuentra la carpeta datos");
        }

        public static Vehiculo Vagon(string id, string mercancia = "carbon", string ficha = "renfe_tt4", string subtipo = null) =>
            Vehiculo.Nuevo(id, Catalogo.Vagones[ficha], mercancia, subtipo, 50, new string[0]);
        public static Vehiculo Loco(string id, string ficha = "renfe_310", bool maniobras = true) => Vehiculo.Nueva(id, Catalogo.Locomotoras[ficha], maniobras);
        public static string Ids(Corte c) => string.Join(" ", c.Vehiculos.Select(v => v.Id));
        public static string Mirando(Corte c, string tramo) { var ids = c.Vehiculos.Select(v => v.Id); return string.Join(" ", c.Camino.First(p => p.Tramo.Id == tramo).Directo ? ids : ids.Reverse()); }
    }

    public class PruebasCatalogo
    {
        [Test]
        public void Toda_mercancia_de_un_vagon_tiene_ficha_y_alguna_carga_que_cabe()
        {
            var cat = Datos.Catalogo;
            foreach (var v in cat.Vagones.Values)
                foreach (var m in v.Mercancias)
                {
                    Assert.That(cat.Mercancias, Contains.Key(m));
                    for (ulong s = 0; s < 30; s++)
                    {
                        var c = Cargador.Cargar("x", v, m, cat, new Azar(s));
                        Assert.That(c, Is.Not.Null, $"{v.Id} con {m}");
                        Assert.That(c.MasaCargaT, Is.GreaterThan(0).And.LessThanOrEqualTo(v.CargaMaxT + 1e-6), $"{v.Id} con {m}: {string.Join(" ", c.Cargas)}");
                    }
                }
        }

        [Test]
        public void Toda_carga_suelta_cabe_en_algun_vagon()
        {
            var cat = Datos.Catalogo;
            var usadas = new HashSet<string>();
            foreach (var v in cat.Vagones.Values) foreach (var m in v.Mercancias) for (ulong s = 0; s < 100; s++) usadas.UnionWith(Cargador.Cargar("x", v, m, cat, new Azar(s)).Cargas);
            Assert.That(cat.Cargas.Keys.Except(usadas), Is.Empty);
        }

        [Test]
        public void El_Leopardo_solo_va_en_la_plataforma_PMM()
        {
            var cat = Datos.Catalogo;
            for (ulong s = 0; s < 100; s++) Assert.That(Cargador.Cargar("x", cat.Vagones["renfe_mm1"], "vehiculos_militares", cat, new Azar(s)).Cargas, Has.No.Member("leopard_2e"));
        }

        [Test]
        public void Una_rampa_mas_dura_deja_llevar_menos()
        {
            var l = Datos.Catalogo.Locomotoras["renfe_253"];
            Assert.That(Fisica.MasaMaxRemolcadaT(l, 15), Is.InRange(1000, 2000).And.LessThan(Fisica.MasaMaxRemolcadaT(l, 5)));
        }
    }

    public class PruebasPatio
    {
        Patio patio; Vehiculo loco;
        double Piquete => patio.Red.Nodos["d1"].PiqueteM;

        [SetUp]
        public void Preparar()
        {
            patio = new Patio(Datos.Red()); loco = Datos.Loco("L");
            patio.Colocar(new[] { loco }, "mango", 100); patio.Conducir(loco);
        }

        [Test]
        public void Sigue_las_agujas()
        {
            patio.Desplazar(200);
            Assert.That(patio.CorteDe(loco).Camino.Single().Tramo.Id, Is.EqualTo("v1"));
            patio.Desplazar(-200);
            Assert.That(patio.CorteDe(loco).Camino.Single().Tramo.Id, Is.EqualTo("mango"));
            Assert.That(patio.CorteDe(loco).Ocupacion().Single().desde, Is.EqualTo(100).Within(1e-6));
        }

        [Test]
        public void Se_para_en_la_topera()
        {
            Assert.That(patio.Desplazar(-500), Is.EqualTo(100).Within(1e-6));
            Assert.That(patio.Desplazar(10), Is.EqualTo(10).Within(1e-6));
        }

        [Test]
        public void No_se_mueve_una_aguja_ocupada()
        {
            patio.Desplazar(260 - 100 - 5);
            Assert.That(patio.PonerAguja("d1", true), Is.False);
            patio.Desplazar(-10);
            Assert.That(patio.PonerAguja("d1", true), Is.True);
        }

        [Test]
        public void Con_la_aguja_en_contra_espera_en_el_piquete()
        {
            patio.Desplazar(300); patio.PonerAguja("d1", true);
            var e = new List<Evento>(); patio.Desplazar(-400, e);
            Assert.That(e.Single().Motivo, Is.EqualTo(Motivo.AgujaEnContra));
            Assert.That(patio.CorteDe(loco).Ocupacion().Single().desde, Is.EqualTo(Piquete).Within(1e-6));
        }

        [Test]
        public void Un_vagon_mal_apartado_cierra_la_otra_via()
        {
            patio.Colocar(new[] { Datos.Vagon("a") }, "v1", 10); patio.PonerAguja("d1", true);
            var e = new List<Evento>(); patio.Desplazar(300, e);
            Assert.That(e.Single().Motivo, Is.EqualTo(Motivo.PiqueteOcupado));
            Assert.That(patio.CorteDe(loco).Ocupacion().Single().hasta, Is.EqualTo(260).Within(1e-6));
        }

        [TestCase("v2", true)]
        [TestCase("v3", false)]
        public void Un_vagon_pasado_el_segundo_desvio_aun_cierra_la_via_1(string via, bool aDesviada)
        {
            // Entre D1 y D2 hay menos metros que hasta el piquete de D1, así que lo que quede justo detrás de D2 estorba.
            double pasado = Piquete - patio.Red.Tramos["e1"].LongitudM; Assert.That(pasado, Is.GreaterThan(1));
            string tramo = via == "v2" ? "v2" : "e2";
            foreach (var (desde, motivo) in new[] { (pasado - 1, Motivo.PiqueteOcupado), (pasado + 0.1, Motivo.Ninguno) })
            {
                Preparar(); patio.Colocar(new[] { Datos.Vagon("a") }, tramo, desde); patio.PonerAguja("d2", !aDesviada);
                patio.CambiarSentido(1); Assert.That(patio.Visibilidad(300).motivo, Is.EqualTo(motivo), $"{tramo} {desde}");
                for (int i = 0; i < 300; i++) patio.Desplazar(1);       // a pasos cortos, como al jugar
                Assert.That(patio.CorteDe(loco).Camino.Last().Tramo.Id, Is.EqualTo(motivo == Motivo.Ninguno ? "v1" : "mango"));
            }
        }

        [Test]
        public void Con_la_via_1_ocupada_espera_antes_del_segundo_desvio()
        {
            patio.PonerAguja("d1", true); patio.PonerAguja("d2", true);
            for (int i = 0; i < 350; i++) patio.Desplazar(1);
            Assert.That(patio.CorteDe(loco).Camino.Single().Tramo.Id, Is.EqualTo("v2"));
            patio.Colocar(new[] { Datos.Vagon("a") }, "v1", 20);
            var e = new List<Evento>(); for (int i = 0; i < 300; i++) patio.Desplazar(-1, e);
            Assert.That(e.First().Motivo, Is.EqualTo(Motivo.PiqueteOcupado));
            Assert.That(patio.CorteDe(loco).Ocupacion().Single().desde, Is.EqualTo(Piquete - patio.Red.Tramos["e1"].LongitudM).Within(1e-6));
        }

        [Test]
        public void Las_medidas_de_la_playa_salen_de_las_piezas_de_via()
        {
            double Linea(string pieza, string linea) => (double)Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(Path.Combine(Datos.Carpeta, "escenario", pieza + ".json")))["lineas"].First(l => (string)l["id"] == linea)["largo_m"];
            double Largo(string t) => patio.Red.Tramos[t].LongitudM;
            double directa = Linea("desvio_hormigon_d", "directa"), desviada = Linea("desvio_hormigon_d", "desviada"), curva = Linea("curva_hormigon_r190_d", "via");
            // Lo que queda entre piezas se llena con módulos rectos de 6 m, que se pueden estirar hasta un 7 %.
            void Cierra(string t, double piezas) { double r = Largo(t) - piezas, n = Math.Max(1, Math.Round(r / 6)); Assert.That(r / n, Is.InRange(5.58, 6.42), $"{t}: sobran {r:0.00} m"); }
            Cierra("e1", desviada); Cierra("e2", directa); Cierra("e3", directa); Cierra("cabecera", directa);
            Cierra("v1", 2 * directa); Cierra("v3", desviada); Cierra("v4", desviada);
            Cierra("v2", 2 * desviada + 9.85 + curva); Cierra("v5", directa + 9.98 + curva); Cierra("apartadero", desviada + 9.85 + curva);
        }

        [Test]
        public void Engancha_empuja_y_suelta()
        {
            patio.Colocar(new[] { Datos.Vagon("a"), Datos.Vagon("b") }, "v1", 100);
            patio.Desplazar(350);
            var c = patio.CorteDe(loco);
            Assert.That(Datos.Mirando(c, "v1"), Is.EqualTo("L a b"));
            Assert.That(patio.Desenganchar(loco, c.Vehiculos[1]), Is.True);
            patio.Desplazar(-50);
            Assert.That(patio.Cortes.Select(x => x.Vehiculos.Count), Is.EquivalentTo(new[] { 1, 2 }));
            patio.Desplazar(50.01);                                 // hasta tocar y un centímetro más
            Assert.That(patio.Cortes.Count, Is.EqualTo(1));
            Assert.That(patio.Desenganchar(patio.CorteDe(loco).Vehiculos[0], patio.CorteDe(loco).Vehiculos[2]), Is.False);
        }

        [Test]
        public void Engancha_un_corte_repartido_entre_dos_tramos_y_visto_del_reves()
        {
            // Se arma un corte entre v5 y e3, con el camino hacia el mango, y se le llega desde el mango.
            var otra = Datos.Loco("M");
            patio.Colocar(new[] { Datos.Vagon("a"), Datos.Vagon("b"), otra }, "v5", 40);
            patio.Conducir(otra); patio.Desplazar(-60);
            Assert.That(patio.CorteDe(otra).Camino.Count, Is.EqualTo(2));
            patio.Conducir(loco); patio.PonerAguja("d1", true); patio.Desplazar(1000);
            Assert.That(Datos.Mirando(patio.CorteDe(loco), "v5"), Is.EqualTo("L a b M"));
        }

        [Test]
        public void La_electrica_no_pasa_de_donde_acaba_el_hilo()
        {
            var e = Datos.Loco("E", "renfe_269", false);
            var ev = new List<Evento>();
            patio.Colocar(new[] { Datos.Vagon("a"), e }, "v1", 100); patio.Conducir(e);
            patio.Desplazar(-300, ev);
            Assert.That(ev.Single().Motivo, Is.EqualTo(Motivo.SinCatenaria));
            var o = patio.CorteDe(e).Ocupacion().ToList();
            Assert.That(o.Single(x => x.tramo.Id == "mango").desde, Is.EqualTo(260 - 18).Within(1e-6), "el vagón pasa y la locomotora no");
        }

        [Test]
        public void Un_enganche_rapido_cuenta_como_golpe()
        {
            foreach (var (regulador, tipo) in new[] { (1.0, TipoEvento.EngancheBrusco), (0.03, TipoEvento.Enganche) })
            {
                Preparar(); patio.PonerAguja("d1", true); patio.Colocar(new[] { Datos.Vagon("a") }, "v5", 100); patio.Regulador = regulador;
                var e = new List<Evento>();
                for (int i = 0; i < 6000 && !e.Any(x => x.Motivo == Motivo.Vehiculos); i++) { if (regulador < 1) patio.Regulador = patio.VelocidadKmh > 4 ? 0 : patio.VelocidadKmh < 3 ? regulador : patio.Regulador; e.AddRange(patio.Avanzar(0.1)); }
                Assert.That(e.Last().Tipo, Is.EqualTo(tipo), e.Last().ToString());
            }
        }

        [Test]
        public void Acelera_frena_y_respeta_el_limite()
        {
            patio.Regulador = 1; patio.Avanzar(15);
            Assert.That(patio.VelocidadKmh, Is.EqualTo(30).Within(0.01));
            patio.Regulador = 0; patio.Freno = 1; patio.Avanzar(20);
            Assert.That(patio.VelocidadMs, Is.Zero);
        }

        [Test]
        public void El_resultado_no_depende_de_los_fotogramas()
        {
            double Final(double dt) { Preparar(); patio.Regulador = 0.5; for (int i = 0; i < Math.Round(10 / dt); i++) patio.Avanzar(dt); return patio.CorteDe(loco).Ocupacion().Last().hasta; }
            Assert.That(Final(0.05), Is.EqualTo(Final(0.1)).Within(1e-6));
        }

        [Test]
        public void Rechaza_un_patio_mal_unido()
        {
            var d = Json.Leer<DefinicionPatio>(File.ReadAllText(Path.Combine(Datos.Carpeta, "patios", "patio_1.json")));
            d.Nodos.RemoveAt(0);
            Assert.That(() => new Red(d), Throws.TypeOf<FormatException>());
        }
    }

    public class PruebasPedido
    {
        static Pedido Ejemplo(OrdenPedido orden) => new Pedido
        {
            Orden = orden, Locomotora = "E",
            Lineas = { new LineaPedido { Mercancia = "carbon", Cantidad = 2 }, new LineaPedido { Mercancia = "vehiculos_militares", Subtipo = "carro_combate", Cantidad = 1 } },
        };
        static readonly Vehiculo E = Datos.Loco("E", "renfe_269", false), C1 = Datos.Vagon("c1"), C2 = Datos.Vagon("c2"), T = Datos.Vagon("t", "vehiculos_militares", "renfe_pmm", "carro_combate"), J = Datos.Vagon("j", "vehiculos_militares", "renfe_pmm", "vehiculo_ligero");
        static List<string> Revisar(OrdenPedido o, params Vehiculo[] tren) => Ejemplo(o).Revisar(tren, Datos.Catalogo);

        [Test]
        public void Acepta_el_tren_bien_formado()
        {
            Assert.That(Revisar(OrdenPedido.Libre, E, C1, T, C2), Is.Empty);
            Assert.That(Revisar(OrdenPedido.PorGrupos, E, T, C1, C2), Is.Empty);
            Assert.That(Revisar(OrdenPedido.Exacto, E, C1, C2, T), Is.Empty);
        }

        [Test]
        public void Dice_lo_que_falla()
        {
            Assert.That(Revisar(OrdenPedido.PorGrupos, E, C1, T, C2).Single(), Does.Contain("seguidos"));
            Assert.That(Revisar(OrdenPedido.Exacto, E, T, C1, C2).Single(), Does.Contain("orden"));
            Assert.That(Revisar(OrdenPedido.Libre, E, C1, C2).Single(), Is.EqualTo("Falta 1 de carros de combate"));
            Assert.That(Revisar(OrdenPedido.Libre, E, C1, C2, J), Has.Count.EqualTo(2));
            Assert.That(Revisar(OrdenPedido.Libre, C1, C2, T).Single(), Does.Contain("locomotora de línea"));
            Assert.That(Revisar(OrdenPedido.Libre, C1, C2, T, E).Single(), Does.Contain("delante"));
            Assert.That(Revisar(OrdenPedido.Libre, E, C1, C2, T, Datos.Loco("L")).Single(), Does.Contain("maniobras"));
        }
    }
}
