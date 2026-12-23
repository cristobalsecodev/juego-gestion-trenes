"""Ferrobus Renfe 591-528, subserie 400/500: el coche motor (Mc) y el remolque (Rc), los dos de dos ejes y con cabina. Geometria en tres niveles de detalle.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, extremo 1 hacia -Y (el de la cabina), Z = 0 en la cabeza del carril. Los dos costados son iguales, en espejo. d = distancia al morro."""
import os, sys, math, bpy, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mmc3/fuente'))
import plataforma as pl; from plataforma import V, sin, cos, pi, co, geo; tx = co.cargar('texturas_591', AQUI+'/texturas.py'); c8 = co.cargar('modelo_8000', co.RAIZ+'/coches/renfe_8000/fuente/modelo.py'); malla, aro = c8.malla, c8.aro; R, B = '@rojo', '@sucio'
# ---- plano acotado de la subserie 400/500
LARGO, EMPATE, TOPE, FUELLE, ALTO, RR = 12.75, 6.00, .60, .40, 3.30, .45           # caja, entre ejes, de la caja al plano de los topes y al del enganche, altura y radio de rueda
# ---- medidas tomadas del plano y de las fotos (ver README)
W, L, PISO, ZB, ZA = 1.50, LARGO/2, 1.07, tx.ZB, tx.ZA; XI = W-.06; V0, V1 = 1.97, 2.70; VENT = [(2.095+1.274*k, 3.285+1.274*k) for k in range(7)]          # costado, suelo, ventanas
P1, P2 = (.845, 2.00, 4), (LARGO-1.69, LARGO-.835, 3); ZP0, ZP1 = .60, 2.735; OJOS = (LARGO-.62, LARGO-.33)          # puertas (d0, d1, hojas) y ventanillas de detras de la segunda
CAB = 1.35; TECHO = 3.255                                                       # largo del tramo de techo que baja hacia el morro; altura sin nervaduras
CO = None
# ================= MORRO =================
def _planta():
    """media planta del morro: puntos (x, d) y longitud desarrollada desde el centro"""
    q = [(x, .07*(x/1.06)**2) for x in np.linspace(0, 1.06, 12)]; a, b, c, e = V((1.06, .07)), V((1.33, .105)), V((W, .27)), V((W, .52))
    q += [tuple(a*(1-t)**3+b*3*t*(1-t)**2+c*3*t*t*(1-t)+e*t**3) for t in np.linspace(0, 1, 24)[1:]]+[(W, 3.0)]; l = [0]
    for p, r in zip(q, q[1:]): l.append(l[-1]+math.dist(p, r))
    return np.array(q), np.array(l)
PL, PS = _planta(); TC = 1.06+.004; en_d = lambda d: float(PS[-1]-(3.0-d))         # desarrollo del punto del costado a distancia d
def suave(u): u = max(0, min(1, u)); return u*u*(3-2*u)
def F(t, z, o=0.):
    """punto del morro: t = desarrollo desde el centro (+X), con el morro echado atras por encima de la moldura"""
    def p(t):
        a = abs(t); x, d = np.interp(a, PS, PL[:, 0]), np.interp(a, PS, PL[:, 1]); return V((math.copysign(x, t), -L+d+.19*max(0, z-1.94)/.86*(1-suave((d-.10)/.62)), z))
    if not o: return p(t)
    a, b = p(t-.01), p(t+.01); n = V((-(b-a).y, (b-a).x, 0)); n = -n if n.dot(V((math.copysign(1, t)*(abs(t) > TC), -1, 0))) < 0 else n; return p(t)+n.normalized()*o
T0 = en_d(P1[0]-.03); LUNA = (.045, 1.02); ESQ = (1.115, en_d(.715))               # del morro a la puerta, parabrisas y luna de esquina
def rejilla(P, S, us, vs, col, huecos=(), uv=None, dentro=False):
    """superficie S(u, v) sin los huecos (u0, u1, v0, v1). Comparte vertices"""
    vs_, ix, fs, U = [], {}, [], []
    def k(i, j):
        if (i, j) not in ix: ix[i, j] = len(vs_); vs_.append(S(us[i], vs[j]))
        return ix[i, j]
    for i in range(len(us)-1):
        for j in range(len(vs)-1):
            m, n = (us[i]+us[i+1])/2, (vs[j]+vs[j+1])/2
            if any(a < m < b and c < n < d for a, b, c, d in huecos): continue
            q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]; q = q[::-1] if dentro else q; fs.append([k(*p) for p in q]); U.append([(*uv(us[a], vs[b]), 0) for a, b in q] if uv else None)
    P.ab.add(P.npr); P.add(vs_, fs, col, U if uv else None)
