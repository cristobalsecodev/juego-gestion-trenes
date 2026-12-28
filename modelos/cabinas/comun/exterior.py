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
    for f0 in bm.faces:                                                                # en su orden, no en el del conjunto, que cambia de una vez a otra
        if f0 not in libres: continue
        libres.remove(f0); pila, g = [f0], []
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

def _mezcla(a, b, k):
    """punto a k del camino entre dos vertices (posicion, uv, normal)"""
    return a[0].lerp(b[0], k), tuple(p+(q-p)*k for p, q in zip(a[1], b[1])), a[2].lerp(b[2], k).normalized()
def _cruce(a, b, dentro):
    """donde la arista de a a b cruza la pared: uno de los dos esta dentro y el otro no"""
    lado, k0, k1 = dentro(a[0]), 0., 1.
    for _ in range(12):
        k = (k0+k1)/2
        if dentro(a[0].lerp(b[0], k)) == lado: k0 = k
        else: k1 = k
    return _mezcla(a, b, (k0+k1)/2)
def _fuera(t, dentro, lo, hi, paso):
    """trozos del triangulo t que quedan fuera de la cabina; [t], el mismo, si no la toca"""
    if any(max(v[0][i] for v in t) < lo[i] or min(v[0][i] for v in t) > hi[i] for i in range(3)): return [t]
    largo, i = max(((t[i][0]-t[(i+1) % 3][0]).length, i) for i in range(3))
    if largo > paso:                                                                   # los grandes se parten antes: la pared no es plana
        a, b, c = t[i], t[(i+1) % 3], t[(i+2) % 3]; m = _mezcla(a, b, .5); mitades = (a, m, c), (m, b, c)
        trozos = [_fuera(h, dentro, lo, hi, paso) for h in mitades]
        return [t] if all(len(q) == 1 and q[0] is h for q, h in zip(trozos, mitades)) else trozos[0]+trozos[1]
    d = [dentro(v[0]) for v in t]; n = sum(d)
    if n in (0, 3): return [] if n else [t]
    i = d.index(n == 1); a, b, c = t[i], t[(i+1) % 3], t[(i+2) % 3]; p, q = _cruce(a, b, dentro), _cruce(a, c, dentro)      # a es el que esta solo a su lado de la pared
    return [(p, b, c), (p, c, q)] if n == 1 else [(a, p, q)]

def _sin_dobles(ventanas):
    """el cristal de doble cara cuenta una vez, y vale la de fuera: con la de dentro la pared se ajustaria del reves"""
    centro = sum((w.c for w in ventanas), V())/max(1, len(ventanas)); out = []
    for w in sorted(ventanas, key=lambda w: w.n.dot(w.c-centro) <= 0):
        if all((w.c-o.c).length >= .02 for o in out): out.append(w)
    return out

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
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); todas = []
        for g in _grupos(bm):
            n = sum((f.normal*f.calc_area() for f in g), V()); a = sum(f.calc_area() for f in g)
            if a < .05 or n.length < 1e-6: continue
            n.normalize(); L = _lazo(g)
            if len(L) < 3: continue
            idx = {}; tr = []
            for f in g:
                q = [idx.setdefault(v, len(idx)) for v in f.verts]; tr += [(q[0], q[i], q[i+1]) for i in range(1, len(q)-1)]
            L = _repasa(L, n, a, [v.co for v in idx], tr); w = Ventana(L, n, [v.co.copy() for v in idx], tr); w.area = a
            todas.append(w)
        s.ventanas = _sin_dobles(todas); bm.free(); s.tmp = {}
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

    def recorta(s, elegidos, dentro, lo, hi, paso=.05):
        """posiciones, uv, normales y materiales de los triangulos elegidos, sin lo que se mete en la cabina: el que cruza la pared se parte por ella,
        porque entero asomaria por dentro. Va despues de visible(), que con trozos tan pequenos se dejaria alguno. lo y hi encierran la cabina"""
        tv, tuv, tn, tim = [], [], [], []
        for i in elegidos:
            for q in _fuera(tuple(zip(s.tv[i], s.tuv[i], s.tn[i])), dentro, lo, hi, paso):
                p, u, n = zip(*q); tv.append(p); tuv.append(u); tn.append(n); tim.append(s.tim[i])
        return tv, tuv, tn, tim
