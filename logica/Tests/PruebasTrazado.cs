using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    public class PruebasTrazado
    {
        static Trazado Bien(Trazado.Cambio c) { Assert.That(c.Error, Is.Null); return c.Resultado; }
        static List<string> Ids(Trazado t) => t.Compilar().Tramos.Select(x => x.Id).OrderBy(x => x).ToList();

        [Test]
        public void La_playa_1_es_la_de_siempre()
        {
            var red = Datos.Red();
            Assert.That(red.Nodos.Values.Where(n => n.Tipo == TipoNodo.Desvio).Select(n => n.Id), Is.EquivalentTo(new[] { "d1", "d2", "d3", "d4", "d5", "d6" }));
            Assert.That((red.Nodos["d1"].Tronco, red.Nodos["d1"].Recta), Is.EqualTo(("mango.B", "v1.A"))); Assert.That(red.Nodos["d5"].Desviada, Is.EqualTo("v2.B"));
            Assert.That(red.Nodos.Values.Count(n => n.Tipo == TipoNodo.Topera), Is.EqualTo(5)); Assert.That(red.Nodos.Values.Count(n => n.Tipo == TipoNodo.Salida), Is.EqualTo(1));
            Assert.That(red.Tramos["v1"].LongitudM, Is.EqualTo(29 * 13.5).Within(1e-6));
        }

        [Test]
        public void Una_via_nueva_se_une_con_un_desvio_y_recibe_numero()
        {
            var t = Bien(Datos.Trazado().Tender(12, 4, 27, 5, true));       // sigue la diagonal y abre la vía 6
            var red = new Red(t.Compilar());
            Assert.That(red.Tramos["v6"].Nombre, Is.EqualTo("Vía 6")); Assert.That(red.Tramos["v6"].Electrificado); Assert.That(red.Nodos["d7"].Tipo, Is.EqualTo(TipoNodo.Desvio));
            Assert.That(red.Tramos["v5"].Nombre, Is.EqualTo("Vía 5"));
            var u = Bien(t.Levantar(red.Tramos["v6"].Piezas)); Assert.That(Ids(u), Is.EqualTo(Ids(Datos.Trazado())));
        }

        [Test]
        public void Al_acortar_una_via_conserva_su_nombre()
        {
            var t = Bien(Datos.Trazado().Levantar(-20, 0, -6, 0)); Assert.That(Ids(t), Is.EqualTo(Ids(Datos.Trazado())));
            Assert.That(new Red(t.Compilar()).Tramos["mango"].LongitudM, Is.EqualTo(6 * 13.5).Within(1e-6));
        }

        [Test]
        public void Se_puede_dibujar_de_derecha_a_izquierda()
        {
            // La diagonal va donde se empieza a dibujar: aquí, en el extremo derecho.
            var t = Bien(Datos.Trazado().Tender(33, 5, 27, 4, false)); Assert.That(t.Tiene(new Pieza(30, 4, 1)) && t.Tiene(new Pieza(27, 4, 0)));
            var red = new Red(t.Compilar()); Assert.That(red.Nodos["n33_5"].Tronco, Is.EqualTo("v5.B"));
        }

        [TestCase(5, 0, 8, -1, "", false)]       // a cinco celdas de D1 cabe
        [TestCase(1, 0, 8, -1, "", false)]       // en cuanto sale, pero un poco más allá sí
        [TestCase(1, 0, 4, -1, "No cabe", true)]
        [TestCase(3, 1, 6, 0, "caben tantas", true)]
        [TestCase(45, 0, 50, 1, "línea general", true)]
        [TestCase(10, 8, 20, 9, "terreno", true)]
        [TestCase(14, 0, 20, 0, "ya hay vía", true)]
        public void Dice_por_que_no_se_puede(int x0, int f0, int x1, int f1, string motivo, bool falla)
        {
            var c = Datos.Trazado().Tender(x0, f0, x1, f1, true);
            if (falla) Assert.That(c.Error, Does.Match(motivo)); else Assert.That(c.Error, Is.Null);
        }

        [Test]
        public void Dos_vias_se_pueden_cruzar_sin_unirse()
        {
            // De la fila 5 a la 7, cruzando una vía recta en la 6.
            var t = Bien(Bien(Datos.Trazado().Tender(30, 6, 50, 6, true)).Tender(36, 5, 42, 7, true));
            var red = new Red(t.Compilar()); Assert.That(red.Nodos.Values.Count(n => n.Tipo == TipoNodo.Desvio), Is.EqualTo(6));
            Assert.That(red.Tramos.Values.Count(x => x.Piezas.Any(p => p.Fila == 6 && p.Baja == 0)), Is.EqualTo(1));
        }

        [Test]
        public void No_se_toca_una_via_con_un_vehiculo_encima()
        {
            var p = Partida.Nueva(Datos.Catalogo, Datos.Trazado(), 1);      // la de maniobras está en el mango
            Assert.That(p.Construir(Bien(p.Trazado.Levantar(-20, 0, -8, 0))), Is.Null);
            Assert.That(p.Construir(p.Trazado.Levantar(-8, 0, -2, 0).Resultado), Does.Contain("vehículo encima"));
            Assert.That(p.Trazado.Levantar(-8, 0, 0, 0).Error, Does.Contain("De ahí sale un desvío"));
            Assert.That(p.Trazado.Tiene(new Pieza(-5, 0, 0)));
        }

        [Test]
        public void La_ruta_pone_las_agujas_y_avisa_si_hay_que_ir_y_volver()
        {
            var patio = new Patio(Datos.Red()); var l = Datos.Loco("L"); var c = patio.Colocar(new[] { l }, "mango", 100);
            var r = Ruta.Buscar(patio, c, "v4"); Assert.That((r.Hacia, r.ConVuelta), Is.EqualTo((1, false)));
            Assert.That(r.Agujas, Is.EqualTo(new[] { ("d1", true), ("d2", false), ("d3", false), ("d4", true) }));
            patio.Quitar(c); c = patio.Colocar(new[] { l }, "v3", 100);
            r = Ruta.Buscar(patio, c, "v1"); Assert.That((r.Hacia, r.ConVuelta), Is.EqualTo((-1, true)));
            Assert.That(r.Agujas, Is.EqualTo(new[] { ("d3", true), ("d2", false), ("d1", true) }));
            Assert.That(Ruta.Buscar(patio, c, "v3").Hacia, Is.Zero);
        }

        // Cambios al azar con vehículos por medio: nada se mueve de su sitio, las vías siguen siendo válidas y se guarda bien.
        [Test]
        public void Construir_al_azar_no_descoloca_nada([Values(0, 1, 2, 3)] int parte)
        {
            int hechos = 0, encima = 0, imposibles = 0, viajes = 0;
            for (int s = parte * 25; s < (parte + 1) * 25; s++)
            {
                var p = Partida.Nueva(Datos.Catalogo, Datos.Trazado(), (ulong)s + 1); var azar = new Azar((ulong)s + 1000);
                foreach (var t in p.Esperan.ToList()) { p.DarEntrada(t.Numero); p.Patio.PonerAguja("d5", t.Numero == 1); p.Patio.Desplazar(200 + azar.Entre(0, 150)); }
                for (int i = 0; i < 60; i++)
                {
                    var via = azar.Elegir(p.Trazado.Piezas.ToList()); int x = via.X, f = via.Fila;
                    var c = azar.Entre(0, 9) switch
                    {
                        0 => p.Trazado.Levantar(azar.Elegir(p.Patio.Red.Definicion.Tramos).Piezas),
                        1 => p.Trazado.Levantar(x, f, x + azar.Entre(-6, 6), f + azar.Entre(-1, 1)),
                        2 => p.Trazado.Electrificar(azar.Elegir(p.Patio.Red.Definicion.Tramos).Piezas, azar.Entre(0, 1) == 0),
                        _ => p.Trazado.Tender(x, f, x + azar.Entre(-20, 20), f + azar.Entre(-2, 2), azar.Entre(0, 1) == 0),
                    };
                    if (c.Error != null) { imposibles++; Assert.That(c.Resultado, Is.Null); continue; }
                    var antes = Donde(p); string error = p.Construir(c.Resultado);
                    if (error != null) { encima++; Assert.That(error, Does.Contain("encima")); } else hechos++;
                    var ahora = Donde(p); Assert.That(ahora.Keys, Is.EquivalentTo(antes.Keys));
                    foreach (var k in antes.Keys) Assert.That(Math.Abs(ahora[k].x - antes[k].x) + Math.Abs(ahora[k].fila - antes[k].fila), Is.LessThan(1e-6), $"semilla {s}, cambio {i}: se ha movido {k}");
                    string g = p.Guardar(); Assert.That(Partida.Cargar(Datos.Catalogo, g).Guardar(), Is.EqualTo(g));
                    // Y se puede seguir conduciendo.
                    p.Patio.Conducir(azar.Elegir(p.Patio.Vehiculos.Where(v => v.EsLocomotora).ToList())); if (p.Patio.Desplazar(azar.Entre(-80, 80)) > 1) viajes++;
                    foreach (var n in p.Patio.Red.Nodos.Values.Where(n => n.Tipo == TipoNodo.Desvio)) if (azar.Entre(0, 2) == 0) p.Patio.PonerAguja(n.Id, !n.ADesviada);
                }
            }
            TestContext.WriteLine($"{hechos} cambios hechos, {encima} con un vehículo encima, {imposibles} imposibles, {viajes} viajes");
            Assert.That(hechos, Is.GreaterThan(300)); Assert.That(encima, Is.GreaterThan(20));
        }

        // Dónde cae cada extremo de cada vehículo en la cuadrícula.
        static Dictionary<string, (double x, double fila)> Donde(Partida p)
        {
            var r = new Dictionary<string, (double, double)>();
            foreach (var c in p.Patio.Cortes)
                foreach (var v in c.Vehiculos)
                    for (int e = 0; e < 2; e++)
                    {
                        double d = c.InicioDe(v) + (v.Girado == (e == 0) ? 0 : v.LongitudM);
                        var (paso, m) = c.Punto(d); if (!paso.Directo) m = paso.Tramo.LongitudM - m;
                        var z = paso.Tramo.Piezas[0]; foreach (var q in paso.Tramo.Piezas) { z = q; if (m <= q.LargoM) break; m -= q.LargoM; }
                        double k = m / z.LargoM; r[v.Id + "." + e] = (z.X + (z.FinX - z.X) * k, z.Fila + z.Baja * k);
                    }
            return r;
        }
    }
}