def morro(P):
    lv = P.lv; d2 = lv < 2; n = (9, 5, 2)[lv]; Z = tex.Z['morro']; HU = [(a, b, V0+.0, V1) for a, b in (LUNA, ESQ)] if d2 else []; HU += [(-b, -a, c, d) for a, b, c, d in HU]
    ts = sorted({0, *(round(e*t, 4) for e in (1, -1) for t in (*LUNA, *np.linspace(*LUNA, 4 if d2 else 2), *np.linspace(*ESQ, n+1), T0))}); zs = [ZB, 1.2, V0, 2.2, 2.45, V1, ZA] if d2 else [ZB, V0, ZA]
    uv = lambda t, z: tex.uv_zona(Z, t+tx.TM, ZA+.06-z); rejilla(P, F, ts, zs, '#uv', HU, uv)
    if not d2:
        for a, b in (LUNA, ESQ):
            for e in (1, -1): rejilla(P, lambda t, z: F(t, z, .008), sorted(e*t for t in np.linspace(a+.02, b-.02, 3)), [V0+.02, V1-.02], 'cristal')
        rejilla(P, lambda t, z: F(t, z, .012), ts, [1.80, 1.93], 'cromo'); return
    rejilla(P, lambda t, z: F(t, z, -.05), ts, [PISO, V0, V1, ZA], 'forro', HU, dentro=True)
    for a, b in (LUNA, ESQ):
        for e in (1, -1): aro(P, lambda t, z, o: F(t, z, o), e*(a+b)/2, (V0+V1)/2, b-a, V1-V0, .022, .085, 'goma', dentro=.018, paso=.12)
    for z in (1.815, 1.865, 1.915):                                            # moldura cromada
        tt = np.linspace(-T0, T0, (56, 28)[lv]); P.loft([[F(t, z+a, o) for a, o in ((-.020, -.004), (-.014, .014), (.014, .014), (.020, -.004))] for t in tt], 'cromo')
    P.loft([[F(t, 1.865+a, o) for a, o in ((-.07, -.004), (-.07, .004), (.07, .004), (.07, -.004))] for t in np.linspace(-T0, T0, (56, 28)[lv])], 'negro')
def punto_techo(j, th, K):
    """meridiano j del techo: del borde del morro (th = 0) al final del tramo curvo (th = 90)"""
    x, z, l = K[j]; l0 = K[-1][2]; lc = 1.06; t = x if x < 1.06 else 1.06+(en_d(CAB)-1.06)*max(0, min(1, ((l0-l)-lc)/(l0-lc))); E = F(t, ZA); a = 1-cos(th); return V((E.x+(x-E.x)*a, E.y+(-L+CAB-E.y)*a, ZA+(z-ZA)*sin(th)))
def techo(P):
    lv = P.lv; K = c8.perfil(lv, W, .40, ZA, TECHO); m = (9, 5, 3)[lv]; Z = tex.Z['techo']; l0 = K[-1][2]; Y = [y for y in np.linspace(-L+CAB, L, (8, 4, 2)[lv])]; G, U = [], []
    for s, js in ((-1, range(len(K))), (1, range(len(K)-2, -1, -1))):
        for j in js:
            x, z, l = K[j]; A = [punto_techo(j, pi/2*i/m, K) for i in range(m+1)]+[V((x, y, z)) for y in Y[1:]]
            G.append([(s*p.x, p.y, p.z) for p in A]); U.append([tex.uv_zona(Z, p.y+L+.05 if i > 2 else .3+.1*i, max(l, .05*(p.z-ZA)/.05 if i else 0) if i > m else (p.z-ZA)*1.6+(0 if i else 0)) for i, p in enumerate(A)])
    malla(P, [q[::-1] for q in G], [q[::-1] for q in U])
    if lv < 2:                                                                # vierteaguas blanco alrededor
        q = [F(t, ZA, .006) for t in np.linspace(-T0, T0, (40, 20)[lv])]; P.tube([(-W-.006, L-.01, ZA), *q, (W+.006, L-.01, ZA)], .016, 6, 'blanco')
        for x in (-.92, -.70, -.48, -.26, .26, .48, .70, .92): z = np.interp(abs(x), [k[0] for k in K][::-1], [k[1] for k in K][::-1]); P.box((x-.035, -L+2.03, z-.03), (x+.035, L-.14, z+.022), 'gris', 0)
    zt = lambda x: float(np.interp(abs(x), [k[0] for k in K][::-1], [k[1] for k in K][::-1])); P.box((-.12, -L+2.03, TECHO-.02), (.12, L-.14, ALTO), 'gris', 0)
    for d in (2.99, 4.95, 6.81, 8.75, 10.63): P.lathe((0, -L+d, ALTO-.01), (0, 0, 1), [(.10, 0), (.10, .04), (.17, .05), (.16, .08), (.09, .11), (.004, .12)] if lv < 2 else [(.16, 0), (.10, .12)], 18, 'aluminio')
    if lv < 2: P.cyl((.0, -L+2.42, ALTO-.02), (.0, -L+2.42, ALTO+.14), .075, 12, 'aluminio'); P.cyl((0, -L+2.44, ALTO+.09), (0, -L+2.20, ALTO+.09), .055, 12, 'aluminio', r2=.075)          # bocina
    return zt
