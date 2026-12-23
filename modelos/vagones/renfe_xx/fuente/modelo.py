"""Vagon abierto Renfe XX de cuatro puertas (Ealos): geometria en tres niveles de detalle, UV, oclusion, carga de troncos y exportacion.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, extremo 1 hacia -Y, Z = 0 en la cabeza del carril."""
import bpy, os, sys, math, time, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida')
sys.path.insert(0, os.path.join(AQUI, '../../renfe_mm1/fuente'))                        # pintura, material y exportacion, de la MM1
import comun as co; from mathutils import Vector as V, Matrix
tex = co.cargar('texturas_xx', AQUI+'/texturas.py'); P3 = co.P3; sin, cos, pi = math.sin, math.cos, math.pi; ROT = Matrix.Rotation(pi, 4, 'Z')

# ---- medidas de la ficha de Renfe
TOPES, PIVOTES, ALTO, PISO, LARGO, ANCHO = 14.04, 9.0, 3.24, 1.23, 12.80, 2.76
# ---- medidas tomadas del plano y las fotos, o supuestas (ver README)
EMPATE, RR = 2.0, co.tt4.RR                     # bogie y ruedas de la TT4 (Y-21 los dos)
YB = PIVOTES/2; XI, YI = ANCHO/2, LARGO/2; XE, YE = XI+.012, YI+.02      # caras interior y exterior de la chapa
S0, XP, YT = 1.0, 1.465, 6.47                   # canto inferior del larguero, cara de los montantes, cara de la traviesa
PU = (3.10, 5.30); PC_ = sum(PU)/2              # montantes de cada par de puertas y su centro
CART = [-2.067+1.0335*i for i in range(5)]      # cartelas del pano central

def anillo(p):
    """cierra un bucle para tube(), con la junta a mitad de un tramo recto"""
    m = (V(p[0])+V(p[-1]))/2; return [m]+list(p)+[m]

