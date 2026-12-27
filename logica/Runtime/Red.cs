using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>Salida y Llegada son los finales de las vías que siguen fuera del mapa.</summary>
    public enum TipoNodo { Union, Desvio, Topera, Salida, Llegada }

    /// <summary>Un trozo de vía sin desvíos, con dos extremos: A y B.</summary>
    public sealed class Tramo : IReservable
    {
        public string Id, Nombre;
        public double LongitudM;
        public bool Electrificado;
        /// <summary>Las piezas que lo forman, de A a B. Una curva va siempre sola en su tramo.</summary>
        public IReadOnlyList<Pieza> Piezas = Array.Empty<Pieza>();
        /// <summary>Lo que es parte de una recta larga, en metros desde A. Ahí se puede ir a <see cref="DefinicionPatio.VelocidadRectaKmh"/>.</summary>
        public List<(double desde, double hasta)> Rectas = new List<(double, double)>();
        /// <summary>A qué altura va, en metros sobre la playa, a trozos iguales desde A hasta B. Null si va toda a cero.</summary>
        public float[] Alturas;
        /// <summary>La altura a esos metros de A.</summary>
        public double AlturaEn(double metros)
        {
            if (Alturas == null) return 0; double u = Math.Max(0, Math.Min(1, metros / LongitudM)) * (Alturas.Length - 1); int i = Math.Min(Alturas.Length - 2, (int)u); return Alturas[i] + (Alturas[i + 1] - Alturas[i]) * (u - i);
        }
        /// <summary>Lo que se levanta del suelo, igual que <see cref="Alturas"/>, que ya lo cuenta. Null si no pasa por encima de ninguna otra vía.</summary>
        public float[] AlzadoM;
        /// <summary>Lo que va sobre el suelo a esos metros de A.</summary>
        public double AlzadoEn(double metros) => Alzado.En(AlzadoM, LongitudM, metros);
        internal Nodo NodoA, NodoB;
        /// <summary>Los cruces por los que pasa: a cuántos metros de A, y si es la segunda de sus dos vías.</summary>
        internal readonly List<(Cruce cruce, double metros, bool otra)> Cruces = new List<(Cruce, double, bool)>();
    }

    /// <summary>Lo que hay en el extremo de un tramo. Las conexiones se escriben «tramo.A» o «tramo.B».</summary>
    public sealed class Nodo
    {
        public string Id;
        public TipoNodo Tipo;
        /// <summary>Ahí se acaba la vía.</summary>
        internal bool EsFinal => Tipo == TipoNodo.Topera || Tipo == TipoNodo.Salida || Tipo == TipoNodo.Llegada;
        public string Tronco, Recta, Desviada;
        /// <summary>Su punto de la cuadrícula.</summary>
        public int X, Fila;
        /// <summary>En una topera, si la vía acaba hacia la derecha del plano.</summary>
        public bool ALaDerecha;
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
        /// <summary>Sus piezas, en el orden en que se recorren.</summary>
        internal IEnumerable<Pieza> Piezas => Directo ? Tramo.Piezas : Tramo.Piezas.Reverse();
        /// <summary>Si, a esos metros de su principio, se va hacia la derecha del plano. En una vía de la cuadrícula, lo mismo que Directo.</summary>
        internal bool ALaDerecha(double metros)
        {
            foreach (var z in Piezas) { if (metros <= z.LargoM + Corte.Eps) return z.ALaDerecha(Directo ? metros : z.LargoM - metros) == Directo; metros -= z.LargoM; }
            return Piezas.Last() is Pieza u && u.ALaDerecha(Directo ? u.LargoM : 0) == Directo;
        }
        /// <summary>Sus cruces, en el orden en que se pasa por ellos y con los metros desde su principio.</summary>
        internal IEnumerable<(Cruce cruce, double metros, bool otra)> Cruces { get { double l = Tramo.LongitudM; return Directo ? Tramo.Cruces : Tramo.Cruces.AsEnumerable().Reverse().Select(x => (x.cruce, l - x.metros, x.otra)); } }
        public Nodo NodoFinal => Directo ? Tramo.NodoB : Tramo.NodoA;
        internal string Llegada => Tramo.Id + (Directo ? ".B" : ".A");
        public override string ToString() => Tramo.Id + (Directo ? ">" : "<");
    }

    public sealed class DefinicionPatio
    {
        public string Id, Nombre;
        public double VelocidadMaxKmh = 30;
        /// <summary>A la que se puede ir en las rectas largas, si es más.</summary>
        public double VelocidadRectaKmh;
        public List<Tramo> Tramos = new List<Tramo>();
        public List<Nodo> Nodos = new List<Nodo>();
        public List<Cruce> Cruces = new List<Cruce>();
    }

    /// <summary>Las vías y cómo se unen.</summary>
    public sealed class Red
    {
        public readonly DefinicionPatio Definicion;
        public readonly Dictionary<string, Tramo> Tramos;
        public readonly Dictionary<string, Nodo> Nodos;

        public Red(DefinicionPatio d)
        {
            Definicion = d;
            Tramos = d.Tramos.ToDictionary(t => t.Id);
            Nodos = d.Nodos.ToDictionary(n => n.Id);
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
            foreach (var x in d.Cruces) for (int lado = 0; lado < 2; lado++) PonerCruce(x, lado);
            foreach (var t in d.Tramos) t.Cruces.Sort((a, b) => a.metros.CompareTo(b.metros));
        }

        // En sus tramos y, si está tan cerca del final de uno que llega al siguiente, también en ese.
        void PonerCruce(Cruce x, int lado)
        {
            var suyos = x.alcance[lado];
            for (int i = 0; i < suyos.Count; i++)
            {
                var (t, metros) = suyos[i]; t.Cruces.Add((x, metros, lado == 1));
                foreach (bool directo in new[] { true, false })
                {
                    double falta = directo ? t.LongitudM - metros : metros; if (falta >= x.MargenM || falta < -x.MargenM) continue;      // del cruce al final del tramo
                    foreach (var s in Salidas(new Paso(t, directo))) { double donde = s.Directo ? -falta : s.Tramo.LongitudM + falta; if (!suyos.Any(o => o.tramo == s.Tramo && Math.Abs(o.metros - donde) < 0.5)) suyos.Add((s.Tramo, donde)); }
                }
            }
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
            if (n.Tipo == TipoNodo.Llegada) { motivo = Motivo.SoloLlegada; return false; }
            string abierta = n.ADesviada ? n.Desviada : n.Recta;
            if (llegada == n.Tronco) { siguiente = Entrar(abierta); return true; }
            if (llegada == abierta) { siguiente = Entrar(n.Tronco); return true; }
            motivo = Motivo.AgujaEnContra; return false;
        }

        /// <summary>Los tramos a los que se puede llegar desde el final de un paso, estén como estén las agujas.</summary>
        internal IEnumerable<Paso> Salidas(Paso p)
        {
            var n = p.NodoFinal;
            if (n.EsFinal) yield break;
            if (p.Llegada != n.Tronco) { yield return Entrar(n.Tronco); yield break; }
            yield return Entrar(n.Recta);
            if (n.Tipo == TipoNodo.Desvio) yield return Entrar(n.Desviada);
        }

        /// <summary>Si el paso acaba en un desvío por una de sus dos ramas, la otra rama, alejándose de él. Es adonde se llega dando la vuelta.</summary>
        internal Paso? Otra(Paso p)
        {
            var n = p.NodoFinal; if (n.Tipo != TipoNodo.Desvio || p.Llegada == n.Tronco) return null;
            return Entrar(p.Llegada == n.Recta ? n.Desviada : n.Recta);
        }

        /// <summary>Cómo tiene que estar un desvío para pasar de un tramo al otro.</summary>
        internal bool EsDesviada(Nodo n, Paso antes, Paso despues) => Entrar(n.Desviada).Tramo == (antes.Llegada == n.Tronco ? despues : antes).Tramo;
    }

    /// <summary>Por qué se para un movimiento.</summary>
    public enum Motivo { Ninguno, Topera, FinDeLinea, AgujaEnContra, SinCatenaria, Vehiculos, Reservada, Cruce,
        /// <summary>El final de la vía de llegada: por ahí solo se entra.</summary>
        SoloLlegada }
}
