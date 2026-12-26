using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>Lo que enseña una señal a quien llega a ella.</summary>
    public enum Aspecto
    {
        /// <summary>Por ahí ahora no se puede pasar.</summary>
        Cerrada,
        Abierta,
        /// <summary>Se puede pasar, pero la siguiente está cerrada o la vía se acaba. Solo en las altas: las bajas no tienen con qué decirlo.</summary>
        Precaucion,
    }

    /// <summary>Una señal junto a la vía, antes de un desvío o de un cruce.</summary>
    public sealed class Senal
    {
        /// <summary>La vía en la que está, y a cuántos metros de su extremo A.</summary>
        public Tramo Tramo { get; internal set; }
        public double Metros { get; internal set; }
        /// <summary>Si manda a los que van de A a B, o a los que vienen de B a A.</summary>
        public bool Directo { get; internal set; }
        /// <summary>Alta, con verde, amarillo y rojo, donde se llega corriendo. Las demás son bajas, con blanco y rojo, y caben entre dos vías.</summary>
        public bool Alta { get; internal set; }
        /// <summary>Va a la izquierda porque a la derecha no cabía.</summary>
        public bool ALaIzquierda { get; internal set; }
        /// <summary>El punto de la vía que tiene al lado, mirando hacia donde va el tren, y dónde está ella.</summary>
        public Postura Via { get; internal set; }
        public Postura Pie { get; internal set; }

        /// <summary>Del eje de la vía al poste. El modelo tiene ahí su poste, con el origen en el eje.</summary>
        internal const double PosteAltaM = 2.832, PosteBajaM = 2.25;
        public string Modelo => "modelos/escenario/senales/" + (Alta ? "Senal_Alta_3" : "Senal_Baja_2");
        /// <summary>Dónde se pone el modelo.</summary>
        public Postura Postura => ALaIzquierda ? Via.Mover(-2 * (Alta ? PosteAltaM : PosteBajaM), 0) : Via;

        internal Paso Paso => new Paso(Tramo, Directo);
        /// <summary>Los metros desde donde empieza la vía, yendo hacia donde manda.</summary>
        internal double DesdeElPrincipio => Directo ? Metros : Tramo.LongitudM - Metros;
    }

    /// <summary>
    /// Las señales de unas vías. Las pone el juego y solo informan: ningún tren deja de pasar por ellas. Cada una vale hasta la siguiente
    /// que mira hacia el mismo lado, y está cerrada si antes de llegar a ella hay algo que no deja pasar.
    /// </summary>
    public sealed class Senales
    {
        /// <summary>Lo que se deja antes de la punta de un desvío y antes de donde se juntan sus dos ramas, desde su centro. Y antes de un cruce, desde donde ya se estorba.</summary>
        const double AntesDePuntaM = 19, AntesDeTalonM = 22, AntesDeCruceM = 2.5;
        /// <summary>Lo que se retira como mucho buscando sitio. Hasta la primera medida, mejor a la izquierda que más lejos.</summary>
        const double RetiroM = 20, RetiroMaximoM = 70;
        /// <summary>El sitio que tiene que quedar delante de ella para que alguien espere allí. Y lo que hay que traer de vía seguida, sin otras al lado a esa distancia, para llegar corriendo: en una playa se va despacio.</summary>
        const double ParaEsperarM = 30, LargaM = 200, DesdeLejosM = 60;
        /// <summary>De su poste al eje de otra vía. Una baja puede estar más cerca, porque pasa por debajo de lo que sobresale del tren. Y de su poste a cualquier otra cosa.</summary>
        const double DeOtraAltaM = 2.5, DeOtraBajaM = 1.74, DeCosasM = 0.7, DePostesM = 1.2;

        readonly List<Senal> todas = new List<Senal>(); readonly Dictionary<(Tramo, bool), List<Senal>> deVia;
        public IReadOnlyList<Senal> Todas => todas;

        public Senales(Trazado t, Red red)
        {
            var sitio = new Sitio(t.ConPuentes(), red);
            foreach (var v in red.Definicion.Tramos) foreach (bool directo in new[] { true, false }) Seguida(red, new Paso(v, directo), sitio);
            deVia = todas.GroupBy(s => (s.Tramo, s.Directo)).ToDictionary(g => g.Key, g => g.OrderBy(s => s.DesdeElPrincipio).ToList());
        }

        // ---- dónde van

        // Todo lo que hay seguido, sin ningún desvío en medio, desde el principio de un tramo. Nada si por detrás la vía ya venía de otro.
        void Seguida(Red red, Paso primero, Sitio sitio)
        {
            if (primero.Inverso.NodoFinal.Tipo == TipoNodo.Union) return;
            var vias = new List<(Paso paso, double desde)>(); double largo = 0;
            for (var p = primero; ;) { vias.Add((p, largo)); largo += p.Tramo.LongitudM; if (p.NodoFinal.Tipo != TipoNodo.Union) break; p = red.Salidas(p).First(); }
            var fin = vias[vias.Count - 1].paso;
            // Lo que hay que proteger, de dónde a dónde, y a qué distancia va la señal como poco.
            var peligros = vias.SelectMany(v => v.paso.Cruces.Where(x => x.metros >= 0 && x.metros <= v.paso.Tramo.LongitudM).Select(x => (entra: v.desde + x.metros - x.cruce.MargenM, sale: v.desde + x.metros + x.cruce.MargenM, antes: AntesDeCruceM))).OrderBy(x => x.entra).ToList();
            if (fin.NodoFinal.Tipo == TipoNodo.Desvio) peligros.Add((largo, largo, fin.Llegada == fin.NodoFinal.Tronco ? AntesDePuntaM : AntesDeTalonM));

            double libre = 0;       // donde acaba lo anterior
            foreach (var (entra, sale, antes) in peligros)
            {
                // Entre dos muy juntos no espera nadie: la señal del primero vale para los dos.
                double cabe = entra - libre - ParaEsperarM; Senal s = null;
                bool larga = entra - libre >= LargaM && vias.Last(v => v.desde <= entra - antes - DesdeLejosM) is var (llega, suyo) && sitio.Sola(llega, entra - antes - DesdeLejosM - suyo);
                foreach (var (de, a) in new[] { (antes, antes + RetiroM), (antes + RetiroM + 1, antes + RetiroMaximoM) })
                    foreach (bool izquierda in new[] { false, true })
                        for (double d = de; d <= a && d <= cabe && s == null; d++) { var (paso, desde) = vias.Last(v => v.desde <= entra - d); s = (larga ? sitio.Probar(paso, entra - d - desde, izquierda, true) : null) ?? sitio.Probar(paso, entra - d - desde, izquierda, false); }
                if (s != null) { todas.Add(s); sitio.Puesta(s); }
                libre = Math.Max(libre, sale);
            }
        }

        // Lo que ya hay junto a las vías, para saber dónde cabe una señal.
        sealed class Sitio
        {
            readonly Trazado t; readonly Red red; readonly List<((double x, double y) a, (double x, double y) b)> vias; readonly List<Rectangulo> cosas; readonly List<(double x, double y)> postes; readonly Dictionary<Tramo, List<(double desde, double hasta)>> tapado = new Dictionary<Tramo, List<(double, double)>>(); readonly Dictionary<Paso, (Eje, double)> ejes = new Dictionary<Paso, (Eje, double)>();

            public Sitio(Trazado t, Red red)
            {
                this.t = t; this.red = red; vias = t.Piezas.SelectMany(p => p.Esquinas.Zip(p.Esquinas.Skip(1), (a, b) => (a, b))).ToList();
                cosas = t.Objetos.SelectMany(t.Huella).Concat(t.Objetos.Select(t.SueloDeAnden).Where(r => r != null).Select(r => r.Value)).ToList();
                postes = Montaje.Postes(t).Select(p => (p.X, -p.Z)).ToList();
            }

            public void Puesta(Senal s) => postes.Add((s.Pie.X, -s.Pie.Z));

            public Senal Probar(Paso p, double metros, bool izquierda, bool alta)
            {
                var v = p.Tramo; double m = p.Directo ? metros : v.LongitudM - metros, poste = alta ? Senal.PosteAltaM : Senal.PosteBajaM; if (metros < 0 || v.AlzadoEn(m) > 0.05 || Tapado(v).Any(q => m > q.desde - 3 && m < q.hasta + 3)) return null;
                var via = Punto(p, metros); var pie = via.Mover(izquierda ? -poste : poste, 0); var aqui = (x: pie.X, y: -pie.Z); double deOtra = alta ? DeOtraAltaM : DeOtraBajaM;
                if (postes.Any(q => Math.Abs(q.x - aqui.x) < DePostesM && Math.Abs(q.y - aqui.y) < DePostesM) || vias.Any(q => Lejos(q, aqui) < deOtra) || cosas.Any(r => r.Distancia(aqui, aqui) < DeCosasM)) return null;
                return new Senal { Tramo = v, Metros = m, Directo = p.Directo, Alta = alta, ALaIzquierda = izquierda, Via = via, Pie = pie };
            }
            /// <summary>Si no tiene otra vía al lado, a menos de tres filas.</summary>
            public bool Sola(Paso p, double metros) { var via = Punto(p, metros); return !new[] { -9, -4.5, 4.5, 9 }.Select(l => via.Mover(l, 0)).Any(q => vias.Any(v => Lejos(v, (q.X, -q.Z)) < 2.3)); }
            Postura Punto(Paso p, double metros) { if (!ejes.TryGetValue(p, out var e)) ejes.Add(p, e = Eje.De(red, new[] { p }, 0)); return e.Item1.En(e.Item2 + metros); }
            // Dentro de un túnel no se ven, y en un puente no caben.
            List<(double desde, double hasta)> Tapado(Tramo v) { if (!tapado.TryGetValue(v, out var r)) tapado.Add(v, r = t.Tuneles(v).Concat(t.Puentes(v)).ToList()); return r; }
            static double Lejos(((double x, double y) a, (double x, double y) b) s, (double x, double y) p)
            {
                double dx = s.b.x - s.a.x, dy = s.b.y - s.a.y, u = Math.Max(0, Math.Min(1, ((p.x - s.a.x) * dx + (p.y - s.a.y) * dy) / (dx * dx + dy * dy))), x = p.x - s.a.x - u * dx, y = p.y - s.a.y - u * dy; return Math.Sqrt(x * x + y * y);
            }
        }

        // ---- qué enseñan

        /// <summary>Lo que enseña cada una ahora, en el mismo orden, y por qué.</summary>
        public List<(Aspecto aspecto, string porque)> Ver(Patio p)
        {
            // Quién pisa cada desvío y cada cruce, y a quién le toca pasar por delante de cada señal. PorRecorrer da la vuelta a los trenes: va lo primero.
            var paraQuien = new Dictionary<Senal, Marcha>(); var esperan = new Dictionary<Senal, Viaje>();
            var acaban = new Dictionary<Marcha, Tramo>();       // la vía en la que para o da la vuelta cada tren que va solo: más allá le da igual lo que haya
            foreach (var m in p.Marchas)
            {
                if (m.Viaje == null) continue; var suyo = p.PorRecorrer(m.Viaje); if (suyo.Count == 0) continue; acaban.Add(m, suyo[suyo.Count - 1].tramo);
                foreach (var (tramo, desde, hasta) in suyo) foreach (var s in En(tramo, hasta > desde)) if (s.Metros >= Math.Min(desde, hasta) && s.Metros <= Math.Max(desde, hasta) && !paraQuien.ContainsKey(s)) paraQuien.Add(s, m);
            }
            foreach (var v in p.Viajes) if (v.Espera != null && v.quiere.Count > 0) foreach (var s in Delante(p, p.CorteDe(v.Locomotora), v.quiere)) if (!esperan.ContainsKey(s)) esperan.Add(s, v);
            var pisados = new HashSet<Nodo>(p.Cortes.SelectMany(c => c.Camino.Take(c.Camino.Count - 1)).Select(x => x.NodoFinal)); var cruces = new HashSet<Cruce>(p.Red.Definicion.Cruces.Where(p.Ocupado));

            var r = new List<(Aspecto, string)>(); var siguientes = new List<Senal>(); var cerradas = new HashSet<Senal>();
            foreach (var s in todas)
            {
                string porque = esperan.TryGetValue(s, out var v) ? $"la {p.NombreDe(v.Locomotora)} {char.ToLowerInvariant(v.Espera[0])}{v.Espera.Substring(1)}" : null; Senal otra = null; bool acaba = false;
                if (porque == null) { paraQuien.TryGetValue(s, out var m); porque = Impide(p, s, m, m == null ? null : acaban[m], pisados, cruces, out otra, out acaba); }
                if (porque != null) cerradas.Add(s); siguientes.Add(otra); r.Add((porque != null ? Aspecto.Cerrada : s.Alta && acaba ? Aspecto.Precaucion : Aspecto.Abierta, porque ?? (s.Alta && acaba ? "la vía se acaba más adelante" : null)));
            }
            for (int i = 0; i < r.Count; i++) if (todas[i].Alta && r[i].Item1 == Aspecto.Abierta && siguientes[i] != null && cerradas.Contains(siguientes[i])) r[i] = (Aspecto.Precaucion, "la siguiente está cerrada");
            return r;
        }

        IEnumerable<Senal> En(Tramo t, bool directo) => deVia.TryGetValue((t, directo), out var l) ? l : Enumerable.Empty<Senal>();

        // Las señales que tiene delante un tren que espera, por el lado por el que quiere salir.
        IEnumerable<Senal> Delante(Patio p, Corte tren, HashSet<IReservable> quiere)
        {
            double cola = tren.InicioM, cabeza = tren.LargoCamino - cola - tren.LongitudM;
            foreach (var (paso, falta) in new[] { (tren.Camino[tren.Camino.Count - 1], cabeza), (tren.Camino[0].Inverso, cola) })
                if (p.Red.Salidas(paso).Any(x => quiere.Contains(x.Tramo)) && En(paso.Tramo, paso.Directo).FirstOrDefault(s => s.DesdeElPrincipio >= paso.Tramo.LongitudM - falta - Corte.Eps) is Senal suya) yield return suya;
        }

        // Lo que no deja pasar de una señal hasta la siguiente con las agujas como están, o null. «Suya» es del que va a pasar por ella: a él no le estorba lo que ha reservado, ni lo que haya más allá de la vía en la que acaba.
        string Impide(Patio p, Senal s, Marcha suya, Tramo hasta, HashSet<Nodo> pisados, HashSet<Cruce> cruces, out Senal otra, out bool acaba)
        {
            otra = null; acaba = false; var paso = s.Paso; double desde = s.DesdeElPrincipio;
            for (int i = 0; i < 40; i++)
            {
                otra = En(paso.Tramo, paso.Directo).FirstOrDefault(x => x != s && x.DesdeElPrincipio > desde);
                foreach (var (x, metros, _) in paso.Cruces)
                {
                    if (metros < desde) continue; if (otra != null && metros > otra.DesdeElPrincipio) break;
                    if (p.Marchas.FirstOrDefault(m => m != suya && m.Reserva(x)) is Marcha cruza) return $"por el cruce va a pasar la {p.NombreDe(cruza.Locomotora)}"; if (cruces.Contains(x)) return "hay algo encima del cruce";
                }
                if (otra != null || paso.Tramo == hasta) return null;
                var n = paso.NodoFinal; if (n.Tipo == TipoNodo.Desvio && pisados.Contains(n)) return "hay algo encima de la aguja";
                if (!p.Red.Siguiente(paso, out var sigue, out var motivo)) { acaba = motivo == Motivo.Topera; return motivo == Motivo.AgujaEnContra ? "la aguja está puesta para la otra vía" : null; }
                paso = sigue; desde = double.MinValue; if (paso.Tramo == s.Tramo) return null;
                if (p.Marchas.FirstOrDefault(m => m != suya && m.Reserva(paso.Tramo)) is Marcha viene) return $"por ahí pasa la {p.NombreDe(viene.Locomotora)}";
            }
            return null;
        }
    }
}
