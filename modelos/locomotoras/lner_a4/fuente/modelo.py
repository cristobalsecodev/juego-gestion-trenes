"""Maquina de la A4 60007 «Sir Nigel Gresley» de los Ferrocarriles Britanicos (LNER 4498), con el azul de expresos de 1949-1951 que lleva hoy: datos, textura y piezas propias. El resto lo hacen el molde de locomotoras y las piezas de vapor (../../comun).
Uso: python modelo.py [textura] [ficha] [modelo [LODn...]] [verificar] [render [rapido] [vista...]]   (con el modulo bpy). Las ordenes valen para la maquina y el tender (tender.py); la ficha, la comprobacion y las vistas estan en conjunto.py.
Metros, Z arriba, frente hacia -Y. Distancias d desde el plano de topes delantero. Medidas de seis fotos ajustadas a la vez (error medio de 4,6 px), con las cotas publicadas: largo con tender, ruedas, empate acoplado, alto de la chimenea, carrera y biela.
La envolvente es una sola superficie (capota.py). Las bielas y la distribucion se calculan con sus articulaciones (../../comun/vapor.py)."""
from comunes import *
import capota as c
ZEJE = 1.070                                                             # altura de los cilindros
MEC = v.Walschaerts(eje=(EJES[3], RM), man=.330, bie=3.378, zci=ZEJE, exc=(-.205, -.079), pco=(5.66, 1.63), bco=.50, bex=1.68, tac=.06, rad=1.95, zpa=1.66, zva=1.56, zba=.80, bun=.41, brazo=(.05, -.21))
FASE = 2*pi/3; REPOSO = math.radians(292)                                # las manivelas de una maquina de tres cilindros van a un tercio de vuelta; giro de los ejes acoplados en el modelo parado
# ================= TEXTURA =================
borde = lambda d: 1.10+.185*float(np.clip((d-9.8)/1.9, 0, 1))              # hasta donde llega el azul en la falda: despues va la tira antideslizante
def _tira(d):
    s = float(c.S_D(d)); t = np.linspace(3, 4, 41); q = c.punto(np.full(41, s), t); return float(np.interp(borde(d), q[:, 0], q[:, 2]))
TIRA = [(d, _tira(d)) for d in np.arange(2.2, 12.05, .1)]
def lado(L, i):
    """costado entero: envolvente, costado de la cabina y, por debajo del canto, las chapas negras"""
    N = NEGRO; R = c.RIBETE; rb = [(d, z) for d, z in R]; r = .30
    negro = [(0, .6), (0, 3.8), (3.86, 3.80), (3.80, 3.868)]+rb[1:-1]+[(3.9, TIRA[17][1])]+TIRA[18:]+[(12.04, 1.45), (12.63, 1.392), (13.27, 1.292), (13.95, 1.262), (13.95, .6)]; L.poli(negro, N, r=r)
    def filete(q, cerrada=False, a=.074, n=.010): L.trazo(q, a, BLANCO, cerrada); L.trazo(q, a-2*n, N, cerrada)
    for d in c.BANDAS: L.linea([(d-.040, 1.6), (d-.040, 3.7)], 1, -.8); L.linea([(d+.040, 1.6), (d+.040, 3.7)], 1, -.8); z = float(np.interp(d, *np.array(TIRA).T)); filete([(d, z-.1), (d, 3.8)]); L.remaches((d, z+.10), (d, z+.62), .17, 3, 1.2)
    L.poli(TIRA+[(d, float(c.canto(d))+.004) for d in np.arange(12.0, 2.15, -.1)], '#33353a', r=.75)          # tira antideslizante, con sus estrias
    D_ = np.arange(2.2, 12.01, .1); L.poli([(d, float(c.canto(d))+.003) for d in D_]+[(12.0, .6), (2.2, .6)], N, r)          # tapa las puntas de las bandas
    for d in np.arange(2.3, 12.0, .045): z0, z1 = float(c.canto(d)), np.interp(d, *np.array(TIRA).T); L.linea([(d, z0), (d+.02, z1)], 1, .7)
    filete(R)
    pega(L, i, cifras('60007', CREMA, .92, .80), 12.80, 2.170, 1.02, .345, AZUL)
    # juntas, registros con sus bisagras y tiradores, tapones de lavado
    L.linea([(10.42, 3.7), (10.70, 3.24), (10.94, 2.42), (11.02, 1.62)], 2); L.linea([(11.45, 2.92), (12.03, 1.45)], 2, -.7); L.remaches((10.95, 2.36), (11.01, 1.70), .16, 3, 1.1)
    for a, e, z0, z1 in ((2.07, 2.88, 2.172, 2.385), (3.98, 4.60, 2.262, 2.535), (6.03, 6.62, 2.228, 2.485), (8.06, 8.76, 2.038, 2.355)):
        L.linea([(a, z0), (e, z0), (e, z1), (a, z1)], 2, -.9, True); [L.rect(k-.055, k+.055, z1-.012, z1+.010, '#1a3f84') for k in np.linspace(a+.10, e-.10, 3)]
        for k in np.linspace(a+.10, e-.10, 3): L.remaches((k-.04, z1-.03), (k+.04, z1-.03), .04, 2, 1.2); L.linea([(k-.055, z1), (k+.055, z1)], 3, 1.)
    L.linea([(3.55, 2.22), (3.74, 2.22), (3.74, 2.39), (3.55, 2.39)], 1, -.9, True); [L.remaches((3.57, z), (3.72, z), .05, 2, 1.2) for z in (2.24, 2.37)]
    a = np.linspace(0, 2*pi, 20); L.linea([(10.20+.10*cos(t), 2.16+.10*sin(t)) for t in a], 1, -.9)
    # chapas negras: roblones de los cilindros y del frente
    for d in (2.25, 3.09): L.remaches((d, .90), (d, 1.90), .105, 3, 1.4)
    L.linea([(2.31, .8), (2.31, 1.93)], 1, -.7); L.linea([(3.03, .8), (3.03, 1.97)], 1, -.7); L.remaches((.86, .92), (.86, 1.58), .16, 3, 1.4); L.remaches((.60, 1.30), (.70, 1.02), .15, 3, 1.4)
    [L.remaches((a_, float(c.canto(a_))-.045), (a_+.8, float(c.canto(a_+.8))-.045), .20, 3, 1.4) for a_ in np.arange(1.0, 13., .8)]; L.linea([(.94, .8), (.94, 1.72)], 1, -.7)
    # cabina
    r_ = m.arco([(12.90, 1.42), (12.16, 1.505), (12.16, 2.50), (13.44, 2.50), (13.44, 1.42), (12.90, 1.42)], [0]+[.085]*4+[0], 5); filete(r_, a=.062); L.linea([(12.03, 1.3), (12.03, 3.5)], 2, -.8); L.linea([(13.52, 1.3), (13.52, 2.95)], 1, -.7); L.remaches((12.08, 2.62), (13.44, 2.62), .11, 2, .9)
    for a_, e in ((12.14, 12.72), (12.74, 13.32)): L.trazo([(a_, 2.665), (e, 2.665), (e, 3.39), (a_, 3.39)], .035, '#17326c', True)
    L.chorro(12.2, 13.3, 2.66, .5, .10)
def techo(L):
    """medio techo desarrollado desde el eje: a = d, z = -desarrollo"""
    N = NEGRO; g = lambda d, z: -c.largo(*c.en(d, z)); rb = [(d, g(d, z)) for d, z in c.RIBETE[:6]]; L.poli([(0, .1), (3.80, .1), (3.80, -.05)]+rb[1:]+[(1.9, -1.5), (0, -1.5)], N, r=.28)
    q = [(3.86, 0), (3.80, -.06)]+rb; L.trazo(q, .074, BLANCO); L.trazo(q, .054, N)
    for d in c.BANDAS: L.linea([(d-.040, 0), (d-.040, -1.5)], 1, -.8); L.linea([(d+.040, 0), (d+.040, -1.5)], 1, -.8); L.trazo([(d, .1), (d, -1.5)], .074, BLANCO); L.trazo([(d, .1), (d, -1.5)], .054, N)
    L.linea([(10.42, 0), (10.42, -1.5)], 2); q = [(3.84, -.20), (3.30, -.20), (3.24, -.27), (3.24, -.42), (3.34, -.70), (3.42, -.80), (3.84, -.80)]; L.linea(q, 1, -.8); [L.remaches(q[k], q[k+1], .07, 2, 1.2) for k in range(6)]          # tapa de la caja de humos
    for a, e in ((3.95, 6.6), (6.9, 9.4)): L.linea([(a, -.055), (e, -.055)], 1, -.8); L.remaches((a, -.085), (e, -.085), .11, 2, 1.1)
    L.chorro(2.2, 3.4, -.2, .8, .22)
