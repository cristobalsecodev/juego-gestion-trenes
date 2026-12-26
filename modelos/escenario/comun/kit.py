"""Lo que comparten todos los modelos del escenario: constructor de mallas, montaje en tres niveles, animaciones, exportacion y comprobaciones.
Se dibuja en metros con x = derecha, y = avance (hacia donde corre la via) y z = altura sobre la cabeza del carril. Al montar se gira media vuelta, para que el avance quede hacia -Y en Blender y hacia +Z en el GLB y en Unity."""
import bpy, json, math, os, struct, sys, numpy as np
from mathutils import Matrix, Vector as V, geometry; from mathutils.bvhtree import BVHTree
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import hojas; from hojas import TIRAS, uv, uv_rot, alto
ESC = os.path.abspath(os.path.join(AQUI, '..')); RAIZ = os.path.abspath(os.path.join(ESC, '..', '..')); DATOS = os.path.join(RAIZ, 'datos', 'escenario'); sin, cos, pi, tan = math.sin, math.cos, math.pi, math.tan; Z = V((0, 0, 1))
GIRO = Matrix.Rotation(pi, 4, 'Z')

# ----- medidas del sistema de vias (contrato) -----
ANCHO = 1.668; EJE_CARRIL = .869; ALTO_CARRIL = .159; ENTREVIA = 4.5; ALFA = math.atan(1/9); R_DESVIO = 190.; TIERRA = -.70; TRAVIESA = .60; HILO = 5.30; ANDEN_X = 1.75; LIBRE_X = 2.15

# ----- colores de pintura (multiplican a las tiras claras) -----
COL = dict(blanco='#ffffff', gris='#8d9296', grisc='#b9bdbf', griso='#4c5054', negro='#1f2022', verde='#2f5a40', verdec='#6f9a7c', azul='#2d5580', azulc='#7fa3bf', rojo='#a5281e', amarillo='#dca21a', naranja='#c9601d', crema='#e6d8b4', ocre='#c99a55', marron='#5a4030', aluminio='#c8ccce', galva='#a9afb2', carbon='#2b2a2b', trigo='#c79a4e', arena='#b9a078', cemento='#c9c6be', madera='#a08466', gomma='#26262a', teja='#a55c3c', tierra='#8a7556', cobre='#9a6a45', vidrio='#9fc4bd', terrazo='#c4bdb0', granate='#6d2a26')
def lin(c):
    if not isinstance(c, str): return tuple(c)
    c = COL.get(c, c); q = [int(c[i:i+2], 16)/255 for i in (1, 3, 5)]; return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in q)
# materiales lisos, sin textura: cristales y luces. Las luces estan apagadas; el juego cambia el material por su version encendida
LISOS = {'M_Cristal': ((.05, .07, .08), .08, .45), 'M_Ventana': ((.035, .05, .06), .12, 1), 'M_Lampara': ((.75, .74, .68), .3, 1), 'M_Foco_rojo': ((.20, .008, .006), .12, 1), 'M_Foco_verde': ((.006, .12, .045), .12, 1), 'M_Foco_amarillo': ((.30, .15, .006), .12, 1), 'M_Foco_blanco': ((.35, .36, .34), .12, 1), 'M_Foco_azul': ((.01, .04, .22), .12, 1), 'M_Agua': ((.02, .05, .05), .05, 1), 'M_Colada': ((1., .30, .03), .6, 1)}

