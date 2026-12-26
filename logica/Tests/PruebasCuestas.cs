using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>El suelo que sube y baja, y lo que notan los trenes.</summary>
    public class PruebasCuestas
    {
        static readonly Catalogo Cat = Datos.Catalogo;
        const double C = Trazado.CeldaM, F = Trazado.SeparacionM;
        static Trazado Bien(Trazado.Cambio c) { Assert.That(c.Error, Is.Null); return c.Resultado; }
        static (Mundo mundo, Trazado trazado) Mapa(ulong semilla, string tamano, int escarpado)
        {
            var azar = new Azar(semilla); var ids = Cat.Mundo.Zonas.Select(z => z.Id).ToList(); azar.Barajar(ids);
            return Mundo.Inventar(Cat, Datos.Trazado(2), ids.Take(Cat.Mundo.Tamanos.First(t => t.Id == tamano).Zonas), tamano, semilla, escarpado);
        }
        static double Altura(Mundo m, Zona z) => m.Relieve.Suelo((z.X + z.HastaX) / 2.0 * C, (z.Fila + z.HastaFila) / 2.0 * F);

        // ---- el terreno

        /// <summary>Por muy escarpado que sea, no hay ningún sitio por el que no pueda subir un tren. La playa y las zonas están a nivel.</summary>
        [Test]
        public void El_suelo_no_pasa_de_su_cuesta_maxima_y_las_zonas_estan_llanas([Values("pequeno", "mediano", "grande")] string tamano, [Values(20, 45, 100)] int escarpado)
        {
            for (ulong s = 1; s <= 6; s++)
            {
                var (m, t) = Mapa(s, tamano, escarpado); var q = m.Relieve.Cuestas; var r = q.Alturas(); var a = r.Alturas; double peor = 0; Assert.That(q.Milesimas, Is.InRange(10, 46));
                for (int j = 0; j + 1 < r.Filas; j++) for (int i = 0; i + 1 < r.Columnas; i++) { double h = a[j * r.Columnas + i], dx = a[j * r.Columnas + i + 1] - h, dy = a[(j + 1) * r.Columnas + i] - h; peor = Math.Max(peor, Math.Sqrt(dx * dx + dy * dy) / Relieve.PasoM); }
                Assert.That(peor * 1000, Is.LessThan(q.Milesimas * 1.03), $"{tamano} {s}");
                foreach (var z in m.Zonas) { double alto = Altura(m, z); for (int x = z.X; x <= z.HastaX; x += 2) for (int f = z.Fila; f <= z.HastaFila; f += 3) Assert.That(q.Altura(x * C, f * F), Is.EqualTo(alto).Within(0.12), z.Nombre); }
                foreach (var p in t.Piezas) Assert.That(q.Altura(p.X * C, p.Fila * F), Is.EqualTo(0), "la playa"); for (int x = 0; x < 6000; x += 50) Assert.That(q.Altura(t.Salida.X * C + x, 0), Is.EqualTo(0), "la línea general");
                int mar = m.Mar(Cat); if (mar == 0) continue;
                for (int x = t.Limites.XMin; x < t.Limites.XMax; x += 3) Assert.That(q.Altura(x * C, mar > 0 ? t.Limites.FilaMax * F : t.Limites.FilaMin * F), Is.EqualTo(0).Within(0.12), "la costa"); Assert.That(a.Min(), Is.GreaterThan(-0.12), "nada por debajo del mar");
            }
        }

        [Test]
        public void La_barra_empina_las_cuestas_y_las_minas_y_los_montes_quedan_altos()
        {
            var altas = new List<double>(); var otras = new List<double>(); var diferencias = new List<double>();
            for (ulong s = 1; s <= 24; s++)
            {
                var poco = Mapa(s, "grande", 20).mundo; var (m, _) = Mapa(s, "grande", 70); var mucho = Mapa(s, "grande", 100).mundo; Assert.That(Mapa(s, "grande", 0).mundo.Relieve, Is.Null);
                Assert.That(new[] { poco, m, mucho }.Select(x => x.Relieve.Cuestas.Milesimas), Is.Ordered); Assert.That(mucho.Relieve.Cuestas.Alturas().Alturas.Max(), Is.GreaterThan(poco.Relieve.Cuestas.Alturas().Alturas.Max()));
                foreach (var z in m.Zonas.Where(z => !Cat.Mundo.Zona(z.Tipo).Costa)) (Cat.Mundo.Zona(z.Tipo).Alta ? altas : otras).Add(Altura(m, z)); diferencias.Add(m.Zonas.Max(z => Altura(m, z)) - m.Zonas.Min(z => Altura(m, z)));
            }
            TestContext.WriteLine($"altas {altas.Average():0.0} m, otras {otras.Average():0.0} m, entre la más alta y la más baja {diferencias.Average():0.0} m");
            Assert.That(altas.Average(), Is.GreaterThan(otras.Average() + 3)); Assert.That(diferencias.Average(), Is.GreaterThan(12)); Assert.That(diferencias.Min(), Is.GreaterThan(4));
        }

        [Test]
        public void Se_guardan_con_la_partida_y_los_mundos_de_antes_siguen_llanos()
        {
            var (m, t) = Mapa(4, "mediano", 60); var p = Partida.Nueva(Cat, t, 4, mundo: m); var q = Partida.Cargar(Cat, p.Guardar());
            Assert.That(q.Guardar(), Is.EqualTo(p.Guardar())); Assert.That(q.Mundo.Relieve.Cuestas.Alturas().Alturas, Is.EqualTo(m.Relieve.Cuestas.Alturas().Alturas)); Assert.That(q.Mundo.Relieve.Cuestas.Alturas().Alturas.Max(), Is.GreaterThan(5));
            m.Relieve.Cuestas = null; string antes = Partida.Nueva(Cat, t, 4, mundo: m).Guardar(); Assert.That(antes, Does.Not.Contain("cuestas")); var vieja = Partida.Cargar(Cat, antes);
            Assert.That(vieja.Mundo.Relieve.Suelo(-900, 300), Is.EqualTo(0)); Assert.That(vieja.Patio.Red.Definicion.Tramos.All(v => v.Alturas == null)); Assert.That(vieja.Mundo.Relieve.Montes.Count, Is.GreaterThan(0));
        }

        // ---- las vías

        /// <summary>Una recta de más de dos kilómetros por la fila -60 que sube 20 metros hacia la derecha, a 25 milésimas como mucho, y es llana en sus dos extremos.</summary>
        static Partida ConSubida(bool llano = false)
        {
            var suelo = new Cuestas { Milesimas = 25, X = -140, Y = -60, Columnas = 260, Filas = 120, Rellanos = { new Rellano { X = -1600, Y = -600, HastaX = -1000, HastaY = -200 }, new Rellano { X = 0, Y = -600, HastaX = 1500, HastaY = 200, AltoM = llano ? 0 : 20 } } };
            var t = Datos.Trazado(2).ConTerreno(new Trazado.Terreno { XMin = -120, XMax = 102, FilaMin = -120, FilaMax = 100 }); t = Bien(Bien(t.Tender(-100, -60, 60, -60, true)).Renombrar(new Pieza(-90, -60, 0), "Larga"));
            t = Trazado.DesdeJson(t.AJson().Replace("\"velocidad_max_kmh\": 30", "\"velocidad_max_kmh\": 60"), Cat.Construcciones); Assert.That(t.VelocidadMaxKmh, Is.EqualTo(60));      // como en los mundos
            var p = Partida.Nueva(Cat, Datos.Trazado(2), 11, mundo: new Mundo { Tamano = "pequeno", Semilla = "1", Relieve = new Relieve { Escarpado = 50, Cuestas = suelo } });
            foreach (var c in p.Patio.Cortes.ToList()) if (!c.Vehiculos.Contains(p.Maniobras)) p.Patio.Quitar(c); Assert.That(p.Construir(t), Is.Null); return p;
        }
        static Tramo Larga(Partida p) => p.Patio.Red.Definicion.Tramos.Single(t => t.Nombre == "Larga");
        static Vehiculo Tren(Partida p, double desde, int vagones, string loco = "renfe_333", bool alReves = false)
        {
            var l = Datos.Loco("L", loco, false); var tren = new[] { l }.Concat(Enumerable.Range(0, vagones).Select(i => Datos.Vagon("V" + i))).ToList(); if (alReves) tren.Reverse(); p.Patio.Colocar(tren, Larga(p).Id, desde); p.Patio.Conducir(l); return l;
        }
        static double Mitad(Partida p) => p.Patio.CorteDe(p.Patio.Conducida).Ocupacion().Average(o => (o.desde + o.hasta) / 2);

        [Test]
        public void La_via_sube_con_el_suelo()
        {
            var p = ConSubida(); var v = Larga(p); var suelo = p.Mundo.Relieve; Assert.That(v.AlturaEn(0), Is.EqualTo(0)); Assert.That(v.AlturaEn(v.LongitudM), Is.EqualTo(20).Within(1e-4));
            for (double m = 0; m <= v.LongitudM; m += 7) Assert.That(v.AlturaEn(m), Is.EqualTo(suelo.Suelo(-100 * C + m, -60 * F)).Within(0.05));
            Assert.That(p.Trazado.Perfil(v.Piezas), Is.EqualTo(v.Alturas)); Assert.That(ConSubida(true).Patio.Red.Tramos.Values.All(t => t.Alturas == null));
        }

        // Otra vía por debajo, que se une a la larga en plena cuesta.
        static void ConRamal(Partida p)
        {
            var t = Bien(Bien(p.Trazado.Tender(-100, -64, -70, -64, true)).Unir(-70, -64, -58, -60, true)); Assert.That(p.Construir(Bien(t.Renombrar(new Pieza(-90, -64, 0), "Ramal"))), Is.Null);
        }

        /// <summary>También donde una curva se junta con un desvío.</summary>
        [Test]
        public void Donde_se_juntan_dos_vias_estan_a_la_misma_altura()
        {
            var p = ConSubida(); ConRamal(p); int juntas = 0; double En(string donde) { var s = donde.Split('.'); var v = p.Patio.Red.Tramos[s[0]]; return v.AlturaEn(s[1] == "A" ? 0 : v.LongitudM); }
            foreach (var q in p.Patio.Red.Definicion.Nodos) foreach (string otra in new[] { q.Recta, q.Desviada }.Where(o => o != null)) { Assert.That(En(otra), Is.EqualTo(En(q.Tronco)).Within(1e-3), q.Id); if (En(otra) > 0.5 && En(otra) < 19.5) juntas++; }
            Assert.That(juntas, Is.GreaterThanOrEqualTo(2));
        }

        // ---- los trenes

        [Test]
        public void La_cuesta_es_la_del_sitio_y_cambia_de_signo_al_dar_la_vuelta([Values] bool alReves)
        {
            var p = ConSubida(); Tren(p, 900, 3, alReves: alReves); var c = p.Patio.CorteDe(p.Patio.Conducida); var v = Larga(p); double a = c.Ocupacion().Min(o => o.desde), b = c.Ocupacion().Max(o => o.hasta); double suya = (v.AlturaEn(b) - v.AlturaEn(a)) / (b - a) * 1000; Assert.That(suya, Is.InRange(15, 26));
            // Hacia la derecha se sube y hacia la izquierda se baja, mire como mire la locomotora.
            var con = new Conductor { Ayuda = true, VelocidadKmh = 20 }; double x = Mitad(p); con.Hacia = 1; con.Mandar(p); Assert.That(p.Patio.CuestaMilesimas, Is.EqualTo(suya).Within(1.5)); for (double t = 0; t < 10; t += 0.05) { con.Mandar(p); p.Avanzar(0.05); } Assert.That(Mitad(p), Is.GreaterThan(x + 5));
            con.Hacia = 0; for (double t = 0; t < 30; t += 0.05) { con.Mandar(p); p.Avanzar(0.05); } con.Hacia = -1; con.Mandar(p); Assert.That(p.Patio.CuestaMilesimas, Is.InRange(-26, -15));
        }

        // Los segundos que tarda, desde parado, en que su mitad llegue a un punto.
        static (double segundos, double maxima, double minima) Recorrer(Partida p, int hacia, double hasta, double kmh = 60)
        {
            var con = new Conductor { Ayuda = true, VelocidadKmh = kmh, Hacia = hacia }; double maxima = 0, minima = 1e9; bool lanzado = false;
            for (double t = 0; ; t += 0.05)
            {
                double x = Mitad(p); if (hacia > 0 ? x >= hasta : x <= hasta) return (t, maxima, minima); Assert.That(t, Is.LessThan(1500), $"se queda en {x:0} a {p.Patio.VelocidadKmh:0.0} km/h");
                con.Mandar(p); p.Avanzar(0.05); maxima = Math.Max(maxima, p.Patio.VelocidadKmh); lanzado |= p.Patio.VelocidadKmh > 19.5; if (lanzado) minima = Math.Min(minima, p.Patio.VelocidadKmh);
            }
        }

        /// <summary>Un tren cargado sube más despacio que en llano, uno ligero casi igual, y bajando ninguno pasa de lo que se le pide.</summary>
        [Test]
        public void Cuanto_mas_pesa_mas_despacio_sube()
        {
            double Tarda(int vagones, bool llano, int hacia) { var p = ConSubida(llano); Tren(p, hacia > 0 ? 40 : 1700, vagones); double x = Mitad(p); var (s, maxima, minima) = Recorrer(p, hacia, x + hacia * 1350); Assert.That(maxima, Is.LessThan(61.5)); Assert.That(minima, Is.GreaterThan(19)); return s; }
            double llano = Tarda(20, true, 1), sube = Tarda(20, false, 1), baja = Tarda(20, false, -1), ligero = Tarda(2, false, 1) / Tarda(2, true, 1); TestContext.WriteLine($"en llano {llano:0} s, subiendo {sube:0} s, bajando {baja:0} s; ligero {ligero:0.00}");
            Assert.That(sube, Is.GreaterThan(llano * 1.3)); Assert.That(baja, Is.LessThan(llano)); Assert.That(ligero, Is.LessThan(1.1));
        }

        /// <summary>Aunque pese mucho más de lo que podría subir de verdad, y aunque arranque en plena cuesta.</summary>
        [Test]
        public void Un_tren_que_arranca_en_llano_nunca_se_queda_en_una_cuesta([Values("renfe_310", "renfe_333")] string loco)
        {
            var p = ConSubida(); Tren(p, 700, 24, loco); var (s, maxima, _) = Recorrer(p, 1, 1700, 40); TestContext.WriteLine($"{s:0} s, hasta {maxima:0} km/h"); Assert.That(p.Patio.CorteDe(p.Patio.Conducida).MasaT, Is.GreaterThan(1200)); Assert.That(maxima, Is.GreaterThan(19));
        }

        [Test]
        public void Al_frenar_se_para_en_lo_mismo_que_en_llano_y_parado_no_se_escapa([Values(1, -1)] int hacia)
        {
            double Frenada(bool llano)
            {
                var p = ConSubida(llano); Tren(p, 900, 12); var con = new Conductor { Ayuda = true, VelocidadKmh = 18, Hacia = hacia }; for (double t = 0; t < 60; t += 0.05) { con.Mandar(p); p.Avanzar(0.05); }
                Assert.That(p.Patio.VelocidadKmh, Is.InRange(16, 19)); double v = p.Patio.VelocidadKmh / 3.6, x = Mitad(p); con.Hacia = 0; for (double t = 0; t < 30; t += 0.05) { con.Mandar(p); p.Avanzar(0.05); }
                Assert.That(p.Patio.VelocidadKmh, Is.EqualTo(0)); double y = Mitad(p); p.Patio.Freno = 0; for (int i = 0; i < 600; i++) p.Avanzar(0.05); Assert.That(Mitad(p), Is.EqualTo(y)); return Math.Abs(y - x) / (v * v);
            }
            Assert.That(Frenada(false), Is.EqualTo(Frenada(true)).Within(0.05));
        }

        /// <summary>Sin acelerar ni frenar, la cuesta abajo lo lleva.</summary>
        [Test]
        public void Cuesta_abajo_coge_velocidad_solo_y_cuesta_arriba_la_pierde()
        {
            foreach (int hacia in new[] { -1, 1 })
            {
                var p = ConSubida(); Tren(p, 900, 12); var con = new Conductor { VelocidadKmh = 15, Hacia = hacia }; for (double t = 0; t < 40; t += 0.05) { con.Mandar(p); p.Avanzar(0.05); }
                var m = p.Patio; double v = m.VelocidadMs; m.Regulador = m.Freno = 0; for (double t = 0; t < 10; t += 0.05) p.Avanzar(0.05); Assert.That(m.VelocidadMs - v, hacia < 0 ? Is.InRange(1.0, 2.5) : Is.InRange(-3.0, -1.5));
            }
        }

        /// <summary>De una vía baja a otra alta y vuelta, solo, y sin que nada choque ni se quede por el camino.</summary>
        [Test]
        public void Un_tren_solo_sube_y_baja_y_llega_a_su_sitio()
        {
            var p = ConSubida(); ConRamal(p);
            Assert.That(p.Construir(Bien(p.Trazado.Renombrar(new Pieza(50, -60, 0), "Arriba"))), Is.Null); string Via(string nombre) => p.Patio.Red.Definicion.Tramos.Single(v => v.Nombre == nombre).Id;
            var l = Datos.Loco("L", "renfe_310", false); p.Patio.Colocar(new[] { l }.Concat(Enumerable.Range(0, 14).Select(i => Datos.Vagon("V" + i))), Via("Ramal"), 30); var con = new Conductor { Ayuda = true, VelocidadKmh = 60 };
            foreach (string a in new[] { Via("Arriba"), Via("Ramal") })
            {
                Assert.That(con.Enviar(p, l, a, AlLlegar.Parar), Is.Null); double s = 0; for (; p.Patio.Viajes.Any(); s += 0.05) { Assert.That(s, Is.LessThan(1200)); con.Mandar(p); Assert.That(con.AvisoMal, Is.False, con.Aviso); Assert.That(p.Avanzar(0.05).Where(e => e.Tipo == TipoEvento.ChoqueTopera || e.Tipo == TipoEvento.EngancheBrusco), Is.Empty); }
                TestContext.WriteLine($"{s:0} s"); Assert.That(p.Patio.CorteDe(l).Camino.Any(x => x.Tramo.Id == a), con.Aviso);
            }
        }
    }
}
