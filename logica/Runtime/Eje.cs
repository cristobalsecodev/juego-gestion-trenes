using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>
    /// Un sitio del terreno, con los ejes de Unity: X hacia la derecha del plano, Z hacia arriba, en metros. El rumbo va en
    /// grados y es el giro en Y: 0 mira a +Z y 90 a +X.
    /// </summary>
    public readonly struct Postura
    {
        public readonly double X, Z, Rumbo;
        public Postura(double x, double z, double rumbo) { X = x; Z = z; Rumbo = Normal(rumbo); }

        /// <summary>El punto que está a esa distancia hacia la derecha y hacia delante.</summary>
        public Postura Mover(double derecha, double avance, double giro = 0)
        {
            double a = Rumbo * Math.PI / 180, s = Math.Sin(a), c = Math.Cos(a);
            return new Postura(X + avance * s + derecha * c, Z + avance * c - derecha * s, Rumbo + giro);
        }

        /// <summary>Dónde queda otra postura vista desde esta.</summary>
        public (double derecha, double avance, double giro) Relativa(Postura o)
        {
            double a = Rumbo * Math.PI / 180, s = Math.Sin(a), c = Math.Cos(a), dx = o.X - X, dz = o.Z - Z;
            return (dx * c - dz * s, dx * s + dz * c, Normal(o.Rumbo - Rumbo));
        }

        /// <summary>El mismo ángulo, entre -180 y 180.</summary>
        public static double Normal(double g) { g %= 360; return g > 180 ? g - 360 : g <= -180 ? g + 360 : g; }

        public static Postura Entre((double x, double z) atras, (double x, double z) delante, double parte = 0.5) =>
            new Postura(atras.x + (delante.x - atras.x) * parte, atras.z + (delante.z - atras.z) * parte, Math.Atan2(delante.x - atras.x, delante.z - atras.z) * 180 / Math.PI);
    }

    /// <summary>
    /// La línea central de la vía de verdad, con sus curvas de 190 m. Las reglas miden por la cuadrícula, que en cada curva
    /// hace esquina; aquí la esquina se cambia por el arco. La diferencia de largo, 2 cm por curva, se reparte en él.
    /// </summary>
    public sealed class Eje
    {
        public const double RadioM = 190;
        /// <summary>Lo que gira un desvío: tangente 1:9.</summary>
        public static readonly double GiroGrados = Math.Atan(Trazado.SeparacionM / (Trazado.CeldasPorFila * Trazado.CeldaM)) * 180 / Math.PI;
        /// <summary>De la esquina al principio y al final de su arco.</summary>
        public static readonly double TangenteM = RadioM * Math.Tan(GiroGrados * Math.PI / 360);

        readonly List<(double s, double x, double z)> puntos = new List<(double, double, double)>();

        public double LargoM => puntos[puntos.Count - 1].s;

        public Eje(IEnumerable<(int x, int fila)> cuadricula)
        {
            foreach (var (x, fila) in cuadricula)
            {
                var (px, pz) = Sitio(x, fila); int n = puntos.Count;
                if (n > 0 && puntos[n - 1].x == px && puntos[n - 1].z == pz) continue;
                double s = n == 0 ? 0 : puntos[n - 1].s + Math.Sqrt(Math.Pow(px - puntos[n - 1].x, 2) + Math.Pow(pz - puntos[n - 1].z, 2));
                if (n > 1 && Math.Abs(Postura.Normal(Rumbo(n - 2) - Math.Atan2(px - puntos[n - 1].x, pz - puntos[n - 1].z) * 180 / Math.PI)) < 1e-6) puntos.RemoveAt(n - 1);
                puntos.Add((s, px, pz));
            }
            if (puntos.Count < 2) throw new ArgumentException("Una línea necesita dos puntos");
        }

        /// <summary>El sitio de un punto de la cuadrícula. Las filas crecen hacia abajo, y Z hacia arriba.</summary>
        public static (double x, double z) Sitio(double x, double fila) => (x * Trazado.CeldaM, -fila * Trazado.SeparacionM);

        double Rumbo(int i) => Math.Atan2(puntos[i + 1].x - puntos[i].x, puntos[i + 1].z - puntos[i].z) * 180 / Math.PI;

        /// <summary>La postura a esa distancia del principio. Más allá de los extremos sigue recta.</summary>
        public Postura En(double s)
        {
            int i = 0; while (i < puntos.Count - 2 && s > puntos[i + 1].s) i++;
            var p = puntos[i]; double r = Rumbo(i);
            if (i > 0 && s - p.s < TangenteM) return Arco(i, s);
            if (i + 2 < puntos.Count && puntos[i + 1].s - s < TangenteM) return Arco(i + 1, s);
            return new Postura(p.x, p.z, r).Mover(0, s - p.s);
        }

        Postura Arco(int i, double s)
        {
            double antes = Rumbo(i - 1), giro = Postura.Normal(Rumbo(i) - antes), t = RadioM * Math.Tan(Math.Abs(giro) * Math.PI / 360);
            double parte = Math.Max(0, Math.Min(1, (s - puntos[i].s + t) / (2 * t))), a = Math.Abs(giro) * parte * Math.PI / 180;
            var inicio = new Postura(puntos[i].x, puntos[i].z, antes).Mover(0, -t);
            return inicio.Mover(Math.Sign(giro) * RadioM * (1 - Math.Cos(a)), RadioM * Math.Sin(a), giro * parte);
        }

        /// <summary>
        /// La línea que pisa un corte, de la cola a la cabeza, y a qué distancia de su principio está la cola. Lleva una pieza
        /// más por cada lado: sin ella, el que está justo después de un desvío no sabría si viene de una curva.
        /// </summary>
        public static (Eje eje, double cola) De(Red red, IReadOnlyList<Paso> camino, double inicioM)
        {
            var p = new List<(int, int)>(); double antes = 0;
            if (Vecino(red, camino[0].Inverso) is Pieza a) { var (de, _) = Puntas(camino[0]); p.Add(a.Inicio.Equals(de) ? a.Fin : a.Inicio); antes = a.LargoM; }
            foreach (var c in camino)
                foreach (var z in c.Directo ? c.Tramo.Piezas : c.Tramo.Piezas.Reverse()) { p.Add(c.Directo ? z.Inicio : z.Fin); p.Add(c.Directo ? z.Fin : z.Inicio); }
            if (Vecino(red, camino[camino.Count - 1]) is Pieza b) { var (_, hasta) = Puntas(camino[camino.Count - 1]); p.Add(b.Inicio.Equals(hasta) ? b.Fin : b.Inicio); }
            return (new Eje(p), antes + inicioM);
        }

        static ((int, int) de, (int, int) a) Puntas(Paso p)
        {
            var i = p.Tramo.Piezas[0].Inicio; var f = p.Tramo.Piezas[p.Tramo.Piezas.Count - 1].Fin;
            return p.Directo ? (i, f) : (f, i);
        }

        static Pieza? Vecino(Red red, Paso p)
        {
            // Por la rama que está cerrada también se sale al tronco: la vía sigue ahí aunque no se pueda pasar.
            if (!red.Siguiente(p, out var s, out _)) { var otras = red.Salidas(p).ToList(); if (otras.Count == 0) return null; s = otras[0]; }
            return s.Directo ? s.Tramo.Piezas[0] : s.Tramo.Piezas[s.Tramo.Piezas.Count - 1];
        }
    }
}