class Punta:
    """textura del frente, proyectada desde delante: x de lado a lado y z"""
    LU, LV, X0, Z0 = 2.32, 2.62, -1.16, .74
    relieve = [([(-.586, 1.73), (-.638, 2.153), (-.772, 3.165), (-.70, 3.178), (.70, 3.178), (.772, 3.165), (.638, 2.153), (.586, 1.73)], True, 3), ([(-.638, 2.153), (.638, 2.153)], False, 2), ([(-1.13, 1.52), (-.90, 1.60), (-.72, 1.69), (-.586, 1.73)], False, 2), ([(.586, 1.73), (.72, 1.69), (.90, 1.60), (1.13, 1.52)], False, 2), ([(-.517, 1.06), (-.517, 1.72)], False, 2), ([(.517, 1.06), (.517, 1.72)], False, 2)]
    def campo(s, w, h_): a, z = np.meshgrid((np.arange(w)+.5)/w*s.LU+s.X0, s.Z0+s.LV-(np.arange(h_)+.5)/h_*s.LV); return a.astype(np.float32), a.astype(np.float32)*0, z.astype(np.float32)
    def param(s, q, cerrado=False): q = np.array(q, float); return np.c_[(q[:, 0]-s.X0)/s.LU, 1-(q[:, 1]-s.Z0)/s.LV]
    def pintura(s, X, D_, Z, A):
        H = np.zeros(X.shape, np.float32); col = np.broadcast_to(rgb(NEGRO), X.shape+(3,)).copy()
        def rem(q0, q1, paso, r=.009):
            n = max(1, int(math.dist(q0, q1)/paso))
            for k in range(n+1): a, z = q0[0]+(q1[0]-q0[0])*k/n, q0[1]+(q1[1]-q0[1])*k/n; e = (np.abs(X-a) < .04) & (np.abs(Z-z) < .04); H[e] = np.maximum(H[e], np.clip(1.3-np.hypot(X[e]-a, Z[e]-z)/r*.8, 0, 1)*1.4)
        for e in (1, -1):
            rem((e*.655, 1.80), (e*.690, 2.153), .11); rem((e*.690, 2.24), (e*.805, 3.10), .12); rem((e*.495, 1.12), (e*.495, 1.68), .075); rem((e*.54, 1.12), (e*.54, 1.68), .075); rem((e*.46, 1.70), (e*.08, 1.70), .13); rem((e*.66, 1.67), (e*1.08, 1.50), .10); rem((e*1.08, 1.42), (e*1.075, .95), .12)
        rem((-.68, 3.215), (.68, 3.215), .075); rem((-.70, 3.140), (.70, 3.140), .14)
        return col, np.full(X.shape, .20, np.float32), H
def cifras(t, col, k=.80, an=.86): return letrero(t, col, k, .5+k/2, 'Sans-Bold', an)
def nombre(im, D, e):
    w, h_ = im.size; D.rectangle((0, 0, w-1, h_-1), fill=h.T_(rgb('#b9bab6'))); g = int(.016*e); D.rectangle((g, g, w-1-g, h_-1-g), fill=h.T_(rgb('#131416'))); f = 'Sans-Bold'; al = h_*.56
    from PIL import ImageFont; T = 'SIR NIGEL GRESLEY'; F = ImageFont.truetype(f'{h.LB}{f}.ttf', int(al*1.45)); s_ = [F.getlength(k)*.98 for k in T]; hueco = (w-2*g-.10*e-sum(s_))/(len(T)-1); x = g+.05*e
    for k, a in zip(T, s_): h.texto(im, x, h_*.5+al*.5, k, al, '#cdcecb', an=.98, b=f) if k != ' ' else None; x += a+hueco
def medalla(im, D, e):
    w, h_ = im.size; q = lambda r: (w/2-r*w, h_/2-r*h_, w/2+r*w, h_/2+r*h_); D.rectangle((0, 0, w, h_), fill=h.T_(rgb('#8f7136'))); rng = np.random.default_rng(3)
    for k in range(70): a = 2*pi*k/70; r = .41+.05*rng.random(); x, y = w/2+r*w*cos(a), h_/2+r*h_*sin(a); D.ellipse((x-6, y-6, x+6, y+6), fill=h.T_(rgb(('#c7a254', '#6b5224', '#dcb968')[k % 3])))
    D.ellipse(q(.365), fill=h.T_(rgb('#c2a058'))); D.ellipse(q(.335), fill=h.T_(rgb('#3a3122')))
    for i, t in enumerate(('SIR NIGEL GRESLEY', 'DESIGNER OF', 'THIS LOCOMOTIVE', 'THE HUNDREDTH', 'PACIFIC', '1937')): h.texto(im, w/2, h_*(.29+.095*i), t, h_*(.034 if len(t) > 13 else .042), '#d8bd7c', b='Sans-Bold', centro=True)
def deposito(im, D, e): w, h_ = im.size; D.rectangle((0, 0, w, h_), fill=h.T_(rgb('#e4e4de'))); D.ellipse((w*.07, h_*.09, w*.93, h_*.91), fill=h.T_(rgb('#141517'))); h.texto(im, w/2, h_*.50, '34', h_*.30, '#e4e4de', centro=True); h.texto(im, w/2, h_*.84, 'A', h_*.26, '#e4e4de', centro=True)
def obra(im, D, e):
    w, h_ = im.size; D.rectangle((0, 0, w, h_), fill=h.T_(rgb('#b9944a'))); D.ellipse((w*.06, h_*.06, w*.94, h_*.94), outline=h.T_(rgb('#7d6129')), width=4)
    for i, (t, k) in enumerate((('LONDON & NORTH', .065), ('EASTERN Rly Co', .065), ('No 1863', .11), ('DONCASTER 1937', .07))): h.texto(im, w/2, h_*(.33+.165*i), t, h_*k, '#3d2e10', b='Sans-Bold', centro=True)
def aviso(im, D, e):
    w, h_ = im.size; D.rectangle((0, 0, w-1, h_-1), fill=h.T_(rgb('#e9e8df')), outline=(60, 60, 60)); D.rectangle((3, h_*.56, w-4, h_-4), fill=h.T_(rgb('#dcc22e'))); D.polygon([(w/2, h_*.06), (w*.10, h_*.50), (w*.90, h_*.50)], fill=(20, 20, 20)); D.polygon([(w/2, h_*.13), (w*.19, h_*.47), (w*.81, h_*.47)], fill=h.T_(rgb('#dcc22e'))); D.line([(w*.54, h_*.20), (w*.44, h_*.33), (w*.56, h_*.33), (w*.46, h_*.45)], fill=(20, 20, 20), width=4); [D.line([(w*.14, h_*k), (w*.86, h_*k)], fill=(70, 66, 40), width=2) for k in (.66, .74, .82, .90)]
ROT = {'nombre':(2.282, .198, 'mate', 360, nombre), 'num_f':(.544, .140, '#141517', 900, cifras('60007', '#e9e8e0', .66, .98)), 'ra9':(.16, .060, 'azul', 900, cifras('RA9', CREMA, .80, .7)), 'a4':(.150, .060, 'negro', 900, cifras('A-4', BLANCO, .80, .9)), 'kings':(.300, .060, 'negro', 900, cifras("KING'S +", BLANCO, .80, .9)), 'medalla':(.30, .30, 'laton', 700, medalla), 'dep':(.125, .095, 'negro', 1400, deposito), 'obra':(.27, .22, 'laton', 700, obra), 'aviso':(.10, .20, 'blanco', 800, aviso)}
H = h.Hoja('T_A4M', AQUI+'/salida', BAR, (.74, 3.68), pal=PAL, color='azul', lado=lado, techo=techo, c_techo='azul', semitecho=1.35, frentes={'morro': (Punta(), 480)}, rotulos=ROT, mugre=.35, mugre_techo=.45, K=292, KT=292); m.preparar(H); v.preparar(m)
# ================= ENVOLVENTE Y CABINA =================
XC, ZAL = 1.300, 3.440                                                   # costado de la cabina y su alero
ARCO = [(1.315, 3.440), (1.205, 3.548), (1.050, 3.668), (.800, 3.802), (.500, 3.912), (.230, 3.962), (0, 3.976)]          # techo de la cabina
arco = lambda x: float(np.interp(abs(x), [q[0] for q in ARCO[::-1]], [q[1] for q in ARCO[::-1]]))
def envolvente(o):
    lv, C, tex = o.lv, o.C, m.tex; ns, paso, nt = ((4, .24, (8, 7, 5, 8)), (2, .55, (3, 3, 2, 4)), (1, 1.6, (2, 1, 1, 2)))[lv]; S = [a+(e-a)*k/ns for a, e in zip(c.s_[:c.NP], c.s_[1:c.NP+1]) for k in range(ns)]; n = int((c.s_[-1]-c.s_[c.NP])/paso)+1; S += list(np.linspace(c.s_[c.NP], c.s_[-1], n)); T = np.r_[[i+k/q for i, q in enumerate(nt) for k in range(q)], 4.]; S = np.array(S)
    if lv == 2: S = np.delete(S, [1, 4])
    P = c.punto(S[:, None], T[None]); N = c.normal(S[:, None], T[None]); A = np.cumsum(np.r_['1', np.zeros((len(S), 1)), np.linalg.norm(np.diff(P, axis=1), axis=2)], axis=1); F = Punta
    for s in (1, -1):
        i_ = 0 if s > 0 else 1; q = lambda i, j: V((s*P[i, j, 0], o.Y(P[i, j, 1]), P[i, j, 2])); w = lambda i, j: V((s*N[i, j, 0], N[i, j, 1], N[i, j, 2]))
        for i in range(len(S)-1):
            for j in range(len(T)-1):
                if S[i+1] < c.s_[2]+1e-6 and T[j+1] <= 1.0+1e-6: continue          # hueco del enganche
                e = N[i:i+2, j:j+2].reshape(4, 3).mean(0); k = ((i, j), (i+1, j), (i+1, j+1), (i, j+1))
                if S[i+1] <= c.s_[c.NP-1]+1e-6 and (abs(e[1]) > .40 or T[j+1] <= 1.5): uv = [tex.uv_zona('morro', (s*P[a][0]-F.X0)/F.LU, 1-(P[a][2]-F.Z0)/F.LV) for a in k]
                elif T[j+1] <= 1.0+1e-6: uv = [tex.uv_techo(P[a][1], A[a]) for a in k]
                else: uv = [tex.uv_lado(P[a][1], P[a][2], i_) for a in k]
                C.cara([q(*a) for a in k], [w(*a) for a in k], uv)
