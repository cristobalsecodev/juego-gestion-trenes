using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>Donde una vía atraviesa otra: dónde están los cruces, y que por ellos no pasan dos trenes a la vez.</summary>
    public class PruebasCruces
    {
        static readonly TipoEvento[] Golpes = { TipoEvento.Enganche, TipoEvento.EngancheBrusco, TipoEvento.ChoqueTopera };
        static Trazado Bien(Trazado.Cambio c) { Assert.That(c.Error, Is.Null); return c.Resultado; }
        static double Lejos(Postura a, Postura b) => Math.Sqrt(Math.Pow(a.X - b.X, 2) + Math.Pow(a.Z - b.Z, 2));
        static Trazado Ancho() => Datos.Trazado(2).ConTerreno(new Trazado.Terreno { XMin = -120, XMax = 102, FilaMin = -120, FilaMax = 100 });
        static Eje EjeDe(Tramo t) => new Eje(t.Piezas.SelectMany(z => z.Esquinas).Select(e => (e.x, -e.y)));

        /// <summary>Dos líneas que no se tocan con la playa: una recta de este a oeste por la fila -60 y otra que la cruza bajando de la -100 a la -20.</summary>
        static Trazado DosLineas(int hasta = 0, bool hilo = false)
        {
            var t = Bien(Ancho().Tender(-100, -60, 60, -60, hilo)); t = Bien(Bien(t.Tender(-70, -100, -50, -100, hilo)).Tender(hasta, -20, hasta + 20, -20, hilo)); t = Bien(t.Unir(-50, -100, hasta, -20, hilo));
            return Bien(Bien(Bien(t.Renombrar(new Pieza(-90, -60, 0), "Recta")).Renombrar(new Pieza(-65, -100, 0), "Arriba")).Renombrar(new Pieza(hasta + 10, -20, 0), "Abajo"));
        }
        static Partida Nueva(Trazado t)
        {
            var p = Partida.Nueva(Datos.Catalogo, Datos.Trazado(2), 11); foreach (var c in p.Patio.Cortes.ToList()) if (!c.Vehiculos.Contains(p.Maniobras)) p.Patio.Quitar(c);
            Assert.That(p.Construir(t), Is.Null); return p;
        }
        static Tramo Via(Partida p, string nombre) => p.Patio.Red.Definicion.Tramos.Single(t => t.Nombre == nombre);
        static Vehiculo Loco(Partida p, string id, string via, double desde, int vagones = 0)
        {
            var l = Datos.Loco(id, "renfe_333", false); p.Patio.Colocar(new[] { l }.Concat(Enumerable.Range(0, vagones).Select(i => Datos.Vagon(id + i))), Via(p, via).Id, desde); return l;
        }
        static Viaje De(Partida p, Vehiculo l) => p.Patio.Viajes.FirstOrDefault(v => v.Locomotora == l);
        static bool SeMueve(Partida p, Vehiculo l) => p.Patio.EnMarcha(p.Patio.CorteDe(l));

        /// <summary>Lo cerca que están dos trenes: del borde de los vehículos de uno a los del otro, mirados desde arriba. Negativo si se tocan.</summary>
        static double Hueco(Partida p, Corte a, Corte b)
        {
            const double medio = 1.45; double menos = 1e9; var de = p.Posturas(b).SelectMany(x => x.cuerpos.Select(c => (c.Postura, largo: x.vehiculo.LongitudM / x.cuerpos.Count()))).ToList();
            foreach (var (v, cuerpos) in p.Posturas(a)) foreach (var c in cuerpos) for (double s = -0.5; s <= 0.501; s += 0.05) foreach (double lado in new[] { -medio, 0, medio })
            {
                var q = c.Postura.Mover(lado, s * v.LongitudM / cuerpos.Count());
                foreach (var (o, largo) in de)
                {
                    double r = o.Rumbo * Math.PI / 180, dx = q.X - o.X, dz = q.Z - o.Z, alo = Math.Abs(dx * Math.Sin(r) + dz * Math.Cos(r)) - largo / 2, ala = Math.Abs(dx * Math.Cos(r) - dz * Math.Sin(r)) - medio; menos = Math.Min(menos, Math.Max(alo, ala));
                }
            }
            return menos;
        }
        // Deja pasar el tiempo hasta que se cumpla algo. Ni golpes, ni dos trenes en el mismo cruce.
        static double Pasar(Partida p, Conductor c, Func<bool> hasta, double maximo = 1200, Action cadaVez = null, bool engancha = false)
        {
            for (double t = 0; ; t += 0.05)
            {
                if (hasta()) return t; Assert.That(t, Is.LessThan(maximo), "no acaba: " + string.Join(" | ", p.Patio.Viajes.Select(v => $"{v.Locomotora.Id} a {v.Donde}, {v.Espera}")));
                c.Mandar(p); Assert.That(p.Avanzar(0.05).Where(e => Golpes.Contains(e.Tipo) && !(engancha && e.Tipo == TipoEvento.Enganche)), Is.Empty); Solos(p); cadaVez?.Invoke();
            }
        }
        static void Solos(Partida p)
        {
            foreach (var x in p.Patio.Red.Definicion.Cruces) Assert.That(p.Patio.Cortes.Count(k => Encima(k, x)), Is.LessThan(2), "dos trenes en el mismo cruce");
        }
        static bool Encima(Corte c, Cruce x) => x.Una.Concat(x.Otra).Any(l => c.Ocupacion().Any(o => o.tramo == l.tramo && o.desde < l.metros + x.MargenM - 0.01 && o.hasta > l.metros - x.MargenM + 0.01));

        // ---- dónde están

        [Test]
        public void Una_travesia_es_un_cruce_y_un_desvio_no()
        {
            Assert.That(new Red(Datos.Trazado(2).Compilar()).Definicion.Cruces, Is.Empty);
            foreach (bool hilo in new[] { true, false })        // si una de las dos vías cambia de catenaria justo ahí, son dos tramos y el cruce es de los dos
            {
                var t = Bien(Bien(Bien(Ancho().Tender(30, -60, 40, -60, true)).Tender(40, -60, 50, -60, hilo)).Tender(37, -61, 43, -59, false)); var red = new Red(t.Compilar()); var x = red.Definicion.Cruces.Single();
                Assert.That(x.Una.Count, Is.EqualTo(hilo ? 1 : 2)); Assert.That(x.Otra.Count, Is.EqualTo(1)); Assert.That(x.AnguloGrados, Is.EqualTo(Eje.GiroGrados).Within(1e-6)); Assert.That(x.MargenM, Is.EqualTo(8));
                var aqui = new Postura(40 * 13.5, 60 * 4.5, 0); Assert.That(Lejos(x.PorUna, aqui), Is.LessThan(1e-3)); Assert.That(Lejos(x.PorOtra, aqui), Is.LessThan(1e-3));
            }
        }

        [Test]
        public void Los_de_las_curvas_estan_donde_se_cortan_las_vias_de_verdad()
        {
            var azar = new Azar(5); int cruces = 0, curvas = 0;
            for (int i = 0; i < 60; i++)
            {
                var t = Bien(Bien(Ancho().Tender(-100, -60, 20, -60, false)).Tender(-100, -80, 20, -80, false));
                for (int k = 0; k < 3; k++) if (t.Unir(azar.Entre(-90, 0), azar.Entre(0, 1) == 0 ? -80 : -60, azar.Entre(-90, 0), azar.Entre(-110, -20), false, azar.Entre(0, 2)) is var c && c.Error == null) t = c.Resultado;
                var red = new Red(t.Compilar()); curvas += t.Curvas.Count(); var ejes = red.Definicion.Tramos.ToDictionary(x => x, EjeDe);
                foreach (var x in red.Definicion.Cruces)
                {
                    cruces++; Assert.That(Lejos(x.PorUna, x.PorOtra), Is.LessThan(0.01)); Assert.That(x.AnguloGrados, Is.GreaterThan(20)); Assert.That(x.MargenM, Is.InRange(1.7, 8));
                    foreach (var (tramo, metros) in x.Una) Assert.That(Lejos(ejes[tramo].En(metros), x.PorUna), Is.LessThan(0.5)); foreach (var (tramo, metros) in x.Otra) Assert.That(Lejos(ejes[tramo].En(metros), x.PorOtra), Is.LessThan(0.5));
                }
                // No falta ninguno: se recorren las curvas de metro en metro y se mira cuándo cambian de lado de cada una de las dos rectas.
                foreach (var z in t.Curvas)
                {
                    var m = z.Curva.Muestras; var tramo = red.Definicion.Tramos.Single(q => q.Piezas.Contains(z));
                    foreach (int fila in new[] { -60, -80 })
                    {
                        int pasa = 0; for (int j = 1; j < m.Length; j++) if (m[j].s > 20 && m[j].s < z.LargoM - 20 && (m[j].sitio.Z + fila * 4.5) * (m[j - 1].sitio.Z + fila * 4.5) < 0 && m[j].sitio.X > -100 * 13.5 && m[j].sitio.X < 20 * 13.5) pasa++;
                        int hay = red.Definicion.Cruces.Count(x => x.Una.Concat(x.Otra).Any(l => l.tramo == tramo && l.metros > 20 && l.metros < z.LargoM - 20) && x.Una.Concat(x.Otra).Any(l => l.tramo.Piezas[0].Curva == null && l.tramo.Piezas[0].Fila == fila) && Math.Abs(x.PorUna.Z + fila * 4.5) < 0.5);
                        Assert.That(hay, Is.EqualTo(pasa), z.Curva.Clave + " con la fila " + fila);
                    }
                }
            }
            Assert.That(curvas, Is.GreaterThan(80)); Assert.That(cruces, Is.GreaterThan(60));
        }

        [Test]
        public void Cada_cruce_lleva_su_modelo_y_casa_con_las_vias()
        {
            var azar = new Azar(12); int todos = 0, con = 0; var angulos = new HashSet<string>();
            for (int i = 0; i < 24; i++)
            {
                var t = Bien(Bien(Ancho().Tender(-100, -60, 20, -60, false)).Tender(-100, -80, 20, -80, i % 2 == 0));
                for (int k = 0; k < 3; k++) if (t.Unir(azar.Entre(-90, 0), azar.Entre(0, 1) == 0 ? -80 : -60, azar.Entre(-90, 0), azar.Entre(-110, -20), k == 0, azar.Entre(0, 2)) is var c && c.Error == null) t = c.Resultado;
                PruebasEscena.Encaja(t); var puestos = Montaje.Via(t).Where(m => m.Una != null).ToList(); todos += t.Compilar().Cruces.Count(x => x.AnguloGrados > 23.5); con += puestos.Count; angulos.UnionWith(puestos.Select(m => m.Modelo));
            }
            TestContext.WriteLine($"{con} de {todos}"); Assert.That(todos, Is.GreaterThan(80)); Assert.That(con, Is.GreaterThan(todos * 0.9)); Assert.That(angulos.Count, Is.EqualTo(4));
        }

        [Test]
        public void En_vias_paralelas_un_cruce_casa_con_el_siguiente()
        {
            var t = DosLineas(); for (int f = -61; f > -64; f--) t = Bien(t.Tender(-100, f, 60, f, true)); PruebasEscena.Encaja(t);
            Assert.That(Montaje.Via(t).Count(m => m.Una != null), Is.EqualTo(4));
        }

        [Test]
        public void Al_margen_de_un_cruce_se_cabe_sin_tocar_al_que_pasa()
        {
            foreach (int hasta in new[] { -20, -15, -10, 0, 10, 20 })         // de 87 a 24 grados
            {
                var p = Nueva(DosLineas(hasta)); var x = p.Patio.Red.Definicion.Cruces.Single(); var (recta, metros) = x.Una.Concat(x.Otra).First(l => l.tramo.Nombre == "Recta"); var (curva, mc) = x.Una.Concat(x.Otra).First(l => l.tramo.Nombre != "Recta");
                var espera = p.Patio.Colocar(new[] { Datos.Vagon("a") }, recta.Id, metros + x.MargenM); double largo = espera.LongitudM; Assert.That(p.Patio.Ocupado(x), Is.False);
                for (double s = mc - 30; s < mc + 30; s += 1) { Assert.That(p.Patio.Libre(curva.Id, s, s + largo)); var pasa = p.Patio.Colocar(new[] { Datos.Vagon("b") }, curva.Id, s); Assert.That(Hueco(p, espera, pasa), Is.GreaterThan(0.1), $"{x.AnguloGrados:0} grados"); p.Patio.Quitar(pasa); }
                p.Patio.Quitar(espera); p.Patio.Colocar(new[] { Datos.Vagon("c") }, recta.Id, metros + x.MargenM - 0.5); Assert.That(p.Patio.Ocupado(x)); Assert.That(p.Patio.Libre(curva.Id, mc - 5, mc + 5), Is.False); Assert.That(p.Patio.Libre(curva.Id, mc + x.MargenM + 0.1, mc + 30));
            }
        }

        // ---- trenes que van solos

        [Test]
        public void Uno_espera_ante_el_cruce_a_que_pase_el_otro()
        {
            foreach (double velocidad in new[] { 30.0, 60, 100 })
            {
                var p = Nueva(DosLineas()); var x = p.Patio.Red.Definicion.Cruces.Single(); double mr = x.Una.Concat(x.Otra).First(l => l.tramo.Nombre == "Recta").metros; var c = new Conductor { VelocidadKmh = velocidad };
                // Los dos, casi a la misma distancia del cruce.
                var a = Loco(p, "A", "Arriba", 150, 3); double lejos = Via(p, "Arriba").LongitudM - 150 + x.Una.Concat(x.Otra).First(l => l.tramo.Nombre != "Recta").metros; var b = Loco(p, "B", "Recta", mr - lejos, 3); p.Patio.Colocar(new[] { Datos.Vagon("tope") }, Via(p, "Recta").Id, 1500);
                Assert.That(c.Enviar(p, a, Via(p, "Abajo").Id, AlLlegar.Parar), Is.Null); var recta = Via(p, "Recta"); Assert.That(c.Enviar(p, b, recta.Id, AlLlegar.Enganchar), Is.Null); bool alaVez = false; double cerca = 1e9; string espera = null;
                Pasar(p, c, () => !p.Patio.Viajes.Any(), cadaVez: () =>
                {
                    alaVez |= SeMueve(p, a) && SeMueve(p, b); cerca = Math.Min(cerca, Hueco(p, p.Patio.CorteDe(a), p.Patio.CorteDe(b)));
                    foreach (var l in new[] { a, b }) if (De(p, l)?.Espera is string e) { espera = e; if (!SeMueve(p, l)) { var t = p.Patio.CorteDe(l).Ocupacion().ToList(); double hastaEl = l == b ? mr - t.Max(o => o.hasta) : 15; Assert.That(hastaEl, Is.InRange(x.MargenM, x.MargenM + 12)); } }
                }, engancha: true);
                Assert.That(alaVez, "salen los dos sin esperarse"); Assert.That(espera, Does.StartWith("Espera en el cruce a que pase la Renfe 333")); Assert.That(cerca, Is.InRange(0.2, 30)); Assert.That(c.AvisoMal, Is.False, c.Aviso);
            }
        }

        [Test]
        public void El_cruce_se_guarda_al_acercarse_y_se_suelta_al_pasar()
        {
            var p = Nueva(DosLineas()); var x = p.Patio.Red.Definicion.Cruces.Single(); var c = new Conductor { VelocidadKmh = 40 }; var a = Loco(p, "A", "Arriba", 60, 3); Assert.That(c.Enviar(p, a, Via(p, "Abajo").Id, AlLlegar.Parar), Is.Null);
            double desde = -1, hasta = -1, entra = -1, sale = -1; double Andado() => p.Patio.Marchas.Single(m => m.Locomotora == a).RecorridoM;
            Pasar(p, c, () => De(p, a) == null, cadaVez: () =>
            {
                if (De(p, a) == null) return; bool suyo = p.Patio.ReservadoPor(x) == a, encima = p.Patio.Ocupado(x); Assert.That(suyo || !encima); double m = Andado();
                if (suyo && desde < 0) desde = m; if (suyo) hasta = m; if (encima && entra < 0) entra = m; if (encima) sale = m;
            });
            Assert.That(entra - desde, Is.InRange(20, 400), "no lo pide desde el principio"); Assert.That(hasta - sale, Is.LessThan(2)); Assert.That(sale - entra, Is.GreaterThan(70));
        }

        [Test]
        public void No_se_para_encima_si_tiene_sitio_antes_o_despues()
        {
            // Una vía de 351 m con el cruce en distintos sitios, y se llega a ella por un lado o por el otro. El tren mide unos 77 m.
            foreach (int x0 in new[] { -49, -47, -45, -43, -38, -33, -30, -28 }) foreach (bool porLaDerecha in new[] { false, true })
            {
                var t = DosLineas(); t = Bien(Bien(t.Levantar(-100, -60, x0, -60)).Levantar(x0 + 26, -60, 60, -60)); int de = porLaDerecha ? x0 + 26 : x0 - 10; t = Bien(t.Tender(de, -60, de + 10, -60, true)); t = Bien(Bien(t.Renombrar(new Pieza(x0 + 1, -60, 0), "Corta")).Renombrar(new Pieza(de + 5, -60, 0), "Otra"));
                var p = Nueva(t); var c = new Conductor(); var x = p.Patio.Red.Definicion.Cruces.Single(); var l = Loco(p, "L", "Otra", 5, 3); Assert.That(c.Enviar(p, l, Via(p, "Corta").Id, AlLlegar.Parar), Is.Null); Pasar(p, c, () => De(p, l) == null);
                Assert.That(p.Patio.CorteDe(l).Ocupacion().Single().tramo.Nombre, Is.EqualTo("Corta")); Assert.That(p.Patio.Ocupado(x), Is.False, $"la vía empieza en {x0}");
            }
        }

        [Test]
        public void Con_vagones_encima_se_espera_a_que_los_quiten()
        {
            var p = Nueva(DosLineas()); var x = p.Patio.Red.Definicion.Cruces.Single(); var c = new Conductor { VelocidadKmh = 60 }; double mr = x.Una.Concat(x.Otra).First(l => l.tramo.Nombre == "Recta").metros;
            var a = Loco(p, "A", "Arriba", 60, 2); var estorbo = p.Patio.Colocar(new[] { Datos.Vagon("e") }, Via(p, "Recta").Id, mr - 5); string abajo = Via(p, "Abajo").Id;
            Assert.That(c.Enviar(p, a, abajo, AlLlegar.Parar), Does.Contain("hay vehículos en medio")); Assert.That(c.PodriaEsperar); Assert.That(c.Enviar(p, a, abajo, AlLlegar.Parar, true), Is.Null);
            for (int i = 0; i < 400; i++) { c.Mandar(p); p.Avanzar(0.05); } Assert.That(De(p, a).Espera, Does.Contain("Espera a que quites")); Assert.That(SeMueve(p, a), Is.False);
            p.Patio.Quitar(estorbo); double andado = 0; Pasar(p, c, () => (andado = p.Patio.Marchas.Single(m => m.Locomotora == a).RecorridoM) > 200);
            // Ya en camino, alguien deja otro encima: se para antes y vuelve a esperar.
            var otro = p.Patio.Colocar(new[] { Datos.Vagon("o") }, Via(p, "Recta").Id, mr - 5); for (int i = 0; i < 2400; i++) { c.Mandar(p); Assert.That(p.Avanzar(0.05), Is.Empty); Solos(p); }
            Assert.That(SeMueve(p, a), Is.False); Assert.That(De(p, a).Espera, Does.Contain("Espera a que quites")); p.Patio.Quitar(otro); Pasar(p, c, () => De(p, a) == null); Assert.That(c.AvisoMal, Is.False, c.Aviso);
            Assert.That(p.Patio.CorteDe(a).Ocupacion().Single().tramo.Id, Is.EqualTo(abajo));
        }

        [Test]
        public void No_se_engancha_nada_a_traves_de_un_cruce_ocupado()
        {
            var p = Nueva(DosLineas()); var x = p.Patio.Red.Definicion.Cruces.Single(); var c = new Conductor { VelocidadKmh = 60 }; var recta = x.Una.Concat(x.Otra).First(l => l.tramo.Nombre == "Recta"); var curva = x.Una.Concat(x.Otra).First(l => l.tramo.Nombre != "Recta");
            var b = Loco(p, "B", "Recta", 100, 1); p.Patio.Colocar(new[] { Datos.Vagon("v") }, recta.tramo.Id, recta.metros + 60); var estorbo = p.Patio.Colocar(new[] { Datos.Vagon("e") }, curva.tramo.Id, curva.metros - 6);
            Assert.That(c.Enviar(p, b, recta.tramo.Id, AlLlegar.Enganchar), Does.Contain("hay vehículos en medio")); p.Patio.Quitar(estorbo); Assert.That(c.Enviar(p, b, recta.tramo.Id, AlLlegar.Enganchar), Is.Null);
            for (double t = 0; De(p, b) != null; t += 0.05) { Assert.That(t, Is.LessThan(600)); c.Mandar(p); p.Avanzar(0.05); } Assert.That(p.Patio.CorteDe(b).Vehiculos.Count, Is.EqualTo(3));
        }

        [Test]
        public void Repiten_viajes_por_lineas_que_se_cruzan_dos_veces_sin_atascarse()
        {
            // Dos curvas que cruzan la recta: una de ida, y otra que vuelve. Tres trenes sin parar, cada uno por la suya, y ninguno se queda esperando para siempre.
            var t = DosLineas(); t = Bien(Bien(t.Tender(20, -100, 40, -100, false)).Tender(-60, -20, -40, -20, false)); t = Bien(t.Unir(20, -100, -40, -20, false)); t = Bien(Bien(t.Renombrar(new Pieza(30, -100, 0), "Noreste")).Renombrar(new Pieza(-50, -20, 0), "Suroeste"));
            t = Bien(Bien(t.Tender(-100, -60, -110, -60, true)).Tender(60, -60, 70, -60, true)); t = Bien(Bien(t.Renombrar(new Pieza(-105, -60, 0), "Oeste")).Renombrar(new Pieza(65, -60, 0), "Este"));
            var p = Nueva(t); Assert.That(p.Patio.Red.Definicion.Cruces.Count, Is.EqualTo(3), "la recta con cada curva, y las dos curvas entre ellas"); var c = new Conductor { VelocidadKmh = 60 }; int esperas = 0;
            var trenes = new[] { (Loco(p, "A", "Arriba", 60, 4), "Arriba", "Abajo"), (Loco(p, "B", "Noreste", 60, 4), "Suroeste", "Noreste"), (Loco(p, "C", "Recta", 100, 6), "Este", "Oeste") };
            foreach (var (l, una, otra) in trenes) Assert.That(c.Repetir(p, l, new[] { new Parada(Via(p, una), AlLlegar.Parar), new Parada(Via(p, otra), AlLlegar.Parar) }), Is.Null);
            Pasar(p, c, () => trenes.All(x => p.RecorridoDe(x.Item1).Vueltas >= 4), 6000, () => { if (p.Patio.Viajes.Any(v => v.Espera?.StartsWith("Espera en el cruce") == true)) esperas++; }); Assert.That(esperas, Is.GreaterThan(20)); Assert.That(c.AvisoMal, Is.False, c.Aviso);
        }

        // ---- el que lleva el jugador

        [Test]
        public void El_jugador_espera_al_que_va_solo_y_sigue_cuando_ha_pasado()
        {
            var p = Nueva(DosLineas()); var x = p.Patio.Red.Definicion.Cruces.Single(); double mr = x.Una.Concat(x.Otra).First(l => l.tramo.Nombre == "Recta").metros; var c = new Conductor { VelocidadKmh = 30 };
            var a = Loco(p, "A", "Arriba", 150, 3); var b = Loco(p, "B", "Recta", mr - 390, 2); Assert.That(c.Enviar(p, a, Via(p, "Abajo").Id, AlLlegar.Parar), Is.Null); p.Patio.Conducir(b); c.Hacia = 1; bool cede = false;
            Pasar(p, c, () => p.Patio.CorteDe(b).Ocupacion().Min(o => o.desde) > mr + x.MargenM, cadaVez: () => { if (c.Cede == null) return; cede = true; Assert.That(c.Cede, Is.EqualTo(a)); if (!SeMueve(p, b)) Assert.That(mr - p.Patio.CorteDe(b).Ocupacion().Max(o => o.hasta), Is.InRange(x.MargenM + 15, x.MargenM + 40)); });
            Assert.That(cede); Assert.That(c.Hacia, Is.EqualTo(1));
        }

        [Test]
        public void El_jugador_se_para_ante_un_vagon_y_sin_ayuda_se_da_un_golpe()
        {
            foreach (bool ayuda in new[] { true, false })
            {
                var p = Nueva(DosLineas()); var x = p.Patio.Red.Definicion.Cruces.Single(); double mr = x.Una.Concat(x.Otra).First(l => l.tramo.Nombre == "Recta").metros; var curva = x.Una.Concat(x.Otra).First(l => l.tramo.Nombre != "Recta");
                var b = Loco(p, "B", "Recta", mr - 200); var estorbo = p.Patio.Colocar(new[] { Datos.Vagon("e") }, curva.tramo.Id, curva.metros - 6); p.Patio.Conducir(b); var c = new Conductor { Ayuda = ayuda, Hacia = 1, VelocidadKmh = 30 }; var eventos = new List<Evento>();
                for (int i = 0; i < 1200 && eventos.Count == 0; i++) { c.Mandar(p); eventos.AddRange(p.Avanzar(0.05)); Solos(p); } double falta = mr - x.MargenM - p.Patio.CorteDe(b).Ocupacion().Max(o => o.hasta);
                if (!ayuda) { Assert.That(eventos.Single().Tipo, Is.EqualTo(TipoEvento.ChoqueTopera)); Assert.That(eventos.Single().Motivo, Is.EqualTo(Motivo.Cruce)); Assert.That(falta, Is.EqualTo(0).Within(0.01)); Assert.That(p.GolpesEnEstePedido, Is.EqualTo(1)); continue; }
                Assert.That(eventos, Is.Empty); Assert.That(c.AnteCruce); Assert.That(p.Patio.Visibilidad().motivo, Is.EqualTo(Motivo.Cruce)); Assert.That(falta, Is.InRange(1, 3)); p.Patio.Quitar(estorbo);
                for (int i = 0; i < 1200; i++) { c.Mandar(p); p.Avanzar(0.05); } Assert.That(p.Patio.CorteDe(b).Ocupacion().Min(o => o.desde), Is.GreaterThan(mr), "sigue solo, sin volver a pulsar");
            }
        }

        [Test]
        public void Si_ya_estaban_dos_encima_en_una_partida_de_antes_pueden_salir()
        {
            var p = Nueva(DosLineas()); var x = p.Patio.Red.Definicion.Cruces.Single(); double mr = x.Una.Concat(x.Otra).First(l => l.tramo.Nombre == "Recta").metros; var curva = x.Una.Concat(x.Otra).First(l => l.tramo.Nombre != "Recta");
            var a = Loco(p, "A", "Recta", mr - 10); string json = p.Guardar(); p.Patio.Quitar(p.Patio.CorteDe(a)); var b = Datos.Loco("B", "renfe_333", false); p.Patio.Colocar(new[] { b }, curva.tramo.Id, curva.metros - 10);
            // Se juntan los dos guardados: cada uno por su lado sí se puede.
            var uno = Newtonsoft.Json.Linq.JObject.Parse(json); var dos = Newtonsoft.Json.Linq.JObject.Parse(p.Guardar()); ((Newtonsoft.Json.Linq.JArray)uno["cortes"]).Add(((Newtonsoft.Json.Linq.JArray)dos["cortes"]).Last);
            var q = Partida.Cargar(Datos.Catalogo, uno.ToString()); a = q.Patio.Vehiculos.Single(v => v.Id == "A"); b = q.Patio.Vehiculos.Single(v => v.Id == "B"); x = q.Patio.Red.Definicion.Cruces.Single(); Assert.That(q.Patio.Cortes.Count(k => Encima(k, x)), Is.EqualTo(2));
            var c = new Conductor(); Assert.That(c.Enviar(q, b, Via(q, "Abajo").Id, AlLlegar.Parar), Is.Null); for (double t = 0; De(q, b) != null; t += 0.05) { Assert.That(t, Is.LessThan(600), De(q, b)?.Espera); c.Mandar(q); Assert.That(q.Avanzar(0.05), Is.Empty); }
            Assert.That(q.Patio.CorteDe(b).Ocupacion().Single().tramo.Nombre, Is.EqualTo("Abajo")); q.Patio.Conducir(a); c.Hacia = 1; c.Llevar(q, a); c.Hacia = 1; for (int i = 0; i < 600; i++) { c.Mandar(q); q.Avanzar(0.05); } Assert.That(Encima(q.Patio.CorteDe(a), x), Is.False);
        }

        [Test]
        public void Al_hacer_un_cruce_nuevo_en_el_camino_de_un_tren_tambien_lo_guarda()
        {
            var p = Nueva(Bien(Bien(Ancho().Tender(-100, -60, 60, -60, false)).Renombrar(new Pieza(-90, -60, 0), "Recta"))); var c = new Conductor { VelocidadKmh = 40 }; var b = Loco(p, "B", "Recta", 100, 2); p.Patio.Colocar(new[] { Datos.Vagon("tope") }, Via(p, "Recta").Id, 1900);
            Assert.That(c.Enviar(p, b, Via(p, "Recta").Id, AlLlegar.Enganchar), Is.Null); for (int i = 0; i < 300; i++) { c.Mandar(p); p.Avanzar(0.05); } Assert.That(SeMueve(p, b));
            Assert.That(p.Construir(DosLineas()), Is.Null); var x = p.Patio.Red.Definicion.Cruces.Single(); bool suyo = false; int n = 0;
            for (double t = 0; De(p, b) != null; t += 0.05) { Assert.That(t, Is.LessThan(600)); c.Mandar(p); p.Avanzar(0.05); bool encima = p.Patio.Ocupado(x); if (encima) n++; suyo |= p.Patio.ReservadoPor(x) == b; Assert.That(!encima || p.Patio.ReservadoPor(x) == b); }
            Assert.That(suyo); Assert.That(n, Is.GreaterThan(50));
        }
    }
}
