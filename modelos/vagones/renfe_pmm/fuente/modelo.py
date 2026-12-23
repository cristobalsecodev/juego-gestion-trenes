"""Plataforma PMM (Rmms) del Ministerio de Defensa: geometria en tres niveles de detalle, UV, oclusion y exportacion.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, extremo 1 hacia -Y, Z = 0 en la cabeza del carril."""
import bpy, os, sys, math, time, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); sys.path.insert(0, os.path.join(AQUI, '../../renfe_mm1/fuente'))
import comun as co; from mathutils import Vector as V, Matrix
tex = co.cargar('texturas_pmm', AQUI+'/texturas.py'); P3 = co.P3; sin, cos, pi = math.sin, math.cos, math.pi; ROT = Matrix.Rotation(pi, 4, 'Z'); G, B = '@rojo', '@sucio'

# ---- medidas rotuladas en el vagon
PIVOTES, EMPATE, ANCHO = 7.26, 1.80, 2.96       # el ancho sale de 37,0 m2 / 12,50 m
# ---- medidas tomadas de fotos o supuestas (ver README)
TOPES, LARGO, PISO, TESTERO = 12.96, 11.46, 1.20, .52          # LARGO: entre testeros levantados; abatidos dan los 12,50 m rotulados
RR, SX, ZS, SB = .46, 1.42, 1.17, .955          # radio de rueda, alma del larguero y sus cantos
YB = PIVOTES/2; LB = LARGO/2+.13                # pivote y traviesa de cabeza
AR = [s*y for y in (.75, 2.25, 3.75, 5.25) for s in (1, -1)]                            # argollas del costado, cada 1,50 m
BX = 1.20; VIENTRE = [(-1.95, SB), (-1.55, .585), (1.30, .585), (1.75, SB)]              # viga del vientre: contorno en q = s*y

def piso(P):
    lv = P.lv; L = LARGO/2; P.chapa((-ANCHO/2, -L, PISO), (ANCHO/2, -L, PISO), (ANCHO/2, L, PISO), (-ANCHO/2, L, PISO), 6, 24, '@int', (0, 0, 1)); P.chapa((-ANCHO/2, -L, PISO-.03), (ANCHO/2, -L, PISO-.03), (ANCHO/2, L, PISO-.03), (-ANCHO/2, L, PISO-.03), 2, 8, B, (0, 0, -1))
    for s in (1, -1): P.chapa((s*ANCHO/2, -L, PISO-.03), (s*ANCHO/2, L, PISO-.03), (s*ANCHO/2, L, PISO), (s*ANCHO/2, -L, PISO), 1, 1, G, (s, 0, 0))
    if lv == 0:
        for i in range(1, 8): y = -L+LARGO*i/8; P.box((-ANCHO/2+.01, y-.007, PISO-.01), (ANCHO/2-.01, y+.007, PISO+.0015), 'negro', 0)          # juntas de las chapas

