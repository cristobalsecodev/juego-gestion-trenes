using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>Las señales: dónde las pone el juego, qué enseñan en cada momento y por qué.</summary>
    public class PruebasSenales
    {
        static Trazado Bien(Trazado.Cambio c) { Assert.That(c.Error, Is.Null); return c.Resultado; }
        static Trazado Ancho() => Datos.Trazado(2).ConTerreno(new Trazado.Terreno { XMin = -180, XMax = 102, FilaMin = -140, FilaMax = 140 });
        static Partida Nueva(Trazado t = null, Mundo mundo = null)
        {
            var p = Partida.Nueva(Datos.Catalogo, Datos.Trazado(2), 11, mundo: mundo); foreach (var c in p.Patio.Cortes.ToList()) if (!c.Vehiculos.Contains(p.Maniobras)) p.Patio.Quitar(c);
            if (t != null) Assert.That(p.Construir(t), Is.Null); return p;
        }
        static Tramo Via(Partida p, string nombre) => p.Patio.Red.Definicion.Tramos.Single(t => t.Nombre == nombre);
        static Vehiculo Loco(Partida p, string id, string via, double desde, params string[] vagones) { var l = Datos.Loco(id, "renfe_333", false); p.Patio.Colocar(new[] { l }.Concat(vagones.Select(v => Datos.Vagon(v))), Via(p, via).Id, desde); return l; }
        static Senal De(Partida p, string via, bool directo) => p.Senales.Todas.Single(s => s.Tramo.Nombre == via && s.Directo == directo);
        static (Aspecto aspecto, string porque) Ve(Partida p, Senal s) => p.Senales.Ver(p.Patio)[p.Senales.Todas.ToList().IndexOf(s)];
        static double AlFinal(Senal s) => s.Directo ? s.Tramo.LongitudM - s.Metros : s.Metros;
        static double Lejos(double x, double y, (double x, double y) a, (double x, double y) b) { double dx = b.x - a.x, dy = b.y - a.y, u = Math.Max(0, Math.Min(1, ((x - a.x) * dx + (y - a.y) * dy) / (dx * dx + dy * dy))); return Math.Sqrt(Math.Pow(x - a.x - u * dx, 2) + Math.Pow(y - a.y - u * dy, 2)); }

        /// <summary>Deja pasar el tiempo. Ningún tren que va solo pasa por delante de una señal cerrada, y al que espera a otro para salir no se la abren.</summary>
        static void Pasar(Partida p, Conductor c, Func<bool> hasta, Action cadaVez = null, double maximo = 1500)
        {
            // La primera que tiene delante cada uno, y lo que le falta.
            Dictionary<Viaje, (Senal s, double falta)> Delante() => p.Patio.Viajes.Select(v =>
            {
                double s = 0; foreach (var (t, a, b) in p.Patio.PorRecorrer(v)) { var suyas = p.Senales.Todas.Where(x => x.Tramo == t && x.Directo == b > a && (x.Metros - a) * (x.Metros - b) <= 0).OrderBy(x => Math.Abs(x.Metros - a)).ToList(); if (suyas.Count > 0) return (v, suyas[0], s + Math.Abs(suyas[0].Metros - a)); s += Math.Abs(b - a); }
                return (v, (Senal)null, 0.0);
            }).Where(x => x.Item2 != null).ToDictionary(x => x.v, x => (x.Item2, x.Item3));
            for (double t = 0; ; t += 0.05)
            {
                if (hasta()) return; Assert.That(t, Is.LessThan(maximo), "no acaba: " + string.Join(" | ", p.Patio.Viajes.Select(v => $"{v.Locomotora.Id} a {v.Donde}, {v.Espera}")));
                c.Mandar(p); var antes = Delante(); var cerca = antes.Where(x => x.Value.falta < 2).ToList(); var veian = cerca.Count > 0 ? p.Senales.Ver(p.Patio) : null; p.Avanzar(0.05); var ahora = Delante();
                foreach (var x in cerca) if (!(ahora.TryGetValue(x.Key, out var y) && y.s == x.Value.s) && p.Patio.EnMarcha(p.Patio.CorteDe(x.Key.Locomotora))) { var (aspecto, porque) = veian[p.Senales.Todas.ToList().IndexOf(x.Value.s)]; Assert.That(aspecto, Is.Not.EqualTo(Aspecto.Cerrada), $"{x.Key.Locomotora.Id} pasa la de {x.Value.s.Tramo.Nombre}: {porque}"); }
                cadaVez?.Invoke();
            }
        }

        // ---- dónde están

        [Test]
        public void Hay_una_antes_de_cada_desvio_en_las_vias_donde_se_puede_esperar()
        {
            var p = Nueva(); var red = p.Patio.Red; var todas = p.Senales.Todas;
            foreach (var v in red.Definicion.Tramos) foreach (bool directo in new[] { true, false })
            {
                string punta = v.Id + (directo ? ".B" : ".A"); var fin = red.Definicion.Nodos.Single(q => q.Tronco == punta || q.Recta == punta || q.Desviada == punta); int n = todas.Count(s => s.Tramo == v && s.Directo == directo);
                Assert.That(n, Is.EqualTo(fin.Tipo == TipoNodo.Desvio && v.LongitudM > 70 ? 1 : 0), $"{v.Nombre ?? v.Id} {directo}");
            }
            foreach (var s in todas) { Assert.That(AlFinal(s), Is.InRange(19, 40), s.Tramo.Nombre); Assert.That(s.Via.Relativa(s.Pie).derecha, Is.EqualTo((s.ALaIzquierda ? -1 : 1) * (s.Alta ? 2.832 : 2.25)).Within(1e-6)); }
            // Las altas, donde la vía llega sola desde lejos.
            Assert.That(todas.Where(s => s.Alta).Select(s => s.Tramo.Nombre), Is.EquivalentTo(new[] { "Mango", "Línea" }));
        }

        [Test]
        public void Miran_hacia_el_tren_al_que_mandan()
        {
            var p = Nueva(); Assert.That(De(p, "Mango", true).Via.Rumbo, Is.EqualTo(90).Within(0.1)); Assert.That(De(p, "Vía 3", false).Via.Rumbo, Is.EqualTo(-90).Within(0.1));
            var s = De(p, "Línea", false); Assert.That(s.Pie.Z, Is.GreaterThan(s.Via.Z), "yendo a la izquierda del plano, la derecha es arriba"); Assert.That(s.Postura.X, Is.EqualTo(s.Via.X));
        }

        /// <summary>Una playa con edificios, en cada dirección: las mismas señales, sin estorbar a nada.</summary>
        [Test]
        public void No_estorban_a_nada_en_ninguna_direccion([Range(0, 11)] int malla)
        {
            var (x, f) = Malla.Cerca(malla, -1100, 0); Trazado Playa(int m)
            {
                var (a, b) = Malla.Cerca(m, -1100, 0); var q = Bien(Ancho().Tender(a - 22, b, a + 22, b, true)); q = Bien(q.Tender(a - 17, b, a + 13, b + 2, true)); q = Bien(q.Tender(a - 10, b + 2, a + 10, b + 5, false));
                return Bien(Bien(q.PonerObjeto("silo_grano", a - 20, b, true)).PonerObjeto("estacion_pueblo", a + 4, b, true));
            }
            var t = Playa(malla); var red = new Red(t.Compilar()); var suyas = new Senales(t, red).Todas; string Como(Senal s) => $"{s.Tramo.LongitudM:0.0} {s.Directo} {s.Metros:0.0} {s.Alta} {s.ALaIzquierda}";
            var recta = Playa(0); Assert.That(suyas.Select(Como), Is.EquivalentTo(new Senales(recta, new Red(recta.Compilar())).Todas.Select(Como))); Assert.That(suyas.Count(s => Malla.De(s.Tramo.Piezas[0].X) == malla), Is.GreaterThan(4));
            var postes = Montaje.Catenaria(t).Where(q => q.Modelo.Contains("Poste_")).Select(q => q.Postura.Mover(3.2, 0)).ToList();
            foreach (var s in suyas)
            {
                foreach (var z in t.Piezas) for (int i = 0; i + 1 < z.Esquinas.Count(); i++) Assert.That(Lejos(s.Pie.X, -s.Pie.Z, z.Esquinas.ElementAt(i), z.Esquinas.ElementAt(i + 1)), Is.GreaterThan(1.73), Como(s) + " en la vía");
                foreach (var o in t.Objetos) foreach (var h in t.Huella(o).Concat(t.SueloDeAnden(o) is Rectangulo r ? new[] { r } : new Rectangulo[0])) Assert.That(h.Distancia((s.Pie.X, -s.Pie.Z), (s.Pie.X, -s.Pie.Z)), Is.GreaterThan(0.6), Como(s) + " en " + o.Tipo);
                Assert.That(postes.Any(q => Math.Abs(q.X - s.Pie.X) + Math.Abs(q.Z - s.Pie.Z) < 1), Is.False, "en un poste"); Assert.That(suyas.Count(o => Math.Abs(o.Pie.X - s.Pie.X) + Math.Abs(o.Pie.Z - s.Pie.Z) < 1), Is.EqualTo(1));
            }
        }

        [Test]
        public void Un_cruce_tiene_las_suyas_en_las_dos_vias_y_en_los_dos_sentidos()
        {
            var t = Bien(Bien(Ancho().Tender(-150, -60, -20, -60, false)).Unir(-100, -90, -60, -30, false)); var red = new Red(t.Compilar()); var x = red.Definicion.Cruces.Single(); var suyas = new Senales(t, red).Todas.Where(s => s.Tramo.Piezas[0].Fila < -20).ToList();
            Assert.That(suyas.Count, Is.EqualTo(4)); foreach (var via in new[] { x.Una, x.Otra }) foreach (bool directo in new[] { true, false })
            {
                var (tramo, metros) = via.Single(); var s = suyas.Single(q => q.Tramo == tramo && q.Directo == directo); Assert.That((metros - s.Metros) * (directo ? 1 : -1) - x.MargenM, Is.InRange(2, 9), "justo antes, donde espera el tren");
            }
        }

        [Test]
        public void Entre_dos_cruces_muy_juntos_no_hay_ninguna()
        {
            // Una curva que corta dos vías, a pocas o a muchas filas una de otra.
            int EnLaCurva(int separa) { var t = Bien(Bien(Ancho().Tender(-150, -60, -20, -60, false)).Tender(-150, -60 + separa, -20, -60 + separa, false)); t = Bien(t.Unir(-100, -90, -60, -30, false)); var red = new Red(t.Compilar()); Assert.That(red.Definicion.Cruces.Count, Is.EqualTo(2)); return new Senales(t, red).Todas.Count(s => s.Tramo.Piezas[0].Curva != null); }
            Assert.That(EnLaCurva(1), Is.EqualTo(2)); Assert.That(EnLaCurva(20), Is.EqualTo(4));
        }

        [Test]
        public void Ni_en_un_tunel_ni_en_un_puente_ni_en_alto()
        {
            // Un río justo donde iría la señal, y un monte. Entonces va más atrás, a cielo abierto, o no va.
            var monte = new Relieve { Escarpado = 50, Montes = { new Monte { X = -1200, Y = -500, HastaX = -1200, HastaY = 500, AnchoM = 60, AltoM = 60 } } }; int puestas = 0;
            for (int d = 0; d < 6; d++)
            {
                var t = Bien(Partida.Nueva(Datos.Catalogo, Ancho(), 1, mundo: new Mundo { Tamano = "pequeno", Semilla = "1", Relieve = monte }).Trazado.Tender(-150, -60, -20, -60, false)); t = Bien(t.Tender(-90 + 3 * d, -60, -70 + 3 * d, -62, false)); var red = new Red(t.Compilar()); Assert.That(red.Definicion.Tramos.SelectMany(t.Tuneles), Is.Not.Empty);
                foreach (var s in new Senales(t, red).Todas) { if (s.Tramo.Piezas[0].Fila < -20) puestas++; Assert.That(t.Tuneles(s.Tramo).Concat(t.Puentes(s.Tramo)).Any(q => s.Metros > q.desde - 2 && s.Metros < q.hasta + 2), Is.False, $"{d}"); Assert.That(s.Tramo.AlzadoEn(s.Metros), Is.LessThan(0.1)); }
            }
            Assert.That(puestas, Is.GreaterThan(6));
        }

        [Test]
        public void Al_construir_se_ponen_las_nuevas()
        {
            var p = Nueva(); int antes = p.Senales.Todas.Count; Assert.That(p.Senales, Is.SameAs(p.Senales)); Assert.That(p.Construir(Bien(p.Trazado.Tender(35, 0, 50, 2, false))), Is.Null); Assert.That(p.Senales.Todas.Count, Is.EqualTo(antes + 1)); Assert.That(p.Senales.Ver(p.Patio).Count, Is.EqualTo(antes + 1));
        }

        // ---- qué enseñan

        [Test]
        public void La_aguja_abre_una_y_cierra_la_otra()
        {
            var p = Nueva(); var uno = De(p, "Vía 1", false); var dos = De(p, "Vía 2", false); var d1 = p.Patio.Red.Nodos["d1"]; var d2 = p.Patio.Red.Nodos["d2"]; p.Patio.PonerAguja(d1.Id, false); p.Patio.PonerAguja(d2.Id, false);
            bool aDos = false; void Mira() { Assert.That(Ve(p, uno).aspecto, Is.EqualTo(aDos ? Aspecto.Cerrada : Aspecto.Abierta)); Assert.That(Ve(p, uno).porque, aDos ? Does.Contain("aguja") : Is.Null); }
            Mira(); Assert.That(Ve(p, dos).aspecto, Is.EqualTo(Aspecto.Cerrada)); p.Patio.PonerAguja(d1.Id, true); aDos = true; Mira(); Assert.That(new[] { false, true }.Any(x => p.Patio.PonerAguja(d2.Id, x) && Ve(p, dos).aspecto == Aspecto.Abierta));
        }

        [Test]
        public void Un_vagon_encima_de_la_aguja_la_cierra_y_uno_parado_mas_alla_no()
        {
            var p = Nueva(); var s = De(p, "Mango", true); p.Patio.PonerAguja("d1", false); Assert.That(Ve(p, s).aspecto, Is.Not.EqualTo(Aspecto.Cerrada));
            p.Patio.Colocar(new[] { Datos.Vagon("lejos") }, "v1", 40); Assert.That(Ve(p, s).aspecto, Is.Not.EqualTo(Aspecto.Cerrada), "se entra a enganchar"); var mango = Via(p, "Mango"); var l = Datos.Loco("L", "renfe_333", false); p.Patio.Quitar(p.Patio.CorteDe(p.Maniobras));
            p.Patio.Colocar(new[] { l }, mango.Id, mango.LongitudM - l.LongitudM - 1); p.Patio.Conducir(l); var c = new Conductor { VelocidadKmh = 5, Hacia = 1, Ayuda = false }; for (int i = 0; i < 2000 && p.Patio.CorteDe(l).Camino.Count < 2; i++) { c.Mandar(p); p.Avanzar(0.05); }
            Assert.That(p.Patio.CorteDe(l).Camino.Count, Is.EqualTo(2)); Assert.That(Ve(p, s), Is.EqualTo((Aspecto.Cerrada, "hay algo encima de la aguja")));
        }

        [Test]
        public void Las_altas_avisan_de_que_la_siguiente_esta_cerrada_o_de_que_se_acaba_la_via()
        {
            // De la línea al apartadero, que acaba en topera; y a la vía 1, donde lo siguiente es la salida hacia el mango.
            var p = Nueva(); var s = De(p, "Línea", false); var uno = De(p, "Vía 1", false); foreach (var d in new[] { "d1", "d5", "d6" }) p.Patio.PonerAguja(d, false); Assert.That(Ve(p, s).aspecto, Is.EqualTo(Aspecto.Abierta)); Assert.That(Ve(p, uno).aspecto, Is.EqualTo(Aspecto.Abierta), "una baja no avisa del final");
            p.Patio.PonerAguja("d1", true); Assert.That(Ve(p, s), Is.EqualTo((Aspecto.Precaucion, "la siguiente está cerrada"))); p.Patio.PonerAguja("d6", true); Assert.That(Ve(p, s), Is.EqualTo((Aspecto.Precaucion, "la vía se acaba más adelante")));
        }

        [Test]
        public void Se_abre_para_el_tren_que_va_a_pasar_se_cierra_detras_y_no_deja_salir_a_los_demas()
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; var suya = De(p, "Mango", true); var otra = De(p, "Vía 2", false); Assert.That(c.Enviar(p, p.Maniobras, "v2", AlLlegar.Parar), Is.Null); bool abierta = false, detras = false;
            Pasar(p, c, () => !p.Patio.Viajes.Any(), () =>
            {
                var v = p.Patio.Viajes.FirstOrDefault(); if (v == null || !p.Patio.PorRecorrer(v).Any()) return; bool delante = p.Patio.PorRecorrer(v).Any(x => x.tramo == suya.Tramo && x.desde <= suya.Metros); var ve = Ve(p, suya);
                if (delante) { abierta = true; Assert.That(ve.aspecto, Is.Not.EqualTo(Aspecto.Cerrada), ve.porque); } else if (!p.Patio.CorteDe(p.Maniobras).Ocupacion().All(o => o.tramo.Id == "v2")) { detras = true; Assert.That(ve.aspecto, Is.EqualTo(Aspecto.Cerrada)); Assert.That(ve.porque, Does.Contain("310").Or.Contain("encima")); }
                if (delante) Assert.That(Ve(p, otra).porque, Does.Contain("por ahí pasa la Renfe 310"), "viene hacia ella");
            });
            Assert.That(abierta && detras); Assert.That(Ve(p, otra).aspecto, Is.EqualTo(Aspecto.Abierta), "ha llegado y por ahí se sale");
        }

        [Test]
        public void El_que_espera_a_otro_la_tiene_cerrada_delante_y_dice_a_quien_espera()
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; p.Patio.Quitar(p.Patio.CorteDe(p.Maniobras)); var a = Loco(p, "A", "Vía 2", 100); var b = Loco(p, "B", "Vía 3", 100); p.Patio.Colocar(new[] { Datos.Vagon("tapon") }, "cabecera", 5); var suya = De(p, "Vía 3", false); int vistas = 0;
            Assert.That(c.Enviar(p, a, "v4", AlLlegar.Parar), Is.Null); Assert.That(c.Enviar(p, b, "v5", AlLlegar.Parar), Is.Null);
            Pasar(p, c, () => !p.Patio.Viajes.Any(), () =>
            {
                var v = p.Patio.Viajes.FirstOrDefault(x => x.Locomotora == b); if (v?.Espera == null) return; vistas++; var ve = Ve(p, suya); Assert.That(ve.aspecto, Is.EqualTo(Aspecto.Cerrada)); Assert.That(ve.porque, Does.StartWith("la " + p.Patio.NombreDe(b) + " espera a que pase la"));
            });
            Assert.That(vistas, Is.GreaterThan(20));
        }

        [Test]
        public void En_un_cruce_esta_abierta_para_uno_y_cerrada_para_el_otro()
        {
            var t = Bien(Bien(Ancho().Tender(-150, -60, -20, -60, false)).Unir(-100, -90, -60, -30, false)); t = Bien(Bien(t.Tender(-120, -90, -100, -90, false)).Tender(-60, -30, -30, -30, false));
            t = Bien(Bien(Bien(t.Renombrar(new Pieza(-140, -60, 0), "Recta")).Renombrar(new Pieza(-110, -90, 0), "Arriba")).Renombrar(new Pieza(-50, -30, 0), "Abajo")); var p = Nueva(t); var x = p.Patio.Red.Definicion.Cruces.Single(); var c = new Conductor { VelocidadKmh = 30 };
            Senal Del(IReadOnlyList<(Tramo tramo, double metros)> via) => p.Senales.Todas.Single(s => s.Tramo == via.Single().tramo && s.Directo); var recta = Del(x.Una.Single().tramo.Nombre == "Recta" ? x.Una : x.Otra); var curva = Del(x.Una.Single().tramo.Nombre == "Recta" ? x.Otra : x.Una);
            Assert.That(Ve(p, recta).aspecto, Is.Not.EqualTo(Aspecto.Cerrada)); double hasta = x.Una.Concat(x.Otra).Single(q => q.tramo.Nombre == "Recta").metros;
            p.Patio.Colocar(new[] { Datos.Vagon("encima") }, Via(p, "Recta").Id, hasta - 6); foreach (var s in new[] { recta, curva }) Assert.That(Ve(p, s), Is.EqualTo((Aspecto.Cerrada, "hay algo encima del cruce"))); p.Patio.Quitar(p.Patio.Cortes.Single(k => k.Vehiculos[0].Id == "encima"));

            var a = Loco(p, "A", "Arriba", 5, "1", "2", "3", "4"); Assert.That(c.Enviar(p, a, Via(p, "Abajo").Id, AlLlegar.Parar), Is.Null); bool pasa = false;
            Pasar(p, c, () => !p.Patio.Viajes.Any(), () => { if (p.Patio.ReservadoPor(x) != a || !p.Patio.PorRecorrer(p.Patio.Viajes.Single()).Any(q => q.tramo == curva.Tramo && q.desde <= curva.Metros)) return; pasa = true; Assert.That(Ve(p, curva).aspecto, Is.Not.EqualTo(Aspecto.Cerrada)); Assert.That(Ve(p, recta).porque, Does.Contain("por el cruce va a pasar la")); });
            Assert.That(pasa); Assert.That(Ve(p, recta).aspecto, Is.Not.EqualTo(Aspecto.Cerrada), "ya ha pasado");
        }

        /// <summary>Tres trenes dando vueltas por la playa. En «Pasar» se mira que ninguno pase una señal cerrada.</summary>
        [Test]
        public void Nadie_pasa_una_cerrada([Range(0, 3)] int cual)
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; var azar = new Random(cual); var l = new[] { p.Maniobras, Loco(p, "A", "Vía 2", 150, "a1"), Loco(p, "B", "Línea", 150, "b1", "b2") }; var vias = new[] { "v1", "v2", "v3", "v4", "v5", "v6", "linea" }; int viajes = 0; double t = 0;
            Pasar(p, c, () => t > 600, () => { t += 0.05; foreach (var x in l) if (!p.Patio.Viajes.Any(v => v.Locomotora == x) && azar.Next(100) == 0 && c.Enviar(p, x, vias[azar.Next(vias.Length)], AlLlegar.Parar) == null) viajes++; }); Assert.That(viajes, Is.GreaterThan(8));
        }

        [Test]
        public void El_que_va_solo_se_para_antes_de_la_suya([Values("v1", "v3", "v6")] string via)
        {
            var p = Nueva(); var c = new Conductor { VelocidadKmh = 30 }; var l = p.Maniobras; Assert.That(c.Enviar(p, l, via, AlLlegar.Parar), Is.Null); Pasar(p, c, () => !p.Patio.Viajes.Any()); var o = p.Patio.CorteDe(l).Ocupacion().Single(); Assert.That(o.tramo.Id, Is.EqualTo(via));
            foreach (var s in p.Senales.Todas.Where(s => s.Tramo == o.tramo)) Assert.That(s.Directo ? o.hasta <= s.Metros : o.desde >= s.Metros, $"{o.desde:0}-{o.hasta:0} y la señal en {s.Metros:0}");
        }
    }
}
