using System;
using System.Collections.Generic;
using System.Linq;

namespace Trenes.Logica
{
    public enum TipoEvento { Enganche, EngancheBrusco, ChoqueTopera, Parada, CargaTerminada, DescargaTerminada, CargaInterrumpida, GiroTerminado }

    /// <summary>Algo que ha pasado y que el juego puede contar o hacer sonar.</summary>
    public readonly struct Evento
    {
        public readonly TipoEvento Tipo; public readonly Motivo Motivo; public readonly double VelocidadKmh;
        public Evento(TipoEvento tipo, Motivo motivo, double velocidadKmh) { Tipo = tipo; Motivo = motivo; VelocidadKmh = velocidadKmh; }
        public override string ToString() => $"{Tipo} ({Motivo}, {VelocidadKmh:0.0} km/h)";
    }

    /// <summary>La playa de vías con todo lo que hay encima, y los mandos de la locomotora que se conduce.</summary>
    public sealed class Patio
    {
        /// <summary>Hasta aquí, un enganche es suave. Por encima cuenta como golpe.</summary>
        public const double EngancheSuaveKmh = 5;

        public readonly Red Red;
        readonly List<Corte> cortes = new List<Corte>();
        public IReadOnlyList<Corte> Cortes => cortes;

        public Vehiculo Conducida { get; private set; }
        public double VelocidadMs { get; private set; }
        public double VelocidadKmh => VelocidadMs * 3.6;
        /// <summary>1 hacia el extremo 1 de la locomotora, -1 hacia el 2. Solo cambia en parado.</summary>
        public int Sentido { get; private set; } = 1;
        /// <summary>Todo lo que se ha movido, en metros y en cualquier sentido. Sirve para medir lo andado desde un momento.</summary>
        public double RecorridoM { get; private set; }
        /// <summary>Al tocar otros vehículos los engancha y se para, sin empujarlos hacia lo que tengan detrás.</summary>
        internal bool PararAlEnganchar;
        double regulador, freno;
        public double Regulador { get => regulador; set => regulador = Math.Max(0, Math.Min(1, value)); }
        public double Freno { get => freno; set => freno = Math.Max(0, Math.Min(1, value)); }

        public Patio(Red red) { Red = red; }

        // ---- poner y quitar

        /// <summary>Coloca un corte parado en un tramo. El primer vehículo es el más cercano al extremo A.</summary>
        public Corte Colocar(IEnumerable<Vehiculo> vehiculos, string tramo, double desdeM)
        {
            var c = new Corte(vehiculos, new[] { new Paso(Red.Tramos[tramo], true) }, desdeM);
            if (c.lista.Count == 0) throw new ArgumentException("El corte está vacío");
            if (desdeM < 0 || desdeM + c.LongitudM > Red.Tramos[tramo].LongitudM) throw new ArgumentException($"No cabe en {tramo}");
            if (!Libre(tramo, desdeM, desdeM + c.LongitudM)) throw new ArgumentException($"{tramo} está ocupado");
            cortes.Add(c); return c;
        }

        public void Quitar(Corte c)
        {
            if (c.lista.Contains(Conducida)) { Parar(); Conducida = null; }
            cortes.Remove(c);
        }

        internal void Reponer(Corte c) => cortes.Add(c);

        public bool Libre(string tramo, double desdeM, double hastaM) =>
            !cortes.SelectMany(c => c.Ocupacion()).Any(o => o.tramo.Id == tramo && o.desde < hastaM - Corte.Eps && o.hasta > desdeM + Corte.Eps);

        public Corte CorteDe(Vehiculo v) => cortes.First(c => c.lista.Contains(v));
        public IEnumerable<Vehiculo> Vehiculos => cortes.SelectMany(c => c.lista);

        // ---- órdenes del jugador. Devuelven falso si ahora no se puede

        public bool Conducir(Vehiculo locomotora)
        {
            if (VelocidadMs > 0 || !locomotora.EsLocomotora || !Vehiculos.Contains(locomotora)) return false;
            Conducida = locomotora; Sentido = 1; Parar(); return true;
        }

