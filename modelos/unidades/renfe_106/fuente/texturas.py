"""Atlas 4096 del Avlo serie 106, comun a la motriz y a los remolques (color, normales y rugosidad/metal).
El morro se pinta sobre su propia superficie desplegada (u, v) y el costado de la motriz en (d, desarrollo), con los arcos dibujados; en los remolques los arcos son caras de la malla y la textura solo lleva la chapa morada. Los rotulos van aparte."""
import os, math, importlib.util, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
sp_ = importlib.util.spec_from_file_location('t252', os.path.join(AQUI, '../../../locomotoras/renfe_252/fuente/texturas.py')); t252 = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(t252)     # el logotipo dibujado para la 252
import morro, librea
from morro import LU, LV, DF, CAJA, linea
# ---- reparto del atlas
N = 4096; KM = 300; FC = 19.24; _v = np.linspace(0, 1, len(CAJA)); VZ = lambda z: float(np.interp(z, CAJA[:, 1], _v)); V0, V1 = VZ(.90), VZ(3.46)          # costado de la motriz: de z = .90 a z = 3.46
RB = (0, 0, int((FC-DF)*KM)+8, int((V1-V0)*LV*KM)+4); KN = 320; RN = (0, RB[3]+6, int(LU*KN)+8, int(LV*KN)+8)
KC = 275; ZC0, ZC1 = .58, 3.06; RC = (RN[2]+6, RB[3]+6, int(6.62*KC), int((ZC1-ZC0)*KC)); Y3 = RN[1]+RN[3]+6          # medio remolque
KT = 110; RM = (0, Y3, int((FC-DF)*KT)+8, 170); KR = 190; RR_ = (0, Y3+176, int(6.62*KR), 300)          # techos: motriz desde DF y remolque desde su centro; desarrollo desde el eje
RS = (RR_[2]+8, Y3+176, 7*24, RC[3])                 # tiras de color de los arcos, con la suciedad del costado
PX, PY, PC, PN = RC[0], RC[1]+RC[3]+6, 64, 17; ROT = (PX, PY+4*PC+6)
PAL = {  # nombre: (hex, rugosidad, metal)
 'morado':('#841679',.27,0),'oscuro':('#671350',.28,0),'naranja':('#ff6317',.30,0),'nieve':('#ecebea',.30,0),'turquesa':('#4fe0cd',.30,0),'lila':('#a93fa9',.30,0),'mascara':('#1d1e21',.24,0),'carena':('#7b8186',.38,.05),'faldon':('#35373a',.55,0),'techo':('#dedcd4',.5,0),
 'blanco':('#e4e3de',.28,0),'gris':('#6d7276',.4,.1),'reja':('#74186a',.40,.05),'visor':('#25272a',.45,0),'chapa':('#6f7478',.55,.2),'bastidor':('#5c5f60',.7,.2),'negro':('#101112',.75,0),'acero':('#85888a',.38,.9),'pulido':('#c3c5c6',.2,1),'rueda':('#38302b',.72,.25),
 'muelle':('#4a4742',.6,.3),'goma':('#1c1d1f',.8,0),'alu':('#a9adaf',.36,.6),'oxido':('#4d3024',.8,.1),'aislador':('#6d7174',.4,0),'carbon':('#1c1c1d',.5,.2),'hierro':('#5d5a55',.6,.4),'cofre':('#474b4d',.7,.1),'interior':('#d5d0c6',.65,0),
 'suelo':('#4b4e58',.85,0),'mesa':('#2c3033',.6,0),'asiento':('#8d8780',.8,0),'asiento1':('#4a4650',.85,0),'cabecero':('#d8461c',.7,0),'barra':('#9a9da0',.3,.8),'madera':('#a3754a',.5,0),'optica':('#cdd2d4',.12,.9),'optroja':('#7a1216',.15,.1),
 'piloto':('#d8261c',.3,0),'cable':('#0f1011',.6,0),'polvo':('#4a4239',.85,.1),'vidrio':('#14191c',.08,0),'disco':('#6d6a66',.35,.8),'amarillo':('#e2b13a',.5,0),'rojo':('#5a6066',.5,.3),'azul':('#3a3d3f',.6,0),'forro':('#a9a59c',.7,0),
 'ocre':('#dfa22e',.34,0),'amort':('#596064',.4,.2),'balon':('#8a9196',.35,.1),'verde':('#1f7a4a',.4,0),'lama':('#5d1555',.5,.1),'letra':('#ecebea',.34,0),'aro':('#c4c7c9',.25,.8)}          # 'rojo' es el color de los brazos en el pantografo de la 269
