using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>
    /// Un jugador automático para las playas 1 y 2, que solo usa las órdenes del jugador. Si él puede, el pedido se puede cumplir.
    /// Recibe los trenes en la vía 2, guarda los vagones en la 3, la 4 y la 5, y forma el pedido en la 1.
    /// En la playa 2, los vagones vacíos los carga en la 6. En los mapas con túneles, espera a que lleguen los trenes y manda solas a sus locomotoras.
    /// </summary>
    sealed class Maniobrista
    {
        readonly Partida p; Patio t => p.Patio;
        static readonly string[] Origen = { "v2", "v3", "v4", "v5" }, Almacen = { "v3", "v4", "v5" };
        static readonly Dictionary<string, (string, bool)[]> Rutas = new Dictionary<string, (string, bool)[]>
        {
            ["v1"] = new[] { ("d1", false) }, ["v2"] = new[] { ("d1", true), ("d2", true) }, ["v3"] = new[] { ("d1", true), ("d2", false), ("d3", true) },
            ["v4"] = new[] { ("d1", true), ("d2", false), ("d3", false), ("d4", true) }, ["v5"] = new[] { ("d1", true), ("d2", false), ("d3", false), ("d4", false) },
            ["v6"] = new[] { ("d1", true), ("d2", false), ("d3", false), ("d4", false), ("d7", false) },
        };
        public int Viajes, Recibidos, Cargados;
        readonly bool conCargaderos;
        public Maniobrista(Partida partida) { p = partida; conCargaderos = p.Cargaderos.Any(); mangos.Add("mango"); if (Tuneles) for (var x = new Paso(t.Red.Tramos["mango"], Final("mango", true).X < Final("mango", false).X); ;) { var n = x.NodoFinal; if (n.Tipo != TipoNodo.Desvio) break; Rectas(); Assert.That(t.Red.Siguiente(x, out x, out _)); mangos.Add(x.Tramo.Id); } }

        void Aguja(string d, bool desviada) => Assert.That(t.PonerAguja(d, desviada), Is.True, $"aguja {d}");
        void Agujas(string via) { Rectas(); if (conCargaderos && via == "v5") Aguja("d7", true); foreach (var (d, desv) in Rutas[via]) Aguja(d, desv); }
        Corte Mio => t.CorteDe(t.Conducida);
        int Signo(int lado) => Mio.Camino[0].Directo != t.Conducida.Girado ? lado : -lado;
        void Mover(int lado, double metros) => t.Desplazar(Signo(lado) * metros);
        // De la locomotora hacia las vías.
        List<Vehiculo> Llevo() { var l = Mio.Vehiculos.ToList(); if (l[0] != t.Conducida) l.Reverse(); Assert.That(l[0], Is.EqualTo(t.Conducida)); return l; }
        double Hasta(string via) => Mio.Ocupacion().Where(o => o.tramo.Id == via).Select(o => o.hasta).DefaultIfEmpty(0).Max();
        bool EnteroEn(string via) => Mio.Ocupacion().All(o => o.tramo.Id == via);
        void HastaCaberEn(string via, int lado) { for (int i = 0; i < 1000 && !EnteroEn(via); i++) Mover(lado, 1); Assert.That(EnteroEn(via), $"no llega a {via}: {Mio}"); }
        void AlMango() { Rectas(); Mover(-1, 2000); Assert.That(Mio.Ocupacion().All(o => mangos.Contains(o.tramo.Id)), $"no cabe en el mango: {Mio}"); }

        // ---- con túneles

        bool Tuneles => p.Trazado.Llegada != null;
        // Las vías que quedan más allá del primer desvío de la playa. Si por ahí sale alguna línea, al final hay un trozo donde la de maniobras no estorba.
        readonly HashSet<string> mangos = new HashSet<string>();
        Nodo Final(string via, bool b) => new Paso(t.Red.Tramos[via], b).NodoFinal;
        Nodo DesvioDe(string via) { return new[] { Final(via, true), Final(via, false) }.Single(n => n.Tipo == TipoNodo.Desvio); }
        static bool EsDesviada(Nodo n, string via) => n.Desviada.Split('.')[0] == via;
        IEnumerable<string> DeLinea => Tuneles ? new[] { "via_llegada", "via_salida" } : new string[0];
        void Rectas() { foreach (string v in DeLinea) { var n = DesvioDe(v); Assert.That(EsDesviada(n, v)); if (n.ADesviada) Aguja(n.Id, false); } }
        void HaciaLaSalida() { Rectas(); Aguja(DesvioDe("via_salida").Id, true); }
        void Esperar(Func<bool> hasta, Conductor c) { for (int i = 0; i < 20000 && !hasta(); i++) { c.Mandar(p); p.Avanzar(0.1); } Assert.That(hasta(), c.Aviso ?? "no acaba"); Assert.That(c.AvisoMal, Is.False, c.Aviso); }
        void Mandar(Vehiculo loco, string via, AlLlegar luego = AlLlegar.Parar) { var c = new Conductor { VelocidadKmh = 60 }; Assert.That(c.Enviar(p, loco, via, luego), Is.Null, $"{loco} a {via}"); Esperar(() => !t.Viajes.Any(), c); }
        void Apartarse() { Assert.That(t.Conducir(p.Maniobras), Is.True); AlMango(); }
        void SeVa() { var loco = t.Conducida; Assert.That(p.DarSalida(), Is.Empty); Assert.That(t.Conducida, Is.EqualTo(p.Maniobras)); Esperar(() => !t.Vehiculos.Contains(loco), new Conductor()); }
        void MandarFuera(Vehiculo loco) { Apartarse(); Mandar(loco, "via_salida"); Assert.That(t.Conducir(loco), Is.True); SeVa(); }
        // El tren llega solo hasta la playa. Luego se le manda a la vía 2, donde deja sus vagones, y su locomotora se aparta o se va.
        void Llega(TrenEntrante tren)
        {
            Apartarse(); Assert.That(p.DarEntrada(tren.Numero), Is.Null); var loco = tren.Vehiculos[0]; Assert.That(t.Conducida, Is.EqualTo(loco)); Esperar(() => !t.Viajes.Any(), new Conductor());
            if (tren.Vehiculos.Count > 1) { Mandar(loco, "v2", AlLlegar.Soltar); Assert.That(t.CorteDe(loco).Vehiculos.Count, Is.EqualTo(1)); }
            if (Espera() != null) MandarFuera(loco); else Mandar(loco, "apartadero");
        }
        // Avanza hasta que lo más adelantado que lleva queda a esos metros del extremo A de la vía.
        void Meter(string via, double hasta)
        {
            double antes; do { antes = Hasta(via); Mover(1, antes > 0 ? hasta - antes : 5); } while (Hasta(via) < hasta - 0.01 && (antes == 0 || Hasta(via) > antes));
        }
        // Hasta tocar y un centímetro más: engancha sin empujar.
        void Acercarse(int lado) { t.CambiarSentido(Signo(lado)); var (metros, motivo) = t.Visibilidad(); Assert.That(motivo, Is.EqualTo(Motivo.Vehiculos)); Mover(lado, metros + 0.01); }
        void Coger(string via) { int n = Mio.Vehiculos.Count; Acercarse(1); Assert.That(Mio.Vehiculos.Count, Is.GreaterThan(n), $"nada que coger en {via}"); }
        void Soltar(Vehiculo a, Vehiculo b) => Assert.That(t.Desenganchar(a, b), Is.True);
        List<Vehiculo> En(string via) => t.Cortes.SelectMany(c => { var tr = c.Ocupacion().First(); var ids = c.Camino[0].Directo ? c.Vehiculos : c.Vehiculos.Reverse(); return tr.tramo.Id == via ? ids.Select((v, i) => (v, tr.desde, i)) : Enumerable.Empty<(Vehiculo, double, int)>(); }).OrderBy(x => x.Item2).ThenBy(x => x.Item3).Select(x => x.Item1).ToList();
        double Libre(string via) => t.Cortes.SelectMany(c => c.Ocupacion()).Where(o => o.tramo.Id == via).Select(o => o.desde).DefaultIfEmpty(t.Red.Tramos[via].LongitudM).Min();

        bool Puede(Vehiculo l) => Fisica.MasaMaxRemolcadaT(l.Locomotora, 15) >= GeneradorPedidos.MasaMaxT(p.Nivel);
        Vehiculo Espera() => En("apartadero").LastOrDefault();

        void Despedir() { if (Tuneles) { MandarFuera(Espera()); return; } Assert.That(t.Conducir(Espera()), Is.True); Aguja("d6", true); Assert.That(p.DarSalida(), Is.Empty); }

        // La que acaba de dejar su tren sale por el mango y la vía 1 hasta el apartadero, o se va si ya hay otra.
        void Recibir(TrenEntrante tren)
        {
            Recibidos++;
            var vagones = tren.Vehiculos.Skip(1).ToList(); if (Tuneles) Llega(tren); else { Assert.That(p.DarEntrada(tren.Numero), Is.Null); Aparcar(t.Conducida, vagones); }
            Assert.That(t.Conducir(p.Maniobras), Is.True);
            if (vagones.Count == 0) return;
            Agujas("v2"); while (En("v2").Count > 0 && !Llevo().Contains(vagones[vagones.Count - 1])) Coger("v2");
            AlMango();
            while (Llevo().Count > 1)
            {
                string via = Almacen.OrderByDescending(Libre).First(); var llevo = Llevo(); int n = llevo.Count; double sitio = Libre(via), largo = 0;
                while (n > 1 && largo + llevo[n - 1].LongitudM + 6 < sitio) largo += llevo[--n].LongitudM;
                Assert.That(n, Is.LessThan(llevo.Count), "no queda sitio para guardar vagones");
                Agujas(via); if (En(via).Count > 0) Coger(via); else Meter(via, t.Red.Tramos[via].LongitudM - 5);
                llevo = Llevo(); Soltar(llevo[n - 1], llevo[n]); AlMango();
            }
        }

        void Aparcar(Vehiculo loco, List<Vehiculo> vagones)
        {
            if (vagones.Count > 0)
            {
                Aguja("d6", false); Aguja("d5", true); HastaCaberEn("v2", -1); Soltar(loco, vagones[0]);
                Aguja("d2", true); Aguja("d1", true); HastaCaberEn("mango", -1);
                Agujas("v1"); Aguja("d5", false); HastaCaberEn("linea", 1);
            }
            if (Espera() != null) Assert.That(p.DarSalida(), Is.Empty); else { Aguja("d6", true); HastaCaberEn("apartadero", -1); }
        }

        bool SePuedeCargar(Vehiculo v, LineaPedido l) => v.Vacio && p.SePuedeCargar(v.Vagon).Contains((l.Mercancia, l.Subtipo));

        // Lo que falta después de repartir los vagones: primero los ya cargados y, si no bastan, los vacíos que se pueden cargar.
        List<LineaPedido> Faltan(List<Vehiculo> hay)
        {
            var huecos = p.Pedido.Lineas.SelectMany(l => Enumerable.Repeat(l, Math.Max(0, l.Cantidad - hay.Count(l.Vale)))).ToList(); var de = new Dictionary<Vehiculo, int>();
            bool Buscar(int i, HashSet<Vehiculo> vistos)
            {
                foreach (var v in hay.Where(v => SePuedeCargar(v, huecos[i]) && vistos.Add(v)).ToList()) if (!de.TryGetValue(v, out int j) || Buscar(j, vistos)) { de[v] = i; return true; }
                return false;
            }
            return huecos.Where((l, i) => !Buscar(i, new HashSet<Vehiculo>())).Distinct().ToList();
        }

        // Lleva el último vagón hasta su cargadero, lo carga y vuelve al mango.
        void Cargar(Vehiculo v, LineaPedido l)
        {
            Cargados++; Agujas("v6"); int i = 0;
            while (!p.Ofertas().Any(o => o.Vagon == v && o.Mercancia == l.Mercancia)) { Mover(1, 2); Assert.That(++i, Is.LessThan(500), $"no llega al cargadero: {Mio}"); }
            Assert.That(p.Cargar(v, l.Mercancia, l.Subtipo), Is.Null); var e = new List<Evento>(); for (int s = 0; s < 60 && e.Count == 0; s++) e.AddRange(p.Avanzar(1));
            Assert.That(e.Single().Tipo, Is.EqualTo(TipoEvento.CargaTerminada)); Assert.That(l.Vale(v)); AlMango();
        }

        public void Formar()
        {
            while (true)
            {
                if (Espera() is Vehiculo e && !Puede(e)) { Despedir(); t.Conducir(p.Maniobras); }
                var hay = Origen.SelectMany(En).ToList();
                var faltan = Faltan(hay);
                if (faltan.Count == 0 && Espera() != null) break;
                var tren = p.Esperan.OrderByDescending(x => faltan.Sum(l => x.Vehiculos.Count(v => l.Vale(v) || SePuedeCargar(v, l)))).ThenBy(x => x.Vehiculos.Count).FirstOrDefault();
                Assert.That(tren, Is.Not.Null, "faltan vagones y no espera ningún tren"); Recibir(tren);
            }
            var pedidos = p.Pedido.Lineas.SelectMany(l => Enumerable.Repeat(l, l.Cantidad)).ToList();
            if (Tuneles && p.Trazado.Salida.X < 0) pedidos.Reverse();     // la locomotora irá en la otra punta
            bool primero = true;
            foreach (var linea in pedidos)
            {
                Viajes++;
                // El vagón que sirve con menos vehículos delante.
                var sirven = Origen.Select(o => (o, En(o).FindIndex(v => linea.Vale(v)))).Where(x => x.Item2 >= 0).ToList();
                if (sirven.Count == 0) sirven = Origen.Select(o => (o, En(o).FindIndex(v => SePuedeCargar(v, linea)))).Where(x => x.Item2 >= 0).ToList();
                var (via, n) = sirven.OrderBy(x => x.Item2).First();
                var quiero = En(via)[n];
                Agujas(via); while (!Llevo().Contains(quiero)) Coger(via);
                var llevo = Llevo(); int i = llevo.IndexOf(quiero);
                if (i + 1 < llevo.Count) Soltar(quiero, llevo[i + 1]);
                AlMango(); if (quiero.Vacio) Cargar(quiero, linea);
                Agujas("v1"); if (primero) Meter("v1", t.Red.Tramos["v1"].LongitudM - 5); else Coger("v1");
                primero = false;
                llevo = Llevo(); Soltar(llevo[i - 1], quiero);
                AlMango();
                if (i > 1)                                  // devolver los que estorbaban
                {
                    Agujas(via);
                    if (En(via).Count > 0) Coger(via); else Meter(via, t.Red.Tramos[via].LongitudM - 5);
                    llevo = Llevo(); Soltar(llevo[0], llevo[1]);
                    AlMango();
                }
            }
            // La locomotora de línea sale del apartadero y retrocede hasta el tren. Si se van por la izquierda, antes le da la vuelta por la vía 2.
            var suya = Espera(); if (Tuneles) Apartarse(); Assert.That(t.Conducir(suya), Is.True);
            if (Tuneles && p.Trazado.Salida.X < 0)
            {
                Mandar(suya, "mango"); Agujas("v1"); Acercarse(1); Assert.That(Mio.Vehiculos.Count, Is.EqualTo(pedidos.Count + 1)); HaciaLaSalida(); SeVa(); return;
            }
            Aguja("d6", true); Aguja("d5", false); HastaCaberEn(Tuneles ? "mango2" : "linea", 1); Aguja("d6", false);
            Acercarse(-1); Assert.That(Mio.Vehiculos.Count, Is.EqualTo(pedidos.Count + 1)); if (Tuneles) { HaciaLaSalida(); SeVa(); return; }
            Assert.That(p.DarSalida(), Is.Empty);
            Assert.That(t.Conducir(p.Maniobras), Is.True);
        }
    }

    public class PruebasPartida
    {
        static Partida Nueva(ulong semilla, int playa = 1) => Partida.Nueva(Datos.Catalogo, Datos.Trazado(playa), semilla);

        // En cuatro partes, para que se puedan repartir.
        [Test]
        public void Los_pedidos_de_todos_los_niveles_se_pueden_cumplir([Values(1, 2)] int playa, [Values(0, 1, 2, 3)] int parte)
        {
            int conCarga = 0, cargados = 0, viajes = 0, pedidos = 0, recibidos = 0, deViajeros = 0, sobran = 0; double maxLargo = 0;
            for (int s = 1 + parte * 25; s <= (parte + 1) * 25; s++)
            {
                var p = Nueva((ulong)s, playa); var m = new Maniobrista(p);
                for (int i = 0; i < 2 * GeneradorPedidos.NivelMaximo + 2; i++)
                {
                    string que = $"semilla {s}, pedido {i + 1}, nivel {p.Nivel}: {p.Pedido.Texto(p.Catalogo)}";
                    bool coches = (i + 1) % 3 == 0; Assert.That(p.Pedido.DeViajeros, Is.EqualTo(coches), que); if (coches) deViajeros++;
                    Assert.That(p.Pedido.Lineas.Count, Is.EqualTo((coches ? new[] { 0, 2, 3, 0, 3, 2, 0, 3 } : new[] { 1, 2, 3, 2, 3, 2, 3, 4 })[p.Nivel - 1]), que);
                    Assert.That(p.Pedido.Lineas.Sum(l => l.Cantidad), Is.GreaterThanOrEqualTo((coches ? new[] { 0, 3, 5, 0, 5, 4, 0, 5 } : new[] { 2, 3, 5, 4, 6, 4, 6, 8 })[p.Nivel - 1]), que);
                    int antes = m.Cargados; try { m.Formar(); } catch (Exception e) { throw new Exception(que, e); }
                    pedidos++; if (m.Cargados > antes) conCarga++;
                    maxLargo = Math.Max(maxLargo, p.Patio.Vehiculos.Sum(v => v.LongitudM)); sobran = Math.Max(sobran, p.Patio.Vehiculos.Count(v => v.EsCoche));
                }
                Assert.That(p.Estrellas, Is.EqualTo(3 * p.PedidosCumplidos));
                viajes += m.Viajes; recibidos += m.Recibidos; cargados += m.Cargados;
            }
            if (playa == 1) Assert.That(cargados, Is.Zero); else Assert.That(conCarga / (double)pedidos, Is.InRange(0.3, 0.8), "los pedidos que obligan a cargar algo");
            TestContext.WriteLine($"{pedidos} pedidos, {recibidos} trenes recibidos, {viajes} vagones movidos, {cargados} cargados en {conCarga} pedidos, {deViajeros} de viajeros, hasta {sobran} coches de sobra, hasta {maxLargo:0} m de vehículos en la playa");
        }

        [Test]
        public void La_dificultad_sube()
        {
            var p = Nueva(3); var m = new Maniobrista(p); var totales = new List<int>(); var ordenes = new List<OrdenPedido>();
            for (int i = 0; i < 16; i++) { totales.Add(p.Pedido.Lineas.Sum(l => l.Cantidad)); ordenes.Add(p.Pedido.Orden); TestContext.WriteLine($"{p.Nivel}: {p.Pedido.Texto(p.Catalogo)} ({p.Pedido.Orden}), a {p.Pedido.Destino}. Esperan {string.Join(" y ", p.Esperan.Select(t => t.Vehiculos.Count - 1))} vagones"); m.Formar(); }
            Assert.That(totales.Take(4).Average(), Is.LessThan(totales.Skip(12).Average()));
            Assert.That(ordenes.First(), Is.EqualTo(OrdenPedido.Libre)); Assert.That(ordenes.Last(), Is.EqualTo(OrdenPedido.Exacto));
        }

        [Test]
        public void El_pedido_sale_de_los_vagones_que_traen_los_trenes()
        {
            for (ulong s = 1; s < 200; s++)
            {
                var p = Nueva(s); Assert.That(p.Esperan.Count, Is.EqualTo(2)); Assert.That(p.Patio.Vehiculos.Count(), Is.EqualTo(1));
                foreach (var l in p.Pedido.Lineas) Assert.That(p.Esperan.SelectMany(t => t.Vehiculos).Count(l.Vale), Is.GreaterThanOrEqualTo(l.Cantidad));
                Assert.That(p.Esperan.All(t => t.LongitudM <= 250 && t.Vehiculos[0].EsLocomotora && t.Vehiculos.Count >= 5));
            }
        }

        [Test]
        public void Los_trenes_entran_de_uno_en_uno_y_se_pueden_pedir_mas()
        {
            var p = Nueva(2); int a = p.Esperan[0].Numero, b = p.Esperan[1].Numero;
            Assert.That(p.DarEntrada(b), Is.Null); Assert.That(p.Patio.Conducida, Is.EqualTo(p.Patio.CorteDe(p.Patio.Conducida).Vehiculos[0]));
            Assert.That(p.DarEntrada(a), Does.Contain("ocupada")); Assert.That(p.DarEntrada(99), Is.Not.Null);
            p.Patio.PonerAguja("d5", true); p.Patio.Desplazar(420);
            Assert.That(p.Patio.CorteDe(p.Patio.Conducida).Camino.Any(x => x.Tramo.Id == "v2"), "su extremo 1 mira a la playa");
            Assert.That(p.DarEntrada(a), Is.Null); Assert.That(p.Esperan, Is.Empty);
            Assert.That(p.PedirTren() && p.PedirTren() && p.PedirTren(), Is.True); Assert.That(p.PedirTren(), Is.False);
        }

        [Test]
        public void Un_tren_mal_formado_no_sale_y_cuesta_una_estrella()
        {
            var p = Nueva(5); var antes = p.Pedido;
            Assert.That(p.DarSalida().Single(), Does.StartWith("Sube"));                // no cuenta como fallo
            p.DarEntrada(p.Esperan[0].Numero);
            Assert.That(p.DarSalida(), Is.Not.Empty); Assert.That(p.RevisionesFallidas, Is.EqualTo(1));
            Assert.That(p.Pedido, Is.SameAs(antes));
        }

        [Test]
        public void Una_locomotora_sola_se_puede_ir_y_siempre_queda_otra()
        {
            var p = Nueva(5); var antes = p.Pedido;
            foreach (var t in p.Esperan.ToList())
            {
                p.DarEntrada(t.Numero); var l = p.Patio.Conducida; p.Patio.Desenganchar(l, t.Vehiculos[1]); p.Patio.PonerAguja("d5", true); p.Patio.Desplazar(420);
                Assert.That(p.DarSalida().Single(), Does.Contain("Hay vehículos"));
                p.Patio.Conducir(p.Maniobras); p.Patio.Quitar(p.Patio.CorteDe(t.Vehiculos[1])); p.Patio.PonerAguja("d5", false); p.Patio.Conducir(l);
                Assert.That(p.DarSalida().Single(), Does.Contain("agujas")); p.Patio.PonerAguja("d5", true);
                Assert.That(p.DarSalida(), Is.Empty); Assert.That(p.Patio.Vehiculos, Has.No.Member(l));
            }
            Assert.That(p.Pedido, Is.SameAs(antes)); Assert.That(p.PedidosCumplidos, Is.Zero);
            Assert.That(p.Esperan.Single().Vehiculos.Single().EsLocomotora);
        }

        [Test]
        public void Guardar_y_seguir_da_la_misma_partida()
        {
            var p = Nueva(7); new Maniobrista(p).Formar(); p.Patio.PonerAguja("d1", false); p.Patio.Desplazar(300);
            string g = p.Guardar(); var q = Partida.Cargar(Datos.Catalogo, g);
            Assert.That(q.Guardar(), Is.EqualTo(g));
            p.Patio.Desplazar(-300); q.Patio.Desplazar(-300);
            new Maniobrista(p).Formar(); new Maniobrista(q).Formar();
            Assert.That(q.Guardar(), Is.EqualTo(p.Guardar()));
        }

        [Test]
        public void Se_puede_empezar_en_otra_playa_sin_perder_lo_ganado()
        {
            var p = Partida.Nueva(Datos.Catalogo, Datos.Trazado(), 4, pedidosCumplidos: 9, estrellas: 25);
            Assert.That((p.Nivel, p.Estrellas, p.Pedido.Numero), Is.EqualTo((5, 25, 10)));
        }

        [Test]
        public void La_misma_semilla_da_la_misma_partida() => Assert.That(Nueva(9).Guardar(), Is.EqualTo(Nueva(9).Guardar()).And.Not.EqualTo(Nueva(10).Guardar()));
    }
}
