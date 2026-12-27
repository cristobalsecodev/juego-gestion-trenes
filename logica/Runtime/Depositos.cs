using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>
    /// Lo que llevan las locomotoras en sus depósitos: agua y carbón o fuel las de vapor, gasóleo las diésel, y todas arena. Se mide de 0 a 1.
    /// Quedarse sin algo nunca deja un tren tirado: sin agua o sin combustible va despacio, y sin arena arranca como si no la hubiera.
    /// </summary>
    public static class Depositos
    {
        public const string Agua = "agua", Carbon = "carbon", Fuel = "fuel", Gasoleo = "gasoleo", Arena = "arena";
        /// <summary>Los kilómetros que da un depósito lleno con un tren de 400 t. Con una locomotora sola da para casi el doble; con un tren muy cargado, para la mitad.</summary>
        static readonly Dictionary<string, double> Km = new Dictionary<string, double> { [Agua] = 25, [Carbon] = 50, [Fuel] = 50, [Gasoleo] = 80 };
        const double TrenMedioT = 400;
        /// <summary>Lo que dura la arena sin parar de echarla, y lo que ayuda: así de más tira la locomotora antes de patinar.</summary>
        internal const double SegundosDeArena = 400, ConArena = 1.3;
        /// <summary>Se echa solo si al tren le cuesta: yendo despacio y ganando menos velocidad que esta, en m/s².</summary>
        internal const double LeCuestaMs2 = 0.25, HastaMs = 15 / 3.6;
        /// <summary>Lo que corre una locomotora sin agua o sin combustible.</summary>
        public const double AgotadaKmh = 15;
        /// <summary>Por debajo de «Justo» se avisa. Por debajo de «Conviene», la ayuda para en la toma, y un recorrido no se la salta. Por encima de «Lleno» ya no cabe más.</summary>
        public const double Justo = 0.2, Conviene = 0.5, Lleno = 0.98;

        public static IReadOnlyList<string> De(FichaLocomotora l) =>
            l.Tipo == "vapor" ? new[] { Agua, l.Tender?.CarbonT > 0 ? Carbon : Fuel, Arena } : l.EsElectrica ? new[] { Arena } : new[] { Gasoleo, Arena };
        public static string Nombre(string que) => que == Gasoleo ? "gasóleo" : que == Carbon ? "carbón" : que;
        /// <summary>La parte del depósito que se va en unos metros.</summary>
        internal static double Gasto(string que, double metros, double masaT) => Km.TryGetValue(que, out double km) ? metros / (km * 1000) * (1 + masaT / TrenMedioT) / 2 : 0;
        internal static string Lista(IEnumerable<string> que) { var l = que.Select(Nombre).ToList(); return l.Count < 2 ? string.Concat(l) : string.Join(", ", l.Take(l.Count - 1)) + " y " + l[l.Count - 1]; }
    }

    // Lo que gastan las locomotoras y dónde se vuelve a llenar.
    public sealed partial class Partida
    {
        /// <summary>Un depósito grande a menos de esto de una toma hace que llene el doble de deprisa.</summary>
        public const double AlcanceReservaM = 150;
        const double RepostarMinimoS = 6;

        bool gastan;
        /// <summary>Si las locomotoras gastan. De entrada, no. Al quitarlo quedan todas llenas, y así siguen. No se guarda con la partida: al cargarla hay que volver a decirlo.</summary>
        public bool Gastan { get => gastan; set { gastan = Patio.EchanArena = value; if (!value) foreach (var v in Todos) v.Llenar(); } }

        /// <summary>Los edificios que llenan depósitos y tienen la vía puesta en su sitio.</summary>
        public IEnumerable<Trazado.Objeto> Tomas => Trazado.Objetos.Where(o => Trazado.Ficha(o).Repone != null && EnSuVia(o));
        bool EnSuVia(Trazado.Objeto o) => Trazado.Piezas.Any(p => p.Inicio.Equals((o.X, o.Fila)) || p.Fin.Equals((o.X, o.Fila)));
        public IEnumerable<Trazado.Objeto> TomasEn(Tramo via) => Tomas.Where(o => Corte.MetrosHasta(new[] { new Paso(via, true) }, 0, o.X, o.Fila).HasValue);
        /// <summary>Lo que se puede reponer en una vía. Con una locomotora, solo lo que lleva ella.</summary>
        public IEnumerable<string> SeReponeEn(Tramo via, Vehiculo locomotora = null) => TomasEn(via).SelectMany(o => Trazado.Ficha(o).Repone.Que).Where(q => locomotora == null || locomotora.Depositos.ContainsKey(q)).Distinct();
        /// <summary>Si cerca de una toma hay un depósito grande de lo mismo.</summary>
        public bool ConReserva(Trazado.Objeto toma)
        {
            var (x, y) = Malla.Metros(toma.X, toma.Fila); var que = Trazado.Ficha(toma).Repone.Que;
            return Trazado.Objetos.Any(o => { if (Trazado.Ficha(o).Reserva?.Any(que.Contains) != true) return false; var (a, b) = Malla.Metros(o.X, o.Fila); return Math.Sqrt((a - x) * (a - x) + (b - y) * (b - y)) <= AlcanceReservaM; });
        }

        IEnumerable<string> LeRepone(Trazado.Objeto o, Vehiculo l, double menosDe) => Trazado.Ficha(o).Repone.Que.Where(q => l.Depositos.TryGetValue(q, out double hay) && hay < menosDe);
        /// <summary>Lo que un edificio le está echando a una locomotora no se lo echa otro a la vez.</summary>
        bool SeLoEchan(Vehiculo l, string que) => faenas.Any(f => f.Vagon == l && f.Repone?.Contains(que) == true);

        /// <summary>
        /// El sitio de una locomotora que hay que poner delante de la toma, en metros desde el principio de su hueco en el tren: la boca
        /// del ténder para el agua y el combustible de las de vapor, y el centro en las demás. La Garratt no tiene ténder: lleva el agua delante y el fuel detrás.
        /// </summary>
        static double Boca(Vehiculo l, FichaConstruccion toma)
        {
            var f = l.Locomotora; double centro = l.LongitudM / 2; if (f.Tipo != "vapor" || toma.Repone.Que.All(q => q == Depositos.Arena)) return centro;
            return centro + (l.Girado ? -1 : 1) * (f.Tender != null ? Colocacion.Cuerpos(f)[1].CentroM : (toma.Repone.Que.Contains(Depositos.Agua) ? 0.3 : -0.3) * l.LongitudM);
        }

        /// <summary>Lo que se puede reponer ahora en una locomotora, donde está. Vale con que alguna parte de ella quede delante.</summary>
        public List<(Trazado.Objeto toma, List<string> que)> PuedeRepostar(Vehiculo locomotora)
        {
            var r = new List<(Trazado.Objeto, List<string>)>(); if (!Patio.Vehiculos.Contains(locomotora)) return r;
            var c = Patio.CorteDe(locomotora); if (Patio.EnMarcha(c) || Giro?.Tren == c) return r; double desde = c.InicioDe(locomotora);
            foreach (var o in Tomas.Where(o => !faenas.Any(f => f.Edificio == o)))
            {
                if (!(c.MetrosHasta(o.X, o.Fila) is double s) || s < desde - Corte.Eps || s > desde + locomotora.LongitudM + Corte.Eps) continue;
                var que = LeRepone(o, locomotora, Depositos.Lleno).Where(q => !SeLoEchan(locomotora, q) && !r.Any(x => x.Item2.Contains(q))).ToList(); if (que.Count > 0) r.Add((o, que));
            }
            return r;
        }

        /// <summary>Empieza a llenar los depósitos de una locomotora con todo lo que tenga delante. Si se va antes de acabar, se queda con lo que le haya dado tiempo. Devuelve por qué no puede, o null.</summary>
        public string Repostar(Vehiculo locomotora)
        {
            var hay = PuedeRepostar(locomotora); if (hay.Count == 0) return "Aquí no hay nada que echarle a esa locomotora";
            foreach (var (o, que) in hay)
            {
                double s = Math.Max(RepostarMinimoS, Trazado.Ficha(o).Repone.Segundos * (1 - que.Min(q => locomotora.Depositos[q])) / (ConReserva(o) ? 2 : 1));
                faenas.Add(new Faena { Edificio = o, Vagon = locomotora, Repone = que, FaltaS = s, TotalS = s, DesvioM = Desvio(locomotora, o) ?? 0 });
            }
            return null;
        }

        /// <summary>Si a una locomotora le conviene pasar por una vía a repostar.</summary>
        internal bool LeConviene(Vehiculo l, Tramo via) => TomasEn(via).Any(o => LeRepone(o, l, Depositos.Conviene).Any());

        // Lo que se gasta en un trozo de tiempo. «Antes» es lo que llevaba andado cada locomotora.
        void Gastar(Dictionary<Marcha, double> antes)
        {
            foreach (var m in Patio.Marchas)
            {
                double metros = antes.TryGetValue(m, out double a) ? m.RecorridoM - a : 0, arena = m.ArenaS; m.ArenaS = 0; if (!gastan || metros <= 0 && arena <= 0) continue;
                // Si tiran varias, entre todas se reparten el peso.
                var tren = Patio.CorteDe(m.Locomotora); var tiran = Patio.Tiran(m.Locomotora, tren); foreach (var l in tiran) Gastar(l, metros, arena, tren.MasaT / tiran.Count);
            }
        }
        void Gastar(Vehiculo l, double metros, double arena, double masa)
        {
            List<string> justo = null, vacio = null;
            foreach (var q in Depositos.De(l.Locomotora))
            {
                double hay = l.Depositos[q], queda = Math.Max(0, hay - (q == Depositos.Arena ? arena / Depositos.SegundosDeArena : Depositos.Gasto(q, metros, masa))); if (queda == hay) continue;
                l.Poner(q, queda); if (q == Depositos.Arena) continue;
                if (queda <= 0) (vacio ??= new List<string>()).Add(q); else if (hay >= Depositos.Justo && queda < Depositos.Justo) (justo ??= new List<string>()).Add(q);
            }
            if (vacio != null) noticias.Enqueue($"La {Patio.NombreDe(l)} se ha quedado sin {Depositos.Lista(vacio)}: va despacio hasta que reposte");
            else if (justo != null) noticias.Enqueue($"A la {Patio.NombreDe(l)} le queda poco {Depositos.Lista(justo)}. {(Tomas.Any(o => LeRepone(o, l, Depositos.Justo).Any()) ? "Llévala a repostar" : $"Pon {Donde(justo[0])} al lado de una vía")}");
        }
        string Donde(string que) => Catalogo.Construcciones.Values.FirstOrDefault(c => c.Repone?.Que.Contains(que) == true) is FichaConstruccion f ? $"«{f.Nombre}»" : "una toma";
    }
}