def caja(P):
    lv = P.lv; d2 = lv < 2; d1 = lv == 0; zt = ALTO-.105
    for s in (1, -1):
        P.chapa((s*XE, -YE, PISO-.01), (s*XE, YE, PISO-.01), (s*XE, YE, zt+.01), (s*XE, -YE, zt+.01), 48, 7, '@lado', (s, 0, 0))
        P.chapa((s*XI, -YI, PISO), (s*XI, YI, PISO), (s*XI, YI, zt+.01), (s*XI, -YI, zt+.01), 40, 7, '@int', (-s, 0, 0))
        P.box((s*(XI-.002), -YE-.075, zt), (s*(XP+.012), YE+.075, ALTO), '@rojo', .010)                             # cordon superior
        for y in CART: P.prism([(s*(XE-.002), 1.89), (s*(XE-.002), 1.03), (s*(XE+.028), 1.03), (s*(XP+.005), 1.20)], 'y', y-.006, y+.006, '@rojo')
        for e in (1, -1):
            P.box((s*(XE-.03), e*(YE-.085), PISO), (s*XP, e*(YE+.045), zt+.01), '@rojo', .006)                  # montante de esquina
            for y in PU+(YE-.02,):                                                                            # montantes, con su chapa en punta
                y *= e
                if abs(y) < 6: P.box((s*(XE-.002), y-.030, S0), (s*(XP-.012), y+.030, zt+.01), '@rojo', .004)
                P.prism([(y-.055, 1.03), (y+.055, 1.03), (y+.055, 1.86), (y+.022, 1.95), (y-.022, 1.95), (y-.055, 1.86)], 'x', s*(XP-.014), s*(XP+.006), '@rojo', .003 if d1 else 0)
            for k in (1, -1):                                                                                 # hojas de la puerta
                ya, yb = sorted((e*PC_+k*.026, e*PC_+k*1.055)); za, zb = PISO+.035, zt-.025; x = XE+.016
                P.box((s*XE, ya, za), (s*(x-.001), yb, zb), '@rojo', .003); P.chapa((s*x, ya+.004, za+.004), (s*x, yb-.004, za+.004), (s*x, yb-.004, zb-.004), (s*x, ya+.004, zb-.004), 6, 7, '@lado', (s, 0, 0))
                if d2: L = co.geo.roundpoly([(ya+.055, za+.055), (yb-.055, za+.055), (yb-.055, zb-.055), (ya+.055, zb-.055)], .13, (4, 2)[lv]); P.tube(anillo([(s*(x+.001), a, b) for a, b in L]), .021, 6, '@rojo')      # nervio embutido
                yh = e*PC_+k*1.075
                for z in (1.50, 2.86) if d2 else ():                                                          # bisagras
                    P.box((s*(x-.004), min(yh, yh-k*.13), z-.035), (s*(x+.022), max(yh, yh-k*.13), z+.035), '@rojo', .004)
                    P.cyl((s*(XP+.004), yh, z-.07), (s*(XP+.004), yh, z+.07), .019, 8, '@rojo'); P.box((s*(XE+.02), yh-.022, z-.05), (s*(XP+.012), yh+.022, z-.025), '@rojo', .003) if d1 else None
            # cierre: tapajuntas, barra giratoria con sus guias y palanca
            y = e*PC_; P.box((s*(XE+.010), y-.032, PISO+.02), (s*(XE+.030), y+.032, zt), '@rojo', .003); P.cyl((s*(XE+.050), y, 1.07), (s*(XE+.050), y, zt+.03), .018, 8, '@rojo')
            if d2:
                for z in (1.10, 1.30, 2.0, 2.45, 3.08) if d1 else (1.10, 3.08): P.box((s*(XE+.02), y-.032, z-.03), (s*(XE+.076), y+.032, z+.03), '@rojo', .006)
                P.viga((s*(XE+.055), y, 1.36), (s*(XE+.075), y+.30, 1.29), .045, .02, (s, 0, 0), '@rojo', .004); P.box((s*(XE+.016), y+.24, 1.24), (s*(XE+.06), y+.29, 1.33), '@rojo', .004)
        if d2: P.box((s*XE, s*-5.74, 1.24), (s*(XE+.045), s*-5.42, 1.52), '@rojo', .008); P.box((s*(XE+.043), s*-5.76, 1.50), (s*(XE+.060), s*-5.40, 1.53), '@rojo', .003)      # cajetin de documentos
    for e in (1, -1):
        q = [(-XE, PISO-.01), (XE, PISO-.01), (XE, zt+.01), (-XE, zt+.01)]
        P.chapa(*[(x, e*YE, z) for x, z in q], 10, 7, '#uv', (0, e, 0), [(*tex.uv_frente(x, z, e), 0) for x, z in q])
        P.chapa((-XI, e*YI, PISO), (XI, e*YI, PISO), (XI, e*YI, zt+.01), (-XI, e*YI, zt+.01), 10, 7, '@int', (0, -e, 0))
        P.box((-XP-.006, e*(YI-.002), zt+.002), (XP+.006, e*(YE+.073), ALTO-.002), '@rojo', .008)
        for x in (-.47, .47):
            P.prism([(e*(YE-.002), 1.90), (e*(YE-.002), PISO), (e*(YE+.14), PISO)], 'x', x-.007, x+.007, '@rojo'); P.prism([(e*(YE-.002), 2.80), (e*(YE-.002), zt+.01), (e*(YE+.07), zt+.01)], 'x', x-.007, x+.007, '@rojo')
        for s in (1, -1): P.box((s*(XE-.10), e*YE, PISO), (s*(XE-.02), e*(YE+.041), zt+.01), '@rojo', .005)
        if d2:                                                                                                # asidero en una esquina y ganchos del toldo
            x = -e*1.22; P.tube([(x, e*(YE+.01), 2.78), (x, e*(YE+.10), 2.78), (x, e*(YE+.10), 1.42), (x, e*(YE+.01), 1.42)], .014, 7, '@rojo', bend=.05)
            for x in (-.85, 0, .85) if d1 else (): P.tube([(x, e*YE, 2.22), (x, e*(YE+.05), 2.20), (x, e*(YE+.05), 2.27)], .009, 5, '@rojo', bend=.02, seg=2)
    # piso de chapa ondulada: ondas a lo largo
    n = (23, 11, 1)[lv]; a = ANCHO/n
    for i in range(n):
        x = -XI+i*a
        if lv == 2: P.chapa((x, -YI, PISO), (x+a, -YI, PISO), (x+a, YI, PISO), (x, YI, PISO), 1, 1, '@int', (0, 0, 1)); continue
        pf = [(0, 0), (.55, 0), (.65, -.020), (.90, -.020), (1, 0)]
        for (u0, h0), (u1, h1) in zip(pf, pf[1:]): P.chapa((x+u0*a, -YI, PISO+h0), (x+u1*a, -YI, PISO+h1), (x+u1*a, YI, PISO+h1), (x+u0*a, YI, PISO+h0), 5, 1, '@int', (0, 0, 1))
    P.chapa((-XE, -YE, PISO-.03), (XE, -YE, PISO-.03), (XE, YE, PISO-.03), (-XE, YE, PISO-.03), 14, 4, '@sucio', (0, 0, -1))