# ================= CAJA =================
def costado(P, s):
    """chapa del costado, de la puerta 1 al final, con sus huecos, y el forro interior"""
    d2 = P.lv < 2; H = [(a, b, V0, V1) for a, b in VENT]+[(a, b, ZB-.01, ZP1) for a, b, _ in (P1, P2)] if d2 else []; Y = lambda d: d-L
    ys = sorted({P1[0]-.03, LARGO, *(q for h in H for q in h[:2]), *(q for q in np.arange(1.5, 12.5, 1.6) if d2)}); zs = sorted({ZB, ZA, *(q for h in H for q in h[2:]), *((PISO,) if d2 else ())} - {ZB-.01})
    S = lambda x: (lambda d, z: V((s*x, Y(d), z))); uv = lambda d, z: tex.uv_lado(Y(d), z, s)
    rejilla(P, S(W), ys, zs, '#uv', H, uv, dentro=s < 0)
    if d2: rejilla(P, S(XI), ys, [z for z in zs if z >= PISO], 'forro', H, dentro=s > 0)
def caja(P):
    d1, d2 = P.lv == 0, P.lv < 2; morro(P); techo(P)
    for s in (1, -1):
        costado(P, s); S = lambda y, z, o=0.: V((s*(W+o), y-L, z)); X = (s, 0, 0)
        for a, b in VENT:
            if d2: aro(P, S, (a+b)/2, (V0+V1)/2, b-a, V1-V0, .018, .08, 'cromo', dentro=.018); P.box(S(a, 2.335, -.035), S(b, 2.365, -.008), 'cromo', 0)
            else: P.chapa(*[S(y, z, .006) for y, z in ((a, V0), (b, V0), (b, V1), (a, V1))], 1, 1, 'cristal', X)
        for y in OJOS: ojo(P, S, y, .10)
        for a, b, _ in (P1, P2):
            if not d2: continue
            P.box(S(a-.03, ZB, -.004), S(a, ZP1+.03, .012), 'cromo', 0); P.box(S(b, ZB, -.004), S(b+.03, ZP1+.03, .012), 'cromo', 0); P.box(S(a-.03, ZP1, -.004), S(b+.03, ZP1+.03, .014), 'cromo', 0)
            for x0, x1, z in ((.02, .34, .62), (.34, .62, .85)): P.box((s*(W-x1), a-L, z-.03), (s*(W-x0), b-L, z), 'hierro', 0)          # peldanos
            for y, e in ((a, 1), (b, -1)): P.chapa((s*W, y-L, ZB), (s*(W-.62), y-L, ZB), (s*(W-.62), y-L, PISO), (s*W, y-L, PISO), 1, 1, 'negro', (0, e, 0)); P.chapa((s*W, y-L, PISO), (s*XI, y-L, PISO), (s*XI, y-L, ZP1), (s*W, y-L, ZP1), 1, 1, 'granate', (0, e, 0))
            P.chapa((s*(W-.62), a-L, .82), (s*(W-.62), b-L, .82), (s*(W-.62), b-L, PISO), (s*(W-.62), a-L, PISO), 1, 1, 'negro', X)
        if CO.k == 'Mc' and d2:                                                 # rejilla del motor
            a, b = 5.75, 6.35; P.box(S(a, 1.30, -.01), S(b, 1.62, .004), 'negro', 0); [P.viga(S(a, 1.32+.035*i, .008), S(b, 1.32+.035*i, .008), .026, .006, (s, 0, .8), 'crema', 0) for i in range(9)] if d1 else None
        if d2:
            P.box(S(7.6, 1.42, -.004), S(7.78, 1.50, .02), 'negro', .004 if d1 else 0); [P.box(S(y, 1.36, -.004), S(y+.02, 1.43, .018), 'hierro', 0) for y in (2.6, 3.1, 9.6)]
    if not d2:
        for a, b, _ in (P1, P2):
            for s in (1, -1): [ojo(P, lambda y, z, o=0.: V((s*(W+o), y-L, z)), y, .10) for y in np.linspace(a+.17, b-.17, 3)]
    K = c8.perfil(P.lv, W, .40, ZA, TECHO); q = [(-W, ZB), (W, ZB)]+[(x, z) for x, z, _ in K]+[(-x, z) for x, z, _ in K[-2::-1]]; n = len(q); P.ab.add(P.npr); P.add([(x, L, z) for x, z in q]+[(0, L, 2.0)], [(n, (i+1) % n, i) for i in range(n)], '#uv', [[(*tex.uv_zona(tex.ROJO, (0, 2.0)[0]+4, .3), 0)]*3]*n)          # testero interior
    P.chapa((-W+.02, L-.012, ZB), (W-.02, L-.012, ZB), (W-.02, L-.012, PISO), (-W+.02, L-.012, PISO), 2, 1, B, (0, -1, 0)); t = [e*x for e in (1, -1) for x in (0, *LUNA, *np.linspace(*ESQ, (10, 6, 3)[P.lv]), T0)]          # faldones, por dentro, con los mismos cortes que el morro
    rejilla(P, lambda t, z: F(t, z, -.02), sorted(set(t)), [ZB, PISO], 'negro', dentro=True)
    for s in (1, -1): rejilla(P, lambda d, z: V((s*(W-.012), d-L, z)), [P1[0]-.03, *P1[:2], *P2[:2], LARGO], [ZB, PISO], 'negro', [(a, b, 0, 2) for a, b, _ in (P1, P2)] if d2 else (), dentro=s > 0)
    if d2: interior(P)
    return lambda o: o.__setitem__('liso', [1-tex.ROJO[0]/tex.H, 1., 1-(tex.Z['morro'][0]+tex.Z['morro'][1])/tex.H, 1-tex.Z['morro'][0]/tex.H])
