"""Contenedores ISO de 20 y 40 pies, cargas sueltas para las portacontenedores: geometria en tres niveles de detalle.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, puertas hacia +Y, Z = 0 en el apoyo de las cantoneras."""
import bpy, os, sys, time, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as co; from mathutils import Vector as V
tex = co.cargar('texturas_cont', AQUI+'/texturas.py'); AN, AL, PASO = tex.AN, tex.AL, tex.PASO; P3 = co.P3
W = AN/2; C = (.162, .178, .118)                          # cantonera ISO: ancho, largo y alto
HO = .036                                                # hondura de las ondas de la chapa
def cont(P, L):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; Y = L/2; z0, z1 = .16, AL-.10; UV = {}; hoja = tex.Hoja(L)
    def q(pts, out, f):
        """cara suelta con sus coordenadas de textura"""
        vs = [V(p) for p in pts]; n = (vs[1]-vs[0]).cross(vs[2]-vs[0]); vs = vs if n.dot(V(out)) > 0 else vs[::-1]; P.uvq[len(P.f)] = [f(v) for v in vs]; P.ab.add(P.npr); P.add(vs, [tuple(range(len(vs)))], '@x')
    def lisas(i0):                                       # el resto de la pintura, sin rotulos
        for i in range(i0, len(P.f)):
            if i in P.uvq or P.c[i][0] != '@': continue
            p = [P.v[j] for j in P.f[i]]; n = (V(p[1])-V(p[0])).cross(V(p[2])-V(p[1])); a = max(range(3), key=lambda k: abs(n[k])); r = sorted([k for k in range(3) if k != a], key=lambda k: -(max(v[k] for v in p)-min(v[k] for v in p))); m = min(v[r[1]] for v in p); P.uvq[i] = [hoja.liso(v[r[0]]+Y+i*.37, v[r[1]]-m) for v in p]
    lado = lambda s: (lambda v: hoja.uv('lado', s*v[1]+Y, v[2])); fr = lambda v: hoja.uv('frente', v[0]+W, v[2]); pu = lambda v: hoja.uv('puerta', W-v[0], v[2]); te = lambda v: hoja.techo(v[1]+Y, v[0]+W)
    def ondas(a, b, n, prof):
        """perfil trapecial entre a y b: lista de (posicion, hondura)"""
        p = (b-a)/n; return [(a+p*(i+u), h) for i in range(n) for u, h in ((0, 0), (.27, 0), (.50, prof), (.77, prof))]+[(b, 0)]
    # costados y frente
    n = round((L-2*C[1])/PASO); ys = ondas(-Y+C[1]-.02, Y-C[1]+.02, n, HO) if d2 else [(-Y+.1, .012), (Y-.1, .012)]; xs = ondas(-W+C[0]-.02, W-C[0]+.02, 8, HO) if d2 else [(-W+.1, .012), (W-.1, .012)]
    for s in (1, -1):
        for (a, h), (b, g) in zip(ys, ys[1:]): q([(s*(W-.006-h), a, z0), (s*(W-.006-g), b, z0), (s*(W-.006-g), b, z1), (s*(W-.006-h), a, z1)], (s, 0, 0), lado(s))
    for (a, h), (b, g) in zip(xs, xs[1:]): q([(a, -Y+.006+h, z0), (b, -Y+.006+g, z0), (b, -Y+.006+g, z1), (a, -Y+.006+h, z1)], (0, -1, 0), fr)
    # techo: ondas cruzadas, muy tendidas
    m = round(L/.42); yt = ondas(-Y+.12, Y-.12, m, .02) if d1 else [(-Y+.1, 0), (Y-.1, 0)]
    for (a, h), (b, g) in zip(yt, yt[1:]): q([(-W+.05, a, AL-.022-h), (W-.05, a, AL-.022-h), (W-.05, b, AL-.022-g), (-W+.05, b, AL-.022-g)], (0, 0, 1), te)
    q([(-W+.05, -Y+.05, .10), (W-.05, -Y+.05, .10), (W-.05, Y-.05, .10), (-W+.05, Y-.05, .10)], (0, 0, -1), te)
    i0 = len(P.f)
    # armazon: cantoneras, postes y largueros
    for sx in (1, -1):
        for sy in (1, -1):
            for z in (0, AL-C[2]):
                x0, y0 = sorted((sx*W, sx*(W-C[0]))), sorted((sy*Y, sy*(Y-C[1]))); P.box((x0[0], y0[0], z), (x0[1], y0[1], z+C[2]), '@p', .008)
                if d1:                                                              # agujeros
                    zc = z+C[2]/2+(.005 if z == 0 else -.005); o = co.geo.roundpoly([(-.040, -.030), (.040, -.030), (.040, .030), (-.040, .030)], .025, 3)
                    P.ab.add(P.npr); P.add([(sx*(W+.001), sy*(Y-.095)+a*sx, zc+b) for a, b in o], [tuple(range(len(o)))], 'negro'); P.ab.add(P.npr); P.add([(sx*(W-.08)-a*sy, sy*(Y+.001), zc+b) for a, b in o], [tuple(range(len(o)))], 'negro')
            w = .10 if sy > 0 else .165; P.box((min(sx*W, sx*(W-w)), min(sy*(Y-.004), sy*(Y-.17)), C[2]), (max(sx*W, sx*(W-w)), max(sy*(Y-.004), sy*(Y-.17)), AL-C[2]), '@p', .006)
        P.box((min(sx*(W-.002), sx*(W-.06)), -Y+C[1], .045 if d2 else .03), (max(sx*(W-.002), sx*(W-.06)), Y-C[1], z0+.005), '@p', .004); P.box((min(sx*(W-.002), sx*(W-.07)), -Y+C[1], z1-.005), (max(sx*(W-.002), sx*(W-.07)), Y-C[1], AL-.012), '@p', .004)
        if L < 7 and d2:                                                            # huecos para las horquillas
            for y in (-1.03, 1.03): P.ab.add(P.npr); P.add([(sx*(W+.001), y+a*sx, z) for a, z in ((-.18, .045), (.18, .045), (.18, .155), (-.18, .155))], [(0, 1, 2, 3)], 'negro')
    for sy in (1, -1): a, b = sorted((sy*(Y-.004), sy*(Y-.09))); P.box((-W+C[0], a, .02), (W-C[0], b, z0), '@p', .004); P.box((-W+C[0], a, z1-.01), (W-C[0], b, AL-.008), '@p', .004)
    lisas(i0)
    # puertas, con sus barras de cierre
    yd = Y-.066
    for s in (1, -1): a, b = sorted((s*.012, s*(W-.105))); q([(a, yd, z0+.01), (b, yd, z0+.01), (b, yd, z1-.015), (a, yd, z1-.015)], (0, 1, 0), pu)
    P.box((-W+.10, yd-.03, z0), (W-.10, yd-.004, z1), 'goma', 0)
    if d2:
        i0 = len(P.f)
        for s in (1, -1):
            for z in (z0+.045, z1-.05): P.box((min(s*.02, s*(W-.11)), yd, z-.03), (max(s*.02, s*(W-.11)), yd+.012, z+.03), '@p', .003) if d1 else None
            for x in (.335, .895):
                P.cyl((s*x, yd+.040, .10), (s*x, yd+.040, AL-.09), .017, 8, 'cinc')
                for z in ((.14, .62, 1.25, 1.95, AL-.13) if d1 else (.14, AL-.13)): P.box((s*x-.035, yd, z-.03), (s*x+.035, yd+.055, z+.03), 'cinc', .004)
                P.box((s*x-.02, yd+.045, 1.02 if x > .5 else 1.10), (s*x+.36, yd+.062, 1.06 if x > .5 else 1.14), 'cinc', .003) if s < 0 else P.box((s*x-.36, yd+.045, 1.02 if x > .5 else 1.10), (s*x+.02, yd+.062, 1.06 if x > .5 else 1.14), 'cinc', .003)
            for z in (.38, .95, 1.62, 2.25) if d1 else (): P.box((min(s*(W-.16), s*(W-.03)), yd+.005, z-.05), (max(s*(W-.16), s*(W-.03)), yd+.030, z+.05), '@p', .004); P.cyl((s*(W-.095), yd+.028, z-.07), (s*(W-.095), yd+.028, z+.07), .014, 7, 'cinc')
        lisas(i0)
