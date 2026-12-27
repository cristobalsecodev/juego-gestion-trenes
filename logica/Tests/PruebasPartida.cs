using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>
    /// Un jugador automático para las playas 1 y 2, que solo usa las órdenes del jugador. Si él puede, el pedido se puede cumplir.
    /// Recibe los trenes en la vía 2, guarda los vagones en la 3, la 4 y la 5, y forma el pedido en la 1.
    /// En la playa 2, los vagones vacíos los carga en la 6; si ahí no se carga nada, también guarda en ella. En los mapas con túneles, espera a que lleguen los trenes y manda solas a sus locomotoras.
    /// </summary>
    sealed class Maniobrista
    {
        readonly Partida p; Patio t => p.Patio;
        string[] Almacen => !conCargaderos && t.Red.Tramos.ContainsKey("v6") ? new[] { "v3", "v4", "v5", "v6" } : new[] { "v3", "v4", "v5" };
        IEnumerable<string> Origen => Almacen.Prepend("v2");
        static readonly Dictionary<string, (string, bool)[]> Rutas = new Dictionary<string, (string, bool)[]>
        {
            ["v1"] = new[] { ("d1", false) }, ["v2"] = new[] { ("d1", true), ("d2", true) }, ["v3"] = new[] { ("d1", true), ("d2", false), ("d3", true) },
            ["v4"] = new[] { ("d1", true), ("d2", false), ("d3", false), ("d4", true) }, ["v5"] = new[] { ("d1", true), ("d2", false), ("d3", false), ("d4", false) },
            ["v6"] = new[] { ("d1", true), ("d2", false), ("d3", false), ("d4", false), ("d7", false) },
        };
        public int Viajes, Recibidos, Cargados;
        readonly bool conCargaderos;
        public Maniobrista(Partida partida) { p = partida; conCargaderos = p.Cargaderos.Any(); mangos.Add("mango"); if (Tuneles) for (var x = new Paso(t.Red.Tramos["mango"], Final("mango", true).X < Final("mango", false).X); ;) { var n = x.NodoFinal; if (n.Tipo != TipoNodo.Desvio) break; Rectas(); Assert.That(t.Red.Siguiente(x, out x, out _)); mangos.Add(x.Tramo.Id); } }

        void Aguja(string d, bool desviada) => Assert.That(t.PonerAguja(d, desviada), Is.True, $"aguja {d}: {string.Join(" / ", t.Cortes)}");
        void Agujas(string via) { Rectas(); if (via == "v5" && t.Red.Tramos.ContainsKey("v6")) Aguja("d7", true); foreach (var (d, desv) in Rutas[via]) Aguja(d, desv); }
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

        bool Tuneles => p.Trazado.Llegada != null; bool ConLarga => t.Red.Tramos.ContainsKey("larga");
        // Las vías que quedan más allá del primer desvío de la playa. Si por ahí sale alguna línea, al final hay un trozo donde la de maniobras no estorba.
        readonly HashSet<string> mangos = new HashSet<string>();
        Nodo Final(string via, bool b) => new Paso(t.Red.Tramos[via], b).NodoFinal;
        Nodo DesvioDe(string via) { return new[] { Final(via, true), Final(via, false) }.Single(n => n.Tipo == TipoNodo.Desvio); }
        static bool EsDesviada(Nodo n, string via) => n.Desviada.Split('.')[0] == via;
        IEnumerable<string> DeLinea => Tuneles ? new[] { "via_llegada", "via_salida" } : new string[0];
        void Rectas() { foreach (string v in DeLinea.Concat(ConLarga ? new[] { "larga" } : new string[0])) foreach (var n in new[] { Final(v, true), Final(v, false) }.Where(n => n.Tipo == TipoNodo.Desvio)) { Assert.That(EsDesviada(n, v)); if (n.ADesviada) Aguja(n.Id, false); } }
        void HaciaLaSalida() { Rectas(); Aguja(DesvioDe("via_salida").Id, true); }
        void Esperar(Func<bool> hasta, Conductor c) { for (int i = 0; i < 20000 && !hasta(); i++) { c.Mandar(p); p.Avanzar(0.1); } Assert.That(hasta(), c.Aviso ?? "no acaba"); Assert.That(c.AvisoMal, Is.False, c.Aviso); }
        void Mandar(Vehiculo loco, string via, AlLlegar luego = AlLlegar.Parar) { var c = new Conductor { VelocidadKmh = 60 }; Assert.That(c.Enviar(p, loco, via, luego), Is.Null, $"{loco.Locomotora.Id} {loco.Id} a {via}: {string.Join(" / ", t.Cortes)}"); Esperar(() => !t.Viajes.Any(), c); }
        void Apartarse() { Assert.That(t.Conducir(p.Maniobras), Is.True); AlMango(); }
        void SeVa() { var loco = t.Conducida; Assert.That(p.DarSalida(), Is.Empty); Assert.That(t.Conducida, Is.EqualTo(p.Maniobras)); Esperar(() => !t.Vehiculos.Contains(loco), new Conductor()); }
        void MandarFuera(Vehiculo loco) { Apartarse(); Mandar(loco, "via_salida"); Assert.That(t.Conducir(loco), Is.True); SeVa(); }
        // El tren llega solo hasta la playa. Luego se le manda a la vía 2, donde deja sus vagones, y su locomotora se aparta o se va.
        void Llega(TrenEntrante tren)
        {
            Apartarse(); Assert.That(p.DarEntrada(tren.Numero), Is.Null); var loco = tren.Vehiculos[0]; Assert.That(t.Conducida, Is.EqualTo(loco)); Esperar(() => !t.Viajes.Any(), new Conductor());
            if (tren.Vehiculos.Count > 1) { Mandar(loco, "v2", AlLlegar.Soltar); Assert.That(t.CorteDe(loco).Vehiculos.Count, Is.EqualTo(1)); }
            if (cabeza == null && Espera() != null && Sobra(loco)) { MandarFuera(loco); return; }
            if (cabeza == null && Espera() is Vehiculo floja && Sobra(floja)) MandarFuera(floja);
            if (Espera() == null) Mandar(loco, "apartadero"); else if (p.Pedido.Grande && (cabeza != null || !Bastan(Espera()))) Mandar(loco, "apartadero", AlLlegar.Enganchar); else MandarFuera(loco);
        }
        // Avanza hasta que lo más adelantado que lleva queda a esos metros del extremo A de la vía.
        void Meter(string via, double hasta)
        {
            double antes; int n = 0; do { Assert.That(++n, Is.LessThan(1000), $"no llega a {via}: {Mio}"); antes = Hasta(via); Mover(1, antes > 0 ? hasta - antes : 5); } while (Hasta(via) < hasta - 0.01 && (antes == 0 || Hasta(via) > antes));
        }
        // Hasta tocar y un centímetro más: engancha sin empujar.
        void Acercarse(int lado) { t.CambiarSentido(Signo(lado)); var (metros, motivo) = t.Visibilidad(); if (motivo == Motivo.Ninguno) { Mover(lado, metros / 2); (metros, motivo) = t.Visibilidad(); } Assert.That(motivo, Is.EqualTo(Motivo.Vehiculos)); Mover(lado, metros + 0.01); }
        void Coger(string via) { int n = Mio.Vehiculos.Count; Acercarse(1); Assert.That(Mio.Vehiculos.Count, Is.GreaterThan(n), $"nada que coger en {via}"); }
        void Soltar(Vehiculo a, Vehiculo b) => Assert.That(t.Desenganchar(a, b), Is.True);
        List<Vehiculo> En(string via) => t.Cortes.SelectMany(c => { var tr = c.Ocupacion().First(); var ids = c.Camino[0].Directo ? c.Vehiculos : c.Vehiculos.Reverse(); return tr.tramo.Id == via ? ids.Select((v, i) => (v, tr.desde, i)) : Enumerable.Empty<(Vehiculo, double, int)>(); }).OrderBy(x => x.Item2).ThenBy(x => x.Item3).Select(x => x.Item1).ToList();
        double Libre(string via) => t.Cortes.SelectMany(c => c.Ocupacion()).Where(o => o.tramo.Id == via).Select(o => o.desde).DefaultIfEmpty(t.Red.Tramos[via].LongitudM).Min();

        // Lo que se puede guardar en una vía sin que luego, al cogerlo todo, no quepa en el mango.
        double Sitio(string via) => Libre(via) - Math.Max(0, t.Red.Tramos[via].LongitudM - 243);

        bool Puede(Vehiculo l) => Fisica.MasaMaxRemolcadaT(l.Locomotora, 15) >= GeneradorPedidos.MasaMaxT(p.Nivel);
        Vehiculo Espera() => En("apartadero").LastOrDefault();

        void Despedir() { if (Tuneles) { MandarFuera(Espera()); return; } Assert.That(t.Conducir(Espera()), Is.True); Aguja("d6", true); Assert.That(p.DarSalida(), Is.Empty); }

        // La que acaba de dejar su tren sale por el mango y la vía 1 hasta el apartadero, o se va si ya hay otra.
        void Recibir(TrenEntrante tren)
        {
            Recibidos++; if (Tuneles && En("v2").Count > 0) GuardarLosDeLa2();
            var vagones = tren.Vehiculos.Skip(1).ToList(); if (Tuneles) Llega(tren); else { Assert.That(p.DarEntrada(tren.Numero), Is.Null); Aparcar(t.Conducida, vagones); }
            Assert.That(t.Conducir(p.Maniobras), Is.True);
            if (vagones.Count > 0) GuardarLosDeLa2();
        }

        void GuardarLosDeLa2()
        {
            Agujas("v2"); while (En("v2").Except(Llevo()).Any()) Coger("v2");
            AlMango();
            while (Llevo().Count > 1)
            {
                string via = Almacen.OrderByDescending(Sitio).First(); var llevo = Llevo(); int n = llevo.Count; double sitio = Sitio(via), largo = 0;
                while (n > 1 && largo + llevo[n - 1].LongitudM + 6 < sitio) largo += llevo[--n].LongitudM;
                if (n == llevo.Count && p.Pedido.Grande) { Agujas("v2"); Meter("v2", t.Red.Tramos["v2"].LongitudM - 60); llevo = Llevo(); Soltar(llevo[0], llevo[1]); AlMango(); return; }     // los que no caben se quedan en la 2 hasta que haya sitio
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

        bool SePuedeCargar(Vehiculo v, LineaPedido l) => v.Vacio && (p.Mundo != null ? p.SePodraCargar(v.Vagon) : p.SePuedeCargar(v.Vagon)).Contains((l.Mercancia, l.Subtipo));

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

        // Lleva el último vagón hasta su cargadero, lo carga y vuelve al mango. En un mundo, como si ya hubiera ido y vuelto de su zona.
        void Cargar(Vehiculo v, LineaPedido l)
        {
            Cargados++; if (p.Mundo != null) { v.Llenar(l.Mercancia, l.Subtipo); Assert.That(l.Vale(v)); return; } Agujas("v6"); int i = 0;
            while (!p.Ofertas().Any(o => o.Vagon == v && o.Mercancia == l.Mercancia)) { Mover(1, 2); Assert.That(++i, Is.LessThan(500), $"no llega al cargadero: {Mio}"); }
            Assert.That(p.Cargar(v, l.Mercancia, l.Subtipo), Is.Null); var e = new List<Evento>(); for (int s = 0; s < 60 && e.Count == 0; s++) e.AddRange(p.Avanzar(1));
            Assert.That(e.Single().Tipo, Is.EqualTo(TipoEvento.CargaTerminada)); Assert.That(l.Vale(v)); AlMango();
        }

        // ---- los pedidos grandes

        // La primera del tren grande, que se va formando en la vía de salida. Null si aún no hay nada en ella.
        Vehiculo cabeza; public double LargoGrande;
        // Una floja solo quita sitio en el apartadero si hay otra que puede sola con el tren, o dos que pueden entre las dos.
        bool Sobra(Vehiculo floja)
        {
            if (!p.Pedido.Grande) return false; double masa = GeneradorPedidos.Medidas(p.Pedido, p.Catalogo).masaT; double Tira(Vehiculo l) => Fisica.MasaMaxRemolcadaT(l.Locomotora, 15);
            var otras = t.Vehiculos.Concat(p.Esperan.Select(x => x.Vehiculos[0])).Where(l => l.EsLocomotora && !l.DeManiobras && l != floja).ToList(); return Tira(floja) < masa / 2 && (otras.Any(l => Tira(l) >= masa) || otras.Count(l => Tira(l) >= masa / 2) >= 2);
        }
        bool Bastan(Vehiculo una) => una != null && t.CorteDe(una).Vehiculos.Where(v => v.EsLocomotora).Sum(v => Fisica.MasaMaxRemolcadaT(v.Locomotora, 15)) >= GeneradorPedidos.Medidas(p.Pedido, p.Catalogo).masaT;

        // En la vía larga cabe entero. Cada trozo se junta en la 1 y la de maniobras lo lleva por un lado por el que haya línea, donde tiene sitio para sacarlo y
        // volver a entrar. Si ese lado es el de la salida, se empieza por el final del tren. La salida queda libre, así que las locomotoras que no hacen falta se van.
        void FormarEnLaLarga()
        {
            var quedan = p.Pedido.Lineas.SelectMany(l => Enumerable.Repeat(l, l.Cantidad)).ToList(); int van = 0; bool salePorIzquierda = p.Trazado.Salida.X < 0, meto = salePorIzquierda || p.Trazado.Llegada.X < 0, alReves = meto == salePorIzquierda; if (alReves) quedan.Reverse();
            string fuera = (p.Trazado.Salida.X < 0) == meto ? "via_salida" : "via_llegada"; double Largo(LineaPedido l) => p.Catalogo.Vagones.Values.Where(v => !v.SoloAPeticion && v.Mercancias.Contains(l.Mercancia)).Max(v => v.LongitudM);
            void Otro(Func<TrenEntrante, double> mejor) { var tren = p.Esperan.OrderByDescending(mejor).ThenBy(x => x.Vehiculos.Count).FirstOrDefault(); Assert.That(tren, Is.Not.Null, "faltan vagones o locomotoras y no espera ningún tren"); Recibir(tren); }
            while (quedan.Count > 0)
            {
                List<LineaPedido> trozo;
                while (true)
                {
                    var hay = Origen.SelectMany(En).ToList(); double largo = 0; int n = 0; bool llena = false;
                    while (n < quedan.Count && hay.Count(quedan[n].Vale) > quedan.Take(n).Count(l => l == quedan[n]) && !(llena = (largo += Largo(quedan[n])) >= t.Red.Tramos["v1"].LongitudM - 50)) n++;
                    trozo = quedan.Take(n).ToList(); if (llena || n == quedan.Count || largo > 150) break; Otro(x => x.Vehiculos.Count(quedan[n].Vale));
                }
                quedan.RemoveRange(0, trozo.Count); if (alReves) trozo.Reverse(); if (salePorIzquierda) trozo.Reverse(); Juntar(trozo); if (En("v2").Count > 0) GuardarLosDeLa2(); Apartarse();
                var mia = p.Maniobras; if (!meto) Mandar(mia, "mango2"); Mandar(mia, "v1", AlLlegar.Enganchar); Mandar(mia, fuera); Mandar(mia, "larga", van == 0 ? AlLlegar.Parar : AlLlegar.Enganchar); van += trozo.Count;
                Assert.That(t.Conducir(mia), Is.True); var llevo = Llevo(); Assert.That(llevo.Count(v => !v.EsLocomotora), Is.EqualTo(van)); Soltar(llevo[0], llevo[1]); Mandar(mia, "mango"); Assert.That(t.Conducir(mia), Is.True);
            }
            while (!Bastan(Espera())) Otro(x => Fisica.MasaMaxRemolcadaT(x.Vehiculos[0].Locomotora, 15));
            var suya = Espera(); Apartarse(); Mandar(suya, "via_salida"); Mandar(suya, "larga", AlLlegar.Enganchar); Assert.That(t.Conducir(suya), Is.True); LargoGrande = Mio.LongitudM; Assert.That(Mio.Vehiculos.Count(v => !v.EsLocomotora), Is.EqualTo(van)); SeVa();
        }

        // Sin ella no cabe en ninguna vía de la playa: se forma en la 1 por trozos, y las locomotoras de línea van sacando cada uno hacia la vía de salida.
        void FormarGrande()
        {
            if (ConLarga) { FormarEnLaLarga(); return; }
            var quedan = p.Pedido.Lineas.SelectMany(l => Enumerable.Repeat(l, l.Cantidad)).ToList(); int van = 0; bool izquierda = p.Trazado.Salida.X < 0; cabeza = null;
            double Largo(LineaPedido l) => p.Catalogo.Vagones.Values.Where(v => !v.SoloAPeticion && v.Mercancias.Contains(l.Mercancia)).Max(v => v.LongitudM);
            List<LineaPedido> Sin(IEnumerable<LineaPedido> de, IEnumerable<Vehiculo> con) => de.GroupBy(l => l).Where(g => con.Count(g.Key.Vale) < g.Count()).Select(g => g.Key).ToList();
            while (quedan.Count > 0)
            {
                List<LineaPedido> trozo;
                while (true)
                {
                    // Lo que se puede juntar ya de lo que sigue, hasta llenar la vía 1.
                    var hay = Origen.SelectMany(En).ToList(); double largo = 0; int n = 0; bool llena = false;
                    while (n < quedan.Count && hay.Count(quedan[n].Vale) > quedan.Take(n).Count(l => l == quedan[n]) && !(llena = (largo += Largo(quedan[n])) >= t.Red.Tramos["v1"].LongitudM - 50)) n++;
                    trozo = quedan.Take(n).ToList(); int Vendran() { var luego = hay.ToList(); var esperan = p.Esperan.ToList(); int k = 0; while (Sin(quedan, luego) is var f && f.Count > 0 && esperan.Count > 0) { var x = esperan.OrderByDescending(e => f.Sum(l => e.Vehiculos.Count(l.Vale))).First(); esperan.Remove(x); luego.AddRange(x.Vehiculos); k++; } return k; }
                    // Con el tren ya en la vía de salida no se puede ir ninguna locomotora, y en el apartadero solo caben dos: los demás trenes llegan antes.
                    if ((llena || n == quedan.Count || largo > 150) && (cabeza != null || Bastan(Espera()) && Vendran() <= 2)) break;
                    var faltan = Sin(quedan, hay); var tren = p.Esperan.OrderByDescending(x => n < quedan.Count && x.Vehiculos.Any(quedan[n].Vale)).ThenByDescending(x => faltan.Sum(l => x.Vehiculos.Count(l.Vale))).ThenBy(x => x.Vehiculos.Count).FirstOrDefault(); Assert.That(tren, Is.Not.Null, "faltan vagones o locomotoras y no espera ningún tren"); Recibir(tren);
                }
                quedan.RemoveRange(0, trozo.Count); van += trozo.Count; if (izquierda) trozo.Reverse(); Juntar(trozo); if (En("v2").Count > 0) GuardarLosDeLa2(); Apartarse();
                if (cabeza == null) { cabeza = Espera(); APorEl(cabeza, izquierda); } else Mandar(cabeza, "v1", AlLlegar.Enganchar);
                Assert.That(t.CorteDe(cabeza).Vehiculos.Count(v => !v.EsLocomotora), Is.EqualTo(van)); if (quedan.Count > 0) { Mandar(cabeza, "via_salida"); Assert.That(t.Conducir(p.Maniobras), Is.True); }
            }
            LargoGrande = t.CorteDe(cabeza).LongitudM; Assert.That(t.Conducir(cabeza), Is.True); if (!Mio.Ocupacion().Any(o => o.tramo.Id == "via_salida")) HaciaLaSalida(); SeVa(); if (En("apartadero").Count > 1) MandarFuera(Espera()); cabeza = null; Assert.That(t.Conducir(p.Maniobras), Is.True);
        }

        // Las locomotoras del apartadero llegan al tren de la vía 1 por el lado por el que se van. Si es el izquierdo, antes dan la vuelta por la 2.
        void APorEl(Vehiculo suya, bool izquierda)
        {
            Assert.That(t.Conducir(suya), Is.True); if (izquierda) { Mandar(suya, "mango"); Agujas("v1"); Acercarse(1); return; }
            Aguja("d6", true); Aguja("d5", false); HastaCaberEn(Tuneles ? "mango2" : "linea", 1); Aguja("d6", false); Acercarse(-1);
        }

        public void Formar()
        {
            if (p.Pedido.Grande) { FormarGrande(); return; }
            if (p.Pedido.Unidad != null) { var ella = p.Esperan.Single(x => x.Vehiculos[0].FichaId == p.Pedido.Unidad); Apartarse(); Assert.That(p.DarEntrada(ella.Numero), Is.Null); Esperar(() => !t.Viajes.Any(), new Conductor()); ella.Vehiculos[0].SubeGente(); SeVa(); return; }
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
            Juntar(pedidos);
            // La locomotora de línea sale del apartadero y retrocede hasta el tren.
            var suya = Espera(); if (Tuneles) Apartarse(); APorEl(suya, Tuneles && p.Trazado.Salida.X < 0);
            Assert.That(Mio.Vehiculos.Count, Is.EqualTo(pedidos.Count + 1)); if (p.Pedido.ConViajeros) Mio.Vehiculos.First(v => v.EsCoche).SubeGente(); if (Tuneles) { HaciaLaSalida(); SeVa(); return; }
            Assert.That(p.DarSalida(), Is.Empty);
            Assert.That(t.Conducir(p.Maniobras), Is.True);
        }

        // Los lleva uno a uno a la vía 1, en ese orden, y se queda en el mango.
        void Juntar(List<LineaPedido> pedidos)
        {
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