def canto(o, s):
    """angular del borde de la plataforma, que recorre todo el costado"""
    P = o.P; d = np.r_[c.FILAS[3][0][4][1], .50, .59, .745, .91, np.arange(1.19, 13.8, (.30, .60, 1.8)[o.lv]), 13.71]; x = lambda t: float(c.vuelo(t)) if t < 12 else XC; y = o.Y; z = lambda t: float(c.canto(t)); P.loft([[(s*(x(t)-.02), y(t), z(t)+.010), (s*(x(t)+.012), y(t), z(t)+.010), (s*(x(t)+.012), y(t), z(t)-.038), (s*(x(t)-.02), y(t), z(t)-.038)] for t in d], 'negro')
    if o.d1: [P.bolt((s*(x(t)+.012), y(t), z(t)-.015), (s, 0, 0), .011, 'negro') for t in np.arange(1.1, 13.6, .24)]
def faldones(o, s):
    """chapas negras bajo el canto: la del frente, el arco sobre el bogie, el panel de los cilindros y la ceja que sigue hacia atras"""
    lv = o.lv; k = (.14, .3, 1.)[lv]; E = [f[0][4] for f in c.PUNTA]; cr = [(a[1], a[2]) for a in E[:6]]; z = lambda d: float(c.canto(d))-.004; x = lambda d: float(c.vuelo(d))-.004
    ba = m.arco([(3.75, 1.905), (3.20, 1.84), (3.19, .80), (2.17, .80), (2.16, 1.735), (1.4, 1.72), (.92, 1.62), (.90, .785)], [0, .34, .16, .16, .40, .3, .05, 0], (6, 3, 1)[lv]); arr = [(.745, 1.616), (.91, 1.696)]+[(d, z(d)) for d in np.arange(1.2, 3.8, (.2, .5, 1.2)[lv])]+[(3.75, z(3.75))]
    chapa(o, s, cr+arr+ba, x=x)
    if o.d2: chapa(o, s, [(3.74, z(3.74)), *[(d, z(d)) for d in np.arange(4.2, 11.6, .55)], (11.6, z(11.6)), *[(d, z(d)-.085) for d in np.arange(11.6, 4.1, -.55)], (3.74, 1.90)], x=1.285)
VID = ((12.170, 12.690), (12.765, 13.290)); ZV = (2.690, 3.365)           # ventanas laterales
def cabina(o):
    P, G, d2, d1 = o.P, o.G, o.d2, o.d1; Y = o.Y; C, tex = o.C, m.tex; lv = o.lv; z = lambda d: float(c.canto(d))+.004
    q = [(12.03, z(12.03)), (12.63, z(12.63)), (13.27, z(13.27)), (13.71, z(13.71)), (13.71, 2.74), (13.79, 2.80), (13.79, 2.865)]+(m.arco([(13.79, 2.865), (13.47, 2.88), (13.47, 3.30)], [0, .16, 0], 4)[1:-1] if d1 else [(13.47, 2.95)])+[(13.47, ZAL), (12.03, ZAL)]
    for s in (1, -1):
        X = (s, 0, 0); hu = [m.rr((a, ZV[0]), (e, ZV[1]), .05 if d2 else 0, (4, 2, 1)[lv])[::-1] for a, e in VID] if d2 else []; chapa(o, s, q, hu, x=XC, g=.03); S = lambda d, z, k=0.: V((s*(XC+k), Y(d), z))
        for j, (a, e) in enumerate(VID):
            f = [(a+.012, ZV[0]+.012), (e-.012, ZV[0]+.012), (e-.012, ZV[1]-.012), (a+.012, ZV[1]-.012)]
            if not d2: m.lamina(P, [S(*t, .006) for t in ((a, ZV[0]), (e, ZV[0]), (e, ZV[1]), (a, ZV[1]))], 'vidrio', X); continue
            m.marco(P, m.rr((a, ZV[0]), (e, ZV[1]), .05, 4 if d1 else 2), S, -.024, .008, -.034, .012, 'marco')
            if j == 0: m.lamina(G, [S(*t, -.016) for t in f], 'vidrio', X)          # la de atras va abierta
        # frente en cuna, con su ventana: plano a 45 grados que nace de la caldera
        n = V((s*.70711, -.70711, 0)); pt = lambda x, zz, k=0.: V((s*x, Y(12.03-(XC-x)), zz))+n*k; W = tex.sw('azul'); xs = np.linspace(.40, XC, 7 if d1 else 4 if d2 else 2); cont = [(x, arco(x)-.004) for x in xs][::-1]+[(.40, 3.2), (.95, 2.70), (XC, 2.70)]
        ven = m.arco([(1.03, 3.300), (1.232, 3.105), (1.236, 3.462), (.800, 3.762), (.775, 3.640), (.930, 3.440), (1.03, 3.105), (1.10, 3.105)][1:7], [.045]*6 if d1 else [0]*6, 3 if d1 else 1); C.panel(cont, [ven[::-1]] if d2 else [], lambda x, zz: pt(x, zz), n, lambda x, zz: W)
        if d2: m.marco(P, ven, pt, -.024, .012, -.028, .012, 'marco'); m.lamina(G, [pt(*t, -.012) for t in ven], 'vidrio', n)
        else: m.lamina(P, [pt(*t, .008) for t in ven], 'vidrio', n)
        if d2:
            p.asa(P, S(12.16, 2.575), S(13.46, 2.575), X, .045, .013, 'biela'); P.tube([S(13.62, 1.42), S(13.62, 1.42, .055), S(13.62, 2.70, .055), S(13.62, 2.70)], .015, 8 if d1 else 5, 'biela', bend=.03)
            P.box(S(12.10, ZAL-.045, -.01), S(13.47, ZAL-.012, .022), 'azul', .004 if d1 else 0)
        p.r_lado(o, s, 'ra9', 13.24, 1.62, XC) if d2 else None; ovalo(P, 'obra', S(12.80, 1.80), (0, s, 0), (0, 0, 1), X, .125, .098) if d2 else None
    # techo: nace pegado a la caldera y su canto delantero baja en cuna hasta el alero
    na = (0, 1, 2, 3, 4, 5, 6) if d2 else (0, 2, 4, 6); K = [ARCO[i] for i in na]; K = K+[(-a, e) for a, e in K[-2::-1]]; fr = lambda x: 12.02-max(0., min(XC, 1.31)-max(abs(x), .55)); D = lambda x: (fr(x), 13.62-.10*(abs(x)/1.3)**2)
    P.loft([[V((x, Y(D(x)[0]+(D(x)[1]-D(x)[0])*t), z_-g)) for x, z_ in K] for t, g in ((0, .022), (0, 0), (1, 0), (1, .022))], 'techo')
    if d2:
        P.loft([[V((x*.985, Y(D(x)[0]+.02+(D(x)[1]-D(x)[0]-.04)*t), z_-.030)) for x, z_ in K] for t in (0, 1)], 'crema_i', caps=False)
        for s in (1, -1):
            P.loft([[V((s*(1.225+a), Y(d), arco(1.225)+b_)) for a, b_ in ((-.012, -.01), (.012, -.03), (.012, .012), (-.012, .03))] for d in (12.06, 13.54)], 'techo'); n_ = V((s*.29, 0, 1)).normalized(); R_ = Matrix((V((n_.z*s, 0, -abs(n_.x))), V((0, 1, 0)), n_)).transposed(); [(P.box(q_-V((.215, .20, .02)), q_+V((.215, .20, .022)), 'techo', .006 if d1 else 0, R=R_), P.box(q_+V((-.18, -.165, .022)), q_+V((.18, .165, .026)), 'reja_o', 0, R=R_)) for q_ in (V((s*.46, Y(a), arco(.46)+.006)) for a in (12.44, 13.08))]
        P.loft([[V((x, Y(d), z_)) for x, z_ in [(a, b_-.075) for a, b_ in K]+[(a, b_-.012) for a, b_ in K[::-1]]] for d in (13.44, 13.49)], 'negro')
        # dentro: piso, caldera, mandos y asientos, lo justo para lo que se ve por las ventanas
        P.box((-1.27, Y(12.0), 1.42), (1.27, Y(13.70), 1.46), 'madera', 0); P.cyl((0, Y(11.9), 2.88), (0, Y(12.30), 2.88), .93, 24 if d1 else 12, 'mate'); P.box((-.93, Y(11.9), 1.46), (.93, Y(12.30), 2.88), 'mate', 0); P.box((-1.285, Y(12.05), 1.46), (1.285, Y(12.08), 3.0), 'interior', 0)
        for s in (1, -1): P.box((s*.82, Y(12.98), 1.98), (s*1.22, Y(13.36), 2.06), 'madera', .012 if d1 else 0); P.box((s*.86, Y(13.02), 1.46), (s*1.18, Y(13.32), 1.98), 'interior', 0)
        P.cyl((0, Y(12.30), 2.02), (0, Y(12.36), 2.02), .24, 16 if d1 else 8, 'cofre')
        if d1:
            [P.lathe((x, Y(12.31), zz), (0, 1, 0), [(r, 0), (r, .035), (r*.88, .04), (0, .04)], 16, 'laton') for x, zz, r in ((-.42, 3.30, .075), (0, 3.44, .095), (.40, 3.30, .075), (-.18, 3.16, .055), (.22, 3.14, .055))]; P.tube([(-.80, Y(12.34), 2.62), (.80, Y(12.34), 2.62)], .018, 7, 'cobre'); [P.tube([(x, Y(12.33), 1.70), (x, Y(12.36), 2.4), (x*.8, Y(12.36), 3.0)], .014, 6, 'cobre', bend=.05) for x in (-.62, -.52, .54, .66)]
            P.cyl((.86, Y(12.50), 2.10), (.86, Y(12.50), 2.60), .026, 8, 'biela'); P.lathe((.86, Y(12.50), 2.60), (0, 0, 1), [(.12, 0), (.135, .012), (.12, .024)], 16, 'biela', False)
