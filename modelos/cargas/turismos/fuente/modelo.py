"""Turismos para el portaautomoviles MA5, dos de los noventa y dos actuales, sin marcas, en tres niveles de detalle.
Uso: python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, morro hacia -Y, Z = 0 en la superficie de apoyo.
La carroceria es una sola piel hecha de contornos horizontales. Los faros, cristales y plasticos son recortes de esa misma piel, 3 mm por fuera, con su dibujo. La chapa va aparte, con un material cuyo color puede cambiar el juego."""
import bpy, bmesh, os, sys, time, json, struct, cv2, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; os.makedirs(SAL, exist_ok=True); sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as co
from mathutils import Vector as V; from math import sin, cos, pi, atan2; from PIL import Image, ImageDraw; P3 = co.P3; cs = co.cargar('coches', AQUI+'/coches.py'); COCHES = cs.COCHES
AN, AL, K, SS = 2048, 1024, 320, 2                                             # lienzo de cada coche: costado, frente, zaga y capo a 320 px por metro, la rueda y unos tonos lisos
LIS = {'goma': ('#1a1a1a', .9), 'negro': ('#0b0c0c', .9), 'plastico': ('#25282a', .6), 'madera': ('#8c7450', .85), 'techo': ('#0e1012', .15), 'cromo': ('#9ba1a4', .3)}; RUEDA = (1640, 200, 190); LEJOS = (1935, 640, 95)          # LEJOS: la rueda entera, con su goma, para LOD2
def px(v, a, b): return {'l': (8+a*K, 510-b*K), 'f': (296+a*K, 1022-b*K), 't': (896+a*K, 1022-b*K), 'c': (1496+a*K, 518+b*K), 'liso': (1450+100*a, 450)}[v]
def uv(v, a, b): x, y = px(v, a, b); return (min(max(x, 1), AN-1)/AN, 1-min(max(y, 1), AL-1)/AL)
class Dibujo:
    """dibuja en metros sobre dos lienzos: la chapa (blanco = color del coche) y el detalle. Apunta en 'recortes' que trozos de piel se cubren con el detalle: (vista, contorno, ultimo nivel en que sale)"""
    def __init__(s, d):
        s.d = d; s.recortes = []; s.antena = False; s.P = Image.new('L', (AN*SS, AL*SS), 255); s.C = Image.new('RGB', (AN*SS, AL*SS), cs.PLA); s.R = Image.new('L', (AN*SS, AL*SS), 140); s.p, s.c, s.r = (ImageDraw.Draw(i) for i in (s.P, s.C, s.R))
        for i, (h, r) in enumerate(LIS.values()): x, y = px('liso', i, 0); s.c.rectangle([SS*q for q in (x-45, y-45, x+45, y+45)], fill=h); s.r.rectangle([SS*q for q in (x-45, y-45, x+45, y+45)], fill=int(r*255))
        d['dibujo'](s); s.rueda(d['llanta']); g = cv2.GaussianBlur(np.asarray(s.P, np.float32), (0, 0), 1.0); s.P = cv2.resize(g, (AN, AL), interpolation=cv2.INTER_AREA); s.C, s.R = (cv2.resize(np.asarray(i, np.float32), (AN, AL), interpolation=cv2.INTER_AREA) for i in (s.C, s.R))
    def _q(s, v, pts): return [tuple(SS*q for q in px(v, a, b)) for a, b in pts]
    def trazo(s, v, que, *a, pintura=False, rug=None, nivel=2):
        lz = s.p if pintura else s.c; tono = lambda c: (int(c[1:3], 16) if pintura else c); rg = lambda c: {cs.FAR: 40, cs.ROJ: 45, cs.AMB: 45, cs.CRO: 70, cs.NEG: 170}.get(c, 140) if rug is None else rug
        if que == 'linea': pts, w, c = a; lz.line(s._q(v, pts), fill=tono(c), width=max(2, int(w*K*SS)), joint='curve'); pintura or s.r.line(s._q(v, pts), fill=rg(c), width=max(2, int(w*K*SS)))
        elif que == 'caja': x0, x1, z0, z1, c = a; return s.trazo(v, 'zona', [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], c, nivel=0)
        else:
            pts, c = a
            if c: g = s._q(v, pts); lz.polygon(g, fill=tono(c)); pintura or s.r.polygon(g, fill=rg(c)); pintura or lz.line(g+g[:1], fill=tono(c), width=6)          # el margen evita que asome el fondo
            if que == 'zona' and not pintura and c: s.recortes.append((v, pts, nivel if min(max(q[k] for q in pts)-min(q[k] for q in pts) for k in (0, 1)) > .05 else 0))
    def f(s, *a, **k): s.trazo('f', *a, **k)
    def t(s, *a, **k): s.trazo('t', *a, **k)
    def l(s, *a, **k): s.trazo('l', *a, **k)
    def junta(s, v, pts, w=.0065, c='#2a2a2a'): s.trazo(v, 'linea', pts, w*2.2, '#c8c8c8', pintura=True); s.trazo(v, 'linea', pts, w, c, pintura=True)
    def paragolpes(s, zf, zt, c, tf, tt, z0f, z0t, bajo=None):
        """franja que rodea el morro y la zaga y vuelve por los costados hasta la rueda"""
        W = s.d['W']/2+.02; L = s.d['L']
        for v, a, b in (('f', z0f, zf), ('t', z0t, zt)): s.trazo(v, 'zona', [(-W, a), (W, a), (W, b), (-W, b)], c); bajo and s.trazo(v, 'zona', [(-W, .15), (W, .15), (W, bajo), (-W, bajo)], c, nivel=1)
        e0, e1 = s.d['ejes']; R = s.d['RA']+.012; fr = lambda e, k, z: e+k*max(R*R-max(0, z-s.d['RR'])**2, .0001)**.5
        s.trazo('l', 'zona', [(-.02, z0f), (fr(e0, -1, z0f), z0f), (fr(e0, -1, zf), zf), (-.02, zf)], c, nivel=1); s.trazo('l', 'zona', [(fr(e1, 1, z0t), z0t), (L+.02, z0t), (L+.02, zt), (fr(e1, 1, zt), zt)], c, nivel=1); s.junta('f', [(-W, zf), (W, zf)]); s.junta('t', [(-W, zt), (W, zt)])
    def vuelta(s, p, lado, borde):
        """alarga el contorno p del frente hasta pasar el costado y devuelve tambien el trozo que sigue por el costado hasta lado = (t, z abajo, z arriba)"""
        x = max(a for a, b in p); W = s.d['W']/2+.03; z = [b for a, b in p if a > x-.002]; z = borde or (min(z), max(z)); t = lado[0]; i = -.03 if t < s.d['L']/2 else s.d['L']+.03
        return [(W if a > x-.002 and z[0]-.001 <= b <= z[1]+.001 else a, b) for a, b in p], [(i, z[0]), (t, lado[1]), (t, lado[2]), (i, z[1])]
    def faro(s, p, tipo, ambar=None, lado=None, borde=None):
        p, lado = s.vuelta(p, lado, borde); ambar = ambar and s.vuelta(ambar, (0, 0, 0), None)[0]
        for q in (p, cs.espejo(p)):
            s.trazo('f', 'zona', q, cs.FAR if tipo == 'liso' else '#3b4448'); xs, zs = [a for a, b in q], [b for a, b in q]; x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs); xm = max(map(abs, xs))-.05; x0, x1 = (x0, xm) if x0 > 0 else (-xm, x1); m = lambda k: x0+(x1-x0)*(k if x0 > 0 else 1-k)
            if tipo == 'liso': [s.trazo('f', 'linea', [(x0+(x1-x0)*k/16, z0+.012), (x0+(x1-x0)*k/16, z1-.012)], .003, '#a9b6bb') for k in range(1, 16)]; [s.trazo('f', 'linea', [(m(.10), z), (m(.60), z)], .02, '#e8eef0') for z in ((z0+z1)/2,)]
            else:
                for k, r in ((.42, .034), (.68, .030)): c = (m(k), z0+(z1-z0)*(.62 if tipo == 'c' else .52)); s.trazo('f', 'poly', [(c[0]+r*cos(a*.4), c[1]+r*sin(a*.4)) for a in range(16)], '#141a1d', rug=30); s.trazo('f', 'poly', [(c[0]+r*.62*cos(a*.4), c[1]+r*.62*sin(a*.4)) for a in range(16)], '#dfe9ee', rug=30)
                luz = [(m(.02), z0+(z1-z0)*.20), (m(.62), z0+.022), (m(.97), z0+(z1-z0)*.62)] if tipo == 'triangulo' else [(m(.08), z1-.05), (m(.44), z0+(z1-z0)*.50), (m(.52), z0+.035), (m(.98), z0+.012)]; s.trazo('f', 'linea', luz, .013, '#ffffff', rug=30)
            s.trazo('f', 'linea', q+q[:1], .006, '#1a1d1f')
        if ambar: [(s.trazo('f', 'poly', q, cs.AMB), s.trazo('f', 'linea', q+q[:1], .005, '#1a1d1f')) for q in (ambar, cs.espejo(ambar))]
        if lado: s.trazo('l', 'zona', lado, cs.AMB if ambar else '#4a5559', nivel=1); s.trazo('l', 'linea', lado+lado[:1], .006, '#1a1d1f')
    def piloto(s, p, lado, blanco=None, led=False, borde=None):
        p, lado = s.vuelta(p, lado, borde)
        for q, k in ((p, 1), (cs.espejo(p), -1)):
            s.trazo('t', 'zona', q, cs.ROJ if not led else '#5d0c12'); cx, cz = sum(a for a, b in q)/len(q), sum(b for a, b in q)/len(q); xs, zs = [a for a, b in q], [b for a, b in q]
            if led: s.trazo('t', 'linea', [(cx+(a-cx)*.74, cz+(b-cz)*.62) for a, b in q]+[(cx+(q[0][0]-cx)*.74, cz+(q[0][1]-cz)*.62)], .017, '#d8202a')
            else: [s.trazo('t', 'linea', [(min(xs), z), (max(xs), z)], .004, '#6b0b12') for z in np.arange(min(zs)+.018, max(zs), .018)]; x0, x1, z0, z1 = blanco; s.trazo('t', 'poly', [(k*x0, z0), (k*x1, z0), (k*x1, z1), (k*x0, z1)], '#c9b9b6'); s.trazo('t', 'linea', [(k*(max(map(abs, xs))-.13), min(zs)), (k*(max(map(abs, xs))-.13), max(zs))], .008, '#22080a')
            s.trazo('t', 'linea', q+q[:1], .006, '#170607')
        s.trazo('l', 'zona', lado, cs.ROJ if not led else '#7a1017', nivel=1); s.trazo('l', 'linea', lado+lado[:1], .006, '#170607')
    def cristal(s, v, p, n):
        """marco negro y cristal con un degradado, algo mas claro arriba"""
        s.trazo(v, 'zona', p, cs.MAR, nivel=n); cx, cz = sum(a for a, b in p)/len(p), sum(b for a, b in p)/len(p); q = []
        for i in range(len(p)):                                                 # contorno metido 18 mm
            a, b, c = (V(p[(i+k) % len(p)]) for k in (-1, 0, 1)); u, w = (b-a).normalized(), (c-b).normalized(); m = V((cx, cz)); nn = [V((-e.y, e.x)) for e in (u, w)]; nn = [e if e.dot(m-b) > 0 else -e for e in nn]; h = nn[0]+nn[1]; q.append(tuple(b+h*(.018/max(.35, 1+nn[0].dot(nn[1])))))
        g = s._q(v, q); m = Image.new('L', s.C.size, 0); ImageDraw.Draw(m).polygon(g, fill=255); y0, y1 = min(b for a, b in g), max(b for a, b in g); t = np.clip((np.arange(s.C.size[1])-y0)/(y1-y0), 0, 1)[:, None, None]; gr = np.uint8(np.broadcast_to(np.array((62, 76, 82))*(1-t)+np.array((20, 26, 29))*t, (s.C.size[1], 1, 3))); s.C.paste(Image.fromarray(gr).resize(s.C.size), (0, 0), m); s.r.polygon(g, fill=14)
    def luna(s, p, z0): s.cristal('f', [(-p[0][0], p[0][1]), (0, z0-.012), p[0], *p[1:], (0, p[-1][1]+.012), *cs.espejo(p)[:-1]] if 0 else [*p, *cs.espejo(p)], 2); [s.trazo('f', 'linea', [(x, z0+.018), (x+.50, z0+.045)], .014, '#070808', rug=170) for x in (-.52, .02)]
    def luneta(s, p, z0): s.cristal('t', [*p, *cs.espejo(p)], 2)
    def limpia(s, x, z=.95): s.trazo('t', 'linea', [(0, z), (x+.08, z+.05)], .018, '#070808', rug=170)
    def ventana(s, p, pilar=None): s.cristal('l', p, 2); pilar and s.trazo('l', 'linea', [(pilar, min(b for a, b in p)), (pilar, max(b for a, b in p))], .022, cs.MAR)
    def puertas(s, *L):
        for p in L: s.junta('l', p)
        s.junta('l', [L[0][0], (L[2][0][0], L[2][0][1])])
    def capo(s, p, t0): s.junta('c', [(x, t) for t, x in p]); s.junta('c', [(-x, t) for t, x in p])
    def tapon(s, t, z): s.junta('l', [(t+.075*cos(a*pi/10), z+.075*sin(a*pi/10)) for a in range(21)], .005)
    def porton(s, x, z): s.junta('t', [(-x, 1.0), (-x, z), (x, z), (x, 1.0)])
    def moldura(s, t0, t1, z0, z1, c): s.trazo('l', 'zona', [(t0, z0), (t1, z0), (t1, z1), (t0, z1)], c, nivel=1); s.junta('l', [(t0, z0), (t1, z0)], .004)
    def tirador(s, t, z, tipo='n'):
        if tipo == 'n': return s.trazo('l', 'linea', [(t-.07, z), (t+.07, z)], .045, '#303030', pintura=True)
        for a, z_, w, c in ((.085, z-.004, .040, '#9a9a9a'), (.095, z+.004, .022, '#ffffff'), (.095, z-.009, .005, '#3a3a3a')): s.trazo('l', 'linea', [(t-a, z_), (t+a, z_)], w, c, pintura=True)
    def pliegue(s, p, a):
        """arista suave de la chapa: sombra que se desvanece por debajo"""
        n = 14; [s.trazo('l', 'linea', [(t, z-a*k/n) for t, z in p], a/n*1.6, '#%02x%02x%02x' % ((int(205+50*k/n),)*3), pintura=True) for k in range(n)]
    def faldon(s, g, z):
        """plastico negro de los bajos y alrededor de las ruedas"""
        R = s.d['RA']; e0, e1 = s.d['ejes']; L = s.d['L']
        for e in (e0, e1): a = [pi*k/12 for k in range(13)]; s.trazo('l', 'zona', [(e+(R+g)*cos(q), s.d['RR']+(R+g)*sin(q)) for q in a]+[(e+(R-.02)*cos(q), s.d['RR']+(R-.02)*sin(q)) for q in a[::-1]], cs.PLA, nivel=1)
        for a, b in ((-.02, e0-R), (e0+R, e1-R), (e1+R, L+.02)): s.trazo('l', 'zona', [(a, .15), (b, .15), (b, z), (a, z)], cs.PLA, nivel=1)
    def rueda(s, tipo):
        x, y, r = RUEDA; c = lambda q, col, rg: (s.c.ellipse([SS*(x-q*r), SS*(y-q*r), SS*(x+q*r), SS*(y+q*r)], fill=col), s.r.ellipse([SS*(x-q*r), SS*(y-q*r), SS*(x+q*r), SS*(y+q*r)], fill=rg)); pol = lambda P, col, rg: (s.c.polygon([(SS*(x+a*r), SS*(y+b*r)) for a, b in P], fill=col), s.r.polygon([(SS*(x+a*r), SS*(y+b*r)) for a, b in P], fill=rg)); s.c.rectangle([SS*(x-200), SS*(y-196), SS*(x+200), SS*(y+196)], fill='#1a1a1a'); g = lambda a, q: (q*cos(a), q*sin(a))
        if tipo in ('tapacubos', 'siete'):
            c(.97, '#9da2a5', 100); c(.90, '#c3c7c9', 90); n = 6 if tipo == 'tapacubos' else 7
            for i in range(n): a = 2*pi*i/n; w = .13 if n == 6 else .20; pol([g(a-w, .84), g(a, .87), g(a+w, .84), g(a+w*.8, .62 if n == 6 else .46), g(a-w*.8, .62 if n == 6 else .46)], '#17191a', 200)
            c(.34, '#aeb3b6', 90); c(.30, '#c9cdcf', 90); c(.10, '#8d9295', 90)
        else:
            c(.97, '#8f9598', 70); c(.90, '#111314', 200); c(.55, '#3c3f41', 150); c(.50, '#26292a', 170); n = 5 if tipo == 'cinco' else 6
            for i in range(n):
                a = 2*pi*i/n-pi/2
                for k in (-1, 1): pol([g(a+k*.05, .12), g(a+k*.34, .22), g(a+k*.30, .93), g(a+k*.12, .93)], '#b6bcbf' if n == 5 else '#a7adb0', 70); pol([g(a+k*.28, .30), g(a+k*.34, .24), g(a+k*.30, .93), g(a+k*.25, .93)], '#33373a', 120)
            c(.24, '#aab0b3', 80); c(.13, '#1b1d1e', 120)
        X, Y, Z = LEJOS; k = int(SS*Z*(.70 if tipo in ('tapacubos', 'siete') else .76)); g = [SS*q for q in (x-r, y-r, x+r, y+r)]; c0 = [SS*q for q in (X-Z-8, Y-Z-8, X+Z+8, Y+Z+8)]; m = Image.new('L', (2*k, 2*k), 0); ImageDraw.Draw(m).ellipse((0, 0, 2*k-1, 2*k-1), fill=255)
        for i, d, f in ((s.C, s.c, '#1a1a1a'), (s.R, s.r, 230)): d.rectangle(c0, fill=f); i.paste(i.crop(g).resize((2*k, 2*k), Image.LANCZOS), (SS*X-k, SS*Y-k), m)
    def guardar(s, n):
        z = np.zeros((AL, AN), np.float32); co.guardar(SAL, n+'_Detalle', s.C, s.R/255, z, z); cv2.imwrite(f'{SAL}/T_{n}_Chapa.png', cv2.cvtColor(np.uint8(np.clip(s.P, 0, 255)), cv2.COLOR_GRAY2BGR))
