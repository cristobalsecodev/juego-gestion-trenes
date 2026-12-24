"""Calles, carreteras, cruces y lo que las acompana (semaforos, senales, quitamiedos).   Uso: python modelo.py [nombre | Prefijo*]...
Cada pieza es un plano repartido en zonas que no se pisan: calzada, pintura, bordillo, acera... La pintura va recortada en el asfalto, a su misma altura, para que no parpadee de lejos.
Los tramos avanzan hacia +y, miden 12 m y se doblan; los cruces tienen el origen en el centro."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from ciu import *
from shapely.geometry import Polygon, Point, box, LineString, MultiPolygon; from shapely.ops import unary_union; from shapely.geometry.polygon import orient; from shapely import affinity
MODELOS = {}; ZC, ZA, ZG, HONDO = .06, .20, .02, -.35      # alturas: calzada, acera, borde de tierra y lo que se mete en el suelo
BLANCO, AMAR, ROJA = '#e9e7df', '#e2b23a', '#b4543f'; J = dict(cap_style='flat', join_style='round')
# seccion: media calzada, desde donde hay acera, medio ancho total, lineas
SEC = {'calle': dict(cal=3.5, fin=6.5, urbana=True), 'calle_aparcamiento': dict(cal=5.7, fin=8.7, urbana=True), 'avenida': dict(cal=8.6, fin=14.2, med=1.6, urbana=True), 'pueblo': dict(cal=2.75, fin=4.0, urbana=True, sup='s_adoquin'),
       'carretera': dict(cal=4.5, fin=5.4, arcen=1.0), 'autovia': dict(cal=12.4, fin=13.4, med=1.3, arcen=2.4), 'camino': dict(cal=1.7, fin=2.3)}
def pon(n, fn, nombre, notas='', **k): MODELOS[n] = (fn, {'nombre': nombre, 'tipo': 'carretera', 'zona': 'Europa', 'niveles': 3, **k, 'notas': notas})
def trozos(g): return [p for p in (getattr(g, 'geoms', None) or [g]) if p.geom_type == 'Polygon' and p.area > 4e-3] if not g.is_empty else []

def planta(M, zonas, bocas=(), cortes=None):
    """zonas: [(geometria, altura, tira, color)] que no se pisan. Las paredes bajan hasta la zona vecina o hasta el suelo; en las bocas (segmentos donde se une otra pieza) no hay pared. cortes: y donde se parte, para poder doblarla"""
    todo = [(z, p) for g, z, *_ in zonas for p in trozos(g)]; bo = unary_union([LineString(b) for b in bocas]).buffer(.02) if bocas else None
    for g, z, t, c in zonas:
        for a, b in (zip(cortes, cortes[1:]) if cortes else ((None, None),)):
            for p in trozos(g if a is None else g.intersection(box(-60, a, 60, b))):
                p = orient(p.simplify(.002)); an = [list(p.exterior.coords)[:-1]]+[list(h.coords)[:-1] for h in p.interiors]; losa_(M, an, z, t, c); M.n += 1
                for k, r in enumerate(an):
                    if (Polygon(r).exterior.is_ccw) != (k == 0): r = r[::-1]
                    for i in range(len(r)):
                        u, v = r[i-1], r[i]; L = math.hypot(v[0]-u[0], v[1]-u[1])
                        if L < 1e-3 or (a is not None and abs(u[1]-v[1]) < 1e-6 and any(abs(u[1]-k) < 1e-6 for k in (a, b) if k not in (cortes[0], cortes[-1]))): continue
                        m = Point((u[0]+v[0])/2+(v[1]-u[1])/L*.012, (u[1]+v[1])/2-(v[0]-u[0])/L*.012)
                        if bo is not None and bo.contains(Point((u[0]+v[0])/2, (u[1]+v[1])/2)): continue
                        h = max([zz for zz, q in todo if q.contains(m)], default=HONDO)
                        if h < z-1e-4: M.cara([(*u, h), (*v, h), (*v, z), (*u, z)], 'hormigon' if t not in ('s_tierra', 's_rambla') else t, c if t in ('hormigon', 's_tierra', 's_rambla') else None, nuevo=False)
def losa_(M, an, z, t, c):
    """tapa horizontal. Los suelos de 4 x 4 m se repiten solos, asi que no hace falta partirlos"""
    suelo = t.startswith('s_')                                  # lo demas son franjas estrechas (bordillo, pintura): basta con que el dibujo corra a lo largo
    L = [[V((*q, z)) for q in r] for r in an]; T = [q for l in L for q in l]; M.n += 1
    for f in geometry.tessellate_polygon(L):
        q = [T[i] for i in f]; e = (q[1]-q[0]).cross(q[2]-q[0]).z; q = q if e > 0 else q[::-1]
        if abs(e) > 3e-7: M._cara(q, [(p.y/4, -p.x/4) if suelo else uv(t, p.x+p.y, .6) for p in q], t, c)
def reparte(base, *encima):
    """quita a cada zona lo que ya ocupan las anteriores. encima: [(geometria, ...)] de mas a menos importante"""
    r, u = [], None
    for g, *k in [*encima, base]: g = g if u is None else g.difference(u); r.append((g, *k)); u = g if u is None else u.union(g)
    return r
def bordes(cal, tot, sup='s_calzada', raya=None, hierba=None, medianas=(), urbana=True, extra=()):
    """monta las zonas de una pieza a partir de su calzada y su contorno"""
    if urbana: bo = cal.buffer(.16, quad_segs=6).intersection(tot).difference(cal); ac = tot.difference(cal).difference(bo); Z_ = [(bo, ZA, 'hormigon', '#dcd9d2'), *reparte((ac, ZA, 's_acera', None), *[(g.intersection(ac), ZA, t, c) for g, t, c in extra])]
    else: Z_ = [(tot.difference(cal), ZG, 's_rambla', '#9fb0bd')]
    for m, t in medianas: a = m.buffer(-.16); Z_ += [(m.difference(a), ZA, 'hormigon', '#dcd9d2'), (a, ZA-.02, t, None)]; cal = cal.difference(m)
    raya = raya.intersection(cal) if raya is not None and not raya.is_empty else None
    return Z_+([(raya, ZC, 'revoco', BLANCO)] if raya is not None else [])+[(cal.difference(raya) if raya is not None else cal, ZC, sup, None)]

# ================= TRAMOS =================
def discontinua(x, L, w=.12, lleno=3.0, hueco=3.0, ini=1.5): return [box(x-w/2, y, x+w/2, y+lleno) for y in np.arange(ini, L-.1, lleno+hueco)]
def lineas(s, L):
    q = SEC[s]
    if s == 'calle': return discontinua(0, L, .12, 2, 2, 1)
    if s == 'calle_aparcamiento': return discontinua(0, L, .12, 2, 2, 1)+[box(k*3.5-.06, y0, k*3.5+.06, y0+.9) for k in (-1, 1) for y0 in np.arange(0, L, 6)]+[box(min(k*3.5, k*5.7), y0-.06 if y0 else 0, max(k*3.5, k*5.7), y0+.06) for k in (-1, 1) for y0 in np.arange(0, L, 6)]
    if s == 'avenida': return [r for k in (-1, 1) for r in discontinua(k*5.1, L, .12, 2, 4, 2)]
    if s == 'carretera': return discontinua(0, L, .12, 3, 3, 1.5)+[box(k*3.5-.075, 0, k*3.5+.075, L) for k in (-1, 1)]
    if s == 'autovia': return [r for k in (-1, 1) for r in discontinua(k*6.0, L, .12, 4, 8, 4)]+[box(k*x-.09, 0, k*x+.09, L) for k in (-1, 1) for x in (2.35, 9.7)]
    return []
def zonas_tramo(s, L, y0=0, mas=()):
    q = SEC[s]; cal, tot = box(-q['cal'], y0, q['cal'], y0+L), box(-q['fin'], y0, q['fin'], y0+L)
    if s == 'camino': c = box(-.35, y0, .35, y0+L); return [(c, ZC-.01, 's_hierba_seca', None), (box(-1.7, y0, 1.7, y0+L).difference(c), ZC-.02, 's_tierra', None), (tot.difference(cal), ZG, 's_hierba_seca', None)]
    if s == 'pueblo': c = box(-.3, y0, .3, y0+L); k = [box(a, y0, b, y0+L) for a, b in ((-4, -2.75), (2.75, 4))]; return [(c, ZC, 'piedra', '#c9c1b2'), (cal.difference(c), ZC, 's_adoquin', None), (unary_union(k), ZC+.05, 's_acera', None)]
    ry = unary_union([*[affinity.translate(r, 0, y0) for r in lineas(s, L)], *mas]) if lineas(s, L) or mas else None; med = []; extra = []
    if s == 'avenida': med = [(box(-1.6, y0, 1.6, y0+L), 's_hierba')]; extra = [(box(min(k*9.4, k*11), y0-1, max(k*9.4, k*11), y0+L+1), 's_acera', '#cf7f6c') for k in (-1, 1)]
    if s == 'avenida':                                          # el bordillo de la mediana solo va a lo largo
        Z_ = bordes(cal, tot, raya=ry, extra=extra); m = box(-1.6, y0, 1.6, y0+L); Z_[-1] = (Z_[-1][0].difference(m), *Z_[-1][1:]); Z_[-2] = (Z_[-2][0].difference(m), *Z_[-2][1:]); h = box(-1.44, y0, 1.44, y0+L); return [(m.difference(h), ZA, 'hormigon', '#dcd9d2'), (h, ZA-.02, 's_hierba', None), *Z_]
    return bordes(cal, tot, q.get('sup', 's_calzada'), ry, urbana=q.get('urbana', False))
def cortes_(L, lv): n = round(L/(1.2, 2.4, 4)[lv]); return [L*i/n for i in range(n+1)]
def tramo(s, L=12):
    def f(g):
        M = g.pieza('Suelo'); co = cortes_(L, g.lv); planta(M, zonas_tramo(s, L), cortes=co)
        if s == 'autovia': P = [(-.3, 0), (-.3, .08), (-.17, .3), (-.09, .85), (.09, .85), (.17, .3), (.3, .08), (.3, 0)]; g.pieza('Barrera').piel([[(x, y, ZC+z) for x, z in P] for y in co], 'hormigon', None, tapas=False)
    return f
def con(i, x, y, giro, s): return {'id': i, 'posicion_m': [round(x, 3), 0, round(y, 3)], 'giro_grados': giro, 'seccion': s}
def recta(n, s, nombre, notas='', L=12, **k): pon(n, tramo(s, L), nombre, notas or 'Se repite y se dobla a lo largo de cualquier línea. Se puede estirar hasta un 7 %.', seccion=s, ancho_m=SEC[s]['fin']*2, calzada_m=SEC[s]['cal']*2, altura_calzada_m=ZC, doblable=True, conexiones=[con('A', 0, 0, 180, s), con('B', 0, L, 0, s)], **k)
recta('Calle', 'calle', 'Calle de dos sentidos con aceras'); recta('Calle_Aparcamiento', 'calle_aparcamiento', 'Calle con aparcamiento a los dos lados', '`Plaza_1` a `Plaza_4` marcan dónde va un coche aparcado. Se repite y se dobla.')
recta('Avenida', 'avenida', 'Avenida de cuatro carriles, mediana y carril bici', 'Los árboles y las farolas se ponen en la mediana y en el borde de la acera. Se repite y se dobla.'); recta('Calle_Pueblo', 'pueblo', 'Calle de adoquín'); recta('Carretera', 'carretera', 'Carretera de dos carriles'); recta('Autovia', 'autovia', 'Autovía de cuatro carriles con barrera central'); recta('Camino_Tierra', 'camino', 'Camino de tierra')
_f = MODELOS['Calle_Aparcamiento'][0]
def aparca(g):
    _f(g); [g.nodo(f'Plaza_{i+1}', (x, y, ZC), r) for i, (x, y, r) in enumerate(((4.6, 3, 0), (4.6, 9, 0), (-4.6, 3, 180), (-4.6, 9, 180)))]
MODELOS['Calle_Aparcamiento'] = (aparca, MODELOS['Calle_Aparcamiento'][1])
def cebra(u0, u1, w): return [box(x, u0, x+.5, u1) for x in np.arange(-w+.25, w-.4, 1.0)]
def paso(g):
    M = g.pieza('Suelo'); S = zonas_tramo('calle', 6); cal = box(-3.5, 0, 3.5, 6); r = unary_union(cebra(1.2, 4.8, 3.5)); v = [(box(min(k*3.66, k*4.5), 1.2, max(k*3.66, k*4.5), 4.8), ZA, 's_acera', '#e8a59a') for k in (-1, 1)]; vv = unary_union([q[0] for q in v])
    planta(M, [*v, (S[0][0], *S[0][1:]), (S[1][0].difference(vv), *S[1][1:]), (r, ZC, 'revoco', BLANCO), (cal.difference(r), ZC, 's_calzada', None)], cortes=[0, 1.2, 2.4, 3.6, 4.8, 6])
pon('Calle_Paso_Cebra', paso, 'Paso de peatones', 'Sustituye a medio módulo de calle.', seccion='calle', ancho_m=13., calzada_m=7., altura_calzada_m=ZC, doblable=True, conexiones=[con('A', 0, 0, 180, 'calle'), con('B', 0, 6, 0, 'calle')])

# ================= CRUCES =================
def brazo(a, u0, u1, v0, v1):
    """rectangulo en un brazo que sale hacia el rumbo a (grados a la derecha de +y): u, hacia fuera; v, a la derecha mirando hacia fuera"""
    r = math.radians(a); c, s = cos(r), sin(r); return Polygon([(u*s+v*c, u*c-v*s) for u, v in ((u0, v0), (u0, v1), (u1, v1), (u1, v0))])
def cierra(g, r, lv): q = (6, 3, 2)[lv]; return g.buffer(r, quad_segs=q).buffer(-r, quad_segs=q)
def cruce(br, L, r=5., redonda=None, pasos=True):
    """br: [(rumbo, seccion, cede)]. redonda: (radio exterior, radio de la isleta)"""
    urb = SEC[br[0][1]].get('urbana', False)
    def f(g):
        lv = g.lv; M = g.pieza('Suelo'); rec = unary_union([brazo(a, -.01 if len(br) != 2 else -SEC[s]['fin'], L+.0, -SEC[s]['fin']-.0, SEC[s]['fin']) for a, s, _ in br]); largo = L+20; q_ = (12, 6, 4)[lv]; C = Point(0, 0)
        cal = [brazo(a, 0, largo, -SEC[s]['cal'], SEC[s]['cal']) for a, s, _ in br]; tot = [brazo(a, 0, largo, -SEC[s]['fin'], SEC[s]['fin']) for a, s, _ in br]; anc = SEC[br[0][1]]['fin']-SEC[br[0][1]]['cal']; med = []; mr = SEC[br[0][1]]['cal']; ray = []
        nucleo = [C.buffer(SEC[br[0][1]]['cal'] if len(br) == 2 else .5)]
        if redonda: nucleo = [C.buffer(redonda[0], quad_segs=q_)]; med = [(C.buffer(redonda[1], quad_segs=q_), 's_hierba')]
        cal = cierra(unary_union(cal+nucleo), r, lv); tot = cierra(unary_union(tot+([C.buffer(redonda[0]+anc, quad_segs=q_)] if redonda else [C.buffer(mr+anc, quad_segs=q_)] if len(br) == 2 else [])), max(.5, r-anc), lv).union(cal)
        lim = unary_union([brazo(a, 0, L, -60, 60) for a, s, _ in br]+[C.buffer((redonda[0]+anc+4) if redonda else mr*2+r)]); caja = box(*[k*L for k in (-1, -1, 1, 1)]); cal, tot = cal.intersection(caja), tot.intersection(caja)
        ini = redonda[0]+r*.55 if redonda else mr+r+.4
        for a, s, cede in br:
            w = SEC[s]['cal']-SEC[s].get('arcen', 0); med_ = SEC[s].get('med', 0); u = ini
            if urb and pasos: ray += [affinity.rotate(p, -a, origin=(0, 0)) for p in cebra(u, u+3, SEC[s]['cal']) if not med_ or abs(p.centroid.x) > med_+.3]; u += 3.6
            if cede == 'ceda': ray += [brazo(a, u, u+.45, -w+i*.8+.15, -w+i*.8+.6) for i in range(int((w-med_)/.8))]; u += .45
            elif cede: ray.append(brazo(a, u, u+.45, -w+.1, -med_-.1 if med_ else -.1)); u += .45
            if med_: med.append((brazo(a, u+.2 if not pasos else ini+3.4, L+.5, -med_, med_), 's_hierba')); ray += [brazo(a, u+.6, min(u+4, L), k*5.1-.06, k*5.1+.06) for k in (-1, 1)]
            elif cede and u+.6 < L: ray.append(brazo(a, u+.3, L, -.06, .06))
        if not urb: b = cal.buffer(-SEC[br[0][1]]['arcen']+.075).difference(cal.buffer(-SEC[br[0][1]]['arcen']-.075)); g_ = unary_union([brazo(a, L-1.2, L, -60, 60) for a, *_ in br]); ray += [b.difference(g_), *[brazo(a, L-1.25, L, k*3.5-.075, k*3.5+.075) for a, *_ in br for k in (-1, 1)]]
        if redonda and not urb: ray.append(C.buffer(redonda[1]+.65, quad_segs=q_).difference(C.buffer(redonda[1]+.5, quad_segs=q_)))
        if len(br) == 2: ray.append(LineString([(0, -L), *[(5-5*cos(k), -5+5*sin(k)) for k in np.linspace(0, pi/2, q_)], (L, 0)]).buffer(.06, cap_style='flat'))
        med = [(m.intersection(caja), t) for m, t in med]; planta(M, bordes(cal, tot, raya=unary_union(ray), medianas=med, urbana=urb), bocas=[[(L*sin(math.radians(a))+k*30*cos(math.radians(a)), L*cos(math.radians(a))-k*30*sin(math.radians(a))) for k in (-1, 1)] for a, *_ in br])
        if redonda: R = redonda[1]; n = M.lados(28); M.piel([[(R*k*cos(2*pi*i/n), R*k*sin(2*pi*i/n), z) for i in range(n)] for k, z in ((.93, ZA-.05), (.8, ZA+R*.06), (.55, ZA+R*.12), (.25, ZA+R*.145), (.02, ZA+R*.15))[::1 if lv < 2 else 2]], 's_hierba', tapas=False)
    return f
def pcruce(n, br, L, nombre, notas='', **k): pon(n, cruce(br, L, **k), nombre, notas, clase_='cruce', ancho_m=2.*L, altura_calzada_m=ZC, conexiones=[con('ABCD'[i], L*sin(math.radians(a)), L*cos(math.radians(a)), a, s) for i, (a, s, _) in enumerate(br)])
R4 = (180, 90, 0, -90)
pcruce('Calle_Cruce', [(a, 'calle', 1) for a in R4], 15, 'Cruce de calles', 'Los semáforos van en las cuatro esquinas, junto a la línea de detención.'); pcruce('Calle_Cruce_T', [(180, 'calle', 0), (90, 'calle', 1), (0, 'calle', 0)], 15, 'Cruce de calles en T')
pcruce('Calle_Esquina', [(180, 'calle', 0), (90, 'calle', 0)], 12, 'Esquina de calle a 90°', r=4., pasos=False); pcruce('Calle_Rotonda', [(a, 'calle', 'ceda') for a in R4], 27, 'Rotonda urbana', 'El centro admite un árbol, una fuente o la estatua.', r=9., redonda=(13, 6))
pcruce('Avenida_Cruce', [(a, 'avenida', 1) for a in R4], 24, 'Cruce de avenidas', r=6.); pcruce('Avenida_Calle', [(180, 'avenida', 1), (90, 'calle', 1), (0, 'avenida', 1), (-90, 'calle', 1)], 24, 'Cruce de avenida y calle', r=6.)
pcruce('Carretera_Cruce', [(180, 'carretera', 0), (90, 'carretera', 1), (0, 'carretera', 0), (-90, 'carretera', 1)], 21, 'Cruce de carreteras', 'La que va de A a C tiene preferencia; en B y D hay que parar.', r=9.); pcruce('Carretera_Cruce_T', [(180, 'carretera', 0), (90, 'carretera', 1), (0, 'carretera', 0)], 21, 'Cruce de carreteras en T', 'En B hay que parar.', r=9.)
pcruce('Carretera_Rotonda', [(a, 'carretera', 'ceda') for a in R4], 36, 'Rotonda de carretera', r=14., redonda=(19, 10))

def fondo(g):
    lv = g.lv; q = (10, 5, 3)[lv]; c = Point(0, 14).buffer(8.5, quad_segs=q); cal = cierra(unary_union([box(-3.5, -20, 3.5, 14), c]), 6, lv).intersection(box(-30, 0, 30, 40)); tot = cierra(unary_union([box(-6.5, -20, 6.5, 14), Point(0, 14).buffer(11.5, quad_segs=q)]), 3, lv).intersection(box(-30, 0, 30, 40)).union(cal)
    planta(g.pieza('Suelo'), bordes(cal, tot, medianas=[(Point(0, 14).buffer(2.2, quad_segs=q), 's_hierba')]), bocas=[[(-30, 0), (30, 0)]])
pon('Calle_Fondo', fondo, 'Final de calle con vuelta', 'En la isleta cabe un árbol.', altura_calzada_m=ZC, clase_='cruce', conexiones=[con('A', 0, 0, 180, 'calle')])
def paso_a(a, b, L, medio=None):
    """transicion entre dos secciones: a en y = 0 y b en y = L"""
    A, B = SEC[a], SEC[b]
    def f(g):
        n = (10, 6, 4)[g.lv]; e = lambda k: k*k*(3-2*k); P = lambda x0, x1, s=1: Polygon([(s*(x0+(x1-x0)*e(i/n)), L*i/n) for i in range(n+1)]+[(-s*(x0+(x1-x0)*e(i/n)), L*i/n) for i in range(n, -1, -1)]); cal, tot = P(A['cal'], B['cal']), P(A['fin'], B['fin']); ra = []; M = g.pieza('Suelo')
        l = lambda x0, x1, w=.075, s=1: Polygon([(s*(x0+(x1-x0)*e(i/n))-w, L*i/n) for i in range(n+1)]+[(s*(x0+(x1-x0)*e(i/n))+w, L*i/n) for i in range(n, -1, -1)]); bo = [[(-40, y), (40, y)] for y in (0, L)]
        if a == 'calle' and b == 'carretera':
            ra = [box(-.06, 0, .06, L), *[l(3.35, 3.5, .075, k) for k in (-1, 1)]]; cor = L*.55; H = box(-40, 0, 40, cor); Hh = box(-40, cor, 40, L+1); u = bordes(cal.intersection(H), tot.intersection(H), raya=unary_union(ra)); v = bordes(cal.intersection(Hh), tot.intersection(Hh), raya=unary_union(ra), urbana=False); planta(M, u+v)
        elif a == 'autovia':
            m = Polygon([(-1.6, 0), (1.6, 0), (.25, L*.75), (-.25, L*.75)]); ra = [*[l(9.7, 3.5, .08, k) for k in (-1, 1)], *[Polygon([(k*(2.35-.09), 0), (k*(2.35+.09), 0), (k*.2, L*.86), (k*.02, L*.86)]) for k in (-1, 1)], box(-.09, L*.86, .09, L)]; planta(M, bordes(cal, tot, raya=unary_union(ra), medianas=[(m, 's_hierba')], urbana=False))
        else: ra = [box(-.06, y, .06, y+2) for y in np.arange(1, L, 4)]; planta(M, bordes(cal, tot, raya=unary_union(ra)))
    return f
def ptrans(n, a, b, L, nombre, notas=''): pon(n, paso_a(a, b, L), nombre, notas, altura_calzada_m=ZC, conexiones=[con('A', 0, 0, 180, a), con('B', 0, L, 0, b)])
ptrans('Paso_Calle_Carretera', 'calle', 'carretera', 12, 'Entrada al pueblo: de calle a carretera', 'Aquí va el cartel del pueblo.'); ptrans('Paso_Autovia_Carretera', 'autovia', 'carretera', 60, 'Final de autovía: de cuatro carriles a dos'); ptrans('Paso_Calle_Aparcamiento', 'calle', 'calle_aparcamiento', 6, 'De calle a calle con aparcamiento')

# ================= OBJETOS =================
def obj(n, fn, nombre, notas='', **k): pon(n, fn, nombre, notas, clase_='mueble', **k); MODELOS[n][1]['tipo'] = 'trafico'
GA, NG = 'galva', '#1b1d1f'
def cabeza(g, M, x, y, z, suf='', tam=1.):
    """caja de semaforo con sus tres luces, mirando a -y"""
    a = .17*tam; M.caja((x-a, y, z), (x+a, y+.2, z+.98*tam), 'metal', NG, bis=.03)
    for i, c in enumerate(('Verde', 'Amarillo', 'Rojo')):
        zz = z+(.17+.32*i)*tam; g.pieza(c+suf).torno((x, y+.01, zz), (0, -1, 0), [(.105*tam, 0), (.105*tam, .015), (.06*tam, .035), (0, .04)], 'M_Foco_'+c.lower(), n=14, tapas=False)
        if M.lv < 2: A = np.linspace(-.35, pi+.35, 7); M.piel([[(x+.125*tam*cos(t), y-d, zz+.125*tam*sin(t)) for t in A]+[(x+.115*tam*cos(t), y-d, zz+.115*tam*sin(t)) for t in A[::-1]] for d in (0, .17*tam)], 'metal', NG)
def semaforo(alto):
    def f(g):
        M = g.pieza('Semaforo'); H = 5.9 if alto else 3.2; M.torno((0, .12, -.4), (0, 0, 1), [(.16 if alto else .11, 0), (.16 if alto else .11, .8), (.09 if alto else .055, .95), (.07 if alto else .05, H+.4)], 'metal', GA, 12); cabeza(g, M, 0, -.12, 2.35)
        M.viga((0, .1, 2.6), (0, .06, 2.6), .08, .08, 'metal', NG)
        if alto: M.tubo([(0, .12, H-.1), (-1., .12, H+.15), (-4.4, .12, H+.2)], .055, 'metal', GA, 8, codo=.4); cabeza(g, M, -4.1, -.12, H-.75, '_2', 1.15); M.caja((-4.4, .08, H-.86), (-3.8, .1, H+.5), 'metal', NG)
        else: M.cil((0, .12, 3.2), (0, .12, 3.24), .06, 'metal', GA, n=8)
        # el de peatones mira a +x
        M.caja((.06, -.02, 2.0), (.24, .28, 2.62), 'metal', NG, bis=.02); [g.pieza(n).cara([(.245, .02, z), (.245, .24, z), (.245, .24, z+.24), (.245, .02, z+.24)], 'M_Foco_'+c) for n, c, z in (('Peaton_Verde', 'verde', 2.04), ('Peaton_Rojo', 'rojo', 2.34))]
        M.caja((-.05, .0, 1.05), (.05, .06, 1.25), 'metal', 'amarillo')
    return f
LU = ['Rojo', 'Amarillo', 'Verde']; obj('Semaforo_Calle', semaforo(0), 'Semáforo de calle', 'Mira a quien llega avanzando hacia +Z. Las luces se encienden cambiando el material, como en las señales de la vía.', luces=LU+['Peaton_Rojo', 'Peaton_Verde']); obj('Semaforo_Baculo', semaforo(1), 'Semáforo de báculo, sobre la calzada', 'El brazo sale hacia la izquierda.', luces=LU+[k+'_2' for k in LU]+['Peaton_Rojo', 'Peaton_Verde'])
def poste(n, w=.7, forma='disco', h=None, z=2.35, x2=0):
    def f(g):
        M = g.pieza('Senal'); xs = (-x2, x2) if x2 else (0,); [M.viga((x, .06, -.35), (x, .06, z+(h or w)*.45), .06, .06, 'metal', GA) for x in xs]; senal(M, 0, 0, z, n, w, forma, h); M.lv < 2 and [M.caja((x-.09, .012, z+k*(h or w)*.25-.02), (x+.09, .035, z+k*(h or w)*.25+.02), 'metal', GA) for x in xs for k in (-1, 1)]
    return f
for n, k, w, fo, t in (('Stop', 'stop', .75, 'oct', 'Stop'), ('Ceda', 'ceda', .85, 'inv', 'Ceda el paso'), ('Prohibido', 'prohibido', .7, 'disco', 'Dirección prohibida'), ('Limite_30', 'v30', .7, 'disco', 'Límite de 30'), ('Limite_50', 'v50', .7, 'disco', 'Límite de 50'), ('Limite_70', 'v70', .75, 'disco', 'Límite de 70'), ('Limite_90', 'v90', .8, 'disco', 'Límite de 90'), ('Limite_120', 'v120', .95, 'disco', 'Límite de 120'), ('Peatones', 'peatones', .65, 'cuadro', 'Paso de peatones'), ('Curva_Derecha', 'curva_d', .95, 'tri', 'Curva a la derecha'), ('Curva_Izquierda', 'curva_i', .95, 'tri', 'Curva a la izquierda'), ('Rotonda', 'rotonda', .7, 'disco', 'Rotonda'), ('Paso_Tren', 'tren', .95, 'tri', 'Peligro: paso a nivel'), ('Peligro', 'peligro', .95, 'tri', 'Peligro'), ('Obras', 'obras', .95, 'tri', 'Obras'), ('Ninos', 'ninos', .9, 'tri', 'Peligro: niños'), ('Prioridad', 'prioridad', .7, 'rombo', 'Calzada con prioridad'), ('Aparcamiento', 'parking', .65, 'cuadro', 'Aparcamiento'), ('No_Aparcar', 'no_aparcar', .6, 'disco', 'Prohibido aparcar'), ('Estacion', 'estacion', .65, 'cuadro', 'Estación de tren')): obj('Trafico_'+n, poste(k, w, fo), 'Señal de tráfico: '+t[0].lower()+t[1:], 'Mira a quien llega avanzando hacia +Z.')
obj('Cartel_Pueblo', poste('pueblo', 1.9, 'cuadro', .75, 1.9, .7), 'Cartel de entrada al pueblo', 'El juego puede cambiar el nombre escribiendo encima.'); obj('Panel_Direccion', poste('direccion', 2.4, 'cuadro', 1.42, 2.7, .85), 'Panel de direcciones')
def portico(g):
    """portico sobre una calzada de autovia: vano de 13 m"""
    M = g.pieza('Portico'); [(M.cil((x, 0, -.5), (x, 0, 7.6), .16, 'metal', GA, n=12), M.caja((x-.5, -.5, -.5), (x+.5, .5, .15), 'hormigon')) for x in (-6.9, 6.9)]; celosia(M, (-6.9, 0, 7.1), (6.9, 0, 7.1), .7, .8, 1.4, 'metal', GA, e=.07)
    for x in (-3.2, 3.2): senal(M, x, -.5, 7.1, 'autovia', 4.2, 'cuadro', 2.48); [M.viga((x+k*1.5, -.46, 6.0), (x+k*1.5, -.46, 8.2), .08, .06, 'metal', GA) for k in (-1, 1)]; [M.viga((x+k*1.5, -.46, z), (x+k*1.5, -.3, z), .06, .06, 'metal', GA) for k in (-1, 1) for z in (6.75, 7.45)]
obj('Portico_Autovia', portico, 'Pórtico de señales de autovía', 'Se centra sobre una de las dos calzadas (x = ±6,1 m).', galibo_m=5.8)
BIO = [(0, -.155), (.02, -.15), (.075, -.10), (.075, -.06), (.02, -.01), (.02, .01), (.075, .06), (.075, .10), (.02, .15), (0, .155)]
def bionda(fin):
    def f(g):
        M = g.pieza('Barrera'); L = 4; co = [L*i/(3, 2, 1)[g.lv] for i in range((4, 3, 2)[g.lv])]; pts = BIO if g.lv < 2 else [(0, -.155), (.07, -.1), (.07, .1), (0, .155)]; h = lambda y: .62-(.55*max(0, (y-.4)/3.6)**1.5 if fin else 0)
        M.piel([[(x, y, h(y)+z) for x, z in pts]+[(-.012, y, h(y)+.155), (-.012, y, h(y)-.155)] for y in co], 'metal', GA)
        for y in ((.0, 2.) if not fin else (0., 1.6)): M.perfil((-.09, y+.06, -.4), (-.09, y+.06, h(y)+.14), .12, .1, 'metal', GA, (1, 0, 0), 'U', .01); M.lv == 0 and M.tornillo((.02, y+.06, h(y)), (1, 0, 0), .018, .015, 'metal', 'gris')
    return f
obj('Quitamiedos', bionda(0), 'Quitamiedos', 'La cara lisa mira a +X. Se repite cada `largo_m` y se dobla.', largo_m=4, doblable=True); obj('Quitamiedos_Final', bionda(1), 'Final de quitamiedos', 'Baja hasta el suelo. Al principio se gira y se pone por el otro lado.', largo_m=4)
def jersey(g): P = [(-.3, 0), (-.3, .08), (-.17, .3), (-.09, .85), (.09, .85), (.17, .3), (.3, .08), (.3, 0)]; g.pieza('Barrera').piel([[(x, y, z) for x, z in P] for y in [.01+3.98*i/(3, 2, 1)[g.lv] for i in range((4, 3, 2)[g.lv])]], 'hormigon', None)
obj('Barrera_Hormigon', jersey, 'Barrera de hormigón', largo_m=4, doblable=True)
def hito(g): M = g.pieza('Hito'); p = lambda k, z: [(x*k, y*k, z) for x, y in ((-.06, -.05), (.06, -.05), (.05, .05), (-.05, .05))]; M.piel([p(1, -.2), p(1, .72)], 'metal', 'blanco'); M.piel([p(1.03, .72), p(1.03, .9)], 'metal', 'negro'); M.piel([p(1, .9), [(x, y, z) for x, y, z in ((-.06, -.05, .98), (.06, -.05, .98), (.05, .05, 1.05), (-.05, .05, 1.05))]], 'metal', 'blanco'); M.caja((-.035, -.056, .75), (.035, -.05, .87), 'metal', AMAR)
obj('Hito_Arista', hito, 'Hito de borde de carretera', 'Cada 50 m, a los dos lados.')
def cono(g): M = g.pieza('Cono'); M.caja((-.2, -.2, 0), (.2, .2, .035), 'metal', '#c2461a'); f = lambda z: .14-.115*(z-.035)/.7; [M.torno((0, 0, a), (0, 0, 1), [(f(a), 0), (f(b), b-a)], 'metal', c, 14, tapas=b > .7) for a, b, c in ((.035, .28, '#d9501c'), (.28, .4, 'blanco'), (.4, .54, '#d9501c'), (.54, .63, 'blanco'), (.63, .735, '#d9501c'))]
obj('Cono', cono, 'Cono de obra')
def valla(g):
    M = g.pieza('Valla')
    for z in (.55, .85): [M.caja((-1+i*.25, -.02, z), (-.75+i*.25, .02, z+.2), 'metal', ('#c02a1e', 'blanco')[i % 2], caras='yYzZ'+('x' if i == 0 else 'X' if i == 7 else '')) for i in range(8)]
    for x in (-.8, .8): [M.viga((x, s*.35, 0), (x, s*.03, 1.05), .05, .04, 'metal', GA, (1, 0, 0)) for s in (-1, 1)]
    g.pieza('Lampara').torno((-.8, 0, 1.12), (0, -1, 0), [(.09, -.04), (.09, .04)], 'M_Foco_amarillo', n=12); M.caja((-.86, -.04, 1.0), (-.74, .04, 1.05), 'metal', 'amarillo')
obj('Valla_Obra', valla, 'Valla de obra con luz', luces=['Lampara'])
if __name__ == '__main__': lanzar('carretera', MODELOS)