def bastidor(P):
    lv = P.lv; d2 = lv < 2; d1 = lv == 0; L = LARGO/2
    for s in (1, -1):
        X = lambda x: s*x
        P.chapa((X(SX), -L, ZS), (X(SX), L, ZS), (X(SX), L, SB), (X(SX), -L, SB), 22, 2, '@lado', (s, 0, 0)); P.chapa((X(SX-.014), -L, ZS), (X(SX-.014), L, ZS), (X(SX-.014), L, SB), (X(SX-.014), -L, SB), 2, 1, B, (-s, 0, 0))
        P.box((X(SX-.10), -L, SB-.018), (X(SX+.055), L, SB), G, .004)
        for y in (-2.72, 2.72, -L+.05, L-.05) if d2 else (): P.box((X(SX), y-.007, SB), (X(SX+.052), y+.007, ZS), G, 0)
        for q in AR if d2 else ():                                                         # argollas de amarre
            P.box((X(SX-.002), q-.022, 1.09), (X(SX+.058), q+.022, ZS+.001), G, .004)
            if d1: P.tube([(X(SX+.045+.006*sin(a)), q+.058*cos(a), 1.055+.058*sin(a)) for a in np.linspace(0, 2*pi, 13)], .010, 5, 'hierro')
            else: P.cyl((X(SX+.035), q, 1.055), (X(SX+.05), q, 1.055), .06, 10, 'hierro')
        # vientre: alma, ala inferior, larguerillo y cartelas que lo unen al larguero
        q = lambda a: s*a; vi = [(X(BX), q(a), z) for a, z in VIENTRE]; P.chapa(*vi, 6, 2, '@lado', (s, 0, 0)); P.chapa(*[(X(BX-.012), y, z) for _, y, z in vi], 1, 1, B, (-s, 0, 0))
        for (a, za), (b, zb) in zip(VIENTRE, VIENTRE[1:]): P.viga((X(BX), q(a), za), (X(BX), q(b), zb), .15, .018, (0, 0, 1), G, .003)
        for a, b in ((-1.30, -.42), (.42, 1.25)) if d2 else (): P.box((X(BX), min(q(a), q(b)), .775), (X(BX+.06), max(q(a), q(b)), .855), G, .004)
        for a in (-1.62, -.98, -.30, .36, 1.10) if d2 else (): P.prism([(X(BX), .60), (X(BX+.05), .60), (X(SX+.03), SB-.018), (X(BX), SB-.018)], 'y', q(a)-.007, q(a)+.007, G)
        for a, b, z0, z1 in (tex.TABLA, tex.MTAB):                                         # carteles de carga
            y0, y1 = sorted((q(a), q(b))); P.box((X(SX+.006), y0, z0), (X(SX+.060), y1, z1-.021), G, .003); P.chapa((X(SX+.0615), y0, z1-.021), (X(SX+.0615), y1, z1-.021), (X(SX+.0615), y1, z0), (X(SX+.0615), y0, z0), 1, 1, '@lado', (s, 0, 0))
        # volante del freno, ganchos de arrastre y tarjetero
        y = q(1.60); x = SX+.03; zv = .775; P.tube([(X(x), y+.165*cos(a), zv+.165*sin(a)) for a in np.linspace(0, 2*pi, (25, 13, 9)[lv])], .015, 6, 'amarillo'); P.cyl((X(BX-.1), y, zv), (X(x+.02), y, zv), .028, 10, 'amarillo')
        for k in range(3 if d2 else 0): a = pi/2+k*2*pi/3; P.viga((X(x), y, zv), (X(x), y+.16*cos(a), zv+.16*sin(a)), .028, .012, (1, 0, 0), 'amarillo', 0)
        for y in (-4.72, 4.72):
            P.box((X(SX-.045), y-.055, .80), (X(SX-.010), y+.055, SB-.018), 'amarillo', .006)
            if d2: P.tube([(X(SX-.028), y-.11, .835), (X(SX-.028), y-.10, .79), (X(SX-.028), y-.05, .765), (X(SX-.028), y+.05, .765), (X(SX-.028), y+.10, .79), (X(SX-.028), y+.11, .835)], .019, 7, 'amarillo', bend=.03)
        y = q(-3.74); P.box((X(SX-.06), y-.16, .635), (X(SX-.035), y+.16, SB-.03), 'crema', .004)
        for i in range(4 if d1 else 0): P.box((X(SX-.04), y-.155, .70+.052*i), (X(SX-.031), y+.155, .706+.052*i), 'crema', 0)
        if d2:                                                                               # mandos del freno: placa del cambiador y tiradores
            y = q(-1.78); P.box((X(SX-.10), y-.10, .56), (X(SX-.085), y+.10, .72), 'crema', .003); P.viga((X(SX-.075), y, .60), (X(SX-.075), y+.09, .70), .022, .012, (s, 0, 0), 'farol', 0)
            for a, c in ((-.42, 'amarillo'), (.0, 'amarillo'), (.12, 'amarillo')): P.viga((X(BX+.09), q(a), .60), (X(BX+.09), q(a)+.02, .49), .022, .012, (s, 0, 0), c, 0)
        # viga central
        P.box((X(.15), -LB+.1, .85), (X(.24), LB-.1, PISO-.03), B, 0); P.prism([(-1.75, .86), (-1.35, .60), (1.35, .60), (1.75, .86)], 'x', X(.17), X(.22), B)
    for y in (-LB+.25, -4.75, -2.5, -1.55, -.75, 0, .75, 1.40, 2.5, 4.75, LB-.25) if d2 else (-1.5, 1.4): z = .62 if abs(y) < 1.45 else .92; P.box((-SX+.015, y-.045, z), (SX-.015, y+.045, PISO-.03), B, .004) if z > .9 else P.box((-BX+.01, y-.045, z), (BX-.01, y+.045, PISO-.03), B, .004)
    for y in (-YB, YB): P.box((-SX+.015, y-.24, .90), (SX-.015, y+.24, PISO-.03), B, .01); P.cyl((0, y, .84), (0, y, .92), .20, 14, B)
    # equipo de freno
    P.cyl((-.72, -.95, .66), (-.72, -.10, .66), .17, 18, B, bev=.03 if d1 else 0); P.cyl((.70, -.75, .66), (.70, -.20, .66), .18, 18, B, bev=.02 if d1 else 0); P.cyl((.70, -.2, .66), (.70, .45, .66), .03, 8, 'acero')
    if d2:
        P.viga((-.30, .45, .64), (.95, .45, .64), .09, .025, (0, 0, 1), B); P.box((-.88, .15, .52), (-.54, .48, .76), B, .02)
        for e in (1, -1): P.cyl((.25*e, .45*e, .62), (.25*e, 1.80*e, .60), .018, 6, B); P.tube([(e*.55, -LB+.05, .90), (e*.55, -2.3, .90), (e*.36, -1.5, .84), (e*.36, 1.5, .84), (e*.55, 2.3, .90), (e*.55, LB-.05, .90)], .02, 6, B, bend=.15)

