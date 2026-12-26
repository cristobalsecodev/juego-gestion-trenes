using System;
using System.Collections.Generic;
using System.Linq;
using Newtonsoft.Json.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>Varios pueblos en el mismo mapa, y los trenes que llevan gente de uno a otro.</summary>
    public class PruebasPueblos
    {
        static readonly Catalogo Cat = Datos.Catalogo;
        static readonly FichaMundo Ficha = Cat.Mundo;
        static readonly TipoEvento[] Golpes = { TipoEvento.EngancheBrusco, TipoEvento.ChoqueTopera, TipoEvento.CargaInterrumpida, TipoEvento.SalidaAntesDeTiempo };
        static readonly string[] Demas = Ficha.Zonas.Where(z => !z.Viajeros).Select(z => z.Id).ToArray();
        static IEnumerable<string> Con(int pueblos, IEnumerable<string> otras) => otras.Concat(Enumerable.Repeat("pueblo", pueblos));
        static List<Zona> LosPueblos(Mundo m) => m.Zonas.Where(z => Ficha.Zona(z.Tipo).Viajeros).ToList();
        static double Lejos(Zona a, Zona b) => Math.Sqrt(Math.Pow((a.X - b.X) * Trazado.CeldaM, 2) + Math.Pow((a.Fila - b.Fila) * Trazado.SeparacionM, 2));

        /// <summary>Un mundo llano con esos pueblos y una vía con catenaria que pasa por la estación de todos, uno detrás de otro.</summary>
        static Partida Unidos(int pueblos, string tamano, ulong semilla = 1)
        {
            for (ulong s = semilla; s < semilla + 60; s++)
            {
                var (m, t) = Mundo.Inventar(Cat, Datos.Trazado(2), Con(pueblos, new[] { "monte" }), tamano, s); var l = LosPueblos(m).OrderBy(z => z.X).ToList(); bool vale = true;
                int Fila(Zona z) => z.Girada ? z.HastaFila - 46 : z.Fila + 46;
                foreach (var z in l) { var c = t.Tender(z.X + 2, Fila(z), z.HastaX - 2, Fila(z), true); if (vale = c.Error == null) t = c.Resultado; else break; }
                for (int i = 1; i < l.Count && vale; i++)
                {
                    var c = Enumerable.Range(0, 4).Select(v => t.Unir(l[i - 1].HastaX - 2, Fila(l[i - 1]), l[i].X + 2, Fila(l[i]), true, v)).FirstOrDefault(x => x.Error == null); if (vale = c != null) t = c.Resultado;
                }
                if (vale) return Partida.Nueva(Cat, t, s, mundo: m);
            }
            throw new InvalidOperationException("Ningún mapa ha valido");
        }
        static List<Vehiculo> Tren(string id)
        {
            var f = Cat.TrenesViajeros.First(x => x.Id == id); int n = 0;
            return new[] { Vehiculo.Nueva("V", f.Unidad != null ? Cat.Unidades[f.Unidad] : Cat.Locomotoras[f.Locomotora], false) }.Concat(f.Coches.Select(c => Vehiculo.SinCarga("V" + ++n, Cat.Remolque(c)))).ToList();
        }
        static double Pasar(Partida p, Conductor c, Func<bool> hasta, double maximo)
        {
            for (double t = 0; ; t += 0.05)
            {
                if (hasta()) return t; Assert.That(t, Is.LessThan(maximo), "no acaba: " + c?.Aviso + " // " + string.Join(" | ", p.Patio.Cortes));
                c?.Mandar(p); Assert.That(p.Avanzar(0.05).Where(e => Golpes.Contains(e.Tipo)), Is.Empty, string.Join(" | ", p.Patio.Cortes));
            }
        }

        // ---- el mapa

        [Test]
        public void Los_pueblos_caben_quedan_lejos_y_no_son_iguales([Values("mediano", "grande")] string tamano, [Values(2, 3)] int cuantos)
        {
            var f = Ficha.Tamanos.First(t => t.Id == tamano); if (cuantos > f.Pueblos) { Assert.Throws<ArgumentException>(() => Mundo.Inventar(Cat, Datos.Trazado(2), Con(cuantos, new[] { "mina" }), tamano, 1)); return; }
            for (ulong s = 1; s <= 25; s++)
            {
                var azar = new Azar(s); var otras = Demas.ToList(); azar.Barajar(otras); var (m, t) = Mundo.Inventar(Cat, Datos.Trazado(2), Con(cuantos, otras.Take(s % 2 == 0 ? 2 : f.Zonas - cuantos)), tamano, s); var l = LosPueblos(m);
                Assert.That(l.Select(z => z.Forma), Is.EqualTo(Enumerable.Range(0, cuantos))); Assert.That(l.Select(z => z.Nombre).Distinct().Count(), Is.EqualTo(cuantos)); Assert.That(m.Zonas.Except(l).All(z => z.Forma == 0));
                foreach (var a in l) foreach (var b in l) if (a != b) Assert.That(Lejos(a, b), Is.GreaterThan(1000), $"semilla {s}");
                var p = Partida.Nueva(Cat, t, s, mundo: m); Assert.That(p.Pueblos.Count(), Is.EqualTo(cuantos)); foreach (var q in p.Pueblos) Assert.That(p.Estaciones.Single(e => e.Pueblo == q).Nombre, Is.EqualTo(q.Nombre));
                // El segundo es más grande: con su gente se llena un AVE.
                var gente = p.Pueblos.Select(q => q.Habitantes).ToList(); Assert.That(gente[0], Is.InRange(150, 300)); Assert.That(gente[1], Is.InRange(400, 850)); if (cuantos > 2) Assert.That(gente[2], Is.InRange(120, 220));
            }
        }

        [Test]
        public void En_un_mapa_pequeno_cabe_un_pueblo_y_las_demas_zonas_no_se_repiten()
        {
            Assert.That(Ficha.Tamanos.Select(t => t.Pueblos), Is.EqualTo(new[] { 1, 2, 3 })); Assert.Throws<ArgumentException>(() => Mundo.Inventar(Cat, Datos.Trazado(2), Con(2, new string[0]), "pequeno", 1));
            Assert.That(Mundo.Inventar(Cat, Datos.Trazado(2), new[] { "mina", "mina", "pueblo", "mina" }, "pequeno", 1).mundo.Zonas.Select(z => z.Tipo), Is.EquivalentTo(new[] { "mina", "pueblo" }));
        }

        /// <summary>En todas las formas: los edificios no se tocan ni se salen, y los que tienen gente dan a una calle.</summary>
        [Test]
        public void Las_casas_no_se_tocan_y_miran_a_la_calle([Values(1ul, 2ul, 3ul, 4ul, 5ul, 6ul)] ulong semilla)
        {
            var (m, t) = Mundo.Inventar(Cat, Datos.Trazado(2), Con(3, new[] { "monte" }), "grande", semilla); var suelos = m.Suelos(Cat).ToList();
            foreach (var z in LosPueblos(m))
            {
                var suyos = t.Objetos.Where(o => z.Contiene(o.X, o.Fila)).ToList(); var huellas = suyos.SelectMany(o => t.Huella(o).Select(h => (o, h))).ToList(); Assert.That(suyos.Count, Is.GreaterThan(24));
                foreach (var (o, h) in huellas)
                {
                    Assert.That(h.x0 >= z.X * Trazado.CeldaM && h.x1 <= z.HastaX * Trazado.CeldaM && h.y0 >= z.Fila * Trazado.SeparacionM && h.y1 <= z.HastaFila * Trazado.SeparacionM, $"{o.Tipo} se sale");
                    foreach (var (q, k) in huellas) if (q != o) Assert.That(Math.Min(h.x1, k.x1) - Math.Max(h.x0, k.x0) > 0.01 && Math.Min(h.y1, k.y1) - Math.Max(h.y0, k.y0) > 0.01, Is.False, $"{o.Tipo} y {q.Tipo} en la forma {z.Forma}");
                    foreach (var c in suelos.Where(c => c.Tipo == "asfalto")) Assert.That(Math.Min(h.x1, c.HastaX * Trazado.CeldaM) - Math.Max(h.x0, c.X * Trazado.CeldaM) > 0.5 && Math.Min(h.y1, c.HastaFila * Trazado.SeparacionM) - Math.Max(h.y0, c.Fila * Trazado.SeparacionM) > 0.5, Is.False, $"{o.Tipo} encima de la calle en la forma {z.Forma}");
                    // La fachada queda a la derecha si está girado, y si no a la izquierda.
                    if (t.Ficha(o).Habitantes > 0) Assert.That(suelos.Any(c => c.Tipo == "asfalto" && c.Fila <= o.Fila && c.HastaFila >= o.Fila && (o.Girado ? c.X * Trazado.CeldaM - h.x1 : h.x0 - c.HastaX * Trazado.CeldaM) is var d && d > -0.5 && d < 12), $"{o.Tipo} no da a la calle en la forma {z.Forma}");
                }
            }
        }

        [Test]
        public void Dos_pueblos_no_empiezan_pidiendo_lo_mismo_y_todo_lo_que_se_da_le_sirve_a_alguien([Values(2, 3)] int cuantos)
        {
            for (int k = 1; k < 1 << Demas.Length; k++)
            {
                var ids = Con(cuantos, Demas.Where((_, i) => (k >> i & 1) == 1)).ToList(); if (ids.Count > 9) continue; var m = new Mundo { Zonas = ids.Select((t, i) => new Zona { Tipo = t, X = i }).ToList() }; var n = m.Necesidades(Cat); var pedidas = n.Values.SelectMany(l => l).Select(p => p.Mercancia).ToHashSet();
                var hay = Ficha.Zona("pueblo").Pide.Select(p => p.Mercancia).Intersect(Demas.Where(ids.Contains).SelectMany(t => Ficha.Zona(t).Mercancias)).ToHashSet(); var l = LosPueblos(m).Select(z => n[z]).ToList();
                foreach (var q in l) if (q.Count != Math.Min(3, hay.Count) || q.Distinct().Count() != q.Count || q.Any(p => !hay.Contains(p.Mercancia))) Assert.Fail("un pueblo pide mal con " + string.Join(", ", ids));
                if (l.Where(q => q.Count > 0).Select(q => q[0].Mercancia).Distinct().Count() != Math.Min(cuantos, hay.Count)) Assert.Fail("empiezan por lo mismo con " + string.Join(", ", ids));
                foreach (string q in hay) if (!pedidas.Contains(q)) Assert.Fail($"nadie pide {q} con {string.Join(", ", ids)}");
            }
        }

        // ---- la gente

        [Test]
        public void Un_tren_lleva_gente_de_un_pueblo_a_otro_y_vuelve_con_los_de_alli([Values("ave_103", "camello", "talgo")] string tipo)
        {
            var p = Unidos(2, "mediano"); var (a, b) = (p.Pueblos.First(), p.Pueblos.Last()); var (ea, eb) = (p.Estaciones.Single(e => e.Pueblo == a), p.Estaciones.Single(e => e.Pueblo == b)); Assert.That(ea.Sirve && eb.Sirve);
            var tren = Tren(tipo); p.Patio.Colocar(tren, ea.Via.Id, 5); int plazas = tren.Sum(v => v.Plazas); Pasar(p, null, () => ea.Esperan >= 150 && eb.Esperan >= 350, 900); var c = new Conductor { VelocidadKmh = 160 };
            void Ir(Estacion e) { c.Aviso = null; Assert.That(c.Enviar(p, tren[0], e), Is.Null); Pasar(p, c, () => !p.Patio.Viajes.Any(), 1500); Assert.That(c.AvisoMal, Is.False, c.Aviso); Assert.That(p.EnEstacion(p.Patio.CorteDe(tren[0])), Is.EqualTo(e)); }
            Ir(ea); int van = tren.Sum(v => v.Viajeros); Assert.That(van, Is.InRange(Math.Min(plazas, 150), plazas)); Assert.That((a.Viajeros, b.Viajeros), Is.EqualTo((0, 0)));
            // En el otro pueblo bajan todos y suben los de allí, que son más. El viaje cuenta en los dos.
            Ir(eb); Assert.That(c.Aviso, Does.Contain($"han bajado {van}")); int vuelven = tren.Sum(v => v.Viajeros); Assert.That(vuelven, Is.InRange(Math.Min(plazas, 350), plazas)); Assert.That((a.Viajeros, b.Viajeros), Is.EqualTo((van, van)));
            Ir(ea); Assert.That(a.Viajeros, Is.EqualTo(van + vuelven)); Assert.That(b.Viajeros, Is.EqualTo(van + vuelven)); Assert.That(ea.DePaso + eb.DePaso, Is.Zero);
        }

        [Test]
        public void Un_recorrido_por_tres_pueblos_reparte_a_la_gente()
        {
            var p = Unidos(3, "grande"); var l = p.Pueblos.OrderBy(q => q.Zona.X).Select(q => p.Estaciones.Single(e => e.Pueblo == q)).ToList(); var tren = Tren("ave_103"); p.Patio.Colocar(tren, l[0].Via.Id, 5); var c = new Conductor { VelocidadKmh = 160 };
            Assert.That(c.Repetir(p, tren[0], new[] { l[0], l[1], l[2], l[1] }.Select(e => new Parada(e)).ToList()), Is.Null); var r = p.Recorridos.Single(); var destinos = new HashSet<string>(); int antes = 0;
            double t = Pasar(p, c, () => {
                // Al arrancar de la primera, se mira a dónde va cada uno.
                int van = tren.Sum(v => v.Viajeros); if (destinos.Count == 0 && van > 0 && van == antes) destinos.UnionWith(JObject.Parse(p.Guardar()).SelectTokens("$..viajeros[*].destino").Select(d => (string)d)); antes = van; return r.Vueltas == 2;
            }, 5000); Assert.That(c.Aviso, Is.Null); Assert.That(r.Viajeros, Is.GreaterThan(400)); Assert.That(p.Pueblos.All(q => q.Viajeros > 50)); Assert.That(destinos, Is.EquivalentTo(new[] { l[1].Id, l[2].Id }));
            // Cada viaje va de un pueblo a otro, así que cuenta dos veces.
            Assert.That(p.Pueblos.Sum(q => q.Viajeros), Is.EqualTo(2 * r.Viajeros)); TestContext.WriteLine($"{t:0} s, {r.Viajeros} viajeros");
        }

        [Test]
        public void Al_guardar_los_pueblos_siguen_iguales_y_las_partidas_de_antes_se_leen()
        {
            var p = Unidos(2, "mediano"); string s = p.Guardar(); var q = Partida.Cargar(Cat, s); Assert.That(q.Guardar(), Is.EqualTo(s)); Assert.That(q.Mundo.Zonas.Select(z => z.Forma), Is.EqualTo(p.Mundo.Zonas.Select(z => z.Forma))); Assert.That(q.Mundo.Suelos(Cat).Count(), Is.EqualTo(p.Mundo.Suelos(Cat).Count()));
            Assert.That(q.Pueblos.Select(x => (x.Nombre, x.Habitantes, x.Pide)), Is.EqualTo(p.Pueblos.Select(x => (x.Nombre, x.Habitantes, x.Pide))));
            // Las de antes no dicen la forma de sus zonas: es la primera.
            var j = JObject.Parse(Partida.Nueva(Cat, Datos.Trazado(2), 1, mundo: null).Guardar()); Assert.That(j["mundo"], Is.Null); var m = Mundo.Inventar(Cat, Datos.Trazado(2), new[] { "pueblo", "mina" }, "pequeno", 3); var k = JObject.Parse(Partida.Nueva(Cat, m.trazado, 3, mundo: m.mundo).Guardar());
            foreach (var z in k["mundo"]["zonas"]) ((JObject)z).Remove("forma"); var v = Partida.Cargar(Cat, k.ToString()); Assert.That(v.Mundo.Zonas.All(z => z.Forma == 0)); Assert.That(v.Mundo.Suelos(Cat).Count(), Is.EqualTo(m.mundo.Suelos(Cat).Count()));
        }
    }
}
