using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    public enum OrdenPedido
    {
        /// <summary>Da igual cómo vayan.</summary>
        Libre,
        /// <summary>Los de cada mercancía, seguidos. En un tren de viajeros, los de cada clase.</summary>
        PorGrupos,
        /// <summary>Los grupos, además, en el orden del pedido, empezando por la locomotora.</summary>
        Exacto,
    }

    /// <summary>Vagones de una mercancía o, en un tren de viajeros, coches de un tipo.</summary>
    public sealed class LineaPedido
    {
        public string Mercancia, Subtipo;
        /// <summary>«primera», «segunda», «cafeteria», «literas» o «camas»: ver <see cref="FichaVagon.TipoDeCoche"/>. Null si pide vagones.</summary>
        public string Coche;
        public int Cantidad;
        public bool Vale(Vehiculo v) => !v.EsLocomotora && (Coche != null || v.EsCoche ? Coche == v.Vagon.TipoDeCoche : v.Mercancia == Mercancia && v.Subtipo == Subtipo);
        /// <summary>«de carbón», «de segunda», «con cafetería».</summary>
        public string De(Catalogo cat) => Coche != null ? DeCoche(Coche) : "de " + cat.NombreMercancia(Mercancia, Subtipo);
        public static string DeCoche(string tipo) => tipo == "cafeteria" ? "con cafetería" : "de " + tipo;
    }

    /// <summary>El tren que hay que formar.</summary>
    public sealed class Pedido
    {
        public int Numero;
        public string Destino;
        public OrdenPedido Orden;
        public List<LineaPedido> Lineas = new List<LineaPedido>();
        /// <summary>La rampa más dura del camino. Decide cuánto puede llevar cada locomotora.</summary>
        public double RampaMilesimas;
        /// <summary>Uno de los largos, que suelen necesitar dos locomotoras: ver <see cref="GeneradorPedidos.DeLosGrandes"/>.</summary>
        public bool Grande;

        /// <summary>La ficha de la unidad que se pide, que llega ya entera: solo hay que llevarla a por la gente. Null en los demás, que hay que formarlos.</summary>
        public string Unidad;
        /// <summary>Tiene que salir con gente dentro: es la carga de los trenes de viajeros, y la dan los pueblos.</summary>
        public bool ConViajeros;

        /// <summary>Se hace con coches o con una unidad, y no con vagones. Un pedido nunca mezcla las dos cosas.</summary>
        public bool DeViajeros => Unidad != null || Lineas.Any(l => l.Coche != null);

        /// <summary>«3 vagones de carbón, 2 de grano», o «3 coches de segunda, 1 con cafetería».</summary>
        public string Texto(Catalogo cat) => Unidad != null ? $"la {cat.Unidades[Unidad].Nombre}, con viajeros" : string.Join(", ", Lineas.Select((l, i) => l.Cantidad + (i > 0 ? "" : DeViajeros ? Coches(l.Cantidad) : l.Cantidad == 1 ? " vagón" : " vagones") + " " + l.De(cat)));
        static string Coches(int n) => n == 1 ? " coche" : " coches";

        /// <summary>
        /// Lo que le falta al tren para poder salir; vacío si está bien.
        /// <paramref name="desdeCabeza"/> son los vehículos empezando por el lado de la salida.
        /// </summary>
        public List<string> Revisar(IReadOnlyList<Vehiculo> desdeCabeza, Catalogo cat)
        {
            var faltas = new List<string>(); void Gente() { if (ConViajeros && desdeCabeza.Sum(v => v.Viajeros) == 0) faltas.Add("Faltan los viajeros: hay que parar en la estación de un pueblo para que suban"); }
            if (Unidad != null)
            {
                var ella = desdeCabeza.FirstOrDefault(v => v.FichaId == Unidad); if (ella == null) faltas.Add($"Este tren no es la {cat.Unidades[Unidad].Nombre}, que es la que se ha pedido");
                if (desdeCabeza.Any(v => v != ella)) faltas.Add("La unidad se va sola: hay que soltar lo demás"); Gente(); return faltas;
            }
            string Cuenta(string verbo, int n) => $"{verbo}{(n == 1 ? "" : "n")} {n}{(DeViajeros ? Coches(n) : "")} ";
            var vagones = desdeCabeza.Where(v => !v.EsLocomotora).ToList();
            var deLinea = desdeCabeza.Where(v => v.EsLocomotora && !v.DeManiobras).ToList();

            if (deLinea.Count == 0) faltas.Add("Falta enganchar una locomotora de línea");
            else if (desdeCabeza[0] != deLinea[0]) faltas.Add("La locomotora de línea tiene que ir delante, del lado de la salida");
            if (desdeCabeza.Any(v => v.EsLocomotora && v.DeManiobras)) faltas.Add("Hay que soltar la locomotora de maniobras");

            foreach (var l in Lineas)
            {
                int hay = vagones.Count(l.Vale);
                if (hay < l.Cantidad) faltas.Add(Cuenta("Falta", l.Cantidad - hay) + l.De(cat));
                if (hay > l.Cantidad) faltas.Add(Cuenta("Sobra", hay - l.Cantidad) + l.De(cat));
            }
            if (vagones.Any(v => v.EsCoche != DeViajeros)) faltas.Add((DeViajeros ? "Los vagones de mercancías" : "Los coches de viajeros") + " no van en este tren: hay que soltarlos");
            if (DeViajeros && vagones.FirstOrDefault(v => v.EsRama) is Vehiculo rama) faltas.Add($"El {rama.Vagon.Nombre} va siempre entero: no sirve para este tren");
            if (DeViajeros) foreach (var g in vagones.Where(v => v.EsCoche && !v.EsRama && !Lineas.Any(l => l.Vale(v))).GroupBy(v => v.Vagon.TipoDeCoche)) faltas.Add(Cuenta("Sobra", g.Count()) + LineaPedido.DeCoche(g.Key) + ", que no se ha pedido");
            else foreach (var g in vagones.Where(v => !v.EsCoche && !Lineas.Any(l => l.Vale(v))).GroupBy(v => (v.Mercancia, v.Subtipo)))
                if (g.Key.Mercancia != null) faltas.Add(Cuenta("Sobra", g.Count()) + "de " + cat.NombreMercancia(g.Key.Mercancia, g.Key.Subtipo) + ", que no se ha pedido");
                else faltas.Add(g.Count() == 1 ? "Hay un vagón vacío" : $"Hay {g.Count()} vagones vacíos");

            Gente();
            if (faltas.Count == 0 && vagones.Sum(v => v.MasaT) > deLinea.Sum(l => Fisica.MasaMaxRemolcadaT(l.Locomotora, RampaMilesimas)))
                faltas.Add("La locomotora no puede con tanto peso: hace falta otra más fuerte, o dos");
            if (faltas.Count == 0 && Orden != OrdenPedido.Libre)
            {
                var grupos = new List<LineaPedido>();
                foreach (var v in vagones) { var l = Lineas.First(x => x.Vale(v)); if (grupos.Count == 0 || grupos[grupos.Count - 1] != l) grupos.Add(l); }
                if (grupos.Count > Lineas.Count) faltas.Add(DeViajeros ? "Los coches de cada clase tienen que ir seguidos" : "Los vagones de cada mercancía tienen que ir seguidos");
                else if (Orden == OrdenPedido.Exacto && !grupos.SequenceEqual(Lineas)) faltas.Add("El orden, desde la locomotora, tiene que ser: " + string.Join(", ", Lineas.Select(l => DeViajeros ? l.De(cat) : cat.NombreMercancia(l.Mercancia, l.Subtipo))));
            }
            return faltas;
        }
    }

    /// <summary>Inventa pedidos que siempre se pueden cumplir con los vagones que hay.</summary>
    public static class GeneradorPedidos
    {
        static readonly string[] Destinos = { "Vigo", "Gijón", "Bilbao", "Zaragoza", "Barcelona", "Valencia", "Sevilla", "Huelva", "Badajoz", "Valladolid", "León", "Algeciras" };

        /// <summary>De cada nivel: mercancías distintas, vagones y orden. El último se repite.</summary>
        static readonly (int grupos, int min, int max, OrdenPedido orden)[] Niveles =
        {
            (1, 2, 3, OrdenPedido.Libre), (2, 3, 4, OrdenPedido.Libre), (3, 5, 6, OrdenPedido.Libre),
            (2, 4, 6, OrdenPedido.PorGrupos), (3, 6, 8, OrdenPedido.PorGrupos),
            (2, 4, 6, OrdenPedido.Exacto), (3, 6, 9, OrdenPedido.Exacto), (4, 8, 12, OrdenPedido.Exacto),
        };
        public static int NivelMaximo => Niveles.Length;

        public const double RampaMaxima = 15;
        const double LargoLocomotoraM = 27;
        /// <summary>Lo más que pesan los vagones de un pedido. Las locomotoras que llegan pueden siempre con ello.</summary>
        public static double MasaMaxT(int nivel) => Math.Max(700, 70 * VagonesMax(nivel));
        public static int VagonesMax(int nivel) => Datos(nivel).max;
        public static int Mercancias(int nivel) => Datos(nivel).grupos;
        /// <summary>Si con esos vagones hay mercancías distintas, y bastantes de las que más hay, para un pedido de ese nivel.</summary>
        public static bool Alcanza(int nivel, IEnumerable<Vehiculo> vagones)
        {
            var n = Datos(nivel); var cuantos = vagones.GroupBy(v => (v.Mercancia, v.Subtipo)).Select(g => g.Count()).OrderByDescending(c => c).Take(n.grupos).ToList();
            return cuantos.Count == n.grupos && cuantos.Sum() >= n.min;
        }
        static (int grupos, int min, int max, OrdenPedido orden) Datos(int nivel) => Niveles[Math.Max(1, Math.Min(nivel, Niveles.Length)) - 1];

        public static Pedido Generar(int numero, int nivel, IEnumerable<Vehiculo> vagones, double largoMaxM, Azar azar, ICollection<string> mejor = null)
        {
            var n = Datos(nivel);
            var pedido = new Pedido { Numero = numero, Destino = azar.Elegir(Destinos), Orden = n.orden, RampaMilesimas = azar.Entre(5, (int)RampaMaxima) };
            var grupos = vagones.GroupBy(v => (v.Mercancia, v.Subtipo)).Select(g => g.ToList()).ToList();
            azar.Barajar(grupos);
            // Mejor mercancías de las que haya vagones de sobra para lo que pide el nivel y, a casi igualdad, las de «mejor».
            int comodo = (n.max + n.grupos - 1) / n.grupos;
            bool Mejor(List<Vehiculo> g) => mejor != null && mejor.Contains(g[0].Mercancia);
            grupos = grupos.OrderByDescending(g => Math.Min(g.Count, comodo) + (Mejor(g) ? 1 : 0)).ThenByDescending(Mejor).Take(n.grupos).ToList();
            azar.Barajar(grupos);
            double masaMax = MasaMaxT(nivel), masa = 0, largo = LargoLocomotoraM;
            var cuantos = new int[grupos.Count];
            int total = azar.Entre(n.min, n.max);

            // Uno de cada y el resto al azar. Cuenta el vagón más largo y el más pesado de cada grupo: así vale cualquiera que se elija.
            // Aunque las vías sean muy cortas, se pide al menos uno.
            bool Cabe(int i) => cuantos.Sum() == 0 || cuantos[i] < grupos[i].Count && masa + grupos[i].Max(v => v.MasaT) <= masaMax && largo + grupos[i].Max(v => v.LongitudM) <= largoMaxM;
            while (cuantos.Sum() < total)
            {
                var caben = Enumerable.Range(0, grupos.Count).Where(Cabe).ToList();
                if (caben.Count == 0) break;
                int i = caben.Any(j => cuantos[j] == 0) ? caben.First(j => cuantos[j] == 0) : azar.Elegir(caben);
                cuantos[i]++; masa += grupos[i].Max(v => v.MasaT); largo += grupos[i].Max(v => v.LongitudM);
            }
            for (int i = 0; i < grupos.Count; i++)
                if (cuantos[i] > 0) pedido.Lineas.Add(new LineaPedido { Mercancia = grupos[i][0].Mercancia, Subtipo = grupos[i][0].Subtipo, Cantidad = cuantos[i] });
            return pedido;
        }

        // ---- trenes grandes

        /// <summary>El primero grande es el octavo pedido, y luego lo es uno de cada seis. Nunca coincide con uno de viajeros.</summary>
        const int PrimerGrande = 8, CadaCuantosGrandes = 6;
        /// <summary>Lo más que mide un tren en Europa, con sus locomotoras, y lo menos que mide uno de estos si se hace con los vagones más largos.</summary>
        public const double LargoMaxM = 750, GrandeMinM = 550;
        /// <summary>Lo más que pesan sus vagones. Con eso pueden siempre dos locomotoras de las que llegan entonces.</summary>
        public const double MasaGrandeMaxT = 2400;
        /// <summary>El sitio que se deja para ellas. Caben dos cualesquiera.</summary>
        const double DosLocomotorasM = 73;
        /// <summary>Lo menos que lleva de cada mercancía, y la rampa más suave de su camino: con una más suave le bastaría casi siempre una locomotora.</summary>
        const int GrupoMinimo = 4, RampaDeGrande = 12;

        public static bool TocaGrande(int numero) => numero >= PrimerGrande && (numero - PrimerGrande) % CadaCuantosGrandes == 0;

        /// <summary>Los vagones en los que viene una mercancía cuando se pide a lo grande: los más largos de los que la llevan.</summary>
        internal static List<FichaVagon> LosLargos(Catalogo cat, string mercancia) { var v = DeLinea(cat, mercancia); double max = v.Max(x => x.LongitudM); return v.Where(x => x.LongitudM >= 0.9 * max).ToList(); }
        static List<FichaVagon> DeLinea(Catalogo cat, string mercancia) => cat.Vagones.Values.Where(v => !v.SoloAPeticion && v.Mercancias.Contains(mercancia)).ToList();

        /// <summary>Lo que medirá y pesará como mucho, sin las locomotoras, con cualquiera de los vagones que valen.</summary>
        public static (double largoM, double masaT) Medidas(Pedido p, Catalogo cat) => (p.Lineas.Sum(l => l.Cantidad * Medidas(cat, l.Mercancia).largo), p.Lineas.Sum(l => l.Cantidad * Medidas(cat, l.Mercancia).masa));
        static (double largo, double masa) Medidas(Catalogo cat, string mercancia) { var v = DeLinea(cat, mercancia); return (v.Max(x => x.LongitudM), v.Max(x => x.TaraT + x.CargaMaxT)); }

        /// <summary>
        /// Un tren largo de verdad, que se tiene que poder formar en una vía de «largoMaxM». Lleva pocas mercancías y muchos vagones de cada una. No mira los
        /// que hay: los que falten llegan después. Null si en esa vía no cabe ninguno, o si ninguno «vale».
        /// </summary>
        public static Pedido DeLosGrandes(int numero, int nivel, Catalogo cat, double largoMaxM, Azar azar, IReadOnlyList<string> mejor = null, IEnumerable<Vehiculo> hay = null, Func<Pedido, bool> vale = null)
        {
            int cabe = (int)Math.Min(LargoMaxM, largoMaxM); if (cabe < GrandeMinM) return null; var n = Datos(nivel);
            var todas = cat.Vagones.Values.Where(v => !v.SoloAPeticion).SelectMany(v => v.Mercancias).Distinct().ToList(); const int intentos = 200;
            for (int i = 0; i < intentos; i++)
            {
                // Con las mercancías que pesan mucho no se llega al largo: entonces se prueba con otras. Las de «mejor» van por delante, en su orden, casi siempre.
                azar.Barajar(todas); var elegidas = (mejor != null && i % 4 != 3 ? mejor.Where(todas.Contains).Concat(todas.Where(m => !mejor.Contains(m))) : todas).Take(azar.Entre(1, Math.Max(1, n.grupos - 1))).ToList();
                var mide = elegidas.Select(m => Medidas(cat, m)).ToList(); var cuantos = elegidas.Select(_ => GrupoMinimo).ToArray(); double quiero = azar.Entre((int)GrandeMinM, cabe) - DosLocomotorasM;
                // Del que más haya, si hay varias clases.
                string Subtipo(string m) => (hay?.Where(v => v.Mercancia == m && v.Subtipo != null).GroupBy(v => v.Subtipo).OrderByDescending(g => g.Count()).Select(g => g.Key) ?? new string[0]).FirstOrDefault(s => LosLargos(cat, m).Any(f => Cargador.Elegir(f, m, s, cat, azar) != null)) ?? Cargador.Elegir(azar.Elegir(LosLargos(cat, m)), m, null, cat, azar)?.Subtipo;
                double Suma(Func<(double largo, double masa), double> que) => cuantos.Select((c, k) => c * que(mide[k])).Sum(); double Largo() => Suma(x => x.largo);
                while (Largo() < quiero)
                {
                    var caben = Enumerable.Range(0, cuantos.Length).Where(k => Largo() + mide[k].largo <= cabe - DosLocomotorasM && Suma(x => x.masa) + mide[k].masa <= MasaGrandeMaxT).ToList();
                    if (caben.Count == 0) break; cuantos[azar.Elegir(caben)]++;
                }
                if (Largo() < GrandeMinM - DosLocomotorasM || Suma(x => x.masa) > MasaGrandeMaxT) continue;
                var pedido = new Pedido { Numero = numero, Destino = azar.Elegir(Destinos), Orden = elegidas.Count == 1 ? OrdenPedido.Libre : n.orden, RampaMilesimas = azar.Entre(RampaDeGrande, (int)RampaMaxima), Grande = true };
                for (int k = 0; k < elegidas.Count; k++) pedido.Lineas.Add(new LineaPedido { Mercancia = elegidas[k], Subtipo = Subtipo(elegidas[k]), Cantidad = cuantos[k] });
                if (vale == null || vale(pedido)) return pedido;
            }
            return null;
        }

        // ---- trenes de viajeros

        /// <summary>Uno de cada tres pedidos.</summary>
        public const int CadaCuantos = 3;
        /// <summary>De los de viajeros, si hay un pueblo, uno sí y otro no es con una unidad: el primero, que es más sencillo, y luego uno con coches.</summary>
        internal static bool TocaUnidad(int numero) => numero % (2 * CadaCuantos) == CadaCuantos;
        /// <summary>Una unidad que ya viene hecha, y que se va cuando ha subido la gente.</summary>
        internal static Pedido DeUnidad(int numero, string unidad, Azar azar) => new Pedido { Numero = numero, Destino = azar.Elegir(Destinos), Orden = OrdenPedido.Libre, RampaMilesimas = azar.Entre(5, (int)RampaMaxima), Unidad = unidad, ConViajeros = true };
        const int CochesMax = 7, PrimerasMax = 2, LiterasMax = 2;
        /// <summary>Uno de cada cuatro trenes de viajeros es de noche.</summary>
        const int DeNoche = 4;

        /// <summary>
        /// Un tren de coches, tan difícil como uno de mercancías de ese nivel. No mira los que hay: los que falten llegan después.
        /// Siempre lleva alguno de segunda, dos de primera como mucho y nunca más de uno con cafetería.
        /// Los de noche llevan literas, dos coches como mucho, y uno de camas si son de tres tipos, en lugar de primera y cafetería.
        /// </summary>
        public static Pedido DeViajeros(int numero, int nivel, double largoCocheM, double largoMaxM, Azar azar)
        {
            var n = Datos(nivel); int tipos = Math.Max(2, Math.Min(n.grupos, 3)), max = Math.Min(n.max, CochesMax), total = Math.Max(1, Math.Min(azar.Entre(Math.Min(n.min, CochesMax - 2), max), (int)((largoMaxM - LargoLocomotoraM) / largoCocheM)));
            var pedido = new Pedido { Numero = numero, Destino = azar.Elegir(Destinos), Orden = n.orden, RampaMilesimas = azar.Entre(5, (int)RampaMaxima) };
            if (total >= tipos && azar.Entre(1, DeNoche) == 1)
            {
                int camas = tipos == 3 ? 1 : 0, literas = azar.Entre(1, Math.Min(LiterasMax, total - camas - 1));
                if (camas > 0) pedido.Lineas.Add(new LineaPedido { Coche = "camas", Cantidad = camas });
                pedido.Lineas.Add(new LineaPedido { Coche = "literas", Cantidad = literas }); pedido.Lineas.Add(new LineaPedido { Coche = "segunda", Cantidad = total - camas - literas }); azar.Barajar(pedido.Lineas);
                return pedido;
            }
            bool cafeteria = total >= 2 && (tipos == 3 || azar.Entre(0, 1) == 1), primera = total >= (cafeteria ? 3 : 2) && (tipos == 3 || !cafeteria); int primeras = primera ? azar.Entre(1, Math.Min(PrimerasMax, total - (cafeteria ? 2 : 1))) : 0;
            if (cafeteria) pedido.Lineas.Add(new LineaPedido { Coche = "cafeteria", Cantidad = 1 });
            if (primera) pedido.Lineas.Add(new LineaPedido { Coche = "primera", Cantidad = primeras });
            pedido.Lineas.Add(new LineaPedido { Coche = "segunda", Cantidad = total - primeras - (cafeteria ? 1 : 0) }); azar.Barajar(pedido.Lineas);
            return pedido;
        }
    }
}
