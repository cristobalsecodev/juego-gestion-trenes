using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    public enum TipoNodo { Union, Desvio, Topera, Salida }

    /// <summary>Un trozo de vía sin desvíos, con dos extremos: A y B.</summary>
    public sealed class Tramo
    {
        public string Id, Nombre, Uso;
        public double LongitudM;
        public bool Electrificado;
        internal Nodo NodoA, NodoB;
    }

    /// <summary>Lo que hay en el extremo de un tramo. Las conexiones se escriben «tramo.A» o «tramo.B».</summary>
    public sealed class Nodo
    {
        public string Id;
        public TipoNodo Tipo;
        public string Tronco, Recta, Desviada;
        /// <summary>Desde la punta del desvío hasta donde un vehículo ya no estorba a la otra vía. Puede caer más allá del desvío siguiente.</summary>
        public double PiqueteM;
        /// <summary>Posición de las agujas. Una unión sin agujas está siempre a la recta.</summary>
        public bool ADesviada { get; internal set; }
    }

    /// <summary>Un tramo recorrido en un sentido. Directo es de A hacia B.</summary>
    public readonly struct Paso
    {
        public readonly Tramo Tramo;
        public readonly bool Directo;
        public Paso(Tramo tramo, bool directo) { Tramo = tramo; Directo = directo; }
        public Paso Inverso => new Paso(Tramo, !Directo);
        public Nodo NodoFinal => Directo ? Tramo.NodoB : Tramo.NodoA;
        internal string Llegada => Tramo.Id + (Directo ? ".B" : ".A");
        public override string ToString() => Tramo.Id + (Directo ? ">" : "<");
    }

    public sealed class DefinicionPatio
    {
        public string Id, Nombre;
        public double VelocidadMaxKmh = 30;
        public List<Tramo> Tramos = new List<Tramo>();
        public List<Nodo> Nodos = new List<Nodo>();
    }

    /// <summary>Las vías y cómo se unen.</summary>
    public sealed class Red
    {
        public readonly DefinicionPatio Definicion;
        public readonly Dictionary<string, Tramo> Tramos;
        public readonly Dictionary<string, Nodo> Nodos;
        internal readonly double PiqueteMayorM;

        public static Red DesdeJson(string json) => new Red(Json.Leer<DefinicionPatio>(json));

        public Red(DefinicionPatio d)
        {
            Definicion = d;
            Tramos = d.Tramos.ToDictionary(t => t.Id);
            Nodos = d.Nodos.ToDictionary(n => n.Id);
            PiqueteMayorM = d.Nodos.Select(n => n.PiqueteM).DefaultIfEmpty(0).Max();
            foreach (var t in d.Tramos) if (!(t.LongitudM > 0)) throw new FormatException($"El tramo {t.Id} no tiene longitud");
            foreach (var n in d.Nodos)
            {
                int esperadas = n.Tipo == TipoNodo.Desvio ? 3 : n.Tipo == TipoNodo.Union ? 2 : 1;
                var con = new[] { n.Tronco, n.Recta, n.Desviada }.Take(esperadas).ToList();
                if (con.Any(c => c == null)) throw new FormatException($"Al nodo {n.Id} le faltan conexiones");
                foreach (var c in con)
                {
                    var paso = Entrar(c);
                    if (paso.Directo ? paso.Tramo.NodoA != null : paso.Tramo.NodoB != null) throw new FormatException($"{c} está unido a dos nodos");
                    if (paso.Directo) paso.Tramo.NodoA = n; else paso.Tramo.NodoB = n;
                }
            }
            foreach (var t in d.Tramos) if (t.NodoA == null || t.NodoB == null) throw new FormatException($"El tramo {t.Id} tiene un extremo suelto");
        }

        Paso Entrar(string conexion)
        {
            int p = conexion.LastIndexOf('.');
            string lado = conexion.Substring(p + 1);
            if (p < 0 || !Tramos.TryGetValue(conexion.Substring(0, p), out var t) || (lado != "A" && lado != "B")) throw new FormatException($"Conexión desconocida: {conexion}");
            return new Paso(t, lado == "A");
        }

        /// <summary>El tramo que viene después con las agujas como están, o la razón por la que no se puede seguir.</summary>
        public bool Siguiente(Paso p, out Paso siguiente, out Motivo motivo)
        {
            siguiente = default; motivo = Motivo.Ninguno;
            var n = p.NodoFinal; string llegada = p.Llegada;
            if (n.Tipo == TipoNodo.Topera) { motivo = Motivo.Topera; return false; }
            if (n.Tipo == TipoNodo.Salida) { motivo = Motivo.FinDeLinea; return false; }
            string abierta = n.ADesviada ? n.Desviada : n.Recta;
            if (llegada == n.Tronco) { siguiente = Entrar(abierta); return true; }
            if (llegada == abierta) { siguiente = Entrar(n.Tronco); return true; }
            motivo = Motivo.AgujaEnContra; return false;
        }

        /// <summary>Los tramos a los que se puede llegar desde el final de un paso, estén como estén las agujas.</summary>
        internal IEnumerable<Paso> Salidas(Paso p)
        {
            var n = p.NodoFinal;
            if (n.Tipo == TipoNodo.Topera || n.Tipo == TipoNodo.Salida) yield break;
            if (p.Llegada != n.Tronco) { yield return Entrar(n.Tronco); yield break; }
            yield return Entrar(n.Recta);
            if (n.Tipo == TipoNodo.Desvio) yield return Entrar(n.Desviada);
        }

        /// <summary>La otra vía del desvío, saliendo de él, si el paso entra o sale por una de las dos.</summary>
        internal Paso OtraVia(Nodo n, Paso porEstaVia)
        {
            bool esRecta = Entrar(n.Recta).Tramo == porEstaVia.Tramo;
            return Entrar(esRecta ? n.Desviada : n.Recta);
        }
    }

    /// <summary>Por qué se para un movimiento.</summary>
    public enum Motivo { Ninguno, Topera, FinDeLinea, AgujaEnContra, PiqueteOcupado, SinCatenaria, Vehiculos }
}
