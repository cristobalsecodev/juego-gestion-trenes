"""Lo que hace cada familia de coches con sus datos: pintar las texturas, generar los tres niveles, comprobarlos y sacar renders.
Uso, desde el modelo.py de una familia: python modelo.py [texturas] [modelo] [verificar] [render] [coche...] [vista...] [rapido]     Sin ninguna de las cuatro ordenes, hace las tres primeras."""
import os, sys, bpy, numpy as np
import coche as k; from coche import V, pl, co
VISTAS = {  # nombre: (camara, punto, focal o ancho ortografico, resolucion, puertas abiertas)
 'tres_cuartos': ((8.6, -20.4, 2.9), (.2, -8.4, 2.0), 38, (1500, 900), 0), 'lateral': ((60, 0, 2.2), (0, 0, 2.2), 27.4, (1900, 440), 0), 'lateral_izq': ((-60, 0, 2.2), (0, 0, 2.2), 27.4, (1900, 440), 0), 'bogie': ((5.4, -10.4, 1.2), (1.0, -9.0, .75), 40, (1400, 900), 0), 'extremo': ((3.6, -17.0, 2.4), (.1, -12.6, 1.95), 36, (1400, 1000), 0), 'puerta': ((5.2, -14.4, 2.3), (.6, -11.4, 1.85), 34, (1400, 1000), 1),
 'techo': ((6.5, -17.1, 8.0), (0, -7.8, 3.0), 38, (1500, 900), 0), 'interior': ((4.4, -3.3, 2.75), (.0, -2.3, 2.3), 34, (1400, 900), 0), 'interior_izq': ((-4.4, 3.2, 2.85), (0, 2.4, 2.3), 34, (1400, 900), 0), 'mirador': ((9.2, -9.6, 5.6), (.2, -.6, 3.1), 34, (1500, 900), 0), 'bajos': ((6.4, -1.0, 1.0), (1.2, 0, .9), 36, (1500, 800), 0)}
def verificar(c, ficha, sal, alto):
    """medidas de la ficha, piezas, recorrido de las puertas, ventanas que dejan ver el interior y techo sin nada que asome"""
    gira = c.puerta['tipo'] == 'gira'; an = 2*max(c.W+.022, c.W+c.marco['o'], c.x(c.PU[0]-.10, 1.9)+.061 if gira else 0)          # con las manillas, los marcos y los asideros
    pl.verificar(c.nombre, '../coches/'+ficha, sal, (70000, 22000, 6000), (an, an, 2*c.W+.012), alto, lambda lv: ('Caja', 'Detalles', *(('Cristales', *k.HOJAS) if lv < 2 else ())), apoyo=None, extra={'Puertas_izq_abrir', 'Puertas_der_abrir'})
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{sal}/{c.nombre}_LOD0.glb'); bpy.context.view_layer.update(); O = bpy.data.objects; sc = bpy.context.scene
    for n, (s, e) in k.HOJAS.items():
        q = lambda: np.array([O[n].matrix_world @ v.co for v in O[n].data.vertices]); a = q(); l0 = O[n].location.copy(); pl.posar(O[n], n[:-2]+'_abrir', 46 if gira else 61); b = q()
        if gira: assert (b[:, 0]*s).max() < c.W+.03 and (b[:, 0]*s).min() < c.W-.6 and np.abs(b[:, 1]).max() < c.PU[1], f'la puerta {n} gira hacia dentro'
        else: assert abs((b-a)[:, 1].mean()+e*k.CORRE) < .01 and abs((b-a)[:, 0].mean()-s*k.FUERA) < .005, 'recorrido de las puertas'
        bpy.context.view_layer.update(); h = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), V((s*5, e*(c.PC+.08), 2.0)), V((-s, 0, 0)))[1]; assert h.x*s < 1.2, f'la puerta abierta deja paso: {h}'; O[n].animation_data.action = None; O[n].location = l0; O[n].rotation_euler = (0, 0, 0); O[n].rotation_mode = 'QUATERNION'; O[n].rotation_quaternion = (1, 0, 0, 0)
    O['Cristales'].hide_viewport = True; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for o in ('Caja', 'Detalles'): y = np.array([v.co for v in O[o].data.vertices])[:, 1]; assert abs(y.max()-c.topes/2) < .012, 'burletes y topes, en el mismo plano'
    for s in (1, -1):
        for y, a, z0, z1, t in c.ventanas(s): p = sc.ray_cast(dg, V((s*5, y+a*.3, (z0+z1)/2-.05)), V((-s, 0, 0)))[1]; assert (p.x*s > c.x(y, (z0+z1)/2)-.06) == (t == 'w'), f'ventana {y:.2f}: {p.x:.2f}'
    for x in [t for t in np.arange(-1.2, 1.21, .1) if abs(t) < c.WA-c.estrecha[0]-c.CH-.01]:                                        # el cielo raso no asoma por el techo
        for y in np.arange(-c.YC+.15, c.YC-.14, .3):
            if c.techo_abierto and c.techo_abierto[0]-.3 < y < c.techo_abierto[1]+.3: continue
            p = sc.ray_cast(dg, V((x, y, 6)), V((0, 0, -1)))[1]; assert p.z > c.zt(x, y)-.05, f'techo en {x:.2f}, {y:.2f}: {p.z:.2f} y no {c.zt(x, y):.2f}'