def bastidor(P):
    lv = P.lv; d2 = lv < 2; d1 = lv == 0
    for s in (1, -1):
        x = XE+.004; P.chapa((s*x, -YE, PISO-.008), (s*x, YE, PISO-.008), (s*x, YE, S0), (s*x, -YE, S0), 50, 2, '@lado', (s, 0, 0)); P.box((s*(x-.014), -YE, S0), (s*(x-.001), YE, PISO-.008), '@rojo', 0); P.box((s*(x-.10), -YE, S0-.001), (s*(x+.006), YE, S0+.014), '@rojo', .003)
        P.box((s*.15, -YT+.1, .97), (s*.23, YT-.1, PISO-.03), '@sucio', 0)                                     # larguero central
        for e in (1, -1):
            P.box((s*(XE-.03), e*(YE-.085), S0), (s*(XP-.001), e*(YE+.044), PISO+.002), '@rojo', .006)      # pie del montante de esquina
            y = e*5.86; P.prism([(s*(x-.01), S0+.13), (s*(x+.085), S0-.01), (s*(x+.085), S0-.06), (s*(x-.01), S0-.06)], 'y', y-.09, y+.09, '@rojo', .004 if d1 else 0)      # gancho de arrastre
            g = [(y-.055, .97), (y+.055, .97), (y+.04, .88), (y+.075, .80), (y+.03, .765), (y, .80), (y-.03, .765), (y-.075, .80), (y-.04, .88)]; P.prism(g, 'x', s*(x+.05), s*(x+.078), 'amarillo', .004 if d1 else 0)
            for y in (5.52, 3.18) if d2 else (): P.tube([(s*(x-.01), e*y-.07, S0+.01), (s*(x+.02), e*y-.07, S0-.09), (s*(x+.02), e*y+.07, S0-.09), (s*(x-.01), e*y+.07, S0+.01)], .013, 6, '@rojo', bend=.03)
        if d1:
            for y in CART+[-PU[1], -PU[0], PU[0], PU[1]]: P.tube([(s*x, y+.05, 1.15), (s*(x+.05), y+.07, 1.13), (s*(x+.05), y+.07, 1.06), (s*(x+.02), y+.07, 1.05)], .009, 5, 'hierro', bend=.02, seg=2)      # ganchos de la red
        # volante amarillo del freno de estacionamiento, junto al bogie 1
        y, z = -2.45, .93; c = V((s*(XP+.045), y, z)); r = .20
        P.tube(anillo([c+V((0, r*cos(a), r*sin(a))) for a in [2*pi*i/(20, 12, 7)[lv] for i in range((20, 12, 7)[lv])]]), .014, 7, 'amarillo'); P.cyl((s*(XE-.35), y, z), (s*(XP+.06), y, z), .020, 8, 'hierro')
        for i in range(5) if d2 else (): a = 2*pi*i/5+.3; P.viga(c, c+V((0, r*cos(a), r*sin(a))), .022, .012, (s, 0, 0), 'amarillo', .002)
        P.box((s*(XE-.12), y-.06, z-.07), (s*(XE-.02), y+.06, S0+.02), '@sucio', .006)
        # cambio vacio-cargado y mando de aislamiento, colgados del larguero
        for y0 in (.10, .62) if d2 else (.10,): P.box((s*(x-.04), y0, .80), (s*(x-.015), y0+.17, S0+.01), '@rojo', .005); P.viga((s*(x-.01), y0+.085, .92), (s*(x+.01), y0+.045, .74), .035, .014, (s, 0, 0), 'amarillo' if y0 < .5 else 'naranja', .003)
        if d2: P.cyl((s*.2, .185, .90), (s*(x-.02), .185, .90), .016, 6, 'hierro')
    for y in (-YB, YB): P.box((-XE+.01, y-.24, .97), (XE-.01, y+.24, PISO-.03), '@sucio', .01); P.cyl((0, y, .84), (0, y, 1.0), .19, 14, '@sucio')
    for y in CART+[-6.0, -3.15, 3.15, 6.0] if d2 else (-2.07, 0, 2.07): P.box((-XE+.01, y-.045, 1.02), (XE-.01, y+.045, PISO-.03), '@sucio', .004)
    # freno: deposito, cilindro, timoneria y tuberia
    P.cyl((-.95, 1.25, .84), (-.05, 1.25, .84), .165, 20, '@rojo', bev=.03); P.cyl((.42, -.95, .86), (.42, -.40, .86), .150, 18, '@sucio', bev=.02); P.cyl((.42, -.40, .86), (.42, .1, .86), .025, 8, 'acero')
    P.box((-.30, -.62, .80), (.02, -.28, 1.05), '@sucio', .02)
    if d2:
        for x in (-.75, -.25): P.box((x-.03, 1.13, .90), (x+.03, 1.37, 1.20), '@sucio', .004)
        for e in (1, -1): P.viga((0, e*.7, .83), (0, e*3.0, .62), .06, .03, (0, 0, 1), '@sucio', .004)
        P.viga((.55, .1, .86), (-.35, .1, .86), .09, .025, (0, 0, 1), '@sucio', .004); P.tube([(.62, -6.2, .98), (.62, -3.3, .93), (.88, -2.8, .92), (.88, 2.8, .92), (.62, 3.3, .93), (.62, 6.2, .98)], .022, 7, '@sucio', bend=.2)