class Malla:
    def __init__(s, lv): s.lv = lv; s.v = []; s.f = []; s.uv = []; s.c = []; s.m = []; s.pr = []; s.n = 0; s.T = Matrix(); s.ang = 40; s.mezcla = 0; s.bisel = 0; s.fino = 1.; s.az = np.random.default_rng(11)
    def en(s, pos=(0, 0, 0), giro=0, eje='Z'): return _En(s, Matrix.Translation(pos) @ Matrix.Rotation(math.radians(giro), 4, eje))
    def _cara(s, p, u, tira, c, nuevo=False):
        if nuevo: s.n += 1
        b = len(s.v); s.v += [s.T @ V(q) for q in p]; s.f.append(tuple(range(b, b+len(p)))); s.uv.append(u); s.c.append(lin(c) if c is not None else (1, 1, 1)); s.pr.append(s.n); s.m.append(tira if tira in LISOS else 'M_Rotulos' if tira == 'rot' else 'M_'+TIRAS[tira][0])
    def cara(s, p, tira, c=None, eje=None, mundo=False, nuevo=True, des=None):
        """poligono convexo visto por fuera en sentido antihorario. La textura va a escala real y se parte cuando la cara es mas alta que la tira.
        eje: direccion del dibujo; por defecto, la horizontal en las paredes y el lado mas largo en lo demas. mundo: coordenadas absolutas, para que caras vecinas casen"""
        p = [V(q) for q in p]
        if nuevo: s.n += 1
        if tira in LISOS: return s._cara(p, [(0, 0)]*len(p), tira, None)
        n = geometry.normal(p) if len(p) > 3 else (p[1]-p[0]).cross(p[2]-p[0]).normalized()
        if n.length < .5: return
        if eje is None: eje = Z.cross(n) if abs(n.z) < .75 else max(((p[i]-p[i-1]) for i in range(len(p))), key=lambda e: e.length)
        eje = V(eje); eje = eje-n*eje.dot(n)
        if eje.length < 1e-6: eje = n.orthogonal()
        eje.normalize(); w = n.cross(eje); a = [q.dot(eje) for q in p]; b = [q.dot(w) for q in p]; H = alto(tira)
        if mundo: b0 = 0
        else: b0 = min(b); a0 = min(a); d = des if des is not None else (float(s.az.random())*4 if max(a)-a0 < 3 else 0); a = [x-a0+d for x in a]
        b = [x-b0 for x in b]; lo, hi = min(b), max(b)
        if s.lv == 2 and hi-lo < 3.5*H and not mundo: k = min(1, H/max(hi-lo, 1e-6)); return s._cara(p, [uv(tira, x*k, y*k) for x, y in zip(a, b)], tira, c)
        k0, k1 = math.floor(lo/H+3e-3), math.ceil(hi/H-3e-3)
        if k1-k0 <= 1: return s._cara(p, [uv(tira, x, y-k0*H) for x, y in zip(a, b)], tira, c)
        q = [(p[i], a[i], b[i]) for i in range(len(p))]
        for k in range(k0, k1):
            r = _corta(_corta(q, k*H, 1), (k+1)*H, -1)
            if len(r) > 2: s._cara([x[0] for x in r], [uv(tira, x[1]+s.mezcla*((k*k*1.37+k*.71) % 5), x[2]-k*H) for x in r], tira, c)
    def poli(s, p, tira, c=None, huecos=(), **k):                # poligono cualquiera, con huecos
        L = [[V(q) for q in p]]+[[V(q) for q in h] for h in huecos]; t = [q for l in L for q in l]; n = V((0, 0, 0))
        for i in range(len(p)): n += L[0][i-1].cross(L[0][i])
        s.n += 1
        for f in geometry.tessellate_polygon(L):
            q = [t[i] for i in f]; e = (q[1]-q[0]).cross(q[2]-q[0])
            if e.length > 3e-7: s.cara(q if e.dot(n) > 0 else q[::-1], tira, c, nuevo=False, **{'mundo': True, **k})
    def rot(s, p, nombre, c=None): s._cara(p, [uv_rot(nombre, *q) for q in ((0, 0), (1, 0), (1, 1), (0, 1))], 'rot', c, True)      # cartel: esquinas desde abajo a la izquierda, segun se mira
    def placa(s, c, w, nombre, forma='cuadro', h=None, dorso='grisc', e=.004):
        """cartel plano que se mira desde -y, con su dorso. forma: cuadro, disco o rombo; en el rombo w es la diagonal"""
        c = V(c); h = h or w; q = {'cuadro': [(0, 0), (1, 0), (1, 1), (0, 1)], 'rombo': [(.5, 0), (1, .5), (.5, 1), (0, .5)], 'disco': [(.5+.5*cos(2*pi*(i+.5)/n), .5+.5*sin(2*pi*(i+.5)/n)) for n in (s.lados(22),) for i in range(n)]}[forma]; p = [c+V(((a-.5)*w, 0, (b-.5)*h)) for a, b in q]; s._cara(p, [uv_rot(nombre, *x) for x in q], 'rot', None, True); s.cara([v+V((0, e, 0)) for v in p[::-1]], 'metal', dorso)
        s.n += 1
        for i in range(len(p)): a, b = p[i-1], p[i]; s.cara([b, a, a+V((0, e, 0)), b+V((0, e, 0))], 'metal', dorso, nuevo=False)
    def caja(s, a, b, tira, c=None, bis=0, caras='xXyYzZ', eje=None, mundo=False):
        """bis: chaflan, solo de cerca. caras: cuales se dibujan (minuscula, la del lado menor)"""
        x0, y0, z0 = (min(q) for q in zip(a, b)); x1, y1, z1 = (max(q) for q in zip(a, b))
        bis = bis or (s.bisel if caras == 'xXyYzZ' and s.lv == 0 and .07 < min(abs(p-q) for p, q in zip(a, b)) and max(abs(p-q) for p, q in zip(a, b)) < 9 else 0)
        if bis and s.lv == 0 and min(x1-x0, y1-y0, z1-z0) > 2.2*bis:
            d = (x1-x0, y1-y0, z1-z0); e = d.index(max(d)); i, j = [q for q in range(3) if q != e]; lo, hi = (x0, y0, z0), (x1, y1, z1)
            def P(t, q): r = [0, 0, 0]; r[e] = t; r[i], r[j] = q; return r
            o = lambda m: [(lo[i]+m, lo[j]+bis), (lo[i]+bis, lo[j]+m), (hi[i]-bis, lo[j]+m), (hi[i]-m, lo[j]+bis), (hi[i]-m, hi[j]-bis), (hi[i]-bis, hi[j]-m), (lo[i]+bis, hi[j]-m), (lo[i]+m, hi[j]-bis)]
            return s.piel([[P(lo[e], q) for q in o(bis*.7)], [P(lo[e]+bis, q) for q in o(0)], [P(hi[e]-bis, q) for q in o(0)], [P(hi[e], q) for q in o(bis*.7)]], tira, c)
        F = {'x': [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], 'X': [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], 'y': [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], 'Y': [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], 'z': [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], 'Z': [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]}
        s.n += 1
        for k in caras: s.cara(F[k], tira, c, eje=eje, mundo=mundo, nuevo=False)
    def piel(s, an, tira, c=None, tapas=True, cierra=False, abierto=False):
        """une anillos de puntos (vistos desde el final, en sentido horario o antihorario: se corrige solo). tira puede ser una lista, una por lado del perfil. El dibujo corre de un anillo al siguiente. cierra: el ultimo enlaza con el primero; abierto: el perfil no se cierra"""
        TT = tira if isinstance(tira, (list, tuple)) else None; tira = TT[0] if TT else tira; an = [[V(q) for q in a] for a in an]; m = len(an[0]); H = alto(tira) if tira not in LISOS else 1; cen = [sum(a, V((0, 0, 0)))/m for a in an]; s.n += 1; t = V((0, 0, 0))
        for i in range(m): t += (an[0][i-1]-cen[0]).cross(an[0][i]-cen[0])
        d = next((cen[i]-cen[0] for i in range(1, len(an)) if (cen[i]-cen[0]).length > 1e-6), t)
        if t.length < 1e-9:
            t = V((0, 0, 0)); a = max(an, key=lambda r: sum((q-r[0]).length for q in r)); k = sum(a, V((0, 0, 0)))/m
            for i in range(m): t += (a[i-1]-k).cross(a[i]-k)
        rev = t.dot(d) < 0
        if rev: an = [a[::-1] for a in an]; TT = TT and [TT[(m-2-j) % m] for j in range(m)]
        L = [0]
        for a, b in zip(an, an[1:]+an[:1]): L.append(L[-1]+max((cen_(b)-cen_(a)).length, sum((b[i]-a[i]).length for i in range(m))/m*.999))
        per = [(an[0][(i+1) % m]-an[0][i]).length for i in range(m)]; ref = max(range(len(an)), key=lambda r: sum((an[r][(i+1) % m]-an[r][i]).length for i in range(m))); per = [(an[ref][(i+1) % m]-an[ref][i]).length for i in range(m)]; ac = np.concatenate([[0], np.cumsum(per)]); des = float(s.az.random())*5
        for i in range(len(an) if cierra else len(an)-1):
            a, b = an[i], an[(i+1) % len(an)]
            for j in range(m-1 if abierto else m):
                if TT: tira = TT[j]; H = alto(tira)
                k = (j+1) % m; v0, v1 = ac[j], ac[j+1]
                if TT: v0, v1 = max(0, (H-per[j])/2), min(H, (H+per[j])/2)
                w = math.floor(v0/H+1e-6)*H; v0, v1 = v0-w, v1-w
                if v1 > H: v0, v1 = (max(0, H-(v1-v0)), H)
                P = [a[j], a[k], b[k], b[j]]; U = [(L[i], v0), (L[i], v1), (L[i+1], v1), (L[i+1], v0)]; q, u = [], []
                for x, y in zip(P, U):
                    if not q or (x-q[-1]).length > 1e-6: q.append(x); u.append(y)
                if len(q) > 2 and (q[0]-q[-1]).length < 1e-6: q.pop(); u.pop()
                if len(q) > 2: s._cara(q, [(0, 0)]*len(q) if tira in LISOS else [uv(tira, x+des, y) for x, y in u], tira, c)
        if tapas and not cierra and not abierto:
            for a, o in ((an[0][::-1], 0), (an[-1], 1)):
                if max((q-a[0]).length for q in a) > 1e-4: s.poli(a, tira, c, mundo=False) if m > 4 else s.cara(a, tira, c)
    def viga(s, a, b, w, h, tira, c=None, arriba=(0, 0, 1), bis=0):
        """barra de seccion w x h entre dos puntos; h es la medida en la direccion 'arriba'"""
        a, b = V(a), V(b); d = (b-a).normalized(); x = d.cross(V(arriba))
        if x.length < 1e-3: x = d.cross(V((0, 1, 0))) if abs(d.y) < .9 else d.cross(V((1, 0, 0)))
        x.normalize(); y = x.cross(d); k = bis if s.lv == 0 else 0; q = [(w/2, h/2-k), (w/2-k, h/2), (k-w/2, h/2), (-w/2, h/2-k), (-w/2, k-h/2), (k-w/2, -h/2), (w/2-k, -h/2), (w/2, k-h/2)] if k else [(w/2, h/2), (-w/2, h/2), (-w/2, -h/2), (w/2, -h/2)]; s.piel([[p+x*i+y*j for i, j in q] for p in (a, b)], tira, c)
    def perfil(s, a, b, h, w, tira, c=None, arriba=(0, 0, 1), forma='I', e=.012):
        """perfil laminado: I, L, U o T. Lejos es una barra maciza"""
        if s.lv == 2: return s.viga(a, b, w, h, tira, c, arriba)
        a, b = V(a), V(b); d = (b-a).normalized(); x = d.cross(V(arriba))
        if x.length < 1e-3: x = d.cross(V((0, 1, 0))) if abs(d.y) < .9 else d.cross(V((1, 0, 0)))
        x.normalize(); y = x.cross(d); W, H, t = w/2, h/2, e/2
        q = {'I': [(W, H), (-W, H), (-W, H-e), (-t, H-e), (-t, e-H), (-W, e-H), (-W, -H), (W, -H), (W, e-H), (t, e-H), (t, H-e), (W, H-e)], 'L': [(-W, H), (-W, -H), (W, -H), (W, e-H), (e-W, e-H), (e-W, H)], 'U': [(W, H), (-W, H), (-W, -H), (W, -H), (W, e-H), (e-W, e-H), (e-W, H-e), (W, H-e)], 'T': [(W, H), (-W, H), (-W, H-e), (-t, H-e), (-t, -H), (t, -H), (t, H-e), (W, H-e)]}[forma]
        s.piel([[p+x*i+y*j for i, j in q] for p in (a, b)], tira, c)
    def lados(s, n): return max(3 if n < 7 else 4 if n < 12 else 6, round(n*(s.fino, .62, .4)[s.lv]))
    def cil(s, a, b, r, tira, c=None, r1=None, n=12, tapas=True):
        a, b = V(a), V(b); s.torno(a, b-a, [(r, 0), (r if r1 is None else r1, (b-a).length)], tira, c, n, tapas)
    def torno(s, o, d, prof, tira, c=None, n=16, tapas=True, gira=0):
        """prof: [(radio, distancia a lo largo de d)]. En piezas gordas el dibujo rodea; en las finas va a lo largo"""
        o, d = V(o), V(d).normalized(); x = d.orthogonal().normalized() if abs(d.z) < .999 else V((1, 0, 0)); y = d.cross(x); n = s.lados(n); A = [2*pi*(i+.5)/n+gira for i in range(n)]; R = max(r for r, _ in prof)
        if R < .2 or tira in LISOS: return s.piel([[o+d*t+(x*cos(a)+y*sin(a))*r for a in A] for r, t in prof], tira, c, tapas)
        s.n += 1; g = s.n; ang = [2*pi*i/n for i in range(n+1)]; H = alto(tira); L = 0; vu = max(1, round(2*pi*R*TIRAS[tira][3]/TIRAS[tira][4]))*TIRAS[tira][4]/TIRAS[tira][3] if 2*pi*R > 6 else 2*pi*R
        for (r0, t0), (r1, t1) in zip(prof, prof[1:]):
            l = math.hypot(r1-r0, t1-t0); m = max(1, math.ceil(l/H-1e-6)) if s.lv < 2 else max(1, round(l/H/3)); m = max(1, math.ceil(m/(1, 2, 2)[s.lv])) if s.mezcla else m; e = l/m
            if l < 1e-6: continue
            for k in range(m):
                du = s.mezcla*((L*L*1.37+L*.71) % 5); p, q = k/m, (k+1)/m; ra, rb = r0+(r1-r0)*p, r0+(r1-r0)*q; ta, tb = t0+(t1-t0)*p, t0+(t1-t0)*q; va, vb = (L % H, L % H+e) if L % H+e <= H else (0, min(e, H))
                for i in range(n):
                    P = [(ra, ta, i, va), (ra, ta, i+1, va), (rb, tb, i+1, vb), (rb, tb, i, vb)]
                    if ra < 1e-6: P.pop(0)
                    elif rb < 1e-6: P.pop(2)
                    s._cara([o+d*h+(x*cos(ang[j % n]+gira)+y*sin(ang[j % n]+gira))*r for r, h, j, _ in P], [uv(tira, ang[j]/2/pi*vu+du, w) for _, _, j, w in P], tira, c)
                L += e
        s.n = g
        if tapas:
            for (r, t), z in ((prof[0], -1), (prof[-1], 1)):
                if r > 1e-4: q = [o+d*t+(x*cos(a+gira)+y*sin(a+gira))*r for a in ang[:n]]; s.poli(q if z > 0 else q[::-1], tira, c)
    def tubo(s, p, r, tira, c=None, n=8, codo=0, cierra=False):
        """tubo por una lista de puntos; codo redondea las esquinas"""
        p = [V(q) for q in p]
        if codo and s.lv < 2:
            q = [p[0]]
            for a, b, d in zip(p, p[1:], p[2:]):
                k = min(codo, (b-a).length*.45, (d-b).length*.45); i, f = b+(a-b).normalized()*k, b+(d-b).normalized()*k; m = 3 if s.lv == 0 else 2; q += [i*(1-t)**2+b*2*t*(1-t)+f*t*t for t in np.linspace(0, 1, m+1)]
            p = q+[p[-1]]
        n = s.lados(n); an = []; N = len(p); d0 = (p[1]-p[0]).normalized(); x = d0.orthogonal().normalized()
        for i in range(N):
            d = ((p[(i+1) % N]-p[i]).normalized()+(p[i]-p[i-1]).normalized()) if cierra or 0 < i < N-1 else (p[1]-p[0] if i == 0 else p[-1]-p[-2]); d.normalize(); x = (x-d*x.dot(d)).normalized(); y = d.cross(x); an.append([p[i]+(x*cos(2*pi*(j+.5)/n)+y*sin(2*pi*(j+.5)/n))*r for j in range(n)])
        s.piel(an, tira, c, True, cierra)
    def prisma(s, p, eje, a, b, tira, c=None, huecos=()):
        """extruye un poligono plano (con huecos) entre a y b. eje 'x': puntos (y, z); 'y': (x, z); 'z': (x, y)"""
        f = {'x': lambda q, t: V((t, q[0], q[1])), 'y': lambda q, t: V((q[0], t, q[1])), 'z': lambda q, t: V((q[0], q[1], t))}[eje]; a, b = min(a, b), max(a, b); ar = lambda P: sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P))); g = -1 if eje == 'y' else 1
        p = list(p) if ar(p)*g > 0 else list(p)[::-1]; hs = [list(h) if ar(h)*g > 0 else list(h)[::-1] for h in huecos]; s.poli([f(q, b) for q in p], tira, c, [[f(q, b) for q in h] for h in hs]); s.poli([f(q, a) for q in p[::-1]], tira, c, [[f(q, a) for q in h] for h in hs]); s.n += 1
        for P, r in [(p, 0)]+[(h, 1) for h in hs]:
            for i in range(len(P)): q = [f(P[i-1], a), f(P[i], a), f(P[i], b), f(P[i-1], b)]; s.cara(q[::-1] if r else q, tira, c, nuevo=False)
    def muro(s, a, b, z0, z1, e, tira, c=None, huecos=(), dentro=None, cd=None, remate=True, jamba=None, puntas=True):
        """pared recta de a a b (x, y) con la cara de fuera a la derecha segun se avanza y el grosor hacia la izquierda. huecos: (u0, u1, z0, z1), medidos desde a"""
        a, b = V((*a, 0)), V((*b, 0)); d = (b-a); L = d.length; d.normalize(); n = V((d.y, -d.x, 0)); us = sorted({0, L, *[q for h in huecos for q in h[:2]]}); P = lambda u, z, k: a+d*u+Z*z-n*(e*k); dentro = dentro or tira; cd = cd if cd is not None else c; s.n += 1
        for u0, u1 in zip(us, us[1:]):
            m = (u0+u1)/2; hs = sorted((h[2], h[3]) for h in huecos if h[0] < m < h[1]); z = z0
            for h0, h1 in hs+[(z1, z1)]:
                if h0-z > 1e-4: s.cara([P(u0, z, 0), P(u1, z, 0), P(u1, h0, 0), P(u0, h0, 0)], tira, c, mundo=True, nuevo=False); e and s.cara([P(u1, z, 1), P(u0, z, 1), P(u0, h0, 1), P(u1, h0, 1)], dentro, cd, mundo=True, nuevo=False)
                z = max(z, h1)
        j = jamba or tira
        for u0, u1, h0, h1 in huecos:
            if not e: break
            s.n += 1; s.cara([P(u0, h0, 0), P(u0, h1, 0), P(u0, h1, 1), P(u0, h0, 1)][::-1], j, c, nuevo=False); s.cara([P(u1, h0, 0), P(u1, h1, 0), P(u1, h1, 1), P(u1, h0, 1)], j, c, nuevo=False); s.cara([P(u0, h1, 0), P(u1, h1, 0), P(u1, h1, 1), P(u0, h1, 1)][::-1], j, c, nuevo=False)
            if h0 > z0+1e-4: s.cara([P(u0, h0, 0), P(u1, h0, 0), P(u1, h0, 1), P(u0, h0, 1)], j, c, nuevo=False)
        if remate and e:
            s.cara([P(0, z1, 0), P(L, z1, 0), P(L, z1, 1), P(0, z1, 1)], tira, c); s.cara([P(0, z0, 1), P(L, z0, 1), P(L, z0, 0), P(0, z0, 0)], tira, c)
            if puntas: s.cara([P(0, z0, 1), P(0, z0, 0), P(0, z1, 0), P(0, z1, 1)], tira, c); s.cara([P(L, z0, 0), P(L, z0, 1), P(L, z1, 1), P(L, z1, 0)], tira, c)
    def suelo(s, xs, ys, f, tira, c=None):                       # superficie z = f(x, y) con la textura en coordenadas absolutas
        s.n += 1
        for x0, x1 in zip(xs, xs[1:]):
            for y0, y1 in zip(ys, ys[1:]): s.cara([(x0, y0, f(x0, y0)), (x1, y0, f(x1, y0)), (x1, y1, f(x1, y1)), (x0, y1, f(x0, y1))], tira, c, eje=(0, 1, 0), mundo=True, nuevo=False)
    def monton(s, rx, ry, h, tira, c=None, n=20, m=4, sem=1, ruido=.10, exp=1.):
        """monton de granel apoyado en z = 0"""
        n, m = s.lados(n), max(2, m-s.lv); on = lambda q, a: ruido*(sin(3*a+sem)+.7*sin(5*a+2*sem+5*q)+.5*sin(8*a+3*sem-7*q))      # el mismo bulto en los tres niveles
        def g(i, j): q, a = i/m, 2*pi*(j % n)/n; e = on(q, a); return V((rx*q*cos(a)*(1+e*.5), ry*q*sin(a)*(1+e*.5), h*(1-q**1.15)**exp*(1+(e if 0 < i < m else 0))))
        s.n += 1; s.poli([g(m, j) for j in range(n)][::-1], tira, c)
        for i in range(m):
            for j in range(n):
                q = [g(i, j), g(i+1, j), g(i+1, j+1), g(i, j+1)]; [s.cara(f, tira, c, eje=(0, 1, 0), mundo=True, nuevo=False) for f in ((q[:3], (q[0], q[2], q[3])) if i else (q[:3],))]
    def tornillo(s, p, d, r=.018, h=.02, tira='v_oxido', c=None):
        if s.lv == 0: p, d = V(p), V(d).normalized(); s.cil(p-d*.004, p+d*h, r, tira, c, n=6)
    def escalera(s, x, y, z0, z1, d=(0, -1), an=.42, tira='metal', c='gris', aros=False):
        """escalera de mano pegada a una pared; d: hacia donde mira"""
        d = V((*d, 0)); t = V((-d.y, d.x, 0)); o = V((x, y, 0))+d*.16
        for k in (-1, 1): s.viga(o+t*k*an/2+Z*z0, o+t*k*an/2+Z*(z1+(.9 if aros else 0)), .05, .02, tira, c, d)
        for i in range(int((z1-z0)/.3)+1) if s.lv < 2 else (): s.cil(o-t*an/2+Z*(z0+.15+.3*i), o+t*an/2+Z*(z0+.15+.3*i), .012, tira, c, n=5, tapas=False)
        if aros and s.lv < 2:
            q = lambda a, z: o+Z*z+t*(.36*sin(a))+d*(.34-.36*cos(a)+.02); zs = np.arange(z0+2.2, z1+.9, .9)
            for z in zs: s.tubo([q(a, z) for a in np.linspace(.62, 2*pi-.62, 8)], .014, tira, c, 4)
            for a in (1.6, pi, 2*pi-1.6): s.viga(q(a, zs[0]), q(a, zs[-1]), .04, .006, tira, c, d)
    def barandilla(s, p, h=1.0, tira='metal', c='amarillo', paso=1.6, r=.022):
        """pasamanos, barra intermedia y montantes a lo largo de una linea de puntos"""
        p = [V(q) for q in p]
        for a, b in zip(p, p[1:]):
            L = (b-a).length; n = max(1, round(L/paso)); [s.cil(a+Z*z, b+Z*z, r*k, tira, c, n=6, tapas=False) for z, k in ((h, 1), (h*.5, .7))[:2 if s.lv < 2 else 1]]
            for i in range(n+1) if s.lv < 2 else (0, n): q = a+(b-a)*i/n; s.cil(q, q+Z*h, r, tira, c, n=6, tapas=False)
    def espejo(s): s.v = [V((-v.x, v.y, v.z)) for v in s.v]; s.f = [f[::-1] for f in s.f]; s.uv = [u[::-1] for u in s.uv]