def ojo(P, S, y, a, z0=V0+.02, z1=V1-.02, o=0., col='cristal'):
    """ventanilla alargada de extremos redondos, con su goma"""
    n = (6, 3, 2)[P.lv]; h = (z1-z0)/2-a; zm = (z0+z1)/2; f = lambda a, k: [S(y+a*cos(t), zm+(h if sin(t) >= 0 and i <= n else -h)+a*sin(t), o+k) for i, t in enumerate([pi*j/n for j in range(n+1)]+[pi+pi*j/n for j in range(n+1)])]
    A, Bq = f(a, .010), f(a-.022, .010); m = len(A); fu = S(y, zm, 1)-S(y, zm, 0)
    def cara(vs, fs, col):
        q = [vs[i] for i in fs[0]]; P.ab.add(P.npr); P.add(vs, fs if (q[1]-q[0]).cross(q[2]-q[1]).dot(fu) > 0 else [t[::-1] for t in fs], col)
    if P.lv < 2: cara([*A, *f(a, -.002)], [(i, i+m, (i+1) % m+m, (i+1) % m) for i in range(m)], 'goma'); cara([*A, *Bq], [(i, (i+1) % m, (i+1) % m+m, i+m) for i in range(m)], 'goma')
    cara(f(a-.02, .008), [tuple(range(m))], col)
