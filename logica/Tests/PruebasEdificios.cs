using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    public class PruebasEdificios
    {
        static Trazado Bien(Trazado.Cambio c) { Assert.That(c.Error, Is.Null); return c.Resultado; }
        static Partida Nueva(int playa = 2) => Partida.Nueva(Datos.Catalogo, Datos.Trazado(playa), 1);
        static Vehiculo Vacio(string id, string ficha) => Vehiculo.SinCarga(id, Datos.Catalogo.Vagones[ficha]);
        static List<Evento> Esperar(Partida p, double s) { var e = new List<Evento>(); for (double t = 0; t < s; t += 0.5) e.AddRange(p.Avanzar(0.5)); return e; }
        // Metros desde el principio de la vía 6 hasta el silo y hasta el cargadero de carbón.
        static double Punto(Partida p, int x) => p.Patio.Red.Tramos["v6"].LongitudM - (50 - x) * Trazado.CeldaM;

        [Test]
        public void Los_cargaderos_cargan_lo_mismo_que_dice_la_ficha_de_su_modelo()
        {
            foreach (var c in Datos.Catalogo.Construcciones.Values)
            {
                string f = Path.Combine(Datos.Carpeta, "escenario", c.Id + ".json"); if (!File.Exists(f)) { Assert.That(c.Carga, Is.Null, c.Id); continue; }
                var j = Newtonsoft.Json.Linq.JObject.Parse(File.ReadAllText(f)); bool carga = (string)j["tipo"] == "cargadero";
                Assert.That(c.Carga != null, Is.EqualTo(carga), c.Id); if (!carga) continue;
                Assert.That(c.Carga.Mercancias, Is.EquivalentTo(j["mercancias"].Select(m => (string)m)), c.Id); Assert.That(c.Carga.Segundos, Is.GreaterThan(0));
            }
            var todas = Datos.Catalogo.Construcciones.Values.Where(c => c.Carga != null).SelectMany(c => c.Carga.Mercancias).ToHashSet();
            Assert.That(todas, Is.EquivalentTo(Datos.Catalogo.Mercancias.Keys), "toda mercancía se puede cargar en algún sitio");
        }

        [Test]
        public void Lo_que_se_puede_cargar_se_pone_al_dia_al_construir_y_al_derribar()
        {
            var p = Nueva();
            var conCarbon = p.Trazado;
            var tolva = Datos.Catalogo.Vagones["renfe_tt4"];
            bool SeCarga() => p.SePodraCargar(tolva).Any(q => q.mercancia == "carbon");
            Assert.That(p.Cargaderos.Count, Is.EqualTo(2));
            Assert.That(SeCarga());

            var obra = conCarbon.QuitarObjeto(conCarbon.Objetos.Single(o => o.Tipo == "cargadero_carbon"));
            Assert.That(obra.Error, Is.Null);
            Assert.That(p.Construir(obra.Resultado), Is.Null);
            Assert.That(p.Cargaderos.Count, Is.EqualTo(1));
            Assert.That(SeCarga(), Is.False);

            Assert.That(p.Construir(conCarbon), Is.Null);
            Assert.That(p.Cargaderos.Count, Is.EqualTo(2));
            Assert.That(SeCarga());
        }

        [Test]
        public void Un_vagon_vacio_se_carga_debajo_del_silo()
        {
            var p = Nueva(); Assert.That(p.Cargaderos.Count(), Is.EqualTo(2)); var v = Vacio("x", "renfe_tt5"); double tara = v.MasaT;
            p.Patio.Colocar(new[] { v }, "v6", Punto(p, 32) - v.LongitudM / 2);
            Assert.That(p.Ofertas().Select(o => o.Mercancia), Is.EquivalentTo(new[] { "grano", "abono" }));
            Assert.That(p.Cargar(v, "carbon"), Is.Not.Null); Assert.That(p.Cargar(v, "grano"), Is.Null); Assert.That(p.Ofertas(), Is.Empty);
            Assert.That(Esperar(p, 20), Is.Empty); Assert.That(v.Vacio);
            Assert.That(Esperar(p, 11).Single().Tipo, Is.EqualTo(TipoEvento.CargaTerminada)); Assert.That((v.Mercancia, v.MasaT > tara + 20), Is.EqualTo(("grano", true)));
            // Y si no era eso, se vacía.
            Assert.That(p.Ofertas().Single().Mercancia, Is.Null); Assert.That(p.Cargar(v, null), Is.Null); Esperar(p, 31); Assert.That(v.Vacio && v.MasaT == tara);
        }

        [Test]
        public void Lejos_del_silo_o_con_otro_vagon_no_se_carga()
        {
            var p = Nueva(); var v = Vacio("x", "renfe_tt5"); p.Patio.Colocar(new[] { v }, "v6", Punto(p, 32) + 1); Assert.That(p.Ofertas(), Is.Empty); Assert.That(p.Cargar(v, "grano"), Is.Not.Null);
            p = Nueva(); p.Patio.Colocar(new[] { Vacio("x", "renfe_mmc3") }, "v6", Punto(p, 32) - 5); Assert.That(p.Ofertas(), Is.Empty);
        }

        [Test]
        public void Si_el_vagon_se_mueve_la_carga_se_interrumpe()
        {
            var p = Nueva(); var v = Vacio("x", "renfe_tt4"); var l = Datos.Loco("L"); p.Patio.Colocar(new[] { l, v }, "v6", Punto(p, 42) - l.LongitudM - v.LongitudM / 2);
            p.Patio.Conducir(l); Assert.That(p.Cargar(v, "carbon"), Is.Null); Esperar(p, 5); p.Patio.Desplazar(-3);
            Assert.That(Esperar(p, 1).Single().Tipo, Is.EqualTo(TipoEvento.CargaInterrumpida)); Assert.That(v.Vacio); Assert.That(p.Faenas, Is.Empty);
        }

        [Test]
        public void Una_rampa_llena_varios_vagones_empezando_por_el_del_fondo()
        {
            var p = Nueva(); Assert.That(p.Construir(Bien(p.Trazado.PonerObjeto("rampa_testera", 27, 3, false))), Is.Null);
            var vs = new[] { Vacio("a", "renfe_mm1"), Vacio("b", "renfe_mm1"), Vacio("c", "renfe_mm1") }; double largo = p.Patio.Red.Tramos["v4"].LongitudM;
            p.Patio.Colocar(vs, "v4", largo - vs.Sum(v => v.LongitudM) - 1);
            foreach (var v in vs) { Assert.That(p.Ofertas().Where(o => o.Mercancia != null).Select(o => o.Vagon).Distinct().Single(), Is.EqualTo(v)); Assert.That(p.Cargar(v, "vehiculos_militares", "vehiculo_ligero"), Is.Null); Esperar(p, 50); Assert.That(v.Subtipo, Is.EqualTo("vehiculo_ligero")); }
            var vaciar = p.Ofertas().Single(); Assert.That((vaciar.Vagon, vaciar.Mercancia), Is.EqualTo((vs[2], (string)null)));
        }

        [Test]
        public void La_ayuda_dice_cuanto_falta_para_dejar_el_vagon_en_su_sitio()
        {
            // Solo si hace falta para el pedido.
            var p = Nueva(); var l = Datos.Loco("L"); var v = Vacio("x", "renfe_tt4"); p.Patio.Colocar(new[] { l, v }, "v6", 20); p.Patio.Conducir(l); p.Patio.CambiarSentido(p.Patio.CorteDe(l).Vehiculos[0] == l && !l.Girado ? 1 : -1);
            p.Pedido.Lineas.Clear(); Assert.That(p.HastaElSitio(1000), Is.Null);
            p.Pedido.Lineas.Add(new LineaPedido { Mercancia = "carbon", Cantidad = 1 }); double d = p.HastaElSitio(1000).Value;
            Assert.That(p.HastaElSitio(d - 1), Is.Null); p.Patio.Desplazar(d); Assert.That(p.Ofertas().Any(o => o.Mercancia == "carbon")); Assert.That(p.HastaElSitio(1000), Is.Null, "ya está puesto");
            Assert.That(20 + l.LongitudM + v.LongitudM / 2 + d, Is.EqualTo(Punto(p, 42)).Within(1e-6));
        }

        [Test]
        public void Los_vacios_solo_llegan_si_hay_donde_cargarlos()
        {
            int con = 0;
            for (ulong s = 1; s <= 60; s++)
                foreach (int playa in new[] { 1, 2 })
                {
                    Assert.That(Partida.Nueva(Datos.Catalogo, Datos.Trazado(playa), s).Esperan.SelectMany(t => t.Vehiculos).Any(v => v.Vacio), Is.False, "el primer pedido es sin vacíos");
                    var p = Partida.Nueva(Datos.Catalogo, Datos.Trazado(playa), s, pedidosCumplidos: 6); var vacios = p.Esperan.SelectMany(t => t.Vehiculos).Where(v => v.Vacio).ToList();
                    if (playa == 1) Assert.That(vacios, Is.Empty); else { Assert.That(vacios.All(v => p.SePuedeCargar(v.Vagon).Any())); if (vacios.Count > 0) con++; }
                }
            Assert.That(con, Is.GreaterThan(30));
        }

        [Test]
        public void Un_vagon_vacio_en_el_tren_no_vale()
        {
            var pedido = new Pedido { Lineas = { new LineaPedido { Mercancia = "carbon", Cantidad = 1 } } };
            var faltas = pedido.Revisar(new[] { Datos.Loco("L", "renfe_253", false), Datos.Vagon("a"), Vacio("b", "renfe_tt4") }, Datos.Catalogo); Assert.That(faltas.Single(), Is.EqualTo("Hay un vagón vacío"));
        }

        [Test]
        public void Un_edificio_en_uso_no_se_quita_y_la_carga_se_guarda()
        {
            var p = Nueva(); var v = Vacio("x", "renfe_tt4"); p.Patio.Colocar(new[] { v }, "v6", Punto(p, 42) - v.LongitudM / 2); p.Cargar(v, "carbon"); Esperar(p, 10);
            Assert.That(p.Construir(p.Trazado.QuitarObjeto(p.Faenas[0].Edificio).Resultado), Does.Contain("cargando"));
            Assert.That(p.Construir(Bien(p.Trazado.Tender(30, 0, 40, -1, false))), Is.Null, "otra obra sí se puede");
            string g = p.Guardar(); var q = Partida.Cargar(Datos.Catalogo, g); Assert.That(q.Guardar(), Is.EqualTo(g));
            Assert.That(Esperar(q, 14), Is.Empty); Assert.That(Esperar(q, 2).Single().Tipo, Is.EqualTo(TipoEvento.CargaTerminada));
        }

        // ---- puente giratorio y cochera, al final de las vías

        static Partida ConPuente(out Trazado.Objeto o)
        {
            var p = Nueva(1); var t = Bien(p.Trazado.PonerObjeto("puente_giratorio", 28, 4, false)); t = Bien(t.Tender(29, 4, 40, 4, false)); Assert.That(p.Construir(t), Is.Null); o = p.Trazado.Objetos.Last(); return p;
        }

        [Test]
        public void El_puente_giratorio_une_las_dos_vias_y_da_media_vuelta()
        {
            var p = ConPuente(out var o); string id = "puente28_4"; Assert.That(p.Patio.Red.Tramos[id].LongitudM, Is.EqualTo(27).Within(1e-9));
            var l = Datos.Loco("L"); p.Patio.Colocar(new[] { l }, "v5", 100); p.Patio.Conducir(l); Assert.That(p.Girar(), Does.Contain("encima"));
            Assert.That(p.HastaElSitio(1000), Is.Not.Null); p.Patio.Desplazar(p.HastaElSitio(1000).Value); Assert.That(p.PuenteDelTren(), Is.EqualTo(o));
            var antes = p.Posturas(p.Patio.CorteDe(l)).Single().cuerpos[0].Postura; Assert.That(p.Girar(), Is.Null); Assert.That(p.Construir(p.Trazado.Tender(30, 8, 40, 8, false).Resultado), Does.Contain("girar"));
            double x = p.Patio.CorteDe(l).InicioM; p.Patio.Regulador = 1; Esperar(p, 10); Assert.That(p.Patio.VelocidadMs, Is.Zero, "mientras gira no se mueve nada");
            var medio = p.Posturas(p.Patio.CorteDe(l)).Single().cuerpos[0].Postura; Assert.That(Math.Abs(Postura.Normal(medio.Rumbo - antes.Rumbo)), Is.EqualTo(90).Within(0.01)); p.Patio.Regulador = 0;
            Assert.That(Esperar(p, 10.5).Single().Tipo, Is.EqualTo(TipoEvento.GiroTerminado));
            var fin = p.Posturas(p.Patio.CorteDe(l)).Single().cuerpos[0].Postura; Assert.That(Math.Abs(Postura.Normal(fin.Rumbo - antes.Rumbo)), Is.EqualTo(180).Within(0.01)); Assert.That(fin.X, Is.EqualTo(antes.X).Within(0.01));
            // Con el extremo 1 mirando al otro lado, avanzar es volver.
            p.Patio.Desplazar(60); Assert.That(p.Patio.CorteDe(l).Camino.Single().Tramo.Id, Is.EqualTo("v5"));
            p.Patio.Desplazar(-120); Assert.That(p.Patio.CorteDe(l).Camino.Single().Tramo.Id, Is.Not.EqualTo("v5").And.Not.EqualTo(id), "por el puente se cruza");
        }

        [Test]
        public void El_puente_con_algo_encima_no_se_quita_y_se_guarda()
        {
            var p = ConPuente(out var o); var l = Datos.Loco("L"); p.Patio.Colocar(new[] { l }, "v5", 100); p.Patio.Conducir(l); p.Patio.Desplazar(p.HastaElSitio(1000).Value - 12);     // a caballo entre la vía y el puente
            Assert.That(p.Patio.CorteDe(l).Camino.Count, Is.EqualTo(2)); Assert.That(p.Construir(p.Trazado.QuitarObjeto(o).Resultado), Does.Contain("encima"));
            var antes = p.Posturas(p.Patio.CorteDe(l)).Single().cuerpos[0].Postura; Assert.That(p.Construir(Bien(p.Trazado.Tender(30, 8, 40, 8, false))), Is.Null);
            Assert.That(p.Posturas(p.Patio.CorteDe(l)).Single().cuerpos[0].Postura.X, Is.EqualTo(antes.X).Within(1e-6)); string g = p.Guardar(); Assert.That(Partida.Cargar(Datos.Catalogo, g).Guardar(), Is.EqualTo(g));
            p.Patio.Desplazar(-30); Assert.That(p.Construir(p.Trazado.QuitarObjeto(o).Resultado), Is.Null); Assert.That(p.Patio.Red.Tramos.ContainsKey("puente28_4"), Is.False);
        }

        [Test]
        public void El_puente_no_cambia_lo_que_se_dibuja_de_la_via()
        {
            var p = ConPuente(out _); Assert.That(p.Trazado.Piezas.Any(z => z.Fila == 4 && (z.X == 27 || z.X == 28)), Is.False);
            Assert.That(Montaje.Via(p.Trazado).Where(m => m.Modelo.Contains("/Via_") && Math.Abs(m.Postura.Z + 4 * Trazado.SeparacionM) < 0.1).All(m => Math.Abs(m.Postura.X - 28 * Trazado.CeldaM) > 13));
        }

        [TestCase(false)]
        [TestCase(true)]
        public void En_la_cochera_se_guarda_y_se_saca_una_locomotora(bool girada)
        {
            // Dos vías, 7 y 8, que acaban dentro: a la derecha o, si está girada, a la izquierda.
            var p = Nueva(1); var t = p.Trazado; int puerta = girada ? 20 : 40, fondo = girada ? 18 : 42;
            foreach (int f in new[] { 7, 8 }) t = Bien(girada ? t.Tender(fondo, f, 40, f, false) : t.Tender(20, f, fondo, f, false)); t = Bien(t.PonerObjeto("cochera", puerta, girada ? 8 : 7, girada));
            Assert.That(t.Objetos.Last().Girado, Is.EqualTo(girada)); Assert.That(p.Construir(t), Is.Null); var o = t.Objetos.Last(); string via = p.Patio.Red.Definicion.Tramos.First(x => x.Piezas[0].Fila == 7).Id;
            var l = Datos.Loco("L", "renfe_242f", false); p.Patio.Colocar(new[] { l }, via, 100); p.Patio.Conducir(l); Assert.That(p.GuardarLocomotora(), Does.Contain("entera"));
            p.Patio.Desplazar(girada ? -1000 : 1000); Assert.That(p.CocheraDelTren(), Is.EqualTo(o)); Assert.That(p.GuardarLocomotora(), Is.Null);
            Assert.That(p.Patio.Vehiculos, Has.No.Member(l)); Assert.That(p.Guardadas, Is.EqualTo(new[] { l })); Assert.That(p.Patio.Conducida, Is.EqualTo(p.Maniobras));
            Assert.That(p.Construir(p.Trazado.QuitarObjeto(o).Resultado), Does.Contain("guardadas")); string g = p.Guardar(); var q = Partida.Cargar(Datos.Catalogo, g); Assert.That(q.Guardar(), Is.EqualTo(g));
            var m = q.Guardadas.Single(); Assert.That(q.SacarLocomotora(m), Is.Null); Assert.That(q.CocheraDelTren(), Is.Not.Null); Assert.That(q.Guardadas, Is.Empty); q.Patio.Desplazar(60); Assert.That(q.CocheraDelTren(), Is.Null, "el extremo 1 mira a la puerta");
        }

        [Test]
        public void La_de_maniobras_no_se_guarda()
        {
            var p = Nueva(1); var t = Bien(Bien(p.Trazado.Tender(20, 7, 42, 7, false)).PonerObjeto("cochera", 40, 7, false)); p.Construir(t);
            var l = Datos.Loco("L"); p.Patio.Colocar(new[] { l }, p.Patio.Red.Definicion.Tramos.First(x => x.Piezas[0].Fila == 7).Id, 280); p.Patio.Conducir(l); Assert.That(p.GuardarLocomotora(), Does.Contain("maniobras"));
        }
    }
}