def cen_(a): return sum(a, V((0, 0, 0)))/len(a)
class _En:
    def __init__(s, m, T): s.m, s.t = m, T
    def __enter__(s): s.a = s.m.T; s.m.T = s.a @ s.t; return s.m
    def __exit__(s, *_): s.m.T = s.a
def _corta(q, k, sg):
    r = []
    for i in range(len(q)):
        a, b = q[i-1], q[i]; da, db = (a[2]-k)*sg, (b[2]-k)*sg
        if (da > 1e-9 and db < -1e-9) or (da < -1e-9 and db > 1e-9): t = da/(da-db); r.append((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, k))
        if db >= -1e-9: r.append(b)
    return r

# ================= MODELO =================
class Modelo:
    """lo que recibe cada funcion de dibujo: piezas, nodos y animaciones de un nivel"""
    def __init__(s, nombre, lv): s.nombre, s.lv = nombre, lv; s.p = {}; s.nod = []; s.an = []; s.esp = False; s.sin_ao = set(); s.vecinos = []
    def pieza(s, n, origen=(0, 0, 0), padre=None):
        """malla de una pieza. Se dibuja en su sitio; origen es su punto de giro"""
        if n not in s.p: s.p[n] = (Malla(s.lv), V(origen), padre)
        return s.p[n][0]
    def nodo(s, n, pos, giro=0, padre=None): s.nod.append((n, V(pos), giro, padre))           # punto vacio; giro: grados hacia la derecha de su frente
    def gira(s, pieza, pista, eje, claves): s.an.append((pieza, pista, 'g', eje, claves))         # claves: [(segundo, grados)]
    def mueve(s, pieza, pista, claves): s.an.append((pieza, pista, 'm', None, claves))           # claves: [(segundo, (x, y, z))]
    def recorre(s, pieza, pista, claves): s.an.append((pieza, pista, 'r', None, claves))         # claves: [(segundo, desplazamiento, cuaternion)]; para lo que sigue un camino