def extremo(P):
    """un extremo completo, dibujado hacia -Y"""
    lv = P.lv; d2 = lv < 2; d1 = lv == 0; yt = -YT; yb = -TOPES/2
    P.box((-XE+.032, yt, .90), (XE-.032, yt+.10, PISO+.003), '@rojo', .010)    # traviesa
    for s in (1, -1):                                                   # topes
        x = .975*s; z = 1.06
        P.box((x-.20, yt-.022, z-.155), (x+.20, yt+.004, z+.155), '@rojo', .006); P.cyl((x, yt, z), (x, yt-.34, z), .135, 20, '@rojo', bev=.01 if d1 else 0)
        P.cyl((x, yt-.32, z), (x, yb+.055, z), .105, 18, 'grasa'); P.lathe((x, yb+.07, z), (0, -1, 0), [(.12, -.03), (.225, 0), (.23, .025), (.215, .043), (.12, .058), (0, .07)], 24, '@rojo'); P.lathe((x, yb+.0695, z), (0, -1, 0), [(.19, .0475), (.12, .059), (0, .0695)], 24, 'tope', False)
        if d1:
            for a in (-1, 1):
                for b in (-1, 1): P.bolt((x+a*.165, yt-.022, z+b*.12), (0, -1, 0), .018, 'hierro')
        P.tube([(1.18*s, yt+.03, .92), (1.18*s, yt-.10, .80), (.80*s, yt-.10, .80), (.80*s, yt+.03, .92)], .012, 6, '@rojo', bend=.04) if d2 else None      # asidero bajo el tope
        if d2:
            for k, sg in ((.36, 1), (.56, -1)):                         # mangas de freno
                x_ = k*s; P.cyl((x_, yt+.02, .90), (x_, yt-.12, .88), .028, 8, 'hierro'); P.tube([(x_, yt-.10, .88), (x_, yt-.22, .80), (x_+.03*sg, yt-.24, .55), (x_+.10*sg, yt-.14, .42), (x_+.15*sg, yt-.02, .52)], .024, 8, 'goma', bend=.12)
                P.box((x_-.012, yt-.08, .92), (x_+.012, yt, 1.02), 'naranja' if k < .5 else '@rojo', .003)
    # estribo de maniobra bajo el asidero
    for x in (1.02, 1.34): P.tube([(x, yt+.04, .92), (x, yt+.02, .46)], .016, 7, '@rojo')
    P.box((.98, yt-.10, .44), (1.38, yt+.10, .462), '@sucio', .003)
    P.box((-.09, yt-.24, 1.0), (.09, yt+.01, 1.12), 'hierro', .015); P.tube([(0, yt-.20, 1.08), (0, yt-.34, 1.13), (0, yt-.42, 1.09), (0, yt-.42, 1.01), (0, yt-.34, .98)], .034, 8, 'hierro', bend=.04)       # enganche
    if d2:
        for x in (-.075, .075): P.box((x-.012, yt-.28, .78), (x+.012, yt-.20, 1.07), 'hierro', .006)
        y = yt-.24; P.cyl((-.10, y, .79), (.10, y, .79), .025, 8, 'hierro'); P.cyl((0, y, .86), (0, y, .50), .021, 8, 'hierro'); P.cyl((-.10, y, .64), (.10, y, .64), .02, 8, 'hierro')
        P.tube([(-.06, y, .58), (-.07, y, .42), (0, y, .37), (.07, y, .42), (.06, y, .58)], .02, 7, 'hierro', bend=.05, seg=3)

