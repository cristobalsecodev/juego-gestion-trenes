using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Newtonsoft.Json.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>Que lo que se dibuja está donde dicen las reglas y encaja con los modelos.</summary>
    public class PruebasEscena
    {
        static Trazado Bien(Trazado.Cambio c) { Assert.That(c.Error, Is.Null); return c.Resultado; }
        static double Lejos(Postura a, Postura b) => Math.Sqrt(Math.Pow(a.X - b.X, 2) + Math.Pow(a.Z - b.Z, 2));
        static readonly Dictionary<string, JObject> Fichas = Directory.GetFiles(Path.Combine(Datos.Carpeta, "escenario"), "*.json").Select(f => JObject.Parse(File.ReadAllText(f))).ToDictionary(f => (string)f["modelo"]);

        [Test]
        public void La_linea_central_es_la_de_las_piezas()
        {
            // De la punta de un desvío al final de la curva que lo deshace: 34,60 + 9,85 + 21,02 m, menos lo que comparten.
            var e = new Eje(new[] { (0, 0), (2, 0), (5, 1), (8, 1) });
            var f = Fichas["modelos/escenario/via/Desvio_Madera_D"]; var c = f["conexiones"].First(x => (string)x["id"] == "C"); var punta = e.En(27 - 14.25);
            var talon = punta.Mover((double)c["posicion_m"][0], (double)c["posicion_m"][2], (double)c["giro_grados"]); var mia = e.En(27 + 20.25 * Trazado.DiagonalM / 40.5);
            Assert.That(Lejos(talon, mia), Is.LessThan(0.002)); Assert.That(mia.Rumbo, Is.EqualTo(talon.Rumbo).Within(0.001));
            for (double s = 0; s < e.LargoM; s += 0.5) { var a = e.En(s); var b = e.En(s + 0.5); Assert.That(Lejos(a, b), Is.EqualTo(0.5).Within(0.001)); Assert.That(Math.Abs(Postura.Normal(a.Rumbo - b.Rumbo)), Is.LessThan(0.16)); }
            Assert.That(Lejos(e.En(e.LargoM), new Postura(108, -4.5, 90)), Is.LessThan(1e-9));
        }

        /// <summary>Las cuatro puntas de un cruce: donde cada vía está a 2,25 m de la otra.</summary>
        internal static IEnumerable<Postura> Puntas(PiezaMontada m)
        {
            int medio = m.Una.Count / 2; Assert.That(Lejos(m.Una[medio], m.Postura) + Lejos(m.Otra[medio], m.Postura), Is.LessThan(1e-3)); Assert.That(Postura.Normal(m.Otra[medio].Rumbo - m.Una[medio].Rumbo), Is.InRange(23.5, 90 + 1e-6));
            Postura En(IReadOnlyList<Postura> l, double s) { int i = Math.Min(l.Count - 2, (int)(s + medio)); double u = s + medio - i; return new Postura(l[i].X + (l[i + 1].X - l[i].X) * u, l[i].Z + (l[i + 1].Z - l[i].Z) * u, l[i].Rumbo + Postura.Normal(l[i + 1].Rumbo - l[i].Rumbo) * u); }
            foreach (var (yo, otra) in new[] { (m.Una, m.Otra), (m.Otra, m.Una) })
                foreach (int lado in new[] { -1, 1 })
                {
                    double cerca = 1, lejos = medio - 1; double Aparta(double s) { var p = En(yo, lado * s); double t = 0; for (int k = 0; k < 4; k++) t += En(otra, t).Relativa(p).avance; return Math.Abs(En(otra, t).Relativa(p).derecha); }
                    while (lejos - cerca > 1e-3) { double s = (cerca + lejos) / 2; if (Aparta(s) > 2.25) lejos = s; else cerca = s; }
                    yield return En(yo, lado * cerca).Mover(0, 0, lado > 0 ? 0 : 180);
                }
        }

        /// <summary>Cada extremo de cada pieza toca el de otra, o es el final de una vía.</summary>
        internal static void Encaja(Trazado t)
        {
            var piezas = Montaje.Via(t); var puntos = new List<(Postura p, bool curva)>();
            foreach (var m in piezas.Where(m => m.Una != null)) foreach (var p in Puntas(m)) puntos.Add((p, false));
            foreach (var m in piezas.Where(m => m.Una == null && !m.Modelo.Contains("Topera") && !m.Modelo.Contains("Final") && !m.Modelo.Contains("Motor") && !m.Modelo.Contains("Palanca")))
                foreach (var c in Fichas[m.Modelo]["conexiones"]) puntos.Add((m.Postura.Mover((double)c["posicion_m"][0], (double)c["posicion_m"][2] * m.Largo, (double)c["giro_grados"]), m.Modelo.Contains("R190")));
            int sueltos = 0; string cuales = ""; var franjas = puntos.ToLookup(o => (int)Math.Floor(o.p.X));      // para no comparar todos con todos
            foreach (var (p, _) in puntos)
            {
                int f = (int)Math.Floor(p.X); var pareja = new[] { f - 1, f, f + 1 }.SelectMany(k => franjas[k]).Where(o => Lejos(o.p, p) < 0.35 && Math.Abs(Postura.Normal(o.p.Rumbo - p.Rumbo - 180)) < 0.6).ToList();   // en un arco hecho con módulos rectos, cada uno gira medio grado respecto al anterior
                if (pareja.Count == 0) { sueltos++; cuales += $" {p.X / 13.5:0.00},{-p.Z / 4.5:0.00},{p.Rumbo:0}"; } else Assert.That(pareja.Count(o => Lejos(o.p, p) < pareja.Min(q => Lejos(q.p, p)) + 0.01), Is.EqualTo(1), $"{p.X:0.0} {p.Z:0.0}");
            }
            int finales = t.Compilar().Nodos.Count(n => n.Tipo == TipoNodo.Topera || n.Tipo == TipoNodo.Salida);
            Assert.That(sueltos, Is.EqualTo(finales), cuales);
            foreach (var m in piezas.Where(m => m.Modelo.EndsWith("_6"))) Assert.That(m.Largo, Is.EqualTo(1).Within(0.09), m.Modelo);
        }

        [Test]
        public void Las_piezas_de_la_playa_encajan() => Encaja(Datos.Trazado());

        [Test]
        public void Las_piezas_encajan_con_vias_al_azar()
        {
            var azar = new Azar(5); int hechas = 0, cruces = 0;
            for (int i = 0; i < 60; i++)
            {
                var t = Datos.Trazado();
                for (int k = 0; k < 12; k++) { int x = azar.Entre(-20, 38), f = azar.Entre(-3, 8); var c = t.Tender(x, f, x + azar.Entre(-20, 20), f + azar.Entre(-3, 3), azar.Entre(0, 1) == 0); if (c.Resultado != null) { t = c.Resultado; hechas++; } }
                Encaja(t); cruces += Montaje.Via(t).Count(m => m.Modelo.Contains("Travesia"));
                foreach (var m in Montaje.Todo(t)) Assert.That(File.Exists(Path.Combine(Datos.Carpeta, "..", m.Modelo + "_LOD0.glb")), m.Modelo);
            }
            Assert.That(hechas, Is.GreaterThan(150)); Assert.That(cruces, Is.GreaterThan(5));
        }

        [Test]
        public void Los_cables_van_de_poste_a_poste()
        {
            var c = Montaje.Catenaria(Datos.Trazado()); var soportes = c.Where(m => m.Modelo.Contains("Soporte") || m.Modelo.Contains("Poste")).Select(m => m.Postura.Mover(m.Modelo.EndsWith("Tira") ? 0.2 : -0.2, 0)).ToList();
            var vanos = c.Where(m => m.Modelo.Contains("Vano")).ToList(); Assert.That(vanos.Count, Is.GreaterThan(30));
            foreach (var v in vanos)
            {
                double l = v.Largo * (v.Modelo.EndsWith("30") ? 30 : 50); Assert.That(l, Is.LessThan(60));
                foreach (var p in new[] { v.Postura, v.Postura.Mover(0, l) }) Assert.That(soportes.Min(s => Lejos(s, p)), Is.LessThan(0.01));
            }
        }

        [Test]
        public void Ningun_poste_queda_en_medio_de_una_via()
        {
            var azar = new Azar(3); int postes = 0, cruces = 0;
            for (int i = 0; i < 20; i++)
            {
                var t = Datos.Trazado(2).ConTerreno(new Trazado.Terreno { XMin = -120, XMax = 102, FilaMin = -120, FilaMax = 100 });
                foreach (int f in new[] { -60, -80, -81 }) t = t.Tender(-100, f, 20, f, true).Resultado;
                for (int k = 0; k < 3; k++) if (t.Unir(azar.Entre(-90, 0), azar.Entre(0, 1) == 0 ? -80 : -60, azar.Entre(-90, 0), azar.Entre(-110, -20), k == 0, azar.Entre(0, 2)) is var c && c.Error == null) t = c.Resultado;
                cruces += t.Compilar().Cruces.Count; var curvas = t.Curvas.Select(z => new Eje(z.Esquinas.Select(e => (e.x, -e.y)))).SelectMany(e => Enumerable.Range(0, (int)(e.LargoM * 2)).Select(k => e.En(k / 2.0))).ToLookup(q => (int)Math.Floor(q.X / 2));
                foreach (var m in Montaje.Catenaria(t).Where(m => m.Modelo.Contains("Poste_") || m.Modelo.Contains("/Portico_")))
                {
                    int n = m.Modelo.Contains("Poste_") ? 0 : int.Parse(m.Modelo.Substring(m.Modelo.Length - 1)); foreach (double d in n == 0 ? new[] { 3.2 } : new[] { -3.2, (n - 1) * 4.5 + 3.2 })
                    {
                        postes++; var pie = m.Postura.Mover(d * m.Ancho, 0); int f = (int)Math.Floor(pie.X / 2);
                        foreach (var q in curvas[f - 1].Concat(curvas[f]).Concat(curvas[f + 1])) Assert.That(Lejos(q, pie), Is.GreaterThan(1.9), $"{i}: {m.Modelo} {pie.X:0} {pie.Z:0}");
                    }
                }
            }
            Assert.That(postes, Is.GreaterThan(1000)); Assert.That(cruces, Is.GreaterThan(60));
        }

        [Test]
        public void En_las_curvas_los_vehiculos_van_unidos_y_los_bogies_sobre_la_via()
        {
            // Por el desvío d1 y el d2: una curva hacia un lado y otra hacia el contrario.
            var cat = Datos.Catalogo;
            Vehiculo V(string f, bool girado) => cat.Locomotoras.TryGetValue(f, out var l) ? Vehiculo.Nueva(f, l, false, girado) : Vehiculo.Nuevo(f, cat.Vagones[f], cat.Vagones[f].Mercancias[0], null, 10, new string[0], girado);
            foreach (var c in cat.Locomotoras.Values.SelectMany(Colocacion.Cuerpos).Concat(cat.Vagones.Values.SelectMany(Colocacion.Cuerpos))) { Assert.That(File.Exists(Path.Combine(Datos.Carpeta, "..", c.Modelo + "_LOD0.glb")), c.Modelo); Assert.That(c.RadioRuedaM, Is.GreaterThan(0.3), c.Modelo); }
            foreach (var ficha in cat.Locomotoras.Keys.Concat(cat.Vagones.Keys))
                foreach (bool girado in new[] { false, true })
                {
                    var patio = new Patio(Datos.Red()); patio.PonerAguja("d1", true); patio.PonerAguja("d2", true); var loco = Datos.Loco("l");
                    var c = patio.Colocar(new[] { V(ficha, girado), Datos.Vagon("b"), loco }, "mango", 190); patio.Conducir(loco);
                    for (int i = 0; i < 40; i++)
                    {
                        Assert.That(patio.Desplazar(3.3), Is.EqualTo(3.3).Within(1e-6)); c = patio.CorteDe(loco); var (eje, cola) = Eje.De(patio.Red, c.Camino, c.InicioM); var puestos = Colocacion.De(patio.Red, c).ToList();
                        foreach (var cuerpo in puestos[0].cuerpos)
                        {
                            Assert.That(Cerca(eje, cola + 15, cuerpo.Postura), Is.LessThan(ficha == "torpedo" ? 0.22 : 0.2), ficha);                 // el centro se sale hacia dentro de la curva; más, en el torpedo, que tiene 18 m entre pivotes
                            foreach (var b in cuerpo.Bogies) { Assert.That(Cerca(eje, cola + 15, cuerpo.Postura.Mover(b.derecha, b.avance)), Is.LessThan(0.03), ficha); Assert.That(Math.Abs(b.giro), Is.LessThan(4), ficha); }
                        }
                        // El extremo que se engancha con el vagón de delante queda junto al suyo.
                        bool atras = puestos[0].vehiculo.Girado; var ultimo = atras ? puestos[0].cuerpos.Last() : puestos[0].cuerpos[0]; double l = puestos[0].vehiculo.LongitudM / 2 - (atras ? -1 : 1) * ultimo.Cuerpo.CentroM;
                        var mio = ultimo.Postura.Mover(0, (atras != ultimo.Cuerpo.Girado ? -1 : 1) * l); var suyo = puestos[1].cuerpos[0].Postura.Mover(0, -puestos[1].vehiculo.LongitudM / 2);
                        // En el torpedo, los topes van en los carros, que giran con la vía, y no en la caja.
                        if (ficha == "torpedo") { var carro = ultimo.Bogies[atras ? ultimo.Bogies.Length - 1 : 0]; mio = ultimo.Postura.Mover(carro.derecha, carro.avance, carro.giro).Mover(0, Math.Sign(carro.avance) * (l - Math.Abs(carro.avance))); }
                        Assert.That(Lejos(mio, suyo), Is.LessThan(0.35), $"{ficha} {i}");
                    }
                }
        }
        static double Cerca(Eje e, double hacia, Postura p)
        {
            double m = 1e9, mejor = 0; for (double s = hacia - 40; s < hacia + 40; s += 1) { double d = Lejos(e.En(s), p); if (d < m) { m = d; mejor = s; } }
            for (double s = mejor - 1; s < mejor + 1; s += 0.01) m = Math.Min(m, Lejos(e.En(s), p)); return m;
        }

        [Test]
        public void Las_cargas_caben_en_su_vagon_y_no_se_pisan()
        {
            var cat = Datos.Catalogo; var azar = new Azar(9); int puestas = 0;
            foreach (var f in cat.Vagones.Values)
                foreach (var m in f.Mercancias)
                    for (int i = 0; i < 40; i++)
                    {
                        var v = Cargador.Cargar("x", f, m, cat, azar); var c = Colocacion.Cargas(v, cat); Assert.That(c.Select(q => q.Carga), Is.EquivalentTo(v.Cargas), f.Id); puestas += c.Count;
                        foreach (var piso in c.GroupBy(q => (q.Cuerpo, f.Pisos == null ? 0 : q.AlturaM)))
                        {
                            var o = piso.Select(q => (a: q.AvanceM - cat.Cargas[q.Carga].LongitudM / 2, b: q.AvanceM + cat.Cargas[q.Carga].LongitudM / 2)).OrderBy(q => q.a).ToList();
                            for (int k = 1; k < o.Count; k++) Assert.That(o[k].a, Is.GreaterThan(o[k - 1].b - 0.02), $"{f.Id} {m}");
                            double cabe = f.Mitades == null ? f.LongitudM / 2 : 6.8; Assert.That(o[0].a, Is.GreaterThan(-cabe), f.Id); Assert.That(o.Last().b, Is.LessThan(cabe), f.Id);
                        }
                    }
            Assert.That(puestas, Is.GreaterThan(500));
            // El J-300.000 tiene la plataforma del guardafrenos en el extremo 1: los palés van más hacia el 2.
            var j = cat.Vagones["renfe_j300000"]; Assert.That(Colocacion.Cargas(Cargador.Cargar("x", j, "paletizada", cat, azar), cat).Sum(q => q.AvanceM), Is.LessThan(0));
        }

        [Test]
        public void Los_pales_se_mezclan_y_lo_que_se_moja_va_a_cubierto()
        {
            var cat = Datos.Catalogo; var azar = new Azar(4);
            List<Vehiculo> Llenos(string vagon, string mercancia) => Enumerable.Range(0, 60).Select(_ => Cargador.Cargar("x", cat.Vagones[vagon], mercancia, cat, azar)).ToList();
            foreach (var vagon in new[] { "renfe_m1", "renfe_mm2" })
            {
                var v = Llenos(vagon, "paletizada"); Assert.That(v.SelectMany(q => q.Cargas).Any(c => cat.Cargas[c].ACubierto), Is.False, vagon);
                Assert.That(v.Count(q => q.Cargas.Distinct().Count() > 1), Is.GreaterThan(40), vagon); Assert.That(v.All(q => q.MasaCargaT <= q.Vagon.CargaMaxT), vagon);
                Assert.That(Llenos(vagon, "acero").All(q => q.Cargas.Distinct().Count() == 1), "el acero no se mezcla");
            }
            // En un cerrado va cualquiera, también las cajas y los sacos.
            var todas = cat.Cargas.Values.Where(c => c.Mercancia == "paletizada").Select(c => c.Id); Assert.That(Llenos("renfe_jj2", "paletizada").SelectMany(q => q.Cargas).Distinct(), Is.EquivalentTo(todas));
        }

        [Test]
        public void Los_edificios_se_ponen_donde_caben()
        {
            var t = Datos.Trazado(); var o = t.PonerObjeto("silo_grano", 14, 4, false); t = Bien(o); Assert.That(o.Objeto.Girado, Is.False);
            var arriba = Datos.Trazado().PonerObjeto("silo_grano", 14, 0, false); Bien(arriba); Assert.That(arriba.Objeto.Girado, "debajo están las otras vías: va encima");
            Assert.That(t.PonerObjeto("silo_grano", 14, 2, false).Error, Does.Contain("pasa una vía por en medio")); Assert.That(t.PonerObjeto("caseta_maniobras", 14, 5, false).Error, Does.Contain("choca con"));
            Assert.That(t.Tender(12, 6, 20, 6, false).Error, Does.Contain("Silo")); Assert.That(t.PonerObjeto("subestacion", 80, 0, false).Error, Is.EqualTo("Se sale del terreno"));
            var copia = Trazado.DesdeJson(t.AJson(), Datos.Catalogo.Construcciones); Assert.That(copia.Objetos.Last().Tipo, Is.EqualTo("silo_grano")); Assert.That(copia.AJson(), Is.EqualTo(t.AJson()));
            Assert.That(t.QuitarObjeto(o.Objeto).Resultado.AJson(), Is.EqualTo(Datos.Trazado().AJson()));
        }

        [Test]
        public void La_cochera_el_puente_giratorio_y_las_rampas_van_al_final_de_una_via()
        {
            var t = Datos.Trazado(); int toperas = Montaje.Via(t).Count(m => m.Modelo.Contains("Topera")); Assert.That(toperas, Is.EqualTo(5));
            var c = Bien(Bien(t.PonerObjeto("puente_giratorio", -21, 0, false)).PonerObjeto("rampa_testera", 27, 4, false)); Assert.That(Montaje.Via(c).Count(m => m.Modelo.Contains("Topera")), Is.EqualTo(3));
            var d = Bien(Bien(t.Tender(-20, 2, -2, 2, false).Resultado.Tender(-20, 3, -2, 3, false)).PonerObjeto("cochera", -18, 3, true)); Assert.That(Montaje.Via(d).Count(m => m.Modelo.Contains("Final_Nave")), Is.EqualTo(2));
        }

        [Test]
        public void Cada_construccion_tiene_su_modelo_y_cabe_en_un_terreno_vacio()
        {
            foreach (var f in Datos.Catalogo.Construcciones.Values)
            {
                Assert.That(File.Exists(Path.Combine(Datos.Carpeta, "..", f.Modelo + "_LOD0.glb")), f.Id); Assert.That(f.HuellaM.Count > 0 || f.RadioM > 0, f.Id);
                foreach (var h in f.HuellaM) Assert.That(h[0] < h[2] && h[1] < h[3], f.Id);
                // Las fábricas y el pueblo son más grandes que el primer terreno que hubo: caben en el que se juega ahora.
                bool grande = f.Grupo == "Industrias" || f.Grupo == "Pueblo";
                Bien((grande ? Datos.Trazado(2) : Datos.Trazado()).PonerObjeto(f.Id, 50, grande ? 30 : 6, false));
            }
        }
    }
}