names = list(PAL); FRANJA = ('naranja', 'nieve', 'turquesa', 'lila', 'morado', 'faldon', 'oscuro')
def sw(n): i = names.index(n); return ((PX+(i % PN)*PC+PC/2)/N, 1-(PY+(i//PN)*PC+PC/2)/N)
def uv_morro(u, v): return ((RN[0]+2+np.clip(u*KN, 0, RN[2]-5))/N, 1-(RN[1]+2+np.clip((1-v)*LV*KN, 0, RN[3]-5))/N)
def uv_caja(d, z): return ((RB[0]+2+np.clip((d-DF)*KM, 0, RB[2]-5))/N, 1-(RB[1]+1+np.clip((V1-VZ(z))*LV*KM, 0, RB[3]-3))/N)
def uv_coche(a, z): return ((RC[0]+2+np.clip(abs(a)*KC, 0, RC[2]-5))/N, 1-(RC[1]+np.clip((ZC1-z)*KC, 1, RC[3]-2))/N)
def uv_franja(n, a, z): return ((RS[0]+FRANJA.index(n)*24+6+(a*3.7 % 1)*12)/N, 1-(RS[1]+np.clip((ZC1-z)*KC, 1, RS[3]-2))/N)
def uv_techo(a, s, motriz=False): R, k = (RM, KT) if motriz else (RR_, KR); a = a-DF if motriz else abs(a); return ((R[0]+2+np.clip(a*k, 0, R[2]-5))/N, 1-(R[1]+2+np.clip(s*k, 0, R[3]-5))/N)
def uv_rect(R, a, b): return ((R[0]+2+a*(R[2]-4))/N, 1-(R[1]+2+(1-b)*(R[3]-4))/N)

# ---- rotulos: clave -> (ancho, alto, px por metro). Los de FONDO copian detras la pintura de su sitio en la motriz (d, z), uno por costado
FUENTE = '/usr/share/fonts/truetype/liberation/Liberation'; LET = {'b': FUENTE+'Sans-Bold.ttf', 'r': FUENTE+'Sans-Regular.ttf', 'n': FUENTE+'SansNarrow-Bold.ttf', 't': FUENTE+'Serif-BoldItalic.ttf'}; LET['n'] = LET['n'] if os.path.exists(LET['n']) else LET['b']
FONDO = {'uic': (10.72, 1.075), 'r250': (8.55, 1.03), 'freno': (7.72, 1.05), 'lado': (6.95, 1.06), 'avlo': (10.98, 2.335), 'cero': (18.55, 2.38), 'g1': (12.85, 1.13)}          # en el costado de la motriz
MORRO = {'num': (3.08, 1.555), 'giro': (2.79, 1.19), 'camara': (2.26, 1.14), 'talgo': (5.72, 1.08), 'talga': (4.62, 1.08)}          # y sobre la chapa curva del morro
LARGO = {'E': 15.82}; PUERTA = {'TA': 1.62, 'TB': 1.62, 'TC': 1.62, 'A': 13.14-1.62, 'C': 13.14-1.62}
def placas(t):
    """rotulos de un remolque: clave -> (medida desde el extremo 1, altura)"""
    L = LARGO.get(t, 13.14); c = PUERTA.get(t); e = 1 if c and c < L/2 else -1; D = lambda a: c-e*a; F = lambda a: L-a if e > 0 or not c else a; R = {'aviso': (F(.40), 2.42), 'uicr': (F(1.55), .775)}
    return R | ({'wifi': (D(1.0), 2.42), 'cero2': (D(.98), 1.90), 'v16': (D(1.24), .97)} if c else {})
ROTULOS = {'avlo': (2.62, 1.36, 340), 'cero': (.72, .72, 420), 'cero2': (.44, .44, 560), 'wifi': (.34, .28, 560), 'uic': (1.16, .10, 480), 'r250': (.86, .20, 420), 'freno': (.62, .13, 480), 'lado': (.36, .14, 420), 'g1': (1.95, .19, 420), 'talgo': (.24, .20, 480), 'talga': (.24, .20, 480), 'num': (.21, .21, 560), 'morro': (.42, .13, 640), 'uicr': (1.40, .13, 420), 'aviso': (.13, .12, 480), 'panel': (.50, .34, 560), 'pega': (.085, .50, 480), 'cerr': (.19, .10, 480), 'gato': (.10, .10, 480), 'v16': (.12, .07, 480), 'camara': (.12, .10, 480), 'giro': (.12, .14, 480)}
for k in [*FONDO, *MORRO]: q = ROTULOS.pop(k); ROTULOS.update({k+'_i': q, k+'_d': q})          # uno por costado, con la pintura de su sitio detras
for t in ('E', *PUERTA):
    for k in placas(t): ROTULOS.update({f'{k}_{t}_{a}': ROTULOS[k] for a in 'id'})
for k in ('wifi', 'cero2', 'v16', 'aviso', 'uicr'): del ROTULOS[k]
def _colocar():
    R = {}; Q = [(*ROT, N-ROT[0]-4, Y3-4), (RS[0]+RS[2]+8, Y3+176, N-RS[0]-RS[2]-12, N-4)]; i = 0; x, y, fila = Q[0][0], Q[0][1], 0
    for k, (w, h, q) in sorted(ROTULOS.items(), key=lambda e: -e[1][1]*e[1][2]):
        w, h = int(w*q), int(h*q)
        while True:
            if x+w > Q[i][0]+Q[i][2]: x = Q[i][0]; y += fila+6; fila = 0
            if y+h <= Q[i][3]: break
            i += 1; x, y, fila = Q[i][0], Q[i][1], 0
        R[k] = (x, y, w, h); x += w+6; fila = max(fila, h)
    return R
RECT = _colocar(); ancho = lambda k: ROTULOS[k][0]; alto = lambda k: ROTULOS[k][1]
assert RB[2] <= N and RC[0]+RC[2] <= N and RS[1]+RS[3] < N and RR_[1]+RR_[3] < N and len(PAL) <= 4*PN and PX+PN*PC <= N

# ================= PINTURA =================
rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32); C_ = {k: rgb(v[0]) for k, v in PAL.items()}
mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]
QA = 120                                             # px por unidad en la plantilla del logotipo
def _renfe():
    """plantilla del logotipo de la 252, con 4,2 unidades de ancho"""
    im = Image.new('RGB', (int(4.4*QA), int(3*QA)), (0, 0, 0)); t252.pon_renfe(im, .1*QA, 2*QA, QA, QA, (255, 255, 255)); return np.asarray(im, np.float32)[..., 0]/255
RENFE = _renfe(); _y = np.nonzero(RENFE.max(1) > .5)[0]; RB0, RB1 = 2-(_y[-1]+1)/QA, 2-_y[0]/QA          # bajo y alto del dibujo respecto a la linea base
muestra = lambda M, a, b: cv2.remap(M, np.float32(a), np.float32(b), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
def pinta_renfe(c, a, b, w, h, col):
    """a, b: metros a lo largo y a lo alto desde la esquina inferior izquierda; w, h: tamano"""
    return mix(c, C_[col], muestra(RENFE, (a/w*4.2+.1)*QA-.5, (2-RB0-b/h*(RB1-RB0))*QA-.5))
def _avlo():
    """letras 'avlo' medidas sobre el costado, en metros; capas: letras y sonrisa"""
    q = 400; F = lambda M, p, v=255: cv2.fillPoly(M, [np.int32(np.c_[(np.array(p)[:, 0])*q*16, (1.0-np.array(p)[:, 1])*q*16])], v, cv2.LINE_AA, 4); E = lambda x, z, rx, rz, a0=0, a1=360: [(x+rx*math.cos(math.radians(t)), z+rz*math.sin(math.radians(t))) for t in np.linspace(a0, a1, 73)]
    A = np.zeros((int(1.3*q), int(2.6*q)), np.uint8); S = A.copy()
    F(A, E(.349, .337, .325, .322)); F(A, E(.355, .327, .166, .192), 0); F(A, [(.53, .636), (.665, .636), (.665, .17), *E(.735, .17, .070, .055, 180, 270), (.735, .02), *E(.70, .14, .17, .12, 270, 180), (.53, .14)])
    F(A, [(.774, .642), (.958, .642), (1.078, .235), (1.19, .642), (1.373, .642), (1.166, .025), (.984, .025)]); F(A, [(1.488, .84), (1.636, .84), (1.636, .20), *E(1.70, .20, .064, .065, 180, 270), (1.735, .135), (1.735, .015), *E(1.665, .19, .177, .175, 270, 180), (1.488, .19)])
    F(A, E(2.165, .337, .327, .323)); F(A, E(2.165, .337, .181, .187), 0); F(S, E(2.185, .19, .385, .387, 220, 322)+E(2.17, .235, .41, .385, 316, 221)); return A.astype(np.float32)/255, S.astype(np.float32)/255, q
AVLO = _avlo()
def pinta_avlo(c, a, b, k=1.):
    """a, b: metros desde la esquina de las letras, a escala k"""
    q = AVLO[2]; X, Y_ = a/k*q-.5, (1.0-b/k)*q-.5; c = mix(c, C_['turquesa'], muestra(AVLO[0], X, Y_)); c = mix(c, C_['nieve'], muestra(AVLO[1], X, Y_)); return pinta_renfe(c, a-.04*k, b-.765*k, .88*k, .315*k, 'nieve')
def texto(t, f):
    ft = ImageFont.truetype(LET[f], 200); x0, y0, x1, y1 = ft.getbbox(t); im = Image.new('L', (x1-x0, y1-y0), 0); ImageDraw.Draw(im).text((-x0, -y0), t, font=ft, fill=255); return np.asarray(im, np.float32)/255
def pinta_texto(c, a, b, t, f, h, col):
    """a, b: metros desde el centro del texto"""
    M = texto(t, f); e = M.shape[0]/h; M = cv2.GaussianBlur(M, (0, 0), max(.1, e/480*.4)); return mix(c, C_[col], muestra(M, a*e+M.shape[1]/2-.5, (h/2-b)*e-.5))
QL = 240
def mapa_librea():
    """cobertura de cada color de la motriz en proyeccion lateral (d, z), a QL px por metro"""
    w, h = int(20*QL), int(4*QL); M = {}; a = lambda p, k: [tuple(q[1:]) for q in morro.S(*np.array(p).T)]
    fin = {'naranja': [(5.36, .674), (5.30, .70)], 'naranja_bajo': [(5.58, .545), (5.19, .603), (5.0, .651), (4.86, .70)], 'turquesa': [(5.11, .391), (4.48, .488), (3.98, .594), (3.86, .631), (3.70, .70)], 'turquesa_bajo': [(4.48, .403), (3.92, .502), (3.64, .563), (3.45, .605), (3.20, .70)]}
    if True: fin['naranja'] = [(5.93, .598), (5.62, .628), (5.36, .674), (5.28, .70)]
    for c in ('naranja', 'nieve', 'turquesa'):
        L = []
        for k in (c, c+'_bajo'):
            p = librea.MOTRIZ[k]+(a(fin[k], 0) if k in fin else []); p = np.array(p, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, s[-1], 400); q = np.stack([PchipInterpolator(s, p[:, j])(t) for j in (0, 1)], 1)
            for _ in range(60): q[1:-1] = .5*q[1:-1]+.25*(q[:-2]+q[2:])
            L.append(q)
        q = np.vstack([L[0], L[1][::-1]]); m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.int32(np.c_[(q[:, 0])*QL*16, (4-q[:, 1])*QL*16])], 255, cv2.LINE_AA, 4); M[c] = m.astype(np.float32)/255
    return M