# ================= PUERTAS =================
def puerta(P, s, D):
    """hojas plegables. La clave Plegada las recoge en acordeon contra las jambas"""
    if P.lv > 1: return
    a, b, n = D; w = (b-a)/n; g = .028; x0 = W-.012; base, fin = [], []
    for i in range(n):
        izq = i < 2; y0, y1 = a+w*i-L, a+w*(i+1)-L                               # las dos primeras contra la jamba a; el resto, contra la b
        jam, k = (a-L, i) if izq else (b-L, n-1-i); e = 1 if izq else -1; dob = (k % 2 == 0)          # hoja que nace de la jamba, o la que vuelve
        def lleva(p, y0=y0, y1=y1, izq=izq, jam=jam, k=k, e=e, dob=dob):
            """punto de la hoja cerrada -> abierta"""
            u = (p[1]-y0 if izq else y1-p[1])/w; pr = x0-s*p[0]; pr = pr if k % 2 == 0 else -pr; u = u if k % 2 == 0 else 1-u; return (s*(x0-g/2-u*w), jam+e*(.03+k*.075+pr), p[2])
        m = len(P.v); S = lambda y, z, o=0.: V((s*(x0+o), y, z)); ga = .006
        P.chapa(S(y0+ga, ZP0), S(y1-ga, ZP0), S(y1-ga, ZP1-.01), S(y0+ga, ZP1-.01), 1, 4, '#uv', (s, 0, 0), [(*tex.uv_lado(y, z, s), 0) for y, z in ((y0+ga, ZP0), (y1-ga, ZP0), (y1-ga, ZP1-.01), (y0+ga, ZP1-.01))]); P.box(S(y0+ga, ZP0, -g), S(y1-ga, ZP1-.01, -.001), 'granate', 0)
        ojo(P, S, (y0+y1)/2, w/2-.055); ojo(P, lambda y, z, o=0.: V((s*(x0-g-o), y, z)), (y0+y1)/2, w/2-.055)
        for y in (y0, y1): P.box(S(y-.007, ZP0, -g*.6), S(y+.007, ZP1-.01, .004), 'goma', 0) if P.lv == 0 or y == y0 else None
        if i == 1 or (n == 3 and i == 2): y = y1-.05 if i == 1 else y0+.05; P.box(S(y-.03, 1.52, 0), S(y+.03, 1.66, .02), 'cromo', 0)
        base += P.v[m:]; fin += [lleva(p) for p in P.v[m:]]
    A = np.array([tuple(p) for p in base], np.float32); Z = np.array([tuple(p) for p in fin], np.float32)
    def forma(o):
        o.shape_key_add(name='Basis'); c = o.shape_key_add(name='Plegada'); q = np.empty(3*len(o.data.vertices), np.float32); o.data.vertices.foreach_get('co', q); q = q.reshape(-1, 3); r = np.empty_like(q)
        for i, p in enumerate(q): r[i] = Z[np.abs(A-p).sum(1).argmin()] if len(q) != len(A) else Z[i]
        c.data.foreach_set('co', r.ravel()); c.value = 0
    return forma
def animar(O):
    for l in ('izq', 'der'):
        for i in (1, 2):
            n = f'Puertas_{l}_{i}'; k = O[n].data.shape_keys; act = bpy.data.actions.new(f'{n}_abrir|{n}'); k.animation_data_create(); k.animation_data.action = act; c = k.key_blocks['Plegada']
            for f in range(1, 47, 5): c.value = suave((f-1)/45); c.keyframe_insert('value', frame=f)
            slot = k.animation_data.action_slot; k.animation_data.action = None; tr = k.animation_data.nla_tracks.new(); tr.name = n+'_abrir'; st = tr.strips.new(n+'_abrir', 1, act); st.action_slot = slot; tr.mute = True; c.value = 0