# ================= PIEZAS DE LA ENVOLVENTE =================
def en(o, s, d, z, k=0.): q = c.en(d, z); a, n = c.punto(*q), c.normal(*q); return V((s*(a[0]+n[0]*k), o.Y(a[1]+n[1]*k), a[2]+n[2]*k)), V((s*n[0], n[1], n[2]))
def cima(o, x, d, k=0.):
    """punto de la envolvente a d y x (techo y puerta)"""
    s = np.linspace(c.s_[2], c.s_[-1], 400); t = np.interp(abs(x), c.punto(np.full(30, np.interp(d, [f[0][0][1] for f in c.FILAS[2:]], c.s_[2:])), np.linspace(0, 1.3, 30))[:, 0], np.linspace(0, 1.3, 30)); q = c.punto(s, np.full(400, t)); i = np.interp(d, q[:, 1], s); a, n = c.punto(i, t), c.normal(i, t); return V((a[0]*(1 if x >= 0 else -1)+n[0]*k*(1 if x >= 0 else -1), o.Y(a[1]+n[1]*k), a[2]+n[2]*k)), V((n[0]*(1 if x >= 0 else -1), n[1], n[2]))
def chimenea(o):
    """la chimenea doble, carenada: planta de gota, faldon que se abre sobre la chapa y dos toberas dentro"""
    P, lv = o.P, o.lv; n = (13, 7, 4)[lv]; r = .325; med = [(r*sin(a), 2.445-r*cos(a)) for a in np.linspace(0, pi/2, n)]+[(.322, 2.70), (.300, 2.95), (.250, 3.18), (.165, 3.36), (0, 3.47)]; med = med if lv < 2 else med[:-4]+med[-3:]; pl = med+[(-a, d) for a, d in med[-2:0:-1]]; top = lambda d: float(np.interp(d, (2.0, 2.76, 3.05, 3.24, 3.38, 3.47), (3.988, 3.988, 3.955, 3.905, 3.845, 3.800)))
    def anillo(k, f):
        """k: cuanto se abre la planta; f(d, base): altura"""
        R = []
        for a, d in pl: e = V((a, d-2.62, 0)); e = e.normalized()*k; x, dd = a+e.x, d+e.y; R.append((x, dd, cima(o, x, dd)[0].z)); 
        return [V((x, o.Y(d), f(d, z_))) for x, d, z_ in R]
    if lv < 2: P.loft([anillo(.17, lambda d, z_: z_-.012), anillo(.085, lambda d, z_: z_+.018), anillo(.03, lambda d, z_: min(z_+.075, top(d))), anillo(0, lambda d, z_: min(z_+.20, top(d))), anillo(0, lambda d, z_: top(d)), anillo(-.016, lambda d, z_: top(d)+.003), anillo(-.030, lambda d, z_: top(d)-.006)], 'negro', caps=False); P.loft([anillo(-.030, lambda d, z_: top(d)-.006), anillo(-.035, lambda d, z_: min(3.62, top(d)-.05))], 'fondo')
    else: P.loft([anillo(.10, lambda d, z_: z_-.02), anillo(0, lambda d, z_: z_+.10), anillo(0, lambda d, z_: top(d))], 'negro')
    if lv == 0: [P.lathe((0, o.Y(d), 3.60), (0, 0, 1), [(.20, 0), (.20, .20), (.185, .21), (.17, .19), (.17, 0)], 20, 'mate', False) for d in (2.44, 2.86)]
def silbato(o):
    """el silbato de tres tonos, delante de la chimenea"""
    P = o.P; d1 = o.d1; a = cima(o, 0, 2.02)[0]; x, y = 0, o.Y(2.035)
    if not o.d2: P.cyl((x, y, a.z), (x, y, 3.69), .05, 6, 'laton'); return
    P.cyl((x, y, a.z-.03), (x, y, 3.42), .024, 10, 'hierro'); P.lathe((x, y, 3.40), (0, 0, 1), [(.026, 0), (.040, .02), (.040, .045), (.028, .055), (.028, .075), (.058, .10), (.060, .125), (.050, .13), (.052, .145), (.060, .15), (.060, .285), (.054, .292), (.020, .296), (0, .30)], 18 if d1 else 9, 'laton'); d1 and P.viga((x, y, 3.43), (x+.13, y+.03, 3.41), .016, .010, (0, 0, 1), 'hierro', 0)
def barras(o):
    """pasamanos de los dos costados, tubo del eyector (solo a la izquierda), placas, medallas, tiradores y tapones"""
    P, d1, d2 = o.P, o.d1, o.d2; n = 8 if d1 else 5
    for s in (1, -1):
        Q = [(1.313, 2.597), (1.63, 2.86), (1.91, 3.09), (2.06, 3.185), (2.22, 3.235), (2.6, 3.255), (5.0, 3.260), (9.0, 3.245), (10.2, 3.225), (11.0, 3.19), (11.50, 3.140)]
        if d2: P.tube([en(o, s, *Q[0], .0)[0]]+[en(o, s, *q, .062)[0] for q in Q]+[en(o, s, 11.62, 3.115, .0)[0]], .0155, n, 'hierro', bend=.05); [P.lathe(en(o, s, d, z)[0], en(o, s, d, z)[1], [(.026, 0), (.022, .010), (.012, .02), (.012, .045), (.024, .050), (.024, .074), (0, .078)], 9 if d1 else 5, 'hierro') for d, z in ((1.33, 2.612), (2.15, 3.212), (3.1, 3.257), (4.58, 3.259), (5.94, 3.257), (7.35, 3.252), (8.82, 3.245), (10.06, 3.228), (11.2, 3.17))]
        # placa del nombre y medalla
        a, e = en(o, s, 1.93, 2.712)[0], en(o, s, 4.10, 2.712)[0]; t = (e-a).normalized(); ce = V((s*((abs(a.x)+abs(e.x))/2+.020), o.Y(3.018), 2.712)); ou = V((s*abs(t.y), -s*t.x*s, 0)); der = t*s; p.placa(o, 'nombre', ce, der, (0, 0, 1), ou, .026, 'biela', .004)
        if d2:
            for d in (2.02, 2.7, 3.35, 4.0): P.box(ce+t*(d-3.018)-V((s*.05, .02, .05)), ce+t*(d-3.018)+V((0, .02, .05)), 'negro', 0)
            f = V((s*.03, 0, 0)); p.asa(P, ce+t*(-1.13)+V((0, 0, .125))-f, ce+t*1.13+V((0, 0, .125))-f, (s, 0, 0), .05, .010, 'biela')
        q, w = en(o, s, 7.43, 2.640); ovalo(P, 'medalla', q, (0, s, 0), (0, 0, 1), w, .145, .158, .014)
        if d2:
            for d, z in ((2.457, 2.245), (4.262, 2.335), (6.33, 2.29), (8.37, 2.13)): q, w = en(o, s, d, z); e = en(o, s, d, z-.13)[0]; p.asa(P, q+V((0, -.05, 0)), q, w, .03, .008, 'azul', False); P.tube([q+w*.03, e+w*.03], .008, 6 if d1 else 4, 'azul')
            for d, z, a in ((9.60, 3.42, .15), (10.11, 3.41, .085), (10.72, 3.38, .080), (11.13, 3.345, .070), (11.06, 2.22, .060), (11.60, 2.27, .060)): q, w = en(o, s, d, z); t = V((0, 1, 0)); u_ = w.cross(t).normalized(); N = 16 if d1 else 8; T = [2*pi*k/N for k in range(N)]; P.loft([[q+w*g+t*(a*f*cos(k))+u_*(.075*f*sin(k)) for k in T] for g, f in ((-.01, 1), (.012, 1), (.016, .94))], 'azul'); [P.lathe(q+w*.014+t*x, w, [(.026, 0), (.026, .010), (.012, .012), (.012, .028), (0, .03)], 8 if d1 else 4, 'fondo') for x in ((-.055, .055) if a > .1 else (0,))]
        for d, z in ((1.375, 2.36), (4.13, 3.40), (10.42, 3.40)):
            if d2: q, w = en(o, s, d, z, .003); arr = V((0, 0, 1)); arr = (arr-w*arr.dot(w)).normalized(); p.rotulo(P, 'aviso', q, arr.cross(w), arr, w)
    Q = [(2.98, 3.000, .11), (4.6, 3.005, .085), (6.5, 3.000, .078), (9.4, 2.985, .072), (10.6, 2.970, .075), (11.35, 2.960, .06), (11.95, 2.945, .07)]; q, w = en(o, 1, 2.76, 3.01); P.tube([en(o, 1, 2.84, 3.01, .10)[0]]+[en(o, 1, d, z, k)[0] for d, z, k in Q], .036, 12 if d1 else 6 if d2 else 4, 'negro')
    if d2:
        P.tube([q, en(o, 1, 2.77, 3.01, .085)[0], en(o, 1, 3.03, 3.0, .110)[0]], .048, 14 if d1 else 7, 'laton', bend=.07); P.lathe(q, w, [(.105, -.004), (.105, .014), (.098, .020), (.05, .022)], 18 if d1 else 9, 'laton'); d1 and [P.bolt(q+w*.018+V((0, .08*cos(a), .08*sin(a))), w, .012, 'laton') for a in np.linspace(0, 2*pi, 7)[:-1]]
        [P.lathe(en(o, 1, d, 2.995, .080)[0], (0, 1, 0), [(.036, 0), (.046, .004), (.046, .030), (.036, .034)], 12 if d1 else 6, 'negro', False) for d in (4.72, 6.12, 7.5, 9.02, 10.45)]; q, w = en(o, 1, 3.66, 2.90); P.cyl(q, q+w*.10, .022, 8, 'hierro'); P.lathe(q+w*.08+V((0, -.05, 0)), (0, 1, 0), [(.02, 0), (.036, .012), (.036, .09), (.02, .10)], 10, 'hierro')
