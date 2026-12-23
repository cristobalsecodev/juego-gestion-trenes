using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>Una locomotora o un vagón concreto de la partida, con lo que lleva encima.</summary>
    public sealed class Vehiculo
    {
        public string Id { get; private set; }
        public FichaLocomotora Locomotora { get; private set; }
        public FichaVagon Vagon { get; private set; }
        /// <summary>La locomotora de maniobras no puede salir con el tren.</summary>
        public bool DeManiobras { get; private set; }
        public string Mercancia { get; private set; }
        public string Subtipo { get; private set; }
        public double MasaCargaT { get; private set; }
        /// <summary>Fichas de las cargas sueltas que lleva; vacía si va a granel.</summary>
        public IReadOnlyList<string> Cargas { get; private set; } = Array.Empty<string>();
        /// <summary>Si es falso, el extremo 1 mira hacia la cabeza de su corte.</summary>
        public bool Girado { get; internal set; }

        public bool EsLocomotora => Locomotora != null;
        public string FichaId => EsLocomotora ? Locomotora.Id : Vagon.Id;
        public double LongitudM => EsLocomotora ? Locomotora.LongitudM : Vagon.LongitudM;
        public double MasaT => EsLocomotora ? Locomotora.MasaT : Vagon.TaraT + MasaCargaT;

        public static Vehiculo Nueva(string id, FichaLocomotora ficha, bool deManiobras, bool girado = false) =>
            new Vehiculo { Id = id, Locomotora = ficha, DeManiobras = deManiobras, Girado = girado };

        public static Vehiculo Nuevo(string id, FichaVagon ficha, string mercancia, string subtipo, double masaT, IEnumerable<string> cargas, bool girado = false) =>
            new Vehiculo { Id = id, Vagon = ficha, Mercancia = mercancia, Subtipo = subtipo, MasaCargaT = masaT, Cargas = cargas.ToList(), Girado = girado };
    }

    /// <summary>Decide qué cabe en cada vagón.</summary>
    public static class Cargador
    {
        /// <summary>Un vagón cargado con esa mercancía, o null si no hay ninguna carga suya que quepa.</summary>
        public static Vehiculo Cargar(string id, FichaVagon v, string mercancia, Catalogo cat, Azar azar)
        {
            if (!v.Mercancias.Contains(mercancia)) throw new ArgumentException($"{v.Id} no lleva {mercancia}");
            bool girado = azar.Entre(0, 1) == 1;
            var sueltas = cat.Cargas.Values.Where(c => c.Mercancia == mercancia).ToList();
            if (sueltas.Count == 0) return Vehiculo.Nuevo(id, v, mercancia, null, MasaGranel(v, cat.Mercancias[mercancia]), Array.Empty<string>(), girado);

            azar.Barajar(sueltas);
            foreach (var primera in sueltas)
            {
                var puestas = Colocar(v, primera, sueltas, azar);
                if (puestas.Count > 0) return Vehiculo.Nuevo(id, v, mercancia, primera.Subtipo, puestas.Sum(c => c.MasaEnVagonT), puestas.Select(c => c.Id), girado);
            }
            return null;
        }

        static double MasaGranel(FichaVagon v, FichaMercancia m) =>
            v.VolumenM3.HasValue && m.DensidadTM3.HasValue ? Math.Min(v.CargaMaxT, v.VolumenM3.Value * m.DensidadTM3.Value) : v.CargaMaxT;

        /// <summary>Entre dos cargas puestas en fila sobre el piso.</summary>
        internal const double HuecoM = 0.5;

        /// <summary>Las cunas para una bobina, de las más fuertes a las más flojas y sin usar dos seguidas.</summary>
        internal static List<int> CunasPara(FichaVagon v, FichaCarga bobina)
        {
            var usadas = new List<int>(); double libre = v.CargaMaxT + 1e-9;
            foreach (int i in Enumerable.Range(0, v.Cunas.Count).OrderByDescending(i => v.Cunas[i].CargaMaxT))
                if (!usadas.Contains(i - 1) && !usadas.Contains(i + 1) && v.Cunas[i].AlturaM.ContainsKey(bobina.Id) && bobina.MasaEnVagonT <= Math.Min(v.Cunas[i].CargaMaxT, libre)) { usadas.Add(i); libre -= bobina.MasaEnVagonT; }
            return usadas;
        }

        static List<FichaCarga> Colocar(FichaVagon v, FichaCarga primera, List<FichaCarga> todas, Azar azar)
        {
            var r = new List<FichaCarga>();
            double Libre() => v.CargaMaxT - r.Sum(c => c.MasaEnVagonT) + 1e-9;

            if (v.Cunas != null) r.AddRange(CunasPara(v, primera).Select(_ => primera));        // bobinas
            else if (v.Pisos != null)         // automóviles: en cada mitad y en cada piso, uno detrás de otro
            {
                for (int m = 0; m < (v.Mitades?.Count ?? 1); m++)
                    foreach (var p in v.Pisos)
                    {
                        double sitio = p.HastaM - p.DesdeM, separacion = v.SeparacionCochesM ?? 0;
                        while (true)
                        {
                            var caben = todas.Where(c => c.LongitudM <= sitio && c.MasaEnVagonT <= Libre() && c.AlturaM <= (p.AltoLibreM ?? double.MaxValue)).ToList();
                            if (caben.Count == 0) break;
                            var c1 = azar.Elegir(caben); r.Add(c1); sitio -= c1.LongitudM + separacion;
                        }
                    }
            }
            else if (v.CapacidadTeu.HasValue) // contenedores
            {
                int teu = v.CapacidadTeu.Value;
                foreach (var c in new[] { primera }.Concat(todas).Concat(todas).Concat(todas))
                    if ((c.Teu ?? 1) <= teu && c.MasaEnVagonT <= Libre()) { r.Add(c); teu -= c.Teu ?? 1; }
            }
            else if (v.HuecosCargaM != null)  // palés: uno por hueco de la puerta
            {
                foreach (var _ in v.HuecosCargaM) if (primera.MasaEnVagonT <= Libre()) r.Add(primera);
            }
            else                              // lo demás, a lo largo del piso, repitiendo la misma carga
            {
                double sitio = v.LargoUtilM ?? 0;
                while (primera.LongitudM <= sitio && primera.MasaEnVagonT <= Libre()) { r.Add(primera); sitio -= primera.LongitudM + HuecoM; }
            }
            return r;
        }
    }
}
