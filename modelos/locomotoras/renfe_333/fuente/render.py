"""Renders de comprobacion. Uso: python render.py [rapido] [LODn] vista vista...   (rapido: menos muestras y a media resolucion)"""
import os, sys, importlib.util, bpy
from mathutils import Vector
AQUI = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location('r252', os.path.join(AQUI, '../../renfe_252/fuente/render.py')); r = importlib.util.module_from_spec(sp); sp.loader.exec_module(r)
# camara, objetivo, focal (o ancho en metros si es ortografica), tamano
VISTAS = {'tres_cuartos': ((8.8, -21.4, 2.3), (.3, -4.4, 2.15), 44), 'lateral': ((-60, 0, 2.35), (0, 0, 2.35), 21.8, (1900, 480)), 'techo': ((-8.2, -16.0, 10.2), (0, -3.0, 2.9), 36), 'morro': ((4.3, -15.0, 2.5), (.1, -9.4, 2.2), 42),
 'bogie': ((7.0, -8.8, 1.3), (0, -6.2, .95), 44), 'frente': ((0, -40, 2.2), (0, 0, 2.2), 5.2, (900, 900)), 'cola': ((8.4, 21.0, 3.2), (.2, 4.4, 2.2), 44), 'ventiladores': ((-6.5, 14.5, 8.6), (0, 4.6, 3.4), 40), 'puerta': ((5.2, -8.6, 2.6), (1.4, -7.0, 2.3), 40)}
def main():
    a = sys.argv[1:]; rap = 'rapido' in a; a = [x for x in a if x != 'rapido']; niv = a.pop(0) if a and a[0].startswith('LOD') else 'LOD0'; bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_333.blend', use_scripts=False, load_ui=False)
    for n in ('LOD0', 'LOD1', 'LOD2'):
        if n in bpy.data.collections: bpy.data.collections[n].hide_render = n != niv; bpy.context.view_layer.layer_collection.children[n].hide_viewport = n != niv
    r.shoot('', []); s = bpy.context.scene; tag = 'renfe333' if niv == 'LOD0' else 'renfe333_'+niv          # luces y suelo comunes con la 252; las camaras, propias
    if rap: s.cycles.samples = 10; s.render.resolution_percentage = 60
    for v in a or list(VISTAS):
        p, t, fl, *tam = VISTAS[v]; c = bpy.data.cameras.new(v); o = bpy.data.objects.new(v, c); s.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(t)-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.clip_end = 500
        if tam: c.type = 'ORTHO'; c.ortho_scale = fl
        else: c.lens = fl
        s.render.resolution_x, s.render.resolution_y = tam[0] if tam else (1500, 900); s.camera = o; s.render.filepath = f'{AQUI}/salida/{tag}_{v}.jpg'; bpy.ops.render.render(write_still=True)
if __name__ == '__main__': main()
