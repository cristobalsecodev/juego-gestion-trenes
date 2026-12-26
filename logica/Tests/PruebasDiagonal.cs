using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>Playas y edificios en cualquiera de las doce direcciones: que en todas salga lo mismo que a lo largo del plano, solo que girado, y cómo se cruzan y se unen unas con otras.</summary>
    public class PruebasDiagonal
    {
        const double C = Trazado.CeldaM, F = Trazado.SeparacionM;
        static readonly Catalogo Cat = Datos.Catalogo;
        static Trazado Bien(Trazado.Cambio c) { Assert.That(c.Error, Is.Null); return c.Resultado; }
        static Trazado Ancho() => Datos.Trazado(2).ConTerreno(new Trazado.Terreno { XMin = -180, XMax = 102, FilaMin = -140, FilaMax = 140 });
        static double Lejos((double x, double y) a, (double x, double y) b) => Math.Sqrt(Math.Pow(a.x - b.x, 2) + Math.Pow(a.y - b.y, 2));

        /// <summary>El punto de una cuadrícula que está en medio del campo, lejos de la playa. Los demás se cuentan desde él.</summary>
        static (int x, int f) Medio(int malla) => Malla.Cerca(malla, -1100, 0);
        static Trazado Tiende(Trazado t, int malla, int x0, int f0, int x1, int f1, bool hilo = false) { var (x, f) = Medio(malla); return Bien(t.Tender(x + x0, f + f0, x + x1, f + f1, hilo)); }
        static Trazado Pone(Trazado t, int malla, string tipo, int x0, int f0, bool girado = false) { var (x, f) = Medio(malla); var c = t.PonerObjeto(tipo, x + x0, f + f0, girado); Bien(c); Assert.That(c.Objeto.Girado, Is.EqualTo(girado), tipo); return c.Resultado; }

        /// <summary>Una playa de tres vías con su catenaria, una estación, un silo a cada lado, un puente giratorio y una cochera.</summary>
        static Trazado Playa(int malla)
        {
            var t = Tiende(Ancho(), malla, -22, 0, 22, 0, true); t = Tiende(t, malla, -17, 0, 13, 2, true); t = Tiende(t, malla, -10, 2, 10, 5);
            t = Pone(Pone(Pone(t, malla, "puente_giratorio", 23, 0), malla, "silo_grano", -20, 0, true), malla, "estacion_pueblo", 4, 0, true); t = Pone(t, malla, "cargadero_carbon", 5, 5); t = Pone(t, malla, "cochera", 11, 2);
            return Tiende(t, malla, 24, 0, 30, 0);
        }
        static bool De(Pieza p, int malla) => Malla.De(p.X) == malla && p.X - Medio(malla).x is var x && x >= -40 && x <= 40;

        static IEnumerable<int> Direcciones => Enumerable.Range(0, Malla.Cuantas);

        [Test]
        public void Las_cuadriculas_estan_cada_quince_grados_y_la_primera_es_la_de_siempre()
        {
            for (int m = 0; m < Malla.Cuantas; m++)
            {
                Assert.That(Postura.Normal(2 * (Malla.Grados(m) - 15 * m)), Is.EqualTo(0).Within(1e-9)); Assert.That(Malla.Grados(m), Is.InRange(-90, 75));
                foreach (var (x, y) in new[] { (0.0, 0.0), (-2300, 512), (1375.5, -1290) })
                {
                    var (i, f) = Malla.Cerca(m, x, y); Assert.That(Malla.De(i), Is.EqualTo(m)); var q = Malla.Metros(i, f); Assert.That(Lejos(q, (x, y)), Is.LessThan(7.2)); Assert.That(Malla.Cerca(m, q.x, q.y), Is.EqualTo((i, f)));
                    var s = Malla.Metros(i + 1, f); double a = Malla.Grados(m) * Math.PI / 180; Assert.That(s.x - q.x, Is.EqualTo(C * Math.Cos(a)).Within(1e-6)); Assert.That(s.y - q.y, Is.EqualTo(C * Math.Sin(a)).Within(1e-6));
                }
            }
            Assert.That(Malla.Metros(-120, 37), Is.EqualTo((-120 * C, 37 * F)));
        }

        /// <summary>Todo lo que sale de una playa girada, contado desde su medio, es lo mismo que sale de una sin girar: tramos, desvíos, vías, postes, edificios, andenes y gente.</summary>
        [TestCaseSource(nameof(Direcciones))]
        public void Una_playa_girada_es_igual_que_una_que_no(int malla)
        {
            var recta = Playa(0); var girada = Playa(malla);
            List<string> Tramos(Trazado t, int m) => t.Compilar().Tramos.Where(v => De(v.Piezas[0], m)).Select(v => $"{v.Piezas[0].X - Medio(m).x} {v.Piezas[0].Fila - Medio(m).f} {v.Piezas[0].Baja} {v.LongitudM:0.000} {v.Electrificado} {v.Rectas.Count}").OrderBy(s => s, StringComparer.Ordinal).ToList();
            Assert.That(Tramos(girada, malla), Is.EqualTo(Tramos(recta, 0))); Assert.That(Tramos(recta, 0).Count, Is.GreaterThanOrEqualTo(7));
            Assert.That(girada.Compilar().Nodos.Count(n => n.Tipo == TipoNodo.Desvio), Is.EqualTo(recta.Compilar().Nodos.Count(n => n.Tipo == TipoNodo.Desvio)));

            // Lo que hay a menos de 450 m, visto desde el punto de en medio.
            List<(string, double, double, double)> Vista(Trazado t, int m)
            {
                var o = Malla.Postura(Medio(m).x, Medio(m).f, 90); return Montaje.Todo(t).Concat(t.Objetos.SelectMany(b => Montaje.Personas(t, b))).Select(p => (p, v: o.Relativa(p.Postura))).Where(x => Math.Abs(x.v.avance) + Math.Abs(x.v.derecha) < 450)
                    .Select(x => (x.p.Modelo.Split('/').Last() + $" {x.p.Largo:0.000} {x.p.Ancho:0.000} {x.p.AlturaM:0.000}", x.v.derecha, x.v.avance, x.v.giro)).ToList();
            }
            var a = Vista(recta, 0); var b = Vista(girada, malla); bool Gente(string s) => s.Contains("Viajer") || s.Contains("Nin"); List<string> Quietos(List<(string, double, double, double)> l) => l.Select(x => x.Item1).Where(x => !Gente(x)).OrderBy(x => x, StringComparer.Ordinal).ToList();
            Assert.That(b.Count, Is.EqualTo(a.Count)); Assert.That(Quietos(b), Is.EqualTo(Quietos(a))); Assert.That(a.Count, Is.GreaterThan(150));
            // Quién espera en el andén depende de dónde está la estación: se mira que haya los mismos, no que sean ellos.
            foreach (var x in a.Where(x => !Gente(x.Item1))) Assert.That(b.Any(y => y.Item1 == x.Item1 && Math.Abs(y.Item2 - x.Item2) + Math.Abs(y.Item3 - x.Item3) < 0.01 && Math.Abs(Postura.Normal(y.Item4 - x.Item4)) < 0.01), $"{x} no está");
        }

        [TestCaseSource(nameof(Direcciones))]
        public void Se_guarda_y_se_lee_igual(int malla)
        {
            var t = Playa(malla); var u = Trazado.DesdeJson(t.AJson(), Cat.Construcciones); Assert.That(u.AJson(), Is.EqualTo(t.AJson())); Assert.That(u.Piezas.Count(), Is.EqualTo(t.Piezas.Count()));
            var fuera = t.AJson().Replace($"\"x\":{Medio(malla).x + 5},", "\"x\":60005,"); if (fuera != t.AJson()) Assert.That(() => Trazado.DesdeJson(fuera, Cat.Construcciones), Throws.InstanceOf<FormatException>());
        }

        // ---- dentro de ella

        /// <summary>Un tren entra en una playa girada, carga en el silo, da la vuelta en el puente y se guarda en la cochera.</summary>
        [TestCaseSource(nameof(Direcciones))]
        public void Los_edificios_funcionan_en_cualquier_direccion(int malla)
        {
            var p = Partida.Nueva(Cat, Datos.Trazado(2), 11); foreach (var c in p.Patio.Cortes.ToList()) if (!c.Vehiculos.Contains(p.Maniobras)) p.Patio.Quitar(c); Assert.That(p.Construir(Playa(malla)), Is.Null); var (mx, mf) = Medio(malla);
            Tramo Via(int x, int f, int baja = 0) => p.Patio.Red.Definicion.Tramos.Single(t => t.Piezas.Contains(new Pieza(mx + x, mf + f, baja))); double Hasta(Tramo t, int x) => t.Piezas.TakeWhile(z => z.X < mx + x).Sum(z => z.LargoM);

            // Cargar: con el centro del vagón delante del silo.
            var silo = p.Trazado.Objetos.Single(o => o.Tipo == "silo_grano" && Malla.De(o.X) == malla && o.X == mx - 20); var via = Via(-21, 0); var tolva = Cat.Vagones.Values.First(v => p.SePuedeCargar(v).Any(x => x.mercancia == "grano")); var vagon = Vehiculo.Nuevo("g", tolva, null, null, 0, new string[0]); var loco = Datos.Loco("L", "renfe_310", false);
            p.Patio.Colocar(new[] { vagon }, via.Id, Hasta(via, -20) - vagon.LongitudM / 2); Assert.That(p.Ofertas().Any(o => o.Vagon == vagon && o.Edificio == silo && o.Mercancia == "grano"));

            // El puente giratorio: media vuelta sobre sí mismo, sin moverse del sitio.
            var plato = Via(22, 0); p.Patio.Colocar(new[] { loco }, plato.Id, 13.5 - loco.LongitudM / 2); p.Patio.Conducir(loco); Assert.That(p.PuenteDelTren()?.X, Is.EqualTo(mx + 23));
            Postura Donde() => p.Posturas(p.Patio.CorteDe(loco)).First().cuerpos[0].Postura; var antes = Donde(); Assert.That(p.Girar(), Is.Null); var centro = Malla.Metros(mx + 23, mf); Assert.That(Lejos((Donde().X, -Donde().Z), (antes.X, -antes.Z)), Is.LessThan(0.01), "al empezar a girar no salta");
            for (int i = 0; i < 100; i++) p.Avanzar(0.1); Assert.That(Lejos((Donde().X, -Donde().Z), centro), Is.LessThan(2), "a medio giro sigue encima"); Assert.That(Math.Abs(Postura.Normal(Donde().Rumbo - antes.Rumbo)), Is.EqualTo(90).Within(3));
            for (int i = 0; i < 150; i++) p.Avanzar(0.1); Assert.That(p.Giro, Is.Null); Assert.That(Math.Abs(Postura.Normal(Donde().Rumbo - antes.Rumbo)), Is.EqualTo(180).Within(0.5));
            p.Patio.Quitar(p.Patio.CorteDe(loco));

            // La cochera: guardarla y sacarla, con la cabina hacia la puerta.
            var nave = p.Trazado.Objetos.Single(o => o.Tipo == "cochera"); var dentro = Via(12, 2); p.Patio.Colocar(new[] { loco }, dentro.Id, dentro.LongitudM - loco.LongitudM); p.Patio.Conducir(loco); Assert.That(p.CocheraDelTren(), Is.EqualTo(nave)); Assert.That(p.GuardarLocomotora(), Is.Null); Assert.That(p.SacarLocomotora(loco), Is.Null);
            Assert.That(Math.Abs(Postura.Normal(Donde().Rumbo - Montaje.Mira(nave).Rumbo)), Is.EqualTo(180).Within(1), "mira a la puerta");

            // La estación tiene andén y sirve.
            var e = p.Estaciones.Single(x => Malla.De(x.Edificio.X) == malla && x.Edificio.X == mx + 4); Assert.That(e.Sirve); Assert.That(e.Anden.Value.hasta - e.Anden.Value.desde, Is.EqualTo(84));
        }

        // ---- unas con otras

        /// <summary>De una playa a lo largo se sale con una curva a otra en cualquier dirección, y un tren va solo de una a otra.</summary>
        [TestCaseSource(nameof(Direcciones))]
        public void Una_curva_une_dos_direcciones_y_un_tren_va_de_una_a_otra(int malla)
        {
            var (mx, mf) = Medio(malla); var t = Bien(Ancho().Tender(-60, -60, -40, -60, false)); t = Tiende(t, malla, -12, 0, 12, 0); t = Bien(t.Renombrar(new Pieza(-50, -60, 0), "Casa")); t = Bien(t.Renombrar(new Pieza(mx, mf, 0), "Lejos"));
            var c = t.Unir(-60, -60, mx + 12, mf, false); if (c.Error != null) c = t.Unir(-60, -60, mx - 12, mf, false); t = Bien(c); var curva = t.Curvas.Single().Curva;
            // No hace ningún pico donde se une a las rectas.
            var ejes = t.Piezas.Where(p => De(p, malla) && p.Curva == null).ToList(); double en = Malla.Grados(malla) + 90, sale = curva.Muestras.Last().sitio.Rumbo; Assert.That(Math.Abs(Postura.Normal(2 * (sale - en))), Is.LessThan(1e-3)); Assert.That(ejes, Is.Not.Empty);

            var p0 = Partida.Nueva(Cat, Datos.Trazado(2), 11); foreach (var k in p0.Patio.Cortes.ToList()) if (!k.Vehiculos.Contains(p0.Maniobras)) p0.Patio.Quitar(k); Assert.That(p0.Construir(t), Is.Null);
            var l = Datos.Loco("L", "renfe_333", false); p0.Patio.Colocar(new[] { l, Datos.Vagon("a") }, p0.Patio.Red.Definicion.Tramos.Single(v => v.Nombre == "Casa").Id, 60); var con = new Conductor { VelocidadKmh = 30 }; var meta = p0.Patio.Red.Definicion.Tramos.Single(v => v.Nombre == "Lejos");
            Assert.That(con.Enviar(p0, l, meta.Id, AlLlegar.Parar), Is.Null); for (double s = 0; p0.Patio.Viajes.Any(); s += 0.1) { Assert.That(s, Is.LessThan(600)); con.Mandar(p0); p0.Avanzar(0.1); }
            Assert.That(p0.Patio.CorteDe(l).Ocupacion().All(o => o.tramo == meta));
        }

        static readonly int[] Cruzan = { 2, 3, 4, 5, 6, 7, 8, 9, 10 };
        [TestCaseSource(nameof(Cruzan))]
        public void Dos_rectas_de_distinta_direccion_se_cruzan(int malla)
        {
            foreach (bool hilo in new[] { false, true })
            {
                var t = Tiende(Tiende(Ancho(), 0, -20, 0, 20, 0), malla, -12, 0, 12, 0, hilo); var x = t.Compilar().Cruces.Single(); Assert.That(x.AnguloGrados, Is.EqualTo(Math.Min(malla, 12 - malla) * 15).Within(1e-6)); Assert.That(Lejos((x.PorUna.X, -x.PorUna.Z), (x.PorOtra.X, -x.PorOtra.Z)), Is.LessThan(0.01));
                Assert.That(Montaje.Via(t).Count(p => p.Modelo.Contains("Cruce_")), Is.EqualTo(1), "con su modelo");
                // Ningún poste de una queda en medio de la otra.
                foreach (var poste in Montaje.Catenaria(t).Where(p => p.Modelo.Contains("Poste_")).Select(p => p.Postura.Mover(3.2, 0))) Assert.That(t.Piezas.Min(z => new Rectangulo(0, poste.X, -poste.Z, poste.X, -poste.Z).Distancia(z.Esquinas[0], z.Esquinas[1])), Is.GreaterThan(1.7));
            }
        }
        /// <summary>Si se cortan justo entre dos piezas de las dos vías, sigue siendo un cruce y no cuatro.</summary>
        [Test]
        public void Un_cruce_en_un_punto_de_las_dos_cuadriculas_es_uno_solo()
        {
            var t = Ancho(); int m = 6; t = Bien(t.Tender(-90, 3, -60, 3, false)); int f = -75 * 3; t = Bien(t.Tender(Malla.Cerca(m, -75 * C, 3 * F).x - 9, Malla.Cerca(m, -75 * C, 3 * F).fila, Malla.Cerca(m, -75 * C, 3 * F).x + 9, Malla.Cerca(m, -75 * C, 3 * F).fila, false)); Assert.That(f, Is.LessThan(0));
            var x = t.Compilar().Cruces.Single(); Assert.That(x.AnguloGrados, Is.EqualTo(90).Within(1e-6)); Assert.That(x.PorUna.X, Is.EqualTo(-75 * C).Within(0.01)); Assert.That(-x.PorUna.Z, Is.EqualTo(3 * F).Within(0.01));
            // Con tres direcciones, tres cruces, aunque algunos caigan sobre la misma pieza.
            t = Bien(Tiende(Tiende(Tiende(Ancho(), 0, -25, 0, 25, 0), 4, -14, 9, 14, 9), 8, -14, 9, 14, 9).Tender(-20, 60, -10, 60, false)); Assert.That(t.Compilar().Cruces.Count, Is.EqualTo(3)); Assert.That(t.Compilar().Cruces.Select(q => Math.Round(q.AnguloGrados)), Is.All.EqualTo(60));
        }

        [Test]
        public void Lo_que_no_cabe_se_dice()
        {
            var t = Tiende(Ancho(), 0, -30, 0, 30, 0); var (x1, f1) = Medio(1); var (x4, f4) = Medio(4); while (Math.Abs(Malla.Metros(x4, f4).y) > 1.2) f4 -= Math.Sign(Malla.Metros(x4, f4).y);
            Assert.That(t.Tender(x1 - 12, f1, x1 + 12, f1, false).Error, Does.Contain("juntas"), "a 15 grados se rozan"); Assert.That(t.Tender(x4, f4, x4 + 12, f4, false).Error, Does.Contain("juntas"), "no puede acabar pegada a otra");
            Assert.That(t.Tender(Medio(0).x, Medio(0).f, x4 + 12, f4, false).Error, Does.Contain("curva")); Bien(t.Tender(x4 + 3, f4, x4 + 15, f4, false)); Bien(t.Tender(x4 - 10, f4, x4 + 15, f4, false));
            var u = Tiende(t, 0, 0, 0, 14, 2); Assert.That(u.Tender(x4 - 10, f4, x4 + 15, f4, false).Error, Does.Contain("desvío"));
            Assert.That(t.Tender(Medio(3).x, Medio(3).f + 20, Medio(3).x + 60, Medio(3).f + 20, false).Error, Does.Contain("terreno"));
            // La línea general tampoco se cruza en diagonal.
            var (lx, lf) = Malla.Cerca(4, 90 * C, t.Salida.Fila * F); Assert.That(t.Tender(lx - 6, lf, lx + 6, lf, false).Error, Does.Contain("línea general"));
        }

        [Test]
        public void Un_edificio_girado_choca_solo_con_lo_que_pisa()
        {
            var t = Tiende(Ancho(), 3, -15, 0, 15, 0); var (x, f) = Medio(3); t = Bien(t.PonerObjeto("silo_grano", x, f, false)); var h = t.Huella(t.Objetos.Last()).Single(); Assert.That(h.malla, Is.EqualTo(3)); Assert.That(h.x1 - h.x0, Is.EqualTo(22.2).Within(1e-9));
            // Su caja sin girar ocupa mucho más: en las esquinas de ella cabe otra cosa.
            var c = h.Caja; var esquina = Malla.Cerca(0, c.x1 - 2, c.y0 + 2); var otra = t.PonerObjeto("farola_playa", esquina.x, esquina.fila, false); Assert.That(otra.Error, Is.Null); var medio = h.Esquinas; var m = Malla.Cerca(0, medio.Average(p => p.x), medio.Average(p => p.y)); Assert.That(t.PonerObjeto("torre_alumbrado", m.x, m.fila, false).Error, Does.Contain("choca"));
            Assert.That(t.PonerObjeto("silo_grano", Malla.Cerca(0, Malla.Metros(x, f).x, 0).x, Malla.Cerca(0, 0, Malla.Metros(x, f).y).fila, false).Error, Does.Contain("vía por en medio"));
        }

        /// <summary>Un andén se acorta con lo que tenga delante, también si está girado de otra forma.</summary>
        [Test]
        public void El_anden_de_una_estacion_girada_se_acorta_con_lo_que_encuentra()
        {
            var t = Pone(Tiende(Ancho(), 2, -20, 0, 20, 0), 2, "edificio_viajeros", 0, 0); var o = t.Objetos.Last(); Assert.That(t.Anden(o), Is.EqualTo((-60.0, 60.0))); var suelo = t.SueloDeAnden(o).Value; Assert.That(suelo.x1 - suelo.x0, Is.EqualTo(138).Within(1e-9));
foreach (int m in new[] { 2, 0, 5 })
            {
                // Una farola en medio del andén, a unos 50 m de la estación.
                var q = Enumerable.Range(0, 40).Select(i => Malla.AlPlano(2, suelo.x1 - 12 - i * 0.7, (suelo.y0 + suelo.y1) / 2)).Select(p => (p, n: Malla.Cerca(m, p.x, p.y))).First(x => Lejos(x.p, Malla.Metros(x.n.x, x.n.fila)) < 1).n;
                var c = t.PonerObjeto("farola_playa", q.x, q.fila, false); Assert.That(c.Error, Is.Null); var (desde, hasta) = c.Resultado.Anden(o).Value; Assert.That(desde, Is.EqualTo(-60)); Assert.That(hasta, Is.InRange(24, 54), $"malla {m}");
            }
        }

        [Test]
        public void Un_cargadero_girado_solo_carga_dentro_de_su_zona()
        {
            var (m, _) = Mundo.Inventar(Cat, Datos.Trazado(2), new[] { "pueblo", "monte" }, "pequeno", 5); var z = m.Zonas[0]; double cx = (z.X + z.HastaX) * C / 2, cy = (z.Fila + z.HastaFila) * F / 2;
            for (int k = 0; k < Malla.Cuantas; k++) { var (x, f) = Malla.Cerca(k, cx, cy); Assert.That(m.ZonaEn(x, f), Is.EqualTo(z)); (x, f) = Malla.Cerca(k, z.X * C - 60, cy); Assert.That(z.Contiene(x, f), Is.False); }
        }
    }
}