_mat = {}
def material(n):
    m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_backface_culling = True; m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']
    if n in LISOS:
        c, r, a = LISOS[n]; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Alpha'].default_value = a
        if n == 'M_Colada': b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = 3.          # metal fundido: brilla siempre
        if a < 1: m.surface_render_method = 'BLENDED'
        return m
    h = n[2:]
    def tx(t, cs):                                               # imagen minima: la de verdad se enlaza al escribir el GLB
        q = f'{h}_{t}'; i = bpy.data.images.get(q)
        if not i: i = bpy.data.images.new(q, 8, 8); i.colorspace_settings.name = cs; i.pack()
        k = N.new('ShaderNodeTexImage'); k.image = i; return k.outputs[0]
    nm = N.new('ShaderNodeNormalMap'); L.new(tx('Normal', 'Non-Color'), nm.inputs[1]); L.new(nm.outputs[0], b.inputs['Normal']); va = N.new('ShaderNodeVertexColor'); va.layer_name = 'Color'; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    L.new(tx('Color', 'sRGB'), mx.inputs[6]); L.new(va.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], b.inputs['Base Color']); sp = N.new('ShaderNodeSeparateColor'); L.new(tx('ORM', 'Non-Color'), sp.inputs[0]); L.new(sp.outputs[1], b.inputs['Roughness']); L.new(sp.outputs[2], b.inputs['Metallic']); return m

