"""Lee el LOD0 de un tren y saca de el lo que necesita la cabina: la piel de la caja, los cristales y lo que se ve por las ventanas."""
import bpy, bmesh, math, os, numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

class Ventana:
    """un cristal: contorno cerrado, normal hacia fuera y triangulos"""
    def __init__(s, lazo, n, vs, tris):
        s.lazo, s.n, s.vs, s.tris = lazo, n, vs, tris; A = np.array(lazo); s.lo, s.hi = V(A.min(0)), V(A.max(0)); s.c = (s.lo+s.hi)/2

def _grupos(bm):
    libres = set(bm.faces)
    while libres:
        pila, g = [libres.pop()], []
        while pila:
            f = pila.pop(); g.append(f)
            for e in f.edges:
                for h in e.link_faces:
                    if h in libres and h.normal.dot(f.normal) > .5: libres.remove(h); pila.append(h)
        yield g
def _lazo(g):
    G = set(g); sig = {}
    for f in g:
        for l in f.loops:
            if not any(h in G for h in l.edge.link_faces if h is not f): sig[l.vert] = l.link_loop_next.vert
    mejor = []
    while sig:
        a, b = sig.popitem(); L = [a]
        while b is not a and b in sig: L.append(b); b = sig.pop(b)
        if len(L) > len(mejor): mejor = L
    return [v.co.copy() for v in mejor]

def _repasa(L, n, area, vs, tris):
    """si el borde se estrangula en un vertice, el lazo se corta y solo cuenta un trozo del cristal: entonces se rehace con la union de sus triangulos"""
    from shapely.geometry import Polygon; from shapely.ops import unary_union
    e = n.orthogonal().normalized(); g = n.cross(e); c = sum(vs, V())/len(vs); q = lambda p: ((p-c).dot(e), (p-c).dot(g))
    if abs(Polygon([q(p) for p in L]).area-area) < .12*area: return L
    u = unary_union([Polygon([q(vs[i]) for i in t]).buffer(.002, join_style='mitre') for t in tris]).buffer(-.002, join_style='mitre').simplify(.001); u = max(getattr(u, 'geoms', [u]), key=lambda k: k.area); return [c+e*x+g*y for x, y in u.exterior.coords[:-1]]

class Exterior:
    def __init__(s, ruta):
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=ruta); bpy.context.view_layer.update()
        piel_v, piel_f, bm = [], [], bmesh.new(); s.tv, s.tuv, s.tn, s.tim, s.img = [], [], [], [], {}
        for o in list(bpy.data.objects):
            if o.type != 'MESH' or o.name.startswith('Ico'): continue
            me, mw = o.data, o.matrix_world; me.calc_loop_triangles(); co = [mw @ v.co for v in me.vertices]; nombre = o.name.split('.')[0]
            if nombre == 'Caja' or nombre.startswith('Puerta'): b = len(piel_v); piel_v += co; piel_f += [[b+i for i in t.vertices] for t in me.loop_triangles]
            if nombre == 'Cristales':
                b = len(piel_v); piel_v += co; piel_f += [[b+i for i in t.vertices] for t in me.loop_triangles]; m = me.copy(); m.transform(mw); bm.from_mesh(m); continue
            if nombre not in ('Caja', 'Detalles', 'Pantografo_1'): continue
            uv = me.uv_layers[0].data if me.uv_layers else None
            for m in me.materials:
                if m.name not in s.img: s.img[m.name] = next((n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.colorspace_settings.name == 'sRGB'), None)
            r3 = mw.to_3x3()
            for t in me.loop_triangles:
                s.tv.append([co[i] for i in t.vertices]); s.tuv.append([tuple(uv[l].uv) for l in t.loops] if uv else [(0, 0)]*3); s.tn.append([(r3 @ me.corner_normals[l].vector).normalized() for l in t.loops]); s.tim.append(me.materials[t.material_index].name)
        s.piel = BVHTree.FromPolygons(piel_v, piel_f); s.y0 = min(p.y for p in piel_v); s.y1 = max(p.y for p in piel_v)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); s.ventanas = []; cs = []
        for g in _grupos(bm):
            n = sum((f.normal*f.calc_area() for f in g), V()); a = sum(f.calc_area() for f in g)
            if a < .05 or n.length < 1e-6: continue
            n.normalize(); L = _lazo(g)
            if len(L) < 3: continue
            idx = {}; tr = []
            for f in g:
                q = [idx.setdefault(v, len(idx)) for v in f.verts]; tr += [(q[0], q[i], q[i+1]) for i in range(1, len(q)-1)]
            L = _repasa(L, n, a, [v.co for v in idx], tr); w = Ventana(L, n, [v.co.copy() for v in idx], tr); w.area = a
            if any((w.c-c).length < .02 for c in cs): continue                      # el cristal de doble cara cuenta una vez
            cs.append(w.c.copy()); s.ventanas.append(w)
        bm.free(); s.tmp = {}
        for n, i in s.img.items():                                                    # la textura de color se guarda pequena, para lo que se ve fuera
            if i: a = np.empty(i.size[0]*i.size[1]*4, np.float32); i.pixels.foreach_get(a); s.tmp[n] = a.reshape(i.size[1], i.size[0], 4)[::-1, :, :3]

    def visible(s, ojos, ventanas, dentro, n=2500):
        """triangulos de fuera que se ven desde los ojos por las ventanas. dentro(p) dice que esta dentro de la cabina o pegado a ella"""
        k = [i for i, t in enumerate(s.tv) if not dentro((t[0]+t[1]+t[2])/3) and not all(dentro(p) for p in t)]
        if not k: return []
        vs = [p for i in k for p in s.tv[i]]; arbol = BVHTree.FromPolygons(vs, [(3*i, 3*i+1, 3*i+2) for i in range(len(k))]); gn = [(s.tv[i][1]-s.tv[i][0]).cross(s.tv[i][2]-s.tv[i][0]) for i in k]
        for j, i in enumerate(k):
            if gn[j].dot(sum(s.tn[i], V())) < 0: gn[j] = -gn[j]
        azar = np.random.default_rng(2); ve = set()
        for w in ventanas:
            ar = np.array([((w.vs[b]-w.vs[a]).cross(w.vs[c]-w.vs[a])).length for a, b, c in w.tris]); el = azar.choice(len(ar), n, p=ar/ar.sum()); r = azar.random((n, 2)); r[r.sum(1) > 1] = 1-r[r.sum(1) > 1]
            for t, (p, q), o in zip(el, r, azar.integers(0, len(ojos), n)):
                a, b, c = (w.vs[i] for i in w.tris[t]); m = a+(b-a)*float(p)+(c-a)*float(q); d = (m-ojos[o]).normalized(); org = m
                for _ in range(6):
                    h = arbol.ray_cast(org, d, 60)
                    if h[0] is None: break
                    if gn[h[2]].dot(d) < 0: ve.add(h[2]); break
                    org = h[0]+d*1e-3
        clave = lambda p: (round(p.x, 3), round(p.y, 3), round(p.z, 3)); T = [[clave(p) for p in s.tv[i]] for i in k]; cara = [gn[j].dot(ojos[0]-s.tv[i][0]) > 0 for j, i in enumerate(k)]
        for _ in range(3):                                                             # y sus vecinos, para que nada quede cortado a dientes
            pun = {q for j in ve for q in T[j]}; ve |= {j for j in range(len(k)) if cara[j] and sum(q in pun for q in T[j]) >= 2}
        return [k[j] for j in sorted(ve)]