        public bool CambiarSentido(int sentido)
        {
            if (sentido != 1 && sentido != -1) throw new ArgumentOutOfRangeException(nameof(sentido));
            if (VelocidadMs > 0) return false;
            Sentido = sentido; return true;
        }

        /// <summary>Falso si hay algún vehículo encima.</summary>
        public bool PonerAguja(string desvio, bool aDesviada)
        {
            var n = Red.Nodos[desvio];
            if (n.Tipo != TipoNodo.Desvio) throw new ArgumentException($"{desvio} no es un desvío");
            if (n.ADesviada == aDesviada) return true;
            if (cortes.Any(c => c.camino.Take(c.camino.Count - 1).Any(p => p.NodoFinal == n))) return false;
            n.ADesviada = aDesviada; return true;
        }

        /// <summary>Suelta el enganche entre dos vehículos seguidos. Solo en parado.</summary>
        public bool Desenganchar(Vehiculo uno, Vehiculo otro)
        {
            var c = CorteDe(uno); int i = Math.Min(c.lista.IndexOf(uno), c.lista.IndexOf(otro));
            if (VelocidadMs > 0 || i < 0 || Math.Abs(c.lista.IndexOf(uno) - c.lista.IndexOf(otro)) != 1) return false;
            double corte = c.InicioM + c.lista.Take(i + 1).Sum(v => v.LongitudM);
            var cola = new Corte(c.lista.Take(i + 1), c.camino, c.InicioM);
            var cabeza = new Corte(c.lista.Skip(i + 1), c.camino, corte);
            cortes.Remove(c); cortes.Add(cola); cortes.Add(cabeza); return true;
        }

        // ---- movimiento

        /// <summary>Hace pasar el tiempo. Devuelve lo que ha ocurrido.</summary>
        public List<Evento> Avanzar(double segundos)
        {
            var eventos = new List<Evento>();
            const double paso = 0.05;                       // trozos cortos: el resultado no depende de los fotogramas por segundo
            for (double t = segundos; t > 1e-9 && Conducida != null; t -= paso)
            {
                double dt = Math.Min(t, paso), masa = CorteDe(Conducida).MasaT;
                double empuje = Regulador * Fisica.EsfuerzoN(Conducida.Locomotora, VelocidadMs);
                double resistencia = masa * (VelocidadMs > 0 ? Fisica.ResistenciaRodarNt : Fisica.ResistenciaArranqueNt) + Freno * Fisica.FrenadaMax * masa * 1000;
                double tope = Math.Min(Red.Definicion.VelocidadMaxKmh, Conducida.Locomotora.VelocidadMaxKmh) / 3.6;
                VelocidadMs = Math.Max(0, Math.Min(tope, VelocidadMs + (empuje - resistencia) / (masa * 1000) * dt));
                if (VelocidadMs > 0) Desplazar(Sentido * VelocidadMs * dt, eventos);
            }
            return eventos;
        }

        /// <summary>
        /// Mueve la locomotora esos metros, hacia su extremo 1 si son positivos, y se para donde haya algo.
        /// Si toca otros vehículos, los engancha y sigue con ellos. Devuelve lo recorrido.
        /// </summary>
        public double Desplazar(double metros, List<Evento> eventos = null)
        {
            if (Conducida == null) return 0;
            eventos = eventos ?? new List<Evento>();
            double falta = Math.Abs(metros);
            int sentido = metros < 0 ? -1 : 1;
            while (falta > Corte.Eps)
            {
                var c = DeCabeza(sentido);
                var obs = Obstaculo(c, falta);
                Mover(c, Math.Min(falta, obs.distancia)); falta -= Math.Min(falta, obs.distancia);
                if (obs.motivo == Motivo.Ninguno) break;
                double v = VelocidadKmh;
                if (obs.motivo == Motivo.Vehiculos)
                {
                    eventos.Add(new Evento(v > EngancheSuaveKmh ? TipoEvento.EngancheBrusco : TipoEvento.Enganche, obs.motivo, v));
                    double antes = c.MasaT; Enganchar(c, obs.otro, obs.paso);
                    VelocidadMs *= antes / c.MasaT;         // el empujón se reparte entre todos
                    if (PararAlEnganchar) { Parar(); break; }
                    continue;
                }
                eventos.Add(new Evento(obs.motivo == Motivo.Topera && v > EngancheSuaveKmh ? TipoEvento.ChoqueTopera : TipoEvento.Parada, obs.motivo, v));
                Parar(); break;
            }
            RecorridoM += Math.Abs(metros) - falta; return Math.Abs(metros) - falta;
        }