# ================= INTERIOR =================
def interior(P):
    d1 = P.lv == 0; Y = lambda d: d-L; M = 'madera'; XM = W-.62
    P.chapa((-XM, Y(.25), PISO), (XM, Y(.25), PISO), (XM, L-.03, PISO), (-XM, L-.03, PISO), 3, 12, 'suelo', (0, 0, 1))
    for s in (1, -1):
        for a, b in ((.75, P1[0]), (P1[1], P2[0]), (P2[1], LARGO-.03)): P.chapa((s*XM, Y(a), PISO), (s*XI, Y(a), PISO), (s*XI, Y(b), PISO), (s*XM, Y(b), PISO), 1, 4, 'suelo', (0, 0, 1))
        P.chapa((s*XI, Y(.75), ZA-.03), (s*XI, L-.03, ZA-.03), (s*1.05, L-.03, 2.98), (s*1.05, Y(.75), 2.98), 10, 1, 'forro', (-s, 0, -1))
    P.chapa((-1.05, Y(.75), 2.98), (1.05, Y(.75), 2.98), (1.05, L-.03, 2.98), (-1.05, L-.03, 2.98), 2, 10, 'forro', (0, 0, -1)); P.chapa((-XI, L-.03, PISO), (XI, L-.03, PISO), (XI, L-.03, 2.98), (-XI, L-.03, 2.98), 2, 2, M, (0, -1, 0)); P.box((-.40, L-.05, PISO), (.40, L-.025, 2.92), 'negro', 0)
    for d, e in ((P1[1]+.03, 1), (P2[0]-.03, -1)):                              # mamparas bajas junto a las puertas
        for s in (1, -1): a, b = sorted((s*.45, s*XI)); P.box((a, Y(d)-.015, PISO), (b, Y(d)+.015, PISO+.95), M, 0); P.tube([(s*.45, Y(d), PISO), (s*.45, Y(d), 2.97)], .017, 6, 'cromo')
    if CO.k == 'Mc': P.box((.42, Y(2.10), PISO), (W-.25, Y(3.25), 2.97), M, 0)          # retrete, a la izquierda
    n = 11; p0 = 2.45; paso = (P2[0]-.45-p0)/(n-1)
    for i in range(n):
        y = Y(p0+paso*i)
        for s, a, b in ((-1, .12, XI-.03), (1, .42, XI-.03)):                     # bancos de tres y de dos
            if CO.k == 'Mc' and s > 0 and p0+paso*i < 3.5: continue
            u, v = sorted((s*a, s*b)); P.box((u, y-.20, PISO+.32), (v, y+.24, PISO+.44), 'asiento', .02 if d1 else 0); P.box((u, y+.20, PISO+.44), (v, y+.27, PISO+.98), 'asiento', .02 if d1 else 0)
            if d1: P.tube([(u+.01, y+.235, PISO+.70), (u+.01, y+.235, PISO+1.01), (v-.01, y+.235, PISO+1.01), (v-.01, y+.235, PISO+.70)], .014, 6, 'cromo', bend=.05); P.box((s*(a+.05)-.02, y-.12, PISO), (s*(a+.05)+.02, y+.22, PISO+.33), 'negro', 0)
    if d1:
        for s in (1, -1): P.box((s*(XI-.30), Y(2.1), 2.76), (s*(XI-.01), Y(P2[0]-.1), 2.78), 'aluminio', 0)          # portaequipajes
        for s in (1, -1):                                                       # cortinas recogidas en las lunas de esquina
            for k in range(5): t = s*(ESQ[1]-.05-.055*k); P.cyl(F(t, V0-.02, -.075), F(t, V1+.03, -.075), .032, 7, 'cortina')
    y = Y(.42); P.box((-1.0, y-.14, PISO), (1.0, y+.10, 1.86), M, .02 if d1 else 0); P.box((-.95, y-.10, 1.86), (.10, y+.08, 1.93), 'negro', .015 if d1 else 0); P.cyl((-.50, y+.16, 1.80), (-.50, y+.18, 1.80), .17, 16, 'negro'); P.cyl((-.50, Y(1.15), PISO), (-.50, Y(1.15), PISO+.48), .04, 8, 'hierro'); P.box((-.72, Y(.95), PISO+.46), (-.28, Y(1.35), PISO+.56), 'asiento', .03 if d1 else 0); P.box((-.72, Y(1.30), PISO+.56), (-.28, Y(1.38), PISO+1.0), 'asiento', .03 if d1 else 0)
def cristales(P):
    if P.lv > 1: return
    for a, b in (LUNA, ESQ):
        for e in (1, -1): rejilla(P, lambda t, z: F(t, z, -.022), sorted(e*t for t in np.linspace(a, b, (2, 9)[a > 1])), [V0, V1], 'cristal')
    for s in (1, -1):
        for a, b in VENT: P.chapa(*[(s*(W-.024), y-L, z) for y, z in ((a, V0), (b, V0), (b, V1), (a, V1))], 1, 1, 'cristal', (s, 0, 0))