def pon(P, vs, caras, col, ref):
    """anade caras [(puntos, uvs)] juntando los vertices que coinciden y orientandolas hacia fuera de ref(centro)"""
    ix, V_, F = {}, [], []; b = len(P.f)
    for p, u in caras:
        f = []; q = []
        for a, w in zip(p, u or [None]*len(p)):
            h = tuple(round(c, 4) for c in a)
            if h not in ix: ix[h] = len(V_); V_.append(V(a))
            if ix[h] not in f: f.append(ix[h]); q.append(w)
        if len(f) < 3: continue
        p = [V_[i] for i in f]; c = sum(p, V())/len(p); n = sum(((p[i]-c).cross(p[(i+1) % len(p)]-c) for i in range(len(p))), V())
        if n.length < 1e-7: continue
        if n.dot(c-V(ref(c))) < 0: f, q = f[::-1], q[::-1]
        if u: P.uvq[b+len(F)] = q
        F.append(tuple(f))
    P.ab.add(P.npr); P.add(V_, F, col); return V_, F
class T:
    ROJO = SUCIO = INT = (0, 10); LM = 10
    @staticmethod
    def sw(c): return uv('liso', list(LIS).index(c), 0)
class Coche:
    def __init__(s, d, D, lv): s.__dict__.update(d); s.lv = lv; s.D = D; s.P, s.G, s.Z = P3(lv), P3(lv), P3(lv); s.y = lambda t: t-s.L/2
    def anillo(s, capa, S):
        """medio contorno a la altura de una capa: morro, esquina, costado, esquina y zaga"""
        z, t0, t1, w = capa; ab = next(c[0] for c in s.capas if c[1] > .95); k = min(1, max(0, (z-ab+.12)/.12)); m = lambda a, b: a*(1-k)+b*k; bf, br = m(s.arco[0], s.arco[1]), m(s.zaga[0], s.zaga[1]); rx, rt = m(.15, .085), m(.12, .07); tr = m(.05, .035); nf, nc = ((3, 3), (2, 2), (1, 1))[s.lv]; W = lambda t: w-tr*max(0, 1-(t-a0)/.75)**2-tr*max(0, 1-(a1-t)/.60)**2; a0, a1 = t0+bf+rt, t1-br-rt; q = []
        def punta(t, b, r, g):
            wc = W(a0 if g > 0 else a1); x1 = wc-rx; o = [(x1*i/nf, t+g*b*(x1*i/nf/wc)**2) for i in range(nf+1)]; A, C, E = V(o[-1]), V((wc, t+g*b)), V((wc, t+g*(b+r))); return o+[tuple((1-u)**2*A+2*u*(1-u)*C+u*u*E) for u in ((j+1)/nc for j in range(nc))]
        q = punta(t0, bf, rt, 1); q += [(W(min(max(t, a0), a1)), min(max(t, a0), a1)) for t in S]; q += punta(t1, br, rt, -1)[::-1]; o = []
        for x, t in q:
            h = z
            for e in s.ejes if s.lv < 2 else ():
                if abs(t-e) < s.RA*.9995 and x > w*.8: h = max(h, s.RR+(s.RA**2-(t-e)**2)**.5)
            o.append((x, t, h))
        return o
    def ancho(s, z, t):
        c = s.capas; return float(np.interp(z, [q[0] for q in c], [q[3] for q in c]))
    def piel(s):
        e0, e1 = s.ejes; R = s.RA; arc = ((-1, -.985, -.88, -.62, -.22, .22, .62, .88, .985, 1), (-1, -.97, -.6, 0, .6, .97, 1), ())[s.lv]; S = sorted({round(e+R*q, 4) for e in (e0, e1) for q in arc}|{(e0+e1)/2-.45, (e0+e1)/2, (e0+e1)/2+.45} if s.lv == 0 else {round(e+R*q, 4) for e in (e0, e1) for q in arc}|{(e0+e1)/2} if s.lv == 1 else {e0+.2, e1-.4})
        C = s.capas; n = len(C); ab = next(i for i, c in enumerate(C) if c[1] > .95); C = C if s.lv == 0 else [C[i] for i in sorted({0, 2, 5, 6, ab-1, ab, ab+1, n-3, n-1} if s.lv == 1 else {0, 3, 6, ab, n-1})]; A = [s.anillo(c, S) for c in C]
        for i, a in enumerate(A):                                              # donde una capa queda por debajo del paso de rueda, el ancho es el de su nueva altura
            A[i] = [(x if h <= C[i][0]+1e-6 else x+s.ancho(h, t)-s.ancho(C[i][0], t), t, h) for x, t, h in a]
        s.A = A; car = []; pt = lambda p, e: (e*p[0], s.y(p[1]), p[2])
        for a, b in zip(A, A[1:]):
            for j in range(len(a)-1):
                for e in (1, -1): q = [pt(a[j], e), pt(a[j+1], e), pt(b[j+1], e), pt(b[j], e)]; k = V(q[0])-V(q[2]); m = V(q[1])-V(q[3]); car += [(q, 0)] if s.lv < 2 and abs(j-len(a)/2) > 99 else [([q[0], q[1], q[2]], 0), ([q[0], q[2], q[3]], 0)] if k.length < m.length else [([q[0], q[1], q[3]], 0), ([q[1], q[2], q[3]], 0)]
        u = A[-1]; tc = (C[-1][1]+C[-1][2])/2; o = (0, s.y(tc), s.H); car += [([pt(u[j], e), pt(u[j+1], e), o], 0) for j in range(len(u)-1) for e in (1, -1)]
        tmp = P3(s.lv); r0, r1 = C[ab if s.lv == 0 else len(C)//2+1][1]+.5, C[-1][2]-.3; ref = lambda c: (0, min(max(c.y, s.y(.9)), s.y(s.L-.75)) if c.z < C[-1][0]-.02 else c.y, .5 if c.z < 1.0 else .8)
        Vs, F = pon(tmp, None, car, 'negro', ref); Vs, F = simplificar(Vs, F, (1.5, 9, 18)[s.lv], lambda c, z=s.__dict__.get('techo', 9): abs(c.z-z) < .002); s.V, s.F = Vs, F; N = [V() for _ in Vs]
        for f in F: g = (Vs[f[1]]-Vs[f[0]]).cross(Vs[f[2]]-Vs[f[0]]); [N.__setitem__(i, N[i]+g) for i in f]
        s.ref = ref; s.N = [g.normalized() for g in N]; s.techo_ = s.__dict__.get('techo', 9); s.tapadas = set()
    def cubrir(s):
        """la chapa: la piel que no queda tapada del todo por un recorte"""
        ch, ne = [], []; techo, ref, Vs = s.techo_, s.ref, s.V
        for f in s.F:
            if f in s.tapadas: continue
            p = [Vs[i] for i in f]; c = sum(p, V())/3; g = (p[1]-p[0]).cross(p[2]-p[0]).normalized()
            if min(a.z for a in p) >= techo-.001: ne.append((p, None)); continue
            v = 'l' if abs(g.x) > .60 else 'c' if g.z > .75 else 'f' if g.y < 0 else 't'
            ch.append((p, [uv(v, *((a.y+s.L/2, a.z) if v == 'l' else (a.x, min(a.y+s.L/2, 1.5)) if v == 'c' else (a.x, a.z))) for a in p]))
        pon(s.P, None, ch, 'goma', ref); ne and pon(s.G, None, ne, 'techo', ref)
    def recorte(s, v, pts):
        """trozo de piel que queda dentro de un contorno dibujado en la vista v"""
        i, j = {'l': (1, 2), 'f': (0, 2), 't': (0, 2)}[v]; d = (.005, .008, .012)[s.lv]; car = []; pts = [(a-(s.L/2 if v == 'l' else 0), b) for a, b in pts]; lo, hi = [min(q[k] for q in pts) for k in (0, 1)], [max(q[k] for q in pts) for k in (0, 1)]
        for f in s.F:
            p = [s.V[k] for k in f]; a = [(q[i], q[j]) for q in p]
            if min(q[0] for q in a) > hi[0] or max(q[0] for q in a) < lo[0] or min(q[1] for q in a) > hi[1] or max(q[1] for q in a) < lo[1]: continue
            g = (p[1]-p[0]).cross(p[2]-p[0]).normalized()
            if (abs(g.x) < .30 if v == 'l' else g.y > -.12 if v == 'f' else g.y < .12): continue
            if hi[1] < s.capas[-6][0] and (abs(g.x) < .8) == (v == 'l'): continue   # en las esquinas cada faceta es del frente o del costado, no de los dos
            D = (a[1][0]-a[0][0])*(a[2][1]-a[0][1])-(a[1][1]-a[0][1])*(a[2][0]-a[0][0])
            if abs(D) < 1e-8: continue
            t = a if D > 0 else a[::-1]; q = pts
            for k in range(3):                                                  # Sutherland-Hodgman contra el triangulo
                A, B = t[k], t[(k+1) % 3]; h = lambda c: (B[0]-A[0])*(c[1]-A[1])-(B[1]-A[1])*(c[0]-A[0]); o = []
                for m in range(len(q)):
                    c, e = q[m], q[(m+1) % len(q)]; hc, he = h(c), h(e)
                    if hc >= 0: o.append(c)
                    if hc*he < 0: w = hc/(hc-he); o.append((c[0]+(e[0]-c[0])*w, c[1]+(e[1]-c[1])*w))
                q = o
                if len(q) < 3: break
            if len(q) < 3 or abs(sum(q[m][0]*q[(m+1) % len(q)][1]-q[(m+1) % len(q)][0]*q[m][1] for m in range(len(q)))) < 2e-5: continue
            P, U = [], []
            if abs(sum(q[m][0]*q[(m+1) % len(q)][1]-q[(m+1) % len(q)][0]*q[m][1] for m in range(len(q)))) > .998*abs(D): s.tapadas.add(f)
            for c in q:
                w1 = ((c[0]-a[0][0])*(a[2][1]-a[0][1])-(c[1]-a[0][1])*(a[2][0]-a[0][0]))/D; w2 = ((a[1][0]-a[0][0])*(c[1]-a[0][1])-(a[1][1]-a[0][1])*(c[0]-a[0][0]))/D; w0 = 1-w1-w2; r = p[0]*w0+p[1]*w1+p[2]*w2; n = (s.N[f[0]]*w0+s.N[f[1]]*w1+s.N[f[2]]*w2); P.append(r+(n.normalized() if n.length else g)*d); U.append(uv(v, r.y+s.L/2 if v == 'l' else r.x, r.z))
            car.append((P, U))
        if not car: return
        t = P3(s.lv); A, B = pon(t, None, [(p, None) for p, u in car], 'goma', s.ref); A, B = simplificar(A, B, (.5, 9, 26)[s.lv], lambda c: False); pon(s.G, None, [([A[k] for k in f], [uv(v, A[k].y+s.L/2 if v == 'l' else A[k].x, A[k].z) for k in f]) for f in B], 'goma', s.ref)
    def ruedas(s):
        n = (16, 8, 6)[s.lv]; R = s.RR; x, y, r = RUEDA if s.lv < 2 else LEJOS; q = R if s.lv == 2 else R*.70 if s.llanta in ('tapacubos', 'siete') else R*.76
        for e in s.ejes:
            w = min(s.anillo(c, [e])[len(s.anillo(c, [e]))//2][0] for c in s.capas[2:5])-.012+(.02 if s.lv == 2 else 0)
            for sd in (1, -1):
                A = lambda r_, h: [(sd*(w-h), s.y(e)+r_*cos(2*pi*k/n), R+r_*sin(2*pi*k/n)) for k in range(n)]; pr = [(q, .004), (R-.018, 0), (R, .025), (R, .18), (0, .18)] if s.lv == 0 else [(q, .003), (R, .012), (R, .18), (0, .18)] if s.lv == 1 else [(R, 0), (R, .18)]
                pon(s.G, None, [([a[k], a[(k+1) % n], b[(k+1) % n], b[k]], None) for a, b in zip(map(lambda t: A(*t), pr), map(lambda t: A(*t), pr[1:])) for k in range(n)], 'goma', lambda c, sd=sd: (sd*(w-.09), s.y(e), R))
                pi_ = [(q, .004), (q*.93, .022), (q*.30, .012), (0, .010)] if s.lv == 0 else [(q, .003), (0, .003)] if s.lv == 1 else [(R, -.002), (0, -.002)]; m = lambda r_, k: ((x+r_/q*r*.97*cos(2*pi*k/n))/AN, 1-(y-r_/q*r*.97*sin(2*pi*k/n))/AL)
                for (ra, ha), (rb, hb) in zip(pi_, pi_[1:]): a, b = A(ra, ha), A(rb, hb); pon(s.G, None, [([a[k], a[(k+1) % n], b[(k+1) % n], b[k]], [m(ra, k), m(ra, k+1), m(rb, k+1), m(rb, k)]) for k in range(n)], 'goma', lambda c, sd=sd: (c.x-sd, c.y, c.z))
    def resto(s):
        G, Y = s.G, s.y; W = s.W/2; e0, e1 = s.ejes; R = s.RA; z0 = s.capas[0][0]
        if s.lv == 2: G.box((-W+.12, Y(.25), z0+.005), (W-.12, Y(s.L-.20), z0+.06), 'negro', 0); return
        G.box((-W+.075, Y(e0+R-.02), z0+.004), (W-.075, Y(e1-R+.02), z0+.03), 'negro', 0); B = s.A[0]; h = z0+.004
        for g in ([p for p in B if p[1] < e0-R+.002], [p for p in B if p[1] > e1+R-.002]):          # bajos del morro y de la zaga, con el contorno de la piel
            pon(G, None, [([(k*a[0], Y(a[1]), h) for a, k in ((p, 1), (q, 1), (q, -1), (p, -1))], None) for p, q in zip(g, g[1:])], 'negro', lambda c: (c.x, c.y, 9))
        for e in s.ejes:                                                       # vuelta de chapa del paso de rueda
            g = [p for p in B if abs(p[1]-e) < R+.002]; pon(G, None, [([(k*(p[0]-.004), Y(p[1]), p[2]), (k*(q[0]-.004), Y(q[1]), q[2]), (k*(q[0]-.10), Y(q[1]), q[2]), (k*(p[0]-.10), Y(p[1]), p[2])], None) for p, q in zip(g, g[1:]) for k in (1, -1)], 'negro', lambda c: (c.x, 2*c.y-Y(e), 2*c.z-s.RR))
        for e in s.ejes: G.box((-W+.07, Y(e-R-.02), z0+.03), (W-.07, Y(e+R+.02), s.RR+R+.03), 'negro', 0)
        t = next(c for c in s.capas if c[1] > .95)[1]+.42; zm = next(c for c in s.capas if c[1] > .95)[0]+.055; w = s.anillo((zm, *[float(np.interp(zm, [c[0] for c in s.capas], [c[k] for c in s.capas])) for k in (1, 2, 3)]), [t])[-1-(3 if s.lv == 0 else 2)-(3 if s.lv == 0 else 2)-2][0]
        for sd in (1, -1):                                                     # retrovisores
            a = [(w-.03, t+.02, zm-.04), (w-.03, t+.10, zm-.04), (w-.03, t+.10, zm+.05), (w-.03, t+.02, zm+.05)]; b = [(w+.14, t+.05, zm-.05), (w+.14, t+.12, zm-.05), (w+.14, t+.12, zm+.075), (w+.14, t+.05, zm+.065)]; c = [(w+.175, t+.075, zm-.03), (w+.175, t+.12, zm-.03), (w+.175, t+.12, zm+.055), (w+.175, t+.075, zm+.045)]; q = [[(sd*x, Y(y), z) for x, y, z in r] for r in ((a, b, c) if s.lv == 0 else (a, c))]; G.loft(q, 'plastico')
        if s.lv == 0 and s.D.antena: t = s.capas[-1][2]-.10; G.viga((0, Y(t-.02), s.H-.012), (0, Y(t+.16), s.H-.012), .016, .024, (1, 0, 0), 'negro', 0)
        if s.lv < 2 and 'aleron' in s.__dict__:                                 # (t, z, semiancho, vuelo, grueso)
            t, z, w, v, h = s.aleron; q = s.G if s.techo_ < 9 else s.P; b = len(q.f); q.loft([[(x, Y(t+a*v-.05*(abs(x)/w)**2), z+c*h-.035*(abs(x)/w)**2) for a, c in ((0, 0), (0, .55), (1, 1), (1, .55))] for x in ((-w, -w*.5, 0, w*.5, w) if s.lv == 0 else (-w, 0, w))], 'techo' if q is s.G else 'goma')
            if q is s.P: q.uvq.update({k: [uv('c', 0, 1.0)]*len(q.f[k]) for k in range(b, len(q.f))})
        for e, k in zip(s.ejes, (-1, 1)):
            y = Y(e)+k*(s.RR-.035)
            for sd in (1, -1): s.Z.prism([(y, 0), (y+k*.16, 0), (y+k*.16, .03), (y+k*.055, .12), (y+k*.035, .12)], 'x', sd*(W-.19), sd*(W-.05), 'madera')
def simplificar(V_, F, grados, fija):
    """quita aristas casi planas; no toca los vertices que cumplen fija(co)"""
    m = bmesh.new(); v = [m.verts.new(p) for p in V_]
    for f in F:
        try: m.faces.new([v[i] for i in f])
        except ValueError: pass
    m.normal_update(); bmesh.ops.dissolve_limit(m, angle_limit=grados*pi/180, use_dissolve_boundaries=False, verts=[a for a in m.verts if not fija(a.co)], edges=[e for e in m.edges if not all(fija(a.co) for a in e.verts)]); bmesh.ops.triangulate(m, faces=m.faces[:]); m.verts.index_update(); r = [a.co.copy() for a in m.verts], [tuple(a.index for a in f.verts) for f in m.faces]; m.free(); return r
def lineal(h): return [((c/255+.055)/1.055)**2.4 if c > 10 else c/255/12.92 for c in (int(h[i:i+2], 16) for i in (1, 3, 5))]
def chapa(n):
    """material de la chapa: dibujo de juntas por oclusion. El color se le pone al GLB (color_glb) y, al final, al .blend"""
    m = bpy.data.materials.new('M_Pintura'); m.use_backface_culling = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .24; i = N.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{SAL}/T_{n}_Chapa.png'); va = N.new('ShaderNodeVertexColor'); va.layer_name = 'AO'; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L.new(i.outputs[0], mx.inputs[6]); L.new(va.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], b.inputs['Base Color']); return m
def colorear(m, color):
    """en Blender: multiplica por el color lo que llega a Base Color"""
    N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED').inputs['Base Color']; o = b.links[0].from_socket; x = N.get('Color del coche') or N.new('ShaderNodeMix')
    if x.name != 'Color del coche': x.name = 'Color del coche'; x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; L.new(o, x.inputs[6]); L.new(x.outputs[2], b)
    x.inputs[7].default_value = (*lineal(color), 1)
def color_glb(ruta, color):
    """pone el color como baseColorFactor de M_Pintura: es lo que cambia el juego"""
    d = open(ruta, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20+n]); m = next(m for m in j['materials'] if m['name'] == 'M_Pintura'); m['pbrMetallicRoughness'].update(baseColorFactor=[round(c, 5) for c in lineal(color)]+[1], metallicFactor=0)
    assert 'baseColorTexture' in m['pbrMetallicRoughness'] and all('COLOR_0' in p['attributes'] for a in j['meshes'] for p in a['primitives']), 'falta la textura o la oclusion'; t = json.dumps(j, separators=(',', ':')).encode(); t += b' '*(-len(t) % 4); r = d[20+n:]; open(ruta, 'wb').write(struct.pack('<4sII', b'glTF', 2, 20+len(t)+len(r))+struct.pack('<I4s', len(t), b'JSON')+t+r)
def main():
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); ocultas = []; D = {}; M = {}
    for n, d in COCHES.items(): D[n] = Dibujo(d); D[n].guardar(n); M[n] = (chapa(n), co.material(SAL, n+'_Detalle'))
    for lv in (0, 1, 2):
        if lv: co.mitad()
        for i, (n, d) in enumerate(COCHES.items()):
            antes = set(bpy.data.objects); root = co.nodo(n); c = Coche(d, D[n], lv); c.piel(); [c.recorte(v, p) for v, p, k in D[n].recortes if lv <= k]; c.cubrir(); c.ruedas(); c.resto(); pi_, de = M[n]
            for q, k, m in ((c.P, 'Pintura', pi_), (c.G, 'Vehiculo', de), (c.Z, 'Calzos', de)):
                if q.f: co.objeto(q, k, m, T).parent = root
            objs = [o for o in bpy.data.objects if o not in antes]; co.tt4.oclusion(objs, None); pi_.name = 'M_Pintura'; col = co.nivel(objs, f'{n}_LOD{lv}', lv); r = f'{SAL}/{n}_LOD{lv}.glb'; co.exportar(col, r); pi_.name = 'M_Pintura_'+n; color_glb(r, d['color']); ocultas.append(col.name) if lv else None
            for o in objs: o.name = f'{n}__{o.name}' if o is not root else o.name
            root.location.x = (i-1.5)*2.5
    for n, d in COCHES.items(): colorear(M[n][0], d['color'])
    co.guardar_blend(SAL+'/Turismos.blend', ocultas); print('s', round(time.time()-t0, 1))
if __name__ == '__main__': main()