def extremo(P):
    """un extremo completo, dibujado hacia -Y"""
    lv = P.lv; d2 = lv < 2; d1 = lv == 0; Y = -LB; T = TOPES/2; Yi = -LARGO/2
    P.box((-SX, Y-.012, .86), (SX, Y+.05, PISO-.002), G, .008); P.box((-SX+.01, Y+.04, 1.17), (SX-.01, Yi, PISO-.001), G, 0)
    for s in (1, -1):
        for x in (.68, SX+.004): P.prism([(Yi, .885), (Yi, PISO-.012), (Y-.42, PISO-.012), (Y-.42, 1.10), (Y-.30, 1.055)] if x > 1 else [(Y, .885), (Y, PISO-.012), (Y-.42, PISO-.012), (Y-.42, 1.10)], 'x', s*(x-.009), s*(x+.009), G)      # cartelas sobre los topes
        P.box((s*.665, Y-.43, PISO-.014), (s*(SX+.055), Y, PISO+.004), G, .003); P.box((s*(SX-.08), Yi-.03, .86), (s*(SX+.02), Yi+.012, PISO), G, .004)
        x = .975*s; z = 1.06; k = .165                                                     # tope
        P.box((x-.19, Y-.03, z-.17), (x+.19, Y-.01, z+.12), G, .005); P.cyl((x, Y-.02, z), (x, Y-.30, z), .115, 20, B, bev=.012 if d1 else 0); P.cyl((x, Y-.28, z), (x, -T+.05, z), .085, 18, 'grasa')
        P.lathe((x, -T+.06, z), (0, -1, 0), ([(.10, 0), (.215, .008), (.225, .022), (.222, .045), (.12, .058), (0, .06)], [(.10, 0), (.225, .02), (.20, .05), (0, .06)], [(.10, 0), (.225, .02), (0, .06)])[lv], (24, 24, 20)[lv], G)
        if d2:
            P.tube([(s*(SX-.10), Y-.02, .90), (s*(SX-.10), Y-.20, .87), (s*(SX-.30), Y-.20, .87), (s*(SX-.30), Y-.02, .90)], .012, 6, G, bend=.05) if d1 else None
            for k, sg in ((.33, 1), (.52, -1)):                                            # mangas de freno
                x_ = k*s; P.cyl((x_, Y, .95), (x_, Y-.14, .93), .028, 8, 'hierro'); P.tube([(x_, Y-.12, .93), (x_, Y-.26, .86), (x_+.03*sg, Y-.28, .58), (x_+.10*sg, Y-.18, .43), (x_+.15*sg, Y-.06, .52)], .025, 8, 'goma', bend=.12); None if lv else P.box((x_-.012, Y-.10, .97), (x_+.012, Y-.02, 1.06), 'farol' if k < .4 else 'amarillo', .003)
    # estribo de maniobra, en una sola esquina
    if d2: P.box((SX-.03, Y-.10, .42), (SX+.012, Y-.02, .90), G, .004); P.box((SX-.34, Y-.10, .42), (SX-.30, Y-.02, .90), G, .004); P.box((SX-.38, Y-.24, .415), (SX+.02, Y+.0, .437), G, .003)
    # enganche
    P.box((-.16, Y-.03, .93), (.16, Y, 1.19), G, .006); P.box((-.045, Y-.24, .99), (.045, Y, 1.12), 'hierro', .012); P.tube([(0, Y-.20, 1.08), (0, Y-.34, 1.13), (0, Y-.42, 1.09), (0, Y-.42, 1.01), (0, Y-.34, .98)], .034, 8, 'hierro', bend=.04)
    if d2:
        for x in (-.075, .075): P.box((x-.012, Y-.28, .78), (x+.012, Y-.20, 1.07), 'hierro', .005)
        P.cyl((-.10, Y-.24, .79), (.10, Y-.24, .79), .025, 8, 'hierro'); P.cyl((0, Y-.24, .86), (0, Y-.24, .50), .021, 8, 'hierro'); P.cyl((-.10, Y-.24, .64), (.10, Y-.24, .64), .02, 8, 'hierro') if d1 else None; P.tube([(-.06, Y-.24, .58), (-.07, Y-.24, .42), (0, Y-.24, .37), (.07, Y-.24, .42), (.06, Y-.24, .58)], .02, 7, 'hierro', bend=.05, seg=3)
    # testero de chapa, levantado: cara interior lagrimada y refuerzos por fuera
    z0, z1 = PISO+.012, PISO+TESTERO; w = 1.46
    P.chapa((-w, Yi, z0), (w, Yi, z0), (w, Yi, z1), (-w, Yi, z1), 6, 2, '@int', (0, 1, 0)); P.chapa((-w, Yi-.012, z0), (w, Yi-.012, z0), (w, Yi-.012, z1), (-w, Yi-.012, z1), 4, 2, G, (0, -1, 0)); P.box((-w, Yi-.0125, z1-.02), (w, Yi+.0005, z1+.001), G, 0)
    for s in (1, -1): P.box((s*(w-.014), Yi-.125, z0), (s*(w+.002), Yi+.0005, z1), G, 0)
    P.box((-w, Yi-.115, z1-.145), (w, Yi-.012, z1-.002), G, .006); P.chapa((-w, Yi-.117, z1-.144), (w, Yi-.117, z1-.144), (w, Yi-.117, z1-.004), (-w, Yi-.117, z1-.004), 1, 1, '#uv', (0, -1, 0), [(*tex.uv_rect(tex.TEST, a, b), 0) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])
    P.box((-w, Yi-.10, z0+.05), (w, Yi-.012, z0+.17), G, .006)
    for x in (-1.36, -1.05, -.70, -.35, 0, .35, .70, 1.05, 1.36) if d2 else (-1.36, -.45, .45, 1.36): P.box((x-.035, Yi-.108, z0+.0), (x+.035, Yi-.012, z1-.14), G, .004)
    for s in (1, -1):
        P.cyl((s*(w-.045), Yi-.10, z1-.18), (s*(w-.045), Y-.31, PISO-.07), .021, 8, G) if d2 else P.viga((s*(w-.045), Yi-.10, z1-.18), (s*(w-.045), Y-.31, PISO-.05), .04, .04, (1, 0, 0), G, 0)          # tornapunta
        if d2:
            P.box((s*(w-.07), Y-.35, PISO-.09), (s*(w-.02), Y-.27, PISO+.005), 'hierro', .005); P.tube([(s*(w-.02), Yi-.125, z1-.05), (s*(w-.02), Yi-.19, z1-.05), (s*(w-.02), Yi-.19, z1-.24), (s*(w-.02), Yi-.125, z1-.24)], .012, 6, 'amarillo', bend=.03)
            for x in (.45, 1.15) if d1 else (): P.cyl((s*x-.09, Yi-.05, PISO+.008), (s*x+.09, Yi-.05, PISO+.008), .026, 10, 'hierro')     # bisagras

