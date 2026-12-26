using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>Las vías que pasan por encima de otras: cuánto suben, que los trenes no se esperan ni se tocan, y lo que llevan debajo.</summary>
    public class PruebasAlzado
    {
        const double C = Trazado.CeldaM, F = Trazado.SeparacionM;
        static Trazado Bien(Trazado.Cambio c) { Assert.That(c.Error, Is.Null); return c.Resultado; }
        static Trazado Ancho() => Datos.Trazado(2).ConTerreno(new Trazado.Terreno { XMin = -120, XMax = 102, FilaMin = -120, FilaMax = 100 });

        /// <summary>Una recta de este a oeste por la fila -60, con otras debajo de ella cada tres filas, y una curva que las cruza bajando de la -100 a la -20.</summary>
        static Trazado Dos(bool encima = true, bool hilo = false, int rectas = 1)
        {
            var t = Ancho(); for (int i = 0; i < rectas; i++) t = Bien(t.Tender(-100, -60 + 3 * i, 60, -60 + 3 * i, hilo));
            t = Bien(Bien(t.Tender(-70, -100, -50, -100, hilo)).Tender(0, -20, 20, -20, hilo)); return Bien(t.Unir(-50, -100, 0, -20, hilo, 0, encima));
        }
        static Pieza LaCurva(Trazado t) => t.Curvas.Single();
        static List<double> Cruza(Trazado t, Pieza c) => Alzado.Cruces(c, t.Piezas).Select(x => x.donde).ToList();
        static double Alto(Trazado t, Pieza p, double s) => t.AltoSobreElSuelo(p, s);
        static double Rampa(Trazado t, Pieza p) => Enumerable.Range(1, (int)p.LargoM - 1).Max(s => Math.Abs(Alto(t, p, s) - Alto(t, p, s - 1)));

        // ---- cuánto suben

        [Test]
        public void Sube_antes_del_cruce_y_vuelve_al_suelo([Values(1, 4)] int rectas)
        {
            var t = Dos(rectas: rectas); var c = LaCurva(t); Assert.That(t.Nivel(c), Is.EqualTo(1)); var donde = Cruza(t, c); Assert.That(donde.Count, Is.EqualTo(rectas));
            foreach (double s in donde) Assert.That(Alto(t, c, s), Is.EqualTo(Alzado.AltoM).Within(0.01)); foreach (double s in new[] { 0, 21, c.LargoM - 21, c.LargoM }) Assert.That(Alto(t, c, s), Is.EqualTo(0));
            Assert.That(Rampa(t, c), Is.InRange(0.024, 0.0502)); var v = t.Compilar().Tramos.Single(x => x.Piezas[0].Equals(c)); Assert.That(v.AlturaEn(donde[0]), Is.EqualTo(Alzado.AltoM).Within(0.2)); Assert.That(v.AlzadoEn(donde[0]), Is.EqualTo(Alzado.AltoM).Within(0.01));
            Assert.That(t.Compilar().Cruces, Is.Empty, "nadie espera a nadie"); Assert.That(Dos(false, rectas: rectas).Compilar().Cruces.Count, Is.EqualTo(rectas));
            // Al lado de cada vía de abajo, y no solo encima, hay sitio para un tren con su catenaria.
            foreach (double s in donde) for (double d = -14; d <= 14; d++) Assert.That(Alto(t, c, s + d), Is.GreaterThan(Alzado.CantoM + 6.71));
        }

        /// <summary>Con sitio de sobra, la rampa es la más suave.</summary>
        [Test]
        public void Elige_la_rampa_mas_suave_que_quepa()
        {
            var t = Bien(Ancho().Tender(-115, -60, 60, -60, false)); foreach (var (x0, x1, f1, rampa) in new[] { (-110, -60, 20, 0.025), (-110, -80, 40, 0.03), (-110, -70, 0, 0.03) }) { var u = Bien(t.Unir(x0, f1 == 0 ? -110 : -118, x1, f1, false, 0, true)); Assert.That(Rampa(u, LaCurva(u)), Is.EqualTo(rampa).Within(5e-4)); }
        }

        [Test]
        public void Si_no_hay_sitio_para_subir_dice_cuanto_hace_falta()
        {
            var t = Bien(Ancho().Tender(-100, -60, 60, -60, false)); t = Bien(t.Unir(-50, -74, 0, -20, false)); Assert.That(t.Alzar(t.Curvas, true).Error, Does.Match("hacen falta unos 2[0-9]0 m a cada lado"));
            Assert.That(t.Compilar().Cruces, Is.Not.Empty, "al mismo nivel sí cabe"); var otra = Bien(Bien(t.Levantar(t.Curvas)).Unir(-50, -74, 0, -20, false, 0, true)); Assert.That(LaCurva(otra).LargoM, Is.GreaterThan(LaCurva(t).LargoM + 100), "al trazarla, busca otra forma con más sitio");
        }

        [Test]
        public void Sigue_a_las_vias_de_abajo_cuando_cambian()
        {
            var t = Dos(); var c = LaCurva(t); double donde = Cruza(t, c)[0]; var sola = Bien(t.Levantar(-100, -60, 60, -60)); Assert.That(Alto(sola, c, donde), Is.EqualTo(0), "si se quita la de abajo, vuelve al suelo"); Assert.That(new Red(sola.Compilar()).Tramos.Values.All(v => v.AlzadoM == null));
            var otra = Bien(sola.Tender(-100, -54, 60, -54, false)); Assert.That(otra.Compilar().Cruces, Is.Empty, "y otra que se ponga pasa por debajo"); Assert.That(Alto(otra, c, Cruza(otra, c)[0]), Is.EqualTo(Alzado.AltoM).Within(0.01));
            Assert.That(otra.Tender(-100, -94, 60, -94, false).Error, Does.Contain("a cada lado"), "pero no donde no le da tiempo a subir");
        }

        [Test]
        public void Se_puede_cambiar_despues_y_se_guarda()
        {
            var t = Dos(false); var c = LaCurva(t); Assert.That(t.AJson(), Does.Not.Contain("nivel")); var u = Bien(t.Alzar(t.Compilar().Tramos.Single(v => v.Piezas[0].Equals(c)).Piezas, true)); Assert.That(u.Compilar().Cruces, Is.Empty);
            Assert.That(u.AJson(), Is.EqualTo(Dos().AJson()), "da igual hacerlo al construirla que después"); var leido = Trazado.DesdeJson(u.AJson(), Datos.Catalogo.Construcciones); Assert.That(leido.AJson(), Is.EqualTo(u.AJson())); Assert.That(leido.Nivel(c), Is.EqualTo(1));
            Assert.That(Bien(u.Alzar(new[] { c }, false)).AJson(), Is.EqualTo(t.AJson()));
            Assert.That(t.Alzar(t.Piezas.Where(p => p.Fila == -60), true).Error, Does.Contain("Solo una curva")); var sin = Bien(Ancho().Unir(-20, 0, -40, -80, false)); Assert.That(sin.Alzar(sin.Curvas, true).Error, Does.Contain("no cruza"));
            Assert.That(Bien(Ancho().Unir(-20, 0, -40, -80, false, 0, true)).AJson(), Is.EqualTo(sin.AJson()), "si no cruza nada, es una curva normal");
        }

        [Test]
        public void Se_pueden_cruzar_tres_a_distinta_altura()
        {
            var t = Bien(Ancho().Tender(-110, -60, 40, -60, false)); t = Bien(t.Unir(-110, -118, -50, 40, false, 0, true)); var a = LaCurva(t); t = Bien(t.Unir(-50, -118, -110, 40, false, 0, true)); var b = t.Curvas.Single(x => !x.Equals(a)); Assert.That((t.Nivel(a), t.Nivel(b)), Is.EqualTo((1, 2)));
            foreach (var (s, z, q) in Alzado.Cruces(b, t.Piezas)) Assert.That(Alto(t, b, s) - (z.Curva == null ? 0 : Alto(t, z, q)), Is.GreaterThan(Alzado.AltoM - 0.01)); Assert.That(Alto(t, b, Alzado.Cruces(b, new[] { a }).Single().donde), Is.GreaterThan(10)); Assert.That(t.Compilar().Cruces, Is.Empty);
            // Y si la de en medio pasa a ir por encima, la de arriba queda debajo.
            var u = Bien(Bien(t.Alzar(new[] { a }, false)).Alzar(new[] { a }, true)); Assert.That((u.Nivel(a), u.Nivel(b)), Is.EqualTo((3, 2)));
        }

        /// <summary>Una curva que da la vuelta entera se cruza a sí misma: la segunda vez pasa por encima.</summary>
        [Test]
        public void Una_vuelta_entera_pasa_por_encima_de_si_misma()
        {
            int hay = 0; var males = new List<string>(); string Con(Curva c) => Ancho().AJson().TrimEnd().TrimEnd('}').TrimEnd() + $", \"curvas\": [{{ \"x\": {c.X}, \"fila\": {c.Fila}, \"hacia\": {c.Hacia}, \"baja\": {c.Baja}, \"hasta_x\": {c.HastaX}, \"hasta_fila\": {c.HastaFila}, \"hasta_hacia\": {c.HastaHacia}, \"hasta_baja\": {c.HastaBaja}, \"forma\": \"{c.Forma}\" }}] }}";
            for (int dx = -12; dx <= 30; dx += 6) for (int f = -40; f <= 60; f += 20) foreach (int h in new[] { 1, -1 }) foreach (string forma in Curva.Formas)
            {
                var c = new Curva(-70, -50, 1, 0, -70 + dx, -50 + f, h, 0, forma); if (!c.Vale) continue; var p = new Pieza(c); var lazo = Alzado.Bucles(p); if (lazo.Count != 1) continue; Trazado t; try { t = Trazado.DesdeJson(Con(c), Datos.Catalogo.Construcciones); } catch (FormatException x) { males.Add(x.Message); continue; }
                Assert.That(t.Compilar().Cruces.Count, Is.EqualTo(1)); var e = t.Alzar(new[] { p }, true); if (e.Error != null) { Assert.That(e.Error, Does.Contain("a cada lado")); continue; }
                hay++; var u = e.Resultado; Assert.That(u.Compilar().Cruces, Is.Empty); Assert.That(Math.Abs(Alto(u, p, lazo[0].b) - Alto(u, p, lazo[0].a)), Is.EqualTo(Alzado.AltoM).Within(0.06)); Assert.That(Montaje.Alzadas(u).Sum(a => a.Viaductos.Count), Is.GreaterThan(0));
            }
            Assert.That(hay, Is.GreaterThan(0), string.Join(" | ", males.GroupBy(m => m).Select(g => $"{g.Count()} {g.Key}")));
        }

        /// <summary>Encima de un desvío no se puede cruzar, pero pasar por encima sí.</summary>
        [Test]
        public void Puede_pasar_por_encima_de_un_desvio()
        {
            var t = Dos(false); int x = (int)Math.Round(t.Compilar().Cruces.Single().PorUna.X / C); t = Bien(Bien(t.Levantar(t.Curvas)).Tender(x, -60, x + 20, -61, false));
            var u = Bien(t.Unir(-50, -100, 0, -20, false, 0, true)); Assert.That(LaCurva(u), Is.EqualTo(LaCurva(Dos()))); Assert.That(u.Compilar().Cruces, Is.Empty); Assert.That(u.Alzar(u.Curvas, false).Error, Does.Contain("cerca de un desvío"));
        }

        [Test]
        public void En_un_tunel_no_se_puede_subir()
        {
            var cat = Datos.Catalogo; int probados = 0;
            for (ulong s = 1; s <= 12 && probados < 4; s++)
            {
                var ids = cat.Mundo.Zonas.Select(z => z.Id).ToList(); new Azar(s).Barajar(ids); var (m, t) = Mundo.Inventar(cat, Datos.Trazado(2), ids.Take(5), "mediano", s, 100, false); var l = t.Limites;
                foreach (var monte in m.Relieve.Montes)
                {
                    int cx = (int)((monte.X + monte.HastaX) / 2 / C), cf = (int)((monte.Y + monte.HastaY) / 2 / F); var recta = t.Tender(Math.Max(l.XMin, cx - 60), cf, Math.Min(l.XMax, cx + 60), cf, false); if (recta.Error != null || t.MetrosDeTunel(recta.Piezas) < 60) continue;
                    var c = recta.Resultado.Unir(cx - 25, Math.Max(l.FilaMin, cf - 110), cx + 25, Math.Min(l.FilaMax, cf + 110), false); if (c.Error != null) continue; var p = c.Piezas[0]; var tunel = c.Resultado.Tuneles(c.Resultado.Compilar().Tramos.Single(v => v.Piezas[0].Equals(p))); double donde = Alzado.Cruces(p, recta.Piezas).Select(q => q.donde).FirstOrDefault(); if (!tunel.Any(q => q.desde < donde && q.hasta > donde)) continue;
                    probados++; Assert.That(c.Resultado.Alzar(new[] { p }, true).Error, Does.Contain("Bajo un monte")); break;
                }
            }
            Assert.That(probados, Is.GreaterThan(0));
        }

        /// <summary>Donde el terreno ya sube o baja, la rampa cuenta con él: entre los dos no hacen una cuesta imposible.</summary>
        [Test]
        public void Las_rampas_cuentan_con_las_cuestas_del_terreno()
        {
            var cat = Datos.Catalogo; var peores = new List<double>(); int mejor = 0;
            for (ulong s = 1; s <= 8 && peores.Count < 30; s++)
            {
                var ids = cat.Mundo.Zonas.Select(z => z.Id).ToList(); new Azar(s).Barajar(ids); var (_, t) = Mundo.Inventar(cat, Datos.Trazado(2), ids.Take(5), "mediano", s, 60, false); var l = t.Limites;
                for (int f = l.FilaMin + 70; f < l.FilaMax - 70; f += 25)
                {
                    var recta = t.Tender(l.XMin + 4, f, l.XMin + 120, f, false); if (recta.Error != null) continue; var c = recta.Resultado.Unir(l.XMin + 20, f - 60, l.XMin + 80, f + 60, false, 0, true); if (c.Error != null) continue; var u = c.Resultado; var p = c.Piezas[0]; if (u.Nivel(p) == 0) continue;
                    var h = u.Perfil(c.Piezas); double paso = p.LargoM / (h.Length - 1), peor = Enumerable.Range(1, h.Length - 1).Max(i => Math.Abs(h[i] - h[i - 1])) / paso; peores.Add(peor); if (peor < Rampa(u, p)) mejor++; Assert.That(peor, Is.LessThan(0.0815));
                    foreach (double donde in Cruza(u, p)) Assert.That(Alto(u, p, donde), Is.GreaterThan(Alzado.AltoM - 0.02));
                }
            }
            Assert.That(peores.Count, Is.GreaterThan(5)); Assert.That(peores.Average(), Is.LessThan(0.05), string.Join(" ", peores.Select(x => $"{x * 1000:0}"))); Assert.That(mejor, Is.GreaterThan(0));
        }

        // ---- los trenes

        static Partida Nueva(Trazado t)
        {
            var p = Partida.Nueva(Datos.Catalogo, Datos.Trazado(2), 11); foreach (var c in p.Patio.Cortes.ToList()) if (!c.Vehiculos.Contains(p.Maniobras)) p.Patio.Quitar(c);
            Assert.That(p.Construir(t), Is.Null); return p;
        }
        static Tramo Via(Partida p, Pieza z) => p.Patio.Red.Definicion.Tramos.Single(t => t.Piezas.Contains(z));

        [Test]
        public void Un_tren_pesado_pasa_por_encima_de_otro_y_nota_la_cuesta()
        {
            var t = Bien(Dos().Renombrar(new Pieza(10, -20, 0), "Abajo")); var p = Nueva(t); var c = LaCurva(t); double donde = Cruza(t, c)[0]; var recta = Via(p, new Pieza(-90, -60, 0)); var q = Alzado.Cruces(c, t.Piezas).Single(); double enRecta = recta.Piezas.TakeWhile(z => !z.Equals(q.pieza)).Sum(z => z.LargoM) + q.enella;
            // Un tren parado justo debajo del puente, y otro que pasa por encima.
            p.Patio.Colocar(new[] { Datos.Loco("B", "renfe_333", false) }.Concat(Enumerable.Range(0, 4).Select(i => Datos.Vagon("b" + i))), recta.Id, enRecta - 30); var l = Datos.Loco("A", "renfe_333", false); p.Patio.Colocar(Enumerable.Range(0, 12).Select(i => Datos.Vagon("a" + i)).Concat(new[] { l }), Via(p, c).Id, 1);
            var conductor = new Conductor(); Assert.That(conductor.Enviar(p, l, p.Patio.Red.Definicion.Tramos.Single(v => v.Nombre == "Abajo").Id, AlLlegar.Parar), Is.Null); var debajo = p.Patio.Cortes.Single(k => k.Vehiculos.Any(v => v.Id == "B")); double sube = 0, baja = 0, menos = 1e9, s = 0;
            for (; s < 600 && p.Patio.Viajes.Any(); s += 0.05)
            {
                conductor.Mandar(p); p.Avanzar(0.05); double g = p.Patio.CorteDe(l).Pendiente(); sube = Math.Max(sube, g); baja = Math.Min(baja, g); Assert.That(p.Patio.Viajes.All(v => string.IsNullOrEmpty(v.Espera)), "no espera a nadie");
                foreach (var x in p.Posturas(p.Patio.CorteDe(l)).SelectMany(k => k.cuerpos)) foreach (var y in p.Posturas(debajo).SelectMany(k => k.cuerpos)) if (Math.Abs(x.Postura.X - y.Postura.X) + Math.Abs(x.Postura.Z - y.Postura.Z) < 6) menos = Math.Min(menos, x.AlzadoM - y.AlzadoM);
            }
            Assert.That(p.Patio.Viajes, Is.Empty, "llega"); Assert.That(sube, Is.GreaterThan(0.015)); Assert.That(baja, Is.LessThan(-0.015)); Assert.That(menos, Is.InRange(8.5, 8.8), "pasa justo por encima");
            // Así, con uno encima del otro, no se puede bajar la de arriba.
            p.Patio.Quitar(p.Patio.CorteDe(l)); p.Patio.Colocar(new[] { Datos.Vagon("x") }, Via(p, c).Id, donde - 5); Assert.That(p.Construir(Bien(p.Trazado.Alzar(new[] { c }, false))), Does.Contain("justo donde se cruzan")); p.Patio.Quitar(debajo); Assert.That(p.Construir(Bien(p.Trazado.Alzar(new[] { c }, false))), Is.Null);
        }

        // ---- lo que se dibuja

        [Test]
        public void La_via_sube_sin_escalones([Values(false, true)] bool hilo)
        {
            var t = Dos(hilo: hilo); PruebasEscena.Encaja(t); var c = LaCurva(t); var eje = new Eje(c.Esquinas.Select(e => (e.x, -e.y))); int altas = 0;
            foreach (var m in Montaje.Via(t).Where(m => m.AlturaM > 0.01 && !m.Modelo.Contains("Motor")))
            {
                altas++; double s = Enumerable.Range(0, (int)(c.LargoM * 4)).Select(i => i / 4.0).OrderBy(x => Math.Pow(eje.En(x).X - m.Postura.X, 2) + Math.Pow(eje.En(x).Z - m.Postura.Z, 2)).First(), l = m.Modelo.Contains("R190") ? 21 : m.Modelo.EndsWith("_6") ? 6 * m.Largo : 1.2 * m.Largo;
                Assert.That(m.AlturaM, Is.EqualTo(Alto(t, c, s)).Within(0.03)); Assert.That(m.AlturaM + m.Cuesta * l, Is.EqualTo(Alto(t, c, s + l)).Within(0.05), m.Modelo);
            }
            Assert.That(altas, Is.GreaterThan(40)); Assert.That(Montaje.Via(Dos(false, hilo)).All(m => m.Cuesta == 0));
        }

        [Test]
        public void Las_pilas_no_estorban_a_las_vias_de_abajo([Values(1, 2, 5)] int rectas)
        {
            var t = Dos(rectas: rectas); var a = Montaje.Alzadas(t).Single(); Assert.That(a.Viaductos.Count, Is.EqualTo(1)); var v = a.Viaductos[0]; double paso = a.LargoM / (a.Linea.Count - 1); var eje = new Eje(LaCurva(t).Esquinas.Select(e => (e.x, -e.y)));
            Postura En(double s) => a.Linea[(int)Math.Round(s / paso)]; Assert.That(v, Is.Ordered); for (int i = 1; i < v.Count; i++) Assert.That(v[i] - v[i - 1], Is.InRange(14, 46));
            foreach (double s in v.Take(v.Count - 1)) foreach (int k in Enumerable.Range(0, rectas)) Assert.That(Math.Abs(-En(s).Z - (-60 + 3 * k) * F), Is.GreaterThan(4.3 - 1.6), "por la vía de abajo cabe un tren");
            Assert.That(a.AltosM[0], Is.LessThan(0.05)); Assert.That(a.AltosM[a.AltosM.Count - 1], Is.LessThan(0.05)); Assert.That(a.AltosM[(int)(v[0] / paso)], Is.InRange(2.8, 3.4)); Assert.That(Montaje.Alzadas(Dos(false)), Is.Empty);
        }

        [Test]
        public void El_hilo_sube_con_la_via_y_debajo_del_puente_no_hay_postes()
        {
            var t = Dos(hilo: true); var c = LaCurva(t); var eje = new Eje(c.Esquinas.Select(e => (e.x, -e.y))); var m = Montaje.Catenaria(t); double donde = Cruza(t, c)[0]; var postes = m.Where(x => x.Modelo.Contains("Poste") || x.Modelo.Contains("Portico")).ToList();
            foreach (var x in postes.Where(x => x.AlturaM == 0)) { var pie = x.Postura.Mover(-3.2, 0); for (double s = donde - 60; s < donde + 60; s++) Assert.That(Math.Sqrt(Math.Pow(eje.En(s).X - pie.X, 2) + Math.Pow(eje.En(s).Z - pie.Z, 2)), Is.GreaterThan(3.7), "un poste atraviesa el tablero"); }
            Assert.That(postes.Count(x => x.AlturaM > 5), Is.GreaterThan(3)); var hilos = m.Where(x => x.Modelo.Contains("Vano") && x.AlturaM > 5.31).ToList(); Assert.That(hilos.Max(x => x.AlturaM), Is.EqualTo(5.3 + Alzado.AltoM).Within(0.3)); Assert.That(hilos.Any(x => x.Cuesta > 0.01) && hilos.Any(x => x.Cuesta < -0.01));
            var via = Via(Nueva(t), c); foreach (var x in hilos) { double s = Enumerable.Range(0, (int)c.LargoM).OrderBy(i => Math.Pow(eje.En(i).X - x.Postura.X, 2) + Math.Pow(eje.En(i).Z - x.Postura.Z, 2)).First(); Assert.That(x.AlturaM - 5.3, Is.EqualTo(via.AlzadoEn(s)).Within(0.05)); }
        }

        /// <summary>Si además pasa el río, el viaducto llega de orilla a orilla y no hay otro puente.</summary>
        [Test]
        public void Sobre_el_rio_sigue_el_mismo_viaducto()
        {
            var cat = Datos.Catalogo; int juntos = 0;
            for (ulong s = 1; s <= 10 && juntos < 3; s++)
            {
                var ids = cat.Mundo.Zonas.Select(z => z.Id).ToList(); new Azar(s).Barajar(ids); var (_, t) = Mundo.Inventar(cat, Datos.Trazado(2), ids.Take(5), "mediano", s, 40, true); var rio = t.Relieve?.Rio; if (rio == null) continue; var l = t.Limites;
                foreach (var q in rio.Cauce.Where((_, i) => i % 12 == 5))
                {
                    int x = (int)(q.x / C), f = (int)(q.y / F); var a = t.Unir(x - 45, f + 6, x + 45, f - 6, false); if (a.Error != null) continue; var b = a.Resultado.Tender(x + 6, f - 50, x + 7, f - 50, false);
                    foreach (int dx in new[] { 9, 12, -9, -12 })
                    {
                        var otra = a.Resultado.Unir(x + dx, f - 90, x + dx + 3, f + 90, false, 0, false); if (otra.Error != null) continue; var u = otra.Resultado.Alzar(a.Piezas, true); if (u.Error != null) continue; var p = a.Piezas[0]; var pasa = u.Resultado.Puentes(new[] { p }); if (!pasa.Any(z => Alto(u.Resultado, p, (z.desde + z.hasta) / 2) > 1)) continue;
                        juntos++; var suya = Montaje.Alzadas(u.Resultado).Where(z => z.LargoM > 0).ToList(); Assert.That(suya, Is.Not.Empty); var lineas = Montaje.Puentes(u.Resultado).Select(z => z.Linea[0]).ToList(); var eje = new Eje(p.Esquinas.Select(e => (e.x, -e.y)));
                        foreach (var z in pasa.Where(z => Alto(u.Resultado, p, (z.desde + z.hasta) / 2) > 1)) { var o = eje.En(z.desde); Assert.That(lineas.All(k => Math.Abs(k.X - o.X) + Math.Abs(k.Z - o.Z) > 1)); double paso = suya[0].LargoM / (suya[0].Linea.Count - 1); Assert.That(suya.Any(w => w.Viaductos.Any(v => { var m = w.Linea[(int)Math.Round(v[0] / paso)]; var n = w.Linea[Math.Min(w.Linea.Count - 1, (int)Math.Round(v[v.Count - 1] / paso))]; var medio = eje.En((z.desde + z.hasta) / 2); return Math.Sqrt(Math.Pow(m.X - medio.X, 2) + Math.Pow(m.Z - medio.Z, 2)) <= v[v.Count - 1] - v[0] + 5; }))); }
                        break;
                    }
                }
            }
            Assert.That(juntos, Is.GreaterThan(0));
        }
    }
}
