"""Comprobaciones de los modelos de ciudad: las mismas que las de naturaleza, y que nada se sale de la huella de su ficha."""
import os, sys; AQC = os.path.dirname(os.path.abspath(__file__)); CIU = os.path.abspath(os.path.join(AQC, '..')); sys.path[:0] = [AQC, os.path.join(CIU, '..', 'naturaleza', 'comun')]
import revisar_nat as rn; from revisar_nat import *; from revisar import repartir
rn.BASE, rn.NDATOS, rn.PREFIJO = CIU, os.path.join(CIU, '..', '..', 'datos', 'ciudad'), 'modelos/ciudad'; rn.CLASES.update(edificios='edificio', servicios='edificio', mobiliario='mueble', carretera='via', vehiculos='vehiculo', personas='mueble', epoca='vehiculo', obra='mueble', monumentos='gran_obra', lugares='gran_obra', feria='edificio', granja='edificio', turismo='edificio')
def huella(a, F):
    if a.lv or 'huella_m' not in F: return
    p = a.pts(); p = p[p[:, 2] < 2.2]; H = F['huella_m']; x0, y0 = min(h[0] for h in H), min(h[1] for h in H); x1, y1 = max(h[2] for h in H), max(h[3] for h in H); pide(p[:, 0].min() > x0-.35 and p[:, 0].max() < x1+.35 and p[:, 1].min() > y0-.35 and p[:, 1].max() < y1+.35, a.n, 'se sale de su huella', p.min(0).round(2), p.max(0).round(2), H)
def grupo(g, modelos, extra=None):
    def f(a, F): huella(a, F); extra and extra(a, F)
    repartir({n: uno(g, n, f) for n in modelos})
