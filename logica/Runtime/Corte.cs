using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>
    /// Uno o más vehículos enganchados. Ocupa un camino de tramos, de la cola a la cabeza;
    /// el primer vehículo es el de cola. «Cabeza» y «cola» son solo los dos extremos: al moverse
    /// hacia la cola, el corte se da la vuelta (<see cref="Invertir"/>) y avanza de cabeza.
    /// </summary>
    public sealed class Corte
    {
        internal const double Eps = 1e-6;
        internal readonly List<Vehiculo> lista;
        internal readonly List<Paso> camino;

        public IReadOnlyList<Vehiculo> Vehiculos => lista;
        public IReadOnlyList<Paso> Camino => camino;
        /// <summary>Distancia de la cola al principio del camino.</summary>
        public double InicioM { get; internal set; }

        public double LongitudM => lista.Sum(v => v.LongitudM);
        public double MasaT => lista.Sum(v => v.MasaT);
        internal double LargoCamino => camino.Sum(p => p.Tramo.LongitudM);

        internal Corte(IEnumerable<Vehiculo> vehiculos, IEnumerable<Paso> camino, double inicioM)
        {
            lista = vehiculos.ToList(); this.camino = camino.ToList(); InicioM = inicioM;
            Recortar();
        }

        /// <summary>Quita del camino los tramos que ya no pisa.</summary>
        internal void Recortar()
        {
            while (camino.Count > 1 && InicioM >= camino[0].Tramo.LongitudM - Eps) { InicioM = Math.Max(0, InicioM - camino[0].Tramo.LongitudM); camino.RemoveAt(0); }
            double fin = InicioM + LongitudM;
            while (camino.Count > 1 && fin <= LargoCamino - camino[camino.Count - 1].Tramo.LongitudM + Eps) camino.RemoveAt(camino.Count - 1);
        }

        internal void Invertir()
        {
            InicioM = Math.Max(0, LargoCamino - InicioM - LongitudM);
            lista.Reverse(); foreach (var v in lista) v.Girado = !v.Girado;
            camino.Reverse(); for (int i = 0; i < camino.Count; i++) camino[i] = camino[i].Inverso;
        }

        /// <summary>Media vuelta de todo a la vez, en un puente giratorio. Solo si está entero en un tramo.</summary>
        internal void MediaVuelta()
        {
            if (camino.Count != 1) throw new InvalidOperationException($"{this} no está entero en un tramo");
            InicioM = Math.Max(0, LargoCamino - InicioM - LongitudM);
            lista.Reverse(); foreach (var v in lista) v.Girado = !v.Girado;
        }

        /// <summary>A cuántos metros de la cola está un punto de la cuadrícula; null si el camino no pasa por él.</summary>
        internal double? MetrosHasta(int x, int fila) => MetrosHasta(camino, InicioM, x, fila);
        internal static double? MetrosHasta(IEnumerable<Paso> camino, double inicioM, int x, int fila)
        {
            double s = -inicioM;
            foreach (var p in camino)
                foreach (var z in p.Piezas)
                {
                    if ((p.Directo ? z.Inicio : z.Fin).Equals((x, fila))) return s;
                    s += z.LargoM; if ((p.Directo ? z.Fin : z.Inicio).Equals((x, fila))) return s;
                }
            return null;
        }

        /// <summary>Lo que ocupa en cada tramo, medido desde el extremo A.</summary>
        public IEnumerable<(Tramo tramo, double desde, double hasta)> Ocupacion()
        {
            double base_ = 0, a = InicioM, b = InicioM + LongitudM;
            foreach (var p in camino)
            {
                double l = p.Tramo.LongitudM, x = Math.Max(a - base_, 0), y = Math.Min(b - base_, l);
                if (y - x > Eps) yield return p.Directo ? (p.Tramo, x, y) : (p.Tramo, l - y, l - x);
                base_ += l;
            }
        }

        /// <summary>Dónde cae un punto del corte, en metros desde la cola. Sirve para dibujar cada vehículo.</summary>
        public (Paso paso, double metros) Punto(double desdeColaM)
        {
            double s = InicioM + desdeColaM;
            for (int i = 0; i < camino.Count - 1; i++) { if (s <= camino[i].Tramo.LongitudM) return (camino[i], s); s -= camino[i].Tramo.LongitudM; }
            return (camino[camino.Count - 1], s);
        }

        /// <summary>
        /// La cuesta en la que está, contando cada vehículo por lo que pesa: lo que sube por cada metro hacia la cabeza. Negativa si hacia ella baja.
        /// </summary>
        public double Pendiente()
        {
            if (camino.All(p => p.Tramo.Alturas == null)) return 0; double Altura(double m) { var (p, en) = Punto(m); return p.Tramo.AlturaEn(p.Directo ? en : p.Tramo.LongitudM - en); }
            double masa = 0, suma = 0, s = 0, antes = Altura(0); foreach (var v in lista) { s += v.LongitudM; double h = Altura(s), t = v.MasaT; suma += t * (h - antes) / v.LongitudM; masa += t; antes = h; }
            return suma / masa;
        }

        /// <summary>Las piezas que pisa, de la cola a la cabeza, y si va del principio al fin de cada una; y los metros que hay de vía libre en la primera.</summary>
        internal (List<(Pieza pieza, bool directo)> piezas, double metros) Pisadas()
        {
            var r = new List<(Pieza, bool)>(); double s = 0, primero = 0;
            foreach (var p in camino)
                foreach (var z in p.Piezas)
                {
                    if (s + z.LargoM > InicioM + Eps && s < InicioM + LongitudM - Eps) { if (r.Count == 0) primero = InicioM - s; r.Add((z, p.Directo)); }
                    s += z.LargoM;
                }
            return (r, primero);
        }

        /// <summary>Hacia dónde de la pantalla se va, desde donde está ese vehículo, al avanzar hacia la cabeza: 1 a la derecha y -1 a la izquierda.</summary>
        internal int LadoDeLaCabeza(Vehiculo v) { var (paso, metros) = Punto(InicioDe(v) + v.LongitudM / 2); return paso.ALaDerecha(metros) ? 1 : -1; }

        /// <summary>Metros desde la cola hasta el principio de un vehículo.</summary>
        public double InicioDe(Vehiculo v) => lista.TakeWhile(x => x != v).Sum(x => x.LongitudM);

        public override string ToString() => string.Join("+", lista.Select(v => v.Id)) + " en " + string.Join(" ", camino) + " " + InicioM.ToString("0.0");
    }
}
