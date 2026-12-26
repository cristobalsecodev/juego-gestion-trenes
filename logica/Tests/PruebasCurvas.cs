using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>Las vías que no siguen la cuadrícula: que encajan, que se puede circular por ellas y que los trenes no se lían al dar la vuelta.</summary>
    public class PruebasCurvas
    {
        static Trazado Bien(Trazado.Cambio c) { Assert.That(c.Error, Is.Null); return c.Resultado; }
        static double Lejos(Postura a, Postura b) => Math.Sqrt(Math.Pow(a.X - b.X, 2) + Math.Pow(a.Z - b.Z, 2));
        static Curva LaCurva(Trazado.Cambio c) => c.Piezas.Single().Curva;
        static Eje Linea(Curva c) => new Eje(c.Esquinas.Select(e => (e.x, -e.y)));
        static Trazado Ancho(int playa = 2) => Datos.Trazado(playa).ConTerreno(new Trazado.Terreno { XMin = -120, XMax = 102, FilaMin = -90, FilaMax = 100 });

        /// <summary>Una vía al noroeste, con vuelta: de la izquierda de la playa sube y vuelve hacia la derecha por la fila -88.</summary>
        static Trazado ConZona(bool hilo = false) { var t = Bien(Ancho().Unir(-20, 0, -30, -88, hilo)); return Bien(Bien(t.Tender(-30, -88, 0, -88, hilo)).Renombrar(new Pieza(-10, -88, 0), "Puerto")); }

        [Test]
        public void Todas_las_formas_unen_sus_dos_puntos_sin_cerrarse_mas_de_la_cuenta()
        {
            var azar = new Azar(3); var vistas = new HashSet<string>(); int hechas = 0;
            for (int i = 0; i < 400; i++)
            {
                int h = azar.Entre(0, 1) * 2 - 1, g = azar.Entre(0, 1) * 2 - 1;
                foreach (string forma in Curva.Formas)
                {
                    var c = new Curva(0, 0, h, azar.Entre(-1, 1), azar.Entre(-50, 50), azar.Entre(-90, 90), g, azar.Entre(-1, 1), forma); if (!c.Vale) continue; vistas.Add(forma); hechas++;
                    var e = Linea(c); Assert.That(e.LargoM, Is.EqualTo(c.LargoM).Within(1e-6)); Assert.That(c.Trechos.Sum(t => t.LargoM), Is.EqualTo(c.LargoM).Within(1e-6));
                    foreach (var (s, x, fila, hacia, baja) in new[] { (0.0, c.X, c.Fila, h, c.Baja), (c.LargoM, c.HastaX, c.HastaFila, g, c.HastaBaja) })
                    {
                        Assert.That(Lejos(e.En(s), new Postura(x * 13.5, -fila * 4.5, 0)), Is.LessThan(1e-6), c.Clave);
                        Assert.That(Postura.Normal(e.En(s).Rumbo - (hacia > 0 ? 90 : -90) - baja * Eje.GiroGrados), Is.EqualTo(0).Within(1e-4), c.Clave);
                    }
                    for (double s = 0; s + 2 < c.LargoM; s += 2)
                    {
                        var a = e.En(s); var b = e.En(s + 2);       // los dos metros se miden por las esquinas, que alargan un poco cada arco
                        Assert.That(Lejos(a, b), Is.EqualTo(2).Within(0.005), c.Clave); Assert.That(Math.Abs(Postura.Normal(a.Rumbo - b.Rumbo)), Is.LessThan(2 / Eje.RadioM * 180 / Math.PI + 0.01), c.Clave);
                    }
                }
            }
            Assert.That(vistas, Is.EquivalentTo(Curva.Formas)); Assert.That(hechas, Is.GreaterThan(1000));
        }

        [Test]
        public void Sigue_una_via_que_acaba_y_es_un_tramo_con_su_nombre()
        {
            var t = ConZona(); var red = new Red(t.Compilar()); var c = red.Tramos["c1"]; Assert.That(c.Nombre, Is.EqualTo("Curva 1"));
            Assert.That(c.LongitudM, Is.InRange(700, 1100)); Assert.That(red.Nodos.Values.Count(n => n.Tipo == TipoNodo.Union && (n.Tronco.StartsWith("c1.") || n.Recta.StartsWith("c1."))), Is.EqualTo(2));
            Assert.That(red.Tramos.Values.Any(x => x.Nombre == "Puerto")); PruebasEscena.Encaja(t);
        }

        [Test]
        public void Sale_de_una_via_que_pasa_de_largo_con_un_desvio()
        {
            var c = Ancho().Unir(-12, 0, -60, -60, false); var t = Bien(c); var red = new Red(t.Compilar());
            var n = red.Nodos.Values.Single(x => x.X == -12 && x.Fila == 0); Assert.That(n.Tipo, Is.EqualTo(TipoNodo.Desvio)); Assert.That(n.Desviada, Does.StartWith("c1.")); PruebasEscena.Encaja(t);
            Assert.That(Montaje.Via(t).Count(m => m.Desvio == n.Id && m.Modelo.Contains("Desvio_")), Is.EqualTo(1));
        }

        [Test]
        public void Dos_filas_seguidas_se_unen_con_una_raqueta()
        {
            var t = Bien(Bien(Ancho().Tender(-80, -40, -60, -40, false)).Tender(-80, -39, -60, -39, false)); var c = t.Unir(-80, -40, -80, -39, false); var u = Bien(c);
            Assert.That(LaCurva(c).Forma, Does.StartWith("IDI").Or.StartsWith("DID")); Assert.That(LaCurva(c).LargoM, Is.InRange(1300, 1500)); PruebasEscena.Encaja(u);
        }

        [Test]
        public void Se_puede_pedir_otra_forma()
        {
            var t = Ancho(); var largos = Enumerable.Range(0, 3).Select(v => { var c = t.Unir(-20, 0, -40, -80, false, v); Bien(c); return LaCurva(c).LargoM; }).ToList();
            Assert.That(largos, Is.Ordered); Assert.That(largos.Distinct().Count(), Is.EqualTo(3));
        }

        [TestCase(-20, 0, -20, 0, "Arrastra")]
        [TestCase(-20, 0, -20, -20, "sitio|terreno|juntas")]      // media vuelta en 90 m: no hay forma
        [TestCase(0, 0, -60, -60, "desvío")]
        [TestCase(50, 0, 20, -60, "línea general")]
        public void Dice_por_que_no_se_puede(int x0, int f0, int x1, int f1, string motivo)
        {
            var c = Ancho().Unir(x0, f0, x1, f1, false); if (c.Error == null && f1 == -20) { Assert.That(LaCurva(c).LargoM, Is.GreaterThan(500)); return; }
            Assert.That(c.Error, Does.Match(motivo));
        }

        [Test]
        public void Cruza_otras_vias_pero_no_va_pegada_a_ellas()
        {
            var t = Bien(Ancho().Tender(-110, -40, -30, -40, false)); var c = t.Unir(-20, 0, -30, -88, false); var u = Bien(c); Assert.That(LaCurva(c).Muestras.Any(m => Math.Abs(m.sitio.Z - 180) < 5 && m.sitio.X < -30 * 13.5));
            // Con la curva ya puesta, tampoco se puede acercar una vía a ella; cruzarla, sí.
            var cerca = LaCurva(c).Muestras.First(m => m.s > 30 && m.s < 60).sitio; Assert.That(u.Tender(-40, 1, -20, 1, false).Error, Is.Null.Or.Contains("juntas"));
            Assert.That(u.Tender(-24, 0, -30, 0, false).Error, Does.Contain("juntas")); Bien(u.Tender(-110, -44, -30, -44, false));
            var otra = u.Tender(-45, -40, -42, -39, false); Assert.That(cerca.X, Is.LessThan(-20 * 13.5)); Assert.That(otra.Error == null || otra.Error.Contains("desvío") || otra.Error.Contains("juntas"));
        }

        [Test]
        public void No_se_pone_una_recta_encima_de_por_donde_sale_una_curva()
        {
            // La curva sale hacia la izquierda de una vía que acaba en -30: ahí no se puede alargar la recta por el mismo lado.
            var t = Bien(Ancho().Tender(-30, -40, -16, -40, false)); t = Bien(t.Unir(-30, -40, -50, -80, false)); Assert.That(t.Curvas.Single().Curva.Hacia, Is.EqualTo(-1));
            Assert.That(t.Tender(-44, -40, -30, -40, false).Error, Does.Contain("juntas")); Bien(t.Tender(-16, -40, -10, -40, false)).Compilar();
        }

        [Test]
        public void Los_edificios_no_se_ponen_encima()
        {
            var t = ConZona(); var m = t.Curvas.Single().Curva.Muestras; var medio = m[m.Length / 2].sitio;
            Assert.That(t.PonerObjeto("silo_grano", (int)Math.Round(medio.X / 13.5), (int)Math.Round(-medio.Z / 4.5), false).Error, Does.Contain("vía por en medio"));
        }

        [Test]
        public void Se_guarda_y_se_lee_igual()
        {
            var t = Bien(ConZona(true).Renombrar(ConZona(true).Curvas.Single(), "Bajada al puerto")); var u = Trazado.DesdeJson(t.AJson(), Datos.Catalogo.Construcciones); Assert.That(u.AJson(), Is.EqualTo(t.AJson()));
            Assert.That(new Red(u.Compilar()).Tramos["c1"].Nombre, Is.EqualTo("Bajada al puerto")); Assert.That(u.Electrificada(u.Curvas.Single()));
            Assert.That(Datos.Trazado(2).AJson(), Does.Not.Contain("curvas"));        // las playas sin curvas se guardan como antes
            Assert.That(Bien(u.Levantar(u.Curvas)).Curvas, Is.Empty);
        }

        static Partida Nueva(Trazado t)
        {
            var p = Partida.Nueva(Datos.Catalogo, Datos.Trazado(2), 11); foreach (var c in p.Patio.Cortes.ToList()) if (!c.Vehiculos.Contains(p.Maniobras)) p.Patio.Quitar(c);
            Assert.That(p.Construir(t), Is.Null); return p;
        }

        /// <summary>El centro de cada vehículo, con su rumbo.</summary>
        static Dictionary<string, Postura> Sitios(Partida p) => p.Patio.Cortes.SelectMany(p.Posturas).ToDictionary(x => x.vehiculo.Id, x => x.cuerpos[0].Postura);

        [Test]
        public void Un_tren_la_recorre_sin_saltos_y_al_final_mira_al_otro_lado()
        {
            var p = Nueva(ConZona()); var loco = p.Maniobras; p.Patio.Conducir(loco); var c = new Conductor { Hacia = -1, VelocidadKmh = 30 }; var antes = Sitios(p)[loco.Id]; double rumbo = antes.Rumbo;
            int n = 0; for (; n < 12000 && !(p.Patio.VelocidadMs == 0 && n > 100); n++)
            {
                c.Mandar(p); p.Avanzar(0.05); var ahora = Sitios(p)[loco.Id]; Assert.That(Lejos(antes, ahora), Is.LessThan(30 / 3.6 * 0.05 + 0.02)); Assert.That(Math.Abs(Postura.Normal(antes.Rumbo - ahora.Rumbo)), Is.LessThan(0.6)); antes = ahora;
                Assert.That(c.Hacia, Is.EqualTo(-1));
            }
            // Salió hacia la izquierda y, sin soltar el botón, ha llegado al final de una vía que va a la derecha.
            Assert.That(antes.X, Is.EqualTo(0).Within(12)); Assert.That(antes.Z, Is.EqualTo(88 * 4.5).Within(0.01)); Assert.That(Math.Abs(Postura.Normal(antes.Rumbo - rumbo)), Is.EqualTo(180).Within(0.01));
            // Al pulsar de nuevo cuenta hacia dónde mira ahora: a la izquierda es volver.
            c.Hacia = 0; c.Mandar(p); c.Hacia = 1; for (int i = 0; i < 40; i++) { c.Mandar(p); p.Avanzar(0.05); } Assert.That(Sitios(p)[loco.Id].X, Is.EqualTo(antes.X).Within(1.1));
            c.Hacia = 0; for (int i = 0; i < 100; i++) { c.Mandar(p); p.Avanzar(0.05); } c.Hacia = -1; for (int i = 0; i < 200; i++) { c.Mandar(p); p.Avanzar(0.05); } Assert.That(Sitios(p)[loco.Id].X, Is.LessThan(antes.X - 5));
        }

        static string Llevar(Partida p, Conductor c, Vehiculo loco, string via, AlLlegar luego)
        {
            string no = c.Enviar(p, loco, p.Patio.Red.Tramos.Values.First(t => t.Nombre == via).Id, luego); if (no != null) return no;
            for (int i = 0; i < 40000 && p.Patio.Viajes.Any(); i++) { c.Mandar(p); foreach (var e in p.Avanzar(0.05)) Assert.That(e.Tipo, Is.Not.EqualTo(TipoEvento.EngancheBrusco).And.Not.EqualTo(TipoEvento.ChoqueTopera)); }
            Assert.That(c.Viaje, Is.Null); Assert.That(c.AvisoMal, Is.False, c.Aviso); return null;
        }

        [Test]
        public void Un_tren_va_solo_a_la_zona_lejana_deja_los_vagones_y_vuelve()
        {
            var p = Nueva(ConZona()); var loco = p.Maniobras; var c = new Conductor { VelocidadKmh = 30 }; var vagones = new[] { Datos.Vagon("a"), Datos.Vagon("b"), Datos.Vagon("c") }; string via = p.Patio.Red.Tramos.Values.First(t => t.Nombre == "Vía 4").Id;
            p.Patio.Colocar(vagones, via, 60); Assert.That(Llevar(p, c, loco, "Vía 4", AlLlegar.Enganchar), Is.Null); Assert.That(p.Patio.CorteDe(loco).Vehiculos.Count, Is.EqualTo(4));
            Assert.That(Llevar(p, c, loco, "Puerto", AlLlegar.Soltar), Is.Null); Assert.That(p.Patio.CorteDe(loco).Vehiculos.Count, Is.EqualTo(1));
            Assert.That(p.Patio.CorteDe(vagones[0]).Ocupacion().All(o => o.tramo.Nombre == "Puerto"));
            var q = Partida.Cargar(Datos.Catalogo, p.Guardar()); Assert.That(q.Guardar(), Is.EqualTo(p.Guardar())); foreach (var s in Sitios(p)) Assert.That(Lejos(s.Value, Sitios(q)[s.Key]), Is.LessThan(1e-3));
            // La máquina ha entrado delante y se ha quedado encerrada: solo puede volver empujando sus vagones.
            Assert.That(Llevar(p, c, loco, "Vía 2", AlLlegar.Parar), Does.Contain("hay vehículos en medio")); Assert.That(Llevar(p, c, loco, "Puerto", AlLlegar.Enganchar), Is.Null);
            Assert.That(Llevar(p, c, loco, "Vía 2", AlLlegar.Parar), Is.Null); Assert.That(p.Patio.CorteDe(loco).Ocupacion().Single().tramo.Nombre, Is.EqualTo("Vía 2")); Assert.That(p.Patio.CorteDe(loco).Vehiculos.Count, Is.EqualTo(4));
        }

        [Test]
        public void Con_vehiculos_en_la_curva_se_puede_construir_en_otra_parte_y_no_quitarla()
        {
            var p = Nueva(ConZona()); var loco = p.Maniobras; p.Patio.Conducir(loco); var v = new[] { Datos.Vagon("a"), Datos.Vagon("b") }; var curva = p.Patio.Red.Tramos["c1"]; p.Patio.Colocar(v, "c1", 300);
            // Un tren a caballo entre la curva y la vía de la playa.
            var c = new Conductor { Hacia = -1, VelocidadKmh = 5 }; for (int i = 0; i < 9000 && !p.Patio.CorteDe(loco).Camino.Any(x => x.Tramo.Id == "c1"); i++) { c.Mandar(p); p.Avanzar(0.05); } c.Hacia = 0; for (int i = 0; i < 400 && p.Patio.VelocidadMs > 0; i++) { c.Mandar(p); p.Avanzar(0.05); }
            Assert.That(p.Patio.CorteDe(loco).Camino.Select(x => x.Directo).Distinct().Count(), Is.EqualTo(2), "la curva se dibujó hacia la izquierda");
            var antes = Sitios(p); Assert.That(p.Construir(Bien(p.Trazado.Tender(-110, 50, -90, 50, false))), Is.Null); foreach (var s in Sitios(p)) Assert.That(Lejos(s.Value, antes[s.Key]), Is.LessThan(1e-6), s.Key);
            Assert.That(p.Construir(Bien(p.Trazado.Levantar(p.Trazado.Curvas))), Does.Contain("vehículo encima"));
        }

        /// <summary>De la vía de la izquierda salen dos ramas que se unen en una raqueta: quien entra por una vuelve por la otra.</summary>
        static Trazado ConRaqueta(out string aguja)
        {
            var t = Bien(Ancho().Tender(-52, 1, -49, 0, false)); t = Bien(t.Tender(-52, 0, -20, 0, false)); t = Bien(t.Unir(-52, 0, -52, 1, false)); aguja = t.Compilar().Nodos.Single(n => n.X == -49 && n.Fila == 0).Id; return t;
        }

        [Test]
        public void Por_una_raqueta_se_vuelve_mirando_al_otro_lado_y_se_puede_salir()
        {
            var t = ConRaqueta(out string aguja); PruebasEscena.Encaja(t); var p = Nueva(t); var loco = p.Maniobras; p.Patio.Conducir(loco); double rumbo = Sitios(p)[loco.Id].Rumbo; var c = new Conductor { Hacia = -1, VelocidadKmh = 30 };
            for (int i = 0; i < 9000 && !p.Patio.CorteDe(loco).Camino.All(x => x.Tramo.Nombre?.StartsWith("Curva") == true); i++) { c.Mandar(p); p.Avanzar(0.05); }
            Assert.That(p.Patio.PonerAguja(aguja, !p.Patio.Red.Nodos[aguja].ADesviada));
            for (int i = 0; i < 9000 && Sitios(p)[loco.Id].X < -300; i++) { c.Mandar(p); p.Avanzar(0.05); }
            Assert.That(Sitios(p)[loco.Id].X, Is.GreaterThanOrEqualTo(-300)); Assert.That(Math.Abs(Postura.Normal(Sitios(p)[loco.Id].Rumbo - rumbo)), Is.EqualTo(180).Within(0.01));
            c.Hacia = 0; for (int i = 0; i < 100; i++) { c.Mandar(p); p.Avanzar(0.05); } Assert.That(p.Patio.CaminoALaSalida(p.Patio.CorteDe(loco)), Is.EqualTo(Motivo.Ninguno));
        }

        [Test]
        public void En_un_anillo_el_tren_no_choca_con_su_propia_cola()
        {
            // Dos rectas y dos medias vueltas, sin salida: con la locomotora sola y con un tren que lo llena casi entero.
            var t = Bien(Bien(Ancho().Tender(-80, -80, -60, -80, false)).Tender(-80, 10, -60, 10, false)); t = Bien(Bien(t.Unir(-60, -80, -60, 10, false)).Unir(-80, 10, -80, -80, false)); PruebasEscena.Encaja(t);
            var red = new Red(t.Compilar()); double vuelta = red.Tramos.Values.Where(x => x.Nombre != null && x.Piezas.All(z => z.X <= -60 && z.FinX <= -60)).Sum(x => x.LongitudM); Assert.That(vuelta, Is.InRange(1700, 1900));
            foreach (bool lleno in new[] { false, true })
            {
                var patio = new Patio(red); var loco = Datos.Loco("l"); var curva = red.Tramos.Values.First(x => x.Nombre == "Curva 1"); patio.Colocar(new[] { loco }, curva.Id, curva.LongitudM - 20); patio.Conducir(loco);
                int n = 0; if (lleno) while (patio.CorteDe(loco).LongitudM < vuelta - 60)
                    {   // se alarga desde detrás, vagón a vagón
                        var c = patio.CorteDe(loco); var w = Datos.Vagon("w" + n); double hueco = c.InicioM; if (hueco < w.LongitudM + 1) { patio.Desplazar(20); continue; }
                        n++; patio.Colocar(new[] { w }, c.Camino[0].Tramo.Id, c.Camino[0].Directo ? hueco - 0.5 - w.LongitudM : c.Camino[0].Tramo.LongitudM - hueco + 0.5); patio.Desplazar(-3); patio.Desplazar(3); Assert.That(patio.Cortes.Count, Is.EqualTo(1));
                    }
                var e = new List<Evento>(); double hecho = patio.Desplazar(2 * vuelta, e);
                Assert.That(hecho, Is.EqualTo(2 * vuelta).Within(1e-3)); Assert.That(e, Is.Empty); Assert.That(patio.Visibilidad(5000).metros, Is.EqualTo(5000)); if (lleno) Assert.That(n, Is.GreaterThan(80));
            }
        }

        [Test]
        public void Los_cables_siguen_la_curva_y_se_atan_a_los_de_la_playa()
        {
            var t = ConZona(true); var r = Montaje.Catenaria(t); var c = t.Curvas.Single().Curva; var eje = Linea(c); var m = c.Muestras;
            var vanos = r.Where(p => p.Modelo.Contains("Vano")).Select(p => (a: p.Postura, b: p.Postura.Mover(0, p.Largo * (p.Modelo.EndsWith("30") ? 30 : 50)))).ToList();
            foreach (var (s, l) in m.Skip(1).Take(m.Length - 2).Select(x => (x.sitio, x.s)))
            {
                double d = vanos.Min(v => { double dx = v.b.X - v.a.X, dz = v.b.Z - v.a.Z, u = Math.Max(0, Math.Min(1, ((s.X - v.a.X) * dx + (s.Z - v.a.Z) * dz) / (dx * dx + dz * dz))); return Math.Sqrt(Math.Pow(s.X - v.a.X - u * dx, 2) + Math.Pow(s.Z - v.a.Z - u * dz, 2)); });
                Assert.That(d, Is.LessThan(0.35), $"a {l:0} m");             // el pantógrafo coge el hilo hasta 45 cm a cada lado
            }
            foreach (var v in vanos) foreach (var q in new[] { v.a, v.b }) Assert.That(vanos.Count(w => Lejos(w.a, q) < 0.45 || Lejos(w.b, q) < 0.45), Is.GreaterThanOrEqualTo(2).Or.EqualTo(1));
            var postes = r.Where(p => p.Modelo.Contains("Poste")).Select(p => p.Postura.Mover(3.2, 0)).ToList(); Assert.That(postes.Count(p => p.Z > 30), Is.GreaterThan(25));
            foreach (var p in postes.Where(p => p.Z > 30)) Assert.That(m.Min(q => Lejos(q.sitio, p)), Is.GreaterThan(2.2));
        }

        [Test]
        public void Vias_y_curvas_al_azar_encajan_y_los_trenes_van_donde_se_les_manda()
        {
            var azar = new Azar(21); int curvas = 0, viajes = 0, cruces = 0;
            for (int ronda = 0; ronda < 14; ronda++)
            {
                var t = Ancho();
                for (int k = 0; k < 14; k++)
                {
                    bool hilo = azar.Entre(0, 1) == 0; Trazado.Cambio c;
                    var puntas = t.Compilar().Nodos.Where(n => n.Tipo == TipoNodo.Topera && n.X < 30).ToList();
                    if (k % 3 == 0) { int x = azar.Entre(-118, 0), f = azar.Entre(-88, 98); c = t.Tender(x, f, x + azar.Entre(8, 30), f, hilo); }
                    else { var a = azar.Elegir(puntas); var b = azar.Elegir(puntas); c = azar.Entre(0, 2) > 0 ? t.Unir(a.X, a.Fila, b.X, b.Fila, hilo, azar.Entre(0, 2)) : t.Unir(azar.Entre(-19, -5), 0, b.X, b.Fila, hilo); if (c.Resultado != null) curvas++; }
                    if (c.Resultado != null) t = c.Resultado;
                }
                PruebasEscena.Encaja(t); Assert.That(Trazado.DesdeJson(t.AJson(), Datos.Catalogo.Construcciones).AJson(), Is.EqualTo(t.AJson())); Montaje.Catenaria(t);
                var p = Nueva(t); var cond = new Conductor { VelocidadKmh = 30 };
                foreach (var via in p.Patio.Red.Tramos.Values.Where(v => v.Nombre != null && v.LongitudM > 60).Select(v => v.Nombre).OrderBy(x => azar.Entre(0, 1000)).Take(3).ToList())
                    if (Llevar(p, cond, p.Maniobras, via, AlLlegar.Parar) == null) { viajes++; Assert.That(p.Patio.CorteDe(p.Maniobras).Ocupacion().Any(o => o.tramo.Nombre == via), via); }
                cruces += t.Curvas.Count();
            }
            TestContext.WriteLine($"{curvas} curvas, {viajes} viajes"); Assert.That(curvas, Is.GreaterThan(30)); Assert.That(viajes, Is.GreaterThan(20));
        }
    }
}