# ================= TRONCOS =================
YM = YI-.03; ZB0 = 2.74                          # semilargo util y altura de la primera hilera que se modela (debajo no se ve nada)
def cima(y): return 3.44+.06*sin(1.1*y+.6)+.05*sin(2.7*y+2)-.20*max(0, (abs(y)-5.2)/1.2)      # altura del monton, algo por encima del borde
def apilar():
    """apila los troncos vistos de punta: cada uno cae en el hueco mas bajo que dejan otros dos. Devuelve y, z, radio y profundidad"""
    rng = np.random.default_rng(12); C = []; y = -YM
    radio = lambda: float(np.clip(rng.lognormal(math.log(.082), .25), .055, .135))
    while True:
        r = radio()
        if y+2*r > YM: break
        C.append((y+r, ZB0+rng.uniform(0, .10), r)); y += 2*r+.004
    while True:
        r = radio(); A = np.array(C); best = None; act = A[A[:, 1] > A[:, 1].max()-1.2]
        for i in range(len(act)):
            for j in range(len(act)):
                a, b = act[i], act[j]
                if b[0] <= a[0] or b[0]-a[0] > a[2]+b[2]+2*r: continue
                R1, R2 = a[2]+r+.003, b[2]+r+.003; d = math.hypot(b[0]-a[0], b[1]-a[1])
                if d > R1+R2 or d < 1e-6: continue
                t = (R1*R1-R2*R2+d*d)/(2*d); h2 = R1*R1-t*t
                if h2 < 0: continue
                ux, uz = (b[0]-a[0])/d, (b[1]-a[1])/d; py = a[0]+ux*t-uz*math.sqrt(h2); pz = a[1]+uz*t+ux*math.sqrt(h2)
                if abs(py)+r > YM or pz+r > cima(py) or (best and pz >= best[1]): continue
                if (np.hypot(act[:, 0]-py, act[:, 1]-pz) < act[:, 2]+r-1e-4).any(): continue
                best = (py, pz, r)
        if not best:
            if r < .075: break                     # ya no cabe ni uno delgado
            continue
        C.append(best)
    A = np.array(C); techo = np.array([max(z+math.sqrt(max(0, r*r-(y-a)**2)) for y, z, r in C if abs(y-a) < r+.12) for a in A[:, 0]]); return np.column_stack([A, techo-A[:, 1]-A[:, 2]])
