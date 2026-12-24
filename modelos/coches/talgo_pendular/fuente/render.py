"""Renders de comprobacion, hechos con los GLB ya exportados. Uso: python render.py [LODn] [rapido] [abiertas] vista vista...
El tren sale formado: el extremo E delante, con el testero en y = 0, y los demas coches detras. 'loco' pone una 354 en cabeza."""
import os, sys, math, importlib.util, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = AQUI+'/../../../../'
sp = importlib.util.spec_from_file_location('r252', RAIZ+'modelos/locomotoras/renfe_252/fuente/render.py'); r = importlib.util.module_from_spec(sp); sp.loader.exec_module(r)
LE, LI, TP = 12.14, 13.14, .35; L_ = {'E': LE, 'G': LE, 'T': LI, 'P': LI, 'C': LI}; DX = 2.80; E1 = lambda t: (DX+LE)/2 if L_[t] == LE else LI/2
VISTAS = {  # nombre: (camara, punto, focal u ortografica, resolucion, tren)
 'tres_cuartos': ((-7.4, -9.2, 2.3), (-.6, 1.6, 1.75), 34, (1500, 900), 'ETC'), 'lateral_E': ((-60, 6.1, 2.0), (0, 6.1, 2.0), 13.2, (1900, 560), 'E'), 'lateral_T': ((-60, 6.57, 2.0), (0, 6.57, 2.0), 13.6, (1900, 560), 'T'), 'lateral_P': ((-60, 6.57, 2.0), (0, 6.57, 2.0), 13.6, (1900, 560), 'P'),
 'lateral_C': ((-60, 6.57, 2.0), (0, 6.57, 2.0), 13.6, (1900, 560), 'C'), 'lateral_C2': ((60, 6.57, 2.0), (0, 6.57, 2.0), 13.6, (1900, 560), 'C'), 'lateral_G': ((-60, 6.1, 2.0), (0, 6.1, 2.0), 13.2, (1900, 560), 'G'), 'frente': ((0, -50, 1.8), (0, 0, 1.8), 4.6, (1100, 1000), 'E'), 'testero': ((-2.6, -4.6, 2.1), (-.1, 0, 1.75), 35, (1300, 1100), 'E'),
 'generador': ((6.6, -8.6, 3.6), (.5, 1.9, 1.7), 34, (1500, 900), 'GP'), 'articulacion': ((-5.4, 8.8, 1.9), (-1.0, 12.3, 1.5), 34, (1500, 900), 'ET'), 'rodal': ((-3.6, .7, .9), (-1.0, 2.9, .7), 36, (1400, 900), 'E'), 'ventanas': ((-4.4, 17.0, 2.1), (-.4, 19.0, 1.8), 36, (1400, 900), 'ETP'), 'techo': ((-6.5, -6, 8.5), (0, 6, 3.0), 36, (1500, 900), 'GT'),
 'cafeteria': ((4.6, 5.2, 2.2), (-.2, 7.2, 1.7), 32, (1400, 900), 'C'), 'tren': ((-15, -36, 4.6), (0, -4, 1.9), 42, (1900, 800), 'LETTTCPPG')}
def carga(ruta, y, giro=False):
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=ruta); n = [o for o in bpy.data.objects if o not in antes]; e = bpy.data.objects.new('sitio', None); bpy.context.scene.collection.objects.link(e)
    for o in n:
        if o.parent is None: o.parent = e
        if o.name.startswith('Icosphere'): o.hide_render = True
        if o.animation_data: o.animation_data.action = None; [setattr(k, 'mute', True) for k in o.animation_data.nla_tracks]
    e.location.y = y; e.rotation_euler.z = math.pi if giro else 0; return n
def main():
    a = sys.argv[1:]; niv = a.pop(0) if a and a[0].startswith('LOD') else 'LOD0'; rapido = 'rapido' in a; ab = 'abiertas' in a; a = [v for v in a if v not in ('rapido', 'abiertas')] or list(VISTAS); r.DEST = AQUI+'/salida'
    for v in a:
        p, t, fl, res, tren = VISTAS[v]; bpy.ops.wm.read_factory_settings(use_empty=True); y = 0; s = bpy.context.scene; giro = False
        for i, k in enumerate(tren):
            if k == 'L': carga(f'{RAIZ}modelos/locomotoras/renfe_354/Renfe_354_{niv}.glb', -19.92/2-TP); continue
            g = k == 'G' and i > 0; ob = carga(f'{AQUI}/salida/Talgo_Pendular_{k}_{niv}.glb', y+(L_[k]-E1(k) if g else E1(k)), g); y += L_[k]
            for o in ob:
                if ab and o.name.startswith('Puertas'): m = 1 if 'izq' in o.name else -1; o.rotation_mode = 'XYZ'; o.rotation_euler.z = -m*(1 if L_[k] == LI else -1)*math.radians(88)
        r.V = VISTAS; r.shoot('talgo', []); s.cycles.samples = 10 if rapido else 48; c = bpy.data.cameras.new(v); ob = bpy.data.objects.new(v, c); s.collection.objects.link(ob); ob.location = p; ob.rotation_euler = (r.Vector(t)-r.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.clip_end = 500
        if fl < 20: c.type = 'ORTHO'; c.ortho_scale = fl
        else: c.lens = fl
        s.render.resolution_x, s.render.resolution_y = res; s.render.resolution_percentage = 70 if rapido else 100; s.camera = ob; s.render.filepath = f'{r.DEST}/{"" if niv == "LOD0" else niv+"_"}{v}.jpg'; bpy.ops.render.render(write_still=True)
if __name__ == '__main__': main()
