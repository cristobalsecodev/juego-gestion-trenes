"""Comprobaciones comunes: reabre los GLB del escenario y los compara con su ficha y con el contrato."""
import bpy, glob, json, math, os, sys, numpy as np; from mathutils import Matrix, Vector as V; from mathutils.bvhtree import BVHTree
from kit import DATOS, ESC, GIRO, HILO; from trazado import Linea
# triangulos maximos por tamano de objeto (contrato)
TOPES = {'via': (7000, 700, 120), 'aparato': (52000, 7000, 900), 'menor': (6000, 2000, 700), 'mediano': (30000, 9000, 2500), 'grande': (70000, 22000, 6000)}
fallos = []
def pide(c, *t):
    if not c: fallos.append(' '.join(map(str, t))); print('  FALLO:', *t)
def ficha(n): return json.load(open(f'{DATOS}/{n.lower()}.json'))
class Abierto:
    """un GLB abierto. Coordenadas como en kit.py: x derecha, y avance, z altura"""
    def __init__(s, grupo, n, lv=0):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.ruta = f'{ESC}/{grupo}/{n}_LOD{lv}.glb'; bpy.ops.import_scene.gltf(filepath=s.ruta); bpy.context.view_layer.update(); q = f'_LOD{lv}' if lv else ''; s.o = {o.name[:-len(q)] if q and o.name.endswith(q) else o.name: o for o in bpy.data.objects if not o.name.startswith('Ico')}; s.n = n; s.lv = lv
        s.mallas = {k: o for k, o in s.o.items() if o.type == 'MESH'}; s.tri = 0; s.malos = 0
        for o in s.mallas.values(): o.data.calc_loop_triangles(); s.tri += len(o.data.loop_triangles); s.malos += sum(t.area < 1e-9 for t in o.data.loop_triangles)
        s.pistas = {t.name.split('.')[0] for o in s.o.values() if o.animation_data for t in o.animation_data.nla_tracks}
    def pts(s, *n):
        r = [np.array([GIRO @ (o.matrix_world @ v.co) for v in o.data.vertices]) for k, o in s.mallas.items() if not n or k in n]; return np.vstack(r)
    def pos(s, n): return GIRO @ s.o[n].matrix_world.translation
    def rumbo(s, n): d = (GIRO @ s.o[n].matrix_world).to_3x3() @ V((0, -1, 0)); return math.degrees(math.atan2(d.x, d.y))       # hacia donde mira un nodo, en grados a la derecha
    def posar(s, pista, t):
        """coloca las piezas en el segundo t de una animacion"""
        for o in s.o.values():
            d = o.animation_data; k = next((k for k in d.nla_tracks if k.name.startswith(pista)), None) if d else None
            if k: d.action = k.strips[0].action; d.action_slot = k.strips[0].action_slot
        bpy.context.scene.frame_set(round(min((o.animation_data.action.frame_range[0] for o in s.o.values() if o.animation_data and o.animation_data.action), default=0)+t*bpy.context.scene.render.fps)); bpy.context.view_layer.update()
    def arbol(s, *sin):
        vs, fs = [], []
        for k, o in s.mallas.items():
            if k in sin: continue
            b = len(vs); vs += [GIRO @ (o.matrix_world @ v.co) for v in o.data.vertices]; fs += [[b+i for i in p.vertices] for p in o.data.polygons]
        return BVHTree.FromPolygons(vs, fs)
