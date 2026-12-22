"""Plataforma Renfe MM1 para cargas pesadas: geometria en tres niveles de detalle, UV, oclusion y exportacion.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, extremo 1 hacia -Y, Z = 0 en la cabeza del carril."""
import bpy, os, sys, math, time, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); sys.path.insert(0, AQUI)
import comun as co; from mathutils import Vector as V, Matrix
tex = co.cargar('texturas_mm1', AQUI+'/texturas.py'); P3 = co.P3; sin, cos, pi = math.sin, math.cos, math.pi; ROT = Matrix.Rotation(pi, 4, 'Z')

# ---- medidas de las fichas de Renfe
TOPES, PIVOTES, PISO, LARGO, ANCHO, TESTERO = 13.70, 7.80, 1.375, 12.25, 3.20, .50
EMPATE = 3.0                                    # 10,80 m entre ejes extremos menos 7,80 m entre pivotes
# ---- medidas tomadas del plano o supuestas (ver README)
RR, SX, SUP = .46, 1.48, 1.33                   # radio de rueda, cara exterior y canto superior del larguero
YB = PIVOTES/2; LB = LARGO/2+.035               # pivote y extremo del bastidor
PERFIL = [(-LB, .83), (-5.75, .905), (-2.42, .905), (-1.20, .53), (1.20, .53), (2.42, .905), (5.75, .905), (LB, .83)]     # canto inferior del larguero

def piso(P):
    lv = P.lv; n = 44; paso = LARGO/n; y0 = -LARGO/2+paso/2
    P.box((-1.55, -LARGO/2, 1.285), (1.55, LARGO/2, PISO-.032), '@sucio', 0)
    for i in range(n):                          # carriles transversales y, entre ellos, los tablones
        y = y0+i*paso
        if lv < 2: P.box((-ANCHO/2, y-.055, PISO-.055), (ANCHO/2, y+.055, PISO), 'carril' if i % 11 == 5 else '@sucio', .007); P.box((-1.57, y+.057, PISO-.034), (1.57, y+paso-.057, PISO-.022), '@int', 0) if i < n-1 else None
        elif i % 2 == 0: P.chapa((-ANCHO/2, y-.07, PISO), (ANCHO/2, y-.07, PISO), (ANCHO/2, y+.07, PISO), (-ANCHO/2, y+.07, PISO), 1, 1, '@sucio', (0, 0, 1))
    if lv == 2: P.chapa((-1.57, -LARGO/2, PISO-.024), (1.57, -LARGO/2, PISO-.024), (1.57, LARGO/2, PISO-.024), (-1.57, LARGO/2, PISO-.024), 1, 1, '@int', (0, 0, 1))
    if lv < 2:
        for s in (1, -1):
            for y in (-5.05, -1.67, 1.67, 5.05):                                            # alojamientos de los ocho teleros
                P.box((s*1.27, y-.085, PISO-.03), (s*1.43, y+.085, PISO+.004), '@rojo', .004); None if lv else P.box((s*1.305, y-.045, PISO), (s*1.395, y+.045, PISO+.0055), 'negro', 0)
            for y in (-5.85, -3.90, 3.90, 5.85) if lv == 0 else ():                                            # argollas de amarre del piso
                P.box((s*1.40, y-.07, PISO-.02), (s*1.54, y+.07, PISO+.006), '@rojo', .003)
                P.tube([(s*1.47+.05*cos(a), y+.05*sin(a), PISO+.014) for a in np.linspace(0, 2*pi, 11)], .011, 5, 'hierro')
        for i, y in enumerate((-4.86, -4.27, -1.50, -.92, 1.85, 2.44)): s = 1 if i % 2 else -1; P.box((s*.06, y-.014, PISO-.02), (s*1.48, y+.014, PISO+.0015), 'negro', 0)      # juntas de los paneles

