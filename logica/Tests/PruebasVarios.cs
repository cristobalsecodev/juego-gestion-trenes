using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>Varios trenes que van solos a la vez, y el jugador llevando otro.</summary>
    public class PruebasVarios
    {
        static readonly TipoEvento[] Golpes = { TipoEvento.Enganche, TipoEvento.EngancheBrusco, TipoEvento.ChoqueTopera };
        static Partida Nueva(ulong semilla = 1) => Partida.Nueva(Datos.Catalogo, Datos.Trazado(2), semilla);
        static Trazado Bien(Trazado.Cambio c) { Assert.That(c.Error, Is.Null); return c.Resultado; }
        static Vehiculo Loco(Partida p, string id, string via, double desde, params string[] vagones)
        {
            var l = Datos.Loco(id, "renfe_333", false); p.Patio.Colocar(new[] { l }.Concat(vagones.Select(v => Datos.Vagon(v))), via, desde); return l;
        }
        static string Todo(Partida p) => string.Join(" | ", p.Patio.Cortes.Select(c => { var v = p.Patio.Viajes.FirstOrDefault(x => c.Vehiculos.Contains(x.Locomotora)); return c + (v == null ? "" : $" a {v.Via.Id} hacia {v.Hacia} ({v.Espera ?? "va"})"); }));
        static string[] Donde(Partida p, Vehiculo v) => p.Patio.CorteDe(v).Ocupacion().Select(o => o.tramo.Id).ToArray();
        static Viaje De(Partida p, Vehiculo l) => p.Patio.Viajes.FirstOrDefault(v => v.Locomotora == l);
        static bool SeMueve(Partida p, Vehiculo l) => p.Patio.EnMarcha(p.Patio.CorteDe(l));

        // Deja pasar el tiempo hasta que se cumpla algo. Nadie se puede tocar por el camino.
        static double Pasar(Partida p, Conductor c, Func<bool> hasta, double maximo = 1200, Action cadaVez = null)
        {
            for (double t = 0; ; t += 0.05)
            {
                if (hasta()) return t; Assert.That(t, Is.LessThan(maximo), "no acaba: " + string.Join(" | ", p.Patio.Viajes.Select(v => $"{v.Locomotora.Id} a {v.Via.Id}, {v.Espera}")));
                c.Mandar(p); Assert.That(p.Avanzar(0.05).Where(e => Golpes.Contains(e.Tipo)), Is.Empty); cadaVez?.Invoke();
            }
        }

        [Test]
        public void Dos_trenes_van_a_la_vez_cada_uno_a_su_via()
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; var m = p.Maniobras; var l = Loco(p, "L", "linea", 60, "a", "b"); bool alaVez = false;
            Assert.That(c.Enviar(p, m, "v3", AlLlegar.Parar), Is.Null); Assert.That(c.Enviar(p, l, "v1", AlLlegar.Parar), Is.Null); Assert.That(p.Patio.Viajes.Count(), Is.EqualTo(2));
            Pasar(p, c, () => !p.Patio.Viajes.Any(), cadaVez: () => alaVez |= SeMueve(p, m) && SeMueve(p, l));
            Assert.That(alaVez); Assert.That(Donde(p, m), Is.EqualTo(new[] { "v3" })); Assert.That(Donde(p, l), Is.EqualTo(new[] { "v1" })); Assert.That(c.AvisoMal, Is.False, c.Aviso);
        }

        [Test]
        public void El_segundo_espera_a_que_el_primero_deje_libre_el_paso()
        {
            // Los dos tienen que ir y volver por el mango: por la derecha no hay paso.
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; var a = Loco(p, "A", "v2", 60); var b = Loco(p, "B", "v3", 60); p.Patio.Colocar(new[] { Datos.Vagon("tapon") }, "cabecera", 5); p.Patio.Colocar(new[] { Datos.Vagon("otro") }, "apartadero", 5);
            Assert.That(c.Enviar(p, p.Maniobras, "v5", AlLlegar.Parar), Is.Null); Pasar(p, c, () => !p.Patio.Viajes.Any());
            Assert.That(c.Enviar(p, a, "v1", AlLlegar.Parar), Is.Null); Assert.That(c.Enviar(p, b, "v2", AlLlegar.Parar), Is.Null); bool espero = false;
            Pasar(p, c, () => De(p, a) == null, cadaVez: () => { if (De(p, b)?.Espera is string e) { espero = true; Assert.That(e, Does.Contain("Espera a que pase la")); Assert.That(SeMueve(p, b), Is.False); } });
            Assert.That(espero); Pasar(p, c, () => De(p, b) == null); Assert.That(Donde(p, a), Is.EqualTo(new[] { "v1" })); Assert.That(Donde(p, b), Is.EqualTo(new[] { "v2" }));
        }

        [Test]
        public void Dos_trenes_a_la_misma_via_se_quedan_uno_detras_de_otro()
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; var l = Loco(p, "L", "linea", 60); Assert.That(c.Enviar(p, l, "v1", AlLlegar.Parar), Is.Null); Assert.That(c.Enviar(p, p.Maniobras, "v1", AlLlegar.Parar), Is.Null);
            Pasar(p, c, () => !p.Patio.Viajes.Any()); Assert.That(Donde(p, l), Is.EqualTo(new[] { "v1" })); Assert.That(Donde(p, p.Maniobras), Does.Contain("v1")); Assert.That(p.Patio.CorteDe(l), Is.Not.SameAs(p.Patio.CorteDe(p.Maniobras)));
        }

        [Test]
        public void Mandar_otro_tren_no_cambia_el_que_se_lleva_y_cada_uno_va_a_su_velocidad()
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; var l = Loco(p, "L", "linea", 60); Assert.That(c.Enviar(p, l, "v6", AlLlegar.Parar), Is.Null); c.VelocidadKmh = 10; Assert.That(c.Enviar(p, p.Maniobras, "v4", AlLlegar.Parar), Is.Null);
            Assert.That(p.Patio.Conducida, Is.EqualTo(p.Maniobras)); double masL = 0, masM = 0; double Va(Vehiculo x) => 3.6 * (p.Patio.Marchas.FirstOrDefault(m => m.Locomotora == x)?.VelocidadMs ?? 0);
            Pasar(p, c, () => !p.Patio.Viajes.Any(), cadaVez: () => { masL = Math.Max(masL, Va(l)); masM = Math.Max(masM, Va(p.Maniobras)); }); Assert.That(masL, Is.EqualTo(30).Within(2)); Assert.That(masM, Is.EqualTo(10).Within(1));
        }

        [Test]
        public void Dos_locomotoras_iguales_se_distinguen_por_su_numero()
        {
            var p = Nueva(); var a = Loco(p, "v7", "v2", 60); Assert.That(p.Patio.NombreDe(a), Is.EqualTo(a.Locomotora.Nombre)); var b = Loco(p, "v12", "v4", 60);
            Assert.That(p.Patio.NombreDe(a), Is.EqualTo(a.Locomotora.Nombre + " n.º 7")); Assert.That(p.Patio.NombreDe(b), Is.EqualTo(b.Locomotora.Nombre + " n.º 12")); Assert.That(p.Patio.NombreDe(p.Maniobras), Is.EqualTo(p.Maniobras.Locomotora.Nombre));
        }

        [Test]
        public void Lo_que_le_queda_por_andar_empieza_en_su_morro_y_acaba_donde_se_para()
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; Assert.That(c.Enviar(p, p.Maniobras, "v5", AlLlegar.Parar), Is.Null); c.Mandar(p); var r = p.Patio.PorRecorrer(c.Viaje); Assert.That(r.First().tramo.Id, Is.EqualTo("mango")); Assert.That(r.Last().tramo.Id, Is.EqualTo("v5"));
            double total = r.Sum(x => Math.Abs(x.hasta - x.desde)), fin = r.Last().hasta; Pasar(p, c, () => !p.Patio.Viajes.Any()); var o = p.Patio.CorteDe(p.Maniobras).Ocupacion().Single();
            Assert.That(new[] { o.desde, o.hasta }, Has.Some.EqualTo(fin).Within(0.5)); Assert.That(p.Patio.RecorridoM, Is.EqualTo(total).Within(0.5)); Assert.That(p.Patio.PorRecorrer(null), Is.Empty);
        }

        [Test]
        public void Mientras_uno_va_solo_se_puede_llevar_otro_a_mano()
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 15 }; var l = Loco(p, "L", "v5", 60); c.VelocidadKmh = 30; Assert.That(c.Enviar(p, p.Maniobras, "v2", AlLlegar.Parar), Is.Null); Assert.That(p.Patio.Conducida, Is.EqualTo(p.Maniobras));
            Pasar(p, c, () => SeMueve(p, p.Maniobras)); Assert.That(c.Llevar(p, l)); Assert.That(c.Viaje, Is.Null); c.Hacia = 1; c.VelocidadKmh = 15; bool alaVez = false;
            Pasar(p, c, () => De(p, p.Maniobras) == null, cadaVez: () => alaVez |= SeMueve(p, l) && SeMueve(p, p.Maniobras)); Assert.That(alaVez); Assert.That(Donde(p, p.Maniobras), Is.EqualTo(new[] { "v2" }));
            // Con el suyo en marcha no puede coger otro.
            c.Hacia = -1; Pasar(p, c, () => p.Patio.VelocidadKmh > 3); Assert.That(c.Llevar(p, p.Maniobras), Is.False);
        }

        [Test]
        public void El_que_lleva_el_jugador_espera_donde_va_a_pasar_otro_y_luego_sigue()
        {
            // La de maniobras va despacio a la vía 4, y el jugador quiere salir de la 1 al mango, que es por donde ella pasa.
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 5 }; var l = Loco(p, "L", "v1", 200);
            Assert.That(c.Enviar(p, p.Maniobras, "v4", AlLlegar.Parar), Is.Null); c.Mandar(p); Assert.That(c.Llevar(p, l)); c.Hacia = -1; c.VelocidadKmh = 30; bool cedio = false;
            Pasar(p, c, () => cedio && c.Cede == null, cadaVez: () => { if (c.Cede == null || SeMueve(p, l)) return; cedio = true; Assert.That(c.Cede, Is.EqualTo(p.Maniobras)); Assert.That(Donde(p, l), Is.EqualTo(new[] { "v1" })); });
            Pasar(p, c, () => SeMueve(p, l), 5); Pasar(p, c, () => !p.Patio.Viajes.Any()); Assert.That(Donde(p, p.Maniobras), Is.EqualTo(new[] { "v4" }));
        }

        [Test]
        public void Una_aguja_del_camino_de_un_tren_no_se_puede_mover()
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; Assert.That(c.Enviar(p, p.Maniobras, "v4", AlLlegar.Parar), Is.Null); c.Mandar(p);
            var suyas = p.Patio.Red.Nodos.Values.Where(n => n.Tipo == TipoNodo.Desvio && p.Patio.ReservadoPor(n) == p.Maniobras).ToList(); Assert.That(suyas, Is.Not.Empty);
            foreach (var n in suyas) Assert.That(p.Patio.PonerAguja(n.Id, !n.ADesviada), Is.False);
            Pasar(p, c, () => !p.Patio.Viajes.Any()); foreach (var n in suyas) Assert.That(p.Patio.ReservadoPor(n), Is.Null);
        }

        // Dos trenes largos en las vías 3 y 4, que solo se unen por la izquierda. Por la derecha no hay paso.
        static (Partida p, Conductor c, Vehiculo a, Vehiculo b) Cruzados()
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; string[] Vagones(string de) => Enumerable.Range(0, 9).Select(i => de + i).ToArray(); var a = Loco(p, "A", "v3", 60, Vagones("a")); var b = Loco(p, "B", "v4", 60, Vagones("b"));
            p.Patio.Colocar(new[] { Datos.Vagon("tapon") }, "cabecera", 5); p.Patio.Colocar(new[] { Datos.Vagon("otro") }, "apartadero", 5); Assert.That(c.Enviar(p, p.Maniobras, "v5", AlLlegar.Parar), Is.Null); Pasar(p, c, () => !p.Patio.Viajes.Any()); c.Aviso = null; return (p, c, a, b);
        }

        [Test]
        public void Si_cada_uno_quiere_ir_adonde_esta_el_otro_uno_se_aparta()
        {
            var (p, c, a, b) = Cruzados(); Assert.That(c.Enviar(p, a, "v4", AlLlegar.Parar), Is.Null); Assert.That(c.Enviar(p, b, "v3", AlLlegar.Parar), Is.Null);
            Pasar(p, c, () => !p.Patio.Viajes.Any()); Assert.That(Donde(p, a), Is.EqualTo(new[] { "v4" })); Assert.That(Donde(p, b), Is.EqualTo(new[] { "v3" })); Assert.That(c.AvisoMal, Is.False, c.Aviso);
        }

        [Test]
        public void Si_no_hay_donde_apartarse_lo_dice_y_al_mandar_uno_a_otra_parte_siguen()
        {
            var (p, c, a, b) = Cruzados(); var tapones = new[] { "v1", "v2", "v6", "mango", "v5" }.Select(v => p.Patio.Colocar(new[] { Datos.Vagon("t" + v) }, v, 40)).ToList();
            Assert.That(c.Enviar(p, a, "v4", AlLlegar.Parar), Is.Null); Assert.That(c.Enviar(p, b, "v3", AlLlegar.Parar), Is.Null); double quietos = 0;
            Pasar(p, c, () => quietos > 5, cadaVez: () => quietos = SeMueve(p, a) || SeMueve(p, b) ? 0 : quietos + 0.05); Assert.That(p.Patio.Viajes.Select(v => v.Espera), Has.Some.Contain("aparta una de las dos")); Assert.That(p.Patio.Viajes.Count(), Is.EqualTo(2));
            p.Patio.Quitar(tapones[1]); Pasar(p, c, () => !p.Patio.Viajes.Any()); Assert.That(Donde(p, a), Is.EqualTo(new[] { "v4" })); Assert.That(Donde(p, b), Is.EqualTo(new[] { "v3" }));
        }

        [Test]
        public void Se_puede_construir_lejos_mientras_van_trenes_pero_no_en_su_camino()
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; var l = Loco(p, "L", "linea", 60, "a"); Assert.That(c.Enviar(p, p.Maniobras, "v5", AlLlegar.Parar), Is.Null); Assert.That(c.Enviar(p, l, "v1", AlLlegar.Parar), Is.Null);
            Pasar(p, c, () => SeMueve(p, l) && SeMueve(p, p.Maniobras)); double v = p.Patio.VelocidadMs;
            Assert.That(p.Construir(Bien(p.Trazado.Tender(-20, -12, 10, -12, false))), Is.Null); Assert.That(p.Patio.VelocidadMs, Is.EqualTo(v), "ni frena");
            var v5 = p.Patio.Red.Tramos["v5"]; Assert.That(p.Construir(Bien(p.Trazado.Levantar(v5.Piezas))), Does.Contain("va a pasar"));
            Pasar(p, c, () => !p.Patio.Viajes.Any()); Assert.That(Donde(p, p.Maniobras), Is.EqualTo(new[] { "v5" })); Assert.That(Donde(p, l), Is.EqualTo(new[] { "v1" }));
        }

        [Test]
        public void Los_viajes_se_guardan_con_la_partida()
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; var l = Loco(p, "L", "linea", 60, "a"); Assert.That(c.Enviar(p, p.Maniobras, "v5", AlLlegar.Parar), Is.Null); Assert.That(c.Enviar(p, l, "v1", AlLlegar.Soltar), Is.Null);
            Pasar(p, c, () => SeMueve(p, l) && SeMueve(p, p.Maniobras)); p = Partida.Cargar(Datos.Catalogo, p.Guardar()); c = new Conductor { VelocidadKmh = 30 }; Assert.That(p.Patio.Viajes.Count(), Is.EqualTo(2));
            Pasar(p, c, () => !p.Patio.Viajes.Any()); Assert.That(Donde(p, p.Maniobras), Is.EqualTo(new[] { "v5" })); l = p.Patio.Vehiculos.Single(v => v.Id == "L"); Assert.That(Donde(p, l), Is.EqualTo(new[] { "v1" })); Assert.That(p.Patio.CorteDe(l).Vehiculos.Count, Is.EqualTo(1));
        }

        [Test]
        public void Si_aparece_algo_en_medio_se_para_antes_y_sigue_al_quitarlo()
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; Assert.That(c.Enviar(p, p.Maniobras, "linea", AlLlegar.Parar), Is.Null); Pasar(p, c, () => p.Patio.VelocidadKmh > 25);
            // Todas las vías tapadas de golpe.
            var puestos = new[] { "v1", "v2", "v3", "v4", "v5", "v6" }.Select(v => p.Patio.Colocar(new[] { Datos.Vagon("x" + v) }, v, p.Patio.Red.Tramos[v].LongitudM - 40)).ToList();
            Pasar(p, c, () => De(p, p.Maniobras)?.Espera != null); Assert.That(De(p, p.Maniobras).Espera, Does.Contain("en medio")); foreach (var x in puestos) { Assert.That(x.Vehiculos.Count, Is.EqualTo(1)); p.Patio.Quitar(x); }
            Pasar(p, c, () => !p.Patio.Viajes.Any()); Assert.That(Donde(p, p.Maniobras), Is.EqualTo(new[] { "linea" }));
        }

        [Test]
        public void Un_tren_tapado_por_otro_parado_puede_quedarse_esperando_a_que_se_vaya()
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; var a = Loco(p, "A", "v2", 60, Enumerable.Range(0, 5).Select(i => "a" + i).ToArray()); p.Patio.Colocar(new[] { Datos.Vagon("tapon") }, "cabecera", 5);
            Assert.That(c.Enviar(p, a, "v6", AlLlegar.Parar), Does.Contain("en medio")); Assert.That(c.PodriaEsperar); Assert.That(p.Patio.Viajes, Is.Empty);
            Assert.That(c.Enviar(p, a, "v6", AlLlegar.Parar, esperar: true), Is.Null); double t = 0; Pasar(p, c, () => (t += 0.05) > 10); Assert.That(SeMueve(p, a), Is.False); Assert.That(De(p, a).Espera, Does.Contain("en medio"));
            Assert.That(c.Enviar(p, p.Maniobras, "v5", AlLlegar.Parar), Is.Null); Pasar(p, c, () => !p.Patio.Viajes.Any()); Assert.That(Donde(p, a), Is.EqualTo(new[] { "v6" })); Assert.That(Donde(p, p.Maniobras), Is.EqualTo(new[] { "v5" }));
            // Hay vías, aunque haga falta dar la vuelta dos veces: no puede decir que no las hay.
            var f = Loco(p, "F", "apartadero", 10); p.Patio.Colocar(new[] { Datos.Vagon("otro") }, "mango", 60); Assert.That(c.Enviar(p, f, "v4", AlLlegar.Parar), Does.Contain("en medio")); Assert.That(c.PodriaEsperar);
            // Si ni con todo despejado se puede, no hay nada que esperar.
            var e = Vehiculo.Nueva("E", Datos.Catalogo.Locomotoras["renfe_269"], false); p.Patio.Colocar(new[] { e }, "v1", 100); Assert.That(c.Enviar(p, e, "v5", AlLlegar.Parar, esperar: true), Is.Not.Null); Assert.That(c.PodriaEsperar, Is.False);
        }

        [Test]
        public void A_un_tren_que_va_solo_se_le_puede_cambiar_el_destino_o_pararlo_desde_otro()
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; var l = Loco(p, "L", "linea", 60); Assert.That(c.Enviar(p, p.Maniobras, "v5", AlLlegar.Parar), Is.Null); Pasar(p, c, () => p.Patio.VelocidadKmh > 20);
            Assert.That(c.Enviar(p, p.Maniobras, "v2", AlLlegar.Parar), Is.Null); Pasar(p, c, () => !p.Patio.Viajes.Any()); Assert.That(Donde(p, p.Maniobras), Is.EqualTo(new[] { "v2" }));
            Assert.That(c.Enviar(p, p.Maniobras, "v5", AlLlegar.Parar), Is.Null); Pasar(p, c, () => p.Patio.VelocidadKmh > 20); Assert.That(c.Llevar(p, l)); c.Cancelar(p.Maniobras); Pasar(p, c, () => !p.Patio.Viajes.Any(), 60); Assert.That(SeMueve(p, p.Maniobras), Is.False); Assert.That(p.Patio.Conducida, Is.EqualTo(l));
        }

        /// <summary>Muchos trenes a la vez, a vías al azar y una y otra vez. No se tocan nunca, y si alguno no puede salir es porque se estorban y lo dice.</summary>
        [Test]
        public void Muchos_al_azar_no_se_chocan_ni_se_quedan_sin_explicacion([Range(0, 5)] int parte)
        {
            int llegan = 0, noPueden = 0, atascos = 0, juntos = 0;
            for (int s = 0; s < 6; s++)
            {
                var r = new Random(100 * parte + s); var p = Nueva((ulong)s + 1); var c = new Conductor { VelocidadKmh = 30 }; var locos = new List<Vehiculo> { p.Maniobras };
                var vias = p.Patio.Red.Definicion.Tramos.Where(t => t.Nombre != null).Select(t => t.Id).ToList();
                foreach (var via in vias.Where(v => v != "mango").OrderBy(_ => r.Next()).Take(r.Next(2, 5))) { int k = r.Next(0, 4); double sitio = p.Patio.Red.Tramos[via].LongitudM - 25 - k * Datos.Vagon("x").LongitudM; if (sitio > 1) locos.Add(Loco(p, "L" + locos.Count, via, r.NextDouble() * sitio, Enumerable.Range(0, k).Select(i => $"w{locos.Count}_{i}").ToArray())); }
                int vehiculos = p.Patio.Vehiculos.Count(), cortes = p.Patio.Cortes.Count; double quietos = 0;
                for (double t = 0; t < 900; t += 0.05)
                {
                    if ((int)(t / 0.05) % 200 == 0) foreach (var l in locos.Where(l => De(p, l) == null)) { if (c.Enviar(p, l, vias[r.Next(vias.Count)], AlLlegar.Parar) == null) llegan++; else noPueden++; }
                    c.Mandar(p); var e = p.Avanzar(0.05).Where(x => Golpes.Contains(x.Tipo)).ToList(); Assert.That(e, Is.Empty, $"{parte}/{s} a los {t:0} s: {Todo(p)}"); if (c.Aviso != null) { Assert.That(c.Aviso, Does.Not.Contain("no puede seguir").And.Not.Contain("No encuentra"), $"{parte}/{s}"); c.Aviso = null; }
                    int mueven = locos.Count(l => SeMueve(p, l)); if (mueven > 1) juntos++; quietos = mueven > 0 || !p.Patio.Viajes.Any() ? 0 : quietos + 0.05;
                    if (quietos > 5) { atascos++; Assert.That(p.Patio.Viajes.Select(v => v.Espera), Has.Some.Contain("aparta una").Or.Some.Contain("en medio"), $"{parte}/{s}"); foreach (var l in locos) c.Cancelar(l); quietos = 0; }
                }
                Assert.That((p.Patio.Vehiculos.Count(), p.Patio.Cortes.Count), Is.EqualTo((vehiculos, cortes)));
            }
            TestContext.WriteLine($"{llegan} salen, {noPueden} no pueden, {atascos} atascos, {juntos * 0.05 / 60:0} min con más de uno en marcha"); Assert.That(juntos, Is.GreaterThan(1000)); Assert.That(atascos, Is.LessThan(llegan / 3));
        }
    }
}
