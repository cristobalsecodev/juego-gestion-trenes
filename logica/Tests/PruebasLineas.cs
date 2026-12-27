using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    static class DeLineas
    {
        /// <summary>
        /// Lo primero que hace el jugador: unir los dos túneles a la playa, con una curva desde cada uno hasta el mango que le queda enfrente. Antes de su topera, para que
        /// detrás quede un trozo donde la de maniobras no estorba.
        /// </summary>
        public static Trazado Unido(this Trazado t)
        {
            const int rabo = 4; int fila = t.Compilar().Tramos.Single(x => x.Id == "mango2").Piezas[0].Fila; bool Derecha(Trazado.PuntoSalida b) => b.X > b.ProtegidaDesdeX; bool juntos = Derecha(t.Llegada) == Derecha(t.Salida);
            var recta = t.Piezas.Where(p => p.Recta() && p.Fila == fila && p.X > t.Limites.XMin && p.X < t.Limites.XMax).ToList(); int izquierda = recta.Min(p => p.X), derecha = recta.Max(p => p.X) + 1;
            foreach (var b in new[] { t.Llegada, t.Salida })
            {
                int dentro = rabo * (juntos && b == t.Llegada ? 2 : 1), x = Derecha(b) ? derecha - dentro : izquierda + dentro; if (t.LlegadaUnida && b == t.Llegada || t.SalidaUnida && b == t.Salida) continue;
                var c = t.Unir(x, fila, b.ProtegidaDesdeX, b.Fila, true); Assert.That(c.Error, Is.Null, $"{t.Donde(b)}: de {x},{fila} a {b.ProtegidaDesdeX},{b.Fila}"); t = c.Resultado;
            }
            return t;
        }
        static bool Recta(this Pieza p) => p.Curva == null && p.Baja == 0;
        public static (Mundo mundo, Trazado trazado) Unidos(this (Mundo mundo, Trazado trazado) x) => (x.mundo, x.trazado.Unido());

        // Lo que hace una zona con un vagón, o un pueblo con un coche, sin tener que ir hasta allí.
        static object Dentro(object de, string que, params object[] con) { const System.Reflection.BindingFlags suyo = System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic; return de.GetType().GetField(que, suyo) is System.Reflection.FieldInfo f ? f.GetValue(de) : de.GetType().GetMethod(que, suyo).Invoke(de, con); }
        public static void Preparar(this Partida p) => Dentro(p, "Preparar");
        public static void Llenar(this Vehiculo v, string mercancia, string subtipo) => Dentro(v, "Cargar", Cargador.Elegir(v.Vagon, mercancia, subtipo, Datos.Catalogo, new Azar(1)));
        public static void SubeGente(this Vehiculo v, int cuantos = 10) => ((List<Grupo>)Dentro(v, "grupos")).Add(new Grupo { Origen = "0,0", Cuantos = cuantos });

        /// <summary>Las vías de la playa: todas menos las dos líneas, que van cada una a su túnel.</summary>
        public static IEnumerable<Pieza> DeLaPlaya(this Trazado t) => t.Piezas.Where(p => p.Curva == null && t.Bocas().All(b => p.Fila != b.fila));
        /// <summary>De cada boca, la primera celda que ya no es del mapa, su fila y hacia dónde se va por ella.</summary>
        public static IEnumerable<(int x, int fila, int hacia)> Bocas(this Trazado t) => new[] { t.Llegada, t.Salida }.Select(b => { int s = b.X > b.ProtegidaDesdeX ? 1 : -1; return (s > 0 ? t.Limites.XMax : t.Limites.XMin, b.Fila, s); });
        public static string Donde(this Trazado t, Trazado.PuntoSalida b) => (b.X > b.ProtegidaDesdeX ? "derecha" : "izquierda") + (b.Fila * 2 > t.Limites.FilaMin + t.Limites.FilaMax ? " abajo" : " arriba");
    }

    /// <summary>Las dos vías por las que llegan y se van los trenes, cada una por el túnel de una esquina del mapa.</summary>
    public class PruebasLineas
    {
        static readonly Catalogo Cat = Datos.Catalogo; const double C = Trazado.CeldaM, F = Trazado.SeparacionM;

        static (Mundo m, Trazado t) Mapa(ulong s, string tamano = "pequeno", int playa = 1, int escarpado = 0, bool rio = false)
        {
            var zonas = Cat.Mundo.Zonas.Select(z => z.Id).ToList(); new Azar(s).Barajar(zonas); return Mundo.Inventar(Cat, Datos.Trazado(playa), zonas.Take(Cat.Mundo.Tamanos.First(x => x.Id == tamano).Zonas), tamano, s, escarpado, rio).Unidos();
        }
        static Partida Nueva(ulong s, string tamano = "pequeno", int playa = 1, int escarpado = 0) { var (m, t) = Mapa(s, tamano, playa, escarpado); return Partida.Nueva(Cat, t, s, mundo: m); }
        static Tramo Via(Partida p, string id) => p.Patio.Red.Tramos[id];
        static List<Evento> Pasar(Partida p, Conductor c, double segundos, Func<bool> hasta = null) { var e = new List<Evento>(); for (double s = 0; s < segundos && (hasta == null || !hasta()); s += 0.1) { c.Mandar(p); e.AddRange(p.Avanzar(0.1)); } return e; }

        // ---- el mapa

        /// <summary>Con las tres playas y en los tres tamaños, llano o escarpado, cada línea acaba en su esquina y dentro de un túnel, y a la luz no hay nada fuera del mapa.</summary>
        [Test]
        public void Cada_linea_se_mete_en_un_tunel_en_una_esquina_distinta([Values("pequeno", "mediano", "grande")] string tamano, [Values(0, 45, 100)] int escarpado)
        {
            var usadas = new HashSet<string>();
            for (ulong s = 1; s <= 12; s++)
            {
                var (m, t) = Mapa(s, tamano, s % 2 == 0 ? 1 : 2, escarpado, s % 3 == 0); var l = t.Limites; string que = $"{tamano} {escarpado} {s}"; Assert.That(t.Error(), Is.Null, que);
                string llegada = t.Donde(t.Llegada), salida = t.Donde(t.Salida); Assert.That(llegada, Is.Not.EqualTo(salida), que); usadas.Add("llega " + llegada); usadas.Add("sale " + salida);
                var p = Partida.Nueva(Cat, t, s, mundo: m); Assert.That(p.Linea.Id, Is.EqualTo("tunel_salida")); Assert.That(p.TunelDeLlegada.Id, Is.EqualTo("tunel_llegada"));
                foreach (var v in new[] { p.Linea, p.TunelDeLlegada })
                {
                    var b = v == p.Linea ? t.Salida : t.Llegada; double bajo = t.Tuneles(v).Sum(x => x.hasta - x.desde); Assert.That(bajo, Is.GreaterThan(385), $"{que}: {v.Id} va {bajo:0} m bajo tierra");
                    Assert.That(Math.Min(b.Fila - l.FilaMin, l.FilaMax - b.Fila) * F, Is.LessThan(120), que);
                }
                foreach (var (x, fila, hacia) in t.Bocas())
                {
                    Assert.That(m.Relieve.Altura((x - hacia * 2) * C, fila * F), Is.EqualTo(0), $"{que}: delante de la boca no hay monte"); Assert.That(m.Relieve.Altura((x + hacia * 4) * C, fila * F), Is.GreaterThan(Relieve.TunelM), que);
                    if (m.Relieve.Rio != null) for (int i = -4; i < 32; i++) Assert.That(m.Relieve.Rio.Dentro((x + hacia * i) * C, fila * F), Is.EqualTo(0), $"{que}: el río no pasa por la boca");
                }
                foreach (var c in t.Curvas) foreach (var q in c.Curva.Muestras) { Assert.That(q.sitio.X, Is.InRange(l.XMin * C, l.XMax * C), que); Assert.That(-q.sitio.Z, Is.InRange(l.FilaMin * F, l.FilaMax * F), que); Assert.That(m.ZonaEn((int)Math.Round(q.sitio.X / C), (int)Math.Round(-q.sitio.Z / F)), Is.Null, $"{que}: no pasa por ninguna zona"); }
            }
            Assert.That(usadas.Count, Is.GreaterThanOrEqualTo(6), string.Join(", ", usadas));
        }

        [Test]
        public void Salen_en_todas_las_esquinas_y_con_la_misma_semilla_en_las_mismas()
        {
            var parejas = new HashSet<string>(); for (ulong s = 1; s <= 60; s++) { var t = Mapa(s).t; parejas.Add(t.Donde(t.Llegada) + " / " + t.Donde(t.Salida)); if (s < 5) Assert.That(Mapa(s).t.AJson(), Is.EqualTo(t.AJson())); }
            Assert.That(parejas.Select(x => x.Split('/')[0]).Distinct().Count(), Is.EqualTo(4)); Assert.That(parejas.Select(x => x.Split('/')[1]).Distinct().Count(), Is.EqualTo(4)); Assert.That(parejas.Count, Is.GreaterThanOrEqualTo(8));
        }

        [Test]
        public void Tambien_en_una_playa_sin_mundo()
        {
            const int playa = 2; for (ulong s = 1; s <= 20; s++)
            {
                var t = Datos.Trazado(playa).ConTuneles(s); Assert.That(t.Llegada, Is.Not.Null, $"playa {playa}, {s}"); var p = Partida.Nueva(Cat, t, s); Assert.That(p.Trazado.Tuneles(p.Linea).Count, Is.EqualTo(1));
                var q = Partida.Cargar(Cat, p.Guardar()); Assert.That(q.Guardar(), Is.EqualTo(p.Guardar())); Assert.That(q.Trazado.Tuneles(q.TunelDeLlegada).Count, Is.EqualTo(1)); Assert.That(p.Construir(p.Trazado), Is.Null); Assert.That(p.Trazado.Tuneles(p.Linea).Count, Is.EqualTo(1), "también después de construir");
            }
        }

        /// <summary>Lo que hay junto a la boca y bajo tierra no se puede tocar; la vía que va hasta la playa sí.</summary>
        [Test]
        public void Junto_a_las_bocas_no_se_construye()
        {
            for (ulong s = 1; s <= 6; s++)
            {
                var t = Mapa(s).t; Assert.That(t.PonerObjeto("silo_grano", t.Bocas().First().x, t.Bocas().First().fila, false).Error, Is.Not.Null);
                foreach (var (x, fila, hacia) in t.Bocas()) { Assert.That(t.Levantar(new[] { new Pieza(x + (hacia > 0 ? 3 : -4), fila, 0) }).Error, Is.Not.Null); Assert.That(t.Tender(x - hacia * 2, fila, x - hacia * 8, fila + 6, false).Error, Is.Not.Null); }
            }
        }

        /// <summary>La vía que va del túnel a la playa se puede quitar y hacer de otra manera. Mientras no esté, no llega nadie.</summary>
        [Test]
        public void La_via_de_llegada_se_puede_rehacer()
        {
            var p = Nueva(1); var t = p.Trazado; var c = new Conductor(); var via = Via(p, "via_llegada").Piezas.Single(); var q = via.Curva; int numero = p.Esperan[0].Numero;
            Assert.That(t.Renombrar(p.TunelDeLlegada.Piezas[0], "Otro").Error, Is.Not.Null, "el nombre del túnel es fijo");
            var sin = t.Levantar(new[] { via }); Assert.That(sin.Error, Is.Null); Assert.That(p.Construir(sin.Resultado), Is.Null); Assert.That(p.DarEntrada(numero), Does.Contain("no está unido")); Assert.That(p.Esperan[0].Numero, Is.EqualTo(numero), "sigue esperando");
            var otra = p.Trazado.Unir(q.X, q.Fila, q.HastaX, q.HastaFila, true); Assert.That(otra.Error, Is.Null); Assert.That(p.Construir(otra.Resultado), Is.Null); Assert.That(p.DarEntrada(numero), Is.Null); var loco = p.Patio.Conducida;
            Pasar(p, c, 600, () => !p.Patio.Viajes.Any()); Assert.That(p.Patio.CorteDe(loco).Ocupacion().Single().tramo, Is.Not.EqualTo(p.TunelDeLlegada), c.Aviso);
        }

        // ---- la vía larga

        /// <summary>En todos los mapas y con cualquier pareja de esquinas cabe un tren de 750 m sin pisar ninguna aguja, y las locomotoras pueden pasar de una punta a la otra.</summary>
        [Test]
        public void En_la_via_larga_cabe_entero_un_tren_de_750_metros([Values("pequeno", "mediano", "grande")] string tamano, [Values("patio_1", "patio_2", "patio_linea")] string playa)
        {
            var esquinas = new HashSet<string>(); var maq = Cat.Locomotoras["renfe_333"]; var ficha = Cat.Vagones.Values.Where(v => v.Mercancias.Contains("carbon") && !v.SoloAPeticion).OrderByDescending(v => v.LongitudM).First();
            for (ulong s = 1; s <= 14; s++)
            {
                var pat = Trazado.DesdeJson(System.IO.File.ReadAllText(System.IO.Path.Combine(Datos.Carpeta, "patios", playa + ".json")), Cat.Construcciones); var (m, t) = Mundo.Inventar(Cat, pat, new[] { "monte", "mina" }, tamano, s, 40, true).Unidos();
                string donde = t.Donde(t.Llegada) + " / " + t.Donde(t.Salida); if (!esquinas.Add(donde)) continue; var p = Partida.Nueva(Cat, t, s, mundo: m); var via = Via(p, "larga"); Assert.That(via.Electrificado); Assert.That(p.Patio.Red.Definicion.Tramos.Any(x => x.Nombre == "Vía 7"), Is.False);
                var tren = new List<Vehiculo>(); while (tren.Sum(v => v.LongitudM) + ficha.LongitudM <= 750) tren.Add(Vehiculo.Nuevo("c" + tren.Count, ficha, "carbon", null, 40, new string[0])); double largo = tren.Sum(v => v.LongitudM); Assert.That(largo, Is.GreaterThan(730));
                p.Patio.Colocar(tren, "larga", (via.LongitudM - largo) / 2); foreach (var n in p.Patio.Red.Definicion.Nodos.Where(n => n.Tipo == TipoNodo.Desvio)) foreach (bool d in new[] { true, false }) Assert.That(p.Patio.PonerAguja(n.Id, d), Is.True, $"{donde}: {n.Id}");
                p.Patio.Quitar(p.Patio.CorteDe(p.Maniobras)); var c = new Conductor(); var l = Vehiculo.Nueva("L", maq, false); p.Patio.Colocar(new[] { l }, "v1", 100); int lados = 0; foreach (string otra in new[] { "mango", "mango2" })
                {
                    Assert.That(c.Enviar(p, l, otra, AlLlegar.Parar), Is.Null, donde); Pasar(p, c, 300, () => !p.Patio.Viajes.Any()); Assert.That(c.Enviar(p, l, "larga", AlLlegar.Enganchar), Is.Null, $"{donde}, desde {otra}"); Pasar(p, c, 600, () => !p.Patio.Viajes.Any());
                    var v = p.Patio.CorteDe(l).Vehiculos; Assert.That(v.Count, Is.EqualTo(tren.Count + 1), c.Aviso); lados += v[1] == tren[0] || v[v.Count - 2] == tren[0] ? 1 : 2; Assert.That(p.Patio.Desenganchar(v[0] == l ? v[0] : v[v.Count - 2], v[0] == l ? v[1] : v[v.Count - 1]), Is.True);
                }
                Assert.That(lados, Is.EqualTo(3), $"{donde}: por los dos lados");
            }
            Assert.That(esquinas.Count, Is.GreaterThan(5));
        }

        // ---- los trenes

        /// <summary>Nadie lo ve aparecer: está ya dentro del túnel. Sale solo y se para antes del primer desvío, entero en la vía de llegada.</summary>
        [Test]
        public void El_tren_que_espera_llega_solo_por_su_tunel([Values("pequeno", "mediano", "grande")] string tamano)
        {
            for (ulong s = 1; s <= 6; s++)
            {
                var p = Nueva(s, tamano, 1 + (int)(s % 2), 50); var c = new Conductor(); var tren = p.Esperan[0]; int hay = p.Patio.Vehiculos.Count(); var maniobras = p.Maniobras; Assert.That(p.DarEntrada(tren.Numero), Is.Null); var loco = tren.Vehiculos[0];
                Assert.That(p.Patio.Conducida, Is.EqualTo(loco)); Assert.That(p.Patio.Vehiculos.Count(), Is.EqualTo(hay + tren.Vehiculos.Count)); var tunel = p.Trazado.Tuneles(p.TunelDeLlegada).Single();
                var o = p.Patio.CorteDe(loco).Ocupacion().Single(); Assert.That(o.tramo, Is.EqualTo(p.TunelDeLlegada)); Assert.That(o.desde, Is.GreaterThan(tunel.desde)); Assert.That(o.hasta, Is.LessThan(tunel.hasta), "está escondido");
                Assert.That(p.DarEntrada(p.Esperan[0].Numero), Is.Not.Null, "de uno en uno");
                var e = Pasar(p, c, 600, () => !p.Patio.Viajes.Any()); Assert.That(p.Patio.Viajes, Is.Empty, "ha llegado"); Assert.That(c.AvisoMal, Is.False, c.Aviso); Assert.That(e.Any(x => x.Tipo == TipoEvento.EngancheBrusco || x.Tipo == TipoEvento.ChoqueTopera), Is.False);
                Assert.That(p.Patio.CorteDe(loco).Ocupacion().Single().tramo.Id, Is.EqualTo("via_llegada")); Assert.That(p.Patio.CorteDe(loco).Vehiculos.Count, Is.EqualTo(tren.Vehiculos.Count)); Assert.That(p.Maniobras, Is.EqualTo(maniobras));
                Assert.That(p.DarEntrada(p.Esperan[0].Numero), Does.Contain("ocupada"));
            }
        }

        [Test]
        public void El_jugador_puede_seguir_con_lo_suyo_mientras_llega_uno()
        {
            var p = Nueva(2); var c = new Conductor(); Assert.That(p.DarEntrada(p.Esperan[0].Numero), Is.Null); var loco = p.Patio.Conducida; Pasar(p, c, 3); Assert.That(p.Patio.Conducir(p.Maniobras), Is.True);
            Pasar(p, c, 600, () => !p.Patio.Viajes.Any()); Assert.That(p.Patio.CorteDe(loco).Ocupacion().Single().tramo.Id, Is.EqualTo("via_llegada")); Assert.That(p.Patio.Conducida, Is.EqualTo(p.Maniobras));
        }

        // Una partida con el primer tren ya en la playa y su locomotora, suelta, en la vía de salida.
        static (Partida p, Vehiculo loco, Conductor c) A_punto_de_irse(ulong s)
        {
            var p = Nueva(s); var c = new Conductor { VelocidadKmh = 60 }; var mia = p.Maniobras; p.Patio.Quitar(p.Patio.CorteDe(mia)); p.Patio.Colocar(new[] { mia }, "apartadero", 3);
            Assert.That(p.DarEntrada(p.Esperan[0].Numero), Is.Null); var loco = p.Patio.Conducida; Pasar(p, c, 600, () => !p.Patio.Viajes.Any()); var v = p.Patio.CorteDe(loco).Vehiculos.ToList(); if (v[0] != loco) v.Reverse(); if (v.Count > 1) Assert.That(p.Patio.Desenganchar(v[0], v[1]), Is.True);
            Assert.That(c.Enviar(p, loco, "via_salida", AlLlegar.Parar), Is.Null); Pasar(p, c, 600, () => !p.Patio.Viajes.Any()); Assert.That(p.Patio.CorteDe(loco).Ocupacion().Single().tramo.Id, Is.EqualTo("via_salida"), c.Aviso); Assert.That(p.Patio.Conducir(loco), Is.True); return (p, loco, c);
        }

        /// <summary>Al darle la salida se va solo, ya no se le puede mandar nada, y desaparece cuando no se le ve.</summary>
        [Test]
        public void El_que_se_va_desaparece_dentro_del_suyo()
        {
            for (ulong s = 1; s <= 6; s++)
            {
                var (p, loco, c) = A_punto_de_irse(s); Assert.That(p.DarSalida(), Is.Empty); Assert.That(p.Patio.Vehiculos, Does.Contain(loco)); Assert.That(p.Patio.Conducida, Is.EqualTo(p.Maniobras), "el jugador se queda con la de maniobras");
                Assert.That(p.Patio.Conducir(loco), Is.False); Assert.That(c.Enviar(p, loco, "v1", AlLlegar.Parar), Does.Contain("ya se va")); c.Cancelar(loco); Assert.That(p.Patio.Viajes.Count(), Is.EqualTo(1));
                double visto = 0; var tunel = p.Trazado.Tuneles(p.Linea).Single(); var e = Pasar(p, c, 300, () => { if (!p.Patio.Vehiculos.Contains(loco)) return true; foreach (var o in p.Patio.CorteDe(loco).Ocupacion()) visto = o.tramo != p.Linea ? 1 : Math.Max(0, Math.Max(tunel.desde - o.desde, o.hasta - tunel.hasta)); return false; });
                Assert.That(p.Patio.Vehiculos, Does.Not.Contain(loco)); Assert.That(visto, Is.EqualTo(0), "cuando se quita ya no se ve"); Assert.That(e.Count(x => x.Tipo == TipoEvento.TrenFuera), Is.EqualTo(1)); Assert.That(p.Patio.Viajes, Is.Empty);
            }
        }

        /// <summary>Salgan por donde salgan los túneles, se reciben los trenes, se forman los pedidos y se van.</summary>
        [Test]
        public void Se_forman_pedidos_con_los_tuneles_en_cualquier_esquina([Values(0, 1, 2, 3)] int parte)
        {
            var hechas = new HashSet<string>();
            for (ulong s = 1 + (ulong)parte * 10; s <= 10 + (ulong)parte * 10; s++)
            {
                var p = Nueva(s); var quien = new Maniobrista(p); string donde = p.Trazado.Donde(p.Trazado.Llegada) + " / " + p.Trazado.Donde(p.Trazado.Salida); hechas.Add(donde);
                for (int i = 0; i < 6; i++) { try { quien.Formar(); } catch (Exception e) { throw new Exception($"semilla {s}, {donde}, pedido {i + 1}", e); } Assert.That(p.PedidosCumplidos, Is.EqualTo(i + 1)); }
            }
            TestContext.WriteLine(string.Join("\n", hechas)); Assert.That(hechas.Count, Is.GreaterThanOrEqualTo(4));
        }

        [Test]
        public void A_los_tuneles_no_se_manda_nada()
        {
            var p = Nueva(3); var c = new Conductor(); Assert.That(c.Enviar(p, p.Maniobras, "tunel_salida", AlLlegar.Parar), Does.Contain("da la salida")); Assert.That(c.Enviar(p, p.Maniobras, "tunel_llegada", AlLlegar.Parar), Does.Contain("solo se llega"));
            Assert.That(p.EsTunel(Via(p, "tunel_salida")) && p.EsTunel(Via(p, "tunel_llegada"))); Assert.That(p.EsTunel(Via(p, "via_salida")), Is.False);
        }

        [Test]
        public void Se_guarda_a_medio_llegar_y_a_medio_irse()
        {
            var p = Nueva(4); var c = new Conductor(); Assert.That(p.DarEntrada(p.Esperan[0].Numero), Is.Null); string loco = p.Patio.Conducida.Id; Pasar(p, c, 10);
            var q = Partida.Cargar(Cat, p.Guardar()); Assert.That(q.Guardar(), Is.EqualTo(p.Guardar())); Pasar(q, new Conductor(), 600, () => !q.Patio.Viajes.Any()); Assert.That(q.Patio.CorteDe(q.Patio.Vehiculos.Single(v => v.Id == loco)).Ocupacion().Single().tramo.Id, Is.EqualTo("via_llegada"));
            var (r, _, d) = A_punto_de_irse(4); Assert.That(r.DarSalida(), Is.Empty); Pasar(r, d, 1); var u = Partida.Cargar(Cat, r.Guardar()); Assert.That(u.Guardar(), Is.EqualTo(r.Guardar())); Assert.That(u.Patio.Viajes.Single().SeVa); int hay = u.Patio.Vehiculos.Count();
            Pasar(u, new Conductor(), 300, () => !u.Patio.Viajes.Any()); Assert.That(u.Patio.Vehiculos.Count(), Is.EqualTo(hay - 1));
        }

        /// <summary>Lo de antes de que hubiera túneles sigue igual: una sola línea, en la que los trenes aparecen.</summary>
        [Test]
        public void Las_partidas_de_antes_siguen_con_su_linea()
        {
            var p = Partida.Nueva(Cat, Datos.Trazado(1), 5); Assert.That(p.Guardar(), Does.Not.Contain("llegada")); var q = Partida.Cargar(Cat, p.Guardar()); Assert.That(q.TunelDeLlegada, Is.Null); Assert.That(q.EsTunel(q.Linea), Is.False);
            Assert.That(q.DarEntrada(q.Esperan[0].Numero), Is.Null); Assert.That(q.Patio.Viajes, Is.Empty); Assert.That(q.Patio.CorteDe(q.Patio.Conducida).Ocupacion().First().tramo.Id, Is.EqualTo("linea"));
        }
    }
}