# ================= DETALLES =================
def faros(P):
    d1, d2 = P.lv == 0, P.lv < 2; K = c8.perfil(0, W, .40, ZA, TECHO)
    def sobre(x, z):                                                            # punto del techo del morro a la altura z
        j = min(range(len(K)), key=lambda j: abs(K[j][0]-abs(x))); p = punto_techo(j, math.asin(min(1, (z-ZA)/(K[j][1]-ZA))), K); return p.y
    y = sobre(0, 3.03); P.lathe((0, y+.10, 3.08), (0, -1, 0), [(.10, -.38), (.155, -.10), (.185, .05), (.185, .14), (.175, .16), (.150, .155)] if d2 else [(.10, -.38), (.185, .05), (.185, .15)], 26, 'granate', False); P.lathe((0, y+.10, 3.08), (0, -1, 0), [(.187, .10), (.192, .14), (.180, .168), (.150, .150)], 26, 'cromo', False) if d2 else None; P.lathe((0, y+.10, 3.08), (0, -1, 0), [(.176, .148), (.10, .165), (.004, .172)], 24, 'optica')
    for s in (1, -1):
        x = .86*s; y = sobre(x, 2.94); q = geo.roundpoly([(x-.17, 2.875), (x+.17, 2.875), (x+.17, 3.02), (x-.17, 3.02)], .07 if d2 else 0, (4, 2, 1)[P.lv]); P.loft([[(x+(a-x)*k, y+o, 2.945+(b-2.945)*k) for a, b in q] for o, k in ((.22, .8), (.06, 1), (-.05, 1), (-.06, .93))], 'cromo')
        for k, c in ((-.078, 'negro' if s < 0 else 'rojo'), (.078, 'rojo' if s < 0 else 'negro')): P.lathe((x+k, y-.055, 2.945), (0, -1, 0), [(.055, 0), (.052, .012), (.004, .022)], 14, c if d2 else 'negro')
        t = 1.0*s; c = lambda a, b, o: F(t+a, 1.50+b, o); q = geo.roundpoly([(-.10, -.11), (.10, -.11), (.10, .11), (-.10, .11)], .035 if d2 else 0, (3, 2, 1)[P.lv]); P.loft([[c(a*k, b*k, o) for a, b in q] for o, k in ((-.01, 1), (.035, 1), (.045, .92))], 'negro'); P.loft([[c(a*k, b*k, o) for a, b in q] for o, k in ((.03, .82), (.049, .80), (.055, .5))], 'optica')
        if d2: P.box(F(.62*s, 1.46, -.01)-V((.05, 0, 0)), F(.62*s, 1.53, .03)+V((.05, 0, 0)), 'rojo', .006 if d1 else 0); P.box(F(.62*s, 1.44, -.01)-V((.08, 0, 0)), F(.62*s, 1.465, .02)+V((.08, 0, 0)), 'hierro', 0); P.viga(F(.52*s+.12, V0+.02, .03), F(.52*s-.16, V0+.42, .03), .018, .010, (0, -1, 0), 'negro', 0)          # piloto y limpiaparabrisas
    P.lathe(F(-.02, 1.62, -.01), (0, -1, 0), [(.055, 0), (.055, .04), (.045, .05), (.004, .055)], 14, 'negro'); P.lathe(F(-.13, 1.28, -.01), (0, -1, 0), [(.075, 0), (.075, .03), (.06, .04), (.004, .042)], 16, 'aluminio')
