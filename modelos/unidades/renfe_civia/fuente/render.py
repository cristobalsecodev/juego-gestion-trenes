"""Renders de comprobacion. Uso: python render.py [LODn] [rapido] [abiertas] vista vista...
La 465 sale formada: A1 en y = 0, A4 en 17,55, A3 en 35,30, A5 en 53,05 y A2, girado, en 70,60. 'abiertas' abre las puertas del lado derecho (-X).
La vista 'curva' se pide sola: coloca el tren en una curva de 150 m de radio, como tendra que hacerlo el juego."""
import os, sys, math, importlib.util, bpy
AQUI = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location('r252', os.path.join(AQUI, '../../../locomotoras/renfe_252/fuente/render.py')); r = importlib.util.module_from_spec(sp); sp.loader.exec_module(r)
VISTAS = {'tres_cuartos': ((-9.0, -26.5, 2.6), (-.1, -5.6, 2.0), 46), 'extremo': ((-60, -2.525, 2.3), (0, -2.525, 2.3), 0), 'intermedio': ((-60, 17.55, 2.3), (0, 17.55, 2.3), 0), 'bajo': ((-60, 35.3, 2.6), (0, 35.3, 2.6), 0), 'unidad': ((-120, 35.3, 9), (0, 35.3, 2.6), 0),
          'techo': ((-10, -22, 11.5), (0, -5.0, 3.0), 38), 'bogie': ((-6.6, 5.2, 1.3), (0, 8.7, .95), 42), 'morro': ((-5.0, -19.6, 2.3), (-.1, -12.6, 2.05), 46), 'perfil': ((-12, -12.3, 2.1), (0, -12.3, 2.1), 0), 'puertas': ((-7.5, 27.0, 2.2), (-1.0, 31.4, 1.9), 34), 'union': ((-8.5, 2.5, 2.6), (0, 8.9, 2.1), 40), 'frente': ((0, -60, 2.2), (0, 0, 2.2), 0),
          'cola': ((-8.5, 97.0, 2.4), (-.1, 77.5, 2.0), 46), 'pantografos': ((-9.5, 21.5, 9.0), (0, 32.5, 3.9), 36), 'cenital': ((0, -4, 60), (0, -4, 0), 0), 'curva': ((66, 12, 26), (5, 31, 0), 27)}
ANCHOS = {'extremo': 23.5, 'intermedio': 18.6, 'bajo': 18.6, 'unidad': 101, 'cenital': 20}
def curva(q, R=150.):
    """los pivotes van sobre la via; cada coche une los suyos y cada bogie sigue la tangente"""
    a = [0.]
    for t in 'A1 A4 A3 A5 A2'.split(): a.append(a[-1]+2*math.asin((17.35 if t in ('A1', 'A2') else 17.75)/2/R))
    P = [(R-R*math.cos(w), R*math.sin(w)-8.675) for w in a]                # gira hacia +X
    for i, t in enumerate('A1 A4 A3 A5 A2'.split()):
        o = bpy.data.objects[f'Renfe_Civia_{t}{q}']; (x0, y0), (x1, y1) = P[i], P[i+1]; g = -math.atan2(x1-x0, y1-y0); o.location.x, o.location.y = (x0+x1)/2, (y0+y1)/2; o.rotation_euler.z = g+(math.pi if t == 'A2' else 0)
        for b in o.children:
            if '.Bogie_' in b.name or b.name.startswith('Bogie_'): b.rotation_euler.z = -a[i+1 if ('Bogie_2' in b.name or t == 'A2') else i]-g
def main():
    a = sys.argv[1:]; niv = a.pop(0) if a and a[0].startswith('LOD') else 'LOD0'; rapido = 'rapido' in a; ab = 'abiertas' in a; a = [v for v in a if v not in ('rapido', 'abiertas')] or [v for v in VISTAS if v != 'curva']
    bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_Civia.blend', use_scripts=False, load_ui=False); r.DEST = AQUI+'/salida'
    for c in bpy.data.collections: v = not c.name.endswith(niv); c.hide_render = v; bpy.context.view_layer.layer_collection.children[c.name].hide_viewport = v
    if ab:
        for o in bpy.data.objects:                                      # el A2 va girado: su lado izquierdo da a -X
            for k in (1, 2):
                l = 'izq' if o.name.startswith('A2') else 'der'
                if f'Puertas_{l}_{k}' in o.name: o.location = (.065*(1 if l == 'izq' else -1), .72*(-1 if k == 1 else 1), 0)
    if 'curva' in a: curva('' if niv == 'LOD0' else '_'+niv)
    r.V = VISTAS; tag = 'civia' if niv == 'LOD0' else 'civia_'+niv; r.shoot(tag, [])
    s = bpy.context.scene; s.cycles.samples = 8 if rapido else 32
    for v in a:                                                         # las vistas ortograficas largas necesitan su propio encuadre
        p, t, fl = VISTAS[v]; c = bpy.data.cameras.new(v); ob = bpy.data.objects.new(v, c); s.collection.objects.link(ob); ob.location = p; ob.rotation_euler = (r.Vector(t)-r.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.clip_end = 500
        if v == 'cenital': ob.rotation_euler = (0, 0, -1.5707963)
        s.render.resolution_x, s.render.resolution_y = (1500, 520) if v == 'curva' else (1500, 900) if fl else (900, 900) if v in ('frente', 'perfil') else (1900, 230) if v == 'unidad' else (1900, 480)
        if fl: c.lens = fl
        else: c.type = 'ORTHO'; c.ortho_scale = ANCHOS.get(v, 4.9)
        s.render.resolution_percentage = 70 if rapido else 100; s.camera = ob; s.render.filepath = f'{r.DEST}/{tag}_{v}.jpg'; bpy.ops.render.render(write_still=True)
if __name__ == '__main__': main()
