using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>Una zona del mundo vista como alguien que pide cosas: le van llegando vagones de lo que le hace falta, y con eso crece. Un pueblo crece también con la gente que viaja.</summary>
    public sealed class Cliente
    {
        public Zona Zona { get; internal set; }
        public string Nombre => Zona.Nombre;
        public bool EsPueblo { get; internal set; }

        /// <summary>Lo que le hace falta de lo que dan las demás zonas. No cambia en toda la partida, y lo va pidiendo por turno. Vacío si ninguna da nada que le sirva.</summary>
        public IReadOnlyList<Peticion> Necesita { get; internal set; }
        /// <summary>La mercancía que pide ahora, o null si no le hace falta nada; cuántos vagones, y cuántos tiene ya.</summary>
        public string Pide { get; internal set; }
        public int PideVagones { get; internal set; }
        public int Llevados => Pide == null ? 0 : Guardados(Pide);
        public int PedidosCumplidos { get; internal set; }
        internal readonly Dictionary<string, int> guarda = new Dictionary<string, int>();
        /// <summary>Los vagones que tiene de algo que le sirve: si llega antes de pedirlo, no se pierde.</summary>
        public int Guardados(string mercancia) => guarda.TryGetValue(mercancia, out int n) ? n : 0;
        public bool LeSirve(string mercancia) => mercancia != null && (mercancia == Pide || Necesita.Any(n => n.Mercancia == mercancia));

        /// <summary>Lo que lleva ganado para el próximo edificio, y lo que hace falta. Sin próximo edificio, es que ya no le cabe nada más.</summary>
        public double Puntos { get; internal set; }
        public int HaceFalta { get; internal set; }
        public Trazado.Objeto Siguiente { get; internal set; }
        /// <summary>Los edificios que le han salido.</summary>
        public int Nuevos { get; internal set; }

        /// <summary>En un pueblo, los que viven en las casas que hay en él, también en las que pone el jugador; y los viajes que han hecho en tren los que salen de él o vienen.</summary>
        public int Habitantes { get; internal set; }
        public int Viajeros { get; internal set; }
    }

    // Lo que piden las zonas y cómo crecen. Pedir no obliga a nada: no hay prisa, y lo que producen no depende de lo que reciban.
    public sealed partial class Partida
    {
        /// <summary>Un pueblo gana 1 punto con cada viaje. Con cada vagón de lo que necesita, y al completar un pedido, esto.</summary>
        const int PuntosPorVagon = 40, PuntosPorPedido = 100;
        /// <summary>Lo que cuesta una casa por cada uno que vaya a vivir en ella: con un tren pequeño lleno, una casa de las del principio.</summary>
        const int PuntosPorHabitante = 15;
        const int PrimerPedido = 4, PedidoMaximo = 12;
        /// <summary>Los vagones vacíos que trae un tren cuando se piden para una mercancía.</summary>
        const int VaciosMinimo = 4, VaciosMaximo = 8;

        readonly List<Cliente> clientes = new List<Cliente>();

        /// <summary>Mientras el jugador está haciendo obras no salen edificios: así no se mezclan con los suyos.</summary>
        public bool EnObras;
        /// <summary>Una por zona, en el mismo orden.</summary>
        public IReadOnlyList<Cliente> Clientes { get { Mirar(); return clientes; } }
        public IEnumerable<Cliente> Pueblos => Clientes.Where(c => c.EsPueblo);

        void Fundar()
        {
            if (Mundo == null) return; var necesita = Mundo.Necesidades(Catalogo);
            foreach (var z in Mundo.Zonas) { var c = new Cliente { Zona = z, EsPueblo = Catalogo.Mundo.Zona(z.Tipo).Viajeros, Necesita = necesita[z] }; clientes.Add(c); Pedir(c); }
        }

        void Medir(Cliente c)
        {
            c.Siguiente = Mundo.Solares(Catalogo, c.Zona).FirstOrDefault(Trazado.Cabe); if (c.EsPueblo) c.Habitantes = Trazado.Objetos.Where(o => c.Zona.Contiene(o.X, o.Fila)).Sum(o => Trazado.Ficha(o).Habitantes);
            // Una casa cuesta según los que vayan a vivir en ella. En las demás zonas sale un edificio con cada pedido completo.
            c.HaceFalta = c.Siguiente == null ? 0 : c.EsPueblo ? PuntosPorHabitante * Trazado.Ficha(c.Siguiente).Habitantes : 1;
        }

        // Si ya no le cabe nada, no se guarda para luego: si no, al quitar un edificio saldría otro en su sitio.
        static void Ganar(Cliente c, int puntos) { if (c.Siguiente != null) c.Puntos += puntos; }

        // De uno en uno, para que se vean salir.
        void Crecer(Cliente c, List<Evento> eventos)
        {
            if (c.Siguiente == null || c.Puntos < c.HaceFalta) return; var nuevo = c.Siguiente; var con = Trazado.ConObjeto(nuevo); if (con == null) return;
            c.Puntos -= c.HaceFalta; c.Nuevos++; Trazado = con; Mirar(); eventos.Add(new Evento(TipoEvento.EdificioNuevo, Motivo.Ninguno, 0)); string que = con.Ficha(nuevo).Nombre;
            noticias.Enqueue($"{c.Nombre} crece: {char.ToLowerInvariant(que[0]) + que.Substring(1)}" + (c.EsPueblo ? $". Ya viven {c.Habitantes} personas" : "") + (c.Siguiente != null ? "" : c.EsPueblo ? ", y no cabe ninguna casa más" : ". Ya no le cabe nada más"));
        }

        // Lo siguiente de lo que necesita, y cada vez algo más.
        static void Pedir(Cliente c)
        {
            if (c.Necesita.Count == 0) { c.Pide = null; c.PideVagones = 0; return; }
            int i = c.Necesita.ToList().FindIndex(n => n.Mercancia == c.Pide); c.Pide = c.Necesita[(i + 1) % c.Necesita.Count].Mercancia; c.PideVagones = Math.Min(PedidoMaximo, PrimerPedido + c.PedidosCumplidos);
        }

        // Se ha vaciado un vagón en un edificio.
        void Entregar(Trazado.Objeto donde, string mercancia, List<Evento> eventos)
        {
            var c = clientes.FirstOrDefault(x => x.Zona.Contiene(donde.X, donde.Fila)); if (c == null || !c.LeSirve(mercancia)) return;
            c.guarda[mercancia] = c.Guardados(mercancia) + 1; if (c.EsPueblo) Ganar(c, PuntosPorVagon);
            // Con lo que ya tenía guardado puede completar también el siguiente.
            while (c.Pide != null && c.Llevados >= c.PideVagones)
            {
                string que = Catalogo.NombreMercancia(c.Pide); int cuantos = c.PideVagones; c.guarda[c.Pide] -= cuantos; c.PedidosCumplidos++; Ganar(c, c.EsPueblo ? PuntosPorPedido : 1); Pedir(c); eventos.Add(new Evento(TipoEvento.PedidoServido, Motivo.Ninguno, 0));
                noticias.Enqueue($"{c.Nombre} ya tiene sus {cuantos} vagones de {que}. Ahora pide {c.PideVagones} de {Catalogo.NombreMercancia(c.Pide)}");
            }
        }

        /// <summary>
        /// El jugador quiere vagones vacíos para llevar una mercancía. Vienen todos iguales, con una locomotora sin pantógrafo que
        /// puede con ellos llenos: así sirve en cualquier vía. Espera fuera, como los demás trenes. Falso si ya esperan demasiados.
        /// </summary>
        public bool PedirVagones(string mercancia, int cuantos)
        {
            if (DeMercancias >= EsperaMaxima) return false; cuantos = Math.Max(VaciosMinimo, Math.Min(VaciosMaximo, cuantos));
            var ficha = azar.Elegir(Catalogo.Vagones.Values.Where(v => v.Mercancias.Contains(mercancia) && Cargador.Cargar("", v, mercancia, Catalogo, new Azar(1)) != null).ToList()); double lleno = ficha.TaraT + ficha.CargaMaxT;
            var locos = Catalogo.Locomotoras.Values.Where(l => !l.EsUnidad && !l.EsElectrica && Puede(l)).ToList(); var fuertes = locos.Where(l => Fisica.MasaMaxRemolcadaT(l, GeneradorPedidos.RampaMaxima) >= cuantos * lleno).ToList();
            var tren = new TrenEntrante { Numero = siguienteTren++, Vehiculos = { Vehiculo.Nueva(NuevoId(), azar.Elegir(fuertes.Count > 0 ? fuertes : locos), false, true) } };
            for (int i = 0; i < cuantos; i++) { var v = Vehiculo.SinCarga(NuevoId(), ficha, azar.Entre(0, 1) == 1); if (i >= VaciosMinimo && tren.LongitudM + v.LongitudM > TrenMaximoM) break; tren.Vehiculos.Add(v); }
            esperan.Add(tren); return true;
        }
    }
}