def bastidor(P):
    lv = P.lv; d2 = lv < 2; d1 = lv == 0
    for s in (1, -1):
        for (a, za), (b, zb) in zip(PERFIL, PERFIL[1:]):
            P.chapa((s*SX, a, SUP), (s*SX, b, SUP), (s*SX, b, zb), (s*SX, a, za), max(1, round((b-a)/.5)), 3, '@lado', (s, 0, 0))
            P.chapa((s*(SX-.016), a, SUP), (s*(SX-.016), b, SUP), (s*(SX-.016), b, zb), (s*(SX-.016), a, za), 1, 1, '@sucio', (-s, 0, 0))
            P.viga((s*(SX-.06), a, za), (s*(SX-.06), b, zb), .16, .022, (0, 0, 1), '@rojo', .004)
        P.box((s*(SX-.09), -LB, SUP-.045), (s*(SX+.055), LB, SUP-.012), '@rojo', .004)
        if d2:
            for y in (-.48, .30):                                                           # tarjeteros del centro
                P.box((s*(SX-.004), y-.13, .85), (s*(SX+.016), y+.13, 1.0), '@rojo', .004); None if lv else P.box((s*SX, y-.095, .875), (s*(SX+.0175), y+.095, .975), 'polvo', 0)
        if d1:
            for y in (-5.62*s, -4.15*s, -2.85*s, -.85*s, .95*s, 3.36*s, 4.60*s, 5.62*s):       # argollas y ganchos del costado, entre los rotulos
                P.box((s*(SX-.002), y-.045, 1.12), (s*(SX+.012), y+.045, 1.26), '@rojo', .003); P.tube([(s*(SX+.01), y, 1.22), (s*(SX+.06), y, 1.20), (s*(SX+.065), y, 1.12), (s*(SX+.03), y, 1.09)], .013, 6, 'hierro', bend=.02, seg=2)
                P.tube([(s*(SX+.035), y+.045*cos(a), 1.145+.055*sin(a)) for a in np.linspace(0, 2*pi, 10)], .009, 5, 'hierro')
        # volante del freno de estacionamiento, uno por costado y en diagonal
        y = -3.36*s; x = SX+.075; P.tube([(s*x, y+.21*cos(a), 1.03+.21*sin(a)) for a in np.linspace(0, 2*pi, (25, 13, 7)[lv])], .015, 6, '@rojo'); P.cyl((s*(SX-.05), y, 1.03), (s*(x+.02), y, 1.03), .032, 10, 'hierro')
        for k in range(2 if d2 else 1): a = pi/4+k*pi/2; P.viga((s*x, y+.205*cos(a), 1.03+.205*sin(a)), (s*x, y-.205*cos(a), 1.03-.205*sin(a)), .03, .012, (1, 0, 0), '@rojo', 0)
        # viga central
        P.box((s*.15, -LB+.1, .98), (s*.24, LB-.1, 1.285), '@sucio', 0); P.prism([(-1.75, .99), (-1.2, .60), (1.2, .60), (1.75, .99)], 'x', s*.17, s*.22, '@sucio')
    for y in (-LB+.25, -4.65, -3.15, -2.0, -1.0, 0, 1.0, 2.0, 3.15, 4.65, LB-.25) if d2 else (-2.0, 0, 2.0):  # traviesas
        z = .62 if abs(y) < 1.3 else .80 if abs(y) < 1.9 else 1.03; P.box((-SX+.02, y-.045, z), (SX-.02, y+.045, 1.285), '@sucio', .004)
    for y in (-YB, YB): P.box((-SX+.02, y-.26, 1.02), (SX-.02, y+.26, 1.285), '@sucio', .01); P.cyl((0, y, .93), (0, y, 1.04), .20, 14, '@sucio')
    # equipo de freno en el vientre
    P.cyl((-.95, -.75, .74), (-.95, .10, .74), .17, 18, '@sucio', bev=.03 if d1 else 0); P.cyl((.85, -.55, .76), (.85, .0, .76), .19, 18, '@sucio', bev=.02 if d1 else 0); P.cyl((.85, 0, .76), (.85, .62, .76), .03, 8, 'acero')
    if d2:
        P.viga((-.35, .62, .72), (1.1, .62, .72), .09, .025, (0, 0, 1), '@sucio'); P.box((-1.12, .35, .60), (-.78, .68, .84), '@sucio', .02)
        for e in (1, -1): P.cyl((.30*e, .62*e, .70), (.30*e, 1.80*e, .72), .018, 6, '@sucio'); P.tube([(e*.55, -LB+.05, .98), (e*.55, -4.9, .99), (e*.36, -1.6, .92), (e*.36, 1.6, .92), (e*.55, 4.9, .99), (e*.55, LB-.05, .98)], .02, 6, '@sucio', bend=.15)
        for s in (1, -1):
            for y in (-.9, .9) if d1 else (): P.box((s*1.34, y-.04, .42), (s*1.44, y+.04, .54), '@rojo', .004)
        if d1: P.tube([(-.95, .10, .74), (-.95, .25, .74), (-.95, .36, .72)], .018, 6, '@sucio'); P.tube([(.85, -.55, .76), (.60, -.75, .80), (-.60, -.85, .80), (-.95, -.76, .76)], .015, 6, '@sucio', bend=.1)

