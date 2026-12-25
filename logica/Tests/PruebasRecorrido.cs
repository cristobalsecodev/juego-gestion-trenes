using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>Trenes que repiten un recorrido: cargan, vacían, enganchan y sueltan ellos solos.</summary>
    public class PruebasRecorrido
    {
        static readonly TipoEvento[] Golpes = { TipoEvento.EngancheBrusco, TipoEvento.ChoqueTopera, TipoEvento.CargaInterrumpida };
        static Trazado Bien(Trazado.Cambio c) { Assert.That(c.Error, Is.Null); return c.Resultado; }
        // La playa con un silo y un cargadero de carbón en la vía 6, y otro silo en la vía 1 para vaciar.
        static Partida Nueva(ulong semilla = 1) => Partida.Nueva(Datos.Catalogo, Bien(Datos.Trazado(2).PonerObjeto("silo_grano", 14, 0, false)), semilla);
        static Vehiculo Vacio(string id, string ficha = "renfe_tt4") => Vehiculo.SinCarga(id, Datos.Catalogo.Vagones[ficha]);
        static Vehiculo Loco(Partida p, string via, double desde, params Vehiculo[] vagones) { var l = Datos.Loco("L", "renfe_333", false); p.Patio.Colocar(new[] { l }.Concat(vagones), via, desde); return l; }
        // La de maniobras, fuera del mango: ahí se da la vuelta.
        static void Apartada(Partida p) { var m = p.Maniobras; p.Patio.Quitar(p.Patio.CorteDe(m)); p.Patio.Colocar(new[] { m }, "v5", 150); p.Patio.Conducir(m); }
        static Parada En(Partida p, string via, AlLlegar luego, string mercancia = null) => new Parada(p.Patio.Red.Tramos[via], luego, mercancia);
        static string Todo(Partida p) => string.Join(" | ", p.Patio.Cortes) + " // " + string.Join(" | ", p.Patio.Viajes.Select(v => $"{v.Locomotora.Id} a {v.Via.Id}{(v.Trabajando ? " trabajando" : "")}, {v.Espera}"));
        static double Pasar(Partida p, Conductor c, Func<bool> hasta, double maximo = 1500)
        {
            for (double t = 0; ; t += 0.05)
            {
                if (hasta()) return t; Assert.That(t, Is.LessThan(maximo), "no acaba: " + c.Aviso + " // " + Todo(p));
                c.Mandar(p); Assert.That(p.Avanzar(0.05).Where(e => Golpes.Contains(e.Tipo)), Is.Empty, Todo(p));
            }
        }

        [Test]
        public void Un_tren_carga_todos_sus_vagones_poniendo_cada_uno_en_su_sitio([Values(true, false)] bool deFrente)
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; var w = new[] { Vacio("a"), Vacio("b"), Vacio("c") }; var l = Loco(p, "linea", 60, w); if (!deFrente) { p.Patio.Quitar(p.Patio.CorteDe(l)); p.Patio.Colocar(w.Concat(new[] { l }), "linea", 60); }
            Assert.That(c.Enviar(p, l, "v6", AlLlegar.Cargar, mercancia: "carbon"), Is.Null); double t = Pasar(p, c, () => !p.Patio.Viajes.Any());
            Assert.That(w.Select(v => v.Mercancia), Is.All.EqualTo("carbon"), c.Aviso); Assert.That(c.AvisoMal, Is.False, c.Aviso); Assert.That(c.Aviso, Is.EqualTo("La Renfe 333 ha cargado 3 vagones en «Vía 6»"));
            Assert.That(c.Enviar(p, l, "v6", AlLlegar.Cargar), Does.Contain("ya cargados")); c.Aviso = null;
            Assert.That(c.Enviar(p, l, "v6", AlLlegar.Vaciar), Is.Null); Pasar(p, c, () => !p.Patio.Viajes.Any()); Assert.That(w.All(v => v.Vacio), c.Aviso); TestContext.WriteLine($"{t:0} s");
        }

        [Test]
        public void Un_recorrido_se_repite_hasta_que_se_le_dice()
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; var w = new[] { Vacio("a", "renfe_tt5"), Vacio("b", "renfe_tt5") }; var l = Loco(p, "linea", 60, w);
            Assert.That(c.Repetir(p, l, new[] { En(p, "v6", AlLlegar.Cargar), En(p, "v1", AlLlegar.Vaciar) }), Is.Null); var r = p.Recorridos.Single(); Assert.That(p.EnMarcha(r));
            double t = Pasar(p, c, () => r.Vueltas == 3, 4000); Assert.That(r.LlevadoT, Is.GreaterThan(6 * 30), "tres vueltas de dos vagones"); Assert.That(c.Aviso, Is.Null, "no avisa en cada parada"); Assert.That(w.All(v => v.Vacio)); TestContext.WriteLine($"{t:0} s, {r.LlevadoT:0} t");
            Pasar(p, c, () => p.Patio.EnMarcha(p.Patio.CorteDe(l)) && r.Indice == 0); c.Cancelar(l); Assert.That(p.EnMarcha(r), Is.False); Pasar(p, c, () => !p.Patio.Viajes.Any(), 60);
            Assert.That(c.Seguir(p, r), Is.Null); Pasar(p, c, () => r.Vueltas == 4);
        }

        [Test]
        public void Un_recorrido_lleva_vacios_y_deja_cargados_en_la_playa()
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; var l = Loco(p, "linea", 60); p.Patio.Colocar(new[] { Vacio("a"), Vacio("b") }, "v2", 150); Apartada(p);
            Assert.That(c.Repetir(p, l, new[] { En(p, "v2", AlLlegar.Enganchar), En(p, "v6", AlLlegar.Cargar, "carbon"), En(p, "v3", AlLlegar.Soltar) }), Is.Null); var r = p.Recorridos.Single();
            Pasar(p, c, () => r.Vueltas == 1); Assert.That(p.Patio.CorteDe(l).Vehiculos.Count, Is.EqualTo(1)); var v3 = p.Patio.Cortes.Where(x => x.Ocupacion().Any(o => o.tramo.Id == "v3")).SelectMany(x => x.Vehiculos).Where(x => !x.EsLocomotora).ToList(); Assert.That(v3.Select(v => v.Mercancia), Is.EqualTo(new[] { "carbon", "carbon" }), Todo(p)); Assert.That(r.LlevadoT, Is.GreaterThan(60));
            // Ya no quedan vacíos: espera, y sale solo en cuanto los hay.
            Pasar(p, c, () => p.Patio.Viajes.Single().Espera != null); Assert.That(p.Patio.Viajes.Single().Espera, Is.EqualTo("Espera a que haya vagones en «Vía 2»")); p.Patio.Colocar(new[] { Vacio("d") }, "v2", 150); Pasar(p, c, () => r.Vueltas == 2);
            Assert.That(p.Patio.Vehiculos.Single(v => v.Id == "d").Mercancia, Is.EqualTo("carbon")); Assert.That(c.Aviso, Is.Null);
        }

        [Test]
        public void Dos_trenes_cargan_por_turnos_en_el_mismo_sitio_y_ninguno_se_queda_parado([Values(1ul, 2ul)] ulong semilla)
        {
            var p = Nueva(semilla); var c = new Conductor { VelocidadKmh = 30 }; Apartada(p); var l = Loco(p, "linea", 60, Vacio("a", "renfe_tt5"), Vacio("b", "renfe_tt5"));
            var k = Datos.Loco("K", "renfe_319", false); p.Patio.Colocar(new[] { k, Vacio("c", "renfe_tt8"), Vacio("d", "renfe_tt8") }, semilla == 1 ? "v2" : "v4", 60);
            Assert.That(c.Repetir(p, l, new[] { En(p, "v6", AlLlegar.Cargar), En(p, "v1", AlLlegar.Vaciar) }), Is.Null); Assert.That(c.Repetir(p, k, new[] { En(p, "v6", AlLlegar.Cargar), En(p, "v1", AlLlegar.Vaciar) }), Is.Null);
            double t = Pasar(p, c, () => p.Recorridos.All(r => r.Vueltas >= 3), 6000); Assert.That(c.AvisoMal, Is.False, c.Aviso); TestContext.WriteLine($"{t:0} s");
        }

        [Test]
        public void Al_guardar_a_medias_sigue_por_donde_iba([Values(20, 90, 200, 330)] int segundos)
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; var l = Loco(p, "linea", 60, Vacio("a", "renfe_tt5"), Vacio("b", "renfe_tt5"));
            Assert.That(c.Repetir(p, l, new[] { En(p, "v6", AlLlegar.Cargar, "abono"), En(p, "v1", AlLlegar.Vaciar) }), Is.Null); double t = 0; Pasar(p, c, () => (t += 0.05) > segundos); var antes = p.Recorridos.Single();
            var q = Partida.Cargar(Datos.Catalogo, p.Guardar()); var d = new Conductor { VelocidadKmh = 30 }; var r = q.Recorridos.Single(); Assert.That(q.EnMarcha(r));
            Assert.That((r.Indice, r.Vueltas, r.LlevadoT, r.Paradas[0].Mercancia, r.VelocidadKmh), Is.EqualTo((antes.Indice, antes.Vueltas, antes.LlevadoT, "abono", 30.0)));
            Assert.That(q.Patio.Viajes.Single().Hechos, Is.EqualTo(p.Patio.Viajes.Single().Hechos)); Pasar(q, d, () => r.Vueltas == 1); Assert.That(r.LlevadoT, Is.GreaterThan(60)); Assert.That(q.Patio.Vehiculos.Where(v => v.Id == "a" || v.Id == "b").All(v => v.Vacio));
        }

        [Test]
        public void Al_llevarlo_el_jugador_se_para_y_luego_sigue_por_donde_iba()
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; var l = Loco(p, "linea", 60, Vacio("a", "renfe_tt5")); Assert.That(c.Repetir(p, l, new[] { En(p, "v6", AlLlegar.Cargar), En(p, "v1", AlLlegar.Vaciar) }), Is.Null); var r = p.Recorridos.Single();
            Pasar(p, c, () => r.Indice == 1 && p.Patio.EnMarcha(p.Patio.CorteDe(l))); p.Patio.Conducir(l); c.Cancelar(l); Pasar(p, c, () => !p.Patio.Viajes.Any(), 90); Assert.That((p.EnMarcha(r), r.Parado, r.Indice), Is.EqualTo((false, (string)null, 1)));
            // Un viaje suelto por medio no le hace olvidar el recorrido.
            Assert.That(c.Enviar(p, l, "v2", AlLlegar.Parar), Is.Null); Pasar(p, c, () => !p.Patio.Viajes.Any()); Assert.That(c.Seguir(p, r), Is.Null); Pasar(p, c, () => r.Vueltas == 2);
            Assert.That(p.Olvidar(r), Is.False); c.Cancelar(l); Pasar(p, c, () => !p.Patio.Viajes.Any(), 90); Assert.That(p.Olvidar(r)); Assert.That(p.Recorridos, Is.Empty);
        }

        [Test]
        public void Si_un_recorrido_no_tiene_arreglo_se_para_y_dice_por_que()
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; var l = Loco(p, "linea", 60, Vacio("a", "renfe_tt5")); Assert.That(c.Repetir(p, l, new[] { En(p, "v6", AlLlegar.Cargar), En(p, "v1", AlLlegar.Vaciar) }), Is.Null); var r = p.Recorridos.Single();
            Pasar(p, c, () => r.Indice == 1); var sinSilo = Bien(p.Trazado.QuitarObjeto(p.Trazado.Objetos.Single(o => o.Tipo == "silo_grano" && o.Fila == 0))); Assert.That(p.Construir(sinSilo), Is.Null);
            Pasar(p, c, () => !p.Patio.Viajes.Any()); Assert.That(r.Parado, Is.EqualTo("En «Vía 1» ya no hay cargadero")); Assert.That((c.Aviso, c.AvisoMal), Is.EqualTo((r.Parado, true)));
            Assert.That(p.Construir(Bien(p.Trazado.PonerObjeto("silo_grano", 11, 0, false))), Is.Null); Assert.That(c.Seguir(p, r), Is.Null); Assert.That(r.Parado, Is.Null); Pasar(p, c, () => r.Vueltas == 2);
        }

        [Test]
        public void No_se_acepta_un_recorrido_que_no_puede_funcionar()
        {
            var p = Nueva(); var c = new Conductor(); var l = Loco(p, "linea", 60, Vacio("a", "renfe_tt5")); string No(params Parada[] x) { string e = c.Repetir(p, l, x); Assert.That(p.Recorridos, Is.Empty, "no se apunta"); return e; }
            Assert.That(No(En(p, "v6", AlLlegar.Cargar)), Does.Contain("dos vías")); Assert.That(No(En(p, "v6", AlLlegar.Cargar), En(p, "v2", AlLlegar.Vaciar)), Is.EqualTo("En «Vía 2» no hay ningún cargadero"));
            Assert.That(No(En(p, "v6", AlLlegar.Cargar), En(p, "v2", AlLlegar.Soltar)), Does.Contain("enganchar otros"));
            p = Nueva(); l = Loco(p, "linea", 60, Vacio("a")); Assert.That(No(En(p, "v6", AlLlegar.Cargar), En(p, "v1", AlLlegar.Vaciar)), Is.EqualTo("Los vagones de ese tren no se pueden vaciar en «Vía 1»"));
            p = Nueva(); l = Loco(p, "linea", 60); Assert.That(No(En(p, "v6", AlLlegar.Cargar), En(p, "v1", AlLlegar.Vaciar)), Is.EqualTo("Ese tren no lleva vagones"));
        }

        [Test]
        public void Si_algo_corta_el_paso_o_la_via_esta_llena_espera_a_que_se_quite()
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; Apartada(p); var l = Loco(p, "linea", 60, Vacio("a", "renfe_tt5")); Assert.That(c.Repetir(p, l, new[] { En(p, "v6", AlLlegar.Cargar), En(p, "v1", AlLlegar.Vaciar) }), Is.Null); var r = p.Recorridos.Single();
            Pasar(p, c, () => r.Indice == 1 && p.Patio.Viajes.Single().Espera == null && p.Patio.EnMarcha(p.Patio.CorteDe(l))); var estorbo = p.Patio.Colocar(new[] { Datos.Vagon("e") }, "v1", 60); p.Patio.Colocar(new[] { Datos.Vagon("e2") }, "v1", 300);
            double t = 0; Pasar(p, c, () => (t += 0.05) > 200); Assert.That(p.EnMarcha(r), c.Aviso); Assert.That(r.Vueltas, Is.EqualTo(0));
            foreach (var x in p.Patio.Cortes.Where(x => x.Vehiculos.Any(v => v.Id.StartsWith("e"))).ToList()) p.Patio.Quitar(x); Pasar(p, c, () => r.Vueltas == 2);
        }

        [Test]
        public void Para_cambiar_la_locomotora_de_lado_suelta_y_engancha_en_una_via_con_dos_salidas()
        {
            // En el mango solo se llega a los vagones por la derecha, y en la vía 4 hay que entrar con la locomotora a la izquierda.
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; Apartada(p); var l = Loco(p, "linea", 60); p.Patio.Colocar(new[] { Vacio("a"), Vacio("b") }, "mango", 60);
            Assert.That(c.Repetir(p, l, new[] { En(p, "mango", AlLlegar.Enganchar), En(p, "v6", AlLlegar.Cargar), En(p, "v4", AlLlegar.Soltar) }), Is.Null); var r = p.Recorridos.Single(); Pasar(p, c, () => !p.Patio.Viajes.Any());
            Assert.That(r.Parado, Does.Contain("solo llega por un lado")); Assert.That(p.Patio.CorteDe(l).Vehiculos.Count, Is.EqualTo(1), "no se los lleva para luego no poder dejarlos");
            Assert.That(c.Repetir(p, l, new[] { En(p, "mango", AlLlegar.Enganchar), En(p, "v1", AlLlegar.Soltar), En(p, "v1", AlLlegar.Enganchar), En(p, "v6", AlLlegar.Cargar), En(p, "v4", AlLlegar.Soltar) }), Is.Null); r = p.Recorridos.Single(); c.Aviso = null;
            Pasar(p, c, () => r.Vueltas == 1); Assert.That(c.Aviso, Is.Null); Assert.That(p.Patio.Cortes.Single(x => x.Vehiculos.Count == 2).Ocupacion().Single().tramo.Id, Is.EqualTo("v4")); Assert.That(p.Patio.Vehiculos.Count(v => v.Mercancia == "carbon"), Is.EqualTo(2));
        }

        [Test]
        public void En_las_rampas_entra_empujando_y_llena_todos_los_vagones([Values(true, false)] bool deFrente)
        {
            var p = Partida.Nueva(Datos.Catalogo, Bien(Bien(Datos.Trazado(2).PonerObjeto("rampa_testera", 27, 3, false)).PonerObjeto("rampa_testera", 24, 2, false)), 1); var c = new Conductor { VelocidadKmh = 30 }; Apartada(p);
            var w = Enumerable.Range(0, 3).Select(i => Vacio("a" + i, "renfe_mm1")).ToArray(); var l = Datos.Loco("L", "renfe_333", false); p.Patio.Colocar(deFrente ? new[] { l }.Concat(w) : w.Concat(new[] { l }), "linea", 60);
            string error = c.Repetir(p, l, new[] { En(p, "v4", AlLlegar.Cargar), En(p, "v3", AlLlegar.Vaciar) }); if (!deFrente) { Assert.That(error, Does.Contain("taparía la rampa")); Assert.That(c.Enviar(p, l, "v4", AlLlegar.Cargar), Is.EqualTo(error)); return; }
            Assert.That(error, Is.Null); var r = p.Recorridos.Single();
            Pasar(p, c, () => r.Indice == 1 || !p.Patio.Viajes.Any()); Assert.That(w.All(v => v.Mercancia == "vehiculos_militares"), c.Aviso); Pasar(p, c, () => r.Vueltas == 2, 3000); Assert.That(c.Aviso, Is.Null); Assert.That(w.All(v => v.Vacio));
        }

        [Test]
        public void Una_electrica_no_se_sale_de_la_catenaria_al_colocar_los_vagones()
        {
            var p = Partida.Nueva(Datos.Catalogo, Bien(Bien(Datos.Trazado(2).PonerObjeto("silo_grano", 14, 0, false)).PonerObjeto("silo_grano", 44, 0, false)), 1); var c = new Conductor { VelocidadKmh = 30 };
            var w = Enumerable.Range(0, 3).Select(i => Vacio("a" + i, "renfe_tt5")).ToArray(); var l = Datos.Loco("E", "renfe_269", false); p.Patio.Colocar(new[] { l }.Concat(w), "linea", 100);
            Assert.That(c.Repetir(p, l, new[] { En(p, "v1", AlLlegar.Cargar), En(p, "linea", AlLlegar.Vaciar) }), Is.Null); var r = p.Recorridos.Single(); Pasar(p, c, () => r.Vueltas == 2, 3000); Assert.That(c.Aviso, Is.Null);
            Assert.That(c.Repetir(p, l, new[] { En(p, "v6", AlLlegar.Cargar), En(p, "linea", AlLlegar.Vaciar) }), Does.Contain("catenaria")); Assert.That(p.Recorridos.Single(), Is.SameAs(r), "el de antes sigue");
        }

        [Test]
        public void Si_se_parte_la_via_de_una_parada_va_al_trozo_del_cargadero()
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; Apartada(p); var l = Loco(p, "linea", 60, Vacio("a", "renfe_tt5")); Assert.That(c.Repetir(p, l, new[] { En(p, "v6", AlLlegar.Cargar), En(p, "v1", AlLlegar.Vaciar) }), Is.Null); var r = p.Recorridos.Single();
            Pasar(p, c, () => r.Indice == 1); var cambio = p.Trazado.Tender(23, 6, 26, 7, false); Assert.That(p.Construir(Bien(cambio)), Is.Null); Assert.That(p.Patio.Red.Definicion.Tramos.Count(t => t.Piezas.Any(z => z.Fila == 6)), Is.GreaterThan(1), "la vía 6 queda partida");
            Assert.That(p.CargaderosEn(r.Paradas[0].Via).Any(o => o.Tipo == "silo_grano")); Pasar(p, c, () => r.Vueltas == 2, 3000); Assert.That(c.Aviso, Is.Null);
        }

        [Test]
        public void Los_vagones_de_un_recorrido_no_entran_en_los_pedidos()
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; foreach (var x in p.Patio.Cortes.Where(x => x.Vehiculos.All(v => !v.EsLocomotora)).ToList()) p.Patio.Quitar(x);
            var w = Enumerable.Range(0, 6).Select(i => Vehiculo.Nuevo("r" + i, Datos.Catalogo.Vagones["renfe_tt5"], "grano", null, 50, new string[0])).ToArray(); var l = Loco(p, "v6", 200, w);
            Assert.That(c.Repetir(p, l, new[] { En(p, "v1", AlLlegar.Vaciar), En(p, "v6", AlLlegar.Cargar) }), Is.Null); Assert.That(p.EnServicio().Count(), Is.EqualTo(7));
            for (int n = 0; n < 4; n++)
            {
                // Sale el tren que pedían y se prepara otro pedido: tiene que salir de lo que no está dando vueltas.
                var tren = p.Pedido.Lineas.SelectMany((x, i) => Enumerable.Range(0, x.Cantidad).Select(k => x.Coche != null ? Vehiculo.SinCarga($"p{n}_{i}_{k}", Datos.Catalogo.Coches.Values.First(q => q.TipoDeCoche == x.Coche)) : Vehiculo.Nuevo($"p{n}_{i}_{k}", Datos.Catalogo.Vagones.Values.First(v => v.Mercancias.Contains(x.Mercancia)), x.Mercancia, x.Subtipo, 30, new string[0]))).ToList();
                var e = Datos.Loco("E" + n, "renfe_333", false); p.Patio.Colocar(tren.Concat(new[] { e }), "linea", 390 - e.LongitudM - tren.Sum(v => v.LongitudM)); p.Patio.Conducir(e); Assert.That(p.DarSalida(), Is.Empty); Assert.That(p.EnServicio().Count(), Is.EqualTo(7));
                var libres = p.Patio.Vehiculos.Concat(p.Esperan.SelectMany(x => x.Vehiculos)).Where(v => !v.EsLocomotora && !w.Contains(v)).ToList();
                foreach (var linea in p.Pedido.Lineas) Assert.That(libres.Count(v => linea.Vale(v) || p.SePuedeCargar(v.Vagon).Contains((linea.Mercancia, linea.Subtipo))), Is.GreaterThanOrEqualTo(linea.Cantidad), p.Pedido.Texto(p.Catalogo));
            }
        }

        /// <summary>Varios trenes a la vez, cada uno con su recorrido, cargando donde haya. No se tocan nunca, y si alguno deja de moverse es porque le falta algo que tiene que hacer el jugador.</summary>
        [Test]
        public void Varios_recorridos_al_azar_dan_vueltas_sin_estorbarse([Range(0, 3)] int parte)
        {
            var sitios = new[] { ("silo_grano", 14, 0), ("silo_grano", 5, 0), ("cargadero_carbon", -13, 0), ("cargadero_carbon", 44, 0), ("silo_grano", 53, 0), ("cargadero_carbon", 47, 6) }; int vueltas = 0, trenes = 0;
            for (int s = 0; s < 6; s++)
            {
                var r = new Random(100 * parte + s); var t = Datos.Trazado(2); foreach (var (q, x, f) in sitios.OrderBy(_ => r.Next()).Take(3)) { var o = t.PonerObjeto(q, x, f, false); if (o.Error == null) t = o.Resultado; }
                var p = Partida.Nueva(Datos.Catalogo, t, (ulong)s + 1); p.Patio.Quitar(p.Patio.CorteDe(p.Maniobras)); var c = new Conductor { VelocidadKmh = 30 }; var vias = p.Patio.Red.Definicion.Tramos.Where(x => x.Nombre != null && x.LongitudM > 150).OrderBy(_ => r.Next()).ToList();
                for (int k = 0; k < 2; k++)
                {
                    bool grano = r.Next(2) == 0; var l = Datos.Loco("L" + k, r.Next(2) == 0 ? "renfe_333" : "renfe_319", false); var w = Enumerable.Range(0, r.Next(1, 4)).Select(i => Vacio($"w{k}_{i}", grano ? "renfe_tt5" : "renfe_tt4")).ToList(); p.Patio.Colocar(r.Next(2) == 0 ? new[] { l }.Concat(w) : w.Concat(new[] { l }), vias[k].Id, 20);
                    var donde = p.Patio.Red.Definicion.Tramos.Where(x => x.Nombre != null && p.SeVaciaEn(x).Contains(grano ? "grano" : "carbon")).OrderBy(_ => r.Next()).Take(2).ToList(); if (donde.Count < 2) continue;
                    if (c.Repetir(p, l, new[] { new Parada(donde[0], AlLlegar.Cargar), new Parada(donde[1], AlLlegar.Vaciar) }) == null) trenes++;
                }
                for (double a = 0; a < 1500; a += 0.05) { c.Mandar(p); Assert.That(p.Avanzar(0.05).Where(e => Golpes.Contains(e.Tipo)), Is.Empty, $"{parte}/{s} a los {a:0} s: {Todo(p)}"); }
                foreach (var x in p.Recorridos) { vueltas += x.Vueltas; Assert.That(x.Vueltas > 0 || p.Patio.Viajes.Any(v => v.Recorrido == x && v.Espera != null), $"{parte}/{s} {x.Parado}: {Todo(p)}"); }
            }
            TestContext.WriteLine($"{trenes} trenes, {vueltas} vueltas"); Assert.That(vueltas, Is.GreaterThan(trenes));
        }
    }
}
