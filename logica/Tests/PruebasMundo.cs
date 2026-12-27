using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    public class PruebasMundo
    {
        static readonly Catalogo Cat = Datos.Catalogo;
        static readonly FichaMundo Ficha = Cat.Mundo;
        static Trazado Playa(string id) => Trazado.DesdeJson(File.ReadAllText(Path.Combine(Datos.Carpeta, "patios", id + ".json")), Cat.Construcciones);

        // Una de cada y, donde caben más, otros pueblos.
        static IEnumerable<string> Todas(List<string> ids) => ids.Concat(Enumerable.Repeat("pueblo", Ficha.Tamanos.Max(t => t.Pueblos) - 1));
        static (Mundo mundo, Trazado trazado) Al_azar(ulong semilla, string tamano, string playa = "patio_2")
        {
            var azar = new Azar(semilla); var ids = Ficha.Zonas.Select(z => z.Id).ToList(); azar.Barajar(ids);
            return Mundo.Inventar(Cat, Playa(playa), Todas(ids).Take(Ficha.Tamanos.First(t => t.Id == tamano).Zonas), tamano, semilla);
        }

        /// <summary>Una zona de cada tipo por cada lado, en mapas distintos.</summary>
        static IEnumerable<(Mundo mundo, Trazado trazado, Zona zona)> De(string tipo, string playa = "patio_2")
        {
            for (ulong s = 1, vistas = 0; vistas != 3; s++)
            {
                var (m, t) = Mundo.Inventar(Cat, Playa(playa), new[] { tipo, "pueblo", "monte" }.Distinct(), "pequeno", s); var z = m.Zonas.First(x => x.Tipo == tipo); ulong lado = z.Girada ? 1ul : 2ul;
                if ((vistas & lado) != 0) continue; vistas |= lado; yield return (m, t, z);
            }
        }

        static Trazado Hecho(Trazado.Cambio c) { Assert.That(c.Error, Is.Null); return c.Resultado; }

        [Test]
        public void Los_mapas_salen_bien_repartidos_con_cualquier_semilla([Values("pequeno", "mediano", "grande")] string tamano, [Values("patio_2", "patio_linea")] string playa)
        {
            var t = Ficha.Tamanos.First(x => x.Id == tamano); var piezas = Playa(playa).Piezas.ToList(); var marcas = new HashSet<string>();
            for (ulong s = 1; s <= 25; s++)
            {
                var (m, v) = Al_azar(s, tamano, playa); var l = v.Limites;
                Assert.That(m.Zonas.Count, Is.EqualTo(t.Zonas)); Assert.That(m.Zonas.Select(z => z.Nombre).Distinct().Count(), Is.EqualTo(t.Zonas));
                Assert.That((l.XMax - l.XMin, l.FilaMax - l.FilaMin), Is.EqualTo((t.Celdas, t.Filas)));
                foreach (var z in m.Zonas)
                {
                    Assert.That(z.X >= l.XMin && z.HastaX <= l.XMax && z.Fila >= l.FilaMin && z.HastaFila <= l.FilaMax, "se sale del mapa");
                    if (Ficha.Zona(z.Tipo).Costa) Assert.That(z.Girada ? z.Fila == l.FilaMin : z.HastaFila == l.FilaMax, "un puerto sin mar");
                    Assert.That(piezas.Any(p => z.Contiene(p.X, p.Fila)), Is.False, "encima de la playa");
                    Assert.That(m.Zonas.Any(o => o != z && z.X <= o.HastaX && o.X <= z.HastaX && z.Fila <= o.HastaFila && o.Fila <= z.HastaFila), Is.False, "dos zonas juntas");
                    // Ha cabido todo lo suyo, y nada se sale.
                    var suyos = v.Objetos.Where(o => z.Contiene(o.X, o.Fila)).ToList(); var hay = Ficha.Zona(z.Tipo).De(z).Objetos; int fijos = hay.Count(o => o.HastaFila == 0);     // el segundo pueblo y el tercero tienen menos casas
                    Assert.That(suyos.Count, fijos == hay.Count ? Is.EqualTo(fijos) : Is.GreaterThan(fijos + (z.Forma == 0 ? 30 : 10)), z.Tipo);
                    foreach (var h in suyos.SelectMany(v.Huella)) Assert.That(h.x0 >= z.X * Trazado.CeldaM && h.x1 <= z.HastaX * Trazado.CeldaM && h.y0 >= z.Fila * Trazado.SeparacionM && h.y1 <= z.HastaFila * Trazado.SeparacionM, z.Tipo);
                }
                Assert.That(v.Objetos.Any(o => v.Ficha(o).Carga != null), Is.False);
                marcas.Add(string.Join(" ", m.Zonas.Select(z => $"{z.X},{z.Fila}")));
            }
            Assert.That(marcas.Count, Is.EqualTo(25));
        }

        [Test]
        public void La_misma_semilla_da_el_mismo_mundo()
        {
            var (a, t) = Al_azar(7, "grande"); var (b, u) = Al_azar(7, "grande");
            Assert.That(Json.Escribir(a), Is.EqualTo(Json.Escribir(b))); Assert.That(t.AJson(), Is.EqualTo(u.AJson()));
            Assert.That(Trazado.DesdeJson(t.AJson(), Cat.Construcciones).AJson(), Is.EqualTo(t.AJson()));
            Assert.Throws<ArgumentException>(() => Mundo.Inventar(Cat, Playa("patio_2"), Ficha.Zonas.Select(z => z.Id).Append("pueblo"), "pequeno", 1));
        }

        /// <summary>También en el pequeño se puede elegir una zona de cada, y con montes y río. Si se añade un tipo de zona, tiene que seguir cabiendo.</summary>
        [Test]
        public void En_cualquier_mapa_caben_todas_las_zonas([Values("pequeno", "mediano", "grande")] string tamano, [Values("patio_2", "patio_linea")] string playa)
        {
            for (ulong s = 1; s <= 20; s++) { var (m, _) = Mundo.Inventar(Cat, Playa(playa), Ficha.Zonas.Select(z => z.Id), tamano, s, new[] { 0, 40, 100 }[s % 3], true); Assert.That(m.Zonas.Select(z => z.Tipo), Is.EquivalentTo(Ficha.Zonas.Select(z => z.Id))); }
            Assert.That(Ficha.Tamanos.Zip(Ficha.Tamanos.Skip(1), (a, b) => a.Celdas < b.Celdas && a.Filas < b.Filas && a.Zonas <= b.Zonas), Is.All.True);
        }

        [Test]
        public void Toda_mercancia_sale_de_alguna_zona_y_tiene_cargadero()
        {
            foreach (var m in Cat.Mercancias.Keys)
            {
                Assert.That(Ficha.Zonas.Count(z => z.Mercancias.Contains(m)), Is.EqualTo(1), m);
                Assert.That(Cat.Construcciones.Values.Any(c => c.Carga != null && c.Carga.Mercancias.Contains(m)), m);
            }
            foreach (var z in Ficha.Zonas) Assert.That(z.Viajeros == (z.Mercancias.Count == 0) && z.Rotulo.Contains("{0}"), z.Id);
        }

        /// <summary>En la parte libre de cada zona cabe una vía recta con su cargadero, y se llega a ella con una curva desde el final de la playa.</summary>
        [TestCaseSource(nameof(Tipos))]
        public void A_cada_zona_se_llega_y_en_ella_se_puede_cargar(string tipo)
        {
            foreach (var playa in new[] { "patio_2", "patio_linea" })
                foreach (var (m, t, z) in De(tipo, playa))
                {
                    int fila = z.Girada ? z.HastaFila - 39 : z.Fila + 39, x = z.X + 18; var v = Hecho(t.Tender(z.X + 6, fila, z.HastaX - 6, fila, false));
                    foreach (var q in Ficha.Zona(tipo).Mercancias)
                    {
                        var c = Cat.Construcciones.Values.First(k => k.Carga != null && k.Carga.Mercancias.Contains(q)); int donde = c.AlFinal ? z.HastaX - 6 : x;
                        var con = Hecho(v.PonerObjeto(c.Id, donde, fila, c.AlFinal)); var p = Partida.Nueva(Cat, con, 1, mundo: m);
                        Assert.That(p.LoQueCarga(p.Cargaderos.Single()), Does.Contain(q));
                    }
                    int inicio = v.Piezas.Where(p => p.Fila == 0 && p.FinFila == 0).Min(p => p.X);
                    Assert.That(new[] { z.X + 6, z.HastaX - 6 }.Any(a => v.Unir(inicio, 0, a, fila, false, 0).Error == null), $"{tipo} en {z.X},{z.Fila}: {v.Unir(inicio, 0, z.X + 6, fila, false, 0).Error}");
                }
        }
        static IEnumerable<string> Tipos() => Ficha.Zonas.Select(z => z.Id);

        [Test]
        public void El_muelle_y_los_barcos_quedan_en_el_agua()
        {
            foreach (var (m, t, z) in De("puerto"))
            {
                double borde = m.Mar(Cat) > 0 ? t.Limites.FilaMax * Trazado.SeparacionM : -t.Limites.FilaMin * Trazado.SeparacionM; var a = m.Adornos(Cat).ToList();
                Assert.That(a.Count, Is.GreaterThan(25)); foreach (var x in a) Assert.That(x.AbajoM * m.Mar(Cat), Is.GreaterThan(borde - 0.1), x.Modelo);
                foreach (var x in a.Where(o => o.Modelo.Contains("Carguero"))) Assert.That(x.AbajoM * m.Mar(Cat) - borde, Is.InRange(38, 45));
            }
        }

        /// <summary>Cada fábrica está pensada para tener una vía pegada, y al puerto le cabe una en el borde del muelle.</summary>
        [Test]
        public void Junto_a_cada_fabrica_cabe_su_via()
        {
            foreach (var f in Ficha.Zonas.Where(f => f.Objetos.Any(o => Cat.Construcciones[o.Tipos[0]].Modelo.Contains("/industrias/"))))
                foreach (var (_, t, z) in De(f.Id))
                    foreach (int fila in f.Objetos.Where(o => Cat.Construcciones[o.Tipos[0]].Modelo.Contains("/industrias/")).Select(o => o.Fila).Distinct().Concat(f.Costa ? new[] { Ficha.Filas } : new int[0]))
                        Assert.That(t.Tender(z.X + 2, z.Girada ? z.HastaFila - fila : z.Fila + fila, z.HastaX - 2, z.Girada ? z.HastaFila - fila : z.Fila + fila, false).Error, Is.Null, $"{f.Id}, fila {fila}");
        }

        [Test]
        public void Un_cargadero_solo_carga_lo_que_da_su_zona_y_las_partidas_que_eligieron_otra_cosa_siguen_igual()
        {
            foreach (bool libre in new[] { false, true })
            {
                var (m, t) = Mundo.Inventar(Cat, Playa("patio_2"), new[] { "mina", "campo" }, "pequeno", 3); m.CargarEnTodas = libre; var z = m.Zonas.First(o => o.Tipo == "mina"); int fila = z.Girada ? z.HastaFila - 39 : z.Fila + 39;
                // Uno en la mina y otro en la Vía 6, que está en la playa.
                var v = Hecho(Hecho(Hecho(t.Tender(z.X + 6, fila, z.HastaX - 6, fila, false)).PonerObjeto("cargadero_carbon", z.X + 18, fila, false)).PonerObjeto("cargadero_carbon", 42, 6, false));
                var p = Partida.Nueva(Cat, v, 1, mundo: m); var enMina = p.Cargaderos.First(o => o.Fila == fila); var enPlaya = p.Cargaderos.First(o => o.Fila == 6);
                Assert.That(p.LoQueCarga(enMina), Is.EqualTo(libre ? new[] { "carbon", "balasto", "mineral" } : new[] { "carbon" })); Assert.That(p.LoQueCarga(enPlaya), Is.EqualTo(libre ? new[] { "carbon", "balasto", "mineral" } : new string[0]));
                Assert.That(p.SePuedeCargar(Cat.Vagones.Values.First(k => k.Mercancias.Contains("balasto"))).Any(x => x.mercancia == "balasto"), Is.EqualTo(libre));
                // Vaciar se puede en los dos.
                var lleno = Datos.Vagon("a"); p.Patio.Colocar(new[] { lleno }, "v6", 2 * Trazado.DiagonalM + 24 * Trazado.CeldaM - lleno.LongitudM / 2);
                Assert.That(p.Ofertas().Any(o => o.Vagon == lleno && o.Mercancia == null)); 
                Assert.That(p.Cargar(lleno, null), Is.Null); for (int i = 0; i < 60; i++) p.Avanzar(1); Assert.That(lleno.Vacio); Assert.That(p.Ofertas().Any(o => o.Vagon == lleno), Is.EqualTo(libre));
            }
        }

        [Test]
        public void El_mundo_se_guarda_con_la_partida_y_las_de_antes_siguen_sin_el()
        {
            var (m, t) = Al_azar(5, "mediano"); var p = Partida.Nueva(Cat, t, 5, mundo: m); string s = p.Guardar(); var q = Partida.Cargar(Cat, s);
            Assert.That(q.Guardar(), Is.EqualTo(s)); Assert.That(q.Mundo.Zonas.Count, Is.EqualTo(m.Zonas.Count)); Assert.That(q.Trazado.Limites.XMin, Is.EqualTo(t.Limites.XMin));
            var vieja = Partida.Nueva(Cat, Datos.Trazado(2), 5); Assert.That(vieja.Mundo, Is.Null); Assert.That(vieja.Guardar(), Does.Not.Contain("mundo"));
        }

        [Test]
        public void Llega_sobre_todo_lo_que_dan_las_zonas()
        {
            int suyos = 0, todos = 0;
            for (ulong s = 1; s <= 12; s++)
            {
                var (m, t) = Mundo.Inventar(Cat, Playa("patio_2"), new[] { "campo", "aceria", "mina" }, "pequeno", s); var p = Partida.Nueva(Cat, t, s, mundo: m);
                var llegan = p.Esperan.SelectMany(e => e.Vehiculos).Where(v => !v.EsLocomotora).ToList(); todos += llegan.Count;
                suyos += llegan.Count(v => m.Zonas.Any(z => v.Vacio && Ficha.Zona(z.Tipo).Mercancias.Any(v.Vagon.Mercancias.Contains)));
            }
            Assert.That(suyos, Is.GreaterThan(todos / 2));
        }

        /// <summary>También con una sola zona, que da una sola mercancía: todos los trenes la traen y casi siempre es lo primero que se pide.</summary>
        [Test]
        public void Con_una_sola_zona_se_nota_lo_que_da()
        {
            int pedidos = 0;
            foreach (var zona in new[] { "monte", "mina", "puerto", "refineria" })
                for (ulong s = 1; s <= 10; s++)
                {
                    var (m, t) = Mundo.Inventar(Cat, Playa("patio_2"), new[] { zona }, "pequeno", s); var p = Partida.Nueva(Cat, t, s, mundo: m); string suya = Ficha.Zona(zona).Mercancias[0];
                    foreach (var e in p.Esperan) Assert.That(e.Vehiculos.Any(v => !v.EsLocomotora && v.Vacio && v.Vagon.Mercancias.Contains(suya)), $"{zona} {s}");
                    if (p.Pedido.Lineas.Any(l => l.Mercancia == suya)) pedidos++;
                }
            Assert.That(pedidos, Is.GreaterThanOrEqualTo(28), "de 40");
        }

        /// <summary>Que los trenes traigan casi siempre lo mismo no llena la playa de vagones que nadie pide.</summary>
        [TestCase("mina", 1ul), TestCase("puerto", 2ul), TestCase("aceria", 3ul)]
        public void Con_una_sola_zona_no_se_atasca(string zona, ulong semilla)
        {
            var (m, t) = Mundo.Inventar(Cat, Playa("patio_1"), new[] { zona }, "pequeno", semilla).Unidos(); var p = Partida.Nueva(Cat, t, semilla, mundo: m); var quien = new Maniobrista(p);
            for (int i = 0; i < 20; i++) { quien.Formar(); Assert.That(p.PedidosCumplidos, Is.EqualTo(i + 1)); }
        }

        /// <summary>Un tren va solo desde la playa hasta la mina, y vuelve.</summary>
        [Test]
        public void Un_tren_va_solo_a_una_zona_y_vuelve()
        {
            foreach (var (m, t, z) in De("mina"))
            {
                int fila = z.Girada ? z.HastaFila - 39 : z.Fila + 39; var v = Hecho(t.Tender(z.X + 6, fila, z.HastaX - 6, fila, false)); int inicio = v.Piezas.Where(o => o.Fila == 0 && o.FinFila == 0).Min(o => o.X);
                v = new[] { z.X + 6, z.HastaX - 6 }.Select(a => v.Unir(inicio, 0, a, fila, false, 0)).First(c => c.Error == null).Resultado;
                v = Hecho(Hecho(v.Renombrar(new Pieza(z.X + 18, fila, 0), "Mina")).PonerObjeto("cargadero_carbon", z.X + 18, fila, false));
                var p = Partida.Nueva(Cat, v, 2, mundo: m); var c = new Conductor { VelocidadKmh = 60 }; double masDeprisa = 0; var loco = p.Maniobras;
                string via = v.Compilar().Tramos.First(o => o.Nombre == "Mina").Id;
                void Viajar(string a) { Assert.That(c.Enviar(p, loco, a, AlLlegar.Parar), Is.Null); for (int i = 0; i < 40000 && p.Patio.Viajes.Any(); i++) { c.Mandar(p); p.Avanzar(0.05); masDeprisa = Math.Max(masDeprisa, p.Patio.VelocidadKmh); } Assert.That((c.Viaje, c.AvisoMal), Is.EqualTo(((Viaje)null, false)), c.Aviso); }
                Viajar(via); Assert.That(p.Patio.CorteDe(loco).Ocupacion().First().tramo.Id, Is.EqualTo(via)); Assert.That(masDeprisa, Is.GreaterThan(45));
                Viajar("v3"); Assert.That(p.Patio.CorteDe(loco).Ocupacion().First().tramo.Id, Is.EqualTo("v3"));
            }
        }

        [Test]
        public void Se_forman_trenes_en_la_playa_de_un_mundo()
        {
            var (m, t) = Al_azar(11, "mediano", "patio_1").Unidos(); var p = Partida.Nueva(Cat, t, 11, mundo: m); var quien = new Maniobrista(p);
            for (int i = 0; i < 4; i++) { quien.Formar(); Assert.That(p.PedidosCumplidos, Is.EqualTo(i + 1)); }
        }

        [Test]
        public void Solo_con_la_linea_tambien_se_puede_empezar()
        {
            for (ulong s = 1; s <= 10; s++)
            {
                var (m, t) = Al_azar(s, "pequeno", "patio_linea").Unidos(); var p = Partida.Nueva(Cat, t, s, mundo: m);
                Assert.That(p.Pedido, Is.Not.Null); Assert.That(p.DarEntrada(p.Esperan[0].Numero), Is.Null);
            }
        }
    }
}