def normal(grupo, n, tope, piezas=(), solo0=()):
    """lo que se le pide a cualquier modelo: triangulos, piezas, texturas compartidas, animaciones y conexiones"""
    f = ficha(n); T = []; caja = None
    for lv in (0, 1, 2):
        a = Abierto(grupo, n, lv); T.append(a.tri); pide(a.tri <= TOPES[tope][lv], n, 'LOD', lv, a.tri, 'triangulos, tope', TOPES[tope][lv]); pide(a.malos <= a.tri*.002, n, lv, a.malos, 'triangulos sin area'); r = a.o.get(n); pide(r is not None and r.parent is None, n, lv, 'falta la raiz'); pide(sum(o.parent is None for o in a.o.values()) == 1, n, 'mas de una raiz')
        p = a.pts(); lo, hi = p.min(0), p.max(0)
        if lv == 0: caja = (lo, hi)
        else: tol = (0, .3, .75)[lv]; pide(np.abs(lo-caja[0]).max() < tol and np.abs(hi-caja[1]).max() < tol, n, 'LOD', lv, 'no mide como LOD0:', lo.round(2), hi.round(2), caja[0].round(2), caja[1].round(2))
        for k in (*piezas, *f.get('luces', ())): pide(k in a.o or (lv and k in solo0), n, lv, 'falta la pieza', k)
        pide(a.pistas == (set(f.get('animaciones', {})) if lv == 0 else set()), n, lv, 'animaciones', a.pistas); pide(all('/texturas/' in bpy.path.abspath(i.filepath).replace(os.sep, '/') and i.size[0] >= 512 for i in bpy.data.images if i.name != 'Render Result'), n, 'texturas sin enlazar', [i.filepath for i in bpy.data.images])
        for c in f.get('conexiones', ()):
            k = 'Via_'+c['id']; x, y, z = c['posicion_m']; pide(k in a.o and (a.pos(k)-V((x, z, y))).length < .002 and abs((a.rumbo(k)-c['giro_grados']+180) % 360-180) < .01, n, lv, 'conexion', k)
        for l in f.get('lineas', ()):                                   # recorrer los tramos desde una conexion tiene que llevar a la otra
            c = {q['id']: q for q in f['conexiones']}; A, B = c[l['de']], c[l['a']]; L = Linea([('recta', t['largo_m']) if t['tipo'] == 'recta' else ('curva', t['radio_m'], t['giro_grados']) for t in l['tramos']], A['posicion_m'][0], A['posicion_m'][2], math.radians(A['giro_grados']+180)); x, y, r = L.en(L.L); pide(math.dist((x, y), B['posicion_m'][::2]) < .002 and abs((math.degrees(r)-B['giro_grados']+180) % 360-180) < .01, n, 'la linea', l['id'], 'no llega a', l['a'])
    print(f'{n}: {T} triangulos, {(caja[1]-caja[0]).round(2)} m, z de {caja[0][2]:.2f} a {caja[1][2]:.2f}, {[round(os.path.getsize(f"{ESC}/{grupo}/{n}_LOD{k}.glb")/1e3) for k in (0, 1, 2)]} kB', flush=True); return caja
def galibo(p, n, bajo=1.75, alto=2.15, techo=HILO, eje=0., margen=0.):
    """ningun punto a menos de 'bajo' del eje hasta 1,20 m, ni de 'alto' mas arriba. La via corre por y"""
    d = np.abs(p[:, 0]-eje); z = p[:, 2]; m = ((d < bajo-margen-.001) & (z > .01) & (z < 1.21)) | ((d < alto-margen-.001) & (z >= 1.21) & (z < techo)); pide(not m.any(), n, 'invade el galibo de la via en', p[m][:3].round(2).tolist(), int(m.sum()))
def fin():
    print('CORRECTO' if not fallos else f'{len(fallos)} FALLOS'); sys.exit(bool(fallos))
def repartir(tareas):
    """ejecuta cada tarea (nombre: funcion) y termina. Con nombres en la linea de ordenes, solo esas; sin ellos, todas en procesos paralelos"""
    a = sys.argv[1:]
    if a: [tareas[k]() for k in a]; fin()
    import subprocess; ns = list(tareas); k = min(4, len(ns), os.cpu_count() or 1); ps = [subprocess.Popen([sys.executable, sys.argv[0], *ns[i::k]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for i in range(k)]; mal = 0
    for p in ps: s = p.communicate()[0]; mal |= p.returncode; print('\n'.join(l for l in s.splitlines() if not any(q in l for q in ('INFO', 'color_management', 'WARNING', 'ERROR Draco', 'ERROR Mesh', 'CORRECTO')) and l.strip()))
    print('CORRECTO' if not mal else 'HAY FALLOS'); sys.exit(bool(mal))
