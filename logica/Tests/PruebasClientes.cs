using System;
using System.Collections.Generic;
using System.Linq;
using Newtonsoft.Json.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>Lo que piden las zonas, y cómo crecen con lo que se les lleva.</summary>
    public class PruebasClientes
    {
        static readonly Catalogo Cat = Datos.Catalogo;
        static readonly FichaMundo Ficha = Cat.Mundo;
        static IEnumerable<string> Tipos => Ficha.Zonas.Select(z => z.Id);
        static IEnumerable<string> Industrias => Ficha.Zonas.Where(z => !z.Viajeros).Select(z => z.Id);
        static Trazado Bien(Trazado.Cambio c) { Assert.That(c.Error, Is.Null); return c.Resultado; }
        static List<string> Noticias(Partida p) { var r = new List<string>(); while (p.Noticia() is string n) r.Add(n); return r; }
        static void Pasa(Partida p, double segundos) { for (double t = 0; t < segundos; t += 0.05) p.Avanzar(0.05); }
        static Vehiculo Con(string id, string mercancia, Func<FichaVagon, bool> cual = null) => Cargador.Cargar(id, Cat.Vagones.Values.First(v => v.Mercancias.Contains(mercancia) && (cual == null || cual(v)) && Cargador.Cargar("", v, mercancia, Cat, new Azar(1)) != null), mercancia, Cat, new Azar(1));

        /// <summary>Una partida en un mundo con esas zonas, y una vía larga por la parte libre de la primera, con un cargadero de cada mercancía que se pida.</summary>
        static (Partida p, Cliente c, Dictionary<string, Tramo> vias) En(string[] zonas, params string[] mercancias)
        {
            for (ulong s = 1; ; s++)
            {
                var (m, t) = Mundo.Inventar(Cat, Datos.Trazado(2), zonas, "pequeno", s); var z = m.Zonas.First(x => x.Tipo == zonas[0]); int Fila(int f) => z.Girada ? z.HastaFila - f : z.Fila + f; bool vale = true;
                for (int i = 0; i < mercancias.Length && vale; i++)
                {
                    int fila = Fila(44 + 8 * i); var c = t.Tender(z.X + 1, fila, z.HastaX - 1, fila, false); if (c.Error != null) { vale = false; break; } t = Bien(c.Resultado.Renombrar(new Pieza(z.X + 5, fila, 0), "Para " + mercancias[i]));
                    var ficha = Cat.Construcciones.Values.First(k => k.Carga != null && !k.AlFinal && k.Carga.Mercancias.Contains(mercancias[i])); var puesto = Enumerable.Range(z.X + 20, 12).Select(x => t.PonerObjeto(ficha.Id, x, fila, z.Girada)).FirstOrDefault(x => x.Error == null); if (puesto == null) vale = false; else t = puesto.Resultado;
                }
                if (!vale) continue; var p = Partida.Nueva(Cat, t, s, mundo: m); return (p, p.Clientes.Single(x => x.Zona.X == z.X && x.Zona.Fila == z.Fila), mercancias.ToDictionary(x => x, x => p.Patio.Red.Definicion.Tramos.First(v => v.Nombre == "Para " + x)));
            }
        }
        // Un tren entra ya cargado en esa vía, se vacía en su cargadero y se va.
        static void Llevar(Partida p, Tramo via, string mercancia, int cuantos)
        {
            var l = Datos.Loco("L", "renfe_333", false); p.Patio.Colocar(new[] { l }.Concat(Enumerable.Range(0, cuantos).Select(i => Con("w" + i, mercancia))), via.Id, 5); var m = new Conductor { VelocidadKmh = 30 };
            Assert.That(m.Enviar(p, l, via.Id, AlLlegar.Vaciar), Is.Null); for (double t = 0; p.Patio.Viajes.Any(); t += 0.05) { Assert.That(t, Is.LessThan(2500), m.Aviso); m.Mandar(p); p.Avanzar(0.05); }
            Assert.That(p.Patio.CorteDe(l).Vehiculos.Skip(1).All(v => v.Vacio), m.Aviso); p.Patio.Quitar(p.Patio.CorteDe(l));
        }

        [Test]
        public void Cada_zona_pide_cosas_que_dan_otras_y_que_se_pueden_vaciar([ValueSource(nameof(Tipos))] string tipo)
        {
            var z = Ficha.Zona(tipo); Assert.That(z.Pide.Count, Is.GreaterThanOrEqualTo(6)); Assert.That(z.Pide.Select(p => p.Mercancia).Distinct().Count(), Is.EqualTo(z.Pide.Count));
            foreach (var p in z.Pide)
            {
                Assert.That(Cat.Mercancias.ContainsKey(p.Mercancia), p.Mercancia); Assert.That(z.Mercancias, Does.Not.Contain(p.Mercancia)); Assert.That(Ficha.Zonas.Any(o => o.Mercancias.Contains(p.Mercancia)), p.Mercancia);
                Assert.That(Cat.Construcciones.Values.Any(c => c.Carga != null && c.Carga.Mercancias.Contains(p.Mercancia)), p.Mercancia); Assert.That(p.Para, Is.Not.Empty.And.Not.EndsWith(".").And.Not.StartWith("para "));
            }
        }

        /// <summary>Con todas las combinaciones de zonas que se pueden elegir: cada una necesita hasta tres cosas, lo principal lo primero, y lo que da cada zona lo quiere otra.</summary>
        [Test]
        public void Lo_que_da_una_zona_le_sirve_a_otra([Values("pequeno", "mediano", "grande")] string tamano)
        {
            int sinNada = 0, todas = 0, caben = Ficha.Tamanos.First(t => t.Id == tamano).Zonas; var tipos = Tipos.ToList();
            for (int k = 0; k < 1 << tipos.Count; k++)
            {
                var ids = tipos.Where((_, i) => (k >> i & 1) == 1).ToList(); if (ids.Count != caben) continue; var m = new Mundo { Zonas = ids.Select((t, i) => new Zona { Tipo = t, X = i }).ToList() }; var n = m.Necesidades(Cat); var pedidas = new HashSet<string>(n.Values.SelectMany(l => l).Select(p => p.Mercancia));
                foreach (var z in m.Zonas)
                {
                    var hay = m.Zonas.Where(o => o != z).SelectMany(o => Ficha.Zona(o.Tipo).Mercancias).ToList(); var puede = Ficha.Zona(z.Tipo).Pide.Where(p => hay.Contains(p.Mercancia)).ToList(); todas++; if (puede.Count == 0) sinNada++;
                    if (n[z].Count != Math.Min(3, puede.Count) || n[z].Except(puede).Any() || n[z].Distinct().Count() != n[z].Count || puede.Count > 0 && n[z][0] != puede[0]) Assert.Fail($"{z.Tipo} pide mal con {string.Join(", ", ids)}");
                    foreach (string q in Ficha.Zona(z.Tipo).Mercancias) if (!pedidas.Contains(q) && m.Zonas.Any(o => o != z && Ficha.Zona(o.Tipo).Pide.Any(p => p.Mercancia == q))) Assert.Fail($"nadie pide {q} con {string.Join(", ", ids)}");
                }
            }
            TestContext.WriteLine($"{tamano}: {sinNada} de {todas} zonas no piden nada"); Assert.That(sinNada, Is.LessThanOrEqualTo(todas / 15));
        }

        /// <summary>Con un pedido completo sale un edificio, hasta llenar su sitio. La parte de las vías se queda libre.</summary>
        [Test]
        public void Una_industria_crece_de_edificio_en_edificio_sin_ocupar_el_sitio_de_las_vias([ValueSource(nameof(Industrias))] string tipo)
        {
            var (p, c, _) = En(new[] { tipo, "puerto", "poligono" }.Distinct().ToArray()); int antes = p.Trazado.Objetos.Count, suelos = p.Mundo.Suelos(Cat, p.Trazado).Count(); Pasa(p, 3); Assert.That(c.Nuevos, Is.Zero); Assert.That(p.Trazado.Objetos.Count, Is.EqualTo(antes)); Assert.That(c.Siguiente, Is.Not.Null);
            var j = JObject.Parse(p.Guardar()); foreach (var x in j["pueblos"]) if ((int)x["x"] == c.Zona.X && (int)x["fila"] == c.Zona.Fila) x["puntos"] = 100; p = Partida.Cargar(Cat, j.ToString()); c = p.Clientes.Single(x => x.Zona.X == c.Zona.X && x.Zona.Fila == c.Zona.Fila); Pasa(p, 20);
            int cuantos = Ficha.Zona(tipo).Barrios.Sum(b => b.Objetos.Count); Assert.That(cuantos, Is.InRange(7, 11)); Assert.That(c.Siguiente, Is.Null); Assert.That(c.Nuevos, Is.EqualTo(cuantos)); Assert.That(p.Trazado.Objetos.Count, Is.EqualTo(antes + cuantos)); Assert.That(Bien(p.Trazado.QuitarObjeto(p.Trazado.Objetos.Last())), Is.Not.Null);
            Assert.That(p.Mundo.Suelos(Cat, p.Trazado).Count(), Is.EqualTo(suelos + Ficha.Zona(tipo).Barrios.Sum(b => b.Suelos.Count))); double libre = tipo == "puerto" ? 38 : 32;
            foreach (var o in p.Trazado.Objetos.Skip(antes))
                foreach (var h in p.Trazado.Huella(o))
                {
                    Assert.That(h.x0 >= c.Zona.X * Trazado.CeldaM && h.x1 <= c.Zona.HastaX * Trazado.CeldaM && h.y0 >= c.Zona.Fila * Trazado.SeparacionM && h.y1 <= c.Zona.HastaFila * Trazado.SeparacionM, o.Tipo);
                    Assert.That(c.Zona.Girada ? h.y0 >= (c.Zona.HastaFila - libre) * Trazado.SeparacionM : h.y1 <= (c.Zona.Fila + libre) * Trazado.SeparacionM, $"{o.Tipo} ocupa el sitio de las vías");
                }
            Assert.That(Noticias(p).Last(), Does.StartWith(c.Nombre + " crece: ").And.EndsWith("Ya no le cabe nada más"));
        }

        [Test]
        public void Mientras_se_hacen_obras_no_salen_edificios()
        {
            var (p, _, vias) = En(new[] { "mina", "monte" }, "madera"); var mina = p.Clientes.Single(c => c.Zona.Tipo == "mina"); p.EnObras = true; Llevar(p, vias["madera"], "madera", 4); Pasa(p, 3); Assert.That((mina.PedidosCumplidos, mina.Nuevos), Is.EqualTo((1, 0)));
            p = Partida.Cargar(Cat, p.Guardar()); mina = p.Clientes.Single(c => c.Zona.Tipo == "mina"); Assert.That(mina.Nuevos, Is.Zero); Pasa(p, 2); Assert.That(mina.Nuevos, Is.EqualTo(1)); Pasa(p, 5); Assert.That(mina.Nuevos, Is.EqualTo(1));
        }

        [Test]
        public void La_mina_pide_madera_y_crece_cuando_se_la_llevan()
        {
            var (p, mina, vias) = En(new[] { "mina", "monte" }, "madera"); Assert.That(mina.Necesita.Select(n => n.Mercancia), Is.EqualTo(new[] { "madera" })); Assert.That((mina.Pide, mina.PideVagones, mina.EsPueblo), Is.EqualTo(("madera", 4, false)));
            var monte = p.Clientes.Single(c => c != mina); Assert.That(monte.Pide, Is.EqualTo("carbon")); int hay = p.Trazado.Objetos.Count; Llevar(p, vias["madera"], "madera", 3);
            Assert.That((mina.Llevados, mina.PedidosCumplidos, mina.Nuevos), Is.EqualTo((3, 0, 0))); p = Partida.Cargar(Cat, p.Guardar()); mina = p.Clientes.Single(c => c.Zona.Tipo == "mina"); Assert.That((mina.Llevados, mina.Pide, mina.PideVagones), Is.EqualTo((3, "madera", 4)));
            Llevar(p, p.Patio.Red.Tramos[vias["madera"].Id], "madera", 2); Pasa(p, 2); Assert.That((mina.Llevados, mina.PedidosCumplidos, mina.Nuevos, mina.PideVagones), Is.EqualTo((1, 1, 1, 5))); Assert.That(p.Trazado.Objetos.Count, Is.EqualTo(hay + 1)); var dicho = Noticias(p);
            Assert.That(dicho, Has.Some.EqualTo($"{mina.Nombre} ya tiene sus 4 vagones de madera. Ahora pide 5 de madera")); Assert.That(dicho, Has.Some.EqualTo($"{mina.Nombre} crece: taller mecánico")); Assert.That(p.Clientes.Single(c => c != mina).Llevados, Is.Zero);
        }

        [Test]
        public void Lo_que_llega_antes_de_pedirlo_se_guarda_y_cuenta_cuando_toca()
        {
            var (p, z, vias) = En(new[] { "aceria", "mina", "monte" }, "madera", "carbon"); Assert.That(z.Necesita.Select(n => n.Mercancia), Is.EqualTo(new[] { "carbon", "madera" })); Assert.That(z.Pide, Is.EqualTo("carbon")); Llevar(p, vias["madera"], "madera", 5);
            Assert.That((z.Llevados, z.Guardados("madera"), z.PedidosCumplidos), Is.EqualTo((0, 5, 0))); Llevar(p, vias["carbon"], "carbon", 4); Pasa(p, 3);
            // Con el carbón completa el suyo y, con lo guardado, también el de madera.
            Assert.That((z.PedidosCumplidos, z.Pide, z.PideVagones, z.Guardados("madera"), z.Nuevos), Is.EqualTo((2, "carbon", 6, 0, 2))); Assert.That(Noticias(p).Count(n => n.Contains("ya tiene sus")), Is.EqualTo(2));
        }

        [Test]
        public void Lo_que_no_le_hace_falta_se_vacia_igual_y_no_cuenta()
        {
            var (p, mina, vias) = En(new[] { "mina", "monte" }, "madera"); Llevar(p, vias["madera"], "chatarra", 2); Assert.That((mina.Llevados, mina.Guardados("chatarra"), mina.LeSirve("chatarra")), Is.EqualTo((0, 0, false))); Assert.That(Noticias(p), Is.Empty);
            var (q, sola, _) = En(new[] { "mina" }); Assert.That(sola.Pide, Is.Null); Assert.That(sola.Necesita, Is.Empty); Pasa(q, 2); Assert.That(Partida.Cargar(Cat, q.Guardar()).Clientes.Single().Pide, Is.Null);
        }

        [Test]
        public void Una_partida_de_cuando_solo_pedia_el_pueblo_sigue_con_lo_suyo_y_las_demas_zonas_empiezan()
        {
            var (p, _, _) = En(new[] { "pueblo", "monte", "mina" }); var j = JObject.Parse(p.Guardar()); var suyo = j["pueblos"].Single(x => (int)x["x"] == p.Pueblos.Single().Zona.X); ((JObject)suyo).Remove("guarda"); suyo["llevados"] = 2; suyo["pide"] = "carbon"; suyo["pide_vagones"] = 7; suyo["pedidos_cumplidos"] = 3; suyo["puntos"] = 33; suyo["casas"] = 5; j["pueblos"] = new JArray(suyo);
            var q = Partida.Cargar(Cat, j.ToString()); var c = q.Pueblos.Single(); Assert.That((c.Pide, c.PideVagones, c.Llevados, c.PedidosCumplidos, c.Nuevos), Is.EqualTo(("carbon", 7, 2, 3, 0))); Assert.That(q.Clientes.Count, Is.EqualTo(3)); Assert.That(q.Clientes.Where(x => !x.EsPueblo).All(x => x.PideVagones == 4 && x.Llevados == 0 && x.Pide != null));
            // Entonces los pueblos crecían. Los puntos que tuviera ya no dan casas.
            int casas = q.Trazado.Objetos.Count; Pasa(q, 5); Assert.That(q.Trazado.Objetos.Count, Is.EqualTo(casas)); Assert.That(Noticias(q), Is.Empty);
            // Y una sin nada apuntado, de antes de que pidiera nadie.
            j.Remove("pueblos"); Assert.That(Partida.Cargar(Cat, j.ToString()).Clientes.All(x => x.Pide != null)); Assert.That(Partida.Nueva(Cat, Datos.Trazado(), 1).Clientes, Is.Empty);
        }

        [Test]
        public void Se_piden_vagones_vacios_para_cualquier_mercancia()
        {
            foreach (string m in Ficha.Zonas.SelectMany(z => z.Mercancias).Distinct())
            {
                var p = Partida.Nueva(Cat, Datos.Trazado(2), 3); int esperan = p.Esperan.Count; Assert.That(p.PedirVagones(m, 6), m); Assert.That(p.Esperan.Count, Is.EqualTo(esperan + 1)); var t = p.Esperan.Last(); var l = t.Vehiculos[0].Locomotora; var w = t.Vehiculos.Skip(1).ToList();
                Assert.That(l.EsElectrica || l.EsUnidad, Is.False, m); Assert.That(w.Count, Is.InRange(4, 6), m); Assert.That(w.All(v => v.Vacio && v.Vagon == w[0].Vagon && v.Vagon.Mercancias.Contains(m)), m); Assert.That(t.LongitudM, Is.LessThan(260)); Assert.That(t.DeViajeros, Is.False);
                Assert.That(Fisica.MasaMaxRemolcadaT(l, GeneradorPedidos.RampaMaxima), Is.GreaterThanOrEqualTo(w.Count * (w[0].Vagon.TaraT + w[0].Vagon.CargaMaxT)), $"{m}: la {l.Nombre} no puede con {w.Count} {w[0].Vagon.Nombre}");
                while (p.PedirVagones(m, 4)) ; Assert.That(p.Esperan.Count(x => !x.DeViajeros), Is.EqualTo(Partida.EsperaMaxima)); Assert.That(p.DarEntrada(t.Numero), Is.Null);
            }
        }
    }
}
