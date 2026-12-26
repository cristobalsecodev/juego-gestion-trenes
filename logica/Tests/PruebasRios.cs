using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>El río que cruza el mapa y los puentes que hacen falta para pasarlo.</summary>
    public class PruebasRios
    {
        static readonly Catalogo Cat = Datos.Catalogo;
        const double C = Trazado.CeldaM, F = Trazado.SeparacionM;
        static Trazado Bien(Trazado.Cambio c) { Assert.That(c.Error, Is.Null); return c.Resultado; }
        static (Mundo mundo, Trazado trazado) Mapa(ulong semilla, string tamano, int escarpado, bool rio = true)
        {
            var azar = new Azar(semilla); var ids = Cat.Mundo.Zonas.Select(z => z.Id).ToList(); azar.Barajar(ids);
            return Mundo.Inventar(Cat, Datos.Trazado(2), ids.Take(Cat.Mundo.Tamanos.First(t => t.Id == tamano).Zonas), tamano, semilla, escarpado, rio);
        }
        static double Lejos((double x, double y) p, double x0, double y0, double x1, double y1) => Math.Sqrt(Math.Pow(Math.Max(0, Math.Max(x0 - p.x, p.x - x1)), 2) + Math.Pow(Math.Max(0, Math.Max(y0 - p.y, p.y - y1)), 2));

        // ---- el río

        [Test]
        public void Cruza_el_mapa_sin_tocar_nada_y_baja_siempre([Values("pequeno", "mediano", "grande")] string tamano, [Values(0, 45, 100)] int escarpado)
        {
            int separan = 0, hay = 0; const int mapas = 8;
            for (ulong s = 1; s <= mapas; s++)
            {
                var (m, t) = Mapa(s, tamano, escarpado); var rio = m.Relieve?.Rio; if (rio == null) continue; hay++; var c = rio.Cauce; var l = t.Limites; string donde = $"{tamano} {escarpado} {s}"; int mar = m.Mar(Cat);
                foreach (var z in m.Zonas) foreach (var p in c) Assert.That(Lejos((p.x, p.y), z.X * C, z.Fila * F, z.HastaX * C, z.HastaFila * F), Is.GreaterThan(Rio.MedioM(p.hondo)), $"{donde}: {z.Nombre}");
                foreach (var p in t.Piezas) foreach (var e in p.Esquinas) Assert.That(rio.Dentro(e.x, e.y), Is.EqualTo(0), donde); for (int x = 0; x < 3000; x += 40) Assert.That(rio.Dentro(t.Salida.X * C + x, t.Salida.Fila * F), Is.EqualTo(0), $"{donde}: la línea general");
                foreach (var p in c) for (int lado = -1; lado <= 1; lado++) Assert.That(m.Relieve.Altura(p.x + lado * 20, p.y), Is.LessThan(1), $"{donde}: hay un monte encima");
                bool Fuera((double x, double y, double hondo) p) => p.x < l.XMin * C || p.y < l.FilaMin * F || p.y > l.FilaMax * F; Assert.That(Fuera(c[0]) && Fuera(c[c.Count - 1]), donde); Assert.That(c.All(p => p.x < l.XMax * C), $"{donde}: por la derecha no");
                if (mar != 0) { Assert.That(mar > 0 ? c[0].y > l.FilaMax * F : c[0].y < l.FilaMin * F, $"{donde}: acaba en el mar"); Assert.That(c[0].hondo, Is.LessThan(1.6)); }
                // El fondo del valle, desde donde acaba: no baja nunca más que un palmo de lo que ya había subido.
                double alto = double.MinValue; foreach (var p in c) { double fondo = m.Relieve.Suelo(p.x, p.y) - p.hondo; Assert.That(fondo, Is.GreaterThan(alto - 1), donde); alto = Math.Max(alto, fondo); Assert.That(p.hondo, Is.InRange(0.9, 22.6)); }
                if (m.Zonas.Any(z => rio.Separa(l.XMax * C, 0, (z.X + z.HastaX) * C / 2, (z.Fila + z.HastaFila) * F / 2))) separan++;
            }
            Assert.That(hay, Is.GreaterThanOrEqualTo(mapas - 1)); Assert.That(separan, Is.GreaterThanOrEqualTo(tamano == "pequeno" ? 3 : mapas - 1));
        }

        /// <summary>Sus dos orillas no se cruzan en las curvas.</summary>
        [Test]
        public void No_se_dobla_mas_de_lo_que_mide_su_valle()
        {
            for (ulong s = 1; s <= 20; s++)
            {
                var rio = Mapa(s, "mediano", 100).mundo.Relieve.Rio; if (rio == null) continue; var c = rio.Cauce;
                foreach (int lado in new[] { -1, 1 }) for (int i = 1; i + 2 < c.Count; i++)
                {
                    (double x, double y) Orilla(int k) { double dx = c[k + 1].x - c[k - 1].x, dy = c[k + 1].y - c[k - 1].y, d = Math.Sqrt(dx * dx + dy * dy), w = lado * Rio.MedioM(c[k].hondo); return (c[k].x - dy / d * w, c[k].y + dx / d * w); }
                    var (a, b) = (Orilla(i), Orilla(i + 1)); Assert.That((b.x - a.x) * (c[i + 1].x - c[i].x) + (b.y - a.y) * (c[i + 1].y - c[i].y), Is.GreaterThan(0), $"mapa {s}");
                }
            }
        }

        [Test]
        public void Ponerlo_no_cambia_donde_caen_las_zonas_y_se_guarda_con_la_partida()
        {
            foreach (int escarpado in new[] { 0, 60 })
            {
                var (m, t) = Mapa(4, "mediano", escarpado); var (sin, u) = Mapa(4, "mediano", escarpado, false); Assert.That(sin.Relieve?.Rio, Is.Null); Assert.That(m.Zonas.Select(z => (z.Tipo, z.X, z.Fila)), Is.EqualTo(sin.Zonas.Select(z => (z.Tipo, z.X, z.Fila)))); Assert.That(t.AJson(), Is.EqualTo(u.AJson()));
                Assert.That(Json.Escribir(Mapa(4, "mediano", escarpado).mundo), Is.EqualTo(Json.Escribir(m)), "la misma semilla da el mismo");
                var p = Partida.Nueva(Cat, t, 4, mundo: m); var q = Partida.Cargar(Cat, p.Guardar()); Assert.That(q.Guardar(), Is.EqualTo(p.Guardar())); Assert.That(q.Mundo.Relieve.Rio.Cauce, Is.EqualTo(m.Relieve.Rio.Cauce)); Assert.That(p.Guardar(), Does.Not.Contain("cauce"));
                Assert.That(Partida.Nueva(Cat, u, 4, mundo: sin).Guardar(), Does.Not.Contain("\"rio\""));
            }
        }

        // ---- los puentes

        /// <summary>Un río que baja recto por X = -40 celdas, con el valle así de hondo.</summary>
        static Partida ConRio(double hondo, bool cuesta = false)
        {
            var rio = new Rio(); for (int y = -1500; y <= 1500; y += 60) rio.Puntos.Add(new Rio.Punto { X = -540, Y = y, HondoDm = (int)(hondo * 10) });
            var suelo = cuesta ? new Cuestas { Milesimas = 25, X = -140, Y = -60, Columnas = 260, Filas = 120, Rellanos = { new Rellano { X = -1600, Y = -600, HastaX = -1000, HastaY = -200 }, new Rellano { X = 200, Y = -600, HastaX = 1500, HastaY = 200, AltoM = 12 } } } : null;
            var p = Partida.Nueva(Cat, Datos.Trazado(2), 11, mundo: new Mundo { Tamano = "pequeno", Semilla = "1", Relieve = new Relieve { Rio = rio, Cuestas = suelo } }); foreach (var c in p.Patio.Cortes.ToList()) if (!c.Vehiculos.Contains(p.Maniobras)) p.Patio.Quitar(c);
            Assert.That(p.Construir(Datos.Trazado(2).ConTerreno(new Trazado.Terreno { XMin = -120, XMax = 102, FilaMin = -120, FilaMax = 100 })), Is.Null); return p;
        }
        static void Hacer(Partida p, Trazado.Cambio c) => Assert.That(p.Construir(Bien(c)), Is.Null);
        static Tramo Larga(Partida p) => p.Patio.Red.Definicion.Tramos.OrderByDescending(t => t.LongitudM).First(t => t.Piezas[0].Fila == -60);

        [Test]
        public void La_via_que_cruza_el_valle_va_por_un_puente()
        {
            foreach (double hondo in new[] { 1.4, 4, 9, 20 })
            {
                var p = ConRio(hondo); var c = p.Trazado.Tender(-80, -60, 0, -60, true); var previsto = p.Trazado.Puentes(c.Piezas).Single(); Hacer(p, c); var t = p.Trazado; var (desde, hasta) = t.Puentes(Larga(p)).Single(); Assert.That(previsto, Is.EqualTo((desde, hasta)));
                Assert.That(hasta - desde, Is.EqualTo(2 * (Rio.MedioM(hondo) + 3)).Within(0.5)); Assert.That((desde + hasta) / 2, Is.EqualTo(40 * C).Within(0.5)); Assert.That(p.Mundo.Relieve.Rio.Hondo(-540, -60 * F), Is.EqualTo(hondo).Within(0.01));
                Assert.That(t.Puentes(t.Compilar().Tramos.First(v => v.Piezas[0].Fila == 0)), Is.Empty, "la playa");
                var m = Montaje.Puentes(t).Single(); Assert.That(m.Metalico, Is.EqualTo(hondo < 7)); Assert.That(m.Vanos * m.VanoM, Is.GreaterThanOrEqualTo(hasta - desde - 9.01)); Assert.That(m.Modelo, Does.Contain(hondo < 7 ? "Celosia" : hondo < 10 ? "Viaducto_1" : "Viaducto_Alto")); if (!m.Metalico) Assert.That(m.VanoM / m.ModeloM, Is.InRange(0.8, 1.25));
                Assert.That((m.Linea[0].X + m.Linea[m.Linea.Count - 1].X) / 2, Is.EqualTo(-540).Within(0.5)); Assert.That(m.Linea.Zip(m.Linea.Skip(1), (a, b) => Math.Abs(b.X - a.X)).Sum(), Is.EqualTo(m.Vanos * m.VanoM).Within(0.01));
            }
        }

        /// <summary>El metálico solo cabe en una vía recta y sola. Con otra al lado, una curva o un desvío, se hace de arcos y todo sigue pudiéndose.</summary>
        [Test]
        public void Encima_puede_haber_curvas_desvios_y_varias_vias()
        {
            var p = ConRio(4); Hacer(p, p.Trazado.Tender(-80, -60, 0, -60, true)); Hacer(p, p.Trazado.Tender(-80, -40, 0, -40, false)); Assert.That(Montaje.Puentes(p.Trazado).Count(m => m.Metalico), Is.EqualTo(2), "lejos una de otra");
            Hacer(p, p.Trazado.Tender(-80, -61, 0, -61, false)); Assert.That(Montaje.Puentes(p.Trazado).Count(m => m.Metalico), Is.EqualTo(1), "dos juntas"); Assert.That(Montaje.Puentes(p.Trazado).Count, Is.EqualTo(3));
            Hacer(p, p.Trazado.Unir(-44, -40, -24, -44, false)); Assert.That(Montaje.Puentes(p.Trazado).Any(m => m.Metalico), Is.False, "con un desvío"); foreach (var m in Montaje.Puentes(p.Trazado)) Assert.That(m.Vanos, Is.GreaterThan(0));
            var curva = p.Trazado.Unir(-44, 40, -14, 60, false); Assert.That(curva.Error, Is.Null); Assert.That(p.Trazado.Puentes(curva.Piezas).Count, Is.EqualTo(1)); Hacer(p, curva); var doblado = Montaje.Puentes(p.Trazado).Single(m => m.Linea[0].Z < -30 * F); Assert.That(doblado.Metalico, Is.False); Assert.That(Math.Abs(Postura.Normal(doblado.Linea[0].Rumbo - doblado.Linea[doblado.Linea.Count - 1].Rumbo)), Is.GreaterThan(2));
            // Lo que va por un puente de un tramo y sigue en el de después no deja un hueco entre los dos.
            var rio = p.Mundo.Relieve.Rio;
            foreach (var v in p.Patio.Red.Definicion.Tramos)
            {
                var suyos = p.Trazado.Puentes(v); double s = 0; var e = v.Piezas.SelectMany(z => z.Esquinas).ToList();
                for (int i = 0; i + 1 < e.Count; i++) { double d = Math.Sqrt(Math.Pow(e[i + 1].x - e[i].x, 2) + Math.Pow(e[i + 1].y - e[i].y, 2)); for (double q = 0; q < d; q += 2) if (rio.Dentro(e[i].x + (e[i + 1].x - e[i].x) * q / d, e[i].y + (e[i + 1].y - e[i].y) * q / d) > 0) Assert.That(suyos.Any(x => x.desde <= s + q + 0.1 && x.hasta >= s + q - 0.1), $"{v.Id} {s + q:0}"); s += d; }
            }
        }

        [Test]
        public void En_un_puente_metalico_no_hay_postes_pero_si_hilo()
        {
            int Postes(double hondo) { var p = ConRio(hondo); Hacer(p, p.Trazado.Tender(-80, -60, 0, -60, true)); var m = Montaje.Puentes(p.Trazado).Single(); double a = m.Linea[0].X, b = m.Linea[m.Linea.Count - 1].X; var c = Montaje.Catenaria(p.Trazado).Where(x => Math.Abs(x.Postura.Z - 60 * F) < 9).ToList(); Assert.That(c.Where(x => x.Modelo.Contains("Vano")).Sum(x => x.Largo * (x.Modelo.EndsWith("50") ? 50 : 30)), Is.EqualTo(80 * C).Within(2)); return c.Count(x => !x.Modelo.Contains("Vano") && x.Postura.X > a - 1 && x.Postura.X < b + 1); }
            Assert.That(Postes(5), Is.EqualTo(0)); Assert.That(Postes(20), Is.GreaterThan(0));
        }

        [Test]
        public void Las_piezas_de_un_puente_metalico_van_seguidas_de_estribo_a_estribo()
        {
            var p = ConRio(4); Hacer(p, p.Trazado.Tender(-80, -60, 0, -60, false)); var m = Montaje.Puentes(p.Trazado).Single(); var piezas = Montaje.PuentesMetalicos(p.Trazado); List<PiezaMontada> De(string n) => piezas.Where(q => q.Modelo.EndsWith(n)).ToList();
            var (e, v) = (De("/Estribo_1"), piezas.Where(q => q.Modelo == m.Modelo).ToList()); Assert.That(e.Count, Is.EqualTo(2)); Assert.That(v.Count, Is.EqualTo(m.Vanos)); Assert.That(De("/Pila_1").Count, Is.EqualTo(m.Vanos - 1)); Assert.That(piezas.Count, Is.EqualTo(2 * m.Vanos + 1));
            Assert.That(e[1].Postura.X - e[0].Postura.X, Is.EqualTo(m.Vanos * m.VanoM).Within(1e-6)); Assert.That(v[0].Postura.X, Is.EqualTo(e[0].Postura.X).Within(1e-6)); Assert.That(piezas.Select(q => q.Postura.Z), Is.All.EqualTo(e[0].Postura.Z).Within(1e-6));
            Assert.That(Montaje.Todo(p.Trazado).Count(q => q.Modelo == m.Modelo), Is.EqualTo(m.Vanos)); Hacer(p, p.Trazado.Tender(-80, -61, 0, -61, false)); Assert.That(Montaje.PuentesMetalicos(p.Trazado), Is.Empty, "con otra al lado, de piedra");
        }

        [Test]
        public void No_se_puede_poner_un_edificio_ni_un_anden_en_el_rio()
        {
            var p = ConRio(4); Assert.That(p.Trazado.PonerObjeto("silo_grano", -40, 40, false).Error, Does.Contain("río")); Hacer(p, p.Trazado.PonerObjeto("silo_grano", -46, 40, false)); Assert.That(p.Trazado.PonerObjeto("silo_grano", -40, 40, false).Error, Does.Contain("río"), "también después de construir");
            // El andén se queda en la orilla.
            Hacer(p, p.Trazado.Tender(-80, -60, 0, -60, true)); var estacion = Cat.Construcciones.Values.First(x => x.Anden != null).Id; var c = p.Trazado.PonerObjeto(estacion, -43, -60, false); Assert.That(c.Error, Is.Null); var (x0, y0, x1, y1) = c.Resultado.SueloDeAnden(c.Objeto).Value; Assert.That(p.Mundo.Relieve.Rio.Toca(new Rectangulo(0, x0, y0, x1, y1)), Is.False);
            var seco = Bien(Bien(Datos.Trazado(2).ConTerreno(p.Trazado.Limites).Tender(-80, -60, 0, -60, true)).PonerObjeto(estacion, -43, -60, false)); var ancho = seco.SueloDeAnden(seco.Objetos[seco.Objetos.Count - 1]).Value; Assert.That(ancho.x1, Is.GreaterThan(x1));
        }

        /// <summary>A los trenes les da igual: ni se paran ni van más despacio. Tampoco donde el suelo sube.</summary>
        [Test]
        public void Los_trenes_lo_cruzan_como_si_nada([Values] bool cuesta)
        {
            var p = ConRio(cuesta ? 15 : 4, cuesta); Hacer(p, p.Trazado.Tender(-100, -60, 60, -60, true)); var v = Larga(p); var l = Datos.Loco("L", "renfe_333", false); p.Patio.Colocar(new[] { l, Datos.Vagon("V1"), Datos.Vagon("V2") }.ToList(), v.Id, 500); p.Patio.Conducir(l);
            double Mitad() => p.Patio.CorteDe(l).Ocupacion().Average(o => (o.desde + o.hasta) / 2); var con = new Conductor { Ayuda = true, VelocidadKmh = 40, Hacia = 1 }; double t = 0; while (Mitad() < 1300) { con.Mandar(p); p.Avanzar(0.05); t += 0.05; Assert.That(t, Is.LessThan(300)); }
            Assert.That(t, Is.LessThan(160)); Assert.That(p.Trazado.Puentes(v).Count, Is.EqualTo(1)); Assert.That(v.Alturas != null, Is.EqualTo(cuesta));
        }
    }
}