def _objeto(M, nombre, origen, sombra=None):
    """de Malla a objeto: suelda los vertices de cada pieza, suaviza por angulo y pone color por esquina"""
    d = {}; vs = []; F = []
    for c, (f, p) in enumerate(zip(M.f, M.pr)):
        r = []; u = []
        for i, w in zip(f, M.uv[c]):
            v = M.v[i]; k = (p, round(v.x, 4), round(v.y, 4), round(v.z, 4))
            if k not in d: d[k] = len(vs); vs.append(GIRO @ (v-origen))
            if d[k] not in r: r.append(d[k]); u.append(w)
        F.append(r); M.uv[c] = u
    bien = [i for i, r in enumerate(F) if len(r) > 2]; ma = sorted({M.m[i] for i in bien}); me = bpy.data.meshes.new(nombre); me.from_pydata(vs, [], [F[i] for i in bien]); [me.materials.append(material(m)) for m in ma]
    me.polygons.foreach_set('material_index', [ma.index(M.m[i]) for i in bien]); me.polygons.foreach_set('use_smooth', [True]*len(bien)); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.array([x for i in bien for q in M.uv[i] for x in q], np.float32)); at = me.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER')
    c = np.array([(*M.c[i], 1) for i in bien for _ in M.uv[i]], np.float32); at.data.foreach_set('color', c.ravel()); me.color_attributes.active_color = at; me.set_sharp_from_angle(angle=math.radians(M.ang)); me.update(); o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o); return o

