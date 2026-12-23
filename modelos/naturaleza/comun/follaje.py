"""Atlas de hojas, ramas y hierbas con transparencia: una sola textura para toda la vegetacion.
Cada celda es un dibujo que se pone sobre una tarjeta. Casi todas nacen abajo en el centro y crecen hacia arriba.
Uso: python follaje.py   -> ../texturas/Hojas_Color.png"""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(AQUI, '..', 'texturas'); LADO = 4096
CELDAS = {}; _x = _y = _f = 0
def _pon(n, w=512, h=512):
    global _x, _y, _f
    if _x+w > LADO: _x = 0; _y += _f; _f = 0
    CELDAS[n] = (_x, _y, w, h); _x += w; _f = max(_f, h); assert _y+h <= LADO, n
for _n in 'roble haya castano abedul eucalipto encina olivo chopo haya_otono abedul_otono almendro vid adelfa zarza acebo azufaifo pino pino_corto pino_nieve pino_corto_nieve alerce alerce_otono alerce_nieve cipres tojo brezo retama taray rododendro seca seca_nieve hierba hierba_alta hierba_seca esparto trigo cana amapola margarita tomillo junco arandano'.split(): _pon(_n)
_x, _y, _f = 0, 3072, 0                                          # las celdas altas, en la ultima fila
for _n in 'picea picea_nieve abeto abeto_nieve'.split(): _pon(_n, 512, 1024)
for _n in 'palmera helecho girasol vid_seca'.split(): _pon(_n, 512, 1024)
def uv(n, a, b): x, y, w, h = CELDAS[n]; return ((x+3+a*(w-6))/LADO, 1-(y+3+(1-b)*(h-6))/LADO)      # a, b de 0 a 1, desde abajo a la izquierda