        /// <summary>Metros libres hacia donde mira el sentido de marcha, y qué hay al final. Para avisar al jugador.</summary>
        public (double metros, Motivo motivo) Visibilidad(double hastaM = 1000)
        {
            if (Conducida == null) return (0, Motivo.Ninguno);
            var o = Obstaculo(DeCabeza(Sentido), hastaM); return (Math.Min(o.distancia, hastaM), o.motivo);
        }

        /// <summary>El tren que se conduce, puesto en el sentido de la marcha, y la vía que pisa y la que tiene por delante.</summary>
        internal (Corte tren, List<Paso> camino) PorDelante(double hastaM)
        {
            var c = DeCabeza(Sentido); var camino = c.camino.ToList(); double queda = hastaM - (c.LargoCamino - c.InicioM - c.LongitudM);
            while (queda > 0 && camino.Count < 200 && Red.Siguiente(camino[camino.Count - 1], out var s, out _)) { camino.Add(s); queda -= s.Tramo.LongitudM; }
            return (c, camino);
        }

        void Parar() { VelocidadMs = 0; Regulador = 0; }

        // El corte de la locomotora, puesto de forma que su cabeza vaya delante en ese sentido.
        Corte DeCabeza(int sentido)
        {
            var c = CorteDe(Conducida);
            if (Conducida.Girado == (sentido > 0)) c.Invertir();
            return c;
        }

        (double distancia, Motivo motivo, Corte otro, Paso paso) Obstaculo(Corte c, double hasta)
        {
            var p = c.camino[c.camino.Count - 1];
            double recorrido = 0, dentro = c.InicioM + c.LongitudM - (c.LargoCamino - p.Tramo.LongitudM);   // metros ya pisados del último tramo
            double catenaria = DistanciaSinCatenaria(c);
            var visto = new HashSet<(Tramo, bool)>();

            (double, Motivo, Corte, Paso) Fin(double d, Motivo m, Corte otro, Paso en) =>
                catenaria < d ? (catenaria <= hasta ? (Math.Max(0, catenaria), Motivo.SinCatenaria, null, en) : (hasta, Motivo.Ninguno, null, en))
                : d <= hasta ? (Math.Max(0, d), m, otro, en) : (hasta, Motivo.Ninguno, null, en);

            while (true)
            {
                double l = p.Tramo.LongitudM, cerca = double.MaxValue; Corte otro = null;
                // El propio tren no cuenta ni en un anillo: su cola se aleja lo mismo que avanza la cabeza.
                foreach (var o in cortes)
                    foreach (var (tramo, desde, hasta1) in o.Ocupacion())
                    {
                        if (tramo != p.Tramo || o == c) continue;
                        double x = p.Directo ? desde : l - hasta1;
                        if (x >= dentro - 1e-3 && x < cerca) { cerca = x; otro = o; }
                    }
                if (otro != null) return Fin(recorrido + cerca - dentro, Motivo.Vehiculos, otro, p);
                if (!Red.Siguiente(p, out var sig, out var motivo)) return Fin(recorrido + l - dentro, motivo, null, p);
                recorrido += l - dentro;
                if (recorrido > hasta || !visto.Add((p.Tramo, p.Directo))) return Fin(double.MaxValue, Motivo.Ninguno, null, p);
                p = sig; dentro = 0;
            }
        }