def _sombra(objs, extra=(), R=.9, fuerza=.7):
    """oscurece los rincones con el color de vertice"""
    vv, ff = [], []; bpy.context.view_layer.update()
    for o, D in [(o, Matrix()) for o in objs]+[(o, d) for o in objs for d in extra]:
        b = len(vv); mw = D @ o.matrix_world; vv += [mw @ v.co for v in o.data.vertices]; ff += [[b+i for i in p.vertices] for p in o.data.polygons]
    bvh = BVHTree.FromPolygons(vv, ff); N = 14; dirs = []
    for i in range(N): z = 1-(i+.5)/N; r = math.sqrt(1-z*z); a = i*2.39996; dirs.append(V((r*cos(a), r*sin(a), z)))
    T = sum(d.z for d in dirs)
    for o in objs:
        me = o.data; mw = o.matrix_world; r3 = mw.to_3x3(); at = me.color_attributes['Color']; c = np.empty(len(me.loops)*4, np.float32); at.data.foreach_get('color', c); c = c.reshape(-1, 4); cache = {}; co = [mw @ v.co for v in me.vertices]; cn = me.corner_normals
        for p in me.polygons:
            ce = mw @ p.center; lado = max((co[p.vertices[i]]-co[p.vertices[i-1]]).length for i in range(len(p.vertices))); peso = 1 if lado < 1.5 else max(.25, 1.5/lado)
            for li, vi in zip(p.loop_indices, p.vertices):
                n = (r3 @ cn[li].vector).normalized(); k = (vi, round(n.x, 1), round(n.y, 1), round(n.z, 1))
                if k not in cache:
                    w = co[vi]+n*.008+(ce-co[vi]).normalized()*min(.03, (ce-co[vi]).length*.2); q = n.to_track_quat('Z', 'Y'); hit = 0
                    for d in dirs:
                        h = bvh.ray_cast(w, q @ d, R)
                        if h[0] is not None: hit += d.z*(1-h[3]/R)
                    cache[k] = hit/T
                c[li, :3] *= 1-fuerza*peso*cache[k]
        at.data.foreach_set('color', c.ravel())