def extremo(P):
    """un extremo completo, dibujado hacia -Y"""
    lv = P.lv; d2 = lv < 2; d1 = lv == 0; Y = -LB; T = TOPES/2
    P.box((-SX, Y-.012, .83), (SX, Y+.06, SUP), '@rojo', .008)
    for s in (1, -1):
        P.box((s*(SX-.07), Y-.016, .82), (s*(SX+.012), Y+.05, SUP), '@rojo', .005)                    # montante de esquina
        for x in (.70, 1.455): P.prism([(Y, .86), (Y, 1.305), (Y-.46, 1.305), (Y-.46, 1.20)], 'x', s*(x-.009), s*(x+.009), '@rojo')     # cartelas de los topes
        P.box((s*.69, Y-.47, 1.297), (s*1.47, Y, 1.315), '@rojo', .003)
        x = .975*s; z = 1.06
        P.box((x-.19, Y-.03, z-.17), (x+.19, Y-.01, z+.17), '@rojo', .005); P.cyl((x, Y-.02, z), (x, Y-.34, z), .125, 20, '@rojo', bev=.012 if d1 else 0); P.cyl((x, Y-.32, z), (x, -T+.05, z), .092, 18, 'grasa')
        r = co.geo.roundpoly([(x-.23, z-.17), (x+.23, z-.17), (x+.23, z+.17), (x-.23, z+.17)], .06, 3 if d1 else 1) if d2 else [(x-.23, z-.17), (x+.23, z-.17), (x+.23, z+.17), (x-.23, z+.17)]
        P.prism(r, 'y', -T, -T+.05, '@rojo', .010 if d1 else 0); P.cyl((x, -T+.02, z), (x, -T+.10, z), .13, 16, '@rojo')
        if d1:
            for a in (-1, 1):
                for b in (-1, 1): P.bolt((x+a*.155, Y-.03, z+b*.135), (0, -1, 0), .017, 'hierro')
        # gancho de arrastre bajo la esquina y asidero bajo el tope
        if d2: P.tube([(s*(SX-.03), Y+.02, .84), (s*(SX-.03), Y-.05, .74), (s*(SX-.03), Y+.02, .68), (s*(SX-.03), Y+.09, .74)], .022, 7, '@rojo', bend=.05)
        if d2:
            if d1: P.tube([(s*.62, Y-.02, .92), (s*.62, Y-.30, .86), (s*.62, Y-.30, .60), (s*.62, Y-.02, .62)], .013, 6, '@rojo', bend=.06)
            for k, sg in ((.33, 1), (.52, -1)):                                               # mangas de freno
                x_ = k*s; P.cyl((x_, Y, .97), (x_, Y-.14, .95), .028, 8, 'hierro'); P.tube([(x_, Y-.12, .95), (x_, Y-.26, .88), (x_+.03*sg, Y-.28, .60), (x_+.10*sg, Y-.18, .45), (x_+.15*sg, Y-.06, .54)], .025, 8, 'goma', bend=.12); None if lv else P.box((x_-.012, Y-.10, .99), (x_+.012, Y-.02, 1.08), 'farol' if k < .4 else '@rojo', .003)
    # estribo de maniobra, en una sola esquina
    if d2: P.tube([(1.36, Y+.02, .86), (1.36, Y-.02, .44)], .016, 7, '@rojo'); P.tube([(1.12, Y+.02, .86), (1.12, Y-.02, .44)], .016, 7, '@rojo'); P.box((1.05, Y-.22, .42), (1.43, Y+.03, .442), '@sucio', .003)
    # enganche
    P.box((-.16, Y-.03, .93), (.16, Y, 1.19), '@rojo', .006); P.box((-.045, Y-.24, .99), (.045, Y, 1.12), 'hierro', .012); P.tube([(0, Y-.20, 1.08), (0, Y-.34, 1.13), (0, Y-.42, 1.09), (0, Y-.42, 1.01), (0, Y-.34, .98)], .034, 8, 'hierro', bend=.04)
    if d2:
        for x in (-.075, .075): P.box((x-.012, Y-.28, .78), (x+.012, Y-.20, 1.07), 'hierro', .005)
        P.cyl((-.10, Y-.24, .79), (.10, Y-.24, .79), .025, 8, 'hierro'); P.cyl((0, Y-.24, .86), (0, Y-.24, .50), .021, 8, 'hierro'); P.cyl((-.10, Y-.24, .64), (.10, Y-.24, .64), .02, 8, 'hierro') if d1 else None; P.tube([(-.06, Y-.24, .58), (-.07, Y-.24, .42), (0, Y-.24, .37), (.07, Y-.24, .42), (.06, Y-.24, .58)], .02, 7, 'hierro', bend=.05, seg=3)
    # testero abatible, levantado
    z0, z1 = PISO+.01, PISO+TESTERO; e = Y+.03; w = 1.45
    P.box((-w, e, z0), (w, e+.022, z1), '@rojo', .003); P.chapa((-w, e-.002, z0), (w, e-.002, z0), (w, e-.002, z1), (-w, e-.002, z1), 6, 2, '#uv', (0, -1, 0), [(*tex.uv_rect(tex.TEST, a, b), 0) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])
    for z in (z0, z1-.05): P.box((-w-.012, e-.048, z), (w+.012, e+.004, z+.05), '@rojo', .005)
    for x in (-1.425, -1.21, -.60, .60, 1.21, 1.425) if d2 else (-1.42, -.60, .60, 1.42): P.box((x-.028, e-.044, z0+.03), (x+.028, e, z1-.03), '@rojo', .004)
    for s in (1, -1):
        P.cyl((s*1.43, e+.03, z1-.05), (s*1.43, e+.46, PISO+.01), .017, 8, '@rojo')           # tornapunta
        if d2:
            for x in (.35, 1.05) if d1 else (): P.cyl((s*x-.09, e-.03, PISO-.012), (s*x+.09, e-.03, PISO-.012), .026, 10, 'hierro'); P.box((s*x-.04, e-.05, PISO-.02), (s*x+.04, e-.02, z0+.06), '@rojo', .004)     # bisagras
            P.box((s*1.36-.03, e-.075, z1-.02), (s*1.36+.03, e-.045, z1+.09), '@rojo', .003); P.cyl((s*1.36, e-.06, z1+.085), (s*1.36, e-.06, z1+.13), .02, 8, 'farol')      # portafarol
            if d1: P.tube([(s*1.32, e-.045, z0+.12), (s*1.32, e-.09, z0+.13), (s*1.32, e-.09, z0+.32), (s*1.32, e-.045, z0+.33)], .009, 5, 'hierro', bend=.02, seg=2)