def carga(lv, mat, T):
    n, ns, pr = ((9, 3, .50), (6, 1, .24), (5, 1, .10))[lv]; vs, v0, fs, uv, tapas = [], [], [], [], set(); rng = np.random.default_rng(21); hueco = (.34, .22, .12)[lv]
    for y, z, r, p in T:
        q = rng.uniform(size=11); k, kc = int(q[0]*3), int(q[1]*7)
        if p > pr: continue
        L = 2.36+.26*q[2]; x0 = (q[3]-.5)*(2.70-L); libre = min(1, max(0, (YM-abs(y)-r)/.05)); g = (q[4]-.5)*.030*libre; t = (q[5]-.5)*.030; sg = 1 if q[6] < .5 else -1; comba = (q[7]-.5)*.03; f = q[8]
        base = PISO+.012+r+(.09*q[7] if p > .10 else 0); b = len(vs)
        for i in range(ns+1):
            u = i/ns; w = u-.5; rr = r*(1-.14*(u if sg > 0 else 1-u)); cy = y+g*w*L+comba*libre*(1-4*w*w); cz = t*w*L
            for j in range(n+1): a = 2*pi*j/n+6.28*q[9]; o = (x0+w*L, cy+rr*cos(a), cz+rr*sin(a)); vs.append((o[0], o[1], z+o[2])); v0.append((o[0], o[1], base+.018+o[2])); uv.append(tex.uv_tronco(k, .3*q[10]+.7*(u if sg > 0 else 1-u), j/n))
        W = n+1; fs += [(b+i*W+j, b+i*W+j+1, b+(i+1)*W+j+1, b+(i+1)*W+j) for i in range(ns) for j in range(n)]
        for i, o in ((0, 1), (ns, -1)):
            c = len(vs)
            for j in range(n): a = 2*pi*j/n+f*6.28; vs.append(vs[b+i*W+j]); v0.append(v0[b+i*W+j]); uv.append(tex.uv_corte((kc+(o > 0)*3) % 7, cos(a), sin(a)))
            tapas.add(len(fs)); fs.append(tuple(range(c, c+n))[::-o])
    ys = np.linspace(-YI+.01, YI-.01, (60, 30, 12)[lv]); b = len(vs)              # fondo oscuro que cierra los huecos
    for y in ys:
        z = min(cima(y+d) for d in (-.1, 0, .1))-hueco-.06
        for x in (-XI+.01, XI-.01): vs.append((x, y, z)); v0.append((x, y, PISO-.022)); uv.append((.94, .12))
    fs += [(b+2*i, b+2*i+1, b+2*i+3, b+2*i+2) for i in range(len(ys)-1)]
    me = bpy.data.meshes.new('Carga'); me.from_pydata(vs, [], fs); me.materials.append(mat); U = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        p.use_smooth = p.index not in tapas
        for li, vi in zip(p.loop_indices, p.vertices): U.data[li].uv = uv[vi]
    o = bpy.data.objects.new('Carga', me); bpy.context.scene.collection.objects.link(o); o.shape_key_add(name='Basis'); k = o.shape_key_add(name='Vaciado'); k.data.foreach_set('co', np.array(v0, np.float32).ravel()); k.value = 0; return o
