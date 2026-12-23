"""Tolva de balasto Renfe T3: dos vagones de dos ejes unidos para siempre por un barron. El modelo es uno de los dos, y se coloca dos veces: geometria en tres niveles de detalle. El rodaje es el de renfe_m1/fuente/dos_ejes.py; lo comun, de renfe_mmc3/fuente/plataforma.py.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, extremo 1 (el de los topes) hacia -Y, Z = 0 en la cabeza del carril."""
import os, sys, bpy, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_m1/fuente'))
import dos_ejes as de; from dos_ejes import pl, V, sin, cos, pi, B; from mathutils import noise; co = pl.co; tx = co.cargar('texturas_t3', AQUI+'/texturas.py'); tex = tx.tex; R = '@rojo'
tt5 = co.cargar('modelo_tt5c', co.RAIZ+'/vagones/renfe_tt5/fuente/modelo.py'); tt5.SAL = SAL
# ---- medidas de la ficha de Renfe
LARGO, EMPATE, ALTO, BOCA_L, BOCA_A, HUECO, DESC_Z, DESC_L, DESC_A = 15.94, 4.73, 2.23, 4.86, 3.09, .35, .37, 2.92, 1.24
# ---- medidas tomadas del plano de la ficha (ver README)
E1, E2, YT, YP = -4.11, 3.86, -3.52, 3.685                                # planos de enganche, cara de la traviesa y borde de la plataforma interior
W = BOCA_A/2+.012; ZF, ZL, ZB = 1.13, .93, .80                             # cara del costado; piso de las plataformas, canto bajo del faldon y de los largueros
YO, YI = -2.50, 2.36; FO, FI = YO+(ALTO-ZF), YI-(ALTO-ZF); Z0 = .97        # boca de carga; donde los testeros, a 45 grados, llegan al piso; fondo
LOMO = [(-1.02, Z0), (-.80, 1.35), (-DESC_A/2, Z0)]                        # lomo a dos aguas sobre cada carril, entre la boca central y las laterales
def fin(z, e): return (FO-(z-ZF)) if e < 0 else (FI+(z-ZF))                # y del testero a la altura z
def fondo(x, y): return max(Z0, float(np.interp(-abs(x), [q[0] for q in LOMO], [q[1] for q in LOMO])), ZF+(FO-y), ZF+(y-FI))
def caja(P):
    d1, d2 = P.lv == 0, P.lv < 2; bv = .005 if d1 else 0; w = BOCA_A/2
    for s in (1, -1):
        X = (s, 0, 0); a, b = (-3.02, 1.95), (2.96, 1.95); u, v = fin(1.95, -1), fin(1.95, 1)
        for q, n in (([(YO, ALTO), (YI, ALTO), (v, 1.95), (u, 1.95)], 10), ([(u, 1.95), (v, 1.95), (b[0], ZF), (a[0], ZF)], 12), ([(a[0], ZF), (b[0], ZF), (b[0], ZL), (a[0], ZL)], 12)): P.chapa(*[(s*W, y, z) for y, z in q], n, 3 if q[0][1] > ZF else 1, '@lado', X)          # costado de una pieza, con las cartelas de los extremos
        for q in ([(YO, ALTO), (YI, ALTO), (FI-.16, Z0), (FO+.16, Z0)],): P.chapa(*[(s*w, y, z) for y, z in q], 6, 3, '@int', (-s, 0, 0))
        for y0, y1, k in ((-3.02, FO, -1), (FI, 2.96, 1)): t = fin(1.95, k); P.chapa((s*w, y0, ZL), (s*w, y1, ZL), *([(s*w, t, 1.95), (s*w, y0, ZF)] if k < 0 else [(s*w, y1, ZF), (s*w, t, 1.95)]), 1, 1, R, (-s, 0, 0))          # cartela por dentro
        P.box((s*(w-.05), -3.02, ZL-.012), (s*(W+.002), 2.96, ZL), R, 0); P.box((s*(W-.02), YO+.02, ALTO-.07), (s*(W+.028), YI-.02, ALTO), R, bv)
        for (y0, z0), (y1, z1) in (((-3.02, ZF), (fin(1.95, -1)+.02, 1.95)), ((2.96, ZF), (fin(1.95, 1)-.02, 1.95))): P.viga((s*(W-.035), y0, z0), (s*(W-.035), y1, z1), .012, .085, X, R, 0)          # canto inclinado de la cartela
        if d2:
            P.box((s*W, 1.91, 1.10), (s*(W+.012), 1.97, 1.60), R, 0)
            P.box((s*(W-.01), -2.34, 1.14), (s*(W+.055), -2.02, 1.60), R, bv)                    # armario del freno, junto al testero exterior
            P.box((s*(W+.055), -2.28, 1.24), (s*(W+.075), -2.14, 1.34), 'hierro', bv); P.cyl((s*(W+.055), -2.17, 1.45), (s*(W+.09), -2.17, 1.45), .03, 8, 'amarillo')
        # canal lateral entre las ruedas: chapa inclinada con costillas y, abajo, el deflector que abre hacia fuera
        y0, y1 = -DESC_L/2-.06+.04, DESC_L/2-.06-.04
        for c, xa, za, xb, zb in ((R, 1.47, ZL-.01, 1.24, .58), ('acero', 1.24, .585, 1.44, DESC_Z)):
            P.chapa((s*xa, y0, za), (s*xa, y1, za), (s*xb, y1, zb), (s*xb, y0, zb), 6, 1, c, (s, 0, -.6 if xa > xb else .6)); P.chapa((s*(xa-.012), y0, za), (s*(xa-.012), y1, za), (s*(xb-.012), y1, zb), (s*(xb-.012), y0, zb), 1, 1, B, (-s, 0, .6 if xa > xb else -.6))
        for y in np.linspace(y0+.04, y1-.04, 8) if d2 else (): P.prism([(s*1.47, ZL-.01), (s*1.50, ZL-.05), (s*1.29, .60), (s*1.24, .58)], 'y', y-.006, y+.006, R)
        P.box((s*1.225, y0-.02, .565), (s*1.30, y1+.02, .60), R, bv); P.chapa((s*.98, y0, ZL-.02), (s*.98, y1, ZL-.02), (s*.98, y1, .60), (s*.98, y0, .60), 1, 1, B, (-s, 0, 0))
        for y in (y0, y1): P.prism([(s*.98, ZL-.02), (s*1.47, ZL-.02), (s*1.24, .58), (s*1.44, DESC_Z), (s*1.40, DESC_Z), (s*1.16, .58), (s*.98, .62)], 'y', y-.008, y+.008, R)
        P.box((s*1.0, YT+.05, ZB), (s*1.08, YP-.02, ZL+.005), R, 0)
        for y0, y1 in ((YT+.05, FO-.02), (FI+.02, YP-.02)): P.box((s*1.0, y0, ZL), (s*1.08, y1, ZF-.02), R, 0)
        # fondo: los dos lomos y el piso de la boca lateral y de media boca central
        g = lambda x, z: [(s*x, fin(z, -1), z), (s*x, fin(z, 1), z)]
        for (xa, za), (xb, zb) in zip(LOMO, LOMO[1:]): q, t = g(-xa, za), g(-xb, zb); P.chapa(q[0], q[1], t[1], t[0], 6, 2, '@int', (s if za < zb else -s, 0, 1))
        for xa, xb in ((1.02, w), (0, DESC_A/2)): q, t = g(xa, Z0), g(xb, Z0); P.chapa(q[0], q[1], t[1], t[0], 6, 1, '@int', (0, 0, 1))
    for e in (-1, 1):                                                                            # testeros a 45 grados, por dentro y por fuera
        ya, yb = (YO, YI)[e > 0], fin(Z0, e); P.chapa((-w, ya, ALTO), (w, ya, ALTO), (w, yb, Z0), (-w, yb, Z0), 8, 4, '@int', (0, -e, 1)); k = .014
        P.chapa((-W+.004, ya+e*k, ALTO), (W-.004, ya+e*k, ALTO), (W-.004, (FO, FI)[e > 0]+e*k, ZF), (-W+.004, (FO, FI)[e > 0]+e*k, ZF), 8, 3, R, (0, e, -1)); P.box((-W, min(ya, ya+e*.05), ALTO-.09), (W, max(ya, ya+e*.05), ALTO), R, bv)
        for x in (-1.0, -.35, .35, 1.0) if d2 else (): P.prism([(ya+e*.02, ALTO-.09), (ya-e*.02+e*.10, ALTO-.09), ((FO, FI)[e > 0]+e*.10, ZF), ((FO, FI)[e > 0]+e*.01, ZF)], 'x', x-.02, x+.02, R)
        if d2: [P.box((s*W-.02, ya-.02, ALTO-.02), (s*W+.02, ya+.02, ALTO), R, 0) for s in (1, -1)]
    P.box((-1.33, YT, ZF-.02), (1.33, FO, ZF), B, 0); P.box((-1.33, FI, ZF-.02), (1.33, YP, ZF), B, 0); P.box((-w+.02, FO-.16, ZL-.01), (w-.02, FI+.16, Z0-.02), B, 0)
    for s in (1, -1): [P.box((s*1.29, a, ZL), (s*1.35, b, ZF+.004), R, bv) for a, b in ((YT+.03, -3.0), (2.94, YP))]          # largueros exteriores de las plataformas, mas estrechas que la tolva