def _animar(o, pista, tipo, eje, claves, fps=30):
    act = bpy.data.actions.new(f'{pista}|{o.name}'); o.animation_data_create(); o.animation_data.action = act; base = o.location.copy(); rot = o.rotation_euler.copy()
    if tipo == 'r': o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (1, 0, 0, 0); ant = None
    for t, k in claves:
        if tipo == 'r':
            q = k[1].copy(); q.x, q.y = -q.x, -q.y; q = q if ant is None or q.dot(ant) >= 0 else -q; ant = q; o.location = base+V((-k[0].x, -k[0].y, k[0].z)); o.rotation_quaternion = q; o.keyframe_insert('location', frame=1+t*fps); o.keyframe_insert('rotation_quaternion', frame=1+t*fps); continue
        if tipo == 'g': i = 'xyz'.index(eje); o.rotation_euler[i] = rot[i]+math.radians(k)*(-1 if i < 2 else 1); o.keyframe_insert('rotation_euler', frame=1+t*fps)       # el giro de media vuelta invierte x e y
        else: o.location = base+V((-k[0], -k[1], k[2])); o.keyframe_insert('location', frame=1+t*fps)
    for l in act.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    sl = o.animation_data.action_slot; o.animation_data.action = None; tr = o.animation_data.nla_tracks.new(); tr.name = pista; st = tr.strips.new(pista, 1, act); st.action_slot = sl; tr.mute = True; o.location = base; o.rotation_euler = rot
    if tipo == 'r': o.rotation_quaternion = (1, 0, 0, 0)

def montar(nombre, fn, lv):
    """monta un nivel en la escena y devuelve sus objetos"""
    g = Modelo(nombre, lv); fn(g); q = f'_LOD{lv}' if lv else ''; sc = bpy.context.scene; root = bpy.data.objects.new(nombre+q, None); sc.collection.objects.link(root); O = {None: root}; mallas = []; ori = {None: V((0, 0, 0))}; sg = -1 if g.esp else 1; E = lambda v: V((v.x*sg, v.y, v.z))
    for n, (M, o_, padre) in g.p.items():
        if not M.f: continue
        if g.esp: M.espejo()
        o = _objeto(M, n+q, E(o_)); O[n] = o; ori[n] = E(o_); o.parent = O[padre]; o.location = GIRO @ (ori[n]-ori[padre]); mallas += [o] if n not in g.sin_ao and all(m.name not in LISOS for m in o.data.materials) else []
    for n, p, a, padre in g.nod: o = bpy.data.objects.new(n+q, None); sc.collection.objects.link(o); o.parent = O[padre]; o.location = GIRO @ (E(p)-ori[padre]); o.rotation_euler = (0, 0, -math.radians(a*sg)); o.empty_display_size = .4; O[n] = o
    _sombra(mallas, g.vecinos)
    if lv == 0 or (lv == 1 and getattr(g, 'anima_todo', False)): sc.render.fps = 30; [_animar(O[p], pi_, t, e, [(q[0], q[1:]) for q in k] if t == 'r' else [(a, b*(sg if t == 'g' and e != 'x' else 1)) if t == 'g' else (a, (b[0]*sg, b[1], b[2])) for a, b in k]) for p, pi_, t, e, k in g.an if p in O]
    return list(O.values())

RUTA = lambda n: f'{hojas.TEX}/{n}.jpg'                          # donde esta cada textura; los modelos de naturaleza anaden las suyas
def _enlazar(ruta):
    """saca del GLB las imagenes de prueba y pone en su lugar la ruta de las texturas compartidas"""
    b = open(ruta, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); bn = b[28+n:]; fuera = set(); 
    for i in j.get('images', []): fuera.add(i.pop('bufferView')); i.pop('mimeType', None); i['uri'] = os.path.relpath(RUTA(i['name']), os.path.dirname(ruta)).replace(os.sep, '/')
    nuevo, mapa, sal = [], {}, b''
    for k, v in enumerate(j['bufferViews']):
        if k in fuera: continue
        mapa[k] = len(nuevo); d = bn[v.get('byteOffset', 0):v.get('byteOffset', 0)+v['byteLength']]; v['byteOffset'] = len(sal); sal += d+b'\0'*(-len(d) % 4); nuevo.append(v)
    j['bufferViews'] = nuevo
    for a in j['accessors']: a['bufferView'] = mapa[a['bufferView']]
    j['buffers'] = [{'byteLength': len(sal)}]; t = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); t += b' '*(-len(t) % 4); open(ruta, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28+len(t)+len(sal))+struct.pack('<I4s', len(t), b'JSON')+t+struct.pack('<I4s', len(sal), b'BIN\0')+sal)