# ================= BOGIE DE LARGUERO CURVO Y MUELLES HELICOIDALES (origen en el pivote, a la altura de los ejes) =================
LAR = [(-1.52, .725, .655), (-.62, .725, .635), (-.46, .665, .555), (-.30, .565, .455), (-.15, .495, .385), (0, .475, .365)]; LAR += [(-y, a, b) for y, a, b in LAR[-2::-1]]      # y, canto alto, canto bajo
def bogie(P):
    lv = P.lv; d2 = lv < 2; d1 = lv == 0; la = LAR if d2 else [LAR[i] for i in (0, 1, 4, 6, 9, 10)]
    for s in (1, -1):
        P.prism([(y, b) for y, _, b in la]+[(y, a) for y, a, _ in la[::-1]], 'x', s*1.095, s*1.115, B)
        for (y0, a0, b0), (y1, a1, b1) in zip(la, la[1:]):
            P.viga((s*1.11, y0, b0), (s*1.11, y1, b1), .15, .018, (0, 0, 1), B, 0)
            if d2: P.viga((s*1.11, y0, a0), (s*1.11, y1, a1), .15, .018, (0, 0, 1), B, 0)
        if d2:
            P.box((s*1.04, -.60, .705), (s*1.17, .60, .725), B, 0); P.box((s*1.09, -.56, .56), (s*1.10, .56, .71), B, 0)
            for y in (-.18, 0, .18): P.box((s*1.10, y-.007, .49), (s*1.17, y+.007, .71), B, 0)
        P.box((s*.70, -.15, .74), (s*1.0, .15, .845), B, .012)                               # apoyo lateral
        for y in (-EMPATE/2, EMPATE/2):
            P.box((s*1.03, y-.145, .27), (s*1.20, y+.145, .605), B, .025); P.box((s*1.19, y-.10, RR-.11), (s*1.235, y+.10, RR+.10), B, .012)                                  # caja de grasa
            P.prism([(y-.36, .235), (y-.22, .175), (y+.22, .175), (y+.36, .235), (y+.46, .255), (y+.46, .285), (y-.46, .285), (y-.46, .255)], 'x', s*1.05, s*1.22, B)                     # alas de los muelles
            if d1:
                for a in (-1, 1):
                    for b in (-1, 1): P.bolt((s*1.235, y+a*.075, RR+b*.075), (s, 0, 0), .014, 'hierro')
            for k in (1, -1):
                yy = y+k*.31
                if d1: P.coil((s*1.135, yy, .285), (s*1.135, yy, .53), .086, .0175, 4, 'muelle', seg=10, n=5); P.cyl((s*1.135, yy, .285), (s*1.135, yy, .53), .05, 8, 'negro')
                else: P.cyl((s*1.135, yy, .285), (s*1.135, yy, .53), .095, 10, 'muelle')
                if d2: P.prism([(yy-.105, .53), (yy+.105, .53), (yy+.105, .56), (yy-k*.02+.07, .65), (yy-k*.02-.07, .65), (yy-.105, .56)], 'x', s*1.05, s*1.21, B)
                if d2:                                                                       # zapatas y su timoneria
                    y_ = y+k*(RR+.03); P.box((s*.79, min(y_, y_+k*.05), RR-.16), (s*.88, max(y_, y_+k*.05), RR+.16), 'zapata', .006); P.viga((s*.835, y_+k*.05, RR), (s*.835, y_+k*.10, .72), .05, .03, (s, 0, 0), B, 0); P.box((s*.76, min(y_+k*.05, y_+k*.12), RR-.09), (s*.91, max(y_+k*.05, y_+k*.12), RR+.09), B, .01)
            if d2: P.cyl((s*1.135, y, .60), (s*1.135, y, .73), .035, 8, 'hierro'); P.tube([(s*1.12, y-.09, .60), (s*1.20, y-.09, .69), (s*1.20, y+.09, .69), (s*1.12, y+.09, .60)], .012, 5, 'hierro', bend=.03) if d1 else None
    P.box((-1.095, -.26, .47), (1.095, .26, .72), B, .02); P.cyl((0, 0, .70), (0, 0, .84), .24, 18, B)
    for e in (1, -1):
        P.box((-1.095, e*1.46-.03, .655), (1.095, e*1.46+.03, .72), B, .006)
        if d2:
            for k in (.38, 1.42): P.cyl((-.80, e*k, RR-.02), (.80, e*k, RR-.02), .026, 8, B)
            P.viga((0, e*.28, .48), (0, e*1.40, .48), .05, .03, (0, 0, 1), B, .003)

