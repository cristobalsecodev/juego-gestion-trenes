using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>
    /// Decide cuándo puede salir un tren que va solo si hay otros moviéndose. Un tren no sale hasta tener libre todo su camino, y
    /// entonces lo reserva entero: así ninguno se queda a medias tapando a otro. Lo que deja atrás queda libre para el siguiente.
    /// Si dos se esperan el uno al otro, uno se aparta a una vía libre.
    /// </summary>
    internal static class Turnos
    {
        /// <summary>Lo que un tren está dispuesto a alargar el viaje para no esperar.</summary>
        const double RodeoM = 800;

        /// <summary>Una de cuatro cosas: la etapa que toca, que ya ha llegado (todo null), por qué no puede llegar, o a qué hay que esperar.</summary>
        public struct Turno
        {
            public Etapa Etapa; public string Error, Espera; public List<Vehiculo> AQuien; public HashSet<IReservable> Quiere;
            /// <summary>La etapa no es para llegar, sino para apartarse a esta vía.</summary>
            public Tramo Aparte;
        }

        /// <summary>Los demás trenes que se mueven o que están esperando para hacerlo. Los que están parados son un obstáculo más.</summary>
        static List<Marcha> Otros(Patio p, Corte tren) => p.Marchas.Where(m => (m.Viaje != null || m.VelocidadMs > 0) && !tren.Vehiculos.Contains(m.Locomotora)).ToList();

        /// <summary>Para ir a una vía.</summary>
        public static Turno Pedir(Patio p, Vehiculo locomotora, Tramo meta, Modo modo, bool seAparta = false) =>
            Repartir(p, locomotora, meta, (sinContar, prohibidos) => Planificador.Buscar(p, locomotora, meta, modo, sinContar, prohibidos), seAparta);
        /// <summary>Para moverse unos metros en la vía en la que ya está.</summary>
        public static Turno Mover(Patio p, Vehiculo locomotora, Tramo donde, double metros, bool seAparta = false) =>
            Repartir(p, locomotora, donde, (sinContar, prohibidos) => { var e = Planificador.Mover(p, locomotora, metros, sinContar, prohibidos); return (e, e == null ? "No hay vía libre" : null); }, seAparta);

        /// <summary>Lo que tiene otro: lo reservado y donde está. Un cruce por el que solo va a pasar no cuenta: se le espera al llegar a él.</summary>
        static IEnumerable<IReservable> De(Patio p, Marcha m) { var c = p.CorteDe(m.Locomotora); return m.Reservados.Concat(c.Camino.Select(x => (IReservable)x.Tramo)).Concat(p.Red.Definicion.Cruces.Where(x => x.Pisa(c) && !p.DePaso(c, x))); }
        /// <summary>Todo lo que les estorbaría a los demás: también los cruces que van a pasar y, los que esperan, por donde quieren ir.</summary>
        static HashSet<IReservable> DeOtros(Patio p, List<Marcha> otros) => new HashSet<IReservable>(otros.SelectMany(m => De(p, m).Concat(m.PorPasar.Select(q => (IReservable)q.Cruce)).Concat(m.CrucesDespues).Concat(m.Viaje?.quiere ?? Enumerable.Empty<IReservable>())));

        /// <summary>Quitarse de en medio para dejar pasar a otros, a una vía con nombre donde no les estorbe. Sin etapa si no hay ninguna.</summary>
        public static Turno Apartar(Patio p, Vehiculo locomotora, Tramo meta)
        {
            var tren = p.CorteDe(locomotora); var otros = Otros(p, tren); var malas = DeOtros(p, otros); var reservado = new HashSet<IReservable>(otros.SelectMany(m => m.Reservados));
            if (tren.Camino.Any(x => reservado.Contains(x.Tramo))) return new Turno();
            // Las vías que solo están de paso no valen: no tienen nombre.
            var (via, etapa) = p.Red.Definicion.Tramos.Where(t => t.Nombre != null && t != meta && !malas.Contains(t) && !tren.Camino.Any(x => x.Tramo == t))
                .Select(t => (t, e: Planificador.Buscar(p, locomotora, t, Modo.Parar, null, reservado).etapa)).Where(x => x.e != null && !x.e.NoCabe && !x.e.Encima.Any(malas.Contains)).OrderBy(x => x.e.Coste).FirstOrDefault();
            return new Turno { Etapa = etapa, Aparte = via };
        }

        static Turno Repartir(Patio p, Vehiculo locomotora, Tramo meta, Func<ICollection<Corte>, HashSet<IReservable>, (Etapa etapa, string error)> Buscar, bool seAparta)
        {
            var tren = p.CorteDe(locomotora); var otros = Otros(p, tren);
            if (otros.Count == 0) { var (e, error) = Buscar(null, null); return new Turno { Etapa = e, Error = error }; }

            var suyos = otros.ToDictionary(m => m, m => new HashSet<IReservable>(De(p, m)));
            var (ideal, malo) = Buscar(otros.Select(m => p.CorteDe(m.Locomotora)).ToList(), null); if (ideal == null && malo == null) return new Turno();
            // Si otro viene a pararse a su lado, tiene reservada la vía en la que está este: no se mueve hasta que llegue.
            var viene = otros.Where(m => tren.Camino.Any(x => m.Reserva(x.Tramo))).Select(m => m.Locomotora).ToList(); if (viene.Count > 0) return new Turno { Espera = Pase(p, viene), AQuien = viene };
            var ahora = Buscar(null, new HashSet<IReservable>(suyos.Values.SelectMany(t => t))).etapa;
            if (ahora != null && (ideal == null || ahora.Coste <= ideal.Coste + RodeoM)) return new Turno { Etapa = ahora };
            if (ideal == null) return new Turno { Error = malo };

            var delante = otros.Where(m => ideal.Todas.Any(suyos[m].Contains)).ToList(); if (delante.Count == 0) delante = otros;
            var quien = delante.Select(m => m.Locomotora).ToList(); var quiere = new HashSet<IReservable>(ideal.Todas);
            // Si a quien se espera está esperando a este, nadie se mueve. Se pasa dando un rodeo o quedándose detrás, si se cabe y no
            // le cierra el paso al otro; si no, se aparta. Y si tampoco puede, se queda detrás de todas formas.
            if (SeEsperan(p, tren, quien) is Vehiculo cruzada)
            {
                var reservado = new HashSet<IReservable>(otros.SelectMany(m => m.Reservados));
                var laxa = ahora ?? Buscar(null, reservado).etapa; if (laxa?.NoCabe == true) laxa = null;
                if (laxa != null && !(seAparta && otros.Any(m => m.Viaje?.Espera != null && (m.Viaje.quiere.Contains(meta) || laxa.Encima.Any(m.Viaje.quiere.Contains))))) return new Turno { Etapa = laxa };
                if (seAparta && Apartar(p, locomotora, meta) is var aparte && aparte.Etapa != null) return aparte;
                if (laxa != null) return new Turno { Etapa = laxa };
                // Mientras se mueva algún otro, puede que al irse deje sitio.
                if (!otros.Any(m => m.VelocidadMs > 0)) return new Turno { Espera = $"Se corta el paso con la {p.NombreDe(cruzada)}: aparta una de las dos", AQuien = quien, Quiere = quiere };
            }
            return new Turno { Espera = Pase(p, quien), AQuien = quien, Quiere = quiere };
        }
        static string Pase(Patio p, List<Vehiculo> quien) => $"Espera a que pase la {p.NombreDe(quien[0])}";

        // Si siguiendo a quién espera cada uno se vuelve al principio. Devuelve la primera de esa cadena.
        static Vehiculo SeEsperan(Patio p, Corte tren, List<Vehiculo> aQuien)
        {
            foreach (var primera in aQuien)
            {
                var vistas = new HashSet<Vehiculo> { primera }; var cola = new Queue<Vehiculo>(); cola.Enqueue(primera);
                while (cola.Count > 0)
                {
                    var v = p.Viajes.FirstOrDefault(x => x.Locomotora == cola.Peek()); cola.Dequeue(); if (v?.Espera == null) continue;
                    foreach (var o in v.aQuien) { if (tren.Vehiculos.Contains(o)) return primera; if (vistas.Add(o)) cola.Enqueue(o); }
                }
            }
            return null;
        }
    }
}
