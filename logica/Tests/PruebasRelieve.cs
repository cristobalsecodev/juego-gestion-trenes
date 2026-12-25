using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    public class PruebasRelieve
    {
        static readonly Catalogo Cat = Datos.Catalogo;
        const double C = Trazado.CeldaM, F = Trazado.SeparacionM;
        static Trazado Playa(string id = "patio_2") => Trazado.DesdeJson(File.ReadAllText(Path.Combine(Datos.Carpeta, "patios", id + ".json")), Cat.Construcciones);
        static (Mundo mundo, Trazado trazado) Mapa(ulong semilla, string tamano, int escarpado, string playa = "patio_2")
        {
            var azar = new Azar(semilla); var ids = Cat.Mundo.Zonas.Select(z => z.Id).ToList(); azar.Barajar(ids);
            return Mundo.Inventar(Cat, Playa(playa), ids.Take(Cat.Mundo.Tamanos.First(t => t.Id == tamano).Zonas), tamano, semilla, escarpado);
        }
        static double Alto(Mundo m) => m.Relieve == null ? 0 : m.Relieve.Alturas().Alturas.DefaultIfEmpty(0).Max();
        static int ConMonte(Mundo m) => m.Relieve == null ? 0 : m.Relieve.Alturas().Alturas.Count(h => h > Relieve.LlanoM);

        [Test]
        public void La_barra_hace_el_mapa_mas_escarpado_sin_mover_las_zonas()
        {
            for (ulong s = 1; s <= 8; s++)
            {
                var mapas = new[] { 0, 20, 60, 100 }.Select(e => Mapa(s, "mediano", e)).ToList();
                Assert.That(mapas[0].mundo.Relieve, Is.Null); Assert.That(mapas.Select(m => string.Join(" ", m.mundo.Zonas.Select(z => $"{z.Tipo} {z.X} {z.Fila}"))).Distinct().Count(), Is.EqualTo(1));
                Assert.That(mapas.Select(m => m.trazado.AJson()).Distinct().Count(), Is.EqualTo(1), "tampoco cambian los edificios");
                for (int i = 1; i < 4; i++) Assert.That(ConMonte(mapas[i].mundo), Is.GreaterThan(ConMonte(mapas[i - 1].mundo)), $"{s}");
                Assert.That(Alto(mapas[1].mundo), Is.InRange(8, 55)); Assert.That(Alto(mapas[3].mundo), Is.InRange(70, 210));
            }
        }

        /// <summary>Donde hay vías, zonas o mar no hay monte, y a cada zona se puede ir por lo llano.</summary>
        [Test]
        public void La_playa_y_las_zonas_quedan_llanas_y_siempre_se_puede_rodear([Values("pequeno", "mediano", "grande")] string tamano, [Values(35, 100)] int escarpado, [Values(0, 1, 2)] int tanda)
        {
            for (ulong s = 1 + (ulong)tanda * 8; s <= 8 + (ulong)tanda * 8; s++)
            {
                var (m, t) = Mapa(s, tamano, escarpado, s % 2 == 0 ? "patio_2" : "patio_linea"); var r = m.Relieve;
                foreach (var z in m.Zonas) for (int x = z.X; x <= z.HastaX; x += 2) for (int f = z.Fila; f <= z.HastaFila; f += 3) Assert.That(r.Altura(x * C, f * F), Is.EqualTo(0), z.Nombre);
                foreach (var p in t.Piezas) Assert.That(r.Altura(p.X * C, p.Fila * F), Is.EqualTo(0));
                for (int x = 0; x < 3000; x += 50) Assert.That(r.Altura(t.Salida.X * C + x, 0), Is.EqualTo(0), "la línea general");
                if (m.Mar(Cat) != 0) for (int x = t.Limites.XMin; x < t.Limites.XMax; x += 3) Assert.That(r.Altura(x * C, m.Mar(Cat) > 0 ? t.Limites.FilaMax * F : t.Limites.FilaMin * F), Is.EqualTo(0), "la costa");
                Assert.That(Rodeando(m, t), Is.EqualTo(m.Zonas.Count), $"{tamano} {s}");
            }
        }

        // A cuántas zonas se llega desde la playa por una franja llana de 60 metros, dentro del mapa y sin pasar por otra zona.
        static int Rodeando(Mundo m, Trazado t)
        {
            var l = t.Limites; int inicio = t.Piezas.Where(p => p.Fila == 0 && p.FinFila == 0).Min(p => p.X); var visto = new HashSet<(int, int)> { (inicio, 0) }; var cola = new Queue<(int x, int f)>(visto); var llega = new HashSet<Zona>();
            while (cola.Count > 0)
            {
                var (x, f) = cola.Dequeue();
                foreach (var (a, b) in new[] { (x + 1, f), (x - 1, f), (x, f + 3), (x, f - 3) })
                {
                    if (a < l.XMin || a > l.XMax || b < l.FilaMin || b > l.FilaMax || !visto.Add((a, b))) continue;
                    if (m.ZonaEn(a, b) is Zona z) { llega.Add(z); continue; }
                    bool llano = true; for (int i = -2; i <= 2 && llano; i++) for (int j = -2; j <= 2 && llano; j++) llano = m.Relieve.Altura((a + i) * C, (b + j * 3) * F) <= 1;
                    if (llano) cola.Enqueue((a, b));
                }
            }
            return llega.Count;
        }

        /// <summary>Con el mapa escarpado, para ir derecho a las zonas hay que hacer túneles; y con lomas, menos.</summary>
        [Test]
        public void El_camino_recto_atraviesa_montes()
        {
            // Túnel de media y parte de los caminos que tienen alguno, en los tres tamaños de mapa.
            double[] Media(int escarpado)
            {
                var r = new List<double>();
                foreach (string tamano in new[] { "pequeno", "mediano", "grande" })
                    for (ulong s = 1; s <= 8; s++)
                    {
                        var (m, t) = Mapa(s, tamano, escarpado); int inicio = t.Piezas.Where(p => p.Fila == 0 && p.FinFila == 0).Min(p => p.X);
                        foreach (var z in m.Zonas) { double x = (z.X + z.HastaX) / 2.0 * C - inicio * C, y = (z.Fila + z.HastaFila) / 2.0 * F; r.Add(Enumerable.Range(0, 400).Count(i => m.Relieve.Altura(inicio * C + x * i / 400, y * i / 400) >= Relieve.TunelM) * Math.Sqrt(x * x + y * y) / 400); }
                    }
                return new[] { r.Average(), r.Count(x => x > 0) / (double)r.Count };
            }
            var poco = Media(25); var mucho = Media(100); TestContext.WriteLine($"{poco[0]:0} {poco[1]:0.00} | {mucho[0]:0} {mucho[1]:0.00}");
            Assert.That(mucho[1], Is.GreaterThan(0.6)); Assert.That(poco[1], Is.GreaterThan(0.2)); Assert.That(mucho[0], Is.GreaterThan(poco[0] * 1.5));
        }

        // Un monte de lado a lado, por debajo de la playa.
        static Relieve UnMonte(int alto) => new Relieve { Escarpado = 50, Montes = { new Monte { X = 0, Y = 450, HastaX = 0, HastaY = 900, AnchoM = 200, AltoM = alto } } };
        static Trazado Vacio() => Playa("patio_linea").ConTerreno(new Trazado.Terreno { XMin = -60, XMax = 60, FilaMin = -40, FilaMax = 220 });
        static Mundo Con(Relieve r) => new Mundo { Tamano = "pequeno", Semilla = "1", Relieve = r };

        [Test]
        public void Lo_alto_se_pasa_en_tunel_y_lo_bajo_en_trinchera()
        {
            var t = Vacio();
            var alto = Partida.Nueva(Cat, t, 1, mundo: Con(UnMonte(90))).Trazado; var bajo = Partida.Nueva(Cat, t, 1, mundo: Con(UnMonte(7))).Trazado;
            var c = alto.Tender(-30, 150, 30, 150, false); Assert.That(c.Error, Is.Null); double metros = alto.MetrosDeTunel(c.Piezas); Assert.That(metros, Is.InRange(150, 380));
            var via = c.Resultado.Compilar().Tramos.First(x => x.Piezas.Contains(new Pieza(0, 150, 0))); var (desde, hasta) = c.Resultado.Tuneles(via).Single();
            Assert.That(hasta - desde, Is.EqualTo(metros).Within(1e-6)); Assert.That(alto.Relieve.Altura(-30 * C + desde, 150 * F), Is.EqualTo(Relieve.TunelM).Within(1.5)); Assert.That(alto.Relieve.Altura(-30 * C + (desde + hasta) / 2, 150 * F), Is.GreaterThan(30));
            Assert.That(bajo.MetrosDeTunel(bajo.Tender(-30, 150, 30, 150, false).Piezas), Is.EqualTo(0)); Assert.That(t.MetrosDeTunel(t.Tender(-30, 150, 30, 150, false).Piezas), Is.EqualTo(0), "en llano");
            // Donde se parte la vía con un desvío dentro del monte, el túnel sigue: no hay boca en medio.
            var d = c.Resultado.Tender(0, 150, 12, 154, false); Assert.That(d.Error, Is.Null); var partes = d.Resultado.Compilar().Tramos.Where(x => d.Resultado.Tuneles(x).Count > 0).ToList(); Assert.That(partes.Count, Is.GreaterThanOrEqualTo(2));
            foreach (var x in partes) foreach (var (a, b) in d.Resultado.Tuneles(x)) Assert.That(a < 1e-6 || b > x.LongitudM - 1e-6);
        }

        [Test]
        public void En_una_ladera_no_se_puede_construir_y_en_llano_si()
        {
            var t = Vacio(); var p = Partida.Nueva(Cat, t, 1, mundo: Con(UnMonte(90)));
            Assert.That(p.Trazado.PonerObjeto("silo_grano", 0, 150, false).Error, Does.Contain("monte")); var c = p.Trazado.PonerObjeto("silo_grano", 40, 150, false); Assert.That(c.Error, Is.Null); Assert.That(p.Construir(c.Resultado), Is.Null);
            Assert.That(p.Trazado.PonerObjeto("silo_grano", 0, 150, false).Error, Does.Contain("monte"), "también después de construir");
        }

        [Test]
        public void El_relieve_se_guarda_con_la_partida()
        {
            var (m, t) = Mapa(4, "pequeno", 70); var p = Partida.Nueva(Cat, t, 4, mundo: m); var q = Partida.Cargar(Cat, p.Guardar());
            Assert.That(q.Guardar(), Is.EqualTo(p.Guardar())); Assert.That(q.Trazado.Relieve.Alturas().Alturas, Is.EqualTo(t.Relieve.Alturas().Alturas)); Assert.That(q.Mundo.Relieve.Escarpado, Is.EqualTo(70));
            var llana = Mapa(4, "pequeno", 0); Assert.That(Partida.Nueva(Cat, llana.trazado, 4, mundo: llana.mundo).Guardar(), Does.Not.Contain("relieve"));
        }
    }
}