# ================= MONTAJE =================
mm1 = co.cargar('modelo_mm1', os.path.join(co.RAIZ, 'vagones/renfe_mm1/fuente/modelo.py')); animar = co.cargar('modelo_tt5', os.path.join(co.RAIZ, 'vagones/renfe_tt5/fuente/modelo.py')).animar
def montar(lv, mat):
    sc = bpy.context.scene; antes = set(bpy.data.objects); root = co.nodo('Renfe_PMM'); root.empty_display_size = 2; ob = lambda P, n: co.objeto(P, n, mat, tex)
    P = P3(lv); piso(P); bastidor(P); caja = ob(P, 'Caja'); P = P3(lv); extremo(P); P.M = ROT; extremo(P); det = ob(P, 'Detalles')
    ca = co.nodo('Carga', root, (0, 0, PISO)); ca.empty_display_size = .5          # aqui se cuelga la carga, sobre el piso
    for o in (caja, det): o.parent = root
    P = P3(lv); P.M = Matrix.Translation((0, 0, -RR)); bogie(P); b1 = ob(P, 'Bogie_1'); b2 = bpy.data.objects.new('Bogie_2', b1.data); sc.collection.objects.link(b2)
    b1.location = (0, -YB, RR); b2.location = (0, YB, RR); b2.rotation_euler = (0, 0, pi); P = P3(lv); mm1.eje(P); e0 = ob(P, 'Eje_1'); ejes = [e0]
    for i in (2, 3, 4): e = bpy.data.objects.new(f'Eje_{i}', e0.data); sc.collection.objects.link(e); ejes.append(e)
    for b in (b1, b2): b.parent = root
    for e, b, y in zip(ejes, (b1, b1, b2, b2), (-EMPATE/2, EMPATE/2, EMPATE/2, -EMPATE/2)): e.parent = b; e.location = (0, y, 0)
    objs = [o for o in bpy.data.objects if o not in antes]; co.tt4.oclusion(objs, None)
    if lv == 0:
        sc.render.fps = 30; sc.frame_end = 31
        for i, e in enumerate(ejes): animar(e, 'Ruedas_avance', [(t, (1 if i < 2 else -1)*2*pi*(t-1)/30) for t in range(1, 32, 5)], 0)
    return co.nivel(objs, f'LOD{lv}', lv)
def main():
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); mat = co.material(SAL, 'PMM')
    for lv in (0, 1, 2):
        c = montar(lv, mat); co.mitad() if lv else None; co.exportar(c, f'{SAL}/Renfe_PMM_LOD{lv}.glb', lv == 0)
    co.guardar_blend(SAL+'/Renfe_PMM.blend', ('LOD1', 'LOD2')); print('s', round(time.time()-t0, 1))
if __name__ == '__main__': main()
