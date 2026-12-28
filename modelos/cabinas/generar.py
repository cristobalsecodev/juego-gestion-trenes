"""Cabinas por dentro, para la vista del maquinista.
Uso: python generar.py [Renfe_269 ...]      (con bpy, numpy, scipy, Pillow y shapely). Sin nombres, todas.
Metros, Z arriba, delante hacia -Y, Z = 0 en la cabeza del carril y el mismo origen que el tren: la cabina se cuelga de su raiz sin mover nada."""
import bpy, os, sys, math, time
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(os.path.join(AQUI, '../..')); sys.path[:0] = [AQUI, os.path.join(AQUI, 'comun')]
import numpy as np
from mathutils import Vector as V, Matrix
from PIL import Image
import instrumentos, piezas
from piezas import Pieza, Taller, vacio, exporta, tt4, Z
from exterior import Exterior
from cascara import Cascara
from puestos import Puesto, FAMILIAS
from fichas import CABINAS

def elige(ext, f):
    """cristales que son de la cabina: ni faros ni ventanas de mas atras"""
    out = []
    for w in ext.ventanas:
        faro = w.n.y < -.35 and (w.hi.x-w.lo.x < .75 and w.area < .20 or w.lo.z < f.get('suelo', 0)+.2) and 'planta' not in f or w.hi.z < f.get('ventanas_desde', 1.95)
        if faro or w.c.y > f.get('fondo', 99)+.12 or w.hi.y > f.get('fondo', 99)+.12: continue
        out.append(w)
    if 'planta' in f: return out
    g = max((w for w in out if w.n.y < -.35), key=lambda w: w.area)                       # el parabrisas grande manda: lo que queda del todo por encima o por debajo son faros
    return [w for w in out if w.n.y >= -.35 or g.lo.z-.05 < w.c.z < g.hi.z]
def suelo_y_fondo(ext, f):
    """lo que la ficha no dice sale del modelo: la altura del piso y de donde a donde va la cabina"""
    fr = [w for w in ext.ventanas if w.n.y < -.35 and w.lo.z > 1.95 and (w.area > .2 or 'planta' in f) and w.c.y < ext.y0+6.5 or 'planta' in f and w.n.y < -.35 and w.hi.z > f.get('ventanas_desde', 0)]; sill = min(w.lo.z for w in fr); alto = max(w.hi.z for w in fr); ym = max(w.hi.y for w in fr)
    zs = f.get('suelo'); zs = zs if zs is not None else (sill-1.45 if f['familia'] == 'vapor' else sill-.86)
    ze = f.get('ojo_z') or min(max(zs+1.28, sill+.22), alto-.17); ye = f.get('ojo_y')
    if ye is None:                                                                  # un metro por detras del parabrisas, a la altura de los ojos
        g = [p.y for w in fr if w.lo.x-.15 < f['x'] < w.hi.x+.15 for p in _corte(w, ze)]; ye = (max(g) if g else ym)+f.get('dist', .98)
    return zs, ze, ye, sill, alto
def _corte(w, z):
    L = w.lazo; out = []
    for a, b in zip(L, L[1:]+L[:1]):
        if (a.z-z)*(b.z-z) < 0: out.append(a.lerp(b, (z-a.z)/(b.z-a.z)))
    return out or [w.c]

