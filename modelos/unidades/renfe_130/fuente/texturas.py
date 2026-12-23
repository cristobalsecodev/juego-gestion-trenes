"""Atlas 4096 del Alvia serie 130, comun a la cabeza motriz y a los remolques (color, normales y rugosidad/metal), con la librea blanca de dos franjas moradas.
La motriz se pinta en proyeccion lateral (d, z), y el capo, la cabina y la tapa del enganche, en planta y de frente, asi que cada pixel conoce su punto. Los rotulos de los costados van aparte."""
import os, math, importlib.util, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
sp_ = importlib.util.spec_from_file_location('t252', os.path.join(AQUI, '../../../locomotoras/renfe_252/fuente/texturas.py')); t252 = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(t252)     # el logotipo dibujado para la 252
import morro
from morro import linea, arista, dentro
YO = 11.43                                           # de la punta al centro de la cabeza motriz: Y = distancia - YO
ZT, ZK = 3.34, 3.83                                 # borde del costado y del faldon del techo de la motriz
FR = np.array([[1.44, 2.65, 4.72, 5.2], [1.041, 1.188, 1.375, 1.375], [1.010, 1.136, 1.290, 1.290], [.943, 1.074, 1.220, 1.220], [.895, .988, 1.065, 1.065]])          # franjas moradas segun la distancia a la punta
# ---- reparto del atlas
N = 4096; K = 340; Z0, Z1 = .28, 3.90; HS = int((Z1-Z0)*K); PASO = HS+4; DC = 12.0; D0 = -.02          # dos tiras de costado, partidas en DC
RA = (0, 2*PASO, 1853, 836); XA = RA[3]/K/2          # capo y cabina en planta: d a lo largo, x a lo ancho (sin espejo, por el logotipo)
KC = 280; RC = (RA[2]+6, 2*PASO, 2140, int(2.60*KC)); ZC1 = 3.06          # medio remolque
Y3 = 2*PASO+RA[3]+6
RF = (0, Y3, 500, 400); KF = 480                      # tapa del enganche, de frente: |x|, z desde .52
KM = 138; RM = (506, Y3, int(15.4*KM), 196); KR = 200; RR_ = (506, Y3+202, int(7.7*KR), 324)          # techos: motriz desde d = 5,4 y remolque desde su eje; desarrollo desde la linea central
PX, PY, PC, PN = 3000, PASO+4, 64, 17                 # paleta, en el hueco de la segunda tira
ROT = (3000, PASO+4+4*64)
LAM = (2640, Y3, 300, 210)
PAL = {  # nombre: (hex, rugosidad, metal)
 'blanco':('#e4e3de',.28,0),'gris':('#969ba1',.32,0),'morado':('#6b1d4b',.30,0),'cab':('#85888d',.30,.1),'carena':('#a8b0b7',.36,.05),'faldon':('#45474a',.6,0),'logo':('#6b1d4b',.34,0),'letra':('#4b4e52',.34,0),'visor':('#2c3034',.45,0),
 'techo':('#a2a9af',.55,0),'chapa':('#857e74',.7,.1),'lama':('#8f8d88',.5,.2),'mallado':('#5f5b54',.7,.2),'bastidor':('#5c5f60',.7,.2),'negro':('#101112',.75,0),'acero':('#85888a',.38,.9),'pulido':('#c3c5c6',.2,1),'rueda':('#38302b',.72,.25),
 'muelle':('#4a4742',.6,.3),'goma':('#161718',.85,0),'alu':('#a9adaf',.36,.6),'oxido':('#4d3024',.8,.1),'aislador':('#8c2f24',.25,0),'carbon':('#1c1c1d',.5,.2),'hierro':('#5d5a55',.6,.4),'cofre':('#474b4d',.7,.1),'interior':('#d9d6cc',.65,0),
 'suelo':('#4b4e58',.85,0),'mesa':('#2c3033',.6,0),'asiento':('#3c4a78',.85,0),'asiento1':('#5a2f49',.8,0),'cabecero':('#d2cdc0',.7,0),'barra':('#9a9da0',.3,.8),'madera':('#a3754a',.5,0),'optica':('#cdd2d4',.12,.9),'optroja':('#7a1216',.15,.1),
 'piloto':('#d8261c',.3,0),'cable':('#0f1011',.6,0),'polvo':('#4a4239',.85,.1),'vidrio':('#14191c',.08,0),'disco':('#6d6a66',.35,.8),'amarillo':('#e2b13a',.5,0),'rojo':('#5a6066',.5,.3),'azul':('#3a3d3f',.6,0),'forro':('#8d8c88',.7,0),
 'ocre':('#dfa22e',.34,0),'amort':('#7d878c',.4,.2),'celeste':('#2f8fc4',.34,0),'inox':('#bdb9ad',.42,.35)}          # 'rojo' es el color de los brazos en el pantografo de la 269