def main():
    rng = np.random.default_rng(4)
    def ruido(h, w, sx, sy, seed):
        q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    SU = rgb('#5a4c48'); col = np.zeros((N, N, 3), np.float32)+C_['morado']; rough = np.full((N, N), .5, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32)
    def pon(R, c, r, h=0., m=0.): s = (slice(R[1], R[1]+c.shape[0]), slice(R[0], R[0]+c.shape[1])); col[s] = c; rough[s] = np.clip(r, .05, 1); hgt[s] = h; metal[s] = m
    def sucio(c, Z, m, st, f): d = np.clip(.010+.008*m+.010*st+.15*np.clip((1.10-Z)/.6, 0, 1)**1.5*(1+.35*m), 0, .5); return mix(c, SU, d)*(1+.006*f)[..., None], d
    poli = lambda sh, p, v=255: cv2.fillPoly(np.zeros(sh, np.uint8), [np.int32(np.array(p)*16)], v, cv2.LINE_AA, 4).astype(np.float32)/255
    raya = lambda L, p, v, g, c=False: cv2.polylines(L, [np.int32(np.array(p)*16)], c, v, g, cv2.LINE_AA, 4); ML = mapa_librea(); lee = lambda k, D, Z: muestra(ML[k], D*QL-.5, (4-Z)*QL-.5)
    # ---- morro desplegado
    w, h = RN[2:]; U, V = np.meshgrid((np.arange(w)-1.5)/KN, 1-(np.arange(h)-1.5)/KN/LV); p = morro.S(U.ravel(), V.ravel()).reshape(h, w, 3).astype(np.float32); X, D, Z = p[..., 0], p[..., 1], p[..., 2]; sh = (h, w); P2 = lambda q: np.c_[np.array(q)[:, 0]*KN+2, (1-np.array(q)[:, 1])*LV*KN+2]; cr = lambda k: PchipInterpolator(*linea(k).T)
    st, m, f = ruido(h, w, 60, 3, 10), ruido(h, w, 60, 45, 20), ruido(h, w, 4, 4, 30); q = np.clip((U-.15)/1.3, 0, 1).astype(np.float32); st, m, f = st*q, m*q, f*q; c = np.broadcast_to(C_['morado'], sh+(3,)).copy(); br = np.full(sh, .27, np.float32); L = np.zeros(sh, np.uint8); H = np.zeros(sh, np.float32); E = 1.02; F0 = -.02
    q = poli(sh, P2([*linea('oscuro'), (2.6, 1.02), (0, 1.02), (0, F0), (5.95, F0)])); c = mix(c, C_['oscuro'], q)
    for k in ('nieve', 'turquesa', 'naranja'): c = mix(c, C_[k], lee(k, D, Z)*(U > 3))
    fr, ma = linea('franja'), linea('mascara'); q = poli(sh, P2([*fr, (7.1, E), (1.7, E)])); c = mix(c, C_['carena'], q); br = br*(1-q)+.36*q; q = poli(sh, P2([*ma, (6.84, E), (1.40, E)])); c = mix(c, C_['mascara'], q); br = br*(1-q)+.24*q; nm = q
    q = np.clip((np.interp(D, (0, .55, .9, 1.3, 2, 3.4, 6), (.745, .74, .78, .815, .835, .83, .83)).astype(np.float32)-Z)*KN*.9+.5, 0, 1)*(V < .5); q = np.where(U < .6, q*(Z < .80), q).astype(np.float32); c = mix(c, C_['faldon'], q); br = br*(1-q)+.5*q
    raya(L, P2(linea('tapa')), 255, 6); raya(L, P2([(0, .9985), (1.15, .9985)]), 210, 3); raya(L, P2([(0, .0015), (1.15, .0015)]), 210, 3); raya(L, P2(linea('junta')), 255, 5); raya(L, P2(linea('negra')), 255, 14); raya(L, P2([(LU-.007, .262), (LU-.007, 1)]), 255, 7)
    for k, g_ in (('cinta', 3), ('panel', 3), ('cajita', 2), ('trampilla', 2), ('altoplaca', 3), ('rejilla', 3), ('labio', 3), ('registro', 2), ('vierteaguas', 4)): raya(L, P2(linea(k)), 235 if g_ > 2 else 190, g_, k in morro.CERRADAS)
    raya(L, P2(linea('puerta')), 255, 5, True)
    for k, q in morro.TOR.items():
        for x, y in P2(q): cv2.circle(L, (int(x*16), int(y*16)), int((.017 if k != 'caja' else .034)*KN*16), 150, 1, cv2.LINE_AA, 4)
    def disco(u, v, r): return np.clip((r-np.hypot(U-u, (V-v)*LV))*KN+.5, 0, 1).astype(np.float32)
    for k, q in morro.TOR.items():
        if k in ('cinta', 'panel', 'caja', 'bajo', 'mascara'):
            for u, v in q: g = disco(u, v, .013 if k != 'caja' else .024); c = mix(c, C_['aro'] if k != 'bajo' else C_['gris'], g*.85); H += 1.5*g
    for k, cc in (('faro', 'visor'),): q = poli(sh, P2(linea(k))); c = mix(c, C_[cc], q)
    q = poli(sh, P2([*linea('luna'), (5.17, E), (3.44, E)])); c = mix(c, C_['vidrio'], q); br = br*(1-q)+.08*q
    q = poli(sh, P2(morro.encoge(linea('faro'), .062))); c = mix(c, C_['aro']*.85, q); c = mix(c, C_['nieve'], np.maximum(disco(1.80, .580, .10), disco(2.03, .605, .066))); c = mix(c, C_['optroja'], disco(1.58, .572, .055))          # para el nivel lejano
    q = poli(sh, P2([*linea('alto'), (2.81, E), (2.31, E)])); c = mix(c, C_['optica']*.75, q)
    for i in range(3):                               # ranuras de la rejilla del capo
        for j in range(4): a, b = 1.50+.165*i, .115+.095*j; b = b if j < 2 else b+.03; q = np.array([(a, 1-b/LV-.0), (a+.13, 1-(b-.012)/LV), (a+.13, 1-(b+.030)/LV), (a, 1-(b+.042)/LV)]); g = poli(sh, P2(q)); c = mix(c, C_['negro'], g); H -= 2*g
    for x, y in ((3.79, .184), (3.70, .212)): cv2.circle(L, (int(x*KN*16), int((1-y)*LV*KN*16)), 40, 200, -1, cv2.LINE_AA, 4)
    c, d = sucio(c, Z, m, st, f); q = np.clip(.03*(f > 2.4)*(D < 1.2)*4, 0, .3).astype(np.float32); c = mix(c, SU*1.2, q); c = mix(c, SU, .05*nm*np.clip(1+m, 0, 2)); v = L.astype(np.float32)/255; c = mix(c, C_['negro'], .80*v); pon(RN, c, br+.008*m+.25*d, H-1.5*v)
    # ---- costado de la motriz
    w, h = RB[2:]; D, V = np.meshgrid(((np.arange(w)-1.5)/KM+DF).astype(np.float32), (V1-(np.arange(h)-.5)/KM/LV).astype(np.float32)); Z = np.interp(V, _v, CAJA[:, 1]).astype(np.float32); sh = (h, w); P2 = lambda q: np.c_[(np.array(q)[:, 0]-DF)*KM+2, (V1-np.interp(np.array(q)[:, 1], CAJA[:, 1], _v))*LV*KM+1]
    st, m, f = ruido(h, w, 3, 90, 11), ruido(h, w, 70, 45, 21), ruido(h, w, 4, 4, 31); c = np.broadcast_to(C_['morado'], sh+(3,)).copy(); L = np.zeros(sh, np.uint8)
    for k in ('nieve', 'turquesa', 'naranja'): c = mix(c, C_[k], lee(k, D, Z))
    t = np.clip((Z-3.385)*KM*1.5+.5, 0, 1).astype(np.float32); c = mix(c, C_['carena'], t); br = .27+.1*t
    raya(L, P2([(DF+.012, .9), (DF+.012, 3.46)]), 255, 7); raya(L, P2([(6.05, 1.225), (19.2, 1.225)]), 110, 1); raya(L, P2([(6.05, 3.02), (19.2, 3.02)]), 70, 1); raya(L, P2([(6, 3.385), (19.24, 3.385)]), 200, 2); raya(L, P2([(DF, .905), (19.24, .905)]), 230, 3)
    for d_ in (6.5, 9.3, 12.8, 16.4, 19.0): raya(L, P2([(d_, 3.0), (d_, 3.385)]), 0, 1)
    for d_ in np.arange(6.4, 19.2, .32): cv2.circle(L, (int(P2([(d_, 3.42)])[0, 0]*16), int(P2([(d_, 3.42)])[0, 1]*16)), 24, 190, -1, cv2.LINE_AA, 4)
    c, d = sucio(c, Z, m, st, f); v = L.astype(np.float32)/255; c = mix(c, C_['negro'], .82*v); pon(RB, c, br+.008*m+.25*d, -1.5*v)
    # ---- costado de los remolques, y las tiras de color con la misma suciedad
    w, h = RC[2:]; Y, Z = np.meshgrid(((np.arange(w)-1.5)/KC).astype(np.float32), (ZC1-(np.arange(h)+.5)/KC).astype(np.float32)); st, m, f = ruido(h, w, 3, 80, 81), ruido(h, w, 60, 40, 82), ruido(h, w, 4, 4, 83); c, d = sucio(np.broadcast_to(C_['morado'], Z.shape+(3,)).copy(), Z, m, st, f); pon(RC, c, .27+.008*m+.25*d)
    for i, k in enumerate(FRANJA): q = np.zeros((h, 24), np.float32); c, d = sucio(np.broadcast_to(C_[k], (h, 24, 3)).copy(), Z[:, :24], q, q, q); pon((RS[0]+24*i, RS[1]), c, PAL[k][1]+.25*d)
    # ---- techos
    for R, k, mo in ((RM, KT, 1), (RR_, KR, 0)):
        w, h = R[2:]; Y, S_ = np.meshgrid((np.arange(w)+.5)/k, (np.arange(h)+.5)/k); m, f, st = ruido(h, w, 60, 25, 51+mo), ruido(h, w, 4, 4, 53+mo), ruido(h, w, 4, 60, 55+mo); H = np.zeros((h, w), np.float32); c = np.broadcast_to(C_['carena' if mo else 'techo'], Y.shape+(3,)).copy(); LL = np.zeros((h, w), np.uint8)
        if mo:
            for v in np.arange(1.1, w/k, 1.9): cv2.line(LL, (int(v*k), 0), (int(v*k), h), 160, 1)
            for s_ in (.52, 1.05): cv2.line(LL, (0, int(s_*k)), (w, int(s_*k)), 130, 1)
        else:
            c = mix(c, C_['carena']*1.25, np.clip((.42-S_)*k, 0, 1).astype(np.float32))
            for s_ in (.42, .98): cv2.line(LL, (0, int(s_*k)), (w, int(s_*k)), 130, 1)
            for v in (.9, 2.75, 4.4): cv2.line(LL, (int(v*k), int(.42*k)), (int(v*k), int(.98*k)), 120, 1)
        v = LL.astype(np.float32)/255; c = mix(c, rgb('#4a463f'), np.clip(.09+.05*m+.02*f+.03*st, 0, .5)*np.clip(1.5-S_, .1, 1)); c = mix(c, C_['negro'], .6*v); pon(R, c, .5+.04*m, H-v+.05*f)
    # ---- paleta
    for i, n in enumerate(names):
        hx, r_, m_ = PAL[n]; q = (slice(PY+(i//PN)*PC, PY+(i//PN+1)*PC), slice(PX+(i % PN)*PC, PX+(i % PN+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_; hgt[q] = 0
        if n in ('blanco', 'faldon', 'mascara', 'carena', 'gris', 'morado', 'techo'): col[q] = mix(col[q], SU, np.full(col[q].shape[:2], .05, np.float32))
    # ---- rotulos, con el fondo del tono que tiene la pintura
    liso = lambda z: (lambda y0: col[y0:y0+30, RC[0]+400:RC[0]+1200].reshape(-1, 3).mean(0))(RC[1]+int((ZC1-z)*KC)-15)
    for k, (w, h, q) in ROTULOS.items():
        gx, gy, gw, gh = RECT[k]; a, b = np.meshgrid((np.arange(gw)+.5)/q, h-(np.arange(gh)+.5)/q); a, b = a.astype(np.float32), b.astype(np.float32); r_ = .28; p = k.split('_'); n = p[0]; s = 1 if p[-1] == 'i' else -1
        if n in FONDO: d0, z0 = FONDO[n]; c = cv2.remap(col[RB[1]:RB[1]+RB[3], RB[0]:RB[0]+RB[2]], np.float32((d0+s*(a-w/2)-DF)*KM+1.5), np.float32((V1-np.interp(z0+b-h/2, CAJA[:, 1], _v))*LV*KM+.5), cv2.INTER_LINEAR)
        elif n in MORRO or n == 'morro':             # se busca punto a punto en el morro desplegado
            x_, y_ = np.linspace(0, w, 9), np.linspace(h, 0, 7); d0, z0 = MORRO.get(n, (0, 0)); g = np.array([[np.ravel(morro.uv_de(d0+s*(i-w/2), z0+j-h/2))[:2] if n != 'morro' else (1.20+j, 1-abs(i-w/2)/LV) for i in x_] for j in y_], np.float32); X_, Y_ = np.float32(a/w*8), np.float32((h-b)/h*6); u_, v_ = (cv2.remap(g[..., i], X_, Y_, cv2.INTER_LINEAR) for i in (0, 1)); c = cv2.remap(col[RN[1]:RN[1]+RN[3], RN[0]:RN[0]+RN[2]], np.float32(u_*KN+1.5), np.float32((1-v_)*LV*KN+1.5), cv2.INTER_LINEAR)
        elif len(p) == 3:                            # remolques: chapa con la suciedad de su altura y los arcos que pasen por ahi
            d0, z0 = placas(p[1])[n]; e_ = cv2.resize(col[RC[1]:RC[1]+RC[3], RC[0]+400:RC[0]+1200].mean(1, keepdims=True), (3, RC[3])); c = cv2.remap(e_, np.ones_like(a), np.float32((ZC1-(z0+b-h/2))*KC-.5), cv2.INTER_LINEAR)
            for k_, *q_ in sorted(librea.ARCOS[p[1], s], key=lambda e: e[0] != 'lila'): B = librea.banda(q_); c = mix(c, C_[k_]*.97, poli((gh, gw), np.c_[((B[:, 0]-d0)*s+w/2)*q-.5, (h/2-(B[:, 1]-z0))*q-.5]))
        else: c = np.broadcast_to(C_['oscuro'], (gh, gw, 3)).astype(np.float32).copy()
        caja = lambda x0, x1, z0, z1: np.minimum(np.clip(np.minimum(a-x0, x1-a)*q+.5, 0, 1), np.clip(np.minimum(b-z0, z1-b)*q+.5, 0, 1)).astype(np.float32); T = lambda c, t, f, h_, co, x=w/2, z=h/2: pinta_texto(c, a-x, b-z, t, f, h_, co); marco = lambda c, x0, x1, z0, z1, e, co: mix(c, C_[co], caja(x0, x1, z0, z1)-caja(x0+e, x1-e, z0+e, z1-e)); aro = lambda x, z, r, e: np.clip((e/2-abs(np.hypot(a-x, b-z)-r))*q+.5, 0, 1).astype(np.float32); disco = lambda x, z, r: np.clip((r-np.hypot(a-x, b-z))*q+.5, 0, 1).astype(np.float32); W = 'letra'
        if n == 'avlo': c = pinta_avlo(c, a-.03, b-.245)
        elif k == 'morro': c = pinta_avlo(c, a-.09, b-.022, .092)
        elif n in ('cero', 'cero2'):                 # circulo con el tren, las hojas y el texto
            e = w/.72; a, b = a/e, b/e; q = q*e; o = aro(.37, .36, .315, .016)*(1-((abs(b-.40) < .13) & (a < .2))); c = mix(c, C_[W], o)
            for z_, t_ in ((.44, 25), (.33, -20)): u_, v_ = a-.075, b-z_; r = math.radians(t_); u2, v2 = u_*math.cos(r)+v_*math.sin(r), -u_*math.sin(r)+v_*math.cos(r); c = mix(c, C_[W], np.clip((1-(abs(u2)/.028)**1.6-(abs(v2)/.055)**1.6)*4, 0, 1).astype(np.float32))
            g = np.maximum(caja(.15, .255, .32, .48), 0); g = g*(1-caja(.17, .235, .395, .45))*(1-disco(.177, .352, .012))*(1-disco(.228, .352, .012)); c = mix(c, C_[W], g)
            for x0, x1 in ((.175, .14), (.23, .265)): c = mix(c, C_[W], np.clip((.009-abs((a-x0)*.08-(x1-x0)*(.32-b))/math.hypot(.08, x1-x0))*q+.5, 0, 1).astype(np.float32)*((b < .325) & (b > .25)))
            c = pinta_texto(c, a-.40, b-.425, 'cero', 'b', .070, W); c = pinta_texto(c, a-.40, b-.315, 'CO', 'r', .105, W); c = pinta_texto(c, a-.53, b-.275, '2', 'r', .055, W)
        elif n == 'wifi':
            for r in (.235, .165, .095): c = mix(c, C_[W], np.clip((.017-abs(np.hypot(a-.17, b-.035)-r))*q+.5, 0, 1).astype(np.float32)*np.clip(((b-.035)-abs(a-.17)*.95)*q+.5, 0, 1).astype(np.float32))
            c = mix(c, C_[W], disco(.17, .045, .032)); c = mix(c, C_['morado'], (np.clip((.016-(a-.162)*.9-abs(b-.045))*q+.5, 0, 1)*(a > .160)).astype(np.float32))
        elif n == 'uic': c = T(c, '9 3 71 0 - 106 102 - 9', 'n', .078, W)
        elif n == 'r250': c = marco(c, .01, .47, .04, .19, .007, 'gris'); c = T(c, 'R 250m', 'n', .075, 'gris', x=.24, z=.115); c = T(c, '500 m', 'n', .055, 'gris', x=.68, z=.05); g = aro(.68, .075, .085, .012)*(b > .10); c = mix(c, C_['gris'], g); [(c := mix(c, C_['gris'], np.maximum(np.clip((.006-abs((a-x_)-(b-.13)))*q, 0, 1), np.clip((.006-abs((a-x_)+(b-.13)))*q, 0, 1))*((abs(a-x_) < .04)))) for x_ in (.60, .76)]
        elif n == 'freno': c = T(c, 'KE-P-E', 'n', .054, W, x=.265); c = mix(c, C_['ocre'], (np.clip((.006-abs(abs(a-.065)+abs(b-.065)*1.3-.052))*q, 0, 1)).astype(np.float32)); c = T(c, 'R', 'n', .035, 'ocre', x=.065); c = mix(c, C_['ocre'], aro(.455, .065, .042, .008)); c = T(c, 'D', 'n', .045, 'ocre', x=.455); c = marco(c, .52, .605, .02, .11, .007, 'ocre'); c = T(c, 'ep', 'n', .055, 'ocre', x=.562)
        elif n == 'lado': c = T(c, '20L' if k.endswith('_i') else '20R', 'n', .065, W, x=.07); c = T(c, 'E', 'n', .085, W, x=.21); c = mix(c, C_[W], np.maximum(aro(.30, .07, .045, .007), np.maximum(caja(.256, .344, .067, .074), np.maximum(caja(.278, .284, .04, .10), caja(.316, .322, .04, .10)))))
        elif n == 'g1':
            c = marco(c, .01, .17, .01, .18, .008, W); c = T(c, 'G1', 'n', .055, W, x=.075, z=.095); c = T(c, 'GI', 'n', .028, W, x=.14, z=.13); c = T(c, 'GI2', 'n', .028, W, x=.14, z=.06); c = marco(c, .22, .66, .03, .16, .007, W); c = T(c, '330Km/h', 'n', .075, W, x=.44, z=.095); c = T(c, '(p)', 'n', .06, W, x=.92, z=.08); c = T(c, '201,8 m', 'n', .045, W, x=1.32, z=.08); c = marco(c, 1.68, 1.88, .035, .125, .007, W); c = T(c, '331t', 'n', .055, W, x=1.78, z=.08)
            for x_, s in ((1.14, 1), (1.50, -1)): c = mix(c, C_[W], np.maximum(caja(min(x_, x_+s*.05), max(x_, x_+s*.05), .077, .083), caja(x_-.003, x_+.003, .06, .10)))
        elif n in ('talgo', 'talga'): c = pinta_texto(c, a-.12, b-.10-(a-.12)*.35, 'Talgo', 't', .085, W); c = mix(c, C_[W], (np.clip((.007-abs(b-.150-(a-.12)*.35))*q, 0, 1)*((a > .02) & (a < .13))).astype(np.float32))
        elif n == 'num': g = disco(.105, .105, .092); c = mix(c, C_[W], g); c = T(c, '02', 'n', .085, 'oscuro')
        elif n == 'uicr': c = T(c, 'RENFV', 'n', .060, W, x=.155); c = marco(c, .32, .52, .012, .118, .006, W); c = T(c, 'E', 'n', .065, W, x=.365); c = mix(c, C_[W], caja(.412, .418, .012, .118)); c = T(c, '9 3 71 1 - 106 102 - 7', 'n', .060, W, x=.96)
        elif n == 'aviso': c = mix(c, C_['negro'], (np.clip(((.115-b)*.60-abs(a-.065))*q+.5, 0, 1)*caja(0, w, .008, .118)).astype(np.float32)); c = mix(c, C_['amarillo'], (np.clip(((.098-b)*.60-abs(a-.065))*q+.5, 0, 1)*caja(0, w, .016, .1)).astype(np.float32)); c = mix(c, C_['negro'], ((abs(a-.065-(.05-b)*.3) < .004)*caja(0, w, .025, .075)).astype(np.float32))
        elif k == 'panel': c = mix(c, C_['negro'], np.ones_like(a)); c = mix(c, rgb('#23281f'), caja(.05, .45, .05, .27)); c = T(c, 'AVLO', 'b', .045, W, x=.13, z=.225); c = T(c, '10', 'b', .085, W, x=.32, z=.205); c = T(c, 'Barcelona-Sants', 'b', .045, W, z=.095); r_ = .12
        elif k == 'pega':
            c = mix(c, C_['nieve'], np.ones_like(a)); c = mix(c, C_['amarillo'], caja(0, w, .455, .5))
            for i in range(5): z_ = .41-.085*i; c = mix(c, C_['negro'], disco(.0425, z_, .022)*.6); c = mix(c, C_['piloto'] if i not in (2, 3) else C_['negro'], aro(.0425, z_, .032, .007))
        elif k == 'cerr': c = mix(c, C_['nieve'], np.ones_like(a)); c = mix(c, C_['gris'], disco(.095, .05, .040)); c = mix(c, C_['visor'], disco(.095, .05, .026)); c = mix(c, C_['aro'], disco(.095, .05, .013))
        elif k == 'gato': c = mix(c, C_['faldon'], np.ones_like(a)); c = mix(c, C_[W], np.maximum(caja(.01, .09, .08, .088), np.clip(np.minimum(b-.02, .075-b)*q, 0, 1)*(abs(a-.05) < (.078-b)*.6)))
        elif n == 'v16': c = T(c, '16L', 'n', .055, W)
        elif n == 'camara': c = mix(c, C_[W], np.maximum((np.clip((.018-abs(b-.062-(a-.06)*.35))*q, 0, 1)*((a > .015) & (a < .095))).astype(np.float32), np.maximum(caja(.03, .042, .012, .05), caja(.085, .097, .012, .055))))
        elif n == 'giro': c = mix(c, C_[W], aro(.05, .055, .028, .007)); c = mix(c, C_[W], np.maximum(caja(.078, .085, .03, .13), caja(.02, .09, .016, .023)))
        pon((gx, gy), c, np.full((gh, gw), r_))
    # ---- guardar
    hb = cv2.GaussianBlur(hgt, (0, 0), .8); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.6, b*1.6, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(SAL+'/T_106_Color.png', np.uint8(np.clip(col+rng.normal(0, .6, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_106_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1])
    cv2.imwrite(SAL+'/T_106_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (2048, 2048), interpolation=cv2.INTER_AREA)*255))
if __name__ == '__main__': main()