def carga(ruta, y=0, x=0, gira=False):
    n = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=ruta); n = [o for o in bpy.data.objects if o not in n]; e = bpy.data.objects.new('sitio', None); bpy.context.scene.collection.objects.link(e); e.location = (x, y, 0); e.rotation_euler = (0, 0, np.pi if gira else 0)
    for o in n:
        if o.parent is None: o.parent = e
        if o.name.startswith('Icosphere'): o.hide_render = True
        if o.animation_data: o.animation_data.action = None; [setattr(t, 'mute', True) for t in o.animation_data.nla_tracks]
    return n
def tren(*ids):
    """para las escenas: pone en fila los vehiculos de esas fichas de datos/, el primero hacia -Y, con el extremo delantero en y = -13"""
    import json; R = co.RAIZ+'/..'
    def f():
        y = -13.
        for i in ids:
            d = json.load(open(next(p for p in (f'{R}/datos/{t}/{i}.json' for t in ('locomotoras', 'coches')) if os.path.exists(p)))); L = d['longitud_m']; carga(f"{R}/{d['modelo']}_LOD0.glb", y+L/2); y += L
    return f
def abrir(c, objs):
    for o in objs:
        if o.name.startswith('Puertas'):
            s = 1 if 'izq' in o.name else -1; e = -1 if '_1' in o.name else 1
            if c.puerta['tipo'] == 'gira': o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0, s*e*k.GIRO)
            else: o.location = (s*k.FUERA, -e*k.CORRE, 0)
def foto(nombre, vista, poner, rapido=False, lateral=False, dest='.'):
    """poner(): carga los modelos en una escena vacia"""
    r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py'); r.DEST = dest; p, t, fl, res = vista[:4]; bpy.ops.wm.read_factory_settings(use_empty=True); poner(); r.V = {}; r.shoot('c', []); s = bpy.context.scene; s.cycles.samples = 8 if rapido else 48; cam = bpy.data.cameras.new(nombre); ob = bpy.data.objects.new(nombre, cam); s.collection.objects.link(ob); ob.location = p; ob.rotation_euler = (V(t)-V(p)).to_track_quat('-Z', 'Y').to_euler(); cam.clip_end = 500
    if lateral: cam.type = 'ORTHO'; cam.ortho_scale = fl
    else: cam.lens = fl
    s.render.resolution_x, s.render.resolution_y = res; s.render.resolution_percentage = 60 if rapido else 100; s.camera = ob; s.render.filepath = f'{dest}/{nombre}.jpg'; bpy.ops.render.render(write_still=True)
def main(coches, aqui, fichas, altos=None, escenas=None):
    """fichas: {coche: ficha de datos/coches}; altos: {coche: alto real, con lo que lleva encima}; escenas: {vista: (camara, punto, focal, resolucion, poner)} de varios vehiculos"""
    a = sys.argv[1:]; sal = aqui+'/salida'; que = [t for t in ('texturas', 'modelo', 'verificar', 'render') if t in a] or ['texturas', 'modelo', 'verificar']; cs = [t for t in a if t in coches] or list(coches); rap = 'rapido' in a; niv = next((t for t in a if t.startswith('LOD')), 'LOD0')
    for n in cs:
        c = coches[n]; c.preparar()
        if 'texturas' in que: c.pintar(sal)
        if 'modelo' in que: pl.generar(c.nombre, c.k, sal, c.tex, c.pivotes, c.partes(), None, pistas=k.pistas, giros=k.bisagras(c)); os.path.exists(f'{sal}/{c.nombre}.blend') and os.remove(f'{sal}/{c.nombre}.blend')
        if 'verificar' in que: verificar(c, fichas[n], sal, (altos or {}).get(n, c.alto)); print(n, 'CORRECTO')
        if 'render' in que:
            for v in [t for t in a if t in VISTAS]: foto(f'{n}_{v}', VISTAS[v], lambda: VISTAS[v][4] and abrir(c, carga(f'{sal}/{c.nombre}_{niv}.glb')) or VISTAS[v][4] or carga(f'{sal}/{c.nombre}_{niv}.glb'), rap, v.startswith('lateral'), sal)
    if 'render' in que:
        for v in [t for t in a if t in (escenas or {})]: foto(v, escenas[v], escenas[v][4], rap, False, sal)
