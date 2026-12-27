using System;
using System.Collections.Generic;
using System.Linq;
using Newtonsoft.Json.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>El modo de maniobras de principio a fin: unir los túneles, dar entrada a los trenes con su destino, cargar, formar el pedido y mandarlo fuera, a mano o solo.</summary>
    public class PruebasManiobras
    {
        static readonly Catalogo Cat = Datos.Catalogo;
        static (Mundo m, Trazado t) Mapa(ulong s, string tamano = "pequeno", string playa = "patio_1", int escarpado = 40, params string[] zonas) =>
            Mundo.Inventar(Cat, Trazado.DesdeJson(System.IO.File.ReadAllText(System.IO.Path.Combine(Datos.Carpeta, "patios", playa + ".json")), Cat.Construcciones), zonas.Length > 0 ? zonas : new[] { "monte", "pueblo" }, tamano, s, escarpado, true);
        static Partida Nueva(ulong s, params string[] zonas) { var (m, t) = Mapa(s, "pequeno", "patio_1", 40, zonas).Unidos(); return Partida.Nueva(Cat, t, s, mundo: m); }
        static Trazado Bien(Trazado.Cambio c) { Assert.That(c.Error, Is.Null); return c.Resultado; }
        static List<Evento> Pasar(Partida p, Conductor c, Func<bool> hasta, double maximo = 1500)
        {
            var r = new List<Evento>(); for (double s = 0; !hasta(); s += 0.05) { Assert.That(s, Is.LessThan(maximo), "no acaba: " + c.Aviso + " // " + string.Join(" | ", p.Patio.Cortes) + " // " + string.Join(" | ", p.Patio.Viajes.Select(v => v.Espera))); c.Mandar(p); r.AddRange(p.Avanzar(0.05)); }
            return r;
        }
        static double Marcha(Partida p, Vehiculo loco) => p.Patio.Marchas.FirstOrDefault(m => m.Locomotora == loco)?.VelocidadMs ?? 0;
        static Corte Tren(Partida p, Vehiculo loco) => p.Patio.CorteDe(loco);
        static string Donde(Partida p, Vehiculo v) => Tren(p, v).Ocupacion().Single().tramo.Id;

        // La de maniobras empieza en el mango, y ahí puede estorbar: el jugador la aparta.
        static void Aparta(Partida p) { var c = new Conductor(); Assert.That(c.Enviar(p, p.Maniobras, "v4", AlLlegar.Parar), Is.Null); Pasar(p, c, () => !p.Patio.Viajes.Any()); Assert.That(Donde(p, p.Maniobras), Is.EqualTo("v4")); }

        // Un tren ya formado con lo que se pide, en la vía 1, con la locomotora del lado de la salida, o del otro.
        static (Vehiculo loco, List<Vehiculo> tren) Formado(Partida p, int faltan = 0, bool alReves = false)
        {
            var loco = Vehiculo.Nueva("L", Cat.Locomotoras["renfe_333"], false); int n = 0; var vagones = new List<Vehiculo>();
            foreach (var l in p.Pedido.Lineas) for (int i = 0; i < l.Cantidad; i++) { var f = Cat.Vagones.Values.First(v => !v.SoloAPeticion && v.Mercancias.Contains(l.Mercancia) && Cargador.Elegir(v, l.Mercancia, l.Subtipo, Cat, new Azar(1)) != null); var v = Vehiculo.Nuevo("p" + ++n, f, null, null, 0, new string[0]); v.Llenar(l.Mercancia, l.Subtipo); vagones.Add(v); }
            vagones.RemoveRange(0, faltan); var tren = vagones.Prepend(loco).ToList(); if (p.Trazado.Salida.X > p.Trazado.Salida.ProtegidaDesdeX != alReves) tren.Reverse(); p.Patio.Colocar(tren, "v1", 60); return (loco, tren);
        }

        // ---- los túneles

        /// <summary>En cualquier mapa, los dos empiezan sin unir, y el jugador puede hacer los dos con una curva cada uno.</summary>
        [Test]
        public void Los_tuneles_empiezan_sin_unir_y_se_pueden_unir([Values("pequeno", "mediano", "grande")] string tamano, [Values("patio_1", "patio_2", "patio_linea")] string playa, [Values(0, 100)] int escarpado)
        {
            for (ulong s = 1; s <= 10; s++)
            {
                var (m, t) = Mapa(s, tamano, playa, escarpado); string que = $"{tamano} {playa} {escarpado} {s}"; Assert.That(t.Error(), Is.Null, que); Assert.That(t.LlegadaUnida || t.SalidaUnida, Is.False, que);
                var d = t.Compilar(); Assert.That(d.Tramos.Any(x => x.Id == "via_llegada" || x.Id == "via_salida"), Is.False, que); foreach (string id in new[] { "tunel_llegada", "tunel_salida", "mango", "mango2", "larga" }) Assert.That(d.Tramos.Any(x => x.Id == id), $"{que}: {id}");
                // Lo más fácil: arrastrar desde cada boca hasta la punta del mango que tiene enfrente, los dos seguidos.
                var facil = t; int fila = d.Tramos.Single(x => x.Id == "mango2").Piezas[0].Fila; var mangos = d.Tramos.Where(x => x.Id == "mango" || x.Id == "mango2" || x.Id == "vuelta" || x.Id.StartsWith("fondo")).SelectMany(x => x.Piezas).ToList();
                foreach (var b in new[] { t.Llegada, t.Salida }) { var c = facil.Unir(b.ProtegidaDesdeX, b.Fila, b.X > b.ProtegidaDesdeX ? mangos.Max(q => q.FinX) : mangos.Min(q => q.X), fila, true); Assert.That(c.Error, Is.Null, $"{que}: {t.Donde(b)}"); facil = c.Resultado; }
                Assert.That(facil.LlegadaUnida && facil.SalidaUnida, que);
                var u = t.Unido(); Assert.That(u.LlegadaUnida && u.SalidaUnida, que); Assert.That(u.Curvas.Count(), Is.EqualTo(t.Curvas.Count() + 2), que);
                foreach (string id in new[] { "via_llegada", "via_salida" }) { var via = u.Compilar().Tramos.Single(x => x.Id == id); Assert.That(via.Electrificado, que); Assert.That(via.Nombre, Is.EqualTo(id == "via_llegada" ? "Vía de llegada" : "Vía de salida")); }
                Assert.That(Trazado.DesdeJson(t.AJson(), Cat.Construcciones).LlegadaUnida, Is.False, "se guarda sin unir");
            }
        }

        [Test]
        public void Sin_unirlos_no_entra_ni_sale_nadie_y_dice_que_hacer()
        {
            var (m, t) = Mapa(3); var p = Partida.Nueva(Cat, t, 3, mundo: m); int esperan = p.Esperan.Count; Assert.That(p.DarEntrada(p.Esperan[0].Numero), Does.Contain("túnel de llegada no está unido")); Assert.That(p.Esperan.Count, Is.EqualTo(esperan));
            var (loco, _) = Formado(p); Assert.That(p.Patio.Conducir(loco)); Assert.That(p.DarSalida().Single(), Does.Contain("túnel de salida no está unido")); Assert.That(p.RevisionesFallidas, Is.Zero, "no es culpa del tren");
            Assert.That(p.Construir(p.Trazado.Unido()), Is.Null, "se une con la partida empezada y trenes en las vías"); Assert.That(p.DarSalida(), Is.Empty); Assert.That(p.PedidosCumplidos, Is.EqualTo(1)); Assert.That(p.DarEntrada(p.Esperan[0].Numero), Is.Null);
        }

        /// <summary>Si la vía de llegada no lleva catenaria, los trenes eléctricos no entran, y lo dice. Los demás, sí.</summary>
        [Test]
        public void Sin_catenaria_solo_entran_los_que_no_son_electricos()
        {
            var (m, t) = Mapa(5).Unidos(); var via = t.Compilar().Tramos.Single(x => x.Id == "via_llegada"); t = Bien(t.Electrificar(via.Piezas, false)); var p = Partida.Nueva(Cat, t, 5, mundo: m); int bien = 0, mal = 0;
            for (int i = 0; i < 40 && (bien == 0 || mal == 0); i++)
            {
                p.PedirTren(); var e = p.Esperan[0]; string no = p.DarEntrada(e.Numero); if (e.Vehiculos[0].Locomotora.EsElectrica) { mal++; Assert.That(no, Does.Contain("no tiene catenaria")); p = Partida.Nueva(Cat, t, (ulong)(100 + i), mundo: m); continue; }
                Assert.That(no, Is.Null); bien++; p = Partida.Nueva(Cat, t, (ulong)(100 + i), mundo: m);
            }
            Assert.That(bien > 0 && mal > 0, $"{bien} {mal}");
        }

        /// <summary>Si el jugador tiende recto desde la boca, eso también es la vía de llegada, y el túnel no crece.</summary>
        [Test]
        public void Tendiendo_recto_desde_la_boca_el_tunel_sigue_siendo_una_via_aparte()
        {
            for (ulong s = 1; s <= 8; s++)
            {
                var (_, t) = Mapa(s); double antes = t.Compilar().Tramos.Single(x => x.Id == "tunel_llegada").LongitudM; var b = t.Llegada; int hacia = b.X > b.ProtegidaDesdeX ? -1 : 1; var c = t.Tender(b.ProtegidaDesdeX, b.Fila, b.ProtegidaDesdeX + hacia * 12, b.Fila, true); if (c.Error != null) continue;
                var d = c.Resultado.Compilar(); Assert.That(c.Resultado.LlegadaUnida); Assert.That(d.Tramos.Single(x => x.Id == "tunel_llegada").LongitudM, Is.EqualTo(antes)); Assert.That(d.Tramos.Single(x => x.Id == "via_llegada").LongitudM, Is.EqualTo(12 * Trazado.CeldaM).Within(0.1)); return;
            }
            Assert.Fail("en ninguna se puede");
        }

        // ---- dar entrada con destino

        [Test]
        public void Un_tren_que_espera_va_derecho_a_la_via_que_se_diga()
        {
            for (ulong s = 1; s <= 4; s++)
            {
                var p = Nueva(s); var c = new Conductor { VelocidadKmh = 60 }; var e = p.Esperan.First(x => x.Vehiculos.Count > 1); var loco = e.Vehiculos[0]; Assert.That(c.DarEntrada(p, e.Numero, "v2"), Is.Null); Assert.That(p.Esperan, Does.Not.Contain(e));
                bool parado = false; Pasar(p, c, () => { if (p.Patio.Viajes.Any() && Tren(p, loco).Ocupacion().All(o => o.tramo.Id == "via_llegada") && Marcha(p, loco) == 0) parado = true; return !p.Patio.Viajes.Any(); });
                Assert.That(parado, Is.False, "no se para en la vía de llegada"); Assert.That(Donde(p, loco), Is.EqualTo("v2"), c.Aviso); Assert.That(Tren(p, loco).Vehiculos.Count, Is.EqualTo(e.Vehiculos.Count));
            }
        }

        [Test]
        public void Al_llegar_puede_soltar_los_vagones()
        {
            var p = Nueva(2); Aparta(p); var c = new Conductor { VelocidadKmh = 60 }; var e = p.Esperan.First(x => x.Vehiculos.Count > 1); Assert.That(c.DarEntrada(p, e.Numero, "v3", AlLlegar.Soltar), Is.Null); Pasar(p, c, () => !p.Patio.Viajes.Any());
            Assert.That(Tren(p, e.Vehiculos[0]).Vehiculos.Count, Is.EqualTo(1), c.Aviso); Assert.That(Donde(p, e.Vehiculos[1]), Is.EqualTo("v3"));
        }

        /// <summary>Si no puede ir a esa vía, sigue esperando fuera como si no se hubiera tocado nada.</summary>
        [Test]
        public void Si_no_puede_sigue_esperando_fuera()
        {
            var p = Nueva(1); var c = new Conductor(); var mia = p.Patio.Conducida; string antes = p.Guardar(); var e = p.Esperan[0];
            Assert.That(c.DarEntrada(p, e.Numero, "no_hay"), Does.Contain("no existe")); Assert.That(p.Guardar(), Is.EqualTo(antes)); Assert.That(c.DarEntrada(p, e.Numero, "tunel_salida"), Does.Contain("da la salida")); Assert.That(p.Guardar(), Is.EqualTo(antes)); Assert.That(p.Patio.Conducida, Is.EqualTo(mia));
            Assert.That(c.DarEntrada(p, e.Numero, "v1", AlLlegar.Cargar), Does.Contain("no hay ningún cargadero")); Assert.That(p.Guardar(), Is.EqualTo(antes)); Assert.That(c.DarEntrada(p, 9999, "v1"), Does.Contain("ya no espera"));
        }

        // ---- la salida

        /// <summary>Desde la vía en la que se ha formado, sin tocar una aguja: va solo, y entra en el túnel con la locomotora delante. Si la lleva en la otra punta y las vías no dan para darle la vuelta, lo dice.</summary>
        [Test]
        public void La_salida_automatica_lo_lleva_desde_cualquier_via([Values(false, true)] bool alReves)
        {
            for (ulong s = 1; s <= 6; s++)
            {
                var p = Nueva(s, "monte", "mina"); Aparta(p); var c = new Conductor(); var (loco, tren) = Formado(p, 0, alReves); p.Patio.PonerAguja("d1", true); Assert.That(p.Patio.Conducir(loco)); var faltas = p.DarSalida(); if (alReves && faltas.Count > 0) { Assert.That(faltas.Single(), Does.Contain("tiene que ir delante")); Assert.That(p.Patio.Viajes, Is.Empty); continue; } Assert.That(faltas, Is.Empty, $"{s}"); Assert.That(p.PedidosCumplidos, Is.EqualTo(1)); Assert.That(p.Patio.Conducida, Is.EqualTo(p.Maniobras));
                bool delante = false; Pasar(p, c, () => { if (!p.Patio.Vehiculos.Contains(loco)) return true; var o = Tren(p, loco).Ocupacion().ToList(); if (!delante && o.Any(x => x.tramo == p.Linea)) { var enTunel = Tren(p, loco); delante = enTunel.Camino.Single(q => q.Tramo == p.Linea).Directo == (p.Trazado.Salida.X > p.Trazado.Salida.ProtegidaDesdeX) ? enTunel.Vehiculos.Last() == loco : enTunel.Vehiculos[0] == loco; Assert.That(delante, $"{s}: entra de espaldas"); } return false; });
                Assert.That(delante); Assert.That(tren.Any(p.Patio.Vehiculos.Contains), Is.False);
            }
        }

        /// <summary>El jugador lo lleva hasta el túnel: al entrar se revisa sin pararlo, y cuenta igual.</summary>
        [Test]
        public void La_salida_a_mano_cuenta_al_entrar_en_el_tunel()
        {
            for (ulong s = 1; s <= 6; s++)
            {
                var p = Nueva(s, "monte", "mina"); var c = new Conductor { VelocidadKmh = 40 }; var (loco, tren) = Formado(p); HastaLaViaDeSalida(p, c, loco); Assert.That(p.PedidosCumplidos, Is.Zero);
                Assert.That(p.Patio.Conducir(loco)); c.Hacia = p.Trazado.Salida.X > p.Trazado.Salida.ProtegidaDesdeX ? 1 : -1; Pasar(p, c, () => p.PedidosCumplidos == 1 || c.Faltas != null, 300); Assert.That(c.Faltas, Is.Null, string.Join(" / ", c.Faltas ?? new List<string>())); Assert.That(Marcha(p, loco), Is.GreaterThan(3), "no se para");
                Assert.That(p.Patio.Conducida, Is.EqualTo(p.Maniobras)); Assert.That(p.Estrellas, Is.EqualTo(3)); Pasar(p, c, () => !p.Patio.Vehiculos.Contains(loco), 300);
            }
        }

        [Test]
        public void A_mano_y_con_faltas_se_para_en_la_boca_y_se_puede_volver()
        {
            var p = Nueva(1, "monte", "mina"); var c = new Conductor { VelocidadKmh = 30 }; var (loco, _) = Formado(p, 1); HastaLaViaDeSalida(p, c, loco); Assert.That(p.Patio.Conducir(loco)); int hacia = p.Trazado.Salida.X > p.Trazado.Salida.ProtegidaDesdeX ? 1 : -1;
            c.Hacia = hacia; Pasar(p, c, () => c.Faltas != null, 300); Assert.That(c.Faltas, Is.Not.Empty); Assert.That(p.RevisionesFallidas, Is.EqualTo(1)); Assert.That(p.PedidosCumplidos, Is.Zero); Assert.That(c.Hacia, Is.Zero); Pasar(p, c, () => p.Patio.VelocidadMs == 0, 60);
            c.Faltas = null; c.Hacia = -hacia; Pasar(p, c, () => Tren(p, loco).Ocupacion().All(o => o.tramo != p.Linea), 200); Assert.That(c.Faltas, Is.Null, "al volver no se revisa"); Assert.That(p.Patio.Vehiculos, Does.Contain(loco));
        }

        /// <summary>La de maniobras puede entrar en el túnel y volver: no se va ni la revisan.</summary>
        [Test]
        public void La_de_maniobras_entra_y_vuelve()
        {
            var p = Nueva(1); var c = new Conductor { VelocidadKmh = 40 }; HastaLaViaDeSalida(p, c, p.Maniobras); c.Hacia = p.Trazado.Salida.X > p.Trazado.Salida.ProtegidaDesdeX ? 1 : -1; Pasar(p, c, () => Tren(p, p.Maniobras).Ocupacion().Any(o => o.tramo == p.Linea), 300); Pasar(p, c, () => p.Patio.VelocidadMs == 0, 300);
            Assert.That(c.Faltas, Is.Null); Assert.That(p.RevisionesFallidas, Is.Zero); Assert.That(p.Patio.Vehiculos, Does.Contain(p.Maniobras));
        }

        static void HastaLaViaDeSalida(Partida p, Conductor c, Vehiculo loco)
        {
            if (loco != p.Maniobras) { Assert.That(p.Patio.Conducir(p.Maniobras)); if (c.Enviar(p, p.Maniobras, "v3", AlLlegar.Parar) == null) Pasar(p, c, () => !p.Patio.Viajes.Any()); }
            Assert.That(c.Enviar(p, loco, "via_salida", AlLlegar.Parar), Is.Null); Pasar(p, c, () => !p.Patio.Viajes.Any()); Assert.That(Tren(p, loco).Ocupacion().Any(o => o.tramo.Id == "via_salida"), c.Aviso); c.Aviso = null;
        }

        // ---- los vagones que hay que cargar

        /// <summary>Desde el primer pedido, lo que da alguna zona llega vacío, y lo demás, cargado. El pedido cuenta con que se va a cargar.</summary>
        [Test]
        public void Lo_que_dan_las_zonas_llega_vacio_y_se_pide()
        {
            int piden = 0; for (ulong s = 1; s <= 30; s++)
            {
                var p = Nueva(s, "monte", "mina"); var dan = p.Mundo.Zonas.SelectMany(z => Cat.Mundo.Zona(z.Tipo).Mercancias).ToHashSet(); var vagones = p.Esperan.SelectMany(e => e.Vehiculos).Where(v => !v.EsLocomotora).ToList();
                Assert.That(vagones.Any(v => v.Vacio), $"{s}"); Assert.That(vagones.Where(v => !v.Vacio).Any(v => dan.Contains(v.Mercancia)), Is.False); foreach (var v in vagones.Where(v => v.Vacio)) { Assert.That(v.Vagon.Mercancias.Any(dan.Contains)); Assert.That(p.SePodraCargar(v.Vagon), Is.Not.Empty); Assert.That(p.SePuedeCargar(v.Vagon), Is.Empty, "todavía no ha puesto ningún cargadero"); }
                foreach (var l in p.Pedido.Lineas) { if (dan.Contains(l.Mercancia)) piden++; Assert.That(vagones.Count(v => l.Vale(v) || v.Vacio && p.SePodraCargar(v.Vagon).Contains((l.Mercancia, l.Subtipo))), Is.GreaterThanOrEqualTo(l.Cantidad), $"{s}: {p.Pedido.Texto(Cat)}"); }
            }
            Assert.That(piden, Is.GreaterThan(20));
        }

        // ---- los viajeros

        /// <summary>El primer pedido de viajeros es una unidad. Llega, va derecha al pueblo, sube la gente y se va ella sola, y eso cumple el pedido.</summary>
        [Test]
        public void Una_unidad_va_al_pueblo_y_luego_se_va()
        {
            var p = ConEstacion(out var estacion); p = EnElPedido(p, 3); estacion = p.Estaciones.Single(); Assert.That(p.Pedido.Unidad, Is.Not.Null); Assert.That(p.Pedido.DeViajeros); var e = p.Esperan.Single(x => x.Vehiculos[0].FichaId == p.Pedido.Unidad); var ella = e.Vehiculos[0];
            var c = new Conductor { VelocidadKmh = 80 }; Assert.That(c.DarEntrada(p, e.Numero, estacion, false, true), Is.Null); string guardada = null; Pasar(p, c, () => { if (guardada == null && p.Faenas.Any(f => f.Gente)) guardada = p.Guardar(); return p.PedidosCumplidos == 3; }); Assert.That(ella.Viajeros, Is.Positive); Assert.That(p.Pueblos.Single().Viajeros, Is.EqualTo(ella.Viajeros));
            Assert.That(c.Aviso, Does.Contain("se va por el túnel")); Assert.That(c.AvisoMal, Is.False); Pasar(p, c, () => !p.Patio.Vehiculos.Contains(ella));
            // Guardada mientras sube la gente, sigue igual.
            var q = Partida.Cargar(Cat, guardada); Assert.That(q.Guardar(), Is.EqualTo(guardada)); Assert.That(q.Pedido.Unidad, Is.EqualTo(ella.FichaId)); Pasar(q, new Conductor(), () => q.PedidosCumplidos == 3);
        }

        [Test]
        public void La_unidad_vacia_no_cumple_y_si_se_va_llega_otra()
        {
            var p = EnElPedido(ConEstacion(out _), 3); string pide = p.Pedido.Unidad; var e = p.Esperan.Single(x => x.Vehiculos[0].FichaId == pide); var c = new Conductor(); Assert.That(p.DarEntrada(e.Numero), Is.Null); Pasar(p, c, () => !p.Patio.Viajes.Any());
            Assert.That(p.DarSalida().Single(), Does.Contain("Faltan los viajeros")); Assert.That(p.PedidosCumplidos, Is.EqualTo(2)); Assert.That(p.DarSalida(true), Is.Empty); Assert.That(p.PedidosCumplidos, Is.EqualTo(2)); Pasar(p, c, () => !p.Patio.Vehiculos.Contains(e.Vehiculos[0]));
            Assert.That(p.Pedido.Unidad, Is.EqualTo(pide)); Assert.That(p.Esperan.Concat(new TrenEntrante[0]).Any(x => x.Vehiculos[0].FichaId == pide), "viene otra");
        }

        /// <summary>El siguiente pedido de viajeros es de coches, y también tienen que llevar gente. En ninguno se mezclan coches con vagones.</summary>
        [Test]
        public void El_otro_es_de_coches_y_nunca_se_mezclan()
        {
            var p = EnElPedido(ConEstacion(out _), 6); Assert.That(p.Pedido.Unidad, Is.Null); Assert.That(p.Pedido.DeViajeros); Assert.That(p.Pedido.Lineas.All(l => l.Coche != null && l.Mercancia == null)); Assert.That(p.Pedido.ConViajeros);
            var loco = Vehiculo.Nueva("L", Cat.Locomotoras["renfe_333"], false); var coches = p.Pedido.Lineas.SelectMany(l => Enumerable.Range(0, l.Cantidad).Select(i => Vehiculo.SinCarga($"{l.Coche}{i}", Cat.Coches.Values.First(f => l.Vale(Vehiculo.SinCarga("x", f)))))).ToList(); var tren = coches.Prepend(loco).ToList(); 
            Assert.That(p.Pedido.Revisar(tren, Cat).Single(), Does.Contain("Faltan los viajeros")); coches[0].SubeGente(); Assert.That(p.Pedido.Revisar(tren, Cat), Is.Empty); Assert.That(p.Pedido.Revisar(tren.Append(Datos.Vagon("carbon")).ToList(), Cat), Is.Not.Empty);
            for (ulong s = 1; s <= 20; s++) foreach (var e in Nueva(s).Esperan) Assert.That(e.Vehiculos.Skip(1).Select(v => v.EsCoche).Distinct().Count(), Is.LessThanOrEqualTo(1));
        }

        // Un pueblo con su vía ya hecha desde la playa: una que pasa por la estación y una curva que la une a la vía 1.
        static Partida ConEstacion(out Estacion estacion)
        {
            for (ulong s = 1; s < 60; s++)
            {
                var (m, t) = Mapa(s, "pequeno", "patio_1", 0).Unidos(); var z = m.Zonas.First(x => x.Tipo == "pueblo"); int fila = z.Girada ? z.HastaFila - 46 : z.Fila + 46; var c = t.Tender(Math.Max(t.Limites.XMin + 2, z.X - 14), fila, Math.Min(t.Limites.XMax - 2, z.HastaX + 14), fila, true); if (c.Error != null) continue;
                var via = c.Resultado.Compilar().Tramos.Single(x => x.Piezas.Any(q => q.Fila == fila && q.X == z.X + 20)); var mango = c.Resultado.Compilar().Tramos.Where(x => x.Id == "mango" || x.Id == "mango2").SelectMany(x => x.Piezas).ToList();
                foreach (int x in new[] { via.Piezas.Min(q => q.X), via.Piezas.Max(q => q.FinX) }) foreach (var q in mango)
                {
                    var u = c.Resultado.Unir(x, fila, q.X, q.Fila, true); if (u.Error != null) continue; var p = Partida.Nueva(Cat, u.Resultado, s, mundo: m); estacion = p.Estaciones.Single(); if (!estacion.Sirve) continue;
                    var prueba = new Conductor(); var ut = Vehiculo.Nueva("U", Cat.Unidades.Values.First(), false); p.Patio.Colocar(new[] { ut }, "via_llegada", 30); bool llega = prueba.Enviar(p, ut, estacion) == null; prueba.Cancelar(ut); if (!llega) continue;
                    p.Patio.Quitar(Tren(p, ut)); return p;
                }
            }
            Assert.Fail("en ningún mapa"); estacion = null; return null;
        }
        // La misma partida, con los pedidos anteriores ya hechos.
        static Partida EnElPedido(Partida p, int numero) { var j = JObject.Parse(p.Guardar()); j["pedidos_cumplidos"] = numero - 1; j["pedido"] = null; ((JArray)j["esperan"]).Clear(); p = Partida.Cargar(Cat, j.ToString()); p.Preparar(); return p; }
    }
}
