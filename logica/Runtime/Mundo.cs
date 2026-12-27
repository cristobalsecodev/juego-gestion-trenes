using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>Un sitio del mapa donde se produce algo. Mide lo mismo que todas, y dentro queda sitio para vías y cargaderos.</summary>
    public sealed class Zona
    {
        public string Tipo, Nombre;
        /// <summary>Su esquina de arriba a la izquierda y la de abajo a la derecha, en la cuadrícula del trazado.</summary>
        public int X, Fila, HastaX, HastaFila;
        /// <summary>Con media vuelta: lo que en la ficha está arriba queda abajo.</summary>
        public bool Girada;
        /// <summary>Cuál de las formas de su tipo tiene: 0 la primera. Así, los pueblos de un mapa no salen iguales.</summary>
        public int Forma;
        /// <summary>Si un punto está dentro, también si es de una cuadrícula girada.</summary>
        public bool Contiene(int x, int fila) { (x, fila) = Malla.EnLaPrimera(x, fila); return x >= X && x <= HastaX && fila >= Fila && fila <= HastaFila; }
    }

    /// <summary>
    /// El mundo de una partida: sus zonas, y dónde se puede cargar cada cosa. Lo que se construye está en el <see cref="Trazado"/>,
    /// también las fábricas y las casas con las que nace cada zona, que son edificios como los demás.
    /// </summary>
    public sealed class Mundo
    {
        public string Tamano;
        public string Semilla;
        /// <summary>Si los cargaderos valen en cualquier sitio. Ya no se puede elegir: cada uno carga solo lo que da la zona en la que está. Queda para las partidas en las que se eligió.</summary>
        public bool CargarEnTodas;
        public List<Zona> Zonas = new List<Zona>();
        /// <summary>Sus montes, o null si es llano.</summary>
        public Relieve Relieve;

        // Lo que se separan dos zonas, y lo que se deja libre alrededor de la playa, en celdas y filas.
        const int HuecoX = 6, HuecoFilas = 20, MargenX = 3, MargenFilas = 3, LadosPlaya = 14, AlrededorPlaya = 16;
        const int Candidatos = 16, Vueltas = 72, VueltasPorPareja = 3;
        // Lo que se separa una zona de las dos líneas, en metros. Así el jugador puede llevar otra vía entre las dos.
        const double JuntoALinea = 40;
        /// <summary>Al repartir las zonas, lo que hay entre dos pueblos cuenta como si fuera tantas veces menos: así quedan lejos, y entre ellos hay viaje.</summary>
        const double PueblosLejos = 2;

        public Zona ZonaEn(int x, int fila) => Zonas.FirstOrDefault(z => z.Contiene(x, fila));

        /// <summary>Si ahí se puede cargar esa mercancía. Descargar se puede en cualquier sitio.</summary>
        public bool Da(Catalogo cat, int x, int fila, string mercancia) => CargarEnTodas || (ZonaEn(x, fila) is Zona z && cat.Mundo.Zona(z.Tipo).Mercancias.Contains(mercancia));

        /// <summary>Las cosas distintas que necesita una zona, como mucho.</summary>
        const int NecesitaMaximo = 3;

        /// <summary>
        /// Lo que le hace falta a cada zona, de lo que dan las demás. Primero, lo principal de cada una; después se busca quien quiera
        /// lo que todavía no quiere nadie, empezando por lo más difícil de colocar, y al final se completa. Así, lo que da cualquier zona le sirve a otra, si puede ser.
        /// Si hay varias del mismo tipo, cada una empieza por una cosa distinta.
        /// </summary>
        public Dictionary<Zona, List<Peticion>> Necesidades(Catalogo cat)
        {
            var puede = Zonas.ToDictionary(z => z, z => cat.Mundo.Zona(z.Tipo).Pide.Where(p => Zonas.Any(o => o != z && cat.Mundo.Zona(o.Tipo).Mercancias.Contains(p.Mercancia))).ToList());
            foreach (var iguales in Zonas.GroupBy(z => z.Tipo)) foreach (var (z, i) in iguales.Select((z, i) => (z, i))) if (puede[z].Count > 0) puede[z] = puede[z].Skip(i % puede[z].Count).Concat(puede[z].Take(i % puede[z].Count)).ToList();
            var r = Zonas.ToDictionary(z => z, z => puede[z].Take(1).ToList());
            foreach (string m in Zonas.SelectMany(z => cat.Mundo.Zona(z.Tipo).Mercancias).Distinct().Where(m => !r.Values.Any(l => l.Any(p => p.Mercancia == m))).OrderBy(m => puede.Values.Count(l => l.Any(p => p.Mercancia == m))).ToList())
                if (Zonas.Where(z => r[z].Count < NecesitaMaximo && puede[z].Any(p => p.Mercancia == m)).OrderBy(z => r[z].Count).ThenBy(z => puede[z].FindIndex(p => p.Mercancia == m)).FirstOrDefault() is Zona quien) r[quien].Add(puede[quien].First(p => p.Mercancia == m));
            foreach (var z in Zonas) r[z].AddRange(puede[z].Except(r[z]).Take(NecesitaMaximo - r[z].Count).ToList());
            return r;
        }

        /// <summary>
        /// Reparte por un mapa las zonas que se piden, alrededor de una playa ya hecha, y levanta lo que hay en ellas. Con la misma
        /// semilla sale siempre lo mismo. Los cargaderos que trajera la playa se quitan: los pone el jugador. «Escarpado», de 0 a 100, es
        /// cuántos montes hay por medio, lo altos que son y lo empinadas que son las cuestas. No cambia dónde caen las zonas, ni tampoco que haya río. Los trenes llegan y se van por dos túneles que hay en dos esquinas, al azar. Las zonas dejan sitio para la vía de cada uno, pero sin poner: la hace el jugador. Los pueblos se pueden repetir, si el mapa es grande; las demás zonas no.
        /// </summary>
        public static (Mundo mundo, Trazado trazado) Inventar(Catalogo cat, Trazado playa, IEnumerable<string> zonas, string tamano, ulong semilla, int escarpado = 0, bool rio = false)
        {
            var fichas = zonas.GroupBy(z => z).SelectMany(g => Enumerable.Repeat(cat.Mundo.Zona(g.Key), cat.Mundo.Zona(g.Key).Viajeros ? g.Count() : 1)).ToList(); var t = cat.Mundo.Tamanos.First(x => x.Id == tamano);
            if (fichas.Count > t.Zonas) throw new ArgumentException($"En un mapa {t.Nombre.ToLowerInvariant()} caben {t.Zonas} zonas");
            if (fichas.Count(f => f.Viajeros) > t.Pueblos) throw new ArgumentException($"En un mapa {t.Nombre.ToLowerInvariant()} caben {t.Pueblos} pueblos");
            var azar = new Azar(semilla); int ancho = cat.Mundo.Celdas, alto = cat.Mundo.Filas;
            // La playa se queda a la derecha, y cae más arriba o más abajo según el mapa.
            // Entre ella y el borde cabe la curva de una línea que vaya a cualquiera de sus dos esquinas.
            int derecha = Math.Max(playa.Limites.XMax, playa.Salida.X + 40), arriba = -(int)(t.Filas * (0.42 + 0.01 * azar.Entre(0, 16)));
            var limites = new Trazado.Terreno { XMin = derecha - t.Celdas, XMax = derecha, FilaMin = arriba, FilaMax = arriba + t.Filas };
            var piezas = playa.Piezas.ToList();
            var ocupado = (x0: piezas.Min(p => p.X) - LadosPlaya, y0: piezas.Min(p => Math.Min(p.Fila, p.FinFila)) - AlrededorPlaya, x1: derecha, y1: piezas.Max(p => Math.Max(p.Fila, p.FinFila)) + AlrededorPlaya);
            var lugares = cat.Mundo.Lugares.ToList(); azar.Barajar(lugares);
            // Las de costa van primero, porque solo pueden ir en un borde; las demás, sin orden.
            azar.Barajar(fichas); fichas = fichas.OrderBy(f => f.Costa ? 0 : 1).ToList();
            // En qué esquinas acaban las dos líneas. Tienen su propio azar. Si con unas no caben las zonas, se prueba con otras.
            var vacio = playa.EnMundo(limites, Enumerable.Empty<Trazado.Objeto>()); var parejas = Esquina.Parejas(semilla);
            var hechas = new Trazado[parejas.Count];

            for (int vuelta = 0; vuelta < Vueltas; vuelta++)
            {
                var m = new Mundo { Tamano = tamano, Semilla = semilla.ToString() }; int cual = vuelta / VueltasPorPareja % parejas.Count;
                var con = hechas[cual] = hechas[cual] ?? vacio.ConTuneles(parejas[cual].llegada, parejas[cual].salida); if (con == null) continue; ocupado.x0 = con.Piezas.Where(p => p.Curva == null && p.Fila == playa.Salida.Fila).Min(p => p.X) - LadosPlaya; var lineas = con.PorDondeVanLasLineas().SelectMany(l => l).Where((p, i) => i % 4 == 0).ToList();
                foreach (var f in fichas)
                {
                    // De varios sitios al azar donde cabe, el que queda más lejos de lo ya puesto: así se reparten por todo el mapa.
                    Zona mejor = null; double lejos = -1;
                    for (int i = 0, buenos = 0; i < 40 * Candidatos && buenos < Candidatos; i++)
                    {
                        bool girada = azar.Entre(0, 1) == 1; int x = azar.Entre(limites.XMin + MargenX, limites.XMax - MargenX - ancho);
                        int y = !f.Costa ? azar.Entre(limites.FilaMin + MargenFilas, limites.FilaMax - MargenFilas - alto) : girada ? limites.FilaMin : limites.FilaMax - alto;
                        if (x < ocupado.x1 && x + ancho > ocupado.x0 && y < ocupado.y1 && y + alto > ocupado.y0) continue;
                        if (m.Zonas.Any(z => x < z.HastaX + HuecoX && x + ancho > z.X - HuecoX && y < z.HastaFila + HuecoFilas && y + alto > z.Fila - HuecoFilas)) continue;
                        if (lineas.Any(p => p.x > x * Trazado.CeldaM - JuntoALinea && p.x < (x + ancho) * Trazado.CeldaM + JuntoALinea && p.y > y * Trazado.SeparacionM - JuntoALinea && p.y < (y + alto) * Trazado.SeparacionM + JuntoALinea)) continue;
                        buenos++; double d = m.Zonas.Select(z => Metros(z.X - x, z.Fila - y) / (f.Viajeros && z.Tipo == f.Id ? PueblosLejos : 1)).DefaultIfEmpty(0).Min();
                        if (d > lejos) { lejos = d; mejor = new Zona { Tipo = f.Id, X = x, Fila = y, HastaX = x + ancho, HastaFila = y + alto, Girada = girada, Forma = m.Zonas.Count(z => z.Tipo == f.Id) }; }
                    }
                    if (mejor == null) break;
                    mejor.Nombre = string.Format(f.Rotulo, lugares[m.Zonas.Count]); m.Zonas.Add(mejor);
                }
                if (m.Zonas.Count != fichas.Count) continue;
                var punta = piezas.Where(p => p.Fila == playa.Salida.Fila && p.FinFila == p.Fila).OrderBy(p => p.X).First();
                m.Relieve = Relieve.Inventar(escarpado, limites, ocupado, punta.Inicio, m.Zonas, m.Mar(cat), semilla, z => cat.Mundo.Zona(z.Tipo).Alta, rio, con.Bocas().ToList());
                return (m, con.SinUnir().EnMundo(limites, m.Zonas.SelectMany(z => Levantar(z, cat.Mundo.Zona(z.Tipo), azar)).ToList()).ConRelieve(m.Relieve));
            }
            throw new InvalidOperationException("No se ha encontrado sitio para las zonas");
        }

        static double Metros(int celdas, int filas) => Math.Sqrt(Math.Pow(celdas * Trazado.CeldaM, 2) + Math.Pow(filas * Trazado.SeparacionM, 2));

        static IEnumerable<Trazado.Objeto> Levantar(Zona z, FichaZona f, Azar azar)
        {
            foreach (var o in f.De(z).Objetos)
                foreach (int fila in o.Filas)
                {
                    if (o.Faltan > 0 && azar.Entre(1, 100) <= o.Faltan * 100) continue;
                    yield return En(z, o, fila, azar.Elegir(o.Tipos));
                }
        }
        static Trazado.Objeto En(Zona z, ObjetoDeZona o, int fila, string tipo) => new Trazado.Objeto { Tipo = tipo, X = z.Girada ? z.HastaX - o.X : z.X + o.X, Fila = z.Girada ? z.HastaFila - fila : z.Fila + fila, Girado = o.Girado != z.Girada };

        // ---- lo que solo se ve

        /// <summary>Un trozo de suelo distinto del campo, en celdas y filas del trazado.</summary>
        public sealed class Suelo { public string Tipo; public double X, Fila, HastaX, HastaFila; }
        /// <summary>Un modelo suelto, en metros del plano. El rumbo es el de <see cref="Colocado"/>.</summary>
        public sealed class Adorno { public string Modelo; public double DerechaM, AbajoM, Rumbo; }

        public IEnumerable<Suelo> Suelos(Catalogo cat) => Zonas.SelectMany(z => cat.Mundo.Zona(z.Tipo).De(z).Suelos.Select(s => z.Girada
            ? new Suelo { Tipo = s.Tipo, X = z.HastaX - s.HastaX, Fila = z.HastaFila - s.HastaFila, HastaX = z.HastaX - s.X, HastaFila = z.HastaFila - s.Fila }
            : new Suelo { Tipo = s.Tipo, X = z.X + s.X, Fila = z.Fila + s.Fila, HastaX = z.X + s.HastaX, HastaFila = z.Fila + s.HastaFila }));

        public IEnumerable<Adorno> Adornos(Catalogo cat)
        {
            foreach (var z in Zonas)
                foreach (var a in cat.Mundo.Zona(z.Tipo).Adornos)
                    for (int i = 0; i < Math.Max(1, a.Veces); i++)
                    {
                        double x = a.DerechaM + i * a.CadaM;
                        yield return z.Girada ? new Adorno { Modelo = a.Modelo, DerechaM = z.HastaX * Trazado.CeldaM - x, AbajoM = z.HastaFila * Trazado.SeparacionM - a.AbajoM, Rumbo = 270 }
                            : new Adorno { Modelo = a.Modelo, DerechaM = z.X * Trazado.CeldaM + x, AbajoM = z.Fila * Trazado.SeparacionM + a.AbajoM, Rumbo = 90 };
                    }
        }

        /// <summary>De qué lado está el mar: -1 si arriba del plano, 1 si abajo y 0 si no hay.</summary>
        public int Mar(Catalogo cat) => Zonas.Where(z => cat.Mundo.Zona(z.Tipo).Costa).Select(z => z.Girada ? -1 : 1).FirstOrDefault();
    }

    /// <summary>Con qué se hacen los mundos: «datos/mundo.json». Todas las zonas miden lo mismo.</summary>
    public sealed class FichaMundo
    {
        public int Celdas, Filas;
        public List<string> Lugares = new List<string>();
        public List<FichaTamano> Tamanos = new List<FichaTamano>();
        public List<FichaZona> Zonas = new List<FichaZona>();
        public FichaZona Zona(string id) => Zonas.FirstOrDefault(z => z.Id == id) ?? throw new KeyNotFoundException($"No se conoce la zona {id}");
    }

    public sealed class FichaTamano
    {
        public string Id, Nombre;
        public int Celdas, Filas;
        /// <summary>Las que caben como mucho, y cuántas de ellas pueden ser pueblos.</summary>
        public int Zonas, Pueblos = 1;
    }

    /// <summary>Un tipo de zona. Los sitios se cuentan desde su esquina de arriba a la izquierda; las de costa tienen el mar abajo.</summary>
    public sealed class FichaZona : FormaDeZona
    {
        public string Id, Nombre;
        /// <summary>Cómo se llama en el mapa: «Mina de {0}».</summary>
        public string Rotulo;
        public List<string> Mercancias = new List<string>();
        public bool Costa;
        /// <summary>Está en lo alto: hasta ella se sube, y de ella se baja cargado.</summary>
        public bool Alta;
        /// <summary>Aquí vive gente, que viaja en los trenes de viajeros. Ver Viajeros.cs.</summary>
        public bool Viajeros;
        /// <summary>Lo que puede pedir, si alguna otra zona lo da. Primero, lo que más falta le hace.</summary>
        public List<Peticion> Pide = new List<Peticion>();
        public List<AdornoDeZona> Adornos = new List<AdornoDeZona>();
        /// <summary>Las formas de la segunda, la tercera… que haya en un mapa. La primera es la suya.</summary>
        public List<FormaDeZona> OtrasFormas = new List<FormaDeZona>();
        public FormaDeZona De(Zona z) => z.Forma == 0 || OtrasFormas.Count == 0 ? this : OtrasFormas[(z.Forma - 1) % OtrasFormas.Count];
    }

    /// <summary>Lo que hay en una zona: el suelo y los edificios.</summary>
    public class FormaDeZona
    {
        public List<Mundo.Suelo> Suelos = new List<Mundo.Suelo>();
        public List<ObjetoDeZona> Objetos = new List<ObjetoDeZona>();
    }

    /// <summary>Una mercancía que le hace falta a una zona, y para qué: «los hornos», «apuntalar las galerías».</summary>
    public sealed class Peticion { public string Mercancia, Para; }

    /// <summary>Un edificio de una zona, o una hilera de ellos hacia abajo. De los tipos se elige uno al azar cada vez.</summary>
    public sealed class ObjetoDeZona
    {
        public List<string> Tipos = new List<string>();
        public int X, Fila, HastaFila, Cada;
        public bool Girado;
        /// <summary>Qué parte de la hilera se deja sin construir, de 0 a 1.</summary>
        public double Faltan;
        internal IEnumerable<int> Filas { get { for (int f = Fila; f <= Math.Max(Fila, HastaFila); f += Math.Max(1, Cada)) yield return f; } }
    }

    public sealed class AdornoDeZona { public string Modelo; public double DerechaM, AbajoM, CadaM; public int Veces; }
}