def mat_madera():
    m = bpy.data.materials.new('M_Madera'); m.use_backface_culling = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .82
    def tx(t, cs): n = N.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f'{SAL}/T_Madera_{t}.png'); n.image.colorspace_settings.name = cs; return n.outputs[0]
    nm = N.new('ShaderNodeNormalMap'); L.new(tx('Normal', 'Non-Color'), nm.inputs[1]); L.new(nm.outputs[0], b.inputs['Normal']); va = N.new('ShaderNodeVertexColor'); va.layer_name = 'AO'; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    L.new(tx('Color', 'sRGB'), mx.inputs[6]); L.new(va.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], b.inputs['Base Color']); return m

# ================= MONTAJE =================
def bogie(P):
    """el Y-21 de la TT4, con los huecos del larguero oscurecidos"""
    co.tt4.bogie(P)
    for s in (1, -1):
        for e in (1, -1): P.chapa(*[(s*1.1365, e*y, z) for y, z in ((.24, .47), (.50, .47), (.66, .745), (.24, .745))], 1, 1, 'negro', (s, 0, 0))
def montar(lv, mat, mm, T):
    sc = bpy.context.scene; antes = set(bpy.data.objects); root = co.nodo('Renfe_XX'); root.empty_display_size = 2; ob = lambda P, n: co.objeto(P, n, mat, tex)
    tex.ROJO = tex.VERDE; P = P3(lv); caja(P); cj = ob(P, 'Caja'); tex.ROJO = tex.GRIS; P = P3(lv); bastidor(P); extremo(P); P.M = ROT; extremo(P); det = ob(P, 'Detalles'); ca = carga(lv, mm, T)
    for o in (cj, det, ca): o.parent = root
    P = P3(lv); P.M = Matrix.Translation((0, 0, -RR)); bogie(P); b1 = ob(P, 'Bogie_1'); b2 = bpy.data.objects.new('Bogie_2', b1.data); sc.collection.objects.link(b2)
    b1.location = (0, -YB, RR); b2.location = (0, YB, RR); b2.rotation_euler = (0, 0, pi); P = P3(lv); co.tt4.eje(P); e0 = ob(P, 'Eje_1'); ejes = [e0]
    for i in (2, 3, 4): e = bpy.data.objects.new(f'Eje_{i}', e0.data); sc.collection.objects.link(e); ejes.append(e)
    for b in (b1, b2): b.parent = root
    for e, b, y in zip(ejes, (b1, b1, b2, b2), (-EMPATE/2, EMPATE/2, EMPATE/2, -EMPATE/2)): e.parent = b; e.location = (0, y, 0)
    objs = [o for o in bpy.data.objects if o not in antes]; co.tt4.oclusion(objs, ca)              # el vagon, como si fuera vacio
    P = P3(2); caja(P); aux = ob(P, 'aux'); co.tt4.oclusion([aux, ca], None); bpy.data.objects.remove(aux)      # y los troncos, dentro de una caja sencilla
    if lv == 0:
        sc.render.fps = 30; sc.frame_end = 31
        for i, e in enumerate(ejes): animar(e, 'Ruedas_avance', [(t, (1 if i < 2 else -1)*2*pi*(t-1)/30) for t in range(1, 32, 5)], 0)
    return co.nivel(objs, f'LOD{lv}', lv)
animar = co.cargar('modelo_tt5', os.path.join(co.RAIZ, 'vagones/renfe_tt5/fuente/modelo.py')).animar
def main():
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); mat = co.material(SAL, 'XX'); mm = mat_madera(); T = apilar(); print('troncos', len(T), 'apilar', round(time.time()-t0, 1))
    for lv in (0, 1, 2):
        c = montar(lv, mat, mm, T); co.mitad() if lv else None; co.exportar(c, f'{SAL}/Renfe_XX_LOD{lv}.glb', lv == 0)
    co.guardar_blend(SAL+'/Renfe_XX.blend', ('LOD1', 'LOD2')); print('s', round(time.time()-t0, 1))
if __name__ == '__main__': main()
