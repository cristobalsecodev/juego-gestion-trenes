using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>Los trenes cuyos coches comparten bogie, como el AVE y el Talgo, y los que por su largo o por ir enteros se salen de lo normal.</summary>
    public class PruebasArticulados
    {
        static readonly Catalogo Cat = Datos.Catalogo;
        static readonly string[] Articulados = { "md_electrico", "civia", "ave_100", "ave_102", "avlo", "alvia", "talgo" };
        static List<Vehiculo> Tren(string id, bool girado = false)
        {
            var f = Cat.TrenesViajeros.First(x => x.Id == id); int n = 0;
            return new[] { Vehiculo.Nueva("V", f.Unidad != null ? Cat.Unidades[f.Unidad] : Cat.Locomotoras[f.Locomotora], false, girado) }.Concat(f.Coches.Select(c => Vehiculo.SinCarga("V" + ++n, Cat.Remolque(c), girado))).ToList();
        }
        static Trazado Bien(Trazado.Cambio c) { Assert.That(c.Error, Is.Null); return c.Resultado; }
        static double Lejos(Postura a, Postura b) => Math.Sqrt((a.X - b.X) * (a.X - b.X) + (a.Z - b.Z) * (a.Z - b.Z));

        /// <summary>De uno a otro coche hay un solo bogie, y es el que trae uno de los dos modelos.</summary>
        [Test]
        public void Cada_articulacion_tiene_un_bogie([ValueSource(nameof(Articulados))] string id)
        {
            var coches = Tren(id).Single(v => v.Coches != null).Coches; bool Trae(CocheDeUnidad c, int cual) => c.Ficha.Bogies == null || c.Ficha.Bogies.Contains(cual);
            Assert.That(coches.Count, Is.GreaterThanOrEqualTo(5)); Assert.That(Trae(coches[0], 1) && Trae(coches[coches.Count - 1], 1), "las dos puntas llevan el suyo"); int compartidos = 0;
            for (int i = 1; i < coches.Count; i++)
            {
                var (a, b) = (coches[i - 1], coches[i]); int deA = a.Girado ? 1 : 2, deB = b.Girado ? 2 : 1; double Sobra(CocheDeUnidad c, int cual) => (cual == 1 ? c.Ficha.Enganche1M : c.Ficha.Enganche2M) - c.Ficha.DistanciaPivotesM.Value / 2;
                bool junto = Sobra(a, deA) < 0.01 && Sobra(b, deB) < 0.01; int hay = (Trae(a, deA) ? 1 : 0) + (Trae(b, deB) ? 1 : 0); Assert.That(hay, Is.EqualTo(junto ? 1 : 2), $"{id}, entre el coche {i} y el {i + 1}"); if (junto) compartidos++;
            }
            Assert.That(compartidos, Is.GreaterThanOrEqualTo(4));
        }

        // Los dos coches de una articulación se apoyan en el mismo punto, y ninguno se tuerce demasiado respecto al otro. Devuelve lo que más.
        static double Juntos(Red red, Corte tren)
        {
            double mayor = 0; var (vehiculo, puestos) = Colocacion.De(red, tren).Single(x => x.vehiculo.Coches != null);
            // Dónde queda en el suelo el sitio de un bogie.
            Postura EnSuelo(CuerpoColocado c, bool elDeDelante) { var (derecha, avance, giro) = c.Bogies[elDeDelante != c.Cuerpo.Girado ? 0 : 1]; double r = c.Postura.Rumbo * Math.PI / 180; return new Postura(c.Postura.X + avance * Math.Sin(r) + derecha * Math.Cos(r), c.Postura.Z + avance * Math.Cos(r) - derecha * Math.Sin(r), c.Postura.Rumbo + giro); }
            for (int i = 1; i < puestos.Count; i++)
            {
                var (a, b) = (puestos[i - 1], puestos[i]); bool junto = Math.Abs(a.Cuerpo.CentroM - b.Cuerpo.CentroM - a.Cuerpo.DelanteM - b.Cuerpo.DelanteM) < 0.02; double hay = Lejos(EnSuelo(a, false), EnSuelo(b, true));
                if (junto) Assert.That(hay, Is.LessThan(0.02), $"{vehiculo.FichaId}, coches {i} y {i + 1}, {tren}"); else Assert.That(hay, Is.InRange(3, 9), $"{vehiculo.FichaId}, coches {i} y {i + 1}, {tren}");
                double giro = Math.Abs(Postura.Normal(a.Postura.Rumbo - b.Postura.Rumbo + (a.Cuerpo.Girado != b.Cuerpo.Girado ? 180 : 0))); giro = Math.Min(giro, 360 - giro); mayor = Math.Max(mayor, giro); Assert.That(giro, Is.LessThan(8), $"{vehiculo.FichaId}, coches {i} y {i + 1}, {tren}");
            }
            return mayor;
        }

        [Test]
        public void En_una_curva_no_se_despegan([ValueSource(nameof(Articulados))] string id, [Values] bool girado)
        {
            var t = Bien(Bien(Datos.Trazado(2).ConTerreno(new Trazado.Terreno { XMin = -120, XMax = 102, FilaMin = -90, FilaMax = 100 }).Tender(-80, -40, -60, -40, false)).Tender(-80, -39, -60, -39, false)); var red = new Red(Bien(t.Unir(-80, -40, -80, -39, false)).Compilar());
            var via = red.Tramos["c1"]; var tren = Tren(id, girado); double giro = 0, largo = tren.Sum(v => v.LongitudM); for (double s = 0; s < via.LongitudM - largo; s += 7.3) { var p = new Patio(red); p.Colocar(tren, via.Id, s); giro = Math.Max(giro, Juntos(red, p.Cortes.Single())); }
            Assert.That(giro, Is.GreaterThan(3), "ha pasado por la curva"); TestContext.WriteLine($"{id}: {giro:0.0}° como mucho entre dos coches");
        }

        /// <summary>Un tren de 200 m entra por la línea, llega a una vía, vuelve y se va, con lo que haya en la playa al empezar.</summary>
        [Test]
        public void El_mas_largo_entra_en_la_playa_y_sale([Values("ave_100", "avlo", "talgo")] string id, [Values(1, 2)] int playa)
        {
            var p = Partida.Nueva(Cat, Datos.Trazado(playa), 3); Assert.That(p.PedirTrenDeViajeros(id)); var tren = p.Esperan.Last(); Assert.That(p.DarEntrada(tren.Numero), Is.Null); var l = tren.Vehiculos[0]; var c = new Conductor { VelocidadKmh = 30 };
            Assert.That(c.Enviar(p, l, "v2", AlLlegar.Parar), Is.Null); Pasar(p, c, l); Assert.That(p.Patio.CorteDe(l).Camino.Single().Tramo.Id, Is.EqualTo("v2")); Assert.That(c.AvisoMal, Is.False, c.Aviso);
            var q = Partida.Cargar(Cat, p.Guardar()); Assert.That(q.Guardar(), Is.EqualTo(p.Guardar())); Assert.That(q.Patio.Vehiculos.Select(v => (v.FichaId, v.LongitudM)), Is.EqualTo(p.Patio.Vehiculos.Select(v => (v.FichaId, v.LongitudM))));
            Assert.That(c.Enviar(p, l, "linea", AlLlegar.Parar), Is.Null); Pasar(p, c, l); Assert.That(p.Patio.Conducir(l)); Assert.That(p.DarSalida(), Is.Empty); Assert.That(p.Patio.Vehiculos.Contains(l), Is.False);
        }
        static void Pasar(Partida p, Conductor c, Vehiculo suyo)
        {
            for (double t = 0; p.Patio.Viajes.Any(); t += 0.05) { Assert.That(t, Is.LessThan(900), string.Join(" | ", p.Patio.Viajes.Select(v => v.Espera))); c.Mandar(p); Assert.That(p.Avanzar(0.05).Select(e => e.Tipo), Has.None.EqualTo(TipoEvento.ChoqueTopera).And.None.EqualTo(TipoEvento.EngancheBrusco)); if ((int)(t / 0.05) % 20 == 0) Juntos(p.Patio.Red, p.Patio.CorteDe(suyo)); }
        }

        // ---- el Talgo, que lo lleva una locomotora

        [Test]
        public void El_Talgo_se_engancha_y_se_suelta_entero()
        {
            var tren = Tren("talgo"); Assert.That(tren.Count, Is.EqualTo(2)); var rama = tren[1]; Assert.That(rama.EsRama && rama.EsCoche && !rama.Vacio && rama.Plazas > 100); Assert.That(Cat.Coches.Values.Any(c => c.EsRama), Is.False);
            var p = Partida.Nueva(Cat, Datos.Trazado(1), 1); foreach (var x in p.Patio.Cortes.ToList()) p.Patio.Quitar(x); p.Patio.Colocar(tren, "v1", 100); Assert.That(p.Patio.Desenganchar(tren[0], rama)); Assert.That(p.Patio.CorteDe(rama).Vehiculos.Single(), Is.EqualTo(rama));
            Assert.That(Colocacion.Cuerpos(rama).Count, Is.EqualTo(7)); Assert.That(Partida.Cargar(Cat, p.Guardar()).Patio.Vehiculos.Single(v => v.Id == rama.Id).Coches.Count, Is.EqualTo(7));
        }

        /// <summary>Una rama en la playa no vale para ningún pedido, ni hace que lleguen menos coches; y el tren que la lleva se va sin preguntar.</summary>
        [Test]
        public void El_Talgo_no_es_para_los_pedidos([Range(1, 8)] int semilla)
        {
            var p = Partida.Nueva(Cat, Datos.Trazado(1), (ulong)semilla, pedidosCumplidos: 2); Assert.That(p.Pedido.DeViajeros); var tren = Tren("talgo"); var rama = tren[1]; Assert.That(p.Pedido.Lineas.Any(x => x.Vale(rama)), Is.False);
            Assert.That(p.Pedido.Revisar(tren, Cat), Has.Some.Contains("Talgo").And.None.Contains("rama")); Assert.That(new Pedido { Lineas = { new LineaPedido { Mercancia = "carbon", Cantidad = 1 } } }.Revisar(tren, Cat), Has.Some.Contains("coches de viajeros"));
            foreach (var x in p.Patio.Cortes.Where(x => x.Ocupacion().Any(o => o.tramo.Id == "linea")).ToList()) p.Patio.Quitar(x); p.Patio.Colocar(tren, "linea", 390 - tren.Sum(v => v.LongitudM)); Assert.That(p.Patio.Conducir(tren[0])); Assert.That(p.DarSalida(), Is.Empty); Assert.That(p.RevisionesFallidas, Is.Zero); Assert.That(p.PedidosCumplidos, Is.EqualTo(2));
            // Suelta en la playa mientras se prepara un pedido de viajeros: llegan los mismos coches que si no estuviera.
            Partida Con(bool talgo)
            {
                var q = Partida.Nueva(Cat, Datos.Trazado(1), (ulong)semilla, pedidosCumplidos: 1); foreach (var x in q.Patio.Cortes.ToList()) q.Patio.Quitar(x); if (talgo) q.Patio.Colocar(new[] { rama }, "v3", 5);
                var bien = q.Pedido.Lineas.SelectMany((x, i) => Enumerable.Range(0, x.Cantidad).Select(k => Vehiculo.Nuevo($"p{i}_{k}", Cat.Vagones.Values.First(v => v.Mercancias.Contains(x.Mercancia)), x.Mercancia, x.Subtipo, 20, new string[0]))).ToList(); var l = Datos.Loco("L", "renfe_333", false);
                q.Patio.Colocar(bien.Concat(new[] { l }), "linea", 390 - l.LongitudM - bien.Sum(v => v.LongitudM)); Assert.That(q.Patio.Conducir(l)); Assert.That(q.DarSalida(), Is.Empty); return q;
            }
            var (con, sin) = (Con(true), Con(false)); Assert.That(con.Pedido.DeViajeros); Assert.That(con.Pedido.Texto(Cat), Is.EqualTo(sin.Pedido.Texto(Cat))); Assert.That(con.Esperan.Last(t => t.DeCoches).Vehiculos.Select(v => v.FichaId), Is.EqualTo(sin.Esperan.Last(t => t.DeCoches).Vehiculos.Select(v => v.FichaId)));
        }
    }
}