def detalles(P):
    d1, d2 = P.lv == 0, P.lv < 2; bv = .006 if d1 else 0; de.suspension(P, -EMPATE/2, ZB); de.suspension(P, EMPATE/2, ZB)
    P.box((-1.35, YT, .86), (1.35, YT+.07, 1.20), R, bv); pl.topes(P, YT, E1, 1.03, 'redondo'); pl.enganche(P, YT, 1.0); pl.estribo(P, 1.40, YT+.42, ZL, 1); pl.estribo(P, 1.40, YT+.42, ZL, -1); P.box((-1.33, YP-.05, .86), (1.33, YP, ZF-.02), R, bv)
    P.box((-.16, YP-.5, .90), (.16, E2, 1.06), 'hierro', 0)                                        # medio barron
    q = [(-DESC_A/2, ZL-.01), (DESC_A/2, ZL-.01), (.52, .50), (-.52, .50)]; P.prism(q[::-1], 'y', -DESC_L/2-.06+.2, DESC_L/2-.06-.2, B)          # canal central, entre los carriles
    for s in (1, -1):
        pl.gancho(P, W+.012, -1.55, .98, s)
        if d2:
            P.tube([(s*(W-.05), -3.0, ZF+.05), (s*(W-.05), -2.96, ZF+.20), (s*(W-.05), -2.30, 1.86), (s*(W-.05), -2.24, 1.86)], .014, 7, 'amarillo', bend=.05)          # pasamanos de la cartela
            P.tube([(s*(W-.05), 2.94, ZF+.05), (s*(W-.05), 2.90, ZF+.20), (s*(W-.05), 2.24, 1.86), (s*(W-.05), 2.18, 1.86)], .014, 7, 'amarillo', bend=.05)
            for y in (-1.28-.16, 1.16+.16): P.box((s*1.42, y-.04, .52), (s*1.50, y+.04, ZL), R, bv); P.cyl((s*1.46, y-.07, .58), (s*1.46, y+.07, .58), .05, 8, 'hierro')          # palancas de las bocas laterales
            # escala de la plataforma interior, con sus asideros
            for y in (3.10, 3.56): P.viga((s*1.37, y, ZF), (s*1.44, y, .42), .05, .014, (s, 0, 0), R, 0); P.tube([(s*1.33, y, ZF), (s*1.33, y, 1.98), (s*1.33, y+(.06 if y < 3.3 else -.06), 2.08)], .017, 7, 'amarillo', bend=.03)
            for z in (.44, .70, .94): P.box((s*(1.37+.07*(ZF-z)/.7)-.05, 3.10, z), (s*(1.37+.07*(ZF-z)/.7)+.05, 3.56, z+.02), B, 0)
            P.tube([(s*1.28, YP-.03, ZF), (s*1.28, YP-.03, 2.10), (s*.42, YP-.03, 2.10), (s*.42, YP-.03, ZF)], .02, 8, R, bend=.10); P.cyl((s*1.28, YP-.03, 1.62), (s*.42, YP-.03, 1.62), .013, 6, R)
        if d1: P.box((s*W-.03, YO+.10, ALTO-.01), (s*W+.01, YO+.14, ALTO), 'hierro', 0)
    for x in (-.90, 0, .90):                                                                       # volantes de las bocas, tumbados, con su columna
        n = (20, 10, 6)[P.lv]; c = V((x, 2.72, 2.16)); P.tube([c+V((.25*cos(2*pi*i/n), .25*sin(2*pi*i/n), 0)) for i in range(n+1)], .016, 7, R); P.cyl((x, 2.72, ZF), (x, 2.72, 2.17), .03, 8, 'hierro')
        for i in range(4) if d2 else (): a = pi/2*i+.4; P.viga(c, c+V((.25*cos(a), .25*sin(a), 0)), .022, .012, (0, 0, 1), R, 0)
        if d2: P.box((x-.09, 2.62, 1.40), (x+.09, 2.82, 1.78), R, bv); P.box((x-.06, 2.66, ZF), (x+.06, 2.78, 1.40), B, 0)
    if d2: P.box((-1.15, 2.69, 1.92), (1.15, 2.75, 1.98), R, 0); [P.box((s*1.12-.03, 2.69, ZF), (s*1.12+.03, 2.75, 1.98), R, 0) for s in (1, -1)]
    # depositos de aire de la plataforma exterior
    P.lathe((-1.02, -3.10, 1.46), (1, 0, 0), [(.004, 0), (.16, .02), (.26, .09), (.28, .14), (.28, 1.30), (.26, 1.35), (.16, 1.42), (.004, 1.44)] if d2 else [(.27, 0), (.27, 1.44)], 24, R)
    P.lathe((1.10, -2.98, 1.58), (0, 1, 0), [(.004, 0), (.12, .02), (.17, .07), (.17, .62), (.12, .67), (.004, .69)] if d2 else [(.16, 0), (.16, .68)], 18, R)
    if d2:
        for x in (-.72, .10): P.box((x-.03, -3.32, ZF), (x+.03, -2.88, 1.24), R, 0)
        for y in (-2.86, -2.42): P.box((.92, y-.025, 1.36), (1.28, y+.025, 1.45), R, 0)
        for x in (.94, 1.26): P.box((x-.025, -2.90, ZF), (x+.025, -2.84, 1.40), R, 0); P.box((x-.025, -2.44, ZF), (x+.025, -2.40, 1.40), R, 0)
        P.box((.55, -3.30, ZF), (.80, -3.05, 1.52), B, bv); P.tube([(.42, -3.10, 1.46), (.62, -3.10, 1.62), (1.10, -3.10, 1.62), (1.10, -2.97, 1.58)], .015, 6, 'hierro', bend=.06); P.tube([(0, YT+.02, .90), (0, -1.6, .88), (.75, -1.3, .86), (.75, 1.2, .86), (0, 1.7, .88), (0, YP-.02, .90)], .02, 7, B, bend=.12)
        P.cyl((.45, -3.05, .74), (.45, -2.92+.35, .74), .16, 16, B)