def genera(nombre):
    t0 = time.time(); f = dict(CABINAS[nombre]); ruta = f'{RAIZ}/{f["de"]}'; ext = Exterior(ruta+'_LOD0.glb'); zs, ze, ye, sill, alto = suelo_y_fondo(ext, f); f['ojo_y'], f['ojo_z'] = ye, ze; f.setdefault('fondo', ye+.95)
    if f['familia'] == 'vapor' and 'suelo' not in f: zs = ze-1.62
    ven = elige(ext, f); f['zc'] = min(sill+.015, ze-.24); f['zd'] = max(f['zc']-.27, zs+.50); f['zd'] = min(f['zd'], f['zc']-.17); zt = max(max(w.hi.z for w in ven)+.07, ze+.30); vap = f['familia'] == 'vapor'; f.setdefault('comba', .30 if vap else .06)
    cas = Cascara(ext, ven, zs, zt, f['fondo'], f.get('planta'), f.get('estrecha')); f['x'] = max(-cas.xw+.42, min(cas.xw-.42, f['x'])) if not vap and f['familia'] != 'caseta' else f['x']
    from mathutils.bvhtree import BVHTree; fr = [w for w in ven if w.n.y < -.35]; lunas = BVHTree.FromPolygons([w.vs[i] for w in fr for t in w.tris for i in t], [(3*i, 3*i+1, 3*i+2) for i in range(sum(len(w.tris) for w in fr))])     # los limpiaparabrisas del tren sobran: la cabina trae los suyos
    ojo, ayu = V((f['x'], ye, ze)), V((f.get('ayudante', -f['x'] if abs(f['x']) > .5 else f['x']+.7), ye+.05, ze)); fuera = ext.visible([ojo+V((a, b, c)) for a in (-.22, 0, .22) for b in (-.12, .12) for c in (-.12, .08)]+[ayu, ayu+V((.1, .1, .05))], ven, (lambda q: cas.dentro(q, .03)) if vap else lambda q: cas.dentro(q) or lunas.find_nearest(q, .17)[0] is not None)
    tv, tuv, tn, tim = ext.recorta(fuera, lambda q: cas.dentro(q, .03), *cas.limites(.03)); tmp = ext.tmp      # 3 cm por detras de la pared: ahi el corte lo tapan las jambas
    # ---- escena nueva
    bpy.ops.wm.read_factory_settings(use_empty=True); T = Taller({**f['colores']}, instrumentos.lamina(f)); raiz = bpy.data.objects.new(nombre+'_Cabina', None); bpy.context.scene.collection.objects.link(raiz)
    P = Pieza(); abierta = vap and not f.get('cerrada'); belt = min(sill-.10, zs+.95)
    for t in cas.paredes(belt, abierta):
        c = (t[0]+t[1]+t[2])/3; P.cara(t, 'zocalo' if c.z < belt else 'pared', V((0, cas.cy, c.z))-c)
    for w, L in zip(ven, cas.adentro):                                                       # jambas
        F = [p+w.n*.035 for p in L]; m = len(L)
        for i in range(m): k = (i+1) % m; P.cara([L[i], L[k], F[k], F[i]], 'pared', w.c-w.n*.04-(L[i]+L[k])/2)
    abajo, arriba = cas.borde; xw = max(abs(p.x) for p in arriba); y0, y1 = min(p.y for p in arriba), max(p.y for p in arriba); from shapely.geometry import Polygon; piso, cielo = (Polygon([(p.x, p.y) for p in b]).buffer(0) for b in (abajo, arriba))
    if abierta: piso = piso.convex_hull; cielo = cielo.convex_hull
    P.losa(piso.buffer(.01), zs-.02, zs, 'suelo', bajo=False); hz = lambda x: zt+f['comba']*max(0, 1-(x/xw)**2); xs = [xw*k/14 for k in range(-14, 15)]
    from shapely.geometry import box as rect
    for a, b in zip(xs, xs[1:]):                                                              # techo bombeado, por tiras
        g = cielo.intersection(rect(a, -99, b, 99))
        for h in getattr(g, 'geoms', [g]):
            if h.geom_type == 'Polygon' and h.area > 1e-5: P.cara([(x, y, hz(x)) for x, y in h.exterior.coords[:-1]], 'techo', -Z)
    q = list(cielo.exterior.coords[:-1])
    for a, b in zip(q, q[1:]+q[:1]):                                                          # timpanos entre pared y techo
        n = max(1, math.ceil(abs(a[0]-b[0])/.1)); c = [(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]
        if abierta and abs(a[1]-y1) < .01 and abs(b[1]-y1) < .01: continue
        for d, e in zip(c, c[1:]): P.cara([(*d, zt-.002), (*e, zt-.002), (*e, hz(e[0])+.001), (*d, hz(d[0])+.001)], 'techo', (-(d[0]+e[0])/2, cas.cy-(d[1]+e[1])/2, 0))
    T.objeto(P, 'Cabina', raiz, liso=True)
    s = Puesto(cas, T, raiz, f); s.marcos(); s.techo(); FAMILIAS[f['familia']](s)
    if not vap and f['familia'] != 'caseta' and 'planta' not in f: s.fondo(); s.puertas_lado()
    T.objeto(s.P, 'Puesto', raiz)
    if s.L.f: T.objeto(s.L, 'Pantallas', raiz)
    tt4.oclusion([o for o in raiz.children_recursive if o.type == 'MESH'], None)
    s.cristales(limpia=not vap)
    if tv:                                                                                    # el morro, la caldera o el capo que se ven por las ventanas
        ma = [m for m in dict.fromkeys(tim) if tmp.get(m) is not None]
        me = bpy.data.meshes.new('Exterior'); me.from_pydata([tuple(p) for t in tv for p in t], [], [(3*i, 3*i+1, 3*i+2) for i in range(len(tv))]); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', [c for t in tuv for p in t for c in p]); im = None
        if ma: a = (np.clip(tmp[ma[0]], 0, 1)*255).astype(np.uint8); pil = Image.fromarray(a); pil.thumbnail((1024, 1024), Image.LANCZOS); im = piezas._img('T_Cab_exterior', pil)
        me.materials.append(T.material('$fuera', im)); at = me.color_attributes.new('AO', 'BYTE_COLOR', 'CORNER'); at.data.foreach_set('color', [1.]*(4*len(me.loops))); me.color_attributes.active_color = at; me.normals_split_custom_set([tuple(n) for t in tn for n in t]); o = bpy.data.objects.new('Exterior', me); bpy.context.scene.collection.objects.link(o); o.parent = raiz
    mira = Matrix.Rotation(0, 4, 'Z'); vacio('Ojo_Maquinista', raiz, Matrix.Translation(ojo)); vacio('Ojo_Ayudante', raiz, Matrix.Translation(ayu))
    exporta(ruta+'_Cabina.glb'); n = sum(len(o.data.loop_triangles) for o in raiz.children_recursive if o.type == 'MESH' and not o.data.calc_loop_triangles())
    print(f'{nombre}: {n} triangulos, {os.path.getsize(ruta+"_Cabina.glb")/1e6:.1f} MB, suelo {zs:.2f}, ojo ({ojo.x:.2f}, {ojo.y:.2f}, {ojo.z:.2f}), mesa {f["zd"]:.2f}/{f["zc"]:.2f}, fuera {len(tv)}, {time.time()-t0:.0f} s', flush=True)
if __name__ == '__main__':
    for n in sys.argv[1:] or CABINAS: genera(n)
