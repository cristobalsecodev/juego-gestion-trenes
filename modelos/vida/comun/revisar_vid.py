"""Comprobaciones de los modelos de vida: las de naturaleza, y que los pies tocan el suelo."""
import os, sys; AQV = os.path.dirname(os.path.abspath(__file__)); VID = os.path.abspath(os.path.join(AQV, '..')); sys.path[:0] = [AQV, os.path.join(VID, '..', 'naturaleza', 'comun')]
import revisar_nat as rn; from revisar_nat import *; from revisar import repartir
rn.BASE, rn.NDATOS, rn.PREFIJO = VID, os.path.join(VID, '..', '..', 'datos', 'vida'), 'modelos/vida'; rn.CLASES.update(personas='persona', animales='persona')
class Quieto(rn.Abierto):
    """el modelo en su postura de reposo: Blender lo abre en el primer paso de la animacion"""
    def __init__(s, *a):
        super().__init__(*a); q = f'_LOD{s.lv}' if s.lv else ''
        for n in cabecera(s.ruta)['nodes']:
            o = next((o for o in bpy.data.objects if o.name == n.get('name')), None)
            if o and o.animation_data: o.animation_data_clear(); x, y, z = n.get('translation', (0, 0, 0)); o.location = (x, -z, y); o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0, 0)
        bpy.context.view_layer.update()
rn.Abierto = Quieto
def pies(a, F):
    """los pies tocan el suelo"""
    if F.get('en_suelo', True): z = a.pts()[:, 2].min(); pide(abs(z) < .06, a.n, a.lv, 'los pies no tocan el suelo', z)
def grupo(g, modelos, extra=None):
    def f(a, F): pies(a, F); extra and extra(a, F)
    repartir({n: uno(g, n, f) for n in modelos})
