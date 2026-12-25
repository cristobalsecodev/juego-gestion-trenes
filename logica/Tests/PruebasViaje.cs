using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>Vías con nombre, trenes que van solos y más terreno.</summary>
    public class PruebasViaje
    {
        static readonly TipoEvento[] Malos = { TipoEvento.EngancheBrusco, TipoEvento.ChoqueTopera, TipoEvento.CargaInterrumpida };
        static Partida Nueva(ulong semilla = 1) => Partida.Nueva(Datos.Catalogo, Datos.Trazado(2), semilla);
        static Trazado Bien(Trazado.Cambio c) { Assert.That(c.Error, Is.Null); return c.Resultado; }
        static Corte Poner(Partida p, string via, double desde, params Vehiculo[] v) => p.Patio.Colocar(v, via, desde);
        static string[] Donde(Partida p, Vehiculo v) => p.Patio.CorteDe(v).Ocupacion().Select(o => o.tramo.Id).ToArray();

        // Deja que el tren llegue. Devuelve lo que ha pasado por el camino.
        static List<Evento> Ir(Partida p, Conductor c, double maximo = 1800)
        {
            var e = new List<Evento>(); c.VelocidadKmh = 30;
            for (double t = 0; p.Patio.Viajes.Any(); t += 0.05) { Assert.That(t, Is.LessThan(maximo), "no llega nunca"); c.Mandar(p); e.AddRange(p.Avanzar(0.05)); }
            Assert.That(p.Patio.VelocidadMs, Is.Zero); return e;
        }
        static List<Evento> Mandar(Partida p, Vehiculo l, string via, AlLlegar luego = AlLlegar.Parar)
        {
            var c = new Conductor { VelocidadKmh = 30 }; Assert.That(c.Enviar(p, l, via, luego), Is.Null); var e = Ir(p, c); Assert.That(c.AvisoMal, Is.False, c.Aviso); return e;
        }

        // ---- trenes que van solos

        [Test]
        public void La_de_maniobras_llega_sola_a_todas_las_vias_y_no_se_choca()
        {
            foreach (string via in new[] { "v1", "v2", "v3", "v4", "v5", "v6", "cabecera", "apartadero", "linea" })
            {
                var p = Nueva(); var e = Mandar(p, p.Maniobras, via);
                Assert.That(Donde(p, p.Maniobras), Is.EqualTo(new[] { via })); Assert.That(e, Is.Empty, via);
                Mandar(p, p.Maniobras, "mango"); Assert.That(Donde(p, p.Maniobras), Is.EqualTo(new[] { "mango" }), "y vuelve de " + via);
            }
        }

        [Test]
        public void De_una_via_a_la_de_al_lado_va_y_vuelve_por_el_mango()
        {
            var p = Nueva(); var l = Datos.Loco("L"); var v = new[] { l, Datos.Vagon("a"), Datos.Vagon("b"), Datos.Vagon("c") }; Poner(p, "v2", 60, v); Poner(p, "cabecera", 5, Datos.Vagon("tapon"));
            // Por la derecha no hay paso, y el mango lo tapa la otra, así que primero hay que quitarla de en medio.
            var c = new Conductor { VelocidadKmh = 30 }; Assert.That(c.Enviar(p, l, "v1", AlLlegar.Parar), Does.Contain("no tiene sitio"));
            Mandar(p, p.Maniobras, "v3"); Mandar(p, l, "v1");
            Assert.That(Donde(p, l), Is.EqualTo(new[] { "v1" })); Assert.That(p.Patio.CorteDe(l).Vehiculos.Count, Is.EqualTo(4));
        }

        [Test]
        public void Se_para_antes_de_los_vagones_o_los_engancha_despacio_segun_se_le_pida()
        {
            var p = Nueva(); var a = Datos.Vagon("a"); Poner(p, "v4", 100, a);
            Assert.That(Mandar(p, p.Maniobras, "v4"), Is.Empty); var o = p.Patio.CorteDe(p.Maniobras).Ocupacion().Single(); Assert.That(o.hasta, Is.InRange(98.4, 99.1));
            Assert.That(Mandar(p, p.Maniobras, "v4", AlLlegar.Enganchar).Single().Tipo, Is.EqualTo(TipoEvento.Enganche)); Assert.That(p.Patio.CorteDe(a).Vehiculos, Has.Member(p.Maniobras));
            // Y los lleva a otra vía, los suelta y se queda sola.
            Mandar(p, p.Maniobras, "v5", AlLlegar.Soltar); Assert.That(Donde(p, a), Is.EqualTo(new[] { "v5" })); Assert.That(p.Patio.CorteDe(a).Vehiculos.Count, Is.EqualTo(1));
        }

        [Test]
        public void Si_no_puede_llegar_lo_dice_antes_de_moverse()
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; var m = p.Maniobras; string Error(Vehiculo l, string via, AlLlegar luego = AlLlegar.Parar) { string e = c.Enviar(p, l, via, luego); Assert.That(c.Viaje, Is.Null); return e; }
            Assert.That(Error(m, "mango"), Does.Contain("Ya está")); Assert.That(Error(m, "v9"), Does.Contain("no existe")); Assert.That(Error(m, "v3", AlLlegar.Enganchar), Does.Contain("nada que enganchar"));
            var electrica = Datos.Loco("E", "renfe_269", false); Poner(p, "linea", 100, electrica); Assert.That(Error(electrica, "v4"), Does.Contain("catenaria"));
            Poner(p, "cabecera", 5, Datos.Vagon("a")); Poner(p, "v2", 5, Datos.Vagon("b")); Assert.That(Error(electrica, "mango"), Does.Contain("en medio"));
        }

        [Test]
        public void Con_un_vagon_vacio_se_para_debajo_del_silo()
        {
            for (ulong s = 1; s < 200; s++)
            {
                var p = Partida.Nueva(Datos.Catalogo, Datos.Trazado(2), s); if (!p.Pedido.Lineas.Any(x => x.Mercancia == "grano")) continue;
                var v = Vehiculo.SinCarga("x", Datos.Catalogo.Vagones["renfe_tt5"]); var l = Datos.Loco("L"); Poner(p, "v3", 60, l, v); Mandar(p, p.Maniobras, "v1");
                Mandar(p, l, "v6"); Assert.That(p.Ofertas().Any(o => o.Vagon == v && o.Mercancia == "grano")); return;
            }
            Assert.Fail("ningún pedido de grano");
        }

        [Test]
        public void Se_puede_cancelar_y_luego_conducir()
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; Assert.That(c.Enviar(p, p.Maniobras, "v5", AlLlegar.Parar), Is.Null);
            for (int i = 0; i < 200; i++) { c.Mandar(p); p.Avanzar(0.05); } Assert.That(p.Patio.VelocidadKmh, Is.GreaterThan(5)); Assert.That(c.Viaje.Hacia, Is.Not.Zero);
            c.Cancelar(); for (int i = 0; i < 400; i++) { c.Mandar(p); p.Avanzar(0.05); } Assert.That((p.Patio.VelocidadMs, c.Viaje), Is.EqualTo((0.0, (Viaje)null)));
        }

        /// <summary>Con vagones y locomotoras repartidos al azar, se mandan trenes a vías al azar: o lo rechaza, o llega bien.</summary>
        [Test]
        public void Al_azar_llega_o_dice_que_no([Range(0, 7)] int parte)
        {
            var fichas = new[] { "renfe_310", "renfe_269", "renfe_333", "renfe_252" }; int van = 0, no = 0;
            for (int s = 0; s < 25; s++)
            {
                var r = new Random(1000 * parte + s); var p = Nueva((ulong)s + 1); int n = 0;
                foreach (var t in p.Patio.Red.Definicion.Tramos.Where(t => t.Nombre != null && t.Id != "mango").ToList())
                {
                    if (r.Next(3) == 0) continue; var v = new List<Vehiculo>(); if (r.Next(2) == 0) v.Add(Datos.Loco("L" + n++, fichas[r.Next(4)], false)); for (int k = r.Next(1, 7); k > 0; k--) v.Insert(r.Next(v.Count + 1), Datos.Vagon("w" + n++));
                    double hueco = t.LongitudM - v.Sum(x => x.LongitudM); if (hueco > 0) Poner(p, t.Id, r.NextDouble() * hueco, v.ToArray());
                }
                for (int k = 0; k < 14; k++)
                {
                    var locos = p.Patio.Vehiculos.Where(v => v.EsLocomotora).OrderBy(v => v.Id, StringComparer.Ordinal).ToList(); var l = locos[r.Next(locos.Count)]; var vias = p.Patio.Red.Definicion.Tramos.Where(t => t.Nombre != null).ToList(); var via = vias[r.Next(vias.Count)]; var luego = (AlLlegar)r.Next(3);
                    var mios = p.Patio.CorteDe(l).Vehiculos.ToList(); string foto() => string.Join("|", p.Patio.Cortes.Where(c => !c.Vehiculos.Contains(l)).Select(c => c.ToString()).OrderBy(x => x)); string antes = foto(), caso = $"semilla {parte}/{s}, orden {k}: {l.Id} a {via.Id} y {luego}. {p.Patio.CorteDe(l)}. Los demás: {antes}";
                    var cond = new Conductor(); string error = cond.Enviar(p, l, via.Id, luego); if (error != null) { no++; Assert.That(foto(), Is.EqualTo(antes)); continue; }
                    var e = Ir(p, cond); van++;
                    Assert.That(e.Where(x => Malos.Contains(x.Tipo)), Is.Empty, caso); Assert.That(e.Count(x => x.Tipo == TipoEvento.Enganche), Is.EqualTo(luego == AlLlegar.Enganchar && !cond.AvisoMal ? 1 : 0), caso + " " + cond.Aviso);
                    if (luego == AlLlegar.Parar) Assert.That(foto(), Is.EqualTo(antes), caso);
                    if (cond.AvisoMal) Assert.That(cond.Aviso, Does.Contain("no hay sitio").Or.Contain("pesa demasiado"), caso); else Assert.That(mios.Any(v => Donde(p, v).Contains(via.Id)), caso + " " + cond.Aviso);
                }
            }
            TestContext.WriteLine($"{van} van, {no} no"); Assert.That(van, Is.GreaterThan(60));
        }

        [Test]
        public void Llega_a_un_silo_puesto_lejos_de_la_playa()
        {
            var p = Nueva(); var t = Bien(p.Trazado.Tender(20, 6, 50, 16, false)); t = Bien(t.Tender(0, 16, 60, 16, false)); t = Bien(t.PonerObjeto("silo_grano", 20, 16, false));
            t = Bien(t.Renombrar(new Pieza(20, 16, 0), "Silo lejano")); Assert.That(p.Construir(t), Is.Null);
            string via = p.Patio.Red.Definicion.Tramos.Single(v => v.Nombre == "Silo lejano").Id; Assert.That(Mandar(p, p.Maniobras, via), Is.Empty);
            Assert.That(Donde(p, p.Maniobras), Is.EqualTo(new[] { via })); Mandar(p, p.Maniobras, "v3"); Assert.That(Donde(p, p.Maniobras), Is.EqualTo(new[] { "v3" }));
        }

        // ---- nombres

        [Test]
        public void El_nombre_se_queda_con_la_via_aunque_se_construya_y_se_guarde()
        {
            var p = Nueva(); Assert.That(p.Construir(Bien(p.Trazado.Renombrar(new Pieza(14, 2, 0), "  Vagones   de carbón "))), Is.Null);
            Assert.That(p.Patio.Red.Tramos["v3"].Nombre, Is.EqualTo("Vagones de carbón"));
            Assert.That(p.Construir(Bien(p.Trazado.Tender(-20, -4, 10, -4, false))), Is.Null); p = Partida.Cargar(Datos.Catalogo, p.Guardar());
            Assert.That(p.Patio.Red.Tramos["v3"].Nombre, Is.EqualTo("Vagones de carbón"));
            Mandar(p, p.Maniobras, "v3");
        }

        [Test]
        public void Un_trozo_corto_no_tiene_numero_pero_se_le_puede_poner_nombre()
        {
            var t = Bien(Datos.Trazado(2).Tender(0, -10, 3, -10, false)); Assert.That(t.Compilar().Tramos.Single(v => v.Piezas.Contains(new Pieza(1, -10, 0))).Nombre, Is.Null);
            t = Bien(t.Renombrar(new Pieza(1, -10, 0), "Rincón")); Assert.That(t.Compilar().Tramos.Single(v => v.Nombre == "Rincón").Piezas.Count, Is.EqualTo(3));
        }

        [TestCase(14, 2, "", "Escribe")] [TestCase(14, 2, "vía 1", "Ya hay otra")] [TestCase(50, 0, "Fuera", "general")] [TestCase(14, -20, "Nada", "no hay vía")] [TestCase(14, 2, "Un nombre larguísimo de verdad", "letras")]
        public void Nombres_que_no_valen(int x, int fila, string nombre, string motivo) => Assert.That(Datos.Trazado(2).Renombrar(new Pieza(x, fila, 0), nombre).Error, Does.Contain(motivo));

        [Test]
        public void Una_via_nueva_no_repite_un_nombre_puesto_a_mano()
        {
            var t = Bien(Datos.Trazado(2).Renombrar(new Pieza(14, 2, 0), "Vía 7")); t = Bien(t.Tender(-20, -6, 10, -6, false));
            var n = t.Compilar().Tramos.Where(v => v.Nombre != null).Select(v => v.Nombre).ToList(); Assert.That(n, Is.Unique); Assert.That(n, Has.Count.EqualTo(11));
        }

        // ---- terreno

        [Test]
        public void Una_partida_de_antes_gana_terreno_sin_perder_nada()
        {
            var p = Partida.Nueva(Datos.Catalogo, Datos.Trazado(1), 3); string antes = string.Join("|", p.Patio.Cortes);
            Assert.That(p.Trazado.PonerObjeto("nave_mercancias", 20, 25, false).Error, Does.Contain("terreno"));
            Assert.That(p.Construir(p.Trazado.ConTerreno(Datos.Trazado(2).Limites)), Is.Null); Assert.That(string.Join("|", p.Patio.Cortes), Is.EqualTo(antes));
            Bien(p.Trazado.PonerObjeto("nave_mercancias", 20, 25, false)); Bien(p.Trazado.PonerObjeto("silo_grano", -50, -25, true)); Bien(p.Trazado.Tender(-50, 35, 0, 35, false));
            var l = p.Trazado.Limites; Assert.That(l.XMax, Is.EqualTo(102)); Assert.That(p.Trazado.ConTerreno(Datos.Trazado(1).Limites).Limites.XMin, Is.EqualTo(l.XMin), "nunca se pierde terreno");
        }
    }
}
