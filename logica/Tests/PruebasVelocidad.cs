using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>Los trenes que pueden pasan de 60 km/h en las rectas largas de un mundo, y en lo demás no.</summary>
    public class PruebasVelocidad
    {
        static readonly Catalogo Cat = Datos.Catalogo;
        static Trazado Bien(Trazado.Cambio c) { Assert.That(c.Error, Is.Null); return c.Resultado; }
        static List<Vehiculo> Tren(string id, string letra = "V")
        {
            var f = Cat.TrenesViajeros.First(x => x.Id == id); int n = 0;
            return new[] { Vehiculo.Nueva(letra, f.Unidad != null ? Cat.Unidades[f.Unidad] : Cat.Locomotoras[f.Locomotora], false) }.Concat(f.Coches.Select(c => Vehiculo.SinCarga(letra + ++n, Cat.Remolque(c)))).ToList();
        }

        /// <summary>Un mapa llano y grande con una recta de lado a lado y, a continuación, una curva que vuelve por debajo en otra recta.</summary>
        static (Partida p, Tramo recta, Tramo curva, Tramo vuelta) Mundo_con_rectas(bool hilo = true, int alaIzquierda = 4)
        {
            for (ulong s = 1; ; s++)
            {
                var (m, t) = Mundo.Inventar(Cat, Datos.Trazado(2), new[] { "monte" }, "grande", s, 0); var l = t.Limites; int x0 = l.XMin + alaIzquierda, x1 = l.XMax - 45;
                for (int fila = l.FilaMin + 6; fila < l.FilaMax - 110; fila += 4)
                {
                    var c = t.Tender(x0, fila, x1, fila, hilo); if (c.Error != null) continue; c = c.Resultado.Tender(x0, fila + 100, x1, fila + 100, hilo); if (c.Error != null) continue;
                    c = c.Resultado.Unir(x1, fila, x1, fila + 100, hilo); if (c.Error != null) continue; var u = Bien(Bien(c.Resultado.Renombrar(new Pieza(x0 + 9, fila, 0), "Ida")).Renombrar(new Pieza(x0 + 9, fila + 100, 0), "Vuelta"));
                    var p = Partida.Nueva(Cat, u, s, mundo: m); var red = p.Patio.Red.Tramos.Values; return (p, red.Single(x => x.Nombre == "Ida"), red.Single(x => x.Piezas[0].Curva != null && !x.Id.StartsWith("via_")), red.Single(x => x.Nombre == "Vuelta"));
                }
            }
        }

        // Si alguna parte del tren va por donde la vía gira: en un arco, o donde cambia de inclinación, que es otro arco de unos 10 m a cada lado.
        static bool Gira(Corte c)
        {
            double cola = c.InicioM, cabeza = cola + c.LongitudM, s = 0; int? antes = null; bool Pisa(double a, double b) => a < cabeza - 0.01 && b > cola + 0.01;
            foreach (var paso in c.Camino)
                foreach (var z in paso.Directo ? paso.Tramo.Piezas : paso.Tramo.Piezas.Reverse())
                {
                    if (z.Curva == null) { if (antes != null && antes != z.Baja && Pisa(s - 10.4, s + 10.4)) return true; antes = z.Baja; }
                    else { foreach (var x in z.Curva.Trechos) { double a = paso.Directo ? x.DesdeM : z.LargoM - x.DesdeM - x.LargoM; if (x.Giro != 0 && Pisa(s + a, s + a + x.LargoM)) return true; } antes = paso.Directo ? z.Curva.HastaBaja : z.Curva.Baja; }
                    s += z.LargoM;
                }
            return false;
        }

        /// <summary>Hace pasar el tiempo hasta que se cumpla algo. Ningún tren va nunca a más de 60 km/h donde gira, ni a más de lo que puede el más lento de los suyos. Devuelve a cuánto ha llegado a ir el primero.</summary>
        static (double maxima, double enCurva, List<Evento> eventos) Pasar(Partida p, Conductor c, Vehiculo quien, Func<bool> hasta, double maximo = 900)
        {
            double maxima = 0, enCurva = 0; var eventos = new List<Evento>();
            for (double t = 0; !hasta(); t += 0.05)
            {
                Assert.That(t, Is.LessThan(maximo), $"no acaba: {c.Aviso} // {string.Join(" | ", p.Patio.Cortes)}"); c.Mandar(p); eventos.AddRange(p.Avanzar(0.05));
                foreach (var m in p.Patio.Marchas.Where(m => m.VelocidadMs > 0))
                {
                    var tren = p.Patio.CorteDe(m.Locomotora); double v = m.VelocidadMs * 3.6; Assert.That(v, Is.LessThanOrEqualTo(tren.Vehiculos.Min(x => x.VelocidadMaxKmh) + 1e-6));
                    bool gira = Gira(tren); if (gira) Assert.That(v, Is.LessThan(60.2), tren.ToString()); if (m.Locomotora != quien) continue; maxima = Math.Max(maxima, v); if (gira) enCurva = Math.Max(enCurva, v);
                }
            }
            return (maxima, enCurva, eventos);
        }
        /// <summary>Lo que le queda para acabar la vía en la que tiene la cabeza.</summary>
        static double Delante(Partida p, Vehiculo l) { var c = p.Patio.CorteDe(l); return c.Camino.Sum(x => x.Tramo.LongitudM) - c.InicioM - c.LongitudM; }
        static double Va(Partida p, Vehiculo l) => 3.6 * (p.Patio.Marchas.FirstOrDefault(m => m.Locomotora == l)?.VelocidadMs ?? 0);

        [TestCase("ave_103", 155), TestCase("ave_100", 145), TestCase("talgo", 120), TestCase("ferrobus", 80), TestCase("camello", 100)]
        public void Un_tren_corre_en_las_rectas_y_pasa_la_curva_a_60(string tipo, double llegaA)
        {
            var (p, ida, curva, vuelta) = Mundo_con_rectas(); var tren = Tren(tipo); p.Patio.Colocar(tren, ida.Id, 30); var c = new Conductor { VelocidadKmh = 160 };
            Assert.That(c.Enviar(p, tren[0], vuelta.Id, AlLlegar.Parar), Is.Null); var (maxima, enCurva, eventos) = Pasar(p, c, tren[0], () => !p.Patio.Viajes.Any()); TestContext.WriteLine($"{tipo}: {maxima:0.0} km/h, en la curva {enCurva:0.00}");
            Assert.That(maxima, Is.InRange(llegaA, 160.01)); Assert.That(enCurva, Is.InRange(59, 60.2)); Assert.That(eventos, Is.Empty); Assert.That(c.AvisoMal, Is.False, c.Aviso);
            var fin = p.Patio.CorteDe(tren[0]); Assert.That(fin.Camino.Single().Tramo, Is.EqualTo(vuelta)); Assert.That(Delante(p, tren[0]), Is.InRange(2, 2.5), "se para al fondo");
            // Y si se le pide menos, va a menos.
            c.VelocidadKmh = 60; Assert.That(c.Enviar(p, tren[0], ida.Id, AlLlegar.Parar), Is.Null); Assert.That(Pasar(p, c, tren[0], () => !p.Patio.Viajes.Any()).maxima, Is.InRange(59, 60.01));
        }

        [TestCase("renfe_333", "renfe_tt5", 100), TestCase("renfe_333", "renfe_dv", 80), TestCase("renfe_333", "renfe_jj2", 120), TestCase("renfe_303", "renfe_jj2", 45)]
        public void Un_tren_no_pasa_de_lo_que_aguanta_el_mas_lento_de_los_suyos(string locomotora, string vagon, double limite)
        {
            var (p, ida, curva, vuelta) = Mundo_con_rectas(false); var l = Datos.Loco("L", locomotora, false); p.Patio.Colocar(new[] { l }.Concat(Enumerable.Range(0, 3).Select(i => Vehiculo.SinCarga("w" + i, Cat.Vagones[vagon]))), ida.Id, 30);
            var c = new Conductor { VelocidadKmh = 160 }; Assert.That(c.Enviar(p, l, vuelta.Id, AlLlegar.Parar), Is.Null); Assert.That(Pasar(p, c, l, () => !p.Patio.Viajes.Any(), 1500).maxima, Is.InRange(limite - 1, limite + 0.01)); Assert.That(c.AvisoMal, Is.False, c.Aviso);
        }

        [Test]
        public void A_mano_se_llega_despacio_a_lo_que_haya_delante_por_deprisa_que_se_vaya([Values(30, 60, 160)] double velocidad, [Values("ave_103", "estrella")] string tipo)
        {
            var (p, ida, _, _) = Mundo_con_rectas(); var tren = Tren(tipo); p.Patio.Colocar(tren, ida.Id, 30); p.Patio.Colocar(new[] { Datos.Vagon("parado") }, ida.Id, 3300); p.Patio.Conducir(tren[0]); var c = new Conductor { VelocidadKmh = velocidad, Hacia = 1 };
            var (maxima, _, eventos) = Pasar(p, c, tren[0], () => p.Patio.CorteDe(tren[0]).Vehiculos.Any(v => v.Id == "parado")); Assert.That(eventos.Select(e => e.Tipo), Is.EqualTo(new[] { TipoEvento.Enganche })); Assert.That(maxima, Is.GreaterThan(Math.Min(velocidad, 100) - 1));
        }

        [Test]
        public void Las_curvas_se_respetan_tambien_a_mano_y_sin_ayuda()
        {
            var (p, ida, curva, vuelta) = Mundo_con_rectas(); var tren = Tren("ave_103"); p.Patio.Colocar(tren, ida.Id, 30); p.Patio.Conducir(tren[0]); var c = new Conductor { VelocidadKmh = 160, Hacia = 1, Ayuda = false };
            var (maxima, enCurva, _) = Pasar(p, c, tren[0], () => p.Patio.CorteDe(tren[0]).Camino.All(x => x.Tramo == vuelta)); Assert.That((maxima, enCurva), Is.EqualTo((160.0, 60.0)).Within(0.2));
            // Al fondo, sin ayuda, nadie frena por él.
            Assert.That(Pasar(p, c, tren[0], () => Va(p, tren[0]) == 0).eventos.Single().Tipo, Is.EqualTo(TipoEvento.ChoqueTopera));
        }

        [Test]
        public void Para_en_el_anden_viniendo_deprisa([Values] bool solo, [Values("ave_103", "ferrobus")] string tipo)
        {
            var (p, ida, _, _) = Mundo_con_rectas(); var t = Bien(p.Trazado.PonerObjeto("apeadero", ida.Piezas[230].X, ida.Piezas[0].Fila, false)); Assert.That(p.Construir(t), Is.Null); ida = p.Patio.Red.Tramos[ida.Id]; var e = p.Estaciones.Single();
            var tren = Tren(tipo); p.Patio.Colocar(tren, ida.Id, 30); p.Patio.Conducir(tren[0]); var c = new Conductor { VelocidadKmh = 160 }; if (solo) Assert.That(c.Enviar(p, tren[0], e), Is.Null); else c.Hacia = 1;
            double maxima = Pasar(p, c, tren[0], () => c.EnSitio && Va(p, tren[0]) == 0 || solo && !p.Patio.Viajes.Any()).maxima; Assert.That(maxima, Is.GreaterThan(tipo == "ave_103" ? 135 : 80)); Assert.That(p.EnEstacion(p.Patio.CorteDe(tren[0])), Is.EqualTo(e));
            var corte = p.Patio.CorteDe(tren[0]); var (desde, hasta) = e.Anden.Value; double centro = ida.Piezas[0].X * Trazado.CeldaM + corte.InicioM + corte.LongitudM / 2; Assert.That(centro, Is.EqualTo(e.Edificio.X * Trazado.CeldaM + (desde + hasta) / 2).Within(1));
        }

        [Test]
        public void El_que_lleva_el_jugador_espera_a_tiempo_antes_de_una_via_reservada()
        {
            var (p, ida, _, _) = Mundo_con_rectas(); int x = ida.Piezas[ida.Piezas.Count * 7 / 10].X, fila = ida.Piezas[0].Fila; var t = Bien(p.Trazado.Tender(x, fila, x - 60, fila + 8, true)); Assert.That(p.Construir(Bien(t.Renombrar(new Pieza(x - 55, fila + 8, 0), "Lado"))), Is.Null); var red = p.Patio.Red.Tramos.Values;
            var antes = red.Single(v => v.Nombre == "Ida"); var despues = p.Patio.Red.Definicion.Tramos.Single(v => v.Piezas.Contains(new Pieza(x + 30, fila, 0))); var lado = red.Single(v => v.Nombre == "Lado"); if (despues.Nombre == null) Assert.Fail("sin nombre");
            Assert.That(antes.Rectas.Concat(despues.Rectas).Sum(r => r.hasta - r.desde), Is.EqualTo(antes.LongitudM + despues.LongitudM - 20.25).Within(0.1), "un desvío no corta la recta"); Assert.That(lado.Rectas, Is.Empty);
            var ave = Tren("ave_103"); p.Patio.Colocar(ave, antes.Id, 30); var otro = Datos.Loco("O", "renfe_303", false); p.Patio.Colocar(new[] { otro, Datos.Vagon("a"), Datos.Vagon("b") }, lado.Id, 5); var c = new Conductor { VelocidadKmh = 5 };
            Assert.That(c.Enviar(p, otro, despues.Id, AlLlegar.Parar), Is.Null); Assert.That(p.Patio.Conducir(ave[0])); c.VelocidadKmh = 160; c.Hacia = 1; double maxima = Pasar(p, c, ave[0], () => c.Cede == otro && Va(p, ave[0]) == 0).maxima;
            Assert.That(maxima, Is.GreaterThan(130)); var corte = p.Patio.CorteDe(ave[0]); Assert.That(corte.Camino.Single().Tramo, Is.EqualTo(antes)); Assert.That(Delante(p, ave[0]), Is.InRange(38, 60), "antes de la señal");
        }

        [Test]
        public void Si_se_cambia_la_aguja_delante_de_un_tren_que_corre_frena_de_apuro()
        {
            var (p, ida, _, _) = Mundo_con_rectas(); int x = ida.Piezas[ida.Piezas.Count * 7 / 10].X, fila = ida.Piezas[0].Fila; Assert.That(p.Construir(Bien(p.Trazado.Tender(x, fila, x + 60, fila + 8, true))), Is.Null); var n = p.Patio.Red.Nodos.Values.Single(o => o.X == x && o.Fila == fila);
            var ave = Tren("ave_103"); p.Patio.Colocar(ave, p.Patio.Red.Tramos.Values.Single(v => v.Nombre == "Ida").Id, 30); p.Patio.Conducir(ave[0]); var c = new Conductor { VelocidadKmh = 160, Hacia = 1, Ayuda = false }; double antes = 0; bool cambiada = false;
            for (int i = 0; i < 6000 && !(cambiada && Va(p, ave[0]) == 0); i++)
            {
                c.Mandar(p); p.Avanzar(0.05); double v = Va(p, ave[0]); if (v > 0) Assert.That(antes - v, Is.LessThan(1.21 * 0.05 * 3.6)); antes = v;
                if (!cambiada && Delante(p, ave[0]) < 60) { Assert.That(v, Is.GreaterThan(140)); cambiada = p.Patio.PonerAguja(n.Id, true); Assert.That(cambiada); }
            }
            Assert.That(cambiada); Assert.That(p.Patio.CorteDe(ave[0]).Camino.Last().Tramo.Piezas.Last().Fila, Is.EqualTo(fila + 8), "se ha ido por la desviada");
        }

        /// <summary>Trenes rápidos y lentos, a vías al azar, por un anillo con apartaderos. Nadie da un golpe, ni toma una curva deprisa, ni se queda sin poder seguir.</summary>
        [Test]
        public void Muchos_a_la_vez_y_deprisa_no_se_chocan([Range(1, 4)] int semilla)
        {
            var (p, ida, _, vuelta) = Mundo_con_rectas(true, 45); int x0 = ida.Piezas[0].X, x1 = x0 + ida.Piezas.Count, fila = ida.Piezas[0].Fila; var t = Bien(p.Trazado.Unir(x0, fila, x0, fila + 100, true)); var r = new Random(semilla);
            foreach (var (x, f, lado) in new[] { (x0 + 20, fila, -4), (x0 + 130, fila, 4), (x0 + 60, fila + 100, 4), (x0 + 150, fila + 100, -4) }) t = Bien(Bien(t.Tender(x, f, x + 40, f + lado, true)).Tender(x + 70, f, x + 40, f + lado, true));
            Assert.That(p.Construir(t), Is.Null); foreach (var o in p.Patio.Cortes.ToList()) p.Patio.Quitar(o); var c = new Conductor(); var vias = p.Patio.Red.Definicion.Tramos.Where(v => v.Nombre != null && v.Piezas.Count > 15 && v.Piezas[0].Fila >= fila - 5 && v.Piezas[0].Fila <= fila + 105).ToList();
            var tipos = new[] { "ave_103", "talgo", "ferrobus", "estrella", "civia" }.OrderBy(_ => r.Next()).Take(3).ToList(); var trenes = vias.Where(v => v.LongitudM > 300).OrderBy(_ => r.Next()).Zip(tipos, (v, q) => { var tren = Tren(q, q); p.Patio.Colocar(tren, v.Id, 20); return tren[0]; }).ToList(); Assert.That(trenes.Count, Is.EqualTo(3));
            int salen = 0, n = 0; double maxima = 0, juntos = 0, quietos = 0; int hay = p.Patio.Vehiculos.Count();
            for (int i = 0; i < 360; i++)
            {
                foreach (var l in trenes.Where(l => !p.Patio.Viajes.Any(v => v.Locomotora == l))) { c.VelocidadKmh = new[] { 60, 160, 160 }[r.Next(3)]; if (c.Enviar(p, l, vias[r.Next(vias.Count)].Id, AlLlegar.Parar) == null) salen++; }
                n = 0; var (m, _, eventos) = Pasar(p, c, trenes[0], () => { if (trenes.Count(l => Va(p, l) > 1) > 1) juntos += 0.05; quietos = trenes.All(l => Va(p, l) == 0) ? quietos + 0.05 : 0; return ++n > 200; }); maxima = Math.Max(maxima, m); Assert.That(eventos.Where(e => e.Tipo != TipoEvento.Parada), Is.Empty);
                if (c.Aviso != null) Assert.That(c.Aviso, Does.Not.Contain("no puede seguir").And.Not.Contain("No encuentra")); c.Aviso = null; if (quietos > 5) { foreach (var l in trenes) c.Cancelar(l); quietos = 0; }
            }
            Assert.That((p.Patio.Vehiculos.Count(), p.Patio.Cortes.Count), Is.EqualTo((hay, 3))); TestContext.WriteLine($"{salen} viajes, {juntos:0} s con más de uno en marcha, hasta {maxima:0} km/h"); Assert.That(salen, Is.GreaterThan(20)); Assert.That(juntos, Is.GreaterThan(100));
        }

        [Test]
        public void Solo_son_rectas_largas_las_de_un_mundo_y_de_500_metros()
        {
            Assert.That(Datos.Trazado(2).Compilar().Tramos.All(t => t.Rectas.Count == 0), "en la playa no se corre"); Assert.That(Datos.Trazado(2).VelocidadRectaKmh, Is.EqualTo(30));
            var (p, ida, curva, vuelta) = Mundo_con_rectas(); var t = p.Trazado; Assert.That(t.VelocidadRectaKmh, Is.EqualTo(160)); Assert.That(p.Guardar(), Does.Not.Contain("recta_kmh"));
            Assert.That(Partida.Cargar(Cat, p.Guardar()).Patio.Red.Tramos[ida.Id].Rectas, Is.EqualTo(ida.Rectas), "también en un mundo ya empezado"); Assert.That(ida.Rectas.Single(), Is.EqualTo((20.25, ida.LongitudM)).Within(1e-6)); Assert.That(curva.Rectas.Count, Is.EqualTo(2), "solo sus dos puntas, que siguen las rectas");
            int x = ida.Piezas[20].X, fila = ida.Piezas[0].Fila + 30; List<(double, double)> De(Trazado con, Pieza z) => con.Compilar().Tramos.Single(o => o.Piezas.Contains(z)).Rectas;
            Assert.That(De(Bien(t.Tender(x, fila, x + 37, fila, true)), new Pieza(x + 5, fila, 0)), Is.Empty, "499,5 m"); Assert.That(De(Bien(t.Tender(x, fila, x + 38, fila, true)), new Pieza(x + 5, fila, 0)).Single(), Is.EqualTo((20.25, 38 * 13.5 - 20.25)).Within(1e-6));
            // Una vía inclinada también es recta. Donde cambia de inclinación, no.
            var baja = Bien(t.Tender(x, fila, x + 60, fila + 14, true)); var tramo = baja.Compilar().Tramos.Single(o => o.Piezas.Contains(new Pieza(x, fila, 0)) || o.Piezas.Contains(new Pieza(x, fila, 1))); Assert.That(tramo.Rectas.Single().hasta - tramo.Rectas.Single().desde, Is.EqualTo(14 * Trazado.DiagonalM - 40.5).Within(1e-6));
            // Y lo que va recto en medio de una curva.
            var lejos = Bien(t.Unir(x, fila, x + 120, fila + 60, true)); Assert.That(lejos.Compilar().Tramos.Where(o => o.Piezas.Any(z => z.Curva != null)).SelectMany(o => o.Rectas).Any(r => r.hasta - r.desde > 500));
        }
    }
}
