using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>Un modelo de escenario puesto en su sitio.</summary>
    public sealed class PiezaMontada
    {
        /// <summary>Ruta del modelo, sin el nivel de detalle.</summary>
        public string Modelo;
        public Postura Postura;
        public double AlturaM;
        /// <summary>Lo que sube por cada metro hacia delante.</summary>
        public double Cuesta;
        /// <summary>Lo que se estira a lo ancho y a lo largo.</summary>
        public double Ancho = 1, Largo = 1;
        /// <summary>
        /// Si es un cruce, las dos vías de verdad: por dónde va cada una de metro en metro, con el punto en el que se cortan en medio. La
        /// segunda pasa hacia la derecha de la primera. El modelo está hecho para dos rectas y hay que ajustarlo a ellas.
        /// </summary>
        public IReadOnlyList<Postura> Una, Otra;
        /// <summary>El desvío al que pertenece, si sus agujas se mueven con él.</summary>
        public string Desvio;
        /// <summary>El edificio, si lo es.</summary>
        public Trazado.Objeto Objeto;
    }

    /// <summary>
    /// Un puente por el que pasa una vía: varios vanos iguales, uno detrás de otro. Los de arcos se doblan con la vía. Los metálicos van siempre en
    /// recta, sobre un estribo en cada extremo y una pila entre vano y vano.
    /// </summary>
    public sealed class PuenteMontado
    {
        public string Modelo;
        public bool Metalico;
        public int Vanos;
        /// <summary>Lo que mide cada vano, y lo que mide su modelo.</summary>
        public double VanoM, ModeloM;
        /// <summary>Por dónde va la vía, a trozos iguales, de un extremo a otro del puente.</summary>
        public IReadOnlyList<Postura> Linea;
    }

    /// <summary>
    /// Una vía que se levanta del suelo para pasar por encima de otras: va subiendo sobre un terraplén y, cuando ya está alta, sobre un viaducto de
    /// hormigón que se dobla con ella.
    /// </summary>
    public sealed class ViaAlzada
    {
        /// <summary>El vano del viaducto, con la pila al principio, y lo que mide. El canto del suyo se aplasta hasta <see cref="CantoM"/>.</summary>
        public string Modelo; public double ModeloM, CantoM;
        /// <summary>Por dónde va la vía y lo que se levanta, a trozos iguales, desde que deja el suelo hasta que vuelve a él.</summary>
        public IReadOnlyList<Postura> Linea; public IReadOnlyList<double> AltosM; public double LargoM;
        /// <summary>De cada viaducto, dónde empieza cada vano y dónde acaba el último, en metros desde el principio de la línea. Lo demás es terraplén.</summary>
        public List<List<double>> Viaductos = new List<List<double>>();
    }

    /// <summary>
    /// Convierte la cuadrícula en piezas 3D: qué desvío, curva o travesía va en cada punto, los módulos rectos que llenan
    /// lo demás, los cruces, la catenaria y los edificios. Cómo encajan está en docs/contrato_modelos.md.
    /// </summary>
    public static class Montaje
    {
        const string Vias = "modelos/escenario/via/", Hilos = "modelos/escenario/catenaria/";
        // Del desvío: de la punta al centro, y del centro a cada talón. El de la rama va en diagonal y es algo más largo.
        const double PuntaM = 14.25, TalonM = 20.25, CruceM = 20.25, ModuloM = 6, ModuloCortoM = 1.2, ToperaSobreViaM = 2.6;
        static readonly double Diagonal = Trazado.DiagonalM / (Trazado.CeldasPorFila * Trazado.CeldaM);
        /// <summary>Lo que se ve de la línea general más allá del terreno.</summary>
        public const int CeldasDeLinea = 22;

        public static List<PiezaMontada> Todo(Trazado t) => Via(t).Concat(Catenaria(t)).Concat(Objetos(t)).Concat(PuentesMetalicos(t)).ToList();

        public static List<PiezaMontada> Objetos(Trazado t) =>
            t.Objetos.SelectMany(o => new[] { new PiezaMontada { Modelo = t.Ficha(o).Modelo, Postura = Mira(o), Objeto = o } }.Concat(Anden(t, o))).ToList();

        /// <summary>Las que pueden estar esperando en un andén, de pie. Más de estas no se dibujan.</summary>
        public const int PersonasMaximas = 16;
        static readonly string[] Gente = { "Viajera_Maleta", "Viajero_Traje", "Viajera_Joven", "Viajero_Mayor", "Viajero_Mochila", "Nina", "Viajera_Mayor", "Viajero_Joven", "Viajera_Vestido", "Nino", "Viajera_Invierno", "Viajero_Invierno" };
        /// <summary>Dónde se pone cada persona que espera en una estación, por orden: con menos gente están las primeras, y no se mueven de su sitio.</summary>
        public static List<PiezaMontada> Personas(Trazado t, Trazado.Objeto o)
        {
            var r = new List<PiezaMontada>(); if (!(t.Anden(o) is var (desde, hasta))) return r; var origen = Mira(o); double Parte(double x) => x - Math.Floor(x); double h = Parte((o.X * 13 + o.Fila * 7) * 0.137);
            // Repartidas a lo largo sin que se junten, detrás de la línea del borde y delante de los bancos, y mirando a la vía más o menos.
            for (int i = 0; i < PersonasMaximas; i++) r.Add(new PiezaMontada { Modelo = "modelos/vida/personas/" + Gente[(i + (int)(h * Gente.Length)) % Gente.Length], AlturaM = AltoAndenM, Objeto = o,
                Postura = origen.Mover(2.8 + 1.5 * Parte(h + i * 0.7549), desde + 2 + (hasta - desde - 4) * Parte(h + i * 0.618), 90 + 110 * (Parte(h + i * 0.4142) - 0.5)) });
            return r;
        }

        const string Estacion = "modelos/escenario/estacion/";
        /// <summary>Sobre la cabeza del carril.</summary>
        public const double AltoAndenM = 0.68;
        static IEnumerable<PiezaMontada> Anden(Trazado t, Trazado.Objeto o)
        {
            if (!(t.Anden(o) is var (desde, hasta))) yield break; var origen = Mira(o);
            PiezaMontada Pieza(string modelo, Postura p, double altura = 0) => new PiezaMontada { Modelo = modelo, Postura = p, AlturaM = altura, Objeto = o };
            yield return Pieza(Estacion + "Anden_Rampa", origen.Mover(0, desde)); yield return Pieza(Estacion + "Anden_Rampa_Fin", origen.Mover(0, hasta));
            for (double m = desde; m < hasta - 0.1; m += Trazado.ModuloAndenM) yield return Pieza(Estacion + "Anden_6", origen.Mover(0, m));
            foreach (var c in t.Ficha(o).Anden.Cosas) foreach (double m in c.AvancesM) if (m > desde + 1 && m < hasta - 1) yield return Pieza(c.Modelo, origen.Mover(c.DerechaM, m, c.Giro), c.AlturaM);
        }

        static Postura EnPunto(int x, int fila, double rumbo) => Malla.Postura(x, fila, rumbo);
        /// <summary>Dónde está un edificio, y hacia dónde mira.</summary>
        public static Postura Mira(Trazado.Objeto o) => EnPunto(o.X, o.Fila, o.Girado ? 270 : 90);
        static double Rumbo(int baja) => 90 + baja * Eje.GiroGrados;

        // ---- vía

        public static List<PiezaMontada> Via(Trazado original)
        {
            var t = original.ConLinea(CeldasDeLinea); var uniones = t.Uniones(); var r = new List<PiezaMontada>();
            var patio = original.Compilar(); var desvios = patio.Nodos.Where(n => n.Tipo == TipoNodo.Desvio).ToDictionary(n => (n.X, n.Fila), n => n.Id);
            string Traviesa(Pieza p) => t.Electrificada(p) ? "Hormigon" : "Madera";
            string De(Trazado.Punta p) => Traviesa(p.Pieza);
            string Mano(double giro) => giro > 0 ? "D" : "I";
            // La vía sigue fuera del mapa: ahí no hay topera.
            bool Sigue(int x, int fila) => t.Llegada != null ? t.EsBorde(x, fila) : fila == t.Salida.Fila && x > t.Salida.X;
            PiezaMontada Poner(string modelo, Postura p, string desvio = null) { var m = new PiezaMontada { Modelo = Vias + modelo, Postura = p, Desvio = desvio }; r.Add(m); return m; }

            foreach (var par in uniones)
            {
                var (x, fila) = par.Key; var iz = par.Value.Izquierda; var de = par.Value.Derecha;
                if (par.Value.Total == 3)
                {
                    bool abreDerecha = de.Count == 2; var solo = abreDerecha ? iz[0] : de[0]; var rama = (abreDerecha ? de : iz).First(p => p.Baja != solo.Baja);
                    double hacia = abreDerecha ? 0 : 180, giro = Postura.Normal(Rumbo(rama.Baja) - Rumbo(solo.Baja));
                    var punta = EnPunto(x, fila, Rumbo(solo.Baja) + hacia).Mover(0, -PuntaM); string id = desvios[(x, fila)];
                    Poner($"Desvio_{De(solo)}_{Mano(giro)}", punta, id);
                    // El accionamiento, donde lo pide la ficha del desvío: al lado contrario de la rama.
                    var motor = Poner(t.Electrificada(solo.Pieza) ? "Motor_Aguja" : "Palanca_Marmita", punta.Mover(giro > 0 ? -2.35 : 2.35, 4.177, giro > 0 ? 0 : 180), id); motor.AlturaM = -0.17;
                }
                else if (iz.Count == 2 && de.Count == 2)
                {
                    var recta = de.First(p => p.Baja == 0); var otra = de.First(p => p.Baja != 0);
                    Poner($"Travesia_{De(recta)}_{Mano(otra.Baja)}", EnPunto(x, fila, 90).Mover(0, -CruceM));
                }
                else if (iz.Count == 1 && de.Count == 1 && iz[0].Baja != de[0].Baja)
                    Poner($"Curva_{De(iz[0])}_R190_{Mano(de[0].Baja - iz[0].Baja)}", EnPunto(x, fila, Rumbo(iz[0].Baja)).Mover(0, -Eje.TangenteM));
            }

            // Metros que ya ocupa la pieza de ese punto en una de sus vías.
            double Ocupa((int, int) punto, Pieza p, bool sale)
            {
                var u = uniones[punto]; int n = u.Total; double k = p.Baja == 0 ? 1 : Diagonal;
                if (n == 4) return CruceM * k;
                if (n == 3) return (sale ? u.Derecha : u.Izquierda).Count == 1 ? PuntaM : TalonM * ((sale ? u.Izquierda : u.Derecha)[0].Baja == p.Baja ? 1 : Diagonal);
                return n == 2 && u.Izquierda[0].Baja != u.Derecha[0].Baja ? Eje.TangenteM : 0;
            }
            var tiradas = new List<Tirada>();
            foreach (var c in t.Cadenas(uniones, false).Where(c => c[0].Curva == null))
                for (int i = 0; i < c.Count;)
                {
                    // De pieza en pieza, mientras siga recto y no haya nada en medio.
                    int j = i; double largo = c[i].LargoM;
                    while (j + 1 < c.Count && c[j + 1].Baja == c[j].Baja && uniones[c[j].Fin].Izquierda.Count == 1) largo += c[++j].LargoM;
                    double desde = Ocupa(c[i].Inicio, c[i], true), hasta = largo - Ocupa(c[j].Fin, c[j], false); double rumbo = Rumbo(c[i].Baja);
                    var inicio = EnPunto(c[i].X, c[i].Fila, rumbo);
                    if (Suelto(uniones, c[i].Inicio) && !Sigue(c[i].X, c[i].Fila)) desde -= Final(original, c[i].X, c[i].Fila, inicio.Mover(0, 0, 180), Poner);
                    if (Suelto(uniones, c[j].Fin) && !Sigue(c[j].FinX, c[j].FinFila)) hasta += Final(original, c[j].FinX, c[j].FinFila, EnPunto(c[j].FinX, c[j].FinFila, rumbo), Poner);
                    int a = i, b = j;
                    tiradas.Add(new Tirada(desde, hasta, s => inicio.Mover(0, s), p => Recta(inicio, p) is double s && s > desde && s < hasta ? s : (double?)null, (s0, s1) =>
                    {
                        foreach (var (m, l, cual) in Modulos(s1 - s0)) Poner($"Via_{Traviesa(c[Math.Max(a, Math.Min(b, a + (int)((s0 + m) / c[a].LargoM)))])}_{cual}", inicio.Mover(0, s0 + m)).Largo = l;
                    }));
                    i = j + 1;
                }

            // Las curvas: el arco, con la pieza de curva mientras gire lo mismo que ella, y lo que falte con módulos cortos.
            foreach (var p in t.Curvas)
            {
                var c = p.Curva; string traviesa = Traviesa(p);
                double Hueco((int, int) punto, bool fin)
                {
                    var u = uniones[punto]; if (u.Total == 1) return -Final(original, punto.Item1, punto.Item2, fin ? c.Trechos[c.Trechos.Count - 1].En(c.Trechos[c.Trechos.Count - 1].LargoM) : c.Trechos[0].Inicio.Mover(0, 0, 180), Poner);
                    if (u.Total == 2) return u.Izquierda[0].Baja != u.Derecha[0].Baja ? Eje.TangenteM : 0;
                    var yo = u.Todas.First(q => q.Pieza.Equals(p) && q.Fin == fin); bool aIzquierda = u.Izquierda.Any(q => q.Pieza.Equals(p) && q.Fin == fin);
                    return (aIzquierda ? u.Izquierda : u.Derecha).Count == 1 ? PuntaM : TalonM * ((aIzquierda ? u.Derecha : u.Izquierda)[0].Baja == yo.Baja ? 1 : Diagonal);
                }
                double principio = Hueco(p.Inicio, false), final = c.LargoM - Hueco(p.Fin, true);
                bool sube = original.Alzado.De(p) != null; double Alto(double s) => original.AltoSobreElSuelo(p, s);
                PiezaMontada Alzada(PiezaMontada m, double s0, double s1) { if (sube) { m.AlturaM = Alto(s0); m.Cuesta = (Alto(s1) - m.AlturaM) / (s1 - s0); } return m; }
                Postura En(double s) { int i = Math.Max(0, c.Trechos.FindLastIndex(z => z.DesdeM <= s)); return c.Trechos[i].En(s - c.Trechos[i].DesdeM); }
                double? Donde(Postura q)
                {
                    foreach (var z in c.Trechos) if (z.Donde(q) is double s && z.DesdeM + s > principio && z.DesdeM + s < final) return z.DesdeM + s;
                    return null;
                }
                tiradas.Add(new Tirada(principio, final, En, Donde, (s0, s1) =>
                {
                    for (int i = 0; i < c.Trechos.Count; i++)
                    {
                        var z = c.Trechos[i]; double desde = i == 0 ? s0 : Math.Max(s0, z.DesdeM), hasta = i == c.Trechos.Count - 1 ? s1 : Math.Min(s1, z.DesdeM + z.LargoM); if (hasta - desde < 0.02) continue;
                        if (z.Giro == 0) { foreach (var (m, l, cual) in Modulos(hasta - desde)) Alzada(Poner($"Via_{traviesa}_{cual}", En(desde + m)), desde + m, desde + m + l * (cual == "6" ? ModuloM : ModuloCortoM)).Largo = l; }
                        else if (Math.Abs(Math.Abs(z.Giro) - Eje.GiroGrados) < 1e-4 && hasta - desde > z.LargoM - 0.01) Alzada(Poner($"Curva_{traviesa}_R190_{Mano(z.Giro)}", z.Inicio), desde, hasta);
                        else
                        {
                            int n = Math.Max(1, (int)Math.Round((hasta - desde) / ModuloCortoM)); double paso = (hasta - desde) / n;
                            for (int k = 0; k < n; k++) { var a = z.En(desde + paso * k - z.DesdeM); var b = z.En(desde + paso * (k + 1) - z.DesdeM); Alzada(Poner($"Via_{traviesa}_1_2", Postura.Entre((a.X, a.Z), (b.X, b.Z), 0)), desde + paso * k, desde + paso * (k + 1)).Largo = paso / ModuloCortoM; }
                        }
                    }
                }));
            }

            foreach (var x in patio.Cruces) if (Cruzar(x, tiradas) is PiezaMontada m) r.Add(m);
            foreach (var q in tiradas) q.LlenarTodo();
            return r;
        }

        // Un trozo de vía que se llena con módulos: de dónde a dónde, por dónde va, y qué se deja libre porque lo ocupa un cruce.
        sealed class Tirada
        {
            public readonly double Desde, Hasta; public readonly Func<double, Postura> En; public readonly Func<Postura, double?> Donde; readonly Action<double, double> llenar; readonly List<(double a, double b)> cortes = new List<(double, double)>();
            public Tirada(double desde, double hasta, Func<double, Postura> en, Func<Postura, double?> donde, Action<double, double> llenar) { Desde = desde; Hasta = hasta; En = en; Donde = donde; this.llenar = llenar; }
            public bool Cabe(double a, double b) => a > Desde - 0.02 && b < Hasta + 0.02 && cortes.All(c => a > c.b - 0.02 || b < c.a + 0.02);
            public void Cortar(double a, double b) => cortes.Add((a, b));
            public void LlenarTodo() { double s = Desde; foreach (var (a, b) in cortes.OrderBy(c => c.a)) { if (a - s > 0.02) llenar(s, a); s = b; } if (Hasta - s > 0.02) llenar(s, Hasta); }
        }

        // A qué distancia de una postura, siguiendo recto, está otra que lleva su misma dirección; null si no está en esa recta.
        static double? Recta(Postura inicio, Postura p) { var (derecha, avance, giro) = inicio.Relativa(p); return Math.Abs(derecha) < 0.1 && (Math.Abs(giro) < 1 || Math.Abs(giro) > 179) ? avance : (double?)null; }

        /// <summary>Los ángulos a los que está hecho el modelo del cruce, y hasta cuánto llega cada uno.</summary>
        static readonly (int grados, double hasta)[] ModelosDeCruce = { (30, 37), (45, 52), (60, 70), (80, 90.1) };
        /// <summary>Hasta dónde llega el modelo de un cruce, medido desde la otra vía: la mitad de lo que hay entre dos vías paralelas, para que dos cruces seguidos casen.</summary>
        const double MediaM = Trazado.SeparacionM / 2;
        const int MetrosDeCruce = 9;

        // El modelo de un cruce, y el hueco que se le deja en las dos vías. Donde no cabe, por estar pegado a un desvío o a otro cruce, las vías se quedan una encima de la otra.
        static PiezaMontada Cruzar(Cruce x, List<Tirada> tiradas)
        {
            if (x.AnguloGrados < Cruce.MenorConModelo) return null; var una = x.PorUna; var otra = x.PorOtra;
            // La segunda tiene que pasar hacia la derecha de la primera, a menos de 90 grados.
            double giro = Postura.Normal(otra.Rumbo - una.Rumbo); if (giro < 0) giro += 180; if (giro > 90 + 1e-9) (una, otra) = (otra, una);
            Tirada A = tiradas.FirstOrDefault(t => t.Donde(una).HasValue), B = tiradas.FirstOrDefault(t => t.Donde(otra).HasValue); if (A == null || B == null) return null;
            double a = A.Donde(una).Value, b = B.Donde(otra).Value; bool alReves = Postura.Normal(B.En(b).Rumbo - A.En(a).Rumbo) is var g && (g < 0 || g > 90 + 1e-6);
            Postura PorA(double s) => A.En(a + s); Postura PorB(double s) => alReves ? B.En(b - s).Mover(0, 0, 180) : B.En(b + s);
            double a0 = Hasta(PorA, PorB, -1), a1 = Hasta(PorA, PorB, 1), b0 = Hasta(PorB, PorA, -1), b1 = Hasta(PorB, PorA, 1); if (alReves) (b0, b1) = (b1, b0);
            if (!A.Cabe(a - a0, a + a1) || !B.Cabe(b - b0, b + b1) || A == B && a - a0 < b + b1 && b - b0 < a + a1) return null;
            A.Cortar(a - a0, a + a1); B.Cortar(b - b0, b + b1);
            IReadOnlyList<Postura> Muestra(Func<double, Postura> por) => Enumerable.Range(-MetrosDeCruce, 2 * MetrosDeCruce + 1).Select(s => por(s)).ToList();
            return new PiezaMontada { Modelo = Vias + "Cruce_" + ModelosDeCruce.First(m => x.AnguloGrados <= m.hasta).grados, Postura = PorA(0), Una = Muestra(PorA), Otra = Muestra(PorB) };
        }

        // Los metros que hay por una vía, desde el cruce y hacia un lado, hasta que la otra queda a MediaM.
        static double Hasta(Func<double, Postura> por, Func<double, Postura> otra, int lado)
        {
            double seno = Math.Sin(Math.Abs(Postura.Normal(otra(0).Rumbo - por(0).Rumbo)) * Math.PI / 180), s = MediaM / seno, t = 0;
            for (int i = 0; i < 6; i++)
            {
                var p = por(lado * s); for (int k = 0; k < 3; k++) t += otra(t).Relativa(p).avance;
                s += (MediaM - Math.Abs(otra(t).Relativa(p).derecha)) / seno;
            }
            return s;
        }

        static bool Suelto(Dictionary<(int x, int fila), Trazado.Union> u, (int, int) p) => u[p].Total == 1;

        // Lo que hay donde acaba una vía. Devuelve los metros de vía que siguen por debajo.
        static double Final(Trazado t, int x, int fila, Postura fin, Func<string, Postura, string, PiezaMontada> poner)
        {
            foreach (var o in t.Objetos)
            {
                var f = t.Ficha(o); double d = Math.Abs(x - o.X) * Trazado.CeldaM;
                if (f.AlFinal && x == o.X && fila == o.Fila) return 0;
                if (f.RadioM.HasValue && fila == o.Fila && Math.Abs(x - o.X) == 1) return Trazado.CeldaM - f.RadioM.Value;
                if (f.DentroM.HasValue && d <= f.DentroM && Math.Sign(x - o.X) == (o.Girado ? -1 : 1) && fila - o.Fila == 0 | fila - o.Fila == (o.Girado ? -1 : 1)) { poner("Final_Nave", fin, null); return 1.2; }
            }
            poner("Topera_Carril", fin, null); return ToperaSobreViaM;
        }

        /// <summary>Módulos de 6 y de 1,2 m para llenar un trecho recto: dónde empieza cada uno, cuánto se estira y cuál es.</summary>
        public static List<(double desde, double largo, string cual)> Modulos(double metros)
        {
            var r = new List<(double, double, string)>(); if (metros < 0.3) return r;
            int cortos = Math.Max(1, (int)Math.Round(metros / ModuloCortoM)), grandes = cortos / 5; cortos -= grandes * 5;
            double k = metros / (grandes * ModuloM + cortos * ModuloCortoM), m = 0;
            for (int i = 0; i < grandes + cortos; i++) { bool g = i < grandes; r.Add((m, k, g ? "6" : "1_2")); m += k * (g ? ModuloM : ModuloCortoM); }
            return r;
        }

        // ---- puentes

        const double VanoMetalicoM = 36, VanoArcoBajoM = 12, VanoArcoAltoM = 18;
        // Hasta dónde llegan las pilas de cada uno, contado desde el suelo de antes del valle.
        const double PilaMetalicaM = 7.5, PilaBajaM = 10.5;
        /// <summary>Lo que tiene que haber libre a cada lado del eje para que quepa uno metálico.</summary>
        const double LadoMetalicoM = 7.5;

        /// <summary>
        /// Los puentes que hacen falta. Donde el valle es estrecho y poco hondo y la vía va recta y sola, uno metálico. Si no, de arcos, que se
        /// doblan y se juntan con los de al lado: así también puede haber curvas, desvíos y varias vías encima.
        /// </summary>
        public static List<PuenteMontado> Puentes(Trazado t)
        {
            var r = new List<PuenteMontado>(); var rio = t.Relieve?.Rio; if (rio == null) return r;
            foreach (var v in t.Compilar().Tramos)
            {
                var suyos = t.Puentes(v); if (suyos.Count == 0) continue; var eje = new Eje(v.Piezas.SelectMany(p => p.Esquinas).Select(e => (e.x, -e.y)));
                foreach (var (desde, hasta) in suyos)
                {
                    if (v.AlzadoM != null && Enumerable.Range((int)desde, (int)(hasta - desde) + 2).Any(s => v.AlzadoEn(s) >= 0.01)) continue;      // ya va por un viaducto
                    double largo = hasta - desde, medio = (desde + hasta) / 2, hondo = 0; for (int i = 0; i <= 20; i++) { var p = eje.En(desde + largo * i / 20); hondo = Math.Max(hondo, rio.Hondo(p.X, -p.Z)); }
                    int n = Math.Max(1, (int)Math.Ceiling((largo - 9) / VanoMetalicoM)); double a = medio - n * VanoMetalicoM / 2, b = medio + n * VanoMetalicoM / 2;
                    if (n <= 2 && hondo <= PilaMetalicaM && a > 0 && b < v.LongitudM && Solo(v, eje, a, b)) { r.Add(new PuenteMontado { Modelo = Estacion + "Puente_Celosia_1", Metalico = true, Vanos = n, VanoM = VanoMetalicoM, ModeloM = VanoMetalicoM, Linea = Linea(eje, a, b) }); continue; }
                    bool bajo = hondo <= PilaBajaM; double vano = bajo ? VanoArcoBajoM : VanoArcoAltoM; n = Math.Max(1, (int)Math.Round(largo / vano));
                    r.Add(new PuenteMontado { Modelo = bajo ? Estacion + "Viaducto_1" : "modelos/escenario/obras/Viaducto_Alto_1", Vanos = n, VanoM = largo / n, ModeloM = vano, Linea = Linea(eje, desde, hasta) });
                }
            }
            return r;

            IReadOnlyList<Postura> Linea(Eje eje, double a, double b) { int n = Math.Max(1, (int)Math.Ceiling((b - a) / 3)); return Enumerable.Range(0, n + 1).Select(i => eje.En(a + (b - a) * i / n)).ToList(); }
            // Si en ese trozo la vía va recta y no hay ninguna otra cerca.
            bool Solo(Tramo v, Eje eje, double a, double b)
            {
                var p = eje.En(a); if (Math.Abs(p.Relativa(eje.En(b)).derecha) > 0.01 || Math.Abs(Postura.Normal(eje.En(b).Rumbo - p.Rumbo)) > 0.01) return false;
                var mios = new HashSet<Pieza>(v.Piezas);
                foreach (var (q, w) in Segmentos(t.Piezas.Where(z => !mios.Contains(z))))
                {
                    var i = p.Relativa(new Postura(q.x, -q.y, 0)); var j = p.Relativa(new Postura(w.x, -w.y, 0)); double x0 = i.derecha, y0 = i.avance, x1 = j.derecha, y1 = j.avance, u0 = 0, u1 = 1;
                    bool Corta(double de, double a1, double min, double max) { if (Math.Abs(a1 - de) < 1e-9) return de >= min && de <= max; double m = (min - de) / (a1 - de), k = (max - de) / (a1 - de); u0 = Math.Max(u0, Math.Min(m, k)); u1 = Math.Min(u1, Math.Max(m, k)); return u0 <= u1; }
                    if (Corta(x0, x1, -LadoMetalicoM, LadoMetalicoM) && Corta(y0, y1, 0, b - a)) return false;
                }
                return true;
            }
        }

        /// <summary>Las piezas de los puentes metálicos: los vanos, un estribo en cada extremo y las pilas de en medio.</summary>
        public static List<PiezaMontada> PuentesMetalicos(Trazado t)
        {
            var r = new List<PiezaMontada>(); void Poner(string modelo, Postura p) => r.Add(new PiezaMontada { Modelo = Estacion + modelo, Postura = p });
            foreach (var m in Puentes(t).Where(m => m.Metalico))
            {
                var a = m.Linea[0]; Poner("Estribo_1", a); Poner("Estribo_1", a.Mover(0, m.Vanos * m.VanoM, 180));
                for (int i = 0; i < m.Vanos; i++) { r.Add(new PiezaMontada { Modelo = m.Modelo, Postura = a.Mover(0, i * m.VanoM) }); if (i > 0) Poner("Pila_1", a.Mover(0, i * m.VanoM)); }
            }
            return r;
        }

        // ---- vías que pasan por encima de otras

        /// <summary>Desde esta altura deja el terraplén y va sobre el viaducto.</summary>
        const double ViaductoDesdeM = 3.2;
        /// <summary>Lo que mide el vano del modelo, lo que se quiere que mida cada uno, y entre qué medidas puede quedar.</summary>
        const double VanoModernoM = 40, VanoQuieroM = 30, VanoMinimoM = 14, VanoMaximoM = 46;
        /// <summary>Del eje de una vía a la pila más cercana.</summary>
        const double PilaLejosM = 4.3;

        /// <summary>Las vías que se levantan del suelo, con lo que llevan debajo. Las pilas van donde no estorban a las vías por las que pasan.</summary>
        public static List<ViaAlzada> Alzadas(Trazado t)
        {
            var r = new List<ViaAlzada>();
            foreach (var p in t.Curvas.Where(p => t.Alzado.De(p) != null).OrderBy(p => p.Curva.Clave, StringComparer.Ordinal))
            {
                double Alto(double s) => t.AltoSobreElSuelo(p, s); var eje = new Eje(p.Esquinas.Select(e => (e.x, -e.y))); var rio = t.Puentes(new[] { p }); int total = (int)p.LargoM;
                var otras = Segmentos(t.Piezas.Where(z => !z.Equals(p))); var suyos = Segmentos(new[] { p });
                bool Estorba(double s)      // también a la misma vía, si vuelve a pasar por debajo
                {
                    var q = eje.En(s); double x = q.X, y = -q.Z; if (otras.Any(o => Lejos(o, x, y) < PilaLejosM)) return true;
                    double m = 0; foreach (var o in suyos) { double l = Math.Sqrt(Math.Pow(o.b.x - o.a.x, 2) + Math.Pow(o.b.y - o.a.y, 2)); if ((m + l < s - 40 || m > s + 40) && Lejos(o, x, y) < PilaLejosM) return true; m += l; }
                    return false;
                }
                for (int i = 0; i < total; i++)
                {
                    if (Alto(i) < 0.01) continue; int a = i, b = i; while (b < total && Alto(b) >= 0.01) b++; i = b;
                    foreach (var q in rio) { if (q.desde < a && q.hasta > a) a = Math.Max(0, (int)q.desde - 1); if (q.desde < b && q.hasta > b) i = b = Math.Min(total, (int)q.hasta + 1); } double la = b - a; int n = (int)Math.Ceiling(la / 3);
                    var v = new ViaAlzada { Modelo = "modelos/escenario/obras/Viaducto_Moderno_1", ModeloM = VanoModernoM, CantoM = Alzado.CantoM, LargoM = la, Linea = Enumerable.Range(0, n + 1).Select(k => eje.En(a + la * k / n)).ToList(), AltosM = Enumerable.Range(0, n + 1).Select(k => Alto(a + la * k / n)).ToList() }; r.Add(v);
                    // Donde va alta, y donde hay río aunque no lo vaya. Si entre dos viaductos queda poco terraplén, se juntan.
                    var trozos = new List<(int a, int b)>(); for (int s = a; s <= b; s++) if (Alto(s) >= ViaductoDesdeM || rio.Any(q => s > q.desde - 1 && s < q.hasta + 1)) { if (trozos.Count > 0 && s - trozos[trozos.Count - 1].b < 30) trozos[trozos.Count - 1] = (trozos[trozos.Count - 1].a, s); else trozos.Add((s, s)); }
                    foreach (var (de, hasta) in trozos.Where(q => q.b - q.a > 3)) v.Viaductos.Add(Vanos(de, hasta, Estorba).Select(s => s - a).ToList());
                }
            }
            return r;
        }
        static double Lejos(((double x, double y) a, (double x, double y) b) s, double x, double y) { double dx = s.b.x - s.a.x, dy = s.b.y - s.a.y, u = Math.Max(0, Math.Min(1, ((x - s.a.x) * dx + (y - s.a.y) * dy) / (dx * dx + dy * dy))), ex = x - s.a.x - u * dx, ey = y - s.a.y - u * dy; return Math.Sqrt(ex * ex + ey * ey); }

        // Dónde va cada pila: ninguna encima de otra vía y, con eso, los vanos lo más iguales que se pueda. De metro en metro.
        static List<double> Vanos(int a, int b, Func<double, bool> estorba)
        {
            int n = b - a; if (n <= VanoMinimoM) return new List<double> { a, b }; var cuesta = Enumerable.Repeat(double.MaxValue, n + 1).ToArray(); var de = new int[n + 1]; cuesta[0] = 0;
            for (int i = 1; i <= n; i++)
            {
                double pega = i < n && estorba(a + i) ? 1e6 : 0;
                for (int k = 0; k < i; k++)
                {
                    if (cuesta[k] == double.MaxValue) continue; double l = i - k, c = cuesta[k] + Math.Pow(l - VanoQuieroM, 2) / VanoQuieroM + (l < VanoMinimoM ? 1e4 : l > VanoMaximoM ? 1e4 + 100 * (l - VanoMaximoM) : 0) + pega;
                    if (c < cuesta[i]) { cuesta[i] = c; de[i] = k; }
                }
            }
            var r = new List<double>(); for (int i = n; i > 0; i = de[i]) r.Insert(0, a + i); r.Insert(0, a); return r;
        }

        // Los trozos de unas vías, con lo que se levantan del suelo. Los de las que suben son más cortos.
        static List<((double x, double y) a, (double x, double y) b, double alto)> Trozos(Trazado t, IEnumerable<Pieza> piezas) => piezas.SelectMany(p =>
        {
            var l = Segmentos(new[] { p }); if (t.Alzado.De(p) == null) return l.Select(q => (q.a, q.b, 0.0)); double s = 0;
            return l.SelectMany(q =>
            {
                double de = s, largo = Math.Sqrt(Math.Pow(q.b.x - q.a.x, 2) + Math.Pow(q.b.y - q.a.y, 2)); s += largo; int n = (int)Math.Ceiling(largo / 10); (double, double) En(int i) => (q.a.x + (q.b.x - q.a.x) * i / n, q.a.y + (q.b.y - q.a.y) * i / n);
                return Enumerable.Range(0, n).Select(i => (En(i), En(i + 1), t.AltoSobreElSuelo(p, de + largo * (i + 0.5) / n)));
            }).ToList();
        }).ToList();

        // ---- catenaria

        const double HiloM = 5.3, DescentradoM = 0.2, PosteM = 3.2;
        const int CeldasEntrePostes = 3;    // 40,5 m

        /// <summary>
        /// Un poste cada 40,5 m en las vías con catenaria. Entre dos vías a 4,50 m no cabe un poste, así que donde hay varias
        /// juntas va un pórtico que las cruza todas.
        /// </summary>
        public static List<PiezaMontada> Catenaria(Trazado original)
        {
            var t = original.ConLinea(CeldasDeLinea); var uniones = t.Uniones(); var metalicos = Puentes(original).Where(p => p.Metalico).ToList(); var r = CatenariaDeCurvas(t, uniones, metalicos);
            foreach (var g in t.Piezas.Where(p => p.Curva == null).GroupBy(p => Malla.De(p.X)).OrderBy(g => g.Key)) CatenariaDeRectas(r, t, uniones, metalicos, g.Key, g.ToList());
            return r;
        }

        // La de las vías de una de las cuadrículas. Aquí las columnas y las filas son las suyas.
        static void CatenariaDeRectas(List<PiezaMontada> r, Trazado t, Dictionary<(int x, int fila), Trazado.Union> uniones, List<PuenteMontado> metalicos, int malla, List<Pieza> vias)
        {
            var hilo = vias.Where(t.Electrificada).ToList(); if (hilo.Count == 0) return;
            var finales = new HashSet<int>();       // donde empieza o acaba el hilo de alguna vía
            bool Sigue(Trazado.Punta p) => !p.DeCurva && t.Electrificada(p.Pieza);
            foreach (var p in hilo) { if (!uniones[p.Inicio].Izquierda.Any(Sigue)) finales.Add(p.X); if (!uniones[p.Fin].Derecha.Any(Sigue)) finales.Add(p.FinX); }
            int primera = finales.Min(), ultima = finales.Max();
            var columnas = finales.Concat(Enumerable.Range(0, (ultima - primera) / CeldasEntrePostes + 1).Select(i => primera + i * CeldasEntrePostes).Where(x => !finales.Any(f => Math.Abs(f - x) < 2))).OrderBy(x => x).ToList();

            // Filas de las vías que cruzan una columna. En una diagonal, la fila tiene decimales.
            List<double> Filas(int x, IEnumerable<Pieza> cuales) => cuales.Where(p => p.X <= x && p.FinX >= x).Select(p => p.Fila + p.Baja * (double)(x - p.X) / (p.FinX - p.X)).Select(f => Math.Round(f, 4)).Distinct().OrderBy(f => f).ToList();
            // El último poste se retira un poco si allí hay un foso.
            Postura Punto(int x, double f)
            {
                var p = Malla.Postura(x, f, 90); return t.Objetos.Any(o => o.X == x && o.Fila == f && t.Ficha(o).RadioM > 0) ? p.Mover(0, hilo.Any(h => h.X == x) ? 2.5 : -2.5) : p;
            }
            // Una curva que cruza, o una recta de otra dirección, puede pasar justo por donde va un poste. Entonces va al otro lado o, si tampoco cabe, el hilo sigue hasta el siguiente.
            var curvas = Trozos(t, t.Piezas.Where(p => p.Curva != null || Malla.De(p.X) != malla)); bool Cabe(Postura p) => Libre(curvas, p, 0) && !EnMetalico(metalicos, p);
            double Lado(int columna) => columna % 2 == 0 ? DescentradoM : -DescentradoM;   // en zigzag, hacia abajo y hacia arriba

            for (int k = 0; k < columnas.Count; k++)
            {
                int x = columnas[k]; var con = new HashSet<double>(Filas(x, hilo)); var juntas = new List<double>(); string soporte = Lado(k) < 0 ? "Empuja" : "Tira", contrario = Lado(k) < 0 ? "Tira" : "Empuja";
                void Grupo()
                {
                    if (juntas.Any(con.Contains))
                    {
                        var aqui = Punto(x, juntas[0]);
                        double ancho = (juntas[juntas.Count - 1] - juntas[0]) * Trazado.SeparacionM; bool derecha = Cabe(aqui.Mover(ancho + PosteM, 0)), izquierda = Cabe(aqui.Mover(-PosteM, 0));
                        if (juntas.Count == 1) { if (derecha || izquierda) r.Add(new PiezaMontada { Modelo = Hilos + "Poste_Catenaria_" + (derecha ? soporte : contrario), Postura = derecha ? aqui : aqui.Mover(0, 0, 180) }); }
                        else if (derecha && izquierda)
                        {
                            int n = new[] { 2, 3, 4, 6 }.First(m => m == 6 || (m - 1) * Trazado.SeparacionM >= ancho - 0.01);
                            double estira = (ancho + 2 * PosteM) / ((n - 1) * Trazado.SeparacionM + 2 * PosteM);
                            r.Add(new PiezaMontada { Modelo = Hilos + "Portico_" + n, Postura = aqui.Mover(PosteM * (estira - 1), 0), Ancho = estira });
                            foreach (double f in juntas.Where(con.Contains)) r.Add(new PiezaMontada { Modelo = Hilos + "Soporte_Portico_" + soporte, Postura = aqui.Mover((f - juntas[0]) * Trazado.SeparacionM, 0) });
                        }
                    }
                    juntas.Clear();
                }
                foreach (double f in Filas(x, vias)) { if (juntas.Count > 0 && f - juntas[juntas.Count - 1] > 1.5) Grupo(); juntas.Add(f); }
                Grupo();
                if (k + 1 == columnas.Count) continue;
                foreach (double f in con)       // los cables, rectos hasta la columna siguiente
                    foreach (double g in Llegadas(t, hilo, x, f, columnas[k + 1]))
                    {
                        var a = Punto(x, f).Mover(Lado(k), 0); var b = Punto(columnas[k + 1], g).Mover(Lado(k + 1), 0); double d = Math.Sqrt(Math.Pow(b.X - a.X, 2) + Math.Pow(b.Z - a.Z, 2)); int vano = d < 38 ? 30 : 50;
                        r.Add(new PiezaMontada { Modelo = Hilos + "Vano_" + vano, Postura = new Postura(a.X, a.Z, Postura.Entre((a.X, a.Z), (b.X, b.Z)).Rumbo), AlturaM = HiloM, Largo = d / vano });
                    }
            }
        }

        /// <summary>Dónde queda cada poste de la catenaria, contando las dos patas de los pórticos.</summary>
        internal static IEnumerable<Postura> Postes(Trazado t)
        {
            foreach (var p in Catenaria(t))
                if (p.Modelo.StartsWith(Hilos + "Poste_", StringComparison.Ordinal)) yield return p.Postura.Mover(PosteM, 0);
                else if (p.Modelo.StartsWith(Hilos + "Portico_", StringComparison.Ordinal)) { int n = int.Parse(p.Modelo.Substring((Hilos + "Portico_").Length)); yield return p.Postura.Mover(-PosteM * p.Ancho, 0); yield return p.Postura.Mover(((n - 1) * Trazado.SeparacionM + PosteM) * p.Ancho, 0); }
        }

        static List<((double x, double y) a, (double x, double y) b)> Segmentos(IEnumerable<Pieza> piezas) => piezas.SelectMany(p => p.Esquinas.Zip(p.Esquinas.Skip(1), (a, b) => (a, b))).ToList();
        // Si ahí cabe un poste de una vía que va a esa altura: ni queda encima de otra que vaya más o menos a la misma, ni pasa por encima el tablero de una más alta.
        static bool Libre(List<((double x, double y) a, (double x, double y) b, double alto)> trozos, Postura p, double alto) => !trozos.Any(s =>
        {
            double sube = s.alto - alto; if (sube < -4 || sube > Alzado.AltoM + 2) return false; double dx = s.b.x - s.a.x, dy = s.b.y - s.a.y, u = Math.Max(0, Math.Min(1, ((p.X - s.a.x) * dx + (-p.Z - s.a.y) * dy) / (dx * dx + dy * dy)));
            double x = Math.Abs(p.X - s.a.x - u * dx), y = Math.Abs(-p.Z - s.a.y - u * dy); return sube > 3 ? x * x + y * y < 4.6 * 4.6 : x + y < 2.4;
        });

        // Un puente metálico tiene sus vigas donde iría el poste: el hilo pasa por dentro sin él.
        static bool EnMetalico(List<PuenteMontado> metalicos, Postura p) => metalicos.Any(m => m.Linea[0].Relativa(p) is var (derecha, avance, _) && Math.Abs(derecha) < 5 && avance > -1.5 && avance < m.Vanos * m.VanoM + 1.5);

        /// <summary>Lo que puede medir un vano: en recta, y en un arco de 190 m o en una rampa.</summary>
        const double VanoRectaM = 40.5, VanoArcoM = 25;

        // Las curvas llevan sus propios postes, a un lado de la vía, y el hilo va recto de uno a otro.
        static List<PiezaMontada> CatenariaDeCurvas(Trazado t, Dictionary<(int x, int fila), Trazado.Union> uniones, List<PuenteMontado> metalicos)
        {
            var r = new List<PiezaMontada>(); var con = t.Curvas.Where(t.Electrificada).OrderBy(p => p.Curva.Clave, StringComparer.Ordinal).ToList(); if (con.Count == 0) return r;
            var trozos = Trozos(t, t.Piezas); bool Libre(Postura p, double alto) => Montaje.Libre(trozos, p, alto) && !EnMetalico(metalicos, p);
            var puestos = new HashSet<(int, int)>();        // los puntos donde se juntan dos curvas llevan un solo poste
            foreach (var pieza in con)
            {
                var c = pieza.Curva; var eje = new Eje(c.Esquinas.Select(e => (e.x, -e.y)));
                // Dónde va cada poste, y cuánto gira la vía ahí. En una unión con la cuadrícula ya hay hilo al que atarse.
                var sitios = new List<(double s, double giro, bool poste)> { (0, 0, Suyo(pieza.Inicio)) };
                foreach (var z in c.Trechos)
                {
                    double falta = z.DesdeM + z.LargoM - sitios[sitios.Count - 1].s, vano = z.Giro == 0 && t.Alzado.De(pieza) == null ? VanoRectaM : VanoArcoM; if (falta < vano - 4 && z.DesdeM + z.LargoM < c.LargoM - 0.01) continue;
                    int n = (int)Math.Ceiling(falta / vano - 0.01); double desde = sitios[sitios.Count - 1].s;
                    for (int i = 1; i <= n; i++) sitios.Add((desde + falta * i / n, z.Giro, true));
                }
                sitios[sitios.Count - 1] = (c.LargoM, 0, Suyo(pieza.Fin));
                bool Suyo((int, int) punto) => uniones[punto].Todas.All(q => q.DeCurva || !t.Electrificada(q.Pieza)) && puestos.Add(punto);

                Postura? antes = null; int lado = 1; double desdeAlto = 0;
                for (int k = 0; k < sitios.Count; k++)
                {
                    var (s, giro, poste) = sitios[k]; var via = eje.En(s); double alto = t.AltoSobreElSuelo(pieza, s); double fuera = giro != 0 ? -Math.Sign(giro) * DescentradoM : k == 0 || k == sitios.Count - 1 ? 0 : (k % 2 == 0 ? DescentradoM : -DescentradoM);
                    if (poste)
                    {
                        if (!Libre(via.Mover(lado * PosteM, 0), alto) && Libre(via.Mover(-lado * PosteM, 0), alto)) lado = -lado;
                        if (fuera == 0) fuera = DescentradoM * lado;
                        if (Libre(via.Mover(lado * PosteM, 0), alto)) r.Add(new PiezaMontada { Modelo = Hilos + "Poste_Catenaria_" + (fuera * lado < 0 ? "Empuja" : "Tira"), Postura = lado > 0 ? via : via.Mover(0, 0, 180), AlturaM = alto });
                    }
                    var hilo = via.Mover(fuera, 0);
                    if (antes is Postura a) { double d = Math.Sqrt(Math.Pow(hilo.X - a.X, 2) + Math.Pow(hilo.Z - a.Z, 2)); int vano = d < 38 ? 30 : 50; r.Add(new PiezaMontada { Modelo = Hilos + "Vano_" + vano, Postura = new Postura(a.X, a.Z, Postura.Entre((a.X, a.Z), (hilo.X, hilo.Z)).Rumbo), AlturaM = HiloM + desdeAlto, Cuesta = (alto - desdeAlto) / d, Largo = d / vano }); }
                    antes = hilo; desdeAlto = alto;
                }
            }
            return r;
        }

        // En qué filas de la columna de destino está cada vía con hilo que sale de esa fila de la de origen.
        static IEnumerable<double> Llegadas(Trazado t, List<Pieza> hilo, int x, double fila, int destino)
        {
            var r = new HashSet<double>(); var vistas = new HashSet<Pieza>();
            var cola = new Stack<Pieza>(hilo.Where(p => p.X <= x && p.FinX > x && Math.Abs(p.Fila + p.Baja * (double)(x - p.X) / (p.FinX - p.X) - fila) < 0.01));
            while (cola.Count > 0)
            {
                var p = cola.Pop(); if (!vistas.Add(p)) continue;
                if (p.FinX >= destino) { r.Add(Math.Round(p.Fila + p.Baja * (double)(destino - p.X) / (p.FinX - p.X), 4)); continue; }
                foreach (var s in hilo.Where(s => s.X == p.FinX && s.Fila == p.FinFila && Math.Abs(s.Baja - p.Baja) <= 1)) cola.Push(s);
            }
            return r;
        }
    }
}