names = list(PAL)
def sw(n): i = names.index(n); return ((PX+(i % PN)*PC+PC/2)/N, 1-(PY+(i//PN)*PC+PC/2)/N)
def uv_lado(d, z, tira=None):
    t = (d > DC) if tira is None else tira; return (np.clip((d-(DC if t else D0))*K, 1, (PX-6) if t else N-2)/N, 1-(t*PASO+np.clip((Z1-z)*K, 1, HS-1))/N)
def uv_alto(x, d): return ((RA[0]+np.clip((d-D0)*K, 1, RA[2]-2))/N, 1-(RA[1]+np.clip((XA-x)*K, 1, RA[3]-2))/N)
def uv_frente(x, z): return ((RF[0]+2+np.clip(abs(x)*KF, 0, RF[2]-5))/N, 1-(RF[1]+np.clip((1.34-z)*KF, 1, RF[3]-2))/N)
def uv_coche(a, z): return ((RC[0]+2+np.clip(abs(a)*KC, 0, RC[2]-5))/N, 1-(RC[1]+np.clip((ZC1-z)*KC, 1, RC[3]-2))/N)
def uv_techo(a, s, motriz=False): R, k = (RM, KM) if motriz else (RR_, KR); a = a-5.4 if motriz else abs(a); return ((R[0]+2+np.clip(a*k, 0, R[2]-5))/N, 1-(R[1]+2+np.clip(s*k, 0, R[3]-5))/N)
def uv_rect(R, a, b): return ((R[0]+2+a*(R[2]-4))/N, 1-(R[1]+2+(1-b)*(R[3]-4))/N)

# ---- rotulos: clave -> (ancho, alto, clase, px por metro)
FUENTE = '/usr/share/fonts/truetype/liberation/Liberation'; LET = {'b': FUENTE+'Sans-Bold.ttf', 'n': FUENTE+'SansNarrow-Bold.ttf', 't': FUENTE+'Serif-BoldItalic.ttf'}; LET['n'] = LET['n'] if os.path.exists(LET['n']) else LET['b']
ROTULOS = {'renfe': (2.92, 1.15, 'logo', 340), 'renfe2': (1.02, .42, 'logo', 420), 'uic': (1.02, .10, 'uic', 480), 'n17': (.17, .15, 'num', 480), 'talgo': (.30, .12, 'talgo', 480), 'panel': (.36, .22, 'panel', 480), 'mandos': (.12, .30, 'mandos', 480), 'v250': (.20, .13, 'v250', 480), 'eje': (.18, .14, 'eje', 480), 'gato': (.10, .10, 'gato', 480), 'uicr': (.95, .10, 'uicr', 480), 'aviso': (.14, .13, 'aviso', 480), 'picto': (.12, .10, 'picto', 480)}
def _colocar():
    R = {}; x, y, fila = *ROT, 0
    for k, (w, h, _, q) in ROTULOS.items():
        w, h = int(w*q), int(h*q)
        if x+w > N-4: x = ROT[0]; y += fila+6; fila = 0
        R[k] = (x, y, w, h); x += w+6; fila = max(fila, h)
    assert y+fila < 2*PASO, 'los rotulos no caben'; return R
RECT = _colocar(); ancho = lambda k: ROTULOS[k][0]; alto = lambda k: ROTULOS[k][1]
assert RR_[1]+RR_[3] < N and RF[1]+RF[3] < N and LAM[0]+LAM[2] < N and len(PAL) <= 4*PN and RC[0]+RC[2] <= N

# ================= PINTURA =================
rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32); C_ = {k: rgb(v[0]) for k, v in PAL.items()}
mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]
def franjas(D, Z):
    """cobertura del morado"""
    a, b, c, d = [PchipInterpolator(FR[0], q)(np.clip(D, 1.44, 5.2)).astype(np.float32) for q in FR[1:]]; aa = lambda v: np.clip(v*K+.5, 0, 1); return np.maximum(np.minimum(aa(Z-b), aa(a-Z)), np.minimum(aa(Z-d), aa(c-Z)))*aa(D-1.437-(1.041-Z)*.35)
QA = 40                                              # px por unidad en la plantilla del logotipo
def _renfe():
    """plantilla del logotipo de la 252, con 4,2 unidades de ancho"""
    im = Image.new('RGB', (int(4.4*QA*3), int(3*QA*3)), (0, 0, 0)); q = QA*3; t252.pon_renfe(im, .1*q, 2*q, q, q, (255, 255, 255)); return np.asarray(im, np.float32)[..., 0]/255
RENFE = _renfe(); QA *= 3; _y = np.nonzero(RENFE.max(1) > .5)[0]; RB0, RB1 = 2-(_y[-1]+1)/QA, 2-_y[0]/QA          # bajo y alto del dibujo respecto a la linea base
muestra = lambda M, a, b: cv2.remap(M, np.float32(a), np.float32(b), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
def pinta_renfe(c, a, b, w, h, col='logo'):
    """a, b: metros a lo largo y a lo alto desde la esquina inferior izquierda; w, h: tamano"""
    m = muestra(RENFE, (a/w*4.2+.1)*QA-.5, (2-RB0-b/h*(RB1-RB0))*QA-.5); return mix(c, C_[col], m)
def texto(t, f):
    ft = ImageFont.truetype(LET[f], 200); x0, y0, x1, y1 = ft.getbbox(t); im = Image.new('L', (x1-x0, y1-y0), 0); ImageDraw.Draw(im).text((-x0, -y0), t, font=ft, fill=255); return np.asarray(im, np.float32)/255
def pinta_texto(c, a, b, t, f, h, col):
    """a, b: metros desde el centro del texto"""
    M = texto(t, f); e = M.shape[0]/h; M = cv2.GaussianBlur(M, (0, 0), max(.1, e/480*.4)); return mix(c, C_[col], muestra(M, a*e+M.shape[1]/2-.5, (h/2-b)*e-.5))

def main():
    rng = np.random.default_rng(4)
    def ruido(h, w, sx, sy, seed):
        q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    SU = rgb('#5b5144'); col = np.zeros((N, N, 3), np.float32)+C_['blanco']; rough = np.full((N, N), .5, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32)
    def pon(R, c, r, h=0., m=0.): s = (slice(R[1], R[1]+c.shape[0]), slice(R[0], R[0]+c.shape[1])); col[s] = c; rough[s] = np.clip(r, .05, 1); hgt[s] = h; metal[s] = m
    def sucio(c, Z, m, st, f): d = np.clip(.018+.010*m+.012*st+.20*np.clip((1.05-Z)/.6, 0, 1)**1.5*(1+.35*m), 0, .5); return mix(c, SU, d)*(1+.006*f)[..., None], d
    poli = lambda sh, p, v=255: cv2.fillPoly(np.zeros(sh, np.uint8), [np.int32(np.array(p)*16)], v, cv2.LINE_AA, 4).astype(np.float32)/255
    raya = lambda L, p, v, g, c=False: cv2.polylines(L, [np.int32(np.array(p)*16)], c, v, g, cv2.LINE_AA, 4)
    # ---- motriz en proyeccion lateral
    for i in (0, 1):
        w = N if not i else PX-4; q0 = DC if i else D0; D, Z = np.meshgrid(((np.arange(w)+.5)/K+q0).astype(np.float32), (Z1-(np.arange(HS)+.5)/K).astype(np.float32)); X = lambda v: (v-q0)*K; Q = lambda v: (Z1-v)*K; P2 = lambda p: np.c_[X(np.array(p)[:, -2]), Q(np.array(p)[:, -1])]; sh = Z.shape
        c = np.broadcast_to(C_['blanco'], sh+(3,)).copy(); br = np.full(sh, .28, np.float32); L = np.zeros(sh, np.uint8); H = np.zeros(sh, np.float32); st, m, f = ruido(HS, w, 3, 90, 10+i), ruido(HS, w, 70, 45, 20+i), ruido(HS, w, 4, 4, 30+i)
        t = (Z > ZT).astype(np.float32)*(D > 4.6)            # faldon del techo, gris claro
        c = mix(c, C_['carena'], t); br = br*(1-t)+.36*t
        if not i:                                    # cabina gris, con el blanco del capo por debajo
            g = [*linea('gris2')[0], (1.48, 5.07, 3.34), *arista('cierre', 12), (1.1, 5.5, 3.95), *arista('pilar', 40)[::-1]]; g = poli(sh, P2(g)); c = mix(c, C_['cab'], g); br = br*(1-g)+.32*g; q = poli(sh, P2([(5.60, 3.33), (6.34, 3.33), (6.22, 3.47), (5.72, 3.47)])); c = mix(c, C_['blanco'], q)
            for k, g_ in (('hombro', 4), ('junta', 9), ('cierre', 5), ('tapa2', 6), ('boca', 6)): raya(L, P2(arista(k, 80) if k != 'boca' else morro._boca2(80)), 255, g_)
            raya(L, P2(arista('testero', 9)), 220, 3); raya(L, P2(linea('trampilla')[0]), 235, 2, True); raya(L, P2(linea('registro')[0]), 235, 2)
            for d_, z_ in ((1.905, 1.505), (2.26, 1.655), (2.48, 1.72), (2.48, 1.42), (2.49, 1.12), (2.52, .94), (2.655, 1.75), (2.66, 1.05), (3.62, .92), (3.25, .76), (2.80, .72)): cv2.circle(L, (int(X(d_)*16), int(Q(z_)*16)), int(.013*K*16), 255, -1, cv2.LINE_AA, 4)
            raya(L, P2([(2.72, .885), (3.83, .972)]), 255, 4); cv2.ellipse(L, (int(X(2.93)*16), int(Q(1.32)*16)), (int(.10*K*16), int(.10*K*16)), 0, 0, 360, 200, 2, cv2.LINE_AA, 4); cv2.rectangle(L, (int(X(2.90)), int(Q(1.365))), (int(X(2.94)), int(Q(1.27))), 120, 1); cv2.circle(L, (int(X(2.875)), int(Q(1.315))), 5, 255, -1, cv2.LINE_AA)
            q = poli(sh, P2(linea('faro')[0])); c = mix(c, C_['negro'], q)          # para el nivel lejano
            for a, b, r_, cc in ((1.50, 1.70, .072, 'optroja'), (1.85, 1.75, .078, 'optica')): c = mix(c, C_[cc], np.clip((r_-np.hypot(D-a, Z-b))*K, 0, 1)*q)
            q = poli(sh, P2(linea('ventana')[0])); c = mix(c, C_['vidrio'], q); br = br*(1-q)+.08*q
            raya(L, P2([(5.26, 3.485), (6.24, 3.475)]), 255, 6)
        c = mix(c, C_['morado'], franjas(D, Z)); raya(L, P2([(2.73, 1.475), (4.4, 1.46), (20.7, 1.45)]), 120, 2)
        for d_ in (5.69, 6.34, 20.05): raya(L, P2([(d_, 1.08 if d_ > 7 else 1.75), (d_, ZT)]), 210 if d_ < 7 else 130, 2)
        for d_ in (6.62, 6.98): raya(L, P2([(d_, ZT), (d_+.03, 3.9)]), 170, 2)
        for d_ in (8.75, 13.2, 14.6, 17.9, 20.2): raya(L, P2([(d_, ZT), (d_, 3.9)]), 130, 2)
        raya(L, P2([(5.1, ZT-.012), (20.7, ZT-.012)]), 235, 3); raya(L, P2([(6.9, 3.405), (20.6, 3.405)]), 110, 1)
        for d_ in np.arange(7.0, 20.6, .55): cv2.circle(L, (int(X(d_)*16), int(Q(3.375)*16)), 28, 200, -1, cv2.LINE_AA, 4)
        c, d = sucio(c, Z, m, st, f); u = np.clip(.10+.06*m+.05*st, 0, .4)*t; c = mix(c, SU, u); v = L.astype(np.float32)/255; c = mix(c, C_['negro'], .82*v); pon((0, i*PASO), c, br+.03*m+.25*d, -1.5*v)
    # ---- capo y cabina en planta
    w, h = RA[2:]; D, Xm = np.meshgrid(((np.arange(w)+.5)/K+D0).astype(np.float32), (XA-(np.arange(h)+.5)/K).astype(np.float32)); sh = D.shape; P2 = lambda p, s=1: np.c_[(np.array(p)[:, 1]-D0)*K, (XA-s*np.array(p)[:, 0])*K]; doble = lambda p: np.vstack([P2(p, -1)[::-1], P2(p)])
    c = np.broadcast_to(C_['blanco'], sh+(3,)).copy(); br = np.full(sh, .28, np.float32); L = np.zeros(sh, np.uint8); st, m, f = ruido(h, w, 60, 3, 61), ruido(h, w, 50, 50, 62), ruido(h, w, 3, 3, 63)
    g = poli(sh, doble([*linea('gris')[0], *arista('pilar', 40)[4:], (1.25, 5.6, 3.9)])); c = mix(c, C_['cab'], g); br = br*(1-g)+.30*g
    o = linea('ovalo')[0]; q = poli(sh, doble(o)); c = c*(1+.05*q*g)[..., None]; H = np.zeros(sh, np.float32); hl = np.zeros(sh, np.uint8); raya(hl, doble(o), 255, 13); H = 3.0*cv2.GaussianBlur(hl.astype(np.float32)/255, (0, 0), 3)
    c = pinta_renfe(c, Xm+.49, D-.835-.22*Xm*Xm, .98, .255)
    for k, g_ in (('tapa', 7), ('visera', 4)): raya(L, doble(arista(k, 60)), 255, g_)
    raya(L, P2([(0, 0, 0), (0, .435, 0)]), 200, 3); raya(L, doble(arista('media', 60)), 40, 2)
    for a in ('parabrisas', 'luz'): q = poli(sh, np.vstack([P2(linea(a)[0]), P2(linea(a)[0], -1)[::-1]])); c = mix(c, C_['vidrio'] if a == 'parabrisas' else C_['optica']*.6, q); br = br*(1-q)+.08*q
    q = poli(sh, P2(morro.LIN['rejilla'])); c = mix(c, C_['negro'], q)
    d = np.clip(.022+.012*m+.012*st+.12*(f > 2.5)*(D < .8), 0, .5)+.05*g*np.clip(1+m, 0, 2)*.5; c = mix(c, SU, d); v = L.astype(np.float32)/255; c = mix(c, C_['negro'], .82*v); pon(RA, c, br+.02*m+.2*d, H-1.5*v)
    # ---- tapa del enganche, de frente
    w, h = RF[2:]; Xm, Z = np.meshgrid(((np.arange(w)-1.5)/KF).astype(np.float32), (1.34-(np.arange(h)+.5)/KF).astype(np.float32)); m, f, f2 = ruido(h, w, 60, 45, 71), ruido(h, w, 2, 2, 72), ruido(h, w, 5, 5, 73); L = np.zeros(Z.shape, np.uint8); raya(L, np.c_[morro.arista('boca', 80)[:, 0]*KF+2, (1.34-morro.arista('boca', 80)[:, 2])*KF], 255, 9); raya(L, [(1.5, 0), (1.5, h)], 230, 3)
    d = np.clip(.05+.03*m+.16*(f > 1.6)*np.clip((1.3-Z)/.4, 0, 1)+.10*(f2 > 1.8)+.10*np.clip((.8-Z)/.3, 0, 1), 0, .6); c = mix(np.broadcast_to(C_['blanco'], Z.shape+(3,)).copy(), SU, d); q = np.clip((1-np.hypot(Xm/.115, (Z-.872)/.062))*.06*KF+.5, 0, 1); c = mix(c, C_['negro'], q); v = L.astype(np.float32)/255; c = mix(c, C_['negro'], .85*v); pon(RF, c, .30+.3*d, -1.5*v)
    # ---- costado de los remolques
    w, h = RC[2:]; Y, Z = np.meshgrid(((np.arange(w)-1.5)/KC).astype(np.float32), (ZC1-(np.arange(h)+.5)/KC).astype(np.float32)); c = np.broadcast_to(C_['blanco'], Z.shape+(3,)).copy(); st, m, f = ruido(h, w, 3, 80, 81), ruido(h, w, 60, 40, 82), ruido(h, w, 4, 4, 83); aa = lambda v: np.clip(v*KC+.5, 0, 1); L = np.zeros(Z.shape, np.uint8)
    v = np.maximum(np.minimum(aa(1.375-Z), aa(Z-1.290)), np.minimum(aa(1.220-Z), aa(Z-1.065))); c = mix(c, C_['morado'], v); cv2.line(L, (0, int((ZC1-.785)*KC)), (w, int((ZC1-.785)*KC)), 60, 1); c, d = sucio(c, Z, m, st, f); u = L.astype(np.float32)/255; c = mix(c, C_['negro'], .6*u); pon(RC, c, .28+.03*m+.25*d, -u)
    # ---- techos
    for R, k, mo in ((RM, KM, 1), (RR_, KR, 0)):
        w, h = R[2:]; Y, S_ = np.meshgrid((np.arange(w)+.5)/k, (np.arange(h)+.5)/k); m, f, st = ruido(h, w, 60, 25, 51+mo), ruido(h, w, 4, 4, 53+mo), ruido(h, w, 4, 60, 55+mo); D = Y+5.4; H = np.zeros((h, w), np.float32); c = np.broadcast_to(C_['carena' if mo else 'techo'], Y.shape+(3,)).copy()
        if mo:                                       # chapa atornillada, mas sucia, delante de los pantografos
            q = (np.minimum(np.clip((D-5.95)*k, 0, 1), np.clip((10.0-D)*k, 0, 1))*np.clip((.98-S_)*k, 0, 1)).astype(np.float32); c = mix(c, C_['chapa'], q); 
            for v in (5.95, 8.0, 10.0): cv2.line(H, (int((v-5.4)*k), 0), (int((v-5.4)*k), int(.98*k)), -2, 2)
            cv2.line(H, (int(.55*k), int(.98*k)), (int(4.6*k), int(.98*k)), -2, 2)
        else:
            for s_ in np.arange(.30, 1.25, .19): cv2.line(H, (0, int(s_*k)), (w, int(s_*k)), 2.0, 5)
            cv2.line(H, (0, int(1.40*k)), (w, int(1.40*k)), -1.5, 2); q = np.clip((S_-1.47)*k*.25, 0, 1); c = mix(c, C_['blanco'], q)
        c = mix(c, rgb('#3d3a35'), np.clip(.09+.06*m+.02*f+.04*st, 0, .6)*np.clip(1.6-S_, .1, 1)); c = c*(1-.10*np.clip(-cv2.Sobel(cv2.GaussianBlur(H, (0, 0), 2), cv2.CV_32F, 0, 1, ksize=3), -1, 1))[..., None]; pon(R, c, .55+.04*m, H+.08*f)
    # ---- paleta
    for i, n in enumerate(names):
        hx, r_, m_ = PAL[n]; q = (slice(PY+(i//PN)*PC, PY+(i//PN+1)*PC), slice(PX+(i % PN)*PC, PX+(i % PN+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_; hgt[q] = 0
        if n in ('blanco', 'faldon', 'cab', 'carena', 'gris', 'morado', 'techo'): col[q] = mix(col[q], SU, np.full(col[q].shape[:2], .06 if n != 'blanco' else .03, np.float32))
    gx, gy, gw, gh = LAM; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); t = (Y2*9/gh) % 1; pon(LAM, C_['blanco']*np.where(t < .5, .85, .10)[..., None], np.full((gh, gw), .6), 4*(t < .5))
    # ---- rotulos, con el fondo del tono que tiene la pintura
    tono = lambda z: (lambda y0: col[y0:y0+30, RC[0]+400:RC[0]+1200].reshape(-1, 3).mean(0))(RC[1]+int((ZC1-z)*KC)-15); BAJA = {'talgo': 1.0, 'eje': 1.01, 'gato': .72, 'uicr': .985, 'v250': .80}
    for k, (w, h, cl, q) in ROTULOS.items():
        gx, gy, gw, gh = RECT[k]; a, b = np.meshgrid((np.arange(gw)+.5)/q, h-(np.arange(gh)+.5)/q); a, b = a.astype(np.float32), b.astype(np.float32); c = np.broadcast_to(tono(BAJA.get(k, 2.6)), (gh, gw, 3)).astype(np.float32).copy(); r_ = .30
        caja = lambda x0, x1, z0, z1: np.minimum(np.clip(np.minimum(a-x0, x1-a)*q+.5, 0, 1), np.clip(np.minimum(b-z0, z1-b)*q+.5, 0, 1)).astype(np.float32); T = lambda c, t, f, h_, co, x=w/2, z=h/2: pinta_texto(c, a-x, b-z, t, f, h_, co)
        if cl == 'logo': c = pinta_renfe(c, a-.01, b-.01, w-.02, h-.02)
        elif cl == 'uic': c = np.broadcast_to(col[int((Z1-1.14)*K), 3000:3400].mean(0), c.shape).copy(); c = T(c, '96 71 91-30 017-7', 'n', .066, 'blanco')
        elif cl == 'uicr': c = T(c, '90 71 71-30 383-3', 'n', .066, 'letra')
        elif cl == 'num': c = T(c, '17', 'n', .125, 'negro')
        elif cl == 'talgo': c = T(c, 'Talgo', 't', .085, 'negro')
        elif cl == 'panel': c = mix(c, C_['negro'], caja(.004, w-.004, .004, h-.004)); c = T(c, 'ALVIA', 'b', .045, 'ocre', z=.155); c = T(c, 'COCHE 4', 'b', .030, 'ocre', z=.065)
        elif cl == 'mandos': c = mix(c, C_['negro'], .8*(caja(.012, .108, .15, .29)-caja(.020, .100, .158, .282))); c = mix(c, C_['acero'], caja(.045, .075, .18, .26)); r = np.hypot(a-.06, b-.07); c = mix(c, C_['negro'], np.clip((.034-r)*q, 0, 1)); c = mix(c, C_['ocre'], np.clip((.022-r)*q, 0, 1))
        elif cl == 'v250': c = mix(c, C_['negro'], .9*(caja(.006, w-.006, .006, h-.006)-caja(.014, w-.014, .014, h-.014))); c = T(c, '250', 'n', .075, 'negro')
        elif cl == 'eje': r = np.hypot(a-.115, b-.07); c = mix(c, C_['negro'], np.clip((.006-abs(r-.052))*q, 0, 1)); c = mix(c, C_['negro'], np.maximum(np.maximum(caja(.09, .096, .045, .095), caja(.134, .140, .045, .095)), caja(.09, .14, .067, .073))); c = T(c, 'E', 'n', .06, 'negro', x=.025)
        elif cl == 'gato': c = mix(c, C_['negro'], np.maximum(caja(.01, .09, .08, .088), np.clip(np.minimum(b-.02, .075-b)*q, 0, 1)*(abs(a-.05) < (.078-b)*.6)))
        elif cl == 'aviso': c = mix(c, C_['negro'], (abs(a-.07) < (.122-b)*.60)*caja(0, w, .012, .122)); c = mix(c, C_['ocre'], (abs(a-.07) < (.105-b)*.60)*caja(0, w, .020, .105)); c = mix(c, C_['negro'], ((abs(a-.07-(.055-b)*.3) < .005)*caja(0, w, .03, .08)).astype(np.float32))
        else: c = np.broadcast_to(col[int((Z1-1.14)*K), 3000:3400].mean(0), c.shape).copy(); c = mix(c, C_['blanco'], .9*(caja(.006, .056, .02, .08)-caja(.011, .051, .025, .075))); c = mix(c, C_['blanco'], .9*(caja(.064, .114, .02, .08)-caja(.069, .109, .025, .075)))
        pon((gx, gy), c, np.full((gh, gw), r_))
    # ---- guardar
    hb = cv2.GaussianBlur(hgt, (0, 0), .8); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.6, b*1.6, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(SAL+'/T_130_Color.png', np.uint8(np.clip(col+rng.normal(0, .6, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_130_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1])
    cv2.imwrite(SAL+'/T_130_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (2048, 2048), interpolation=cv2.INTER_AREA)*255))
if __name__ == '__main__': main()