def rodaje(P, y):
    """guardas, cajas de grasa y ballestas de un eje"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .008 if d1 else 0
    for s in (1, -1):
        x = s*1.13; P.box((x-.09, y-.11, RR-.12), (x+.10, y+.11, RR+.13), B, .02 if d1 else 0); P.lathe((x+s*.10, y, RR), (s, 0, 0), [(.10, 0), (.10, .03), (.07, .05), (.004, .055)], 14, B)
        for e in (1, -1): P.box((x-.02, y+e*.17-.05, .30), (x+.02, y+e*.17+.05, .98), B, bv); P.viga((x, y+e*.52, .92), (x, y+e*.62, .32), .09, .05, (s, 0, 0), B, bv); P.box((x-.05, min(y+e*.55, y+e*.70), .27), (x+.05, max(y+e*.55, y+e*.70), .36), B, bv)
        for i, l in enumerate((.60, .48, .37, .27, .18) if d2 else (.60, .30)): z = .315-.016*i*(1 if d2 else 2.5); P.box((x-.045, y-l, z-.016), (x+.045, y+l, z), 'muelle', 0)
        P.box((x-.06, y-.07, .22), (x+.06, y+.07, RR-.10), B, bv)
        for e in (1, -1) if d2 else (): y_ = y+e*(RR+.025); a, b = sorted((y_, y_+e*.05)); P.box((s*.80, a, RR-.14), (s*.89, b, RR+.14), 'zapata', .006 if d1 else 0); P.viga((s*.845, y_+e*.05, RR), (s*.845, y_+e*.09, .95), .05, .03, (s, 0, 0), B, 0)
def detalles(P):
    d1, d2 = P.lv == 0, P.lv < 2; bv = .015 if d1 else 0; faros(P); mc = CO.k == 'Mc'
    P.chapa((-W+.01, -L+.50, .94), (W-.01, -L+.50, .94), (W-.01, L-.01, .94), (-W+.01, L-.01, .94), 3, 12, B, (0, 0, -1)); P.chapa((-1.2, -L+.12, .94), (1.2, -L+.12, .94), (1.2, -L+.50, .94), (-1.2, -L+.50, .94), 2, 2, B, (0, 0, -1))
    for s in (1, -1):
        P.box((s*.86-.05, -L+.12, .74), (s*.86+.05, L-.05, .95), B, 0);
        a, b = sorted((s*.76, s*.90)); P.box((a, -.62, .075), (b, .62, .185), 'hierro', bv)                     # patin electromagnetico
        for y in (-.40, .40): P.cyl((s*.83, y, .18), (s*.83, y, .75), .045, 9, B); P.cyl((s*.83, y, .26), (s*.83, y, .44), .075, 10, 'muelle') if d2 else None
        P.box((s*.83-.05, -.12, .18), (s*.83+.05, .12, .76), B, 0)
    for y in (-EMPATE/2, EMPATE/2): rodaje(P, y)
    if mc:                                                                      # dos motores tumbados, con el escape y la transmision
        for e in (1, -1):
            y = e*1.55; P.box((-.70, y-.62, .36), (.66, y+.62, .82), B, .03 if d1 else 0); P.cyl((.30, y-.55, .42), (.30, y+.55, .42), .13, 14, 'hierro', bev=.02 if d1 else 0); P.cyl((-.05, y+e*.60, .50), (-.05, e*EMPATE/2, RR), .055, 10, 'acero')
            if d2: [P.box((-.74, y-.52+.19*k, .56), (-.60, y-.40+.19*k, .78), 'hierro', 0) for k in range(6)]; P.lathe((-.05, y+e*.60, .52), (0, e, 0), [(.24, 0), (.24, .10), (.17, .20), (.004, .22)], 16, B)
        P.lathe((0, EMPATE/2-.01, RR), (0, 1, 0), [(.004, -.26), (.14, -.20), (.21, -.05), (.21, .05), (.14, .20), (.004, .26)], 16, B); P.lathe((0, -EMPATE/2, RR), (0, 1, 0), [(.004, -.26), (.14, -.20), (.21, -.05), (.21, .05), (.14, .20), (.004, .26)], 16, B)
        P.cyl((-1.05, 4.0, .68), (-1.05, 5.0, .68), .15, 14, 'naranja', bev=.02 if d1 else 0)
    else: P.box((-1.05, -1.9, .42), (-.35, -.9, .94), B, bv); P.box((.35, .9, .46), (1.05, 1.7, .94), B, bv)
    for x, y0 in ((-.45, -4.9), (.45, 3.9)): P.cyl((x, y0, .72), (x, y0+1.0, .72), .16, 14, B, bev=.02 if d1 else 0)
    # topes, enganche y mangas del morro
    pl.topes(P, -L+.055, -L-TOPE, 1.045, col='negro'); pl.enganche(P, -L-.005, .90, col='negro')
    if d2:
        P.tube([F(-1.22, 1.24, -.02), F(-1.22, 1.24, .10), F(-1.24, 1.05, .16), F(-1.16, .70, .20), F(-.98, .42, .20), F(-.80, .55, .16), F(-.74, .72, .02)], .020, 8, 'goma', bend=.12); P.box(F(-1.22, 1.20, -.01)-V((.05, 0, 0)), F(-1.22, 1.30, .07)+V((.05, 0, 0)), 'negro', 0)
        for x in (-.26, .26, -.52, .52): P.cyl((x, -L-.02, .80), (x, -L+.10, .80), .035, 8, 'hierro')
    # fuelle y barra de union
    n = 9 if d1 else 5 if d2 else 2; Rg = []
    for i in range(n): k = 0 if i % 2 == 0 or not d2 else -.045; y = L+(FUELLE)*i/(n-1); Rg.append([(x, y, z) for x, z in geo.roundpoly([(-.95-k, 1.03+k*0), (.95+k, 1.03), (.95+k, 3.02+k), (-.95-k, 3.02+k)], .16 if d2 else 0, (4, 2, 1)[P.lv])])
    P.ab.add(P.npr); P.loft(Rg, 'goma', caps=False, flip=True); P.box((-.84, L, 1.03), (.84, L+FUELLE, 1.06), 'hierro', 0); P.cyl((0, L-.5, .78), (0, L+FUELLE, .78), .06, 10, 'hierro')
    if d2: [P.tube([(x, L-.01, .86), (x, L+.14, .84), (x, L+.24, .62), (x, L+FUELLE-.01, .60)], .022, 7, 'goma', bend=.06) for x in (-.60, .60)]
PUNTOS = {'Enganche_1': (0, -L-TOPE, 1.045), 'Enganche_2': (0, L+FUELLE, .78)}
def partes(k):
    global CO, tex; CO = tx.COCHES[k]; tex = CO.tex; return {'Caja': caja, 'Detalles': detalles, 'Cristales': cristales, **{f'Puertas_{l}_{i}': (lambda P, s=s, D=D: puerta(P, s, D)) for s, l in ((1, 'izq'), (-1, 'der')) for i, D in ((1, P1), (2, P2))}}
if __name__ == '__main__':
    for k in sys.argv[1:] or tx.COCHES: p = partes(k); pl.generar(CO.nombre, '591'+k, SAL, tex, EMPATE, p, None, RR, animar, puntos=PUNTOS)
