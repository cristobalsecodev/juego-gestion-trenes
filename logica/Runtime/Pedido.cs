using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    public enum OrdenPedido
    {
        /// <summary>Da igual cómo vayan.</summary>
        Libre,
        /// <summary>Los de cada mercancía, seguidos.</summary>
        PorGrupos,
        /// <summary>Los grupos, además, en el orden del pedido, empezando por la locomotora.</summary>
        Exacto,
    }

    public sealed class LineaPedido
    {
        public string Mercancia, Subtipo;
        public int Cantidad;
        public bool Vale(Vehiculo v) => !v.EsLocomotora && v.Mercancia == Mercancia && v.Subtipo == Subtipo;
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

        /// <summary>«3 vagones de carbón, 2 de grano».</summary>
        public string Texto(Catalogo cat) => string.Join(", ", Lineas.Select((l, i) => l.Cantidad + (i > 0 ? "" : l.Cantidad == 1 ? " vagón" : " vagones") + " de " + cat.NombreMercancia(l.Mercancia, l.Subtipo)));

        /// <summary>
        /// Lo que le falta al tren para poder salir; vacío si está bien.
        /// <paramref name="desdeCabeza"/> son los vehículos empezando por el lado de la salida.
        /// </summary>
        public List<string> Revisar(IReadOnlyList<Vehiculo> desdeCabeza, Catalogo cat)
        {
            var faltas = new List<string>();
            string Cuenta(string verbo, int n) => $"{verbo}{(n == 1 ? "" : "n")} {n} de ";
            string Nombre(LineaPedido l) => cat.NombreMercancia(l.Mercancia, l.Subtipo);
            var vagones = desdeCabeza.Where(v => !v.EsLocomotora).ToList();
            var deLinea = desdeCabeza.Where(v => v.EsLocomotora && !v.DeManiobras).ToList();

            if (deLinea.Count == 0) faltas.Add("Falta enganchar una locomotora de línea");
            else if (desdeCabeza[0] != deLinea[0]) faltas.Add("La locomotora de línea tiene que ir delante, del lado de la salida");
            if (desdeCabeza.Any(v => v.EsLocomotora && v.DeManiobras)) faltas.Add("Hay que soltar la locomotora de maniobras");

            foreach (var l in Lineas)
            {
                int hay = vagones.Count(l.Vale);
                if (hay < l.Cantidad) faltas.Add(Cuenta("Falta", l.Cantidad - hay) + Nombre(l));
                if (hay > l.Cantidad) faltas.Add(Cuenta("Sobra", hay - l.Cantidad) + Nombre(l));
            }
            if (vagones.Any(v => v.EsCoche)) faltas.Add("Los coches de viajeros no van en este tren: hay que soltarlos");
            foreach (var g in vagones.Where(v => !v.EsCoche && !Lineas.Any(l => l.Vale(v))).GroupBy(v => (v.Mercancia, v.Subtipo)))
                if (g.Key.Mercancia != null) faltas.Add(Cuenta("Sobra", g.Count()) + cat.NombreMercancia(g.Key.Mercancia, g.Key.Subtipo) + ", que no se ha pedido");
                else faltas.Add(g.Count() == 1 ? "Hay un vagón vacío" : $"Hay {g.Count()} vagones vacíos");

            if (faltas.Count == 0 && vagones.Sum(v => v.MasaT) > deLinea.Sum(l => Fisica.MasaMaxRemolcadaT(l.Locomotora, RampaMilesimas)))
                faltas.Add("La locomotora no puede con tanto peso: hace falta otra más fuerte, o dos");
            if (faltas.Count == 0 && Orden != OrdenPedido.Libre)
            {
                var grupos = new List<LineaPedido>();
                foreach (var v in vagones) { var l = Lineas.First(x => x.Vale(v)); if (grupos.Count == 0 || grupos[grupos.Count - 1] != l) grupos.Add(l); }
                if (grupos.Count > Lineas.Count) faltas.Add("Los vagones de cada mercancía tienen que ir seguidos");
                else if (Orden == OrdenPedido.Exacto && !grupos.SequenceEqual(Lineas)) faltas.Add("El orden, desde la locomotora, tiene que ser: " + string.Join(", ", Lineas.Select(Nombre)));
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
    }
}