def lejano(n):
    """material del nivel lejano: un color con las ondas pintadas"""
    m = bpy.data.materials.new(f'M_{n}_Lejos'); m.use_backface_culling = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{SAL}/T_{n}_Lejos.png'); b.inputs['Roughness'].default_value = .6
    va = N.new('ShaderNodeVertexColor'); va.layer_name = 'AO'; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L.new(t.outputs[0], mx.inputs[6]); L.new(va.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], b.inputs['Base Color']); return m
def main():
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); ocultas = []; mats = {n: (co.material(SAL, n), lejano(n)) for n in tex.MODELOS}; x = 0
    for lv in (0, 1, 2):
        if lv == 1: [i.scale(i.size[0]//2, i.size[1]//2) for i in bpy.data.images if not i.name.endswith('_Lejos.png')]
        for n, (L, *_) in tex.MODELOS.items():
            antes = set(bpy.data.objects); root = co.nodo(n); P = P3(lv); cont(P, L); hoja = tex.Hoja(L); K = {'cinc': 0, 'goma': 1, 'negro': 1, 'hierro': 2, 'blanco': 3}
            class T: ROJO = SUCIO = INT = (0, 10); LM = 10; sw = staticmethod(lambda c: hoja.pal(K[c]))
            o = co.objeto(P, 'Contenedor', mats[n][lv == 2], T); o.parent = root; objs = [o for o in bpy.data.objects if o not in antes]; co.tt4.oclusion(objs, None); c = o.data.color_attributes['AO'].data
            for p in o.data.polygons:                                        # las chapas largas, de un solo tono
                if p.area > .10: v = [c[i].color[0] for i in p.loop_indices]; m = max(.90, sum(v)/len(v)) if abs(p.normal.z) < .5 or p.normal.z > .5 else .6; [setattr(c[i], 'color', (m, m, m, 1)) for i in p.loop_indices]
            col = co.nivel(objs, f'{n}_LOD{lv}', lv); co.exportar(col, f'{SAL}/{n}_LOD{lv}.glb'); ocultas.append(col.name) if lv else None
            for o in objs: o.name = f'{n}__{o.name}' if o is not root else o.name
            root.location.x = list(tex.MODELOS).index(n)*4                    # en el .blend, uno al lado de otro
    co.guardar_blend(SAL+'/Contenedores.blend', ocultas); print('s', round(time.time()-t0, 1))
if __name__ == '__main__': main()