# ================= BOGIE KRUPP DE TRES EJES (origen en el pivote, a la altura de los ejes) =================
EJES = (-EMPATE/2, 0, EMPATE/2)
def bogie(P):
    lv = P.lv; d2 = lv < 2; d1 = lv == 0; B = '@sucio'
    for s in (1, -1):
        P.box((s*1.085, -2.02, .665), (s*1.115, 2.02, .80), B, 0); P.box((s*1.02, -2.04, .79), (s*1.18, 2.04, .812), B, .004)
        for y in (-.75, .75):                                                                # largueros entre cajas de grasa, en vientre de pez
            P.prism([(y-.50, .67), (y-.36, .36), (y+.36, .36), (y+.50, .67)], 'x', s*1.085, s*1.115, B); P.box((s*1.03, y-.37, .345), (s*1.17, y+.37, .37), B, .004) if d2 else None
            if d2: P.box((s*1.11, y-.16, .46), (s*1.15, y+.16, .62), B, .01); P.cyl((s*1.14, y, .54), (s*1.175, y, .54), .05, 10, 'hierro')
        for e in (1, -1) if d2 else (): P.prism([(e*1.87, .67), (e*1.87, .40), (e*1.93, .40), (e*2.03, .67)], 'x', s*1.085, s*1.115, B)
        if d2: P.box((s*.70, -.17, .81), (s*1.0, .17, .97), B, .012)                                 # apoyo lateral
        for y in EJES:
            P.box((s*1.03, y-.13, RR-.14), (s*1.22, y+.13, RR+.14), B, .02); P.lathe((s*1.21, y, RR), (s, 0, 0), [(.135, 0), (.128, .045), (.085, .085), (.06, .095), (.06, .115), (0, .118)] if d2 else [(.135, 0), (.06, .115), (0, .118)], 18, B, False)
            if d1:
                for k in range(6): a = 2*pi*k/6; P.bolt((s*1.235, y+.115*cos(a), RR+.115*sin(a)), (s, 0, 0), .012, 'hierro')
            if d2: P.box((s*1.10, y-.06, RR+.13), (s*1.21, y+.06, .80), 'muelle', .004)                 # brida de la ballesta
            for k in range((6, 2, 1)[lv]):                                                     # hojas, arqueadas hacia abajo en los extremos
                q = k*(1, 3, 1)[lv]; L = .56-.07*q; z = .775-.022*q; f = .05*(L/.56)**2; t = (.018, .055, .09)[lv]
                if d2:
                    for e in (1, -1): P.viga((s*1.16, y, z-t/2), (s*1.16, y+e*L*.55, z-.35*f-t/2), .085, t, (0, 0, 1), 'muelle', 0); P.viga((s*1.16, y+e*L*.55, z-.35*f-t/2), (s*1.16, y+e*L, z-f-t/2), .085, t, (0, 0, 1), 'muelle', 0)
                else: P.box((s*1.12, y-.48, .67), (s*1.20, y+.48, .76), 'muelle', 0)
            if d2:
                for e in (1, -1): P.box((s*1.115, y+e*.56-.018, .60), (s*1.205, y+e*.56+.018, .80), B, .003); P.cyl((s*1.10, y+e*.56, .625), (s*1.225, y+e*.56, .625), .024, 8, 'hierro') if d1 else None
                for k in (1, -1):                                                             # zapatas
                    y_ = y+k*(RR+.03); P.box((s*.79, min(y_, y_+k*.05), RR-.15), (s*.88, max(y_, y_+k*.05), RR+.15), 'zapata', .005); P.viga((s*.835, y_+k*.05, RR), (s*.835, y_+k*.10, .76), .05, .03, (s, 0, 0), B, 0)
    for y in (-.75, .75): P.box((-1.09, y-.085, .52), (1.09, y+.085, .78), B, .015)
    P.box((-.34, -.80, .64), (.34, .80, .83), B, .02); P.cyl((0, 0, .82), (0, 0, .94), .24, 18, B)
    for e in (1, -1):
        P.box((-1.09, e*2.03-.03, .67), (1.09, e*2.03+.03, .79), B, .006)
        if d1:
            for k in (.60, .90, 2.0): P.cyl((-.80, e*k, .43), (.80, e*k, .43), .024, 8, B)
            P.viga((0, e*.55, .40), (0, e*2.0, .40), .05, .03, (0, 0, 1), B, .003)

