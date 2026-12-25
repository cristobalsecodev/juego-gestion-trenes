using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>Qué agujas hay que poner para llevar un tren a una vía.</summary>
    public sealed class Ruta
    {
        /// <summary>Hacia dónde hay que salir: 1 a la derecha, -1 a la izquierda, 0 si ya está allí.</summary>
        public int Hacia;
        /// <summary>Hay que ir y volver: estas agujas son solo las de la ida.</summary>
        public bool ConVuelta;
        public readonly List<(string desvio, bool aDesviada)> Agujas = new List<(string, bool)>();

        /// <summary>El camino más corto, con el menor número de vueltas. Null si no se puede llegar.</summary>
        public static Ruta Buscar(Patio patio, Corte tren, string destino)
        {
            var red = patio.Red; var meta = red.Tramos[destino];
            if (tren.Camino.Any(p => p.Tramo == meta)) return new Ruta();        // ya está en ella
            var ocupados = new HashSet<Tramo>(patio.Cortes.Where(c => c != tren).SelectMany(c => c.Ocupacion()).Select(o => o.tramo)); ocupados.Remove(meta);
            double Coste(Tramo t) => t.LongitudM + (ocupados.Contains(t) ? 2000 : 0);
            var cabeza = tren.Camino[tren.Camino.Count - 1]; var cola = tren.Camino[0].Inverso;

            var coste = new Dictionary<(Tramo, bool), double>(); var desde = new Dictionary<(Tramo, bool), Paso?>(); var hechos = new HashSet<(Tramo, bool)>();
            void Mirar(Paso p, double c, Paso? antes) { var k = (p.Tramo, p.Directo); if (!coste.TryGetValue(k, out double v) || c < v) { coste[k] = c; desde[k] = antes; } }
            Mirar(cabeza, 0, null); Mirar(cola, 0, null);
            while (true)
            {
                var libres = coste.Where(x => !hechos.Contains(x.Key)).ToList(); if (libres.Count == 0) return null;
                var (k, c) = libres.OrderBy(x => x.Value).Select(x => (x.Key, x.Value)).First(); hechos.Add(k);
                var p = new Paso(k.Item1, k.Item2);
                if (p.Tramo == meta && desde[k] != null) return Montar(red, p, desde, patio, tren, cabeza);
                foreach (var s in red.Salidas(p)) Mirar(s, c + Coste(s.Tramo), p);
                if (desde[k] is Paso antes && antes.Tramo != p.Tramo) Mirar(p.Inverso, c + 1000 + tren.LongitudM, p);
            }
        }

        static Ruta Montar(Red red, Paso fin, Dictionary<(Tramo, bool), Paso?> desde, Patio patio, Corte tren, Paso cabeza)
        {
            var pasos = new List<Paso> { fin };
            while (desde[(pasos[0].Tramo, pasos[0].Directo)] is Paso antes) pasos.Insert(0, antes);
            bool deCabeza = pasos[0].Tramo == cabeza.Tramo && pasos[0].Directo == cabeza.Directo;
            var r = new Ruta { Hacia = tren.LadoDeLaCabeza(tren.Vehiculos.Contains(patio.Conducida) ? patio.Conducida : tren.Vehiculos[0]) * (deCabeza ? 1 : -1) };
            for (int i = 0; i + 1 < pasos.Count; i++)
            {
                if (pasos[i].Tramo == pasos[i + 1].Tramo) { r.ConVuelta = true; break; }
                var n = pasos[i].NodoFinal; if (n.Tipo != TipoNodo.Desvio) continue;
                r.Agujas.Add((n.Id, red.EsDesviada(n, pasos[i], pasos[i + 1])));
            }
            return r;
        }
    }
}
