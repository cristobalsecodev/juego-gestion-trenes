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
        /// <summary>Un vagón sin nada dentro. En la playa se puede cargar: ver Edificios.cs.</summary>
        public bool Vacio => !EsLocomotora && !EsCoche && Mercancia == null;
        /// <summary>Un coche de viajeros de los que lleva una locomotora.</summary>
        public bool EsCoche => Vagon?.Plazas > 0;
        /// <summary>Varios coches en una pieza, como un Talgo. Lo lleva una locomotora, pero no se forma con él ningún pedido.</summary>
        public bool EsRama => Vagon != null && Vagon.EsRama;
        /// <summary>Los coches de una unidad o de una rama; null en lo demás.</summary>
        public IReadOnlyList<CocheDeUnidad> Coches => EsLocomotora ? Locomotora.Coches : Vagon.Coches;
        public int Plazas => EsLocomotora ? Locomotora.Plazas : Vagon.Plazas;
        /// <summary>Quién va dentro, en grupos con el mismo billete: ver Viajeros.cs.</summary>
        internal readonly List<Grupo> grupos = new List<Grupo>();
        public int Viajeros => grupos.Sum(g => g.Cuantos);
        readonly Dictionary<string, double> depositos = new Dictionary<string, double>();
        /// <summary>Lo que queda en cada depósito de una locomotora, de 0 a 1. Vacío en los vagones. Ver Depositos.cs.</summary>
        public IReadOnlyDictionary<string, double> Depositos => depositos;
        /// <summary>Se ha quedado sin agua o sin combustible, y va despacio.</summary>
        public bool Agotada => depositos.Any(d => d.Value <= 0 && d.Key != Logica.Depositos.Arena);
        internal void Poner(string que, double cuanto) { if (depositos.ContainsKey(que)) depositos[que] = Math.Max(0, Math.Min(1, cuanto)); }
        internal void Llenar() { foreach (var q in depositos.Keys.ToList()) depositos[q] = 1; }
        /// <summary>Si es falso, el extremo 1 mira hacia la cabeza de su corte.</summary>
        public bool Girado { get; internal set; }

        public bool EsLocomotora => Locomotora != null;
        public string FichaId => EsLocomotora ? Locomotora.Id : Vagon.Id;
        public double LongitudM => EsLocomotora ? Locomotora.LongitudM : Vagon.LongitudM;
        /// <summary>Lo más deprisa que puede ir. Un tren no pasa de la del más lento de los suyos.</summary>
        public double VelocidadMaxKmh => EsLocomotora ? Locomotora.VelocidadMaxKmh : Vagon.VelocidadMaxKmh;
        public double MasaT => EsLocomotora ? Locomotora.MasaT : Vagon.TaraT + MasaCargaT;

        public static Vehiculo Nueva(string id, FichaLocomotora ficha, bool deManiobras, bool girado = false)
        {
            var v = new Vehiculo { Id = id, Locomotora = ficha, DeManiobras = deManiobras, Girado = girado }; foreach (var q in Logica.Depositos.De(ficha)) v.depositos[q] = 1; return v;
        }

        public static Vehiculo Nuevo(string id, FichaVagon ficha, string mercancia, string subtipo, double masaT, IEnumerable<string> cargas, bool girado = false) =>
            new Vehiculo { Id = id, Vagon = ficha, Mercancia = mercancia, Subtipo = subtipo, MasaCargaT = masaT, Cargas = cargas.ToList(), Girado = girado };

        public static Vehiculo SinCarga(string id, FichaVagon ficha, bool girado = false) => new Vehiculo { Id = id, Vagon = ficha, Girado = girado };

        internal void Cargar(Contenido c) { Mercancia = c.Mercancia; Subtipo = c.Subtipo; MasaCargaT = c.MasaT; Cargas = c.Cargas; }
        internal void Vaciar() { Mercancia = Subtipo = null; MasaCargaT = 0; Cargas = Array.Empty<string>(); }
    }

    /// <summary>Lo que se mete en un vagón.</summary>
    public sealed class Contenido
    {
        public string Mercancia, Subtipo;
        public double MasaT;
        /// <summary>Fichas de las cargas sueltas; vacía si va a granel.</summary>
        public List<string> Cargas = new List<string>();
    }

    /// <summary>Decide qué cabe en cada vagón.</summary>
    public static class Cargador
    {
        /// <summary>Un vagón cargado con esa mercancía, o null si no hay ninguna carga suya que quepa.</summary>
        public static Vehiculo Cargar(string id, FichaVagon v, string mercancia, Catalogo cat, Azar azar)
        {
            if (!v.Mercancias.Contains(mercancia)) throw new ArgumentException($"{v.Id} no lleva {mercancia}");
            bool girado = azar.Entre(0, 1) == 1; var c = Elegir(v, mercancia, null, cat, azar);
            return c == null ? null : Vehiculo.Nuevo(id, v, c.Mercancia, c.Subtipo, c.MasaT, c.Cargas, girado);
        }

        /// <summary>Lo que cabe en ese vagón de una mercancía y, si se dice, de un subtipo. Null si no cabe nada.</summary>
        public static Contenido Elegir(FichaVagon v, string mercancia, string subtipo, Catalogo cat, Azar azar)
        {
            var sueltas = cat.Cargas.Values.Where(c => c.Mercancia == mercancia && (subtipo == null || c.Subtipo == subtipo)).ToList(); bool suelta = sueltas.Count > 0;
            if (v.Tipo != "cerrado") sueltas.RemoveAll(c => c.ACubierto);
            if (!suelta) return subtipo != null ? null : new Contenido { Mercancia = mercancia, MasaT = MasaGranel(v, cat.Mercancias[mercancia]) };

            azar.Barajar(sueltas);
            foreach (var primera in sueltas)
            {
                var puestas = Colocar(v, primera, sueltas, azar, cat.Mercancias[mercancia].Mezcla);
                if (puestas.Count > 0) return new Contenido { Mercancia = mercancia, Subtipo = primera.Subtipo, MasaT = puestas.Sum(c => c.MasaEnVagonT), Cargas = puestas.Select(c => c.Id).ToList() };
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

        static List<FichaCarga> Colocar(FichaVagon v, FichaCarga primera, List<FichaCarga> todas, Azar azar, bool mezcla)
        {
            var r = new List<FichaCarga>();
            double Libre() => v.CargaMaxT - r.Sum(c => c.MasaEnVagonT) + 1e-9;
            // La que va en el siguiente sitio: siempre la misma o, si la mercancía se mezcla, cualquiera que quepa. Null si no cabe.
            FichaCarga Otra(double sitio)
            {
                bool Cabe(FichaCarga c) => c.LongitudM <= sitio && c.MasaEnVagonT <= Libre();
                if (!mezcla || r.Count == 0) return Cabe(primera) ? primera : null;
                var caben = todas.Where(Cabe).ToList(); return caben.Count == 0 ? null : azar.Elegir(caben);
            }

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
                foreach (var _ in v.HuecosCargaM) if (Otra(double.MaxValue) is FichaCarga c) r.Add(c);
            }
            else                              // lo demás, a lo largo del piso, una detrás de otra
            {
                double sitio = v.LargoUtilM ?? 0;
                while (Otra(sitio) is FichaCarga c) { r.Add(c); sitio -= c.LongitudM + HuecoM; }
            }
            return r;
        }
    }
}
