using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Trenes.Logica.Pruebas
{
    /// <summary>Lo que gastan las locomotoras y las tomas donde repostan.</summary>
    public class PruebasDepositos
    {
        const string Vapor = "renfe_141f", Diesel = "renfe_333", Electrica = "renfe_269";
        static readonly TipoEvento[] Golpes = { TipoEvento.EngancheBrusco, TipoEvento.ChoqueTopera, TipoEvento.CargaInterrumpida };
        static Trazado Bien(Trazado.Cambio c) { Assert.That(c.Error, Is.Null); return c.Resultado; }
        // La playa con las tomas que se digan en la vía 1, y además un silo en ella si hace falta.
        static Trazado Con(params (string que, int x)[] tomas) { var t = Datos.Trazado(2); foreach (var (que, x) in tomas) t = Bien(t.PonerObjeto(que, x, 0, false)); return t; }
        static Partida Nueva(params (string que, int x)[] tomas) => Gastando(Partida.Nueva(Datos.Catalogo, Con(tomas), 1));
        static Partida Gastando(Partida p) { p.Gastan = true; return p; }
        static Vehiculo Loco(Partida p, string ficha, string via, double desde, params Vehiculo[] vagones) { var l = Datos.Loco("L", ficha, false); p.Patio.Colocar(new[] { l }.Concat(vagones), via, desde); p.Patio.Conducir(l); return l; }
        static Vehiculo L(Partida p) => p.Patio.Vehiculos.Single(v => v.Id == "L");
        static Parada En(Partida p, string via, AlLlegar luego) => new Parada(p.Patio.Red.Tramos[via], luego);
        // La misma partida con otra cosa en los depósitos: se guarda, se cambia y se carga.
        static Partida Quedan(Partida p, params (string que, double cuanto)[] niveles)
        {
            var j = Newtonsoft.Json.Linq.JObject.Parse(p.Guardar()); var v = j["cortes"].SelectMany(c => c["vehiculos"]).Single(x => (string)x["id"] == "L"); var d = new Newtonsoft.Json.Linq.JObject(); foreach (var (que, cuanto) in niveles) d[que] = cuanto; v["depositos"] = d;
            return Gastando(Partida.Cargar(Datos.Catalogo, j.ToString()));
        }
        static double Pasar(Partida p, Conductor c, Func<bool> hasta, double maximo = 1500)
        {
            for (double t = 0; ; t += 0.05)
            {
                if (hasta()) return t; Assert.That(t, Is.LessThan(maximo), "no acaba: " + c.Aviso + " // " + string.Join(" | ", p.Patio.Cortes));
                c.Mandar(p); Assert.That(p.Avanzar(0.05).Where(e => Golpes.Contains(e.Tipo)), Is.Empty);
            }
        }
        static double Punto(Partida p, int x) { var t = p.Patio.Red.Tramos["v1"]; double s = 0; foreach (var z in t.Piezas) { if (z.X == x) return s; s += z.LargoM; if (z.FinX == x) return s; } throw new ArgumentException(); }

        [Test]
        public void Cada_locomotora_lleva_lo_suyo_y_llega_llena()
        {
            foreach (var f in Datos.Catalogo.Locomotoras.Values.Concat(Datos.Catalogo.Unidades.Values))
            {
                var v = Vehiculo.Nueva("x", f, false); Assert.That(v.Depositos.Values, Is.All.EqualTo(1), f.Id); Assert.That(v.Agotada, Is.False);
                Assert.That(v.Depositos.Keys, Is.EquivalentTo(f.Tipo == "vapor" ? new[] { "agua", f.Id == "renfe_151f" || f.Id == "lner_a4" ? "carbon" : "fuel", "arena" } : f.EsElectrica ? new[] { "arena" } : new[] { "gasoleo", "arena" }), f.Id);
            }
            Assert.That(Vehiculo.SinCarga("w", Datos.Catalogo.Vagones["renfe_tt4"]).Depositos, Is.Empty);
        }

        [Test]
        public void Los_edificios_echan_lo_mismo_que_dice_la_ficha_de_su_modelo()
        {
            var echan = Datos.Catalogo.Construcciones.Values.Where(c => c.Repone != null).ToList(); Assert.That(echan.SelectMany(c => c.Repone.Que), Is.EquivalentTo(new[] { "agua", "carbon", "fuel", "gasoleo", "arena" }));
            foreach (var c in echan)
            {
                var j = Newtonsoft.Json.Linq.JObject.Parse(System.IO.File.ReadAllText(System.IO.Path.Combine(Datos.Carpeta, "escenario", c.Id + ".json")));
                Assert.That(c.Repone.Que, Is.EquivalentTo(j["suministra"].Select(m => (string)m)), c.Id); Assert.That(c.Repone.Segundos, Is.GreaterThan(0)); Assert.That(c.Carga, Is.Null);
            }
        }

        [Test]
        public void Andando_se_gasta_y_con_mas_peso_se_gasta_mas()
        {
            double Gasta(string ficha, string que, int vagones)
            {
                var p = Nueva(); var l = Loco(p, ficha, "v2", 40, Enumerable.Range(0, vagones).Select(i => Datos.Vagon("w" + i)).ToArray()); var c = new Conductor { VelocidadKmh = 15, Hacia = 1 }; double x = p.Patio.Andado();
                Pasar(p, c, () => p.Patio.Andado() - x > 60); return (1 - l.Depositos[que]) / (p.Patio.Andado() - x) * 1000;
            }
            double sola = Gasta(Vapor, "agua", 0), cargada = Gasta(Vapor, "agua", 5); Assert.That(cargada, Is.GreaterThan(sola * 1.3)); Assert.That(1 / sola, Is.InRange(25, 50), "kilómetros con el depósito lleno"); Assert.That(1 / cargada, Is.InRange(12, 35));
            Assert.That(Gasta(Vapor, "fuel", 0), Is.EqualTo(sola / 2).Within(1e-3)); Assert.That(1 / Gasta(Diesel, "gasoleo", 0), Is.InRange(80, 160));
        }

        [Test]
        public void Parada_no_gasta_y_una_electrica_solo_lleva_arena()
        {
            var p = Nueva(); var l = Loco(p, Diesel, "v2", 60); for (int i = 0; i < 600; i++) p.Avanzar(0.5); Assert.That(l.Depositos.Values, Is.All.EqualTo(1));
            p = Nueva(); l = Loco(p, Electrica, "linea", 100); var c = new Conductor { VelocidadKmh = 15, Hacia = -1 }; for (int i = 0; i < 400; i++) { c.Mandar(p); p.Avanzar(0.05); } Assert.That(l.Depositos["arena"], Is.EqualTo(1), "a una locomotora sola no le cuesta arrancar");
        }

        [Test]
        public void Sin_agua_o_sin_combustible_va_despacio_pero_llega([Values("agua", "fuel", "gasoleo")] string que)
        {
            var p = Nueva(); Loco(p, que == "gasoleo" ? Diesel : Vapor, "v2", 60, Datos.Vagon("w")); p = Quedan(p, (que, 0)); var l = L(p); Assert.That(l.Agotada); var c = new Conductor { VelocidadKmh = 30 }; double mas = 0;
            Assert.That(c.Enviar(p, l, "v1", AlLlegar.Parar), Is.Null); Pasar(p, c, () => { mas = Math.Max(mas, p.Patio.MarchaMasRapidaKmh()); return !p.Patio.Viajes.Any(); });
            Assert.That(mas, Is.InRange(13, 15.2)); Assert.That(c.Aviso, Does.EndWith("está en «Vía 1»")); Assert.That(c.AvisoMal, Is.False);
        }

        [Test]
        public void Avisa_cuando_le_queda_poco_y_cuando_se_acaba()
        {
            string Dice(double queda, params (string, int)[] tomas) { var p = Nueva(tomas); Loco(p, Vapor, "v2", 60); p = Quedan(p, ("agua", queda)); while (p.Noticia() != null) { } var c = new Conductor { VelocidadKmh = 15, Hacia = 1 }; double x = p.Patio.Andado(); Pasar(p, c, () => p.Patio.Andado() - x > 20); string r = p.Noticia(); Assert.That(p.Noticia(), Is.Null, "una sola vez"); return r; }
            Assert.That(Dice(0.2001), Does.Contain("le queda poco agua. Pon «Aguada» al lado de una vía")); Assert.That(Dice(0.2001, ("aguada", 20)), Does.EndWith("le queda poco agua. Llévala a repostar"));
            Assert.That(Dice(0.0001), Does.EndWith("se ha quedado sin agua: va despacio hasta que reposte")); Assert.That(Dice(0.6), Is.Null); Assert.That(Dice(0.1), Is.Null, "ya se avisó");
        }

        [Test]
        public void Delante_de_la_toma_se_llena([Values(Vapor, Diesel)] string ficha)
        {
            string toma = ficha == Vapor ? "aguada" : "surtidor_gasoleo", que = ficha == Vapor ? "agua" : "gasoleo"; var p = Nueva((toma, 20)); double punto = Punto(p, 20);
            var l = Loco(p, ficha, "v1", punto - 5); Assert.That(p.PuedeRepostar(l), Is.Empty, "va llena"); Assert.That(p.Repostar(l), Is.Not.Null);
            p = Quedan(p, (que, 0.25), ("arena", 0.5)); l = L(p); Assert.That(p.PuedeRepostar(l).Single().que, Is.EqualTo(new[] { que })); Assert.That(p.Repostar(l), Is.Null); Assert.That(p.PuedeRepostar(l), Is.Empty);
            var f = p.Faenas.Single(); Assert.That(f.TotalS, Is.EqualTo(30).Within(1e-6)); Assert.That(f.Gente, Is.False); for (int i = 0; i < 150; i++) Assert.That(p.Avanzar(0.1), Is.Empty); Assert.That(l.Depositos[que], Is.EqualTo(0.625).Within(0.01), "se llena poco a poco");
            var e = new List<Evento>(); for (int i = 0; i < 151; i++) e.AddRange(p.Avanzar(0.1)); Assert.That(e.Single().Tipo, Is.EqualTo(TipoEvento.RepostajeTerminado)); Assert.That(l.Depositos[que], Is.EqualTo(1)); Assert.That(l.Depositos["arena"], Is.EqualTo(0.5)); Assert.That(p.Faenas, Is.Empty);
        }

        [Test]
        public void Lejos_de_la_toma_no_se_llena_y_un_vagon_delante_no_vale()
        {
            var p = Nueva(("aguada", 20)); Loco(p, Vapor, "v1", Punto(p, 20) + 2); p = Quedan(p, ("agua", 0.1)); Assert.That(p.PuedeRepostar(L(p)), Is.Empty);
            p = Nueva(("surtidor_gasoleo", 20)); Loco(p, Vapor, "v1", Punto(p, 20) - 5); p = Quedan(p, ("agua", 0.1), ("fuel", 0.1)); Assert.That(p.PuedeRepostar(L(p)), Is.Empty, "el gasóleo no le sirve");
        }

        [Test]
        public void Si_se_va_antes_se_lleva_lo_que_le_ha_dado_tiempo()
        {
            var p = Nueva(("aguada", 20)); Loco(p, Vapor, "v1", Punto(p, 20) - 12); p = Quedan(p, ("agua", 0)); var l = L(p); Assert.That(p.Repostar(l), Is.Null); for (int i = 0; i < 200; i++) p.Avanzar(0.1);
            p.Patio.Desplazar(3); Assert.That(p.Avanzar(0.1), Is.Empty, "no es ningún fallo"); Assert.That(p.Faenas, Is.Empty); Assert.That(l.Depositos["agua"], Is.EqualTo(0.5).Within(0.01)); Assert.That(l.Agotada, Is.False);
        }

        [Test]
        public void Un_deposito_grande_cerca_llena_el_doble_de_deprisa()
        {
            double Tarda(int? x, string cual = "deposito_agua") { var t = Con(("aguada", 20)); if (x is int k) t = Bien(t.PonerObjeto(cual, k, -8, false)); var p = Partida.Nueva(Datos.Catalogo, t, 1); Loco(p, Vapor, "v1", Punto(p, 20) - 12); p = Quedan(p, ("agua", 0)); Assert.That(p.Repostar(L(p)), Is.Null); return p.Faenas.Single().TotalS; }
            Assert.That(Tarda(null), Is.EqualTo(40)); Assert.That(Tarda(24), Is.EqualTo(20)); Assert.That(Tarda(24, "deposito_combustible"), Is.EqualTo(40), "no es agua");
        }

        [Test]
        public void La_ayuda_para_en_la_toma_solo_si_hace_falta([Values(true, false)] bool haceFalta, [Values(1, -1)] int hacia)
        {
            var p = Nueva(("aguada", 18)); Loco(p, Vapor, "v1", hacia > 0 ? Punto(p, 18) - 70 : Punto(p, 18) + 40); p = Quedan(p, ("agua", haceFalta ? 0.3 : 0.8)); var l = L(p); var c = new Conductor { VelocidadKmh = 15, Hacia = hacia }; double x = p.Patio.Andado(); bool cerca = false;
            Pasar(p, c, () => { cerca |= p.PuedeRepostar(l).Count > 0; return p.Patio.Andado() - x > 5 && p.Patio.VelocidadMs == 0 || p.Patio.Andado() - x > 95; });
            Assert.That(p.PuedeRepostar(l).Count, Is.EqualTo(haceFalta ? 1 : 0)); if (!haceFalta) return;
            // Con la boca del ténder debajo del brazo.
            var tender = p.Posturas(p.Patio.CorteDe(l)).Single().cuerpos[1].Postura; var (a, b) = Malla.Metros(18, 0); Assert.That(Math.Sqrt(Math.Pow(tender.X - a, 2) + Math.Pow(tender.Z + b, 2)), Is.LessThan(0.6));
        }

        [Test]
        public void Un_tren_que_va_solo_reposta_al_llegar([Values(Vapor, Diesel)] string ficha, [Values(0, 2)] int vagones)
        {
            var p = Nueva(("aguada", 14), ("toma_fuel", 18), ("surtidor_gasoleo", 16), ("arenero", 20)); Loco(p, ficha, "linea", 60, Enumerable.Range(0, vagones).Select(i => Datos.Vagon("w" + i)).ToArray()); p = Quedan(p, ("agua", 0.1), ("fuel", 0.3), ("gasoleo", 0.2), ("arena", 0)); var l = L(p); var c = new Conductor { VelocidadKmh = 30 };
            Assert.That(c.Enviar(p, l, "v2", AlLlegar.Repostar), Is.EqualTo("En «Vía 2» no hay dónde repostar")); Assert.That(c.Enviar(p, l, "v1", AlLlegar.Repostar), Is.Null); double t = Pasar(p, c, () => !p.Patio.Viajes.Any());
            Assert.That(c.Aviso, Does.EndWith("ha repostado en «Vía 1»")); Assert.That(c.AvisoMal, Is.False); Assert.That(l.Depositos.Values, Is.All.GreaterThan(0.98)); TestContext.WriteLine($"{t:0} s");
            c.Aviso = null; Assert.That(c.Enviar(p, l, "v1", AlLlegar.Repostar), Is.Null); Pasar(p, c, () => !p.Patio.Viajes.Any()); Assert.That(c.Aviso, Does.EndWith("no le hacía falta repostar"));
        }

        [Test]
        public void A_repostar_solo_se_manda_a_quien_le_sirve()
        {
            var p = Nueva(("aguada", 18)); var l = Loco(p, Diesel, "v2", 60); var c = new Conductor(); Assert.That(c.Enviar(p, l, "v1", AlLlegar.Repostar), Does.EndWith("necesita gasóleo y arena"));
            Assert.That(c.Repetir(p, l, new[] { En(p, "v1", AlLlegar.Repostar), En(p, "v3", AlLlegar.Parar) }), Does.EndWith("necesita gasóleo y arena")); Assert.That(p.Recorridos, Is.Empty);
            Assert.That(p.SeReponeEn(p.Patio.Red.Tramos["v1"]), Is.EqualTo(new[] { "agua" })); Assert.That(p.SeReponeEn(p.Patio.Red.Tramos["v1"], l), Is.Empty);
        }

        [Test]
        public void En_un_recorrido_solo_va_a_repostar_cuando_le_hace_falta()
        {
            var p = Nueva(("surtidor_gasoleo", 20)); Loco(p, Diesel, "v2", 60); p = Quedan(p, ("gasoleo", 0.503)); var l = L(p); var c = new Conductor { VelocidadKmh = 30 };
            Assert.That(c.Repetir(p, l, new[] { En(p, "v3", AlLlegar.Parar), En(p, "v1", AlLlegar.Repostar), En(p, "v2", AlLlegar.Parar) }), Is.Null); var r = p.Recorridos.Single(); bool fue = false; double mas = 1;
            Pasar(p, c, () => { fue |= r.Indice == 1; mas = Math.Min(mas, l.Depositos["gasoleo"]); return r.Vueltas == 1; }); Assert.That(fue, Is.False, "aún llevaba de sobra");
            Pasar(p, c, () => l.Depositos["gasoleo"] == 1, 6000); Assert.That(r.Indice, Is.EqualTo(1)); int v = r.Vueltas; Pasar(p, c, () => r.Vueltas == v + 1); Assert.That(c.Aviso, Is.Null); Assert.That(r.Parado, Is.Null);
        }

        [Test]
        public void Con_arena_arranca_mejor_un_tren_pesado_y_se_va_gastando()
        {
            double Tarda(double arena, out double queda, bool gastan = true) { var p = Nueva(); Loco(p, "renfe_310", "linea", 20, Enumerable.Range(0, 12).Select(i => Datos.Vagon("w" + i)).ToArray()); p = Quedan(p, ("arena", arena)); p.Gastan = gastan; var c = new Conductor { VelocidadKmh = 15, Hacia = -1 }; double x = p.Patio.Andado(), t = Pasar(p, c, () => p.Patio.VelocidadMs > 2.5); queda = L(p).Depositos["arena"]; return t; }
            double con = Tarda(1, out double q), sin = Tarda(0, out _), quitado = Tarda(1, out _, false); Assert.That(quitado, Is.EqualTo(sin), "si no gastan, arrancan como sin arena"); TestContext.WriteLine($"{con:0.0} s con arena, {sin:0.0} sin ella; queda {q:0.000}"); Assert.That(con, Is.LessThan(sin * 0.85)); Assert.That(q, Is.InRange(0.8, 0.9999));
        }

        [Test]
        public void Se_guarda_lo_que_queda_y_una_partida_de_antes_va_llena()
        {
            var p = Nueva(("aguada", 20)); Loco(p, Vapor, "v1", Punto(p, 20) - 12); Assert.That(p.Guardar(), Does.Not.Contain("depositos"), "llena no ocupa sitio"); p = Quedan(p, ("agua", 0.2), ("fuel", 0.7)); p.Repostar(L(p)); p.Avanzar(4);
            var q = Partida.Cargar(Datos.Catalogo, p.Guardar()); Assert.That(L(q).Depositos, Is.EqualTo(L(p).Depositos)); Assert.That(q.Faenas.Single().Repone, Is.EqualTo(new[] { "agua" })); Assert.That(q.Guardar(), Is.EqualTo(p.Guardar()));
            for (int i = 0; i < 100; i++) q.Avanzar(0.5); Assert.That(L(q).Depositos["agua"], Is.EqualTo(1)); Assert.That(L(q).Depositos["fuel"], Is.EqualTo(0.7));
        }

        [Test]
        public void Se_puede_jugar_sin_que_gasten()
        {
            Assert.That(Partida.Nueva(Datos.Catalogo, Con(), 1).Gastan, Is.False, "de entrada viene quitado");
            var p = Nueva(); Loco(p, Vapor, "v2", 60); p = Quedan(p, ("agua", 0)); var l = L(p); p.Gastan = false; Assert.That(l.Depositos.Values, Is.All.EqualTo(1)); var c = new Conductor { VelocidadKmh = 15, Hacia = 1 }; for (int i = 0; i < 400; i++) { c.Mandar(p); p.Avanzar(0.05); } Assert.That(l.Depositos.Values, Is.All.EqualTo(1));
        }

        [Test]
        public void Mientras_reposta_no_se_quita_la_toma_ni_se_manda_a_otro_sitio()
        {
            var p = Nueva(("aguada", 20)); Loco(p, Vapor, "v1", Punto(p, 20) - 12); p = Quedan(p, ("agua", 0)); var l = L(p); p.Repostar(l); Assert.That(new Conductor().Enviar(p, l, "v2", AlLlegar.Parar), Is.EqualTo("Espera a que acabe de repostar"));
            Assert.That(p.Construir(p.Trazado.QuitarObjeto(p.Trazado.Objetos.Single(o => o.Tipo == "aguada")).Resultado), Does.Contain("repostando")); for (int i = 0; i < 90; i++) p.Avanzar(0.5); Assert.That(p.Construir(p.Trazado.QuitarObjeto(p.Trazado.Objetos.Single(o => o.Tipo == "aguada")).Resultado), Is.Null);
        }

        [Test]
        public void Un_ferrobus_reposta_y_no_se_confunde_con_subir_gente()
        {
            var f = Datos.Catalogo.Unidades.Values.First(u => u.Tipo == "unidad_diesel"); var p = Nueva(("surtidor_gasoleo", 20)); p.Patio.Colocar(new[] { Vehiculo.Nueva("L", f, false) }, "v1", Punto(p, 20) - f.LongitudM / 2); p.Patio.Conducir(L(p)); p = Quedan(p, ("gasoleo", 0.1)); var l = L(p);
            Assert.That(p.Repostar(l), Is.Null); Assert.That(p.Faenas.Single().Gente, Is.False); var e = new List<Evento>(); for (int i = 0; i < 80; i++) e.AddRange(p.Avanzar(0.5)); Assert.That(e.Single().Tipo, Is.EqualTo(TipoEvento.RepostajeTerminado)); Assert.That(p.Noticia(), Is.Null); Assert.That(l.Depositos["gasoleo"], Is.EqualTo(1));
        }
    }

    static class Rapidez { public static double MarchaMasRapidaKmh(this Patio p) => p.Marchas.Max(m => m.VelocidadMs) * 3.6; public static double Andado(this Patio p) => p.Marchas.FirstOrDefault(m => m.Locomotora == p.Conducida)?.RecorridoM ?? 0; }
}