def eje(P):
    """perfil de la rueda (radio, distancia al centro), con la llanta y la pestana al ancho iberico, como en la TT4"""
    p, ban, n = (([(.09, .93), (.15, .93), (.17, .885), (.33, .868), (.385, .895), (.457, .900), (.4595, .834), (.473, .782), (.488, .772), (.488, .757), (.475, .747), (.385, .747), (.20, .80), (.15, .72), (.09, .72)], (5, 9), 26),
                 ([(.09, .92), (.15, .90), (.36, .875), (.457, .90), (.462, .80), (.488, .765), (.47, .747), (.09, .747)], (3, 5), 25), ([(0, .90), (.457, .90), (.463, .80), (.488, .757), (0, .747)], None, 24))[P.lv]
    for s in (1, -1):
        k = len(P.c); g = P.sg(n); P.lathe((0, 0, 0), (1, 0, 0), [(r, h*s) for r, h in p], n, 'rueda', False)
        if ban: P.c[k+ban[0]*g:k+ban[1]*g] = ['pulido']*((ban[1]-ban[0])*g)                   # banda de rodadura
        if P.lv < 2: P.cyl((s*.90, 0, 0), (s*1.06, 0, 0), .07, 10, 'acero')
    P.cyl((-.76, 0, 0), (.76, 0, 0), .085, 12, 'polvo')

