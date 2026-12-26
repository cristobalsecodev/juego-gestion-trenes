using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    /// <summary>
    /// Uno de los modelos que forman un vehículo: la máquina, el ténder, una mitad del portaautomóviles, una sección de la ČS7… Todas las medidas
    /// van a lo largo, positivas hacia el extremo 1, que es como mira el modelo (+Z).
    /// </summary>
    public sealed class Cuerpo
    {
        /// <summary>Ruta del modelo, sin el nivel de detalle.</summary>
        public string Modelo;
        /// <summary>Dónde queda su origen, desde el centro del vehículo.</summary>
        public double CentroM;
        public bool Girado;
        /// <summary>Los dos puntos por los que se apoya en la vía, el de delante primero.</summary>
        public double DelanteM, DetrasM;
        /// <summary>Los pivotes de Bogie_1, Bogie_2… En un tren articulado el modelo puede no traer alguno: en ese sitio está el del coche de al lado.</summary>
        public double[] BogiesM = Array.Empty<double>();
        /// <summary>En una Garratt, los ejes por los que se coloca cada grupo motor, desde su pivote y hacia su extremo.</summary>
        public double[] ApoyosGrupoM;
        public double RadioRuedaM;
        public double? RadioRuedaLibreM;
    }

    /// <summary>Dónde va un modelo y, vistos desde él, sus bogies.</summary>
    public sealed class CuerpoColocado
    {
        public Cuerpo Cuerpo;
        public Postura Postura;
        /// <summary>Lo que se levanta del suelo, y lo que sube por cada metro hacia delante. No cuenta las cuestas del propio suelo.</summary>
        public double AlzadoM, Cuesta;
        public (double derecha, double avance, double giro)[] Bogies;
    }

    /// <summary>Una carga suelta sobre su vagón, vista desde el nodo «Carga» del modelo.</summary>
    public sealed class CargaColocada
    {
        public string Carga;
        /// <summary>En qué modelo del vagón va. Solo hay más de uno en los vagones de dos mitades.</summary>
        public int Cuerpo;
        public double AlturaM, AvanceM;
        public bool Girada;
    }

    /// <summary>Convierte «este tren está en este tramo» en dónde va cada modelo, para dibujarlo.</summary>
    public static class Colocacion
    {
        public static List<Cuerpo> Cuerpos(Vehiculo v) => v.EsLocomotora ? Cuerpos(v.Locomotora) : Cuerpos(v.Vagon);

        // En las fichas de los trenes, las posiciones a lo largo crecen hacia el extremo 2: por eso cambian de signo.
        public static List<Cuerpo> Cuerpos(FichaVagon f)
        {
            if (f.EsRama) return Cuerpos(f.Coches);
            double d = (f.DistanciaPivotesM ?? f.DistanciaEjesM ?? f.LongitudM * 0.6) / 2;
            Cuerpo Uno(double centro, bool girado) => new Cuerpo { Modelo = f.Modelo, CentroM = centro, Girado = girado, DelanteM = d, DetrasM = -d, BogiesM = f.DistanciaPivotesM.HasValue ? new[] { d, -d } : Array.Empty<double>(), RadioRuedaM = f.RadioRuedaM };
            return f.Mitades == null ? new List<Cuerpo> { Uno(0, false) } : f.Mitades.Select(m => Uno(-m.CentroM, m.Girado)).ToList();
        }

        // En una articulación, el pivote es también el punto de enganche: los dos coches se apoyan en el mismo sitio de la vía y no se separan en las curvas.
        static List<Cuerpo> Cuerpos(List<CocheDeUnidad> coches) => coches.Select(c =>
        {
            double e = (c.Ficha.DistanciaPivotesM ?? c.Ficha.DistanciaEjesM ?? c.Ficha.LongitudM * 0.6) / 2;
            return new Cuerpo { Modelo = c.Ficha.Modelo, CentroM = c.CentroM, Girado = c.Girado, DelanteM = e, DetrasM = -e, BogiesM = c.Ficha.DistanciaPivotesM.HasValue ? new[] { e, -e } : Array.Empty<double>(), RadioRuedaM = c.Ficha.RadioRuedaM };
        }).ToList();

        public static List<Cuerpo> Cuerpos(FichaLocomotora f)
        {
            if (f.EsUnidad) return Cuerpos(f.Coches);
            double d = f.DistanciaPivotesM / 2;
            Cuerpo Una(double centro, bool girado) => new Cuerpo { Modelo = f.Modelo, CentroM = centro, Girado = girado, DelanteM = d, DetrasM = -d, BogiesM = f.BogiesM?.Select(b => -b).ToArray() ?? new[] { d, -d }, ApoyosGrupoM = f.ApoyosGrupoM?.ToArray(), RadioRuedaM = f.RadioRuedaM, RadioRuedaLibreM = f.RadioRuedaLibreM };
            if (f.Secciones != null) return f.Secciones.Select(s => Una(-s.CentroM, s.Girado)).ToList();
            var maquina = Una(0, false); var r = new List<Cuerpo> { maquina };
            if (f.Tender != null)
            {
                double t = f.Tender.DistanciaPivotesM / 2;
                maquina.CentroM = f.LongitudM / 2 - f.Enganche1M.Value;
                r.Add(new Cuerpo { Modelo = f.Tender.Modelo, CentroM = maquina.CentroM - f.Enganche2M.Value - f.Tender.Enganche1M, DelanteM = t, DetrasM = -t, BogiesM = new[] { t, -t }, RadioRuedaM = f.Tender.RadioRuedaM });
            }
            return r;
        }

        /// <summary>Los modelos de todos los vehículos de un corte.</summary>
        public static IEnumerable<(Vehiculo vehiculo, List<CuerpoColocado> cuerpos)> De(Red red, Corte c)
        {
            var (eje, cola) = Eje.De(red, c.Camino, c.InicioM); var alzado = Alzado(c.Camino, cola - c.InicioM);
            foreach (var v in c.Vehiculos) { yield return (v, De(v, eje, cola + v.LongitudM / 2, !v.Girado, alzado)); cola += v.LongitudM; }
        }

        /// <summary>Lo que se levanta del suelo un camino, por los metros de una línea que empieza «antes» de él. Null si va todo por el suelo.</summary>
        public static Func<double, double> Alzado(IReadOnlyList<Paso> camino, double antes)
        {
            if (camino.All(p => p.Tramo.AlzadoM == null)) return null;
            return s => { s -= antes; foreach (var p in camino) { double l = p.Tramo.LongitudM; if (s <= l) return s < 0 ? 0 : p.Tramo.AlzadoEn(p.Directo ? s : l - s); s -= l; } return 0; };
        }

        /// <summary>Un vehículo con su centro a esa distancia del principio de la línea. «Directo» es con el extremo 1 hacia el final.</summary>
        public static List<CuerpoColocado> De(Vehiculo v, Eje eje, double centroM, bool directo, Func<double, double> alzado = null)
        {
            var r = new List<CuerpoColocado>();
            foreach (var c in Cuerpos(v))
            {
                double origen = centroM + (directo ? c.CentroM : -c.CentroM); int hacia = directo != c.Girado ? 1 : -1;
                Postura En(double m) { var p = eje.En(origen + hacia * m); return hacia > 0 ? p : new Postura(p.X, p.Z, p.Rumbo + 180); }
                Postura Apoyado(double delante, double detras) { var a = En(delante); var b = En(detras); return Postura.Entre((b.X, b.Z), (a.X, a.Z), -detras / (delante - detras)); }
                Postura cuerpo; Postura[] bogies;
                if (c.ApoyosGrupoM != null)     // cada grupo motor va por sus ruedas, y el cuerpo une los dos pivotes
                {
                    double lejos = c.ApoyosGrupoM[0], cerca = c.ApoyosGrupoM[1];
                    Postura Grupo(double pivote, int s)
                    {
                        var a = En(pivote + s * lejos); var b = En(pivote + s * cerca); var g = Postura.Entre((b.X, b.Z), (a.X, a.Z), -cerca / (lejos - cerca));
                        return s > 0 ? g : new Postura(g.X, g.Z, g.Rumbo + 180);
                    }
                    bogies = new[] { Grupo(c.DelanteM, 1), Grupo(c.DetrasM, -1) };
                    cuerpo = Postura.Entre((bogies[1].X, bogies[1].Z), (bogies[0].X, bogies[0].Z));
                }
                else { cuerpo = Apoyado(c.DelanteM, c.DetrasM); bogies = c.BogiesM.Select(En).ToArray(); }
                double A(double m) => alzado?.Invoke(origen + hacia * m) ?? 0; double sube = (A(c.DelanteM) - A(c.DetrasM)) / (c.DelanteM - c.DetrasM);
                r.Add(new CuerpoColocado { Cuerpo = c, Postura = cuerpo, AlzadoM = A(c.DetrasM) - sube * c.DetrasM, Cuesta = sube, Bogies = bogies.Select(b => cuerpo.Relativa(b)).ToArray() });
            }
            return r;
        }

        /// <summary>Dónde va cada carga suelta. Reparte la lista igual que <see cref="Cargador"/>, que solo guarda cuáles son.</summary>
        public static List<CargaColocada> Cargas(Vehiculo v, Catalogo cat)
        {
            return v.EsLocomotora ? new List<CargaColocada>() : Cargas(v.Vagon, v.Cargas, cat);
        }

        /// <summary>Lo mismo, de un vagón que todavía no la lleva: el que se está cargando.</summary>
        public static List<CargaColocada> Cargas(FichaVagon f, IReadOnlyList<string> cuales, Catalogo cat)
        {
            var r = new List<CargaColocada>(); if (cuales.Count == 0) return r;
            var c = cuales.Select(id => cat.Cargas[id]).ToList();
            void Poner(FichaCarga q, double avance, double altura = 0, int cuerpo = 0, bool girada = false) => r.Add(new CargaColocada { Carga = q.Id, AvanceM = avance, AlturaM = altura, Cuerpo = cuerpo, Girada = girada });
            void EnFila(IReadOnlyList<double> largos, double hueco) { double x = (largos.Sum() + hueco * (largos.Count - 1)) / 2; for (int i = 0; i < largos.Count; i++) { Poner(c[i], x - largos[i] / 2); x -= largos[i] + hueco; } }

            if (f.Cunas != null) { var cunas = Cargador.CunasPara(f, c[0]); for (int i = 0; i < c.Count; i++) Poner(c[i], -f.Cunas[cunas[i]].PosicionM, f.Cunas[cunas[i]].AlturaM[c[i].Id]); }
            else if (f.Pisos != null)
            {
                int k = 0; double separacion = f.SeparacionCochesM ?? 0;
                for (int m = 0; m < (f.Mitades?.Count ?? 1); m++)
                    foreach (var p in f.Pisos)
                    {
                        var aqui = new List<FichaCarga>(); double sitio = p.HastaM - p.DesdeM;
                        while (k < c.Count && c[k].LongitudM <= sitio && c[k].AlturaM <= (p.AltoLibreM ?? double.MaxValue)) { aqui.Add(c[k]); sitio -= c[k++].LongitudM + separacion; }
                        // Lo que sobra se reparte entre los coches y los dos extremos.
                        double hueco = (p.HastaM - p.DesdeM - aqui.Sum(a => a.LongitudM)) / (aqui.Count + 1), y = p.DesdeM; bool girados = f.Mitades?[m].Girado ?? false;
                        foreach (var a in aqui) { y += hueco; Poner(a, -(y + a.LongitudM / 2), p.AlturaM, m, girados); y += a.LongitudM; }
                    }
            }
            else if (f.CapacidadTeu.HasValue) EnFila(c.Select(q => (f.LargoUtilM ?? 0) * (q.Teu ?? 1) / f.CapacidadTeu.Value).ToList(), 0);
            else if (f.HuecosCargaM != null) for (int i = 0; i < c.Count; i++) Poner(c[i], -f.HuecosCargaM[i]);
            else EnFila(c.Select(q => q.LongitudM).ToList(), Cargador.HuecoM);
            return r;
        }
    }
}