# ================= BALASTO =================
GR = []
def carga(lv):
    nx, ny = ((28, 44), (12, 20), (6, 8))[lv]; w = BOCA_A/2-.012; X = sorted({round(float(x), 4) for x in np.linspace(-w, w, nx+1)}|{s*q for s in (1, -1) for q in (1.02, .80, DESC_A/2)}); zb = 2.02; y0, y1 = fin(zb, -1)+.012, fin(zb, 1)-.012; vs, v0, uv = [], [], []
    for y in np.linspace(y0, y1, ny+1):
        for x in X:
            k = min(1, (w-abs(x))/.9, (y-y0)/.9, (y1-y)/.9); z = zb+.34*k*(2-k)*(1 if lv < 2 else .95); b = min(1, k*6); n = noise.fractal(V((x*2.1, y*2.1, 3.)), .7, 2.2, 3)*.05+noise.noise(V((x*13, y*13, 1.)))*.012 if lv < 2 else 0
            vs.append((x, y, z+n*b)); v0.append((x, y, max(Z0-.025, fondo(x, y)-.15))); uv.append((x/tx.LADO, y/tx.LADO))
    n = len(X); fs = [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(ny) for i in range(n-1)]
    if not GR: GR.append(tt5.mat_grano('Balasto'))
    me = bpy.data.meshes.new('Carga'); me.from_pydata(vs, [], fs); me.materials.append(GR[0]); U = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        p.use_smooth = True
        for li, vi in zip(p.loop_indices, p.vertices): U.data[li].uv = uv[vi]
    o = bpy.data.objects.new('Carga', me); bpy.context.scene.collection.objects.link(o); o.shape_key_add(name='Basis'); k = o.shape_key_add(name='Vaciado'); k.data.foreach_set('co', np.array(v0, np.float32).ravel()); k.value = 0; return o
if __name__ == '__main__': pl.generar('Renfe_T3', 'T3', SAL, tex, EMPATE, {'Caja': caja, 'Detalles': detalles}, carga, de.R2, puntos={'Enganche_1': (0, E1, 1.03), 'Enganche_2': (0, E2, 1.03)})