def compacta(ruta):
    """adelgaza un GLB sin tocar la forma: normales en 4 bytes, color en 4, sin UV ni color donde el material es liso, y vertices repetidos fuera. Usa KHR_mesh_quantization, que glTFast y three.js leen"""
    b = open(ruta, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); bn = b[28+n:]; T = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8, 5120: np.int8}; N = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
    def lee(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t, m = T[a['componentType']], N[a['type']]; o = v.get('byteOffset', 0)+a.get('byteOffset', 0); s = v.get('byteStride', 0); w = np.dtype(t).itemsize*m; assert s in (0, w); return np.frombuffer(bn, t, a['count']*m, o).reshape(-1, m)
    sal = bytearray(); vis, acc, usa = [], [], False
    def pon(d, tipo, forma, destino=None, **k):
        sal.extend(b'\0'*(-len(sal) % 4)); r = d.tobytes(); vis.append({'buffer': 0, 'byteOffset': len(sal), 'byteLength': len(r), **({'target': destino} if destino else {})}); sal.extend(r); acc.append({'bufferView': len(vis)-1, 'componentType': tipo, 'count': len(d), 'type': forma, **k}); return len(acc)-1
    for m in j.get('meshes', ()):
        for p in m['primitives']:
            if 'targets' in p: return
            mt = j['materials'][p['material']] if 'material' in p else {}; liso = 'Texture' not in json.dumps(mt); A = {k: lee(i) for k, i in p['attributes'].items()}; D = {'POSITION': A['POSITION']}
            if 'NORMAL' in A: q = A['NORMAL']/np.maximum(np.linalg.norm(A['NORMAL'], axis=1, keepdims=True), 1e-9); D['NORMAL'] = np.c_[np.round(q*127).astype(np.int8), np.zeros(len(q), np.int8)]
            if not liso:
                [D.__setitem__(k, A[k]) for k in A if k.startswith('TEXCOORD')]
                if 'COLOR_0' in A: c = A['COLOR_0']; c = c.astype(np.float64)/{np.dtype(np.uint8): 255, np.dtype(np.uint16): 65535}.get(c.dtype, 1); c = c if c.shape[1] == 4 else np.c_[c, np.ones(len(c))]; D['COLOR_0'] = np.round(np.clip(c, 0, 1)*255).astype(np.uint8)
            fila = np.concatenate([np.ascontiguousarray(v).view(np.uint8).reshape(len(v), -1) for v in D.values()], 1); _, pri, inv = np.unique(np.ascontiguousarray(fila).view(np.dtype((np.void, fila.shape[1]))).ravel(), return_index=True, return_inverse=True); orden = np.argsort(pri); pos = np.empty_like(orden); pos[orden] = np.arange(len(orden)); idx = pos[inv.ravel()][lee(p['indices']).ravel()]; V_ = {k: v[pri[orden]] for k, v in D.items()}; at = {}
            for k, v in V_.items():
                if k == 'POSITION': at[k] = pon(v, 5126, 'VEC3', 34962, min=[float(x) for x in v.min(0)], max=[float(x) for x in v.max(0)])
                elif k == 'NORMAL': vis_ = pon(v, 5120, 'VEC3', 34962, normalized=True); vis[-1]['byteStride'] = 4; at[k] = vis_; usa = True
                elif k == 'COLOR_0': at[k] = pon(v, 5121, 'VEC4', 34962, normalized=True)
                else: at[k] = pon(v, 5126, 'VEC2', 34962)
            p['attributes'] = at; g = np.uint16 if len(pri) < 65535 else np.uint32; p['indices'] = pon(idx.astype(g).reshape(-1, 1), 5123 if g is np.uint16 else 5125, 'SCALAR', 34963)
    for a in j.get('animations', ()):
        for s in a['samplers']:
            for k in ('input', 'output'): o = j['accessors'][s[k]]; s[k] = pon(lee(s[k]), o['componentType'], o['type'], **{q: o[q] for q in ('min', 'max') if q in o})
    j['accessors'], j['bufferViews'] = acc, vis; sal.extend(b'\0'*(-len(sal) % 4)); j['buffers'] = [{'byteLength': len(sal)}]
    if usa: [j.__setitem__(k, sorted({*j.get(k, []), 'KHR_mesh_quantization'})) for k in ('extensionsUsed', 'extensionsRequired')]
    t = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); t += b' '*(-len(t) % 4); open(ruta, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28+len(t)+len(sal))+struct.pack('<I4s', len(t), b'JSON')+t+struct.pack('<I4s', len(sal), b'BIN\0')+bytes(sal))
def tris(objs):
    n = 0
    for o in objs:
        if o.type == 'MESH': o.data.calc_loop_triangles(); n += len(o.data.loop_triangles)
    return n
def generar(grupo, modelos, solo=None):
    """modelos: {nombre: (funcion, ficha)}. Escribe los GLB en su carpeta y las fichas en datos/escenario"""
    os.makedirs(DATOS, exist_ok=True); D = os.path.join(ESC, grupo)
    for n, (fn, ficha) in modelos.items():
        if solo and not any(n == s or (s.endswith('*') and n.startswith(s[:-1])) for s in solo): continue
        T = []
        for lv in (0, 1, 2):
            bpy.ops.wm.read_factory_settings(use_empty=True); ob = montar(n, fn, lv); r = f'{D}/{n}_LOD{lv}.glb'; bpy.context.view_layer.update()
            bpy.ops.export_scene.gltf(filepath=r, export_format='GLB', export_yup=True, export_apply=False, export_image_format='JPEG', export_animations=lv == 0 and any(o.animation_data for o in ob), export_animation_mode='NLA_TRACKS', export_tangents=False, export_attributes=False, export_extras=False); _enlazar(r); T.append(tris(ob))
        if ficha: f = {'id': n.lower(), **ficha, 'modelo': f'modelos/escenario/{grupo}/{n}'}; open(f'{DATOS}/{n.lower()}.json', 'w').write(json.dumps(f, ensure_ascii=False, indent=2)+'\n')
        print('#', n, T, [round(os.path.getsize(f'{D}/{n}_LOD{k}.glb')/1e3) for k in (0, 1, 2)], 'kB', flush=True)
def lanzar(grupo, modelos):
    """python modelo.py            -> genera todo el grupo, repartido en procesos
       python modelo.py Nombre X*  -> solo esos"""
    a = sys.argv[1:]
    if a: return generar(grupo, modelos, a)
    import subprocess; ns = list(modelos); k = min(4, os.cpu_count() or 1, len(ns)); ps = [subprocess.Popen([sys.executable, sys.argv[0], *ns[i::k]]) for i in range(k)]; r = [p.wait() for p in ps]; sys.exit(any(r))
