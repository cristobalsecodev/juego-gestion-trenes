using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>
    /// Una vía que va de un punto de la cuadrícula a otro cualquiera, girando lo que haga falta. Empieza y acaba recta, y en medio
    /// lleva dos arcos de 190 m con una recta entre ellos, o tres arcos seguidos. En sus extremos se une a las demás como una pieza más.
    /// </summary>
    public sealed class Curva : IEquatable<Curva>
    {
        /// <summary>Lo que va recto en cada extremo. Ahí cabe un desvío.</summary>
        public const double RectaM = 21;
        /// <summary>Lo más que gira un arco. Con esto se puede volver por la vía de al lado, en forma de raqueta.</summary>
        const double GiroMaximo = 310 * Math.PI / 180, MuestraM = 4;
        /// <summary>D es un arco a la derecha de quien avanza, I a la izquierda y R una recta. El de tres arcos tiene dos formas de hacerse.</summary>
        public static readonly string[] Formas = { "DRD", "IRI", "DRI", "IRD", "DID1", "DID2", "IDI1", "IDI2" };

        public readonly int X, Fila, HastaX, HastaFila;
        /// <summary>Hacia dónde se va en ese extremo al recorrerla del principio al final: 1 hacia delante en la cuadrícula en la que está, que es hacia la derecha del plano si no está girada, y -1 hacia atrás.</summary>
        public readonly int Hacia, HastaHacia;
        /// <summary>La inclinación en ese extremo, como la de una pieza: 0 recta, 1 si baja una fila hacia delante y -1 si la sube.</summary>
        public readonly int Baja, HastaBaja;
        public readonly string Forma;
        /// <summary>Lo que la distingue de las demás.</summary>
        public readonly string Clave;
        /// <summary>Se puede hacer: los arcos no giran de más.</summary>
        public readonly bool Vale;
        public double LargoM { get; private set; }

        /// <summary>Un trecho recto o un arco. Los metros se miden como en la cuadrícula: por las esquinas.</summary>
        public struct Trecho
        {
            public Postura Inicio; public double DesdeM, LargoM, Giro;
            double RadioM => Math.Sign(Giro) * Eje.RadioM;
            double PorMetro => Giro / LargoM;       // grados de arco en cada metro medido por las esquinas

            /// <summary>La postura a esos metros de su principio.</summary>
            internal Postura En(double m)
            {
                if (Giro == 0) return Inicio.Mover(0, m); double g = m * PorMetro, a = g * Math.PI / 180;
                return Inicio.Mover(RadioM * (1 - Math.Cos(a)), RadioM * Math.Sin(a), g);
            }
            /// <summary>A cuántos metros de su principio está una postura que va por aquí, en un sentido o en el otro; null si no va.</summary>
            internal double? Donde(Postura p)
            {
                var (derecha, avance, giro) = Inicio.Relativa(p); double m = avance;
                if (Giro != 0) { double g = Math.Atan2(avance * Math.Sign(Giro), (RadioM - derecha) * Math.Sign(Giro)) * 180 / Math.PI; m = g / PorMetro; }
                if (m < -0.01 || m > LargoM + 0.01) return null; var (d, a, h) = En(m).Relativa(p);
                return Math.Abs(d) + Math.Abs(a) < 0.1 && (Math.Abs(h) < 1 || Math.Abs(h) > 179) ? m : (double?)null;
            }
        }
        public readonly List<Trecho> Trechos = new List<Trecho>();
        /// <summary>Las esquinas, en metros a la derecha y hacia abajo en el plano. Con un arco de 190 m en cada una sale la vía.</summary>
        public IReadOnlyList<(double x, double y)> Esquinas => esquinas;
        readonly List<(double x, double y)> esquinas = new List<(double, double)>();
        (Postura sitio, double s)[] muestras;

        public Curva(int x, int fila, int hacia, int baja, int hastaX, int hastaFila, int hastaHacia, int hastaBaja, string forma)
        {
            X = x; Fila = fila; Hacia = hacia; Baja = baja; HastaX = hastaX; HastaFila = hastaFila; HastaHacia = hastaHacia; HastaBaja = hastaBaja; Forma = forma;
            Clave = $"c{x}_{fila}_{hacia}_{baja}_{hastaX}_{hastaFila}_{hastaHacia}_{hastaBaja}_{forma}"; Vale = Hacer();
        }

        static (double x, double y) Sumar((double x, double y) p, double angulo, double metros) => (p.x + metros * Math.Cos(angulo), p.y + metros * Math.Sin(angulo));
        static (double x, double y) Centro((double x, double y) p, double angulo, int mano) => Sumar(p, angulo + mano * Math.PI / 2, Eje.RadioM);
        // Hacia dónde va un extremo. Cada uno está en su cuadrícula, y pueden no ser la misma.
        static double Angulo(int x, int hacia, int baja) => Malla.Grados((double)x) * Math.PI / 180 + Math.Atan2(hacia * baja * Trazado.SeparacionM, hacia * Trazado.CeldasPorFila * Trazado.CeldaM);
        // Lo que gira un arco para pasar de un rumbo a otro. Casi una vuelta entera es que no gira nada.
        static double Vuelta(int mano, double de, double a) { double g = mano * (a - de) % (2 * Math.PI); if (g < 0) g += 2 * Math.PI; return g > 2 * Math.PI - 1e-7 ? 0 : g; }
        static double Rumbo(double angulo) => 90 + angulo * 180 / Math.PI;

        bool Hacer()
        {
            int k = Array.IndexOf(Formas, Forma); if (k < 0 || Math.Abs(Hacia) != 1 || Math.Abs(HastaHacia) != 1 || Math.Abs(Baja) > 1 || Math.Abs(HastaBaja) > 1) return false;
            const double R = Eje.RadioM; int Mano(char c) => c == 'D' ? 1 : -1;
            if (Mal(X) || Mal(HastaX)) return false; bool Mal(int x) => Malla.De(x) < 0 || Malla.De(x) >= Malla.Cuantas; var principio = Malla.Metros(X, Fila); var final = Malla.Metros(HastaX, HastaFila);
            double antes = Angulo(X, Hacia, Baja), despues = Angulo(HastaX, HastaHacia, HastaBaja); int una = Mano(Forma[0]), otra = Mano(Forma[2]);
            var p = Sumar(principio, antes, RectaM); var q = Sumar(final, despues, -RectaM); var c1 = Centro(p, antes, una); var c2 = Centro(q, despues, otra);
            double dx = c2.x - c1.x, dy = c2.y - c1.y, d = Math.Sqrt(dx * dx + dy * dy), hacia = Math.Atan2(dy, dx);
            double giro1, giro2 = 0, giro3, recta = 0;
            if (k < 4)
            {
                double por = hacia; recta = d;
                if (una != otra) { if (d < 2 * R) return false; por += una * Math.Asin(2 * R / d); recta = Math.Sqrt(d * d - 4 * R * R); }
                else if (d < 1e-6) por = antes;
                giro1 = Vuelta(una, antes, por); giro3 = Vuelta(otra, por, despues);
            }
            else
            {
                if (d >= 4 * R || d < 1e-6) return false;
                double alto = Math.Sqrt(4 * R * R - d * d / 4), lado = Forma[3] == '1' ? 1 : -1; var medio = Sumar(((c1.x + c2.x) / 2, (c1.y + c2.y) / 2), hacia + lado * Math.PI / 2, alto);
                // En el punto donde se tocan dos arcos, la vía va perpendicular a la línea que une sus centros.
                double En((double x, double y) a, (double x, double y) b, int mano) => Math.Atan2(b.y - a.y, b.x - a.x) + mano * Math.PI / 2;
                double t1 = En(c1, medio, una), t2 = En(medio, c2, -una);
                giro1 = Vuelta(una, antes, t1); giro2 = Vuelta(-una, t1, t2); giro3 = Vuelta(una, t2, despues);
            }
            if (Math.Max(giro1, Math.Max(giro2, giro3)) > GiroMaximo) return false;

            var aqui = principio; double rumbo = antes, s = 0; esquinas.Add(principio);
            void Recta(double m) { if (m < 1e-6) return; Trechos.Add(new Trecho { Inicio = Sitio(aqui, rumbo), DesdeM = s, LargoM = m }); aqui = Sumar(aqui, rumbo, m); s += m; }
            void Arco(int mano, double giro)
            {
                for (double paso = Eje.GiroGrados * Math.PI / 180; giro > 1e-7; giro -= paso)     // trozos iguales a la pieza de curva
                {
                    double g = giro < paso + 1e-7 ? giro : paso, t = R * Math.Tan(g / 2);
                    Trechos.Add(new Trecho { Inicio = Sitio(aqui, rumbo), DesdeM = s, LargoM = 2 * t, Giro = mano * g * 180 / Math.PI });
                    var esquina = Sumar(aqui, rumbo, t); esquinas.Add(esquina); rumbo += mano * g; aqui = Sumar(esquina, rumbo, t); s += 2 * t;
                }
            }
            Recta(RectaM); Arco(una, giro1); Recta(recta); Arco(-una, giro2); Arco(otra, giro3); Recta(RectaM);
            esquinas.Add(final); LargoM = s; return true;
        }

        static Postura Sitio((double x, double y) p, double angulo) => new Postura(p.x, -p.y, Rumbo(angulo));

        /// <summary>Un punto cada pocos metros, con su rumbo y su distancia al principio.</summary>
        public (Postura sitio, double s)[] Muestras
        {
            get
            {
                if (muestras != null) return muestras; var eje = new Eje(esquinas.Select(e => (e.x, -e.y))); int n = (int)Math.Ceiling(LargoM / MuestraM);
                return muestras = Enumerable.Range(0, n + 1).Select(i => (eje.En(LargoM * i / n), LargoM * i / n)).ToArray();
            }
        }

        public bool Equals(Curva o) => o != null && Clave == o.Clave;
        public override bool Equals(object o) => Equals(o as Curva);
        public override int GetHashCode() => Clave.GetHashCode();
        public override string ToString() => Clave;
    }
}
