using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Newtonsoft.Json.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>Estaciones, trenes de viajeros y pueblos que crecen.</summary>
    public class PruebasViajeros
    {
        static readonly Catalogo Cat = Datos.Catalogo;
        static readonly TipoEvento[] Golpes = { TipoEvento.EngancheBrusco, TipoEvento.ChoqueTopera, TipoEvento.CargaInterrumpida, TipoEvento.SalidaAntesDeTiempo };
        static Trazado Bien(Trazado.Cambio c) { Assert.That(c.Error, Is.Null); return c.Resultado; }
        static Trazado.Objeto Pone(ref Trazado t, string tipo, int x, int fila, bool girado = false) { t = Bien(t.PonerObjeto(tipo, x, fila, girado)); return t.Objetos.Last(); }
        static List<Vehiculo> Tren(string id, string letra = "V")
        {
            var f = Cat.TrenesViajeros.First(x => x.Id == id); int n = 0;
            return new[] { Vehiculo.Nueva(letra, f.Unidad != null ? Cat.Unidades[f.Unidad] : Cat.Locomotoras[f.Locomotora], false) }.Concat(f.Coches.Select(c => Vehiculo.SinCarga(letra + ++n, Cat.Coches[c]))).ToList();
        }

        /// <summary>Un mundo con un pueblo y una vía que pasa por su estación y sigue hasta un apeadero que queda fuera.</summary>
        static (Partida p, Cliente pueblo, Estacion dentro, Estacion fuera, Tramo via) Mundo_con_pueblo(ulong semilla = 1, bool conApeadero = true)
        {
            for (ulong s = semilla; ; s++)
            {
                var (m, t) = Mundo.Inventar(Cat, Datos.Trazado(2), new[] { "pueblo", "monte" }, "pequeno", s); var z = m.Zonas.First(x => x.Tipo == "pueblo"); int fila = z.Girada ? z.HastaFila - 46 : z.Fila + 46;
                foreach (int lado in new[] { -1, 1 })
                {
                    int x0 = lado < 0 ? z.X - 30 : z.X + 2, x1 = lado < 0 ? z.HastaX - 2 : z.HastaX + 30, fuera = lado < 0 ? z.X - 12 : z.HastaX + 12;
                    if (x0 < t.Limites.XMin || x1 > t.Limites.XMax || m.Zonas.Any(o => o != z && o.Contiene(fuera, fila))) continue; var c = t.Tender(x0, fila, x1, fila, true); if (c.Error != null) continue;
                    var u = Bien(c.Resultado.Renombrar(new Pieza(z.X + 20, fila, 0), "Ramal")); if (conApeadero) u = Bien(u.PonerObjeto("apeadero", fuera, fila, false)); var p = Partida.Nueva(Cat, u, s, mundo: m); var suya = p.Estaciones.Single(e => e.Pueblo != null);
                    return (p, p.Pueblos.Single(), suya, p.Estaciones.FirstOrDefault(e => e.Pueblo == null), suya.Via);
                }
            }
        }
        // La misma partida con esa gente esperando en cada estación, o con esos puntos en el pueblo.
        static Partida Con(Partida p, double? esperan = null, double? puntos = null)
        {
            var j = JObject.Parse(p.Guardar()); if (esperan is double e) foreach (var g in j["gente"]) g["esperan"] = e; if (puntos is double n) { var z = p.Pueblos.Single().Zona; j["pueblos"].Single(x => (int)x["x"] == z.X && (int)x["fila"] == z.Fila)["puntos"] = n; } return Partida.Cargar(Cat, j.ToString());
        }
        static double Pasar(Partida p, Conductor c, Func<bool> hasta, double maximo = 1500)
        {
            for (double t = 0; ; t += 0.05)
            {
                if (hasta()) return t; Assert.That(t, Is.LessThan(maximo), "no acaba: " + c?.Aviso + " // " + string.Join(" | ", p.Patio.Cortes) + " // " + string.Join(" | ", p.Patio.Viajes.Select(v => v.Espera)));
                c?.Mandar(p); Assert.That(p.Avanzar(0.05).Where(e => Golpes.Contains(e.Tipo)), Is.Empty, string.Join(" | ", p.Patio.Cortes));
            }
        }

        [Test]
        public void Los_trenes_de_viajeros_se_montan_con_lo_que_hay()
        {
            Assert.That(Cat.TrenesViajeros.Count, Is.GreaterThanOrEqualTo(6)); Assert.That(Cat.TrenesViajeros.Select(t => t.Id).Distinct().Count(), Is.EqualTo(Cat.TrenesViajeros.Count));
            foreach (var t in Cat.TrenesViajeros)
            {
                var tren = Tren(t.Id); Assert.That(tren.Sum(v => v.Plazas), Is.GreaterThan(90), t.Id); Assert.That(tren.Skip(1).All(v => v.EsCoche && !v.Vacio && v.Plazas > 0), t.Id); double largo = tren.Sum(v => v.LongitudM);
                Assert.That(largo, Is.InRange(25, 130), t.Id); TestContext.WriteLine($"{t.Nombre}: {largo:0} m, {tren.Sum(v => v.Plazas)} plazas, {tren.Sum(v => v.MasaT):0} t");
                if (t.Unidad == null) continue; var l = tren[0].Locomotora; Assert.That(l.EsUnidad && l.Coches.Sum(c => c.Ficha.LongitudM) == l.LongitudM && l.MasaT == l.Coches.Sum(c => c.Ficha.MasaT), t.Id);
                // Los coches van uno detrás de otro, sin montarse ni dejar huecos.
                double x = l.LongitudM / 2; foreach (var c in l.Coches) { Assert.That(c.CentroM + (c.Girado ? c.Ficha.Enganche2M : c.Ficha.Enganche1M), Is.EqualTo(x).Within(0.01), t.Id); x -= c.Ficha.LongitudM; }
                Assert.That(x, Is.EqualTo(-l.LongitudM / 2).Within(0.01)); Assert.That(Colocacion.Cuerpos(l).Select(c => c.Modelo).All(m => File.Exists(Path.Combine(Datos.Carpeta, "..", m + "_LOD1.glb"))), t.Id);
            }
        }

        // ---- andenes

        [Test]
        public void El_anden_es_todo_lo_largo_que_puede()
        {
            var t = Bien(Datos.Trazado(2).Tender(-60, 20, 40, 20, false)); var o = Pone(ref t, "apeadero", -10, 20); Assert.That(t.Anden(o), Is.EqualTo((-24.0, 24.0))); var g = Pone(ref t, "edificio_viajeros", 20, 20, true); Assert.That(t.Anden(g), Is.EqualTo((-60.0, 60.0)));
            // Una vía que lo cruza lo corta por ese lado, y si queda muy poco no hay andén.
            var u = Bien(t.Tender(-9, 20, -6, 21, false)); var (desde, hasta) = u.Anden(o).Value; Assert.That(desde, Is.EqualTo(-24)); Assert.That(hasta, Is.LessThan(12));
            var suelo = u.SueloDeAnden(o).Value; Assert.That(suelo.x1, Is.LessThan(-9 * Trazado.CeldaM + 2)); Assert.That(suelo.y0, Is.EqualTo(20 * Trazado.SeparacionM + 1.75).Within(1e-9));
            // Otra vía por el otro lado de la suya no molesta, y pegada por el suyo lo tapa.
            Assert.That(Bien(t.Tender(-30, 19, 10, 19, false)).Anden(o), Is.EqualTo((-24.0, 24.0)));
            // Sigue habiéndolo donde está el edificio de otra cosa: llega hasta ella.
            var w = t; Pone(ref w, "silo_grano", -8, 20); Assert.That(w.Anden(o).Value.hasta, Is.LessThan(24).And.GreaterThanOrEqualTo(0));
        }

        [Test]
        public void Las_piezas_del_anden_quedan_junto_a_su_via()
        {
            var t = Bien(Datos.Trazado(2).Tender(-60, 20, 40, 20, false)); Pone(ref t, "apeadero", -30, 20); Pone(ref t, "estacion_pueblo", -5, 20, true); Pone(ref t, "edificio_viajeros", 20, 20);
            foreach (var o in t.Objetos.Where(o => t.Ficha(o).Anden != null))
            {
                var piezas = Montaje.Objetos(t).Where(x => x.Objeto == o).ToList(); var (desde, hasta) = t.Anden(o).Value; Assert.That(piezas.Count(x => x.Modelo.EndsWith("Anden_6")), Is.EqualTo((hasta - desde) / 6));
                Assert.That(piezas.Count(x => x.Modelo.Contains("Anden_Rampa")), Is.EqualTo(2)); foreach (var x in piezas) Assert.That(File.Exists(Path.Combine(Datos.Carpeta, "..", x.Modelo + "_LOD1.glb")), x.Modelo);
                var gente = Montaje.Personas(t, o); Assert.That(gente.Count, Is.EqualTo(Montaje.PersonasMaximas)); foreach (var x in gente) Assert.That(File.Exists(Path.Combine(Datos.Carpeta, "..", x.Modelo + "_LOD1.glb")), x.Modelo);
                foreach (var x in gente) { Assert.That((-x.Postura.Z - o.Fila * Trazado.SeparacionM) * (o.Girado ? -1 : 1), Is.InRange(2.7, 4.4)); Assert.That(gente.Concat(piezas.Where(y => y.AlturaM > 0)).Where(y => y != x).Min(y => Math.Sqrt(Math.Pow(x.Postura.X - y.Postura.X, 2) + Math.Pow(x.Postura.Z - y.Postura.Z, 2))), Is.GreaterThan(0.6), x.Modelo + " pegada a otra cosa"); }
                // Farolas, bancos y carteles: encima del andén, sin meterse en la vía ni en el edificio.
                foreach (var x in piezas.Where(x => x.AlturaM > 0))
                {
                    double lado = (-x.Postura.Z - o.Fila * Trazado.SeparacionM) * (o.Girado ? -1 : 1), a = (x.Postura.X - o.X * Trazado.CeldaM) * (o.Girado ? -1 : 1);
                    Assert.That(Math.Abs(lado), Is.InRange(4, 6), x.Modelo); foreach (var h in t.Huella(o)) Assert.That(x.Postura.X > h.x0 && x.Postura.X < h.x1 && -x.Postura.Z > h.y0 && -x.Postura.Z < h.y1, Is.False, $"{x.Modelo} de {o.Tipo} a {a:0.0} dentro del edificio");
                }
            }
        }

        // ---- subir y bajar

        [Test]
        public void El_pueblo_llena_su_estacion_y_un_tren_los_lleva_y_los_trae([Values("ferrobus", "coches_azules")] string tipo)
        {
            var (p, pueblo, dentro, fuera, via) = Mundo_con_pueblo(); Assert.That(pueblo.Habitantes, Is.InRange(150, 500)); Assert.That(dentro.Sirve && fuera.Sirve); Assert.That(dentro.Nombre, Is.EqualTo(pueblo.Nombre));
            var tren = Tren(tipo); p.Patio.Colocar(tren, via.Id, 5); var l = tren[0]; Pasar(p, null, () => dentro.Esperan >= 60, 600); Assert.That(fuera.Esperan, Is.Zero);
            var c = new Conductor { VelocidadKmh = 60 }; Assert.That(c.Enviar(p, l, dentro), Is.Null); int esperaban = 0; Pasar(p, c, () => { if (p.Patio.Viajes.Any()) esperaban = Math.Max(esperaban, dentro.Esperan); return !p.Patio.Viajes.Any(); });
            Assert.That(p.EnEstacion(p.Patio.CorteDe(l)), Is.EqualTo(dentro)); int van = tren.Sum(v => v.Viajeros); Assert.That(van, Is.InRange(60, esperaban + 1)); Assert.That(c.Aviso, Does.Contain($"han subido {van} viajeros")); c.Aviso = null; double puntos = pueblo.Puntos;
            Assert.That(c.Enviar(p, l, fuera), Is.Null); Pasar(p, c, () => !p.Patio.Viajes.Any()); Assert.That(tren.Sum(v => v.Viajeros), Is.Zero); Assert.That(c.Aviso, Does.Contain($"han bajado {van} viajeros")); Assert.That(fuera.DePaso, Is.InRange(van - 1, van)); Assert.That(pueblo.Viajeros, Is.EqualTo(van));
            // Al cabo de un rato quieren volver, y al volver también cuentan.
            Pasar(p, c, () => fuera.Esperan >= van - 1, 400); c.Aviso = null; Assert.That(c.Enviar(p, l, fuera), Is.Null); Pasar(p, c, () => !p.Patio.Viajes.Any()); Assert.That(tren.Sum(v => v.Viajeros), Is.GreaterThanOrEqualTo(van - 1));
            Assert.That(c.Enviar(p, l, dentro), Is.Null); Pasar(p, c, () => !p.Patio.Viajes.Any()); Assert.That(pueblo.Viajeros, Is.GreaterThanOrEqualTo(2 * van - 1)); Assert.That(pueblo.Nuevos > 0 || pueblo.Puntos > puntos);
        }

        [Test]
        public void El_tren_para_con_su_centro_en_el_del_anden([Values("ferrobus", "unidad_447", "estrella")] string tipo, [Values(1ul, 5ul)] ulong semilla)
        {
            var (p, _, dentro, fuera, via) = Mundo_con_pueblo(semilla); var tren = Tren(tipo); p.Patio.Colocar(tren, via.Id, 5); var c = new Conductor { VelocidadKmh = 60 };
            foreach (var e in new[] { dentro, fuera, dentro })
            {
                Assert.That(c.Enviar(p, tren[0], e), Is.Null); Pasar(p, c, () => !p.Patio.Viajes.Any()); Assert.That(c.AvisoMal, Is.False, c.Aviso); var corte = p.Patio.CorteDe(tren[0]); var (desde, hasta) = e.Anden.Value;
                var paso = corte.Camino.Single(); double medio = corte.InicioM + corte.LongitudM / 2;
                double centro = via.Piezas[0].X * Trazado.CeldaM + (paso.Directo ? medio : via.LongitudM - medio), debe = e.Edificio.X * Trazado.CeldaM + (e.Edificio.Girado ? -1 : 1) * (desde + hasta) / 2; Assert.That(centro, Is.EqualTo(debe).Within(1), e.Nombre);
            }
        }

        [Test]
        public void Un_recorrido_lleva_gente_de_una_estacion_a_otra_y_el_pueblo_crece()
        {
            var (p, pueblo, dentro, fuera, via) = Mundo_con_pueblo(); var tren = Tren("camello"); p.Patio.Colocar(tren, via.Id, 5); var c = new Conductor { VelocidadKmh = 60 }; int casas = p.Trazado.Objetos.Count, habitantes = pueblo.Habitantes;
            Assert.That(c.Repetir(p, tren[0], new[] { new Parada(dentro) }), Is.Not.Null); Assert.That(c.Repetir(p, tren[0], new[] { new Parada(dentro), new Parada(fuera) }), Is.Null); var r = p.Recorridos.Single(); var noticias = new List<string>();
            double t = Pasar(p, c, () => { while (p.Noticia() is string n) noticias.Add(n); return r.Vueltas == 8; }, 4000); Assert.That(c.Aviso, Is.Null); Assert.That(r.Viajeros, Is.GreaterThan(300)); Assert.That(pueblo.Viajeros, Is.EqualTo(r.Viajeros));
            Assert.That(pueblo.Nuevos, Is.GreaterThan(1)); Assert.That(p.Trazado.Objetos.Count, Is.EqualTo(casas + pueblo.Nuevos)); Assert.That(pueblo.Habitantes, Is.GreaterThan(habitantes)); Assert.That(noticias.Count, Is.EqualTo(pueblo.Nuevos)); TestContext.WriteLine($"{t:0} s, {r.Viajeros} viajeros, {pueblo.Nuevos} casas: {string.Join(" / ", noticias)}");
        }

        [Test]
        public void Al_guardar_no_se_pierde_nadie([Values(150, 176, 260)] int segundos)
        {
            var (p, pueblo, dentro, fuera, via) = Mundo_con_pueblo(); var tren = Tren("mikado"); p.Patio.Colocar(tren, via.Id, 5); var c = new Conductor { VelocidadKmh = 50 }; Assert.That(c.Repetir(p, tren[0], new[] { new Parada(dentro), new Parada(fuera) }), Is.Null);
            double t = 0; Pasar(p, c, () => (t += 0.05) > segundos); var q = Partida.Cargar(Cat, p.Guardar()); var d = new Conductor { VelocidadKmh = 50 }; Assert.That(q.Guardar(), Is.EqualTo(p.Guardar()));
            var s = q.Pueblos.Single(); Assert.That((s.Habitantes, s.Viajeros, s.Puntos, s.Pide), Is.EqualTo((pueblo.Habitantes, pueblo.Viajeros, pueblo.Puntos, pueblo.Pide))); Assert.That(q.Estaciones.Select(e => (e.Id, e.Esperan, e.DePaso)), Is.EqualTo(p.Estaciones.Select(e => (e.Id, e.Esperan, e.DePaso))));
            Assert.That(q.Patio.Vehiculos.Select(v => v.Viajeros), Is.EqualTo(p.Patio.Vehiculos.Select(v => v.Viajeros))); int v0 = q.Recorridos.Single().Vueltas; Pasar(q, d, () => q.Recorridos.Single().Vueltas == v0 + 2, 1500); Assert.That(q.Recorridos.Single().Viajeros, Is.GreaterThan(0)); Assert.That(d.Aviso, Is.Null);
        }

        [Test]
        public void Conduciendo_se_para_en_el_anden_y_se_abren_las_puertas()
        {
            var (p, pueblo, dentro, fuera, via) = Mundo_con_pueblo(); var tren = Tren("trd"); p.Patio.Colocar(tren, via.Id, 5); var l = tren[0]; Assert.That(p.Patio.Conducir(l)); p.Patio.CambiarSentido(1); var corte = p.Patio.CorteDe(l);
            var cerca = new[] { dentro, fuera }.OrderBy(e => Math.Abs(e.Edificio.X - via.Piezas[0].X)).First(); Assert.That(p.EnEstacion(corte), Is.Null); Assert.That(p.Subir(corte, cerca), Does.Contain("no está en el andén"));
            var c = new Conductor { VelocidadKmh = 40 }; c.Hacia = 1; Pasar(p, c, () => p.EnEstacion(p.Patio.CorteDe(l)) != null, 300); p = Con(p, 30.5); l = p.Patio.Vehiculos.Single(v => v.Id == l.Id); corte = p.Patio.CorteDe(l); cerca = p.Estaciones.Single(e => e.Id == cerca.Id); Assert.That(p.EnEstacion(corte), Is.EqualTo(cerca)); Assert.That(cerca.Esperan, Is.EqualTo(30));
            Assert.That(p.Moverian(corte, cerca), Is.EqualTo((0, 30))); Assert.That(p.Subir(corte, cerca), Is.Null); Assert.That(p.Subir(corte, cerca), Is.EqualTo("Ya está subiendo la gente")); Assert.That(p.DarSalida().Single(), Does.Contain("suba y baje"));
            var ev = new List<TipoEvento>(); while (p.Faenas.Any()) ev.AddRange(p.Avanzar(0.05).Select(e => e.Tipo)); Assert.That(ev, Is.EqualTo(new[] { TipoEvento.ViajerosListos })); Assert.That(l.Viajeros, Is.EqualTo(30)); Assert.That(p.Noticia(), Does.Contain("han subido 30 viajeros"));
            // Si se va antes de que acaben, no se mueve nadie.
            p = Con(p, 10); l = p.Patio.Vehiculos.Single(v => v.Id == l.Id); corte = p.Patio.CorteDe(l); cerca = p.Estaciones.Single(e => e.Id == cerca.Id); Assert.That(p.Subir(corte, cerca), Is.Null); c.Hacia = 1; ev.Clear(); while (p.Faenas.Any()) { c.Mandar(p); ev.AddRange(p.Avanzar(0.05).Select(e => e.Tipo)); } Assert.That(ev, Does.Contain(TipoEvento.SalidaAntesDeTiempo)); Assert.That(l.Viajeros, Is.EqualTo(30));
        }

        [Test]
        public void Con_una_sola_estacion_no_sube_nadie_y_lo_dice()
        {
            var (p, _, dentro, _, via) = Mundo_con_pueblo(1, false); var tren = Tren("ferrobus"); p.Patio.Colocar(tren, via.Id, 5); p = Con(p, 50); tren = p.Patio.Vehiculos.Where(v => v.Id == "V").ToList(); dentro = p.Estaciones.Single(); var c = new Conductor { VelocidadKmh = 60 };
            Assert.That(c.Enviar(p, tren[0], dentro), Is.Null); Pasar(p, c, () => !p.Patio.Viajes.Any()); Assert.That(tren[0].Viajeros, Is.Zero); Assert.That(c.Aviso, Does.Contain("hace falta otra estación"));
        }

        // ---- el pueblo

        /// <summary>Con cualquier semilla caben muchas casas, todas dentro del pueblo y sin tapar andenes ni vías.</summary>
        [Test]
        public void Un_pueblo_crece_hasta_llenar_su_sitio([Values(1ul, 2ul, 3ul, 4ul)] ulong semilla)
        {
            var (p, pueblo, dentro, _, _) = Mundo_con_pueblo(semilla * 7); var anden = dentro.Anden; int antes = pueblo.Habitantes, suelos = p.Mundo.Suelos(Cat, p.Trazado).Count(); var t = p.Trazado; p = Con(p, puntos: 1e6); pueblo = p.Pueblos.Single();
            for (int i = 0; i < 80 && pueblo.Siguiente != null; i++) { for (int k = 0; k < 20; k++) p.Avanzar(0.05); Assert.That(pueblo.Nuevos, Is.EqualTo(i + 1).Or.EqualTo(i)); }
            Assert.That(pueblo.Siguiente, Is.Null); Assert.That(pueblo.Habitantes, Is.GreaterThan(antes + 600)); Assert.That(p.Estaciones.Single(e => e.Pueblo != null).Anden, Is.EqualTo(anden)); Assert.That(p.Trazado.Piezas, Is.EquivalentTo(t.Piezas)); Assert.That(p.Mundo.Suelos(Cat, p.Trazado).Count(), Is.EqualTo(suelos + 4));
            foreach (var o in p.Trazado.Objetos.Skip(t.Objetos.Count)) { Assert.That(pueblo.Zona.Contiene(o.X, o.Fila)); foreach (var h in p.Trazado.Huella(o)) Assert.That(h.x0 >= pueblo.Zona.X * Trazado.CeldaM - 0.01 && h.x1 <= pueblo.Zona.HastaX * Trazado.CeldaM + 0.01, o.Tipo); }
            foreach (var a in p.Trazado.Objetos) foreach (var b in p.Trazado.Objetos.Where(b => b != a)) foreach (var h in p.Trazado.Huella(a)) foreach (var k in p.Trazado.Huella(b)) Assert.That(h.x0 < k.x1 - 0.01 && k.x0 < h.x1 - 0.01 && h.y0 < k.y1 - 0.01 && k.y0 < h.y1 - 0.01, Is.False, $"{a.Tipo} con {b.Tipo}");
            TestContext.WriteLine($"{antes} -> {pueblo.Habitantes} habitantes, {pueblo.Nuevos} casas: " + string.Join(" ", p.Trazado.Objetos.Skip(t.Objetos.Count).GroupBy(o => o.Tipo).Select(g => g.Count() + " " + g.Key))); Assert.That(Partida.Cargar(Cat, p.Guardar()).Pueblos.Single().Habitantes, Is.EqualTo(pueblo.Habitantes));
        }

        [Test]
        public void Mientras_se_hacen_obras_no_salen_casas()
        {
            var (p, pueblo, _, _, _) = Mundo_con_pueblo(); p = Con(p, puntos: pueblo.HaceFalta); pueblo = p.Pueblos.Single(); p.EnObras = true; for (int k = 0; k < 60; k++) p.Avanzar(0.05); Assert.That(pueblo.Nuevos, Is.Zero); p.EnObras = false; for (int k = 0; k < 30; k++) p.Avanzar(0.05); Assert.That(pueblo.Nuevos, Is.EqualTo(1));
        }

        [Test]
        public void El_pueblo_pide_lo_que_dan_las_otras_zonas_y_crece_si_se_lo_llevan()
        {
            var (p, pueblo, _, _, via) = Mundo_con_pueblo(); Assert.That(pueblo.Pide, Is.EqualTo("madera")); int faltan = pueblo.PideVagones; Assert.That(faltan, Is.EqualTo(4)); var t = p.Trazado; var z = pueblo.Zona; int fila = via.Piezas[0].Fila, hay = 0;
            var c = Cat.Construcciones.Values.First(k => k.Carga != null && !k.AlFinal && k.Carga.Mercancias.Contains("madera")); foreach (int x in Enumerable.Range(z.X + 24, 14)) if (t.PonerObjeto(c.Id, x, fila, z.Girada) is var con && con.Error == null) { t = con.Resultado; break; }
            Assert.That(p.Construir(t), Is.Null); var l = Datos.Loco("L", "renfe_333", false); var f = Cat.Vagones.Values.First(v => v.Mercancias.Contains("madera")).Id; var w = Enumerable.Range(0, 4).Select(i => Datos.Vagon("m" + i, "madera", f)).ToList(); via = p.Estaciones[0].Via;
            p.Patio.Colocar(new[] { l }.Concat(w), via.Id, 5); var m = new Conductor { VelocidadKmh = 30 }; Assert.That(m.Enviar(p, l, via.Id, AlLlegar.Vaciar), Is.Null); Pasar(p, m, () => { hay = Math.Max(hay, pueblo.Llevados); return !p.Patio.Viajes.Any(); });
            Assert.That(hay, Is.EqualTo(3)); Assert.That(pueblo.PedidosCumplidos, Is.EqualTo(1)); Assert.That(pueblo.PideVagones, Is.EqualTo(5)); Assert.That(pueblo.Nuevos, Is.GreaterThan(0)); var dicho = new List<string>(); while (p.Noticia() is string n) dicho.Add(n); Assert.That(dicho, Has.Some.Contains("ya tiene sus 4 vagones de madera"));
        }

        // ---- con lo demás

        [Test]
        public void Un_tren_de_viajeros_se_pide_entra_y_se_va_sin_estorbar_a_los_pedidos()
        {
            var p = Partida.Nueva(Cat, Datos.Trazado(2), 1); int esperan = p.Esperan.Count; Assert.That(p.PedirTrenDeViajeros("coches_azules")); Assert.That(p.Esperan.Count, Is.EqualTo(esperan + 1)); var tren = p.Esperan.Last(); Assert.That(tren.DeViajeros && tren.Vehiculos.Count == 4);
            var q = Partida.Cargar(Cat, p.Guardar()); Assert.That(q.Esperan.Last().Vehiculos.Select(v => v.FichaId), Is.EqualTo(tren.Vehiculos.Select(v => v.FichaId))); for (int i = 0; i < 40; i++) p.PedirTrenDeViajeros("ferrobus"); Assert.That(p.Esperan.Count(t => t.DeViajeros), Is.LessThan(12));
            // Ni sus coches cuentan como vagones del pedido, ni su locomotora como la que se va a llevar uno.
            Assert.That(p.Pedido.Revisar(tren.Vehiculos, Cat), Has.Some.Contains("coches de viajeros")); Assert.That(p.Pedido.Revisar(tren.Vehiculos, Cat).Any(x => x.Contains("vacío")), Is.False);
            Assert.That(p.DarEntrada(tren.Numero), Is.Null); var corte = p.Patio.CorteDe(tren.Vehiculos[0]); Assert.That(p.Patio.Conducida, Is.EqualTo(tren.Vehiculos[0])); int hechos = p.PedidosCumplidos;
            Assert.That(p.DarSalida(), Is.Empty); Assert.That(p.Patio.Vehiculos.Any(v => v.EsCoche), Is.False); Assert.That(p.PedidosCumplidos, Is.EqualTo(hechos)); Assert.That(p.RevisionesFallidas, Is.Zero);
        }

        [Test]
        public void Quitar_o_mover_la_estacion_para_al_tren_que_iba_a_ella()
        {
            var (p, _, dentro, fuera, via) = Mundo_con_pueblo(); var tren = Tren("ferrobus"); p.Patio.Colocar(tren, via.Id, 5); var c = new Conductor { VelocidadKmh = 60 }; Assert.That(c.Repetir(p, tren[0], new[] { new Parada(dentro), new Parada(fuera) }), Is.Null);
            for (int i = 0; i < 60; i++) { c.Mandar(p); p.Avanzar(0.05); } Assert.That(p.Construir(p.Trazado.QuitarObjeto(dentro.Edificio).Resultado), Is.Null); Pasar(p, c, () => !p.Patio.Viajes.Any(), 60); Assert.That(c.AvisoMal); Assert.That(c.Aviso, Does.Contain("ya no está"));
            Assert.That(p.Recorridos.Single().Parado, Is.Not.Null); var q = Partida.Cargar(Cat, p.Guardar()); Assert.That(q.Recorridos.Single().Paradas.Count, Is.EqualTo(2));
        }
    }
}