# ================= MONTAJE =================
def montar(lv, mat):
    sc = bpy.context.scene; antes = set(bpy.data.objects); root = co.nodo('Renfe_MM1'); root.empty_display_size = 2; ob = lambda P, n: co.objeto(P, n, mat, tex)
    P = P3(lv); piso(P); bastidor(P); caja = ob(P, 'Caja'); P = P3(lv); extremo(P); P.M = ROT; extremo(P); det = ob(P, 'Detalles')
    ca = co.nodo('Carga', root, (0, 0, PISO)); ca.empty_display_size = .5          # aqui se cuelga la carga, sobre el piso
    for o in (caja, det): o.parent = root
    P = P3(lv); P.M = Matrix.Translation((0, 0, -RR)); bogie(P); b1 = ob(P, 'Bogie_1'); b2 = bpy.data.objects.new('Bogie_2', b1.data); sc.collection.objects.link(b2)
    b1.location = (0, -YB, RR); b2.location = (0, YB, RR); b2.rotation_euler = (0, 0, pi); P = P3(lv); eje(P); e0 = ob(P, 'Eje_1'); ejes = [e0]
    for i in range(2, 7): e = bpy.data.objects.new(f'Eje_{i}', e0.data); sc.collection.objects.link(e); ejes.append(e)
    for b in (b1, b2): b.parent = root
    for i, e in enumerate(ejes): e.parent = b1 if i < 3 else b2; e.location = (0, EJES[i] if i < 3 else -EJES[i-3], 0)
    objs = [o for o in bpy.data.objects if o not in antes]; co.tt4.oclusion(objs, None)
    if lv == 0:
        sc.render.fps = 30; sc.frame_end = 31
        for i, e in enumerate(ejes):                                # una vuelta, en bucle
            act = bpy.data.actions.new(f'Ruedas_avance|{e.name}'); e.animation_data_create(); e.animation_data.action = act
            for t in range(1, 32, 5): e.rotation_euler = ((1 if i < 3 else -1)*2*pi*(t-1)/30, 0, 0); e.keyframe_insert('rotation_euler', frame=t)
            for fc in [fc for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]:
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
            slot = e.animation_data.action_slot; e.animation_data.action = None; tr = e.animation_data.nla_tracks.new(); tr.name = 'Ruedas_avance'; st = tr.strips.new('Ruedas_avance', 1, act); st.action_slot = slot; tr.mute = True; e.rotation_euler = (0, 0, 0)
    return co.nivel(objs, f'LOD{lv}', lv)

def main():
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); mat = co.material(SAL, 'MM1')
    for lv in (0, 1, 2):
        c = montar(lv, mat); co.mitad() if lv else None; co.exportar(c, f'{SAL}/Renfe_MM1_LOD{lv}.glb', lv == 0)
    co.guardar_blend(SAL+'/Renfe_MM1.blend', ('LOD1', 'LOD2')); print('s', round(time.time()-t0, 1))
if __name__ == '__main__': main()