def frente(o):
    P, d1, d2, Y = o.P, o.d1, o.d2, o.Y; n = 8 if d1 else 5; bv = .006 if d1 else 0
    # placa del numero, distintivo del deposito, bisagras y soportes
    def pu(x, z, k=0.): z0 = np.array([f[0][0][2] for f in c.PUNTA[2:]]); i = np.interp(z, z0, c.s_[2:c.NP]); t = np.interp(abs(x), c.punto(np.full(20, i), np.linspace(0, 1.2, 20))[:, 0], np.linspace(0, 1.2, 20)); a, w = c.punto(i, t), c.normal(i, t); e = 1 if x >= 0 else -1; return V((e*(a[0]+w[0]*k), Y(a[1]+w[1]*k), a[2]+w[2]*k)), V((e*w[0], w[1], w[2]))
    q = V((0, Y(1.237), 2.830)); p.placa(o, 'num_f', q+V((0, .012, 0)), (1, 0, 0), (0, 0, 1), (0, -1, 0), .012, 'negro', .010)
    if d2: P.box((-.20, Y(1.255), 2.76), (.20, Y(1.38), 2.785), 'negro', bv); [P.box((s*.18-.012, Y(1.25), 2.77), (s*.18+.012, Y(1.42), 2.90), 'negro', 0) for s in (1, -1)]; a, w = pu(0, 2.98); P.box((-.022, a.y-.06, 2.90), (.022, a.y+.05, 3.10), 'negro', bv)
    a, w = pu(0, 1.957); arr = V((0, .70, .72)); arr = (arr-w*arr.dot(w)).normalized(); ovalo(P, 'dep', a, (1, 0, 0), arr, w, .068, .053, .010, 'biela')
    for k, x in (('a4', -.383), ('kings', .313)): a, w = pu(x, 1.262, .003 if d2 else .012); arr = (V((0, 0, 1))-w*w.z).normalized(); p.rotulo(P, k, a, arr.cross(w)*-1 if (arr.cross(w)).x < 0 else arr.cross(w), arr, w)
    if d2:
        for x in (-.437, 0, .437): a, w = pu(x, 1.742); P.cyl(a+V((-.05, -.006, 0)), a+V((.05, -.006, 0)), .013, 8 if d1 else 5, 'negro')
        for x in (-.437, 0, .437): a, w = pu(x, 3.176); P.cyl(a+V((-.06, 0, .004)), a+V((.06, 0, .004)), .013, 8 if d1 else 5, 'negro')
    # faroles de aceite sobre los topes y foco del centro
    for s in (1, -1):
        a, w = pu(s*.80, 1.545); q = V((a.x, a.y-.10, a.z+.02))
        if not d2: P.box(q+V((-.07, -.06, 0)), q+V((.07, .07, .30)), 'blanco', 0); P.lathe(q+V((0, -.06, .13)), (0, -1, 0), [(.055, 0), (0, .02)], 6, '$faro'); continue
        P.box((q.x-.02, q.y-.02, q.z-.035), (q.x+.02, a.y+.06, q.z), 'negro', 0); P.lathe(q, (0, 0, 1), [(.072, 0), (.075, .015), (.075, .19), (.058, .215), (.050, .235), (.060, .24), (.060, .255), (.044, .285), (.046, .30), (.018, .32), (0, .322)], 16 if d1 else 8, 'blanco'); P.lathe(q+V((0, -.06, .115)), (0, -1, 0), [(.05, -.02), (.052, .035), (.060, .040), (.060, .055), (.048, .058)], 16 if d1 else 8, 'blanco'); P.lathe(q+V((0, -.06, .115)), (0, -1, 0), [(.049, .050), (.035, .062), (0, .070)], 14 if d1 else 7, '$faro'); P.tube([q+V((-.062, 0, .20)), q+V((-.070, .01, .34)), q+V((-.03, .015, .42)), q+V((.03, .015, .42)), q+V((.070, .01, .34)), q+V((.062, 0, .20))], .0075, 6 if d1 else 4, 'blanco', bend=.05); d1 and P.box(q+V((-.03, .07, .03)), q+V((.03, .085, .12)), 'blanco', .004)
    a, w = pu(0, 1.60); q = V((0, a.y-.10, 1.565)); P.box(q+V((-.085, -.065, 0)), q+V((.085, .075, .215)), 'cofre', .012 if d1 else 0); P.lathe(q+V((0, -.066, .105)), (0, -1, 0), [(.066, -.01), (.068, .008), (.058, .012)] if d2 else [(.066, 0), (.05, .01)], 18 if d1 else 8, 'biela'); P.lathe(q+V((0, -.066, .105)), (0, -1, 0), [(.060, .004), (.04, .012), (0, .016)], 16 if d1 else 8, '$faro')
    if d2: P.tube([q+V((-.065, 0, .21)), q+V((-.065, 0, .275)), q+V((.065, 0, .275)), q+V((.065, 0, .21))], .009, 6, 'cofre', bend=.03); P.box((-.09, q.y-.03, 1.535), (.09, a.y+.03, 1.565), 'negro', 0)
    # traviesa, topes, gancho y mangas
    P.box((-.58, Y(.500), .780), (.58, Y(.560), 1.120), 'mate', 0)
    for s in (1, -1):
        x = s*.870; N = 28 if d1 else 14 if d2 else 9; P.lathe((x, Y(.47), ZE), (0, -1, 0), [(.128, -.03), (.118, .03), (.098, .08), (.094, .18), (.090, .19), (.090, .205)] if d2 else [(.12, -.03), (.09, .20)], N, 'negro'); P.cyl((x, Y(.29), ZE), (x, Y(.03), ZE), .062, N//2, 'biela'); P.lathe((x, Y(.055), ZE), (0, -1, 0), [(.05, -.05), (.12, -.012), (.215, 0), (.230, .010), (.230, .026), (.215, .036), (.12, .050), (0, .055)] if d2 else [(.23, 0), (.23, .03), (0, .055)], N, 'pulido')
    p.husillo(P, Y(.500), ZE-.02) if d2 else P.box((-.05, Y(.20), .70), (.05, Y(.50), 1.10), 'hierro', 0)
    if d2:
        P.tube([(-.20, Y(.52), .84), (-.20, Y(.40), .86), (-.20, Y(.30), .74), (-.17, Y(.27), .52), (-.05, Y(.27), .43), (.06, Y(.28), .47)], .030, n, 'goma', bend=.09); P.cyl((-.20, Y(.52), .84), (-.20, Y(.36), .87), .038, n, 'hierro')
        P.tube([(.24, Y(.52), .90), (.24, Y(.40), .92), (.25, Y(.31), .80), (.27, Y(.29), .52), (.22, Y(.29), .40), (.12, Y(.30), .44)], .022, n, 'goma', bend=.09); P.lathe((.24, Y(.42), .915), (0, 0, 1), [(.03, -.03), (.03, .03), (.014, .04), (.014, .10), (0, .10)], n, 'laton'); P.viga((.24, Y(.42), 1.00), (.24, Y(.38), 1.12), .018, .010, (0, -1, 0), 'hierro', 0)
        for x, col in ((-.33, 'naranja'), (-.41, 'amarillo')): P.cyl((x, Y(.52), .90), (x, Y(.38), .90), .026, n, 'hierro'); P.box((x-.018, Y(.42), .915), (x+.018, Y(.36), 1.03), col, bv); P.tube([(x, Y(.39), .89), (x-.02, Y(.31), .78), (x-.02, Y(.32), .58), (x+.03, Y(.36), .55), (x+.05, Y(.42), .66)], .017, n, 'goma', bend=.06)
def bajos(o):
    """bastidor, cilindros, soportes de la distribucion, cenicero, frenos, tubos y estribos"""
    P, d1, d2, lv, Y = o.P, o.d1, o.d2, o.lv, o.Y; bv = .008 if d1 else 0; n = 8 if d1 else 5; z = lambda d: float(c.canto(d))
    # fondo oscuro de la envolvente: ceja horizontal, hueco de las ruedas y largueros
    for s in (1, -1):
        D = [3.3, 4.2, 5.2, 6.4, 7.6, 8.8, 10.0, 10.9] if d2 else [3.3, 6.0, 10.9]; P.loft([[V((s*x, Y(d), zz)) for x, zz in ((1.285, z(d)-.020), (.952, z(d)-.020), (.952, 2.085), (.62, 2.085), (.62, 1.0))] for d in D], 'mate', False, False, s > 0); P.loft([[V((s*x, Y(d), zz)) for x, zz in ((float(c.vuelo(d))-.03, min(z(d)-.045, 1.86)), (.56, min(z(d)-.045, 1.86)), (.56, .62), (.60, .62), (.60, min(z(d)-.085, 1.82)), (float(c.vuelo(d))-.03, min(z(d)-.085, 1.82)))] for d in ((.62, .8, 1.2, 1.8, 2.6, 3.31) if d2 else (.62, 1.2, 3.31))], 'mate')
        P.box((s*.56, Y(.64), .80), (s*1.10, Y(.66), 1.48), 'mate', 0); P.loft([[(s*x, Y(d), zz) for x, zz in ((.57, a), (.602, a), (.602, e), (.57, e))] for d, a, e in ((.60, .66, 1.2), (3.2, .60, 1.4), (4.0, .58, 1.4), (10.6, .58, 1.4), (11.2, .80, 1.35), (13.6, .92, 1.25))], 'bastidor')
        # cilindro de fuera, con su tapa pulida, y su caja de valvulas
        x = 1.070; N = 32 if d1 else 14 if d2 else 8; P.lathe((s*.93, Y(1.90), 1.10), (0, 1, 0), [(0, 0), (.20, .004), (.30, .022), (.335, .055), (.340, .09), (.340, 1.20)], N, 'cofre'); d2 and P.lathe((s*.93, Y(1.895), 1.10), (0, 1, 0), [(0, 0), (.20, .004), (.30, .022), (.335, .055)], N, 'biela')
        P.cyl((s*1.02, Y(2.0), 1.56), (s*1.02, Y(3.16), 1.56), .150, N//2, 'cofre'); P.box((s*.60, Y(2.05), .80), (s*1.20, Y(3.02), 1.70), 'mate', 0)
        if d2:
            P.lathe((s*1.10, Y(1.892), 1.02), (0, -1, 0), [(.05, -.01), (.05, .02), (.03, .025), (.03, .055), (.018, .06), (.018, .09), (0, .092)], 10 if d1 else 5, 'laton')
            # guia delantera del vastago de valvula
            P.box((s*.98, Y(1.62), 1.565), (s*1.16, Y(1.98), 1.62), 'cofre', bv); P.box((s*.98, Y(1.62), 1.49), (s*1.16, Y(1.98), 1.525), 'cofre', bv); P.cyl((s*1.07, Y(1.42), 1.545), (s*1.07, Y(2.05), 1.545), .022, 8, 'biela'); P.box((s*1.03, Y(1.36), 1.50), (s*1.11, Y(1.46), 1.59), 'hierro', bv); P.lathe((s*1.07, Y(1.80), 1.62), (0, 0, 1), [(.022, 0), (.022, .04), (.012, .045), (.012, .08), (0, .082)], 8 if d1 else 5, 'laton'); [P.cyl((s*1.07, Y(d), 1.42), (s*1.07, Y(d), 1.60), .016, 6, 'hierro') for d in (1.68, 1.92)] if d1 else None
            P.box((s*.60, Y(1.30), 1.62), (s*1.05, Y(1.46), 1.69), 'mate', 0)
            # guias de la cruceta y del vastago, y su soporte
            P.box((s*.995, Y(3.14), 1.300), (s*1.095, Y(4.64), 1.342), 'biela', bv); [P.box((s*a, Y(3.14), 1.190), (s*(a+.030), Y(4.64), 1.226), 'biela', bv) for a in (.995, 1.065)]; P.box((s*.985, Y(4.60), 1.180), (s*1.100, Y(4.66), 1.352), 'hierro', bv); P.box((s*.985, Y(3.08), 1.175), (s*1.100, Y(3.16), 1.360), 'hierro', bv)
            P.lathe((s*1.070, Y(3.06), ZEJE), (0, 1, 0), [(.26, -.02), (.26, .02), (.13, .035), (.12, .09), (.07, .10), (.06, .16), (0, .16)], N//2+2, 'hierro'); P.lathe((s*1.12, Y(3.14), 1.56), (0, 1, 0), [(.10, -.02), (.10, .03), (.045, .04), (.045, .10), (0, .10)], 12 if d1 else 6, 'hierro')
            P.box((s*1.06, Y(3.42), 1.590), (s*1.17, Y(3.92), 1.625), 'cofre', bv); P.box((s*1.06, Y(3.42), 1.480), (s*1.17, Y(3.92), 1.525), 'cofre', bv); [P.box((s*1.05, Y(d-.03), 1.46), (s*1.18, Y(d+.03), 1.64), 'cofre', bv) for d in (3.44, 3.90)]
            P.prism([(Y(a_), z_) for a_, z_ in ((4.215, 1.31), (4.305, 1.31), (4.305, 1.985), (4.215, 1.985))], 'x', *b.par(s*1.20, s*1.27), 'cofre', bv); P.box((s*.62, Y(4.20), 1.35), (s*1.20, Y(4.32), 1.42), 'cofre', 0)
            # soporte de la corredera, con su ventana, y brazo del cambio de marcha
            q = [(5.60, 1.93), (6.36, 1.90), (6.36, 1.70), (6.28, 1.62), (5.84, 1.52), (5.74, 1.52)]; hu = [(5.92, 1.68), (6.06, 1.83), (6.24, 1.80), (6.24, 1.74), (6.18, 1.70), (5.96, 1.62)]
            for x0, x1 in ((1.215, 1.245), (1.085, 1.110)) if d1 else ((1.215, 1.245),):
                k = m.arco([q[-1]]+q[:-1]+[q[-1]], [0]+[.05]*5+[0], 3)[:-1] if d1 else q; w = m.arco([hu[-1]]+hu[:-1]+[hu[-1]], [0]+[.03]*5+[0], 2)[:-1] if d1 else hu
                for e, xx in ((s, x1), (-s, x0)):
                    polys = [[V((Y(a), zz, 0)) for a, zz in k], [V((Y(a), zz, 0)) for a, zz in w[::-1]]]; pts = k+w[::-1]; [m.lamina(P, [(s*xx, Y(pts[i][0]), pts[i][1]) for i in t], 'cofre', (e, 0, 0)) for t in m.tessellate_polygon(polys)]
                P.loft([[V((s*xx, Y(a), zz)) for a, zz in k] for xx in (x0, x1)], 'cofre', caps=False); P.loft([[V((s*xx, Y(a), zz)) for a, zz in w] for xx in (x0, x1)], 'cofre', caps=False, flip=True)
            P.lathe((s*1.245, Y(5.66), 1.63), (s, 0, 0), [(.085, -.03), (.085, .012), (.075, .020), (0, .022)], 18 if d1 else 9, 'biela'); P.viga((s*1.19, Y(6.02), 1.555), (s*1.19, Y(6.50), 1.625), .075, .03, (s, 0, 0), 'biela', bv); P.lathe((s*1.16, Y(6.52), 1.63), (s, 0, 0), [(.062, 0), (.062, .07), (.05, .078), (0, .08)], 14 if d1 else 7, 'biela'); P.lathe((s*1.17, Y(6.02), 1.555), (s, 0, 0), [(.045, 0), (.045, .05), (0, .055)], 10 if d1 else 6, 'biela'); P.viga((s*1.15, Y(6.52), 1.63), (s*1.15, Y(6.44), 1.90), .055, .03, (s, 0, 0), 'cofre', bv)
            P.box((s*1.05, Y(6.40), 1.86), (s*1.26, Y(6.60), 1.93), 'mate', 0); P.box((s*.62, Y(5.80), 1.86), (s*1.24, Y(5.90), 1.92), 'mate', 0)
            # purgas de cobre de los cilindros, que acaban delante de la rueda del bogie
            for k, (d, dz) in enumerate(((2.10, .30), (2.62, .255), (3.02, .21))): x = 1.045; P.tube([(s*x, Y(d), .72), (s*x, Y(d), dz+.12), (s*x, Y(d-.10), dz), (s*x, Y(1.06+.0*k), dz)] if k != 1 else [(s*x, Y(2.62), .70), (s*x, Y(2.60), .56), (s*x, Y(2.22), dz), (s*x, Y(1.06), dz)], .0135, n, 'cobre', bend=.09); P.cyl((s*x, Y(d), .70), (s*x, Y(d), .79), .024, 8, 'laton')
            P.box((s*1.03, Y(1.36), .195), (s*1.062, Y(1.40), .325), 'biela', 0) if d1 else None
            # areneros: tubos delante de las motrices; zapatas y sus colgantes
            for d in EJES[2:5]:
                if d1: P.tube([(s*.86, Y(d-.40), 1.0), (s*.86, Y(d-1.02), .62), (s*.84, Y(d-.93), .26), (s*.84, Y(d-.52), .09)], .016, 6, 'bastidor', bend=.12)
                P.prism([(Y(d+(RM+k)*cos(t)), RM+(RM+k)*sin(t)) for k, tt in ((.012, np.linspace(-.42, -.06, 5)), (.075, np.linspace(-.06, -.42, 5))) for t in tt], 'x', *b.par(s*.775, s*.875), 'hierro', 0); P.viga((s*.83, Y(d+1.10), .72), (s*.83, Y(d+.98), 1.24), .06, .03, (s, 0, 0), 'cofre', 0); P.lathe((s*.80, Y(d+1.07), .80), (s, 0, 0), [(.035, 0), (.035, .11), (0, .115)], 8, 'cofre')
            [P.box((-.80, Y(d+1.02), .44), (.80, Y(d+1.07), .52), 'cofre', 0) for d in EJES[2:5]] if s > 0 else None
        # cenicero y hogar entre la ultima motriz y el eje trasero, y sus soportes
        P.box((s*.55, Y(10.62), .56), (s*1.00, Y(11.75), 1.56), 'mate', .02 if d1 else 0); P.box((s*.98, Y(10.70), 1.20), (s*1.24, Y(11.70), 1.40), 'cofre', bv)
        if d2:
            P.box((s*1.10, Y(10.85), 1.04), (s*1.26, Y(11.35), 1.20), 'cofre', bv); P.tube([(s*1.18, Y(10.6), 1.42), (s*1.18, Y(11.9), 1.34), (s*1.18, Y(12.9), 1.20)], .028, n, 'cofre')
            # inyector y tuberias bajo la cabina
            P.lathe((s*1.17, Y(12.90), .92), (0, 1, 0), [(.03, 0), (.055, .03), (.055, .10), (.036, .13), (.036, .26), (.06, .29), (.06, .36), (.03, .40)], 12 if d1 else 6, 'hierro'); P.tube([(s*1.17, Y(12.92), .92), (s*1.17, Y(12.80), 1.0), (s*1.17, Y(12.80), 1.30)], .026, n, 'cobre', bend=.06); P.tube([(s*1.17, Y(13.28), .92), (s*1.17, Y(13.62), .86), (s*1.10, Y(13.86), .84)], .030, n, 'hierro', bend=.06); P.lathe((s*1.17, Y(13.08), .97), (0, 0, 1), [(.028, 0), (.028, .08), (.045, .085), (.045, .10), (0, .10)], 8, 'laton')
            # estribos de la cabina
            for zz, x0 in ((.42, 1.02), (.76, 1.02), (1.08, 1.02)): P.box((s*x0, Y(13.36), zz), (s*1.30, Y(13.74), zz+.022), 'tira', bv); P.box((s*x0, Y(13.36), zz), (s*(x0+.02), Y(13.74), zz+.14), 'cofre', 0)
            [P.box((s*1.02, Y(d-.012), .40), (s*1.06, Y(d+.012), 1.26), 'cofre', 0) for d in (13.38, 13.72)]
        else: P.box((s*.95, Y(12.8), .45), (s*1.28, Y(13.74), 1.2), 'cofre', 0)
    P.box((-1.22, Y(13.70), .92), (1.22, Y(13.80), 1.24), 'bastidor', bv); P.box((-.09, Y(13.80), ZE-.07), (.09, Y(BAR), ZE+.07), 'hierro', bv)
    if d2: P.box((-.57, Y(.62), .62), (.57, Y(.70), 1.0), 'mate', 0); [P.box((-.57, Y(d-.05), .62), (.57, Y(d+.05), 1.10), 'mate', 0) for d in (4.0, 6.2, 8.4, 10.5)]; [P.prism([(Y(a_), z_) for a_, z_ in ((.70, .72), (.80, .72), (.86, .30), (.92, .07), (.86, .07), (.78, .30))], 'x', *b.par(s*.74, s*.80), 'bastidor', 0) for s in (1, -1)]
    # caldera entre los largueros: tapa la vista de lado a lado
    P.box((-.56, Y(3.2), 1.30), (.56, Y(10.6), 1.95), 'mate', 0); P.loft([[(x, Y(d), zz) for x, zz in ((-1.26, z(d)-.04), (-1.26, z(d)-.30), (-.56, z(d)-.36), (-.56, 1.0), (.56, 1.0), (.56, z(d)-.36), (1.26, z(d)-.30), (1.26, z(d)-.04))] for d in (11.7, 12.2, 12.7, 13.2, 13.7)], 'mate')
def dibuja(o):
    envolvente(o); cabina(o); chimenea(o); silbato(o); barras(o); frente(o); bajos(o); o.d2 and velocimetro(o)
    for s in (1, -1): canto(o, s); faldones(o, s)
# ================= RODAJE Y BIELAS =================
def bogie_1(P):
    """bogie delantero: placas por dentro de las ruedas. Origen a la altura de la cuna (z real), y en el centro"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .010 if d1 else 0; e = (EJES[1]-EJES[0])/2
    for s in (1, -1):
        q = [(-1.30, .66), (-1.36, .56), (-1.24, .36), (-e-.18, .30), (-e-.10, .22), (-e+.10, .22), (-e+.18, .32), (e-.18, .32), (e-.10, .22), (e+.10, .22), (e+.18, .30), (1.22, .38), (1.30, .54), (1.24, .66)]; P.prism(q if d2 else [(-1.3, .66), (-1.3, .3), (1.25, .3), (1.25, .66)], 'x', *b.par(s*.62, s*.66), 'bastidor', bv)
        if d2:
            [P.box((s*.60, y-.12, .38), (s*.70, y+.12, .60), 'cofre', bv) for y in (-e, e)]; b.ballesta(P, s, 0, .60, 1.55, 6, .016, .69, .08, .10, 'bastidor') if d1 else None; P.box((s*.62, -.35, .20), (s*.72, .35, .30), 'cofre', bv); [P.bolt((s*.66, y, zz), (s, 0, 0), .014, 'bastidor') for y in np.linspace(-.6, .6, 7) for zz in (.40, .60)] if d1 else None
    P.box((-.62, -.24, .50), (.62, .24, .68), 'mate', bv); d2 and [P.box((-.62, y-.04, .40), (.62, y+.04, .60), 'mate', 0) for y in (-1.22, 1.16)]
def bogie_2(P):
    """eje trasero de Cartazzi, con las cajas y las ballestas por fuera. Origen en el eje"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .010 if d1 else 0; zc = RC
    for s in (1, -1):
        q = [(-.82, .98), (-.82, .80), (-.30, .72), (-.24, .34), (-.16, .30), (-.16, .60), (.16, .60), (.16, .30), (.24, .34), (.30, .72), (.95, .84), (.95, 1.02)]; P.prism(q if d2 else [(-.82, .98), (-.3, .62), (.3, .62), (.95, 1.02)], 'x', *b.par(s*1.02, s*1.055), 'bastidor', bv)
        P.box((s*1.00, -.15, zc-.17), (s*1.16, .15, zc+.16), 'cofre', .02 if d1 else 0)
        if d2: P.lathe((s*1.16, 0, zc-.01), (s, 0, 0), [(.12, 0), (.115, .02), (.05, .026), (0, .028)], 16 if d1 else 8, 'cofre'); b.ballesta(P, s, 0, zc+.20, 1.10, 7, .016, 1.12, .09, .09, 'bastidor'); [P.cyl((s*1.12, y, .74), (s*1.12, y, 1.02), .020, 8, 'hierro') for y in (-.54, .54)]; P.box((s*1.03, -.26, .24), (s*1.07, .26, .29), 'bastidor', bv)
    P.box((-1.02, -.80, .80), (1.02, -.70, .96), 'mate', 0); P.box((-1.02, .80, .84), (1.02, .92, 1.0), 'mate', 0)
XA, XM, XE, XL = (.968, 1.022), (1.040, 1.100), (1.172, 1.206), (1.130, 1.166)          # planos de trabajo: acoplamiento, biela motriz, excentrica y corredera
def acople(P, s):
    e0, e1, e2 = (d-EJES[3] for d in EJES[2:5])
    for d, r in ((e0, .098), (0, .115), (e2, .098)): v.ojo(P, s, d, 0, r, *XA); P.lv == 0 and P.box((s*(XA[0]+.006), d-.045, r-.012), (s*(XA[1]-.006), d+.045, r+.050), 'biela', .006)
    v.canal(P, s, e0+.07, -.07, .058, .064, XA[0]+.006, XA[1]-.010); v.canal(P, s, e2-.07, .07, .058, .064, XA[0]+.006, XA[1]-.010)
    if P.lv < 2: P.lathe((s*XA[1], e2, 0), (s, 0, 0), [(.060, 0), (.060, .03), (.05, .036), (0, .038)], 14, 'pulido')
def motriz(P, s):
    v.canal(P, s, .06, MEC.bie-.06, .058, .076, XM[0], XM[1]-.004); v.ojo(P, s, 0, 0, .080, XM[0]-.004, XM[1], 'biela'); v.ojo(P, s, MEC.bie, 0, .135, XM[0]-.004, XM[1]+.012, 'biela')
    if P.lv < 2: P.box((s*(XM[0]-.002), MEC.bie-.19, -.105), (s*(XM[1]+.004), MEC.bie+.13, .105), 'biela', .02 if P.lv == 0 else 0)
def cruceta(P, s):
    """cruceta, patin, vastago del piston y el brazo que mueve la palanca"""
    bv = .010 if P.lv == 0 else 0; x = 1.070; P.cyl((s*x, -1.27, 0), (s*x, -.08, 0), .042, 12 if P.lv == 0 else 7, 'pulido'); P.lathe((s*x, -.24, 0), (0, 1, 0), [(.045, 0), (.072, .03), (.080, .12), (.080, .18)], 12 if P.lv == 0 else 7, 'biela')
    for a, e in ((1.000, 1.034), (1.106, 1.130)): P.prism([(-.14, -.075), (-.05, -.115), (.05, -.115), (.13, -.07), (.13, .06), (.20, .118), (-.22, .118), (-.14, .06)], 'x', *b.par(s*a, s*e), 'biela', .006 if P.lv == 0 else 0)
    P.box((s*.998, -.25, .160), (s*1.092, .25, .226), 'biela', bv); P.box((s*1.026, -.22, .112), (s*1.064, .22, .165), 'biela', 0)
    if P.lv < 2: P.lathe((s*1.130, 0, 0), (s, 0, 0), [(.060, 0), (.060, .016), (.045, .020), (.018, .022), (0, .022)], 16, 'pulido'); P.viga((s*1.142, .010, -.02), (s*1.142, .05, -.225), .060, .022, (s, 0, 0), 'biela', .005 if P.lv == 0 else 0); P.lathe((s*1.153, .05, -.21), (s, 0, 0), [(.036, -.02), (.036, .036), (0, .04)], 12 if P.lv == 0 else 7, 'biela')
def excentrica(P, s):
    v.canal(P, s, .05, MEC.bex-.07, .030, .036, XE[0], XE[1]-.004); v.ojo(P, s, 0, 0, .050, *XE)
    P.cyl((s*XE[0], MEC.bex, 0), (s*XE[1], MEC.bex, 0), .080, 18 if P.lv == 0 else 9, 'biela')
    if P.lv < 2: P.lathe((s*XE[1], MEC.bex, 0), (s, 0, 0), [(.082, -.01), (.084, .012), (.080, .030), (.070, .036), (.064, .030), (.050, .032), (0, .034)], 22 if P.lv == 0 else 10, 'laton')
def corredera(P, s):
    """sector ranurado que oscila en su centro, con la toma de abajo"""
    T = np.linspace(-1, 1, 9 if P.lv == 0 else 5); R = 1.95; arco_ = lambda h_: (R-math.sqrt(R*R-h_*h_))*-1; f = lambda t, k: (arco_(t*.30)+k, t*.30)
    for a in (-.062, .034): P.loft([[V((s*x, f(t, k)[0], f(t, k)[1])) for x, k in ((XL[0], a), (XL[1], a), (XL[1], a+.028), (XL[0], a+.028))] for t in T], 'biela')
    for z0, z1 in ((.29, .34), (-.35, -.28)): P.box((s*XL[0], arco_(.3)-.064, z0), (s*XL[1], arco_(.3)+.064, z1), 'biela', .006 if P.lv == 0 else 0)
    P.viga((s*(XL[0]+XL[1])/2, -.015, -.31), (s*(XL[0]+XL[1])/2, 0, -MEC.bco), .075, .034, (s, 0, 0), 'biela', .008 if P.lv == 0 else 0); P.lathe((s*XL[0], 0, -MEC.bco), (s, 0, 0), [(.046, 0), (.046, XE[1]+.012-XL[0]), (.03, XE[1]+.018-XL[0]), (0, XE[1]+.018-XL[0])], 12 if P.lv == 0 else 7, 'biela'); P.box((s*XL[0], -.030, -MEC.tac-.045), (s*(XL[1]+.004), .034, -MEC.tac+.045), 'pulido', 0)
def radio(P, s): v.canal(P, s, .04, MEC.rad-.02, .036, .036, 1.104, 1.128); v.ojo(P, s, 0, 0, .048, 1.098, 1.134); v.ojo(P, s, MEC.rad, 0, .040, 1.100, 1.132)
def palanca(P, s):
    L_ = MEC.zpa-MEC.zba; P.loft([[V((s*x, y*w, zz)) for x, y in ((1.140, -1), (1.166, -1), (1.166, 1), (1.140, 1))] for zz, w in ((.03, .030), (-.12, .040), (-L_+.05, .026))], 'biela'); [v.ojo(P, s, 0, zz, r, 1.136, 1.172) for zz, r in ((0, .040), (MEC.zva-MEC.zpa, .034), (-L_, .038))]
def bieleta(P, s): P.lv < 2 and P.viga((s*1.186, 0, 0), (s*1.186, MEC.bun, 0), .044, .020, (s, 0, 0), 'biela', .004 if P.lv == 0 else 0); [v.ojo(P, s, y, 0, .034, 1.172, 1.200) for y in (0, MEC.bun)]
def vastago(P, s): P.cyl((s*1.12, -.80, 0), (s*1.12, -.05, 0), .020, 10 if P.lv == 0 else 6, 'pulido'); P.box((s*1.095, -.13, -.032), (s*1.138, .06, .032), 'biela', .006 if P.lv == 0 else 0); P.lathe((s*1.10, 0, 0), (s, 0, 0), [(.022, 0), (.022, .05), (0, .052)], 8 if P.lv == 0 else 5, 'biela')
def velocimetro(o):
    """toma del velocimetro en la ultima motriz izquierda: caja sobre el eje, sujeta al canto, y su cable"""
    P, Y = o.P, o.Y; d = EJES[4]; x = 1.165; P.lathe((x, Y(d), RM), (1, 0, 0), [(.03, -.07), (.03, 0), (.062, .004), (.066, .012), (.066, .052), (.056, .060), (0, .062)], 16 if o.d1 else 8, 'biela'); P.tube([(x+.03, Y(d), RM+.05), (x+.05, Y(d-.12), 1.10), (x+.055, Y(d-.42), 1.22), (x+.05, Y(d-.55), 1.50), (x+.05, Y(d-.56), 1.62)], .011, 6 if o.d1 else 4, 'cofre', bend=.12); P.lathe((x+.02, Y(d-.56), 1.62), (1, 0, 0), [(.052, 0), (.056, .01), (.056, .05), (.045, .056), (0, .058)], 14 if o.d1 else 7, 'biela')
PIEZAS = dict(Acople=acople, Motriz=motriz, Cruceta=cruceta, Excentrica=excentrica, Corredera=corredera, Radio=radio, Palanca=palanca, Bieleta=bieleta, Vastago=vastago)
def mueve(a):
    """(d, z) y giro de cada pieza de un costado con la manivela en a"""
    q = MEC(a); (y, z), _ = q.pop('manivela'); q['Acople'] = ((y, z), 0); return q
def mas(o, T):
    lv, root, Y = o.lv, T.root, o.Y; e = (EJES[0]+EJES[1])/2
    B1 = T.pieza('Bogie_1', bogie_1, Matrix.Translation((0, 0, -RB))); B2 = T.pieza('Bogie_2', bogie_2, Matrix.Translation((0, 0, -RC))); B1.parent = B2.parent = root; B1.location = (0, Y(e), RB); B2.location = (0, Y(EJES[5]), RC)
    e1 = T.pieza('Eje_1', v.libre(RB, 10)); e2 = T.copia('Eje_2', e1); e6 = T.pieza('Eje_6', v.libre(RC, 10, 1.02))
    for k, q, y in ((e1, B1, EJES[0]-e), (e2, B1, EJES[1]-e), (e6, B2, 0)): k.parent = q; k.location = (0, y, 0); T.ejes.append((k, 1, 'Ruedas_libres_avance'))
    K = dict(R=RM, man=MEC.man, n=20, fase=FASE, xm=(XA[1]+.016, XM[1]+.03)); m1 = T.pieza('Eje_3', v.motor(contrapeso=.70, **K)); m2 = T.pieza('Eje_4', v.motor(contrapeso=.50, exc=MEC.exc, xe=(1.140, XE[1]+.01), **K)); m3 = T.pieza('Eje_5', v.motor(contrapeso=.70, **K)); clips = []
    for k, d in zip((m1, m2, m3), EJES[2:5]): k.parent = root; k.location = (0, Y(d), RM); k.rotation_euler = (REPOSO, 0, 0); clips.append((k, [(f, (0, Y(d), RM), REPOSO+a) for f, a in v.VUELTA]))
    for s, l, fase in ((1, 'izq', FASE), (-1, 'der', 0)):
        Q = [mueve(REPOSO+fase+a) for _, a in v.VUELTA]
        for n in PIEZAS if lv < 2 else ('Acople', 'Motriz', 'Cruceta'): k = T.pieza(f'{n}_{l}', lambda P: PIEZAS[n](P, s)); k.parent = root; fr = [(t, (0, Y(q[n][0][0]), q[n][0][1]), q[n][1]) for (t, _), q in zip(v.VUELTA, Q)]; k.location = fr[0][1]; k.rotation_euler = (fr[0][2], 0, 0); clips.append((k, fr))
    if lv == 0: [v.pistas(k, 'Ruedas_avance', fr) for k, fr in clips]
U = m.Maquina('LNER_A4_Maquina', 'modelos/locomotoras/lner_a4', AQUI+'/salida', H, BAR, XC, 3.976, [], dibuja, mas=mas, ze=ZE, E1=OM, E2=BAR-OM, animas={'Ruedas_avance', 'Ruedas_libres_avance'}, detras=[('LNER_A4_Tender', OT-OM)])
if __name__ == '__main__':
    import conjunto; conjunto.principal(sys.modules[__name__], sys.argv[1:])
