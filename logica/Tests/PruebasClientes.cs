using System;
using System.Collections.Generic;
using System.Linq;
using Newtonsoft.Json.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>Lo que piden las zonas y lo que se les lleva.</summary>
    public class PruebasClientes
    {
        static readonly Catalogo Cat = Datos.Catalogo;
        static readonly FichaMundo Ficha = Cat.Mundo;
        static IEnumerable<string> Tipos => Ficha.Zonas.Select(z => z.Id);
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

        [Test]
        public void La_mina_pide_madera_y_al_completar_un_pedido_pide_otro_sin_que_cambie_el_mapa()
        {
            var (p, mina, vias) = En(new[] { "mina", "monte" }, "madera"); Assert.That(mina.Necesita.Select(n => n.Mercancia), Is.EqualTo(new[] { "madera" })); Assert.That((mina.Pide, mina.PideVagones, mina.EsPueblo), Is.EqualTo(("madera", 4, false)));
            var monte = p.Clientes.Single(c => c != mina); Assert.That(monte.Pide, Is.EqualTo("carbon")); int hay = p.Trazado.Objetos.Count; Llevar(p, vias["madera"], "madera", 3);
            Assert.That((mina.Llevados, mina.PedidosCumplidos), Is.EqualTo((3, 0))); p = Partida.Cargar(Cat, p.Guardar()); mina = p.Clientes.Single(c => c.Zona.Tipo == "mina"); Assert.That((mina.Llevados, mina.Pide, mina.PideVagones), Is.EqualTo((3, "madera", 4)));
            Llevar(p, p.Patio.Red.Tramos[vias["madera"].Id], "madera", 2); Pasa(p, 2); Assert.That((mina.Llevados, mina.PedidosCumplidos, mina.PideVagones), Is.EqualTo((1, 1, 5))); Assert.That(p.Trazado.Objetos.Count, Is.EqualTo(hay));
            Assert.That(Noticias(p), Is.EqualTo(new[] { $"{mina.Nombre} ya tiene sus 4 vagones de madera. Ahora pide 5 de madera" })); Assert.That(p.Clientes.Single(c => c != mina).Llevados, Is.Zero);
        }

        [Test]
        public void Lo_que_llega_antes_de_pedirlo_se_guarda_y_cuenta_cuando_toca()
        {
            var (p, z, vias) = En(new[] { "aceria", "mina", "monte" }, "madera", "carbon"); Assert.That(z.Necesita.Select(n => n.Mercancia), Is.EqualTo(new[] { "carbon", "madera" })); Assert.That(z.Pide, Is.EqualTo("carbon")); Llevar(p, vias["madera"], "madera", 5);
            Assert.That((z.Llevados, z.Guardados("madera"), z.PedidosCumplidos), Is.EqualTo((0, 5, 0))); Llevar(p, vias["carbon"], "carbon", 4); Pasa(p, 3);
            // Con el carbón completa el suyo y, con lo guardado, también el de madera.
            Assert.That((z.PedidosCumplidos, z.Pide, z.PideVagones, z.Guardados("madera")), Is.EqualTo((2, "carbon", 6, 0))); Assert.That(Noticias(p).Count(n => n.Contains("ya tiene sus")), Is.EqualTo(2));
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
            var q = Partida.Cargar(Cat, j.ToString()); var c = q.Pueblos.Single(); Assert.That((c.Pide, c.PideVagones, c.Llevados, c.PedidosCumplidos), Is.EqualTo(("carbon", 7, 2, 3))); Assert.That(q.Clientes.Count, Is.EqualTo(3)); Assert.That(q.Clientes.Where(x => !x.EsPueblo).All(x => x.PideVagones == 4 && x.Llevados == 0 && x.Pide != null));
            // Y una sin nada apuntado, de antes de que pidiera nadie.
            j.Remove("pueblos"); Assert.That(Partida.Cargar(Cat, j.ToString()).Clientes.All(x => x.Pide != null)); Assert.That(Partida.Nueva(Cat, Datos.Trazado(), 1).Clientes, Is.Empty);
        }

        /// <summary>Durante unos días las zonas crecieron: los edificios que salieron entonces se quedan como los demás, y no sale ninguno más.</summary>
        [Test]
        public void Una_partida_de_cuando_las_zonas_crecian_conserva_sus_edificios()
        {
            var (p, _, _) = En(new[] { "pueblo", "aceria", "mina" }); var t = p.Trazado; var z = p.Mundo.Zonas.First(x => x.Tipo == "aceria"); int hay = t.Objetos.Count;
            for (int x = z.X + 2; t == p.Trazado && x < z.HastaX; x++) for (int f = z.Fila + 2; t == p.Trazado && f < z.HastaFila; f++) if (t.PonerObjeto("toma_fuel", x, f, false) is var con && con.Error == null) t = con.Resultado;
            Assert.That(p.Construir(t), Is.Null); var j = JObject.Parse(p.Guardar()); foreach (var x in j["pueblos"]) { x["puntos"] = 1000; x["casas"] = 7; }
            var q = Partida.Cargar(Cat, j.ToString()); Assert.That(q.Trazado.Objetos.Count, Is.EqualTo(hay + 1)); Pasa(q, 5); Assert.That(q.Trazado.Objetos.Count, Is.EqualTo(hay + 1)); Assert.That(Noticias(q), Is.Empty);
            Assert.That(Bien(q.Trazado.QuitarObjeto(q.Trazado.Objetos.Last())).Objetos.Count, Is.EqualTo(hay));
        }

        /// <summary>Un torpedo pesa 300 t y no sale a la línea general: ni viene en los trenes que llegan ni se pide para otra ciudad.</summary>
        [Test]
        public void Los_torpedos_solo_vienen_si_se_piden()
        {
            Assert.That(Cat.Vagones["torpedo"].SoloAPeticion); Assert.That(Cat.Vagones.Values.Count(v => v.SoloAPeticion), Is.EqualTo(1));
            for (ulong s = 1; s <= 4; s++)
            {
                var (m, t) = Mundo.Inventar(Cat, Datos.Trazado(1), new[] { "altos_hornos", "aceria" }, "pequeno", s).Unidos(); var p = Partida.Nueva(Cat, t, s, mundo: m); var quien = new Maniobrista(p);
                for (int i = 0; i < 16; i++) { Assert.That(p.Pedido.Lineas.Any(l => l.Mercancia == "arrabio"), Is.False); Assert.That(p.Esperan.SelectMany(e => e.Vehiculos).Concat(p.Patio.Vehiculos).Any(v => v.FichaId == "torpedo"), Is.False); quien.Formar(); }
                while (!p.PedirVagones("arrabio", 4)) p.DarEntrada(p.Esperan.First().Numero); Assert.That(p.Esperan.Last().Vehiculos.Skip(1).All(v => v.FichaId == "torpedo"));
            }
        }

        [Test]
        public void Se_piden_vagones_vacios_para_cualquier_mercancia()
        {
            foreach (string m in Ficha.Zonas.SelectMany(z => z.Mercancias).Distinct())
            {
                var p = Partida.Nueva(Cat, Datos.Trazado(2), 3); int esperan = p.Esperan.Count; Assert.That(p.PedirVagones(m, 6), m); Assert.That(p.Esperan.Count, Is.EqualTo(esperan + 1)); var t = p.Esperan.Last(); var l = t.Vehiculos[0].Locomotora; var w = t.Vehiculos.Skip(1).ToList();
                Assert.That(l.EsElectrica || l.EsUnidad, Is.False, m); Assert.That(w.Count, Is.InRange(w[0].Vagon.SoloAPeticion ? 2 : 4, 6), m); Assert.That(w.All(v => v.Vacio && v.Vagon == w[0].Vagon && v.Vagon.Mercancias.Contains(m)), m); Assert.That(t.LongitudM, Is.LessThan(260)); Assert.That(t.DeViajeros, Is.False);
                Assert.That(Fisica.MasaMaxRemolcadaT(l, GeneradorPedidos.RampaMaxima), Is.GreaterThanOrEqualTo(w.Count * (w[0].Vagon.TaraT + w[0].Vagon.CargaMaxT)), $"{m}: la {l.Nombre} no puede con {w.Count} {w[0].Vagon.Nombre}");
                while (p.PedirVagones(m, 4)) ; Assert.That(p.Esperan.Count(x => !x.DeViajeros), Is.EqualTo(Partida.EsperaMaxima)); Assert.That(p.DarEntrada(t.Numero), Is.Null);
            }
        }
    }
}
