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
        public bool Contiene(int x, int fila) => x >= X && x <= HastaX && fila >= Fila && fila <= HastaFila;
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
        const int Candidatos = 16, Vueltas = 60;
        /// <summary>En el mapa se va más lejos que en una playa, y también más deprisa.</summary>
        const double VelocidadMaxKmh = 60;

        public Zona ZonaEn(int x, int fila) => Zonas.FirstOrDefault(z => z.Contiene(x, fila));

        /// <summary>Si ahí se puede cargar esa mercancía. Descargar se puede en cualquier sitio.</summary>
        public bool Da(Catalogo cat, int x, int fila, string mercancia) => CargarEnTodas || (ZonaEn(x, fila) is Zona z && cat.Mundo.Zona(z.Tipo).Mercancias.Contains(mercancia));

        /// <summary>Las cosas distintas que necesita una zona, como mucho.</summary>
        const int NecesitaMaximo = 3;

        /// <summary>
        /// Lo que le hace falta a cada zona, de lo que dan las demás. Primero, lo principal de cada una; después se busca quien quiera
        /// lo que todavía no quiere nadie, empezando por lo más difícil de colocar, y al final se completa. Así, lo que da cualquier zona le sirve a otra, si puede ser.
        /// </summary>
        public Dictionary<Zona, List<Peticion>> Necesidades(Catalogo cat)
        {
            var puede = Zonas.ToDictionary(z => z, z => cat.Mundo.Zona(z.Tipo).Pide.Where(p => Zonas.Any(o => o != z && cat.Mundo.Zona(o.Tipo).Mercancias.Contains(p.Mercancia))).ToList());
            var r = Zonas.ToDictionary(z => z, z => puede[z].Take(1).ToList());
            foreach (string m in Zonas.SelectMany(z => cat.Mundo.Zona(z.Tipo).Mercancias).Distinct().Where(m => !r.Values.Any(l => l.Any(p => p.Mercancia == m))).OrderBy(m => puede.Values.Count(l => l.Any(p => p.Mercancia == m))).ToList())
                if (Zonas.Where(z => r[z].Count < NecesitaMaximo && puede[z].Any(p => p.Mercancia == m)).OrderBy(z => r[z].Count).ThenBy(z => puede[z].FindIndex(p => p.Mercancia == m)).FirstOrDefault() is Zona quien) r[quien].Add(puede[quien].First(p => p.Mercancia == m));
            foreach (var z in Zonas) r[z].AddRange(puede[z].Except(r[z]).Take(NecesitaMaximo - r[z].Count).ToList());
            return r;
        }

        /// <summary>
        /// Reparte por un mapa las zonas que se piden, alrededor de una playa ya hecha, y levanta lo que hay en ellas. Con la misma
        /// semilla sale siempre lo mismo. Los cargaderos que trajera la playa se quitan: los pone el jugador. «Escarpado», de 0 a 100, es
        /// cuántos montes hay por medio y lo altos que son. No cambia dónde caen las zonas.
        /// </summary>
        public static (Mundo mundo, Trazado trazado) Inventar(Catalogo cat, Trazado playa, IEnumerable<string> zonas, string tamano, ulong semilla, int escarpado = 0)
        {
            var fichas = zonas.Distinct().Select(cat.Mundo.Zona).ToList(); var t = cat.Mundo.Tamanos.First(x => x.Id == tamano);
            if (fichas.Count > t.Zonas) throw new ArgumentException($"En un mapa {t.Nombre.ToLowerInvariant()} caben {t.Zonas} zonas");
            var azar = new Azar(semilla); int ancho = cat.Mundo.Celdas, alto = cat.Mundo.Filas;
            // La salida se queda a la derecha. La playa cae más arriba o más abajo según el mapa.
            int derecha = playa.Limites.XMax, arriba = -(int)(t.Filas * (0.42 + 0.01 * azar.Entre(0, 16)));
            var limites = new Trazado.Terreno { XMin = derecha - t.Celdas, XMax = derecha, FilaMin = arriba, FilaMax = arriba + t.Filas };
            var piezas = playa.Piezas.ToList();
            var ocupado = (x0: piezas.Min(p => p.X) - LadosPlaya, y0: piezas.Min(p => Math.Min(p.Fila, p.FinFila)) - AlrededorPlaya, x1: derecha, y1: piezas.Max(p => Math.Max(p.Fila, p.FinFila)) + AlrededorPlaya);
            var lugares = cat.Mundo.Lugares.ToList(); azar.Barajar(lugares);
            // Las de costa van primero, porque solo pueden ir en un borde; las demás, sin orden.
            azar.Barajar(fichas); fichas = fichas.OrderBy(f => f.Costa ? 0 : 1).ToList();

            for (int vuelta = 0; vuelta < Vueltas; vuelta++)
            {
                var m = new Mundo { Tamano = tamano, Semilla = semilla.ToString() };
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
                        buenos++; double d = m.Zonas.Select(z => Metros(z.X - x, z.Fila - y)).DefaultIfEmpty(0).Min();
                        if (d > lejos) { lejos = d; mejor = new Zona { Tipo = f.Id, X = x, Fila = y, HastaX = x + ancho, HastaFila = y + alto, Girada = girada }; }
                    }
                    if (mejor == null) break;
                    mejor.Nombre = string.Format(f.Rotulo, lugares[m.Zonas.Count]); m.Zonas.Add(mejor);
                }
                if (m.Zonas.Count != fichas.Count) continue;
                var punta = piezas.Where(p => p.Fila == playa.Salida.Fila && p.FinFila == p.Fila).OrderBy(p => p.X).First();
                m.Relieve = Relieve.Inventar(escarpado, limites, ocupado, punta.Inicio, m.Zonas, m.Mar(cat), semilla);
                return (m, playa.EnMundo(limites, VelocidadMaxKmh, m.Zonas.SelectMany(z => Levantar(z, cat.Mundo.Zona(z.Tipo), azar)).ToList()).ConRelieve(m.Relieve));
            }
            throw new InvalidOperationException("No se ha encontrado sitio para las zonas");
        }

        static double Metros(int celdas, int filas) => Math.Sqrt(Math.Pow(celdas * Trazado.CeldaM, 2) + Math.Pow(filas * Trazado.SeparacionM, 2));

        static IEnumerable<Trazado.Objeto> Levantar(Zona z, FichaZona f, Azar azar)
        {
            foreach (var o in f.Objetos)
                foreach (int fila in o.Filas)
                {
                    if (o.Faltan > 0 && azar.Entre(1, 100) <= o.Faltan * 100) continue;
                    yield return En(z, o, fila, azar.Elegir(o.Tipos));
                }
        }
        static Trazado.Objeto En(Zona z, ObjetoDeZona o, int fila, string tipo) => new Trazado.Objeto { Tipo = tipo, X = z.Girada ? z.HastaX - o.X : z.X + o.X, Fila = z.Girada ? z.HastaFila - fila : z.Fila + fila, Girado = o.Girado != z.Girada };

        /// <summary>
        /// Dónde irán los edificios que le salgan a una zona, por orden: primero los huecos con los que nació, como en los pueblos, y después cada barrio nuevo.
        /// El tipo de cada una depende solo de su sitio. Puede que en alguno haya ya algo.
        /// </summary>
        internal static IEnumerable<Trazado.Objeto> Solares(Catalogo cat, Zona z)
        {
            var f = cat.Mundo.Zona(z.Tipo);
            foreach (var o in f.Objetos.Where(o => o.Faltan > 0).Concat(f.Barrios.SelectMany(b => b.Objetos)))
                foreach (int fila in o.Filas) yield return En(z, o, fila, o.Tipos[(o.X * 7 + fila / Math.Max(1, o.Cada)) % o.Tipos.Count]);
        }

        // ---- lo que solo se ve

        /// <summary>Un trozo de suelo distinto del campo, en celdas y filas del trazado.</summary>
        public sealed class Suelo { public string Tipo; public double X, Fila, HastaX, HastaFila; }
        /// <summary>Un modelo suelto, en metros del plano. El rumbo es el de <see cref="Colocado"/>.</summary>
        public sealed class Adorno { public string Modelo; public double DerechaM, AbajoM, Rumbo; }

        /// <summary>El suelo de un barrio sale con su primer edificio: por eso hace falta saber qué hay construido.</summary>
        public IEnumerable<Suelo> Suelos(Catalogo cat, Trazado t) => Zonas.SelectMany(z => cat.Mundo.Zona(z.Tipo).Suelos.Concat(cat.Mundo.Zona(z.Tipo).Barrios
            .Where(b => b.Objetos.Any(o => o.Filas.Any(fila => { var q = En(z, o, fila, null); return t.Objetos.Any(x => x.X == q.X && x.Fila == q.Fila); }))).SelectMany(b => b.Suelos)).Select(s => z.Girada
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
        /// <summary>Las que caben como mucho.</summary>
        public int Zonas;
    }

    /// <summary>Un tipo de zona. Los sitios se cuentan desde su esquina de arriba a la izquierda; las de costa tienen el mar abajo.</summary>
    public sealed class FichaZona
    {
        public string Id, Nombre;
        /// <summary>Cómo se llama en el mapa: «Mina de {0}».</summary>
        public string Rotulo;
        public List<string> Mercancias = new List<string>();
        public bool Costa;
        /// <summary>Aquí vive gente, que viaja en los trenes de viajeros. Ver Viajeros.cs.</summary>
        public bool Viajeros;
        /// <summary>Lo que puede pedir, si alguna otra zona lo da. Primero, lo que más falta le hace.</summary>
        public List<Peticion> Pide = new List<Peticion>();
        /// <summary>Lo que se le va añadiendo al crecer, por orden.</summary>
        public List<Barrio> Barrios = new List<Barrio>();
        public List<Mundo.Suelo> Suelos = new List<Mundo.Suelo>();
        public List<ObjetoDeZona> Objetos = new List<ObjetoDeZona>();
        public List<AdornoDeZona> Adornos = new List<AdornoDeZona>();
    }

    /// <summary>Una mercancía que le hace falta a una zona, y para qué: «los hornos», «apuntalar las galerías».</summary>
    public sealed class Peticion { public string Mercancia, Para; }

    /// <summary>Un trozo de zona que se construye al crecer, de edificio en edificio.</summary>
    public sealed class Barrio { public List<Mundo.Suelo> Suelos = new List<Mundo.Suelo>(); public List<ObjetoDeZona> Objetos = new List<ObjetoDeZona>(); }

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