        /// <summary>Si un corte puede irse por la salida tal como están las agujas; si no, qué se lo impide.</summary>
        public Motivo CaminoALaSalida(Corte c) => CaminoALaSalida(c, out _);
        /// <summary>También dice por qué lado del tren se sale. Si no se puede, el que mira a la derecha del plano.</summary>
        public Motivo CaminoALaSalida(Corte c, out bool deCabeza)
        {
            var mejor = Motivo.Topera; deCabeza = c.LadoDeLaCabeza(c.lista[c.lista.Count / 2]) > 0;
            foreach (bool cabeza in new[] { true, false })
            {
                var p = cabeza ? c.camino[c.camino.Count - 1] : c.camino[0].Inverso; var visto = new HashSet<(Tramo, bool)> { (p.Tramo, p.Directo) }; Motivo m;
                var propio = c.Ocupacion().First(o => o.tramo == p.Tramo);
                if (cortes.Any(o => o != c && o.Ocupacion().Any(x => x.tramo == p.Tramo && (p.Directo ? x.desde >= propio.hasta - 1e-3 : x.hasta <= propio.desde + 1e-3)))) m = Motivo.Vehiculos;
                else
                    while (true)
                    {
                        if (!Red.Siguiente(p, out var sig, out m)) break;
                        p = sig;
                        if (!visto.Add((p.Tramo, p.Directo))) { m = Motivo.Topera; break; }
                        if (cortes.Any(o => o != c && o.Ocupacion().Any(x => x.tramo == p.Tramo))) { m = Motivo.Vehiculos; break; }
                        if (!p.Tramo.Electrificado && c.lista.Any(v => v.EsLocomotora && v.Locomotora.EsElectrica)) { m = Motivo.SinCatenaria; break; }
                    }
                if (m == Motivo.FinDeLinea) { deCabeza = cabeza; return Motivo.Ninguno; }
                if (m != Motivo.Topera) mejor = m;
            }
            return mejor;
        }

        /// <summary>Por dónde sale el tren que se conduce: el camino que pisa y lo que le queda hasta donde lleven las agujas, y dónde está su cola, que es el otro extremo.</summary>
        public (List<Paso> camino, double inicioM, bool deCabeza) HastaLaSalida(Corte c)
        {
            CaminoALaSalida(c, out bool deCabeza); var camino = deCabeza ? c.camino.ToList() : c.camino.AsEnumerable().Reverse().Select(p => p.Inverso).ToList();
            double inicio = deCabeza ? c.InicioM : c.LargoCamino - c.InicioM - c.LongitudM;
            while (camino.Count < 200 && Red.Siguiente(camino[camino.Count - 1], out var s, out _)) camino.Add(s);
            return (camino, inicio, deCabeza);
        }

        // Una eléctrica no pasa de donde acaba el hilo. Los vagones que lleva delante sí.
        double DistanciaSinCatenaria(Corte c)
        {
            if (!Conducida.EsLocomotora || !Conducida.Locomotora.EsElectrica) return double.MaxValue;
            double morro = c.InicioM + c.InicioDe(Conducida) + Conducida.LongitudM, s = 0;
            var p = c.camino[0]; var visto = new HashSet<(Tramo, bool)>();
            for (int i = 0; ; i++)
            {
                if (s + p.Tramo.LongitudM > morro + Corte.Eps || i >= c.camino.Count)
                    if (!p.Tramo.Electrificado) return Math.Max(0, s - morro);
                s += p.Tramo.LongitudM;
                if (i + 1 < c.camino.Count) p = c.camino[i + 1];
                else if (!visto.Add((p.Tramo, p.Directo)) || !Red.Siguiente(p, out p, out _)) return double.MaxValue;
            }
        }

        void Mover(Corte c, double metros)
        {
            c.InicioM += metros;
            while (c.InicioM + c.LongitudM > c.LargoCamino + Corte.Eps && Red.Siguiente(c.camino[c.camino.Count - 1], out var sig, out _)) c.camino.Add(sig);
            c.Recortar();
        }

        void Enganchar(Corte c, Corte otro, Paso contacto)
        {
            // El otro se pone mirando igual que este, de forma que lo que toca sea su cola.
            bool EsCola() => otro.camino[0].Tramo == contacto.Tramo && otro.camino[0].Directo == contacto.Directo;
            if (!EsCola()) otro.Invertir();
            if (!EsCola()) throw new InvalidOperationException($"No se puede enganchar {c} con {otro}");
            var ultimo = c.camino[c.camino.Count - 1];
            bool mismo = ultimo.Tramo == contacto.Tramo && ultimo.Directo == contacto.Directo;
            c.camino.AddRange(otro.camino.Skip(mismo ? 1 : 0));
            c.lista.AddRange(otro.lista);
            cortes.Remove(otro);
        }
    }
}