def main():
    import cv2; SS = 2; rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], float)
    class Lienzo:
        def __init__(s, w, h, sem): s.w, s.h = w*SS, h*SS; s.c = np.zeros((s.h, s.w, 3), np.float32); s.a = np.zeros((s.h, s.w), np.uint8); s.r = np.random.default_rng(sem)
        def p(s, q): return np.round(np.array([[x*s.w*16, (1-y)*s.h*16] for x, y in q])).astype(np.int32)      # coordenadas de 0 a 1
        def poli(s, q, col): k = [s.p(q)]; cv2.fillPoly(s.c, k, tuple(float(v) for v in col), cv2.LINE_AA, 4); cv2.fillPoly(s.a, k, 255, cv2.LINE_AA, 4)
        def linea(s, q, w, col): k = [s.p(q)]; g = max(1, int(round(w*s.w))); cv2.polylines(s.c, k, False, tuple(float(v) for v in col), g, cv2.LINE_AA, 4); cv2.polylines(s.a, k, False, 255, g, cv2.LINE_AA, 4)
        def luz(s, col, t, d=.10): return np.clip(np.array(col)*(t+s.r.normal(0, d)), 0, 255)
    def forma(tipo, n=9):                                         # medio contorno de una hoja: (largo, ancho) de 0 a 1
        t = np.linspace(0, 1, n*(2 if tipo in ('lobulo', 'sierra') else 1)); w = {'oval': np.sin(np.pi*t**.85), 'lanza': np.sin(np.pi*t**.8)**.8, 'triangulo': np.sin(np.pi*np.minimum(1, t**.55))*(1-.25*t), 'lobulo': np.sin(np.pi*t**1.25)*(.78+.34*np.abs(np.sin(t*np.pi*4.5))), 'sierra': np.sin(np.pi*t**.85)*(1+.12*np.sign(np.sin(t*50))), 'aguja': np.minimum(1, 6*(1-t))*np.minimum(1, 8*t+.3)}[tipo]; return t, np.maximum(w, 0)
    def hoja(L, b, an, l, w, tipo, col, t=1., nervio=.18, curva=0., asp=1.):
        """hoja desde el punto b con angulo an (radianes, 0 hacia arriba); l, w en fraccion de la celda. asp: alto/ancho de la celda"""
        T, W = forma(tipo); q = lambda s, o: (lambda a: (b[0]+(math.sin(a)*l*s+math.cos(a)*o), b[1]+(math.cos(a)*l*s-math.sin(a)*o)/asp))(an+curva*s); c1 = L.luz(col, t); c2 = c1*.84
        L.poli([q(s, 0) for s in T]+[q(s, o*w/2) for s, o in zip(T[::-1], W[::-1])], c1); L.poli([q(s, 0) for s in T]+[q(s, -o*w/2) for s, o in zip(T[::-1], W[::-1])], c2)
        if nervio: L.linea([q(s, 0) for s in (0, .4, .8)], max(.0012, w*.05), c1*(1+nervio))
    def mata(L, col, tipo, l, w, n=150, R=.43, tallo='#5a4632', nramas=9, capas=3, caida=0., curva=.2, dens=1., flor=None, nervio=.18, centro=(.5, .47)):
        """rama frondosa: ramillas desde el pie y hojas en capas, de las hondas, oscuras, a las de fuera, claras"""
        r = L.r; col = rgb(col); ts = rgb(tallo); P = []
        for i in range(nramas):
            a = (i/(nramas-1)-.5)*3.6 if nramas > 1 else 0; e = r.uniform(.6, 1.)*R*1.9*(1-.35*abs(a)/1.8); k = [(.5, .02)]
            for j in range(1, 7): s = j/6; aa = a*(.35+.65*s)+r.normal(0, .06); k.append((k[-1][0]+math.sin(aa)*e/6, k[-1][1]+math.cos(aa)*e/6-caida*s*.05))
            L.linea(k, .007*(1-.4*abs(a)/1.8), ts*r.uniform(.8, 1.1)); P += [(q, math.atan2(k[min(6, j+1)][0]-q[0], (k[min(6, j+1)][1]-q[1]) or 1e-3), j/6) for j, q in enumerate(k) if j > 1]
        for c in range(capas):
            t = .50+.50*(c+1)/capas; m = int(n*dens/capas)
            for _ in range(m):
                q, a, s = P[r.integers(len(P))]; d = r.normal(0, R*.22, 2); x, y = q[0]+d[0], q[1]+d[1]; dc = math.hypot((x-centro[0]), (y-centro[1]))
                if dc > R*1.02: continue
                an = a+r.normal(0, .95)+(math.pi-a)*caida*r.uniform(.5, 1); an = an if caida else an; ll = l*r.uniform(.7, 1.1)
                if not (.015 < x+math.sin(an)*ll < .985 and .01 < y+math.cos(an)*ll < .985): continue
                hoja(L, (x, y), an, ll, w*r.uniform(.8, 1.1), tipo, col*np.array([1+r.normal(0, .07), 1, 1+r.normal(0, .05)]), t*(1.0+.12*(y-.4)), nervio, r.normal(0, curva))
            if flor and c == capas-1:
                fc, fr, fn, cen = flor
                for _ in range(fn):
                    q, a, s = P[r.integers(len(P))]; x, y = q[0]+r.normal(0, R*.26), q[1]+r.normal(0, R*.26)
                    if math.hypot(x-centro[0], y-centro[1]) > R*.98: continue
                    for k in range(5): aa = k*2*math.pi/5+r.uniform(0, 6); hoja(L, (x, y), aa, fr*r.uniform(.8, 1.1), fr*.95, 'oval', rgb(fc), r.uniform(.85, 1.02), 0)
                    if cen: cv2.circle(L.c, (int(x*L.w), int((1-y)*L.h)), max(1, int(fr*.25*L.w)), tuple(float(v) for v in rgb(cen)), -1, cv2.LINE_AA)
    def agujas(L, a, b, l, n, col, t, w=.0035, abre=.9, puntas=None, asp=1.):
        """ramilla de conifera entre a y b, con agujas a los dos lados"""
        r = L.r; a, b = np.array(a, float), np.array(b, float); d = b-a; an = math.atan2(d[0], d[1]*asp)
        for i in range(n):
            s = i/max(1, n-1); q = a+d*s
            for sd in (1, -1): aa = an+sd*abre*r.uniform(.75, 1.15); e = l*r.uniform(.8, 1.15)*(1-.35*s); L.linea([q, (q[0]+math.sin(aa)*e, q[1]+math.cos(aa)*e/asp)], w, L.luz(col, t, .12))
    def rama_conifera(L, col, l=.045, largo=.96, nieve=False, sem=0, ancho=.46, asp=2., ralo=1.):
        """rama plana de abeto en una celda alta: eje, ramillas en espiga y agujas; con nieve, las de arriba van cargadas"""
        r = L.r; col = rgb(col); eje = [(.5+.012*math.sin(i), .01+largo*i/20) for i in range(21)]; L.linea(eje, .018, rgb('#5a4636')); R = []
        for i in range(int(30*ralo)):
            s = .04+.93*i/(30*ralo-1); y = .01+largo*s; e = ancho*(math.sin(math.pi*min(1, s*.62+.38))**.8)*r.uniform(.80, 1.05)
            for sd in (1, -1): aa = sd*(.98-.25*s)+r.normal(0, .05); q = (.5+math.sin(aa)*e, min(.985, y+math.cos(aa)*e/asp-.012)); R.append(((.5, y), (q[0], q[1]), s))
        R.append(((.5, .85), (.5, .985), 1)); r.shuffle(R)
        for c, t in ((0, .52), (1, .80), (2, 1.05)):
            for a, b, s in R:
                if c == 0: L.linea([a, b], .008, rgb('#4d3d2f'))
                k = (np.array(b)-a); o = r.normal(0, .010, 2); agujas(L, np.array(a)+o, np.array(b)+o, l*(1.1-.2*c), int(26*max(.3, np.hypot(k[0], k[1]*asp)/.45)), col*np.array([1, 1+.04*c, 1]), t, .0042, .75, asp=asp)
        if nieve:
            B = rgb('#eef3f8')
            for a, b, s in R:
                a, b = np.array(a), np.array(b); d = b-a
                for k in np.linspace(.10, 1., 12):
                    if r.random() < .22: continue
                    q = a+d*k+r.normal(0, .006, 2); g = .030*r.uniform(.6, 1.2)*(1.15-.4*k); w = tuple(float(v) for v in L.luz(B, r.uniform(.88, 1.), .02)); gi = r.uniform(0, 180); [cv2.ellipse(z, (int(q[0]*L.w), int((1-q[1])*L.h)), (int(g*L.w*1.2), int(g*L.w*.8)), gi, 0, 360, k_, -1, cv2.LINE_AA) for z, k_ in ((L.c, w), (L.a, 255))]
    def penacho(L, col, l, n=11, m=46, nieve=False, R=.33, w=.0040, tallo='#6a4a34'):
        """ramillete de pino: ramillas en abanico con agujas largas en brocha"""
        r = L.r; col = rgb(col); Q = []
        for i in range(n): a = (i/(n-1)-.5)*4.2+r.normal(0, .12); e = R*r.uniform(.65, 1.1); b = (.5+math.sin(a)*e, .40+math.cos(a)*e*.95); L.linea([(.5, .02), (.5+math.sin(a)*e*.35, .25+math.cos(a)*e*.3), b], .009, rgb(tallo)); Q.append((b, a))
        for t in (.50, .74, 1.0, 1.12):
            for b, a in Q:
                o = r.normal(0, .02, 2)
                for _ in range(m//2):
                    aa = a+r.normal(0, .85); s = r.uniform(-.09, .02); q = (b[0]+math.sin(a)*s+o[0], b[1]+math.cos(a)*s+o[1]); e = l*r.uniform(.7, 1.1); f = (q[0]+math.sin(aa)*e, q[1]+math.cos(aa)*e)
                    if .012 < f[0] < .988 and .012 < f[1] < .988: L.linea([q, f], w, L.luz(col, t, .12))
        if nieve:
            for b, a in Q:
                for _ in range(9): q = (b[0]+r.normal(0, .045), b[1]+r.normal(.02, .035)); g = r.uniform(.018, .042); c = tuple(float(v) for v in L.luz(rgb('#eef3f8'), r.uniform(.88, 1.), .02)); [cv2.ellipse(z, (int(q[0]*L.w), int((1-q[1])*L.h)), (int(g*L.w*1.25), int(g*L.w*.8)), 0, 0, 360, k, -1, cv2.LINE_AA) for z, k in ((L.c, c), (L.a, 255))]
    def tufos(L, col, nieve=False):
        """alerce: ramillas finas con brochas cortas"""
        r = L.r; col = rgb(col); T = []
        for i in range(9):
            a = (i/8-.5)*2.9; k = [(.5, .02)]
            for j in range(8): aa = a*(.4+.6*j/7)+r.normal(0, .08); k.append((k[-1][0]+math.sin(aa)*.105, k[-1][1]+math.cos(aa)*.108-.012*j*abs(a)*.5))
            k = [q for q in k if .03 < q[0] < .97 and q[1] < .96]; L.linea(k, .007, rgb('#6b5340')); T += k[1:]+[((p[0]+q[0])/2, (p[1]+q[1])/2) for p, q in zip(k[1:], k[2:])]
        for t in (.6, .85, 1.08):
            for q in T:
                for _ in range(15): a = r.uniform(0, 6.28); e = r.uniform(.022, .040); L.linea([q, (q[0]+math.sin(a)*e, q[1]+math.cos(a)*e)], .0042, L.luz(col, t, .12))
        if nieve: [[cv2.ellipse(z, (int(q[0]*L.w), int((1-q[1]-.012)*L.h)), (int(g*L.w*1.5), int(g*L.w*.75)), 0, 0, 360, k, -1, cv2.LINE_AA) for z, k in ((L.c, (238., 243., 248.)), (L.a, 255))] for q in T for g in [r.uniform(.010, .022)] if r.random() < .8]
    def briznas(L, cols, n, h=(.5, .95), w=.012, abre=.35, base=.30, espiga=None, curva=.5):
        """mata de hierba: hojas finas desde abajo"""
        r = L.r
        for i in range(n):
            t = .55+.5*i/n; x = .5+r.normal(0, base/2.2); x = min(.93, max(.07, x)); a = (x-.5)*abre*2.2+r.normal(0, abre*.45); H = r.uniform(*h); c = L.luz(rgb(cols[r.integers(len(cols))]), t, .08); k = []; cu = r.normal(0, curva)+a*.8
            for j in range(9): s = j/8; aa = a+cu*s*s; k.append((x+math.sin(aa)*H*s, .005+math.cos(aa*.9)*H*s))
            k = [q for q in k if .01 < q[0] < .99]; q1 = [(p[0]-w/2*(1-(j/len(k))**1.6), p[1]) for j, p in enumerate(k)]; q2 = [(p[0]+w/2*(1-(j/len(k))**1.6), p[1]) for j, p in enumerate(k)]
            if len(k) < 4: continue
            L.poli(q1+q2[::-1], c)
            if espiga and r.random() < espiga[1]: f = k[-1]; d = math.atan2(f[0]-k[-3][0], f[1]-k[-3][1]); [hoja(L, (f[0]-math.sin(d)*u*espiga[2], f[1]-math.cos(d)*u*espiga[2]), d+sd*.35*min(1, .3+2*u), espiga[2]*.34*(.45+.55*math.sin(math.pi*min(1, .08+.8*u))), espiga[3]*(.25+.75*math.sin(math.pi*min(1, .08+.8*u))), 'oval', rgb(espiga[0]), t*1.05, 0) for u in np.linspace(0, 1, 7) for sd in (-1, 1) if .01 < f[0] < .99 and f[1] < .97]
    def tallos_flor(L, col, fl, n, r0, cen, petal=6, h=(.45, .9), hojas='#5d7a3a'):
        briznas(L, [hojas, '#6f8a45'], 46, (.25, .62), .010, .4, .55); r = L.r
        for i in range(n):
            x = r.uniform(.12, .88); H = r.uniform(*h); x2 = min(.92, max(.08, x+r.normal(0, .06))); L.linea([(x, .0), ((x+x2)/2+.01, H*.5), (x2, H)], .006, L.luz(rgb(hojas), .9)); a0 = r.uniform(0, 6)
            for t in ((.8, 1.) if petal < 8 else (1.,)): [hoja(L, (x2, H), a0+(k+.5*(t < 1))*2*math.pi/petal, r0*r.uniform(.85, 1.1), r0*(1.1 if petal < 8 else .42), 'oval', rgb(fl), t*r.uniform(.9, 1.03), 0) for k in range(petal)]
            cv2.circle(L.c, (int(x2*L.w), int((1-H)*L.h)), int(r0*.32*L.w), tuple(float(v) for v in rgb(cen)), -1, cv2.LINE_AA)
    def seca(L, nieve=False, col='#6e6257'):
        r = L.r
        def rama(q, a, l, w, k):
            if k == 0 or l < .02: return
            p = [q]
            for _ in range(5): a += r.normal(0, .13); p.append((p[-1][0]+math.sin(a)*l/5, p[-1][1]+math.cos(a)*l/5))
            L.linea(p, w, L.luz(rgb(col), .95, .08))
            if nieve: L.linea([(x-w*.1, y+w*.45) for x, y in p], w*.75, rgb('#eef3f8'))
            for j in (1, 2, 3, 4, 5):
                for sd in (1, -1):
                    if r.random() < .72: rama(p[j], a+sd*r.uniform(.45, .95), l*r.uniform(.42, .62), w*.60, k-1)
        rama((.5, .01), 0., .46, .017, 4); rama((.5, .2), .7, .33, .011, 3); rama((.5, .2), -.7, .33, .011, 3)
    D = {'roble': lambda L: mata(L, '#6f8a3e', 'lobulo', .115, .068, 330), 'haya': lambda L: mata(L, '#7a9a45', 'oval', .085, .056, 420), 'castano': lambda L: mata(L, '#76943c', 'sierra', .19, .060, 200, curva=.3), 'abedul': lambda L: mata(L, '#83a047', 'triangulo', .062, .050, 420, caida=.35, tallo='#6b4a3a'), 'eucalipto': lambda L: mata(L, '#83a084', 'lanza', .20, .030, 230, caida=.75, curva=.5, tallo='#8a5b46'), 'encina': lambda L: mata(L, '#66753f', 'oval', .052, .032, 760, tallo='#4d4338'), 'olivo': lambda L: mata(L, '#93a07c', 'lanza', .088, .018, 560, tallo='#6b6252'), 'chopo': lambda L: mata(L, '#7d9c3f', 'triangulo', .078, .066, 330), 'haya_otono': lambda L: mata(L, '#b8692a', 'oval', .085, .056, 420), 'abedul_otono': lambda L: mata(L, '#d3a52e', 'triangulo', .062, .050, 400, caida=.35), 'almendro': lambda L: mata(L, '#7f9a4a', 'lanza', .05, .016, 40, tallo='#4a3a34', flor=('#f6e3e6', .026, 210, '#c9788a')), 'vid': lambda L: mata(L, '#6d8f35', 'lobulo', .15, .14, 120, nramas=6), 'adelfa': lambda L: mata(L, '#58753f', 'lanza', .16, .026, 260, flor=('#d9668f', .034, 60, '#f4d6df')), 'zarza': lambda L: mata(L, '#557038', 'sierra', .085, .055, 330, caida=.2, tallo='#6b3f3c'), 'acebo': lambda L: mata(L, '#456a3a', 'sierra', .078, .044, 420, flor=('#b3261e', .012, 60, None)), 'azufaifo': lambda L: mata(L, '#7c8a4a', 'oval', .034, .020, 420, tallo='#8d8272', nramas=13), 'arandano': lambda L: mata(L, '#5f7d35', 'oval', .036, .024, 640, tallo='#6a4a30'),
         'pino': lambda L: penacho(L, '#738e48', .20), 'pino_corto': lambda L: penacho(L, '#66865a', .115, 13, 56), 'pino_nieve': lambda L: penacho(L, '#55703c', .20, nieve=True), 'pino_corto_nieve': lambda L: penacho(L, '#5c7b55', .115, 13, 56, nieve=True), 'alerce': lambda L: tufos(L, '#87a552'), 'alerce_otono': lambda L: tufos(L, '#d49a35'), 'alerce_nieve': lambda L: tufos(L, '#8a7a5c', True), 'cipres': lambda L: mata(L, '#587346', 'aguja', .085, .012, 900, R=.46, capas=4, caida=0., curva=.3, nramas=11, nervio=0, tallo='#4a3b2c'),
         'tojo': lambda L: mata(L, '#4f6b34', 'aguja', .06, .008, 720, nervio=0, tallo='#5b5a34', nramas=11, flor=('#e7b91e', .020, 120, None)), 'brezo': lambda L: mata(L, '#5a6a42', 'aguja', .034, .008, 700, nervio=0, nramas=15, tallo='#6a4a3a', flor=('#a8558f', .011, 520, None)), 'retama': lambda L: mata(L, '#6f8145', 'aguja', .15, .006, 420, nervio=0, nramas=17, tallo='#71804a', flor=('#ecc52a', .015, 160, None)), 'taray': lambda L: mata(L, '#8a9a72', 'aguja', .055, .010, 760, nervio=0, nramas=13, caida=.2, tallo='#7a4f42', flor=('#dba9b0', .009, 160, None)), 'rododendro': lambda L: mata(L, '#4c6a35', 'oval', .085, .030, 380, flor=('#c43a6b', .026, 100, '#e88aa8')), 'tomillo': lambda L: mata(L, '#7d8a68', 'aguja', .024, .008, 900, nervio=0, nramas=17, tallo='#7a6a55', flor=('#b79ac4', .010, 150, None)),
         'seca': seca, 'seca_nieve': lambda L: seca(L, True), 'vid_seca': None,
         'hierba': lambda L: briznas(L, ['#7fa843', '#93b552', '#6c923b'], 120, (.35, .95), .013, .38, .62), 'hierba_alta': lambda L: briznas(L, ['#8dab4f', '#a3b65c', '#789642'], 105, (.45, .97), .010, .30, .55, ('#b6a66a', .4, .13, .016)), 'hierba_seca': lambda L: briznas(L, ['#c2a865', '#d3bc7c', '#a88f52'], 115, (.35, .95), .010, .38, .60, ('#cdb778', .3, .10, .014)), 'esparto': lambda L: briznas(L, ['#a3a067', '#8d9158', '#bfb27a', '#75804a'], 170, (.5, .98), .0065, .60, .22, None, .9), 'trigo': lambda L: briznas(L, ['#cda84e', '#d9b862', '#b8923f'], 95, (.62, .90), .008, .10, .85, ('#dcbc68', .9, .13, .026), .12), 'cana': lambda L: briznas(L, ['#8aa04e', '#a3ad5e', '#6f8a40'], 70, (.55, .98), .020, .28, .6, ('#b89c78', .35, .16, .03)), 'junco': lambda L: briznas(L, ['#55753a', '#668545', '#486731'], 130, (.55, .97), .0075, .30, .35, ('#7a5a38', .12, .05, .014), .25),
         'amapola': lambda L: tallos_flor(L, None, '#c8281c', 15, .050, '#1d1718', 4), 'margarita': lambda L: tallos_flor(L, None, '#f3f1ea', 20, .038, '#e2ac1f', 12)}
    def palmera(L):
        r = L.r; L.linea([(.5, .0), (.5, .99)], .022, rgb('#8d8a4c'))
        for t in (.62, .85, 1.05):
            for i in range(62):
                s = i/61; y = .03+.94*s; e = .47*math.sin(math.pi*min(1, .16+s*.86))**.7
                for sd in (1, -1): a = sd*(1.15-.75*s)+r.normal(0, .05); hoja(L, (.5, y), a, e*r.uniform(.88, 1.05), .017, 'aguja', rgb('#738a45'), t, .1, asp=2.)
    def helecho(L):
        r = L.r; L.linea([(.5, .0), (.5, .985)], .012, rgb('#7d7a3c'))
        for i in range(27):
            s = i/26; y = .10+.87*s; e = .44*(1-s)**.75*(.55+.45*min(1, s*5))
            for sd in (1, -1):
                a = sd*(1.32-.35*s); q = lambda u: (.5+math.sin(a)*e*u, y+math.cos(a)*e*u/2); L.linea([q(0), q(1)], .004, rgb('#6f7f3a'))
                for j in range(max(3, int(17*e/.44))): u = (j+.6)/max(3, int(17*e/.44)); [hoja(L, q(u), a+k*1.25, .046*(1-u*.65)*(.5+e), .017, 'oval', rgb('#6c9438'), r.uniform(.72, 1.05), 0, asp=2.) for k in (1, -1)]
    def girasol(L):
        r = L.r; L.linea([(.5, .0), (.49, .5), (.5, .80)], .034, rgb('#6d8a3e')); [hoja(L, (.5, y), sd*r.uniform(.9, 1.35), .42, .26, 'triangulo', rgb('#5f8238'), t, .2, asp=2.) for y, sd, t in ((.20, 1, .75), (.27, -1, .8), (.38, 1, .9), (.46, -1, .95), (.57, 1, 1.), (.63, -1, 1.05))]; c = (.5, .83)
        for t, R in ((.80, .40), (1., .34)): [hoja(L, c, k*2*math.pi/20+t, R, .10, 'oval', rgb('#efb71c'), t*r.uniform(.92, 1.05), .1, asp=2.) for k in range(20)]
        for R, h in ((.19, '#5d3a1c'), (.12, '#3f2716'), (.06, '#6b5a24')): cv2.circle(L.c, (int(c[0]*L.w), int((1-c[1])*L.h)), int(R*L.w), tuple(float(v) for v in rgb(h)), -1, cv2.LINE_AA)
    D |= {'palmera': palmera, 'helecho': helecho, 'girasol': girasol, 'picea': lambda L: rama_conifera(L, '#5c7a4c'), 'picea_nieve': lambda L: rama_conifera(L, '#4f6c48', nieve=True), 'abeto': lambda L: rama_conifera(L, '#4f7358', l=.036, ralo=1.15), 'abeto_nieve': lambda L: rama_conifera(L, '#486a54', l=.036, ralo=1.15, nieve=True)}
    def cepa(L):                                                  # tronco retorcido de vid, sin hojas
        r = L.r; L.linea([(.5, 0), (.46, .12), (.54, .22), (.49, .34), (.5, .42)], .10, rgb('#4d3d31')); L.linea([(.48, 0), (.45, .12), (.52, .22), (.48, .33)], .035, rgb('#6b5746'))
        for a in (-1., -.5, .1, .6, 1.05): k = [(.5, .40)]; [k.append((k[-1][0]+math.sin(a+r.normal(0, .25))*.09, k[-1][1]+math.cos(a)*.055)) for _ in range(4)]; L.linea(k, .035, rgb('#54443a'))
    D['vid_seca'] = cepa
    global _celda
    def _celda(k):
        i, n = k; x, y, w, h = CELDAS[n]; L = Lienzo(w, h, 100+i); D[n](L); a = cv2.resize(L.a, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)/255; m = (L.a > 100).astype(np.float32); pc = cv2.resize(L.c*m[..., None], (w, h), interpolation=cv2.INTER_AREA); pm = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA); C = pc/np.maximum(pm, 1e-3)[..., None]; ok = pm > .25; acc, wac = C*ok[..., None], ok.astype(np.float32)
        for s in (1.5, 4, 12, 40, 120):                           # el color se extiende por debajo de lo transparente, para que no salgan bordes negros
            b, bw = cv2.GaussianBlur(acc, (0, 0), s), cv2.GaussianBlur(wac, (0, 0), s); f = (bw > 1e-3) & ~ok; C[f] = (b/np.maximum(bw, 1e-6)[..., None])[f]; ok |= f
            if ok.all(): break
        a[[0, 1, -1, -2], :] = 0; a[:, [0, 1, -1, -2]] = 0; return n, np.dstack([np.clip(C, 0, 255), np.clip((a-.08)*1.25, 0, 1)*255]).astype(np.uint8)
    import multiprocessing as mp; from PIL import Image; cv2.setNumThreads(1); os.makedirs(TEX, exist_ok=True); A = np.zeros((LADO, LADO, 4), np.uint8)
    with mp.get_context('fork').Pool(4) as p:
        for n, c in p.imap_unordered(_celda, enumerate(CELDAS)): x, y, w, h = CELDAS[n]; A[y:y+h, x:x+w] = c
    Image.fromarray(A).quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(f'{TEX}/Hojas_Color.png', optimize=True); print(os.path.getsize(f'{TEX}/Hojas_Color.png')//1000, 'kB')      # con 256 colores se ve igual y pesa seis veces menos
if __name__ == '__main__': main()
