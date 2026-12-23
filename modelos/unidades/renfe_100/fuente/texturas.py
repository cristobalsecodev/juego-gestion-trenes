"""Atlas 4096 del AVE serie 100, comun a la cabeza motriz y a los remolques (color, normales y rugosidad/metal), con la librea blanca, gris y morada.
El morro se pinta sobre su propia superficie (morro.py), un pano por lado porque el logotipo no es simetrico. Los rotulos de los costados van aparte."""
import os, math, importlib.util, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
sp_ = importlib.util.spec_from_file_location('t252', os.path.join(AQUI, '../../../locomotoras/renfe_252/fuente/texturas.py')); t252 = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(t252)     # el logotipo dibujado para la 252
import morro
from morro import SA, SB, linea, dentro
YO = 12.065                                          # de la punta al centro de la cabeza motriz: Y = distancia - YO
ZQ, ZT, ZF = 2.605, 3.42, .945                       # quiebro del costado, borde del techo de los remolques y bajo de la franja morada
FR = np.array([[.09, .41, 1.0, 2.2, 3.42, 3.62], [.829, .898, .994, 1.150, 1.228, 1.232], [.777, .842, .931, 1.066, 1.150, 1.152], [.745, .822, .902, 1.010, 1.106, 1.108], [.665, .743, .818, .922, .955, .950]])     # franjas segun la distancia a la punta: gris, blanco y morado
# ---- reparto del atlas
N = 4096; K = 280; Z0, Z1 = .22, 3.46; HS = int((Z1-Z0)*K); PASO = HS+8
UI = (3.62-YO, 18.22-YO, -.02); YC = 18.23-YO        # tiras: costado de la motriz, partido en YC, y medio remolque
AX, AW, BX, BW = (1104, 2268), 1156, 3432, 660       # panos del morro (derecho e izquierdo) y de la cabina, en la segunda tira
PX, PY, PC, PN = 3512, 2*PASO+4, 64, 9               # paleta
RY, KR, RS = 3*PASO, 150, 1.62; RY2, KR2 = RY+int(RS*KR)+10, 236          # techos: motriz y remolque, a lo largo y desarrollo desde el eje
REJ = (PX, PY+6*PC+6, 576, 430); LAM = (0, RY2+int(1.6*KR2)+10, 300, 210); VEN = (310, LAM[1], 210, 210); ROT = (530, LAM[1])
PAL = {  # nombre: (hex, rugosidad, metal)
 'blanco':('#e3e3df',.30,0),'gris':('#8b8f94',.32,0),'morado':('#5f1843',.32,0),'cab':('#3f454a',.26,0),'carena':('#535b61',.38,0),'faldon':('#33363a',.55,0),'inox':('#bdb9ad',.42,.35),'logo':('#701a50',.34,0),'letra':('#7d868f',.34,0),
 'celeste':('#2f8fc4',.34,0),'ocre':('#dfa22e',.34,0),'visor':('#2c3034',.45,0),'techo':('#6d767c',.6,0),'lama':('#474c50',.5,.3),'rejaleta':('#3a3e40',.6,.2),'bastidor':('#3c3b39',.75,.15),'negro':('#121314',.7,0),'acero':('#85888a',.38,.9),
 'pulido':('#c3c5c6',.2,1),'rueda':('#38302b',.72,.25),'muelle':('#4a4742',.6,.3),'goma':('#161718',.85,0),'alu':('#a9adaf',.36,.6),'oxido':('#4d3024',.8,.1),'aislador':('#8c2f24',.25,0),'carbon':('#1c1c1d',.5,.2),'hierro':('#5d5a55',.6,.4),
 'cofre':('#474b4d',.7,.1),'interior':('#d6cfc0',.65,0),'suelo':('#4a4f5c',.85,0),'mesa':('#2c3033',.6,0),'asiento':('#3d3f66',.85,0),'asiento1':('#4b2f3d',.8,0),'cabecero':('#c9c3b4',.7,0),'barra':('#9a9da0',.3,.8),'madera':('#9a6c42',.5,0),
 'optica':('#cdd2d4',.12,.9),'optroja':('#5a1215',.15,.1),'piloto':('#d8261c',.3,0),'cable':('#0f1011',.6,0),'polvo':('#4a4239',.85,.1),'vidrio':('#14191c',.08,0),'disco':('#6d6a66',.35,.8),'amarillo':('#e2b13a',.5,0),
 'rojo':('#5a6066',.5,.3),'azul':('#3a3d3f',.6,0),'forro':('#8d8a80',.7,0)}          # 'rojo' es el color de los brazos en el pantografo de la 269
names = list(PAL)
def sw(n): i = names.index(n); return ((PX+(i % PN)*PC+PC/2)/N, 1-(PY+(i//PN)*PC+PC/2)/N)
def uv_lado(y, z, tira): return (np.clip(((abs(y) if tira == 2 else y)-UI[tira])*K, 1, N-2 if tira == 0 else AX[0]-6 if tira == 1 else PX-6)/N, 1-(tira*PASO+np.clip((Z1-z)*K, 1, HS-1))/N)
def uv_morro(u, v, s): return ((AX[0 if s < 0 else 1]+2+SA.tex(u)*(AW-4))/N, 1-(PASO+2+(1-v)*(HS-4))/N)          # s < 0: lado derecho del tren
def uv_cabina(u, v): return ((BX+2+SB.tex(u)*(BW-4))/N, 1-(PASO+2+(1-v)*(HS-4))/N)
def uv_techo(y, s, motriz=False): k, y0, r = (KR, RY, y-UI[0]) if motriz else (KR2, RY2, abs(y)); return ((2+np.clip(r*k, 0, N-6))/N, 1-(y0+2+min(s*k, (RS if motriz else 1.6)*k-5))/N)
def uv_rect(R, a, b): return ((R[0]+2+a*(R[2]-4))/N, 1-(R[1]+2+(1-b)*(R[3]-4))/N)

# ---- rotulos: clave -> (ancho, alto, clase, fondo)
FUENTE = '/usr/share/fonts/truetype/liberation/LiberationSans'; LET = {'b': FUENTE+'-Bold.ttf', 'n': FUENTE+'Narrow-Bold.ttf'}; LET['n'] = LET['n'] if os.path.exists(LET['n']) else LET['b']
ROTULOS = {'renfe': (.70, .33, 'logo'), 'ave': (.54, .21, 'ave'), 'panel': (.30, .46, 'panel'), 'mandos': (.16, .09, 'mandos'), 'registro': (.13, .34, 'registro'), 'dat': (.80, .07, 'texto')}
KT = 520
def _colocar():
    R = {}; x, y, fila = *ROT, 0
    for k, (w, h, *_) in ROTULOS.items():
        w, h = int(w*KT), int(h*KT)
        if x+w > N-4: x = ROT[0]; y += fila+6; fila = 0
        R[k] = (x, y, w, h); x += w+6; fila = max(fila, h)
    assert y+fila < N, 'los rotulos no caben'; return R
RECT = _colocar(); ancho = lambda k: RECT[k][2]/KT; alto = lambda k: RECT[k][3]/KT
assert LAM[1]+LAM[3] < N and REJ[1]+REJ[3] < RY and len(PAL) <= 6*PN

# ================= PINTURA =================
rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32); C_ = {k: rgb(v[0]) for k, v in PAL.items()}
mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]; aa = lambda d: np.clip(d*K+.5, 0, 1); entre = lambda v, a, b: np.minimum(aa(v-a), aa(b-v))
def librea(Z, D):
    """blanco con franja gris y morada, y faldon oscuro; D: distancia a la punta"""
    a, b, c, d = [PchipInterpolator(FR[0], q)(np.clip(D, .09, 3.62)).astype(np.float32) for q in FR[1:]]; q = np.broadcast_to(C_['blanco'], Z.shape+(3,)).copy(); br = np.full(Z.shape, .30, np.float32)
    q = mix(q, C_['gris'], np.minimum(aa(Z-b), aa(a-Z))); q = mix(q, C_['morado'], np.minimum(aa(Z-d), aa(c-Z))); f = aa(d-Z); return mix(q, C_['faldon'], f), br*(1-f)+.55*f
QA = 40                                              # px por unidad en las plantillas de los logotipos
def plantilla(polis, x0, x1, y0, y1):
    m = np.zeros((int((y1-y0)*QA*4), int((x1-x0)*QA*4)), np.uint8)
    for p, c in polis: cv2.fillPoly(m, [np.int32([((a-x0)*QA*64, (y1-b)*QA*64) for a, b in p])], c, cv2.LINE_AA, 4)
    return cv2.resize(m, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA).astype(np.float32)/255
AVE = {'letra': [([(0, 0), (.42, 1), (.72, 1), (1.12, 0), (.84, 0), (.76, .22), (.36, .22), (.28, 0)], 255), ([(.44, .42), (.69, .42), (.57, .76)], 0), ([(1.08, .92), (1.36, .92), (1.53, .26), (1.72, .92), (2.0, .92), (1.64, -.28), (1.42, -.28)], 255),
                 ([(2.10, 0), (2.10, 1), (2.86, 1), (2.86, .79), (2.38, .79), (2.38, .61), (2.80, .61), (2.80, .40), (2.38, .40), (2.38, .21), (2.88, .21), (2.88, 0)], 255)],
       'blanco': [([(1.00, 1.62), (1.30, 1.38), (1.52, .98), (1.75, 1.45), (2.30, 1.68), (2.10, 1.40), (1.85, 1.10), (1.62, .56), (1.42, .52), (1.28, .90)], 255)],
       'celeste': [([(.90, 1.56), (1.24, 1.34), (1.47, .98), (1.54, 1.04), (1.66, 1.34), (1.90, 1.54), (2.28, 1.62), (2.05, 1.44), (1.82, 1.18), (1.60, .70), (1.44, .76), (1.24, 1.16)], 255)], 'ocre': [([(1.28, .96), (1.44, .98), (1.56, .72), (1.52, .56), (1.40, .54)], 255)]}
AVE = {k: plantilla(v, 0, 3, -.4, 1.8) for k, v in AVE.items()}
def _renfe():
    """plantilla del logotipo de la 252, con 4,2 unidades de ancho"""
    im = Image.new('RGB', (int(4.4*QA), int(3*QA)), (0, 0, 0)); t252.pon_renfe(im, .1*QA, 2*QA, QA, QA, (255, 255, 255)); return np.asarray(im, np.float32)[..., 0]/255
RENFE = _renfe(); _y = np.nonzero(RENFE.max(1) > .5)[0]; RB0, RB1 = 2-(_y[-1]+1)/QA, 2-_y[0]/QA          # bajo y alto del dibujo respecto a la linea base
muestra = lambda M, a, b: cv2.remap(M, np.float32(a), np.float32(b), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
def pinta_renfe(c, a, b, w, h):
    """a, b: metros a lo largo y a lo alto desde la esquina inferior izquierda; w, h: tamano"""
    m = muestra(RENFE, (a/w*4.2+.1)*QA-.5, (2-RB0-b/h*(RB1-RB0))*QA-.5); return mix(c, C_['logo'], m)
def pinta_ave(c, a, b, w, h):
    """h: alto de las letras; el ave sobresale por arriba"""
    for k in ('letra', 'blanco', 'celeste', 'ocre'): c = mix(c, C_[k], muestra(AVE[k], a/w*2.88*QA-.5, (1.8-b/h)*QA-.5))
    return c
def texto(t, f):
    ft = ImageFont.truetype(LET[f], 200); x0, y0, x1, y1 = ft.getbbox(t); im = Image.new('L', (x1-x0, y1-y0), 0); ImageDraw.Draw(im).text((-x0, -y0), t, font=ft, fill=255); return np.asarray(im, np.float32)/255
def pinta_texto(c, a, b, t, f, h, col, centro=False):
    M = texto(t, f); e = M.shape[0]/h; a = a+M.shape[1]/e/2 if centro else a; return mix(c, C_[col], muestra(M, a*e-.5, (h/2-b if centro else h-b)*e-.5))

def main():
    rng = np.random.default_rng(4); t3 = lambda c: tuple(int(v) for v in c)
    def ruido(h, w, sx, sy, seed):
        q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    SU = rgb('#5b5144'); col = np.zeros((N, N, 3), np.float32)+C_['blanco']; rough = np.full((N, N), .5, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32)
    def sucio(c, Z, m, st, f): d = np.clip(.022+.012*m+.014*st+.20*np.clip((1.12-Z)/.6, 0, 1)**1.5*(1+.35*m)+.06*np.exp(-((Z-3.36)/.05)**2)*(1+.6*st), 0, .5); return mix(c, SU, d)*(1+.006*f)[..., None], d
    # ---- costados
    for i in range(3):
        w = (N, AX[0]-4, PX-4)[i]; Y, Z = np.meshgrid(((np.arange(w)+.5)/K+UI[i]).astype(np.float32), (Z1-(np.arange(PASO)+.5)/K).astype(np.float32)); D = Y+YO; c, br = librea(Z, np.full(Z.shape, 9., np.float32)); mt = np.zeros(Z.shape, np.float32)
        st = ruido(PASO, w, 3, 90, 10+i); m = ruido(PASO, w, 70, 45, 20+i); f = ruido(PASO, w, 4, 4, 30+i); c, d = sucio(c, Z, m, st, f); H = np.zeros(Y.shape, np.float32); L = np.zeros(Y.shape, np.uint8); X = lambda v: int((v-(YO if i < 2 else 0)-UI[i])*K); Q = lambda v: int((Z1-v)*K)
        if i < 2:                                    # chapa de acero inoxidable de los equipos, puerta de cabina y registros
            v = np.minimum(entre(D, 6.33, 21.53), entre(Z, 1.575, 2.60)); st2 = ruido(PASO, w, 2, 200, 40+i); c = mix(c, C_['inox']*(1+.030*st2+.04*np.clip((2.0-Z)/.5, 0, 1))[..., None], v*.45); br = br*(1-v)+(.42+.03*st2)*v; mt = .15*v
            cv2.rectangle(L, (X(6.31), Q(2.615)), (X(21.55), Q(1.56)), 255, 2, cv2.LINE_AA); cv2.line(L, (0, Q(1.475)), (w, Q(1.475)), 130, 1, cv2.LINE_AA)
            for y in (9.36, 12.40, 15.44, 18.49): cv2.line(L, (X(y), Q(2.61)), (X(y), Q(1.56)), 110, 1, cv2.LINE_AA)
            cv2.rectangle(L, (X(4.00), Q(2.43)), (X(4.65), Q(1.30)), 170, 1, cv2.LINE_AA); cv2.ellipse(L, (X(4.425), Q(2.915)), (int(.165*K), int(.19*K)), 0, 0, 360, 200, 2, cv2.LINE_AA)
            cv2.rectangle(L, (X(5.50), Q(3.08)), (X(6.15), Q(1.24)), 255, 2, cv2.LINE_AA)
            for a, b in ((4.10, 4.62), (5.30, 6.28)): cv2.line(L, (X(a), Q(3.195)), (X(b), Q(3.195)), 200, 3, cv2.LINE_AA)
            for y in (21.75, 21.95): cv2.rectangle(L, (X(y-.05), Q(1.45)), (X(y+.05), Q(1.28)), 180, 1, cv2.LINE_AA)
            for y in (4.45, 13.0, 20.9): cv2.rectangle(L, (X(y-.05), Q(1.42)), (X(y+.06), Q(1.24)), 200, 1, cv2.LINE_AA)
        else:                                        # canalon del techo y tomas de aire bajas
            cv2.line(H, (0, Q(3.36)), (w, Q(3.36)), 1.2, 3); cv2.line(L, (0, Q(1.40)), (w, Q(1.40)), 70, 1, cv2.LINE_AA)
            for a in (4.0, 6.2): 
                for k in range(9): cv2.line(L, (X(a+k*.055), Q(.86)), (X(a+k*.055+.10), Q(.36)), 210, 3, cv2.LINE_AA)
        cv2.line(H, (0, Q(ZQ)), (w, Q(ZQ)), -.6, 2); j = L.astype(np.float32)/255; H -= 1.5*j; c = mix(c, C_['negro'], .72*j); H += .08*m*np.clip((1.8-Z)/.4, 0, 1); sl = (slice(i*PASO, (i+1)*PASO), slice(0, w)); col[sl] = c; rough[sl] = np.clip(br+.03*m+.3*d, .05, 1); metal[sl] = mt; hgt[sl] = H
    # ---- morro: cada pixel conoce su punto en el espacio
    U, V = np.meshgrid(SA.par((np.arange(AW)+.5)/AW), 1-(np.arange(HS)+.5)/HS); uv = lambda p: [(int(SA.tex(a)*AW*16), int((1-b)*HS*16)) for a, b in p]; P = SA(U.ravel(), V.ravel()).reshape(HS, AW, 3).astype(np.float32); Xm, D, Z = [P[..., k] for k in range(3)]
    base, br0 = librea(Z, D); L = np.zeros((HS, AW), np.uint8); st, m, f = ruido(HS, AW, 3, 70, 61), ruido(HS, AW, 60, 45, 62), ruido(HS, AW, 3, 3, 63); ln = lambda k, v, g, c: cv2.polylines(L, [np.int32(uv(linea(k)))], c, v, g, cv2.LINE_AA, 4)
    ln('tapa', 255, 4, False); ln('arco', 150, 1, False); ln('trampilla', 235, 2, True); ln('oval', 200, 1, True); ln('cuadro1', 220, 1, True); ln('cuadro2', 220, 1, True); ln('visera', 200, 2, False)
    for k in ('cierre1', 'cierre2'): cv2.fillPoly(L, [np.int32(uv(linea(k)))], 170, cv2.LINE_AA, 4)
    for a, z in ((1.24, 1.62), (1.25, 1.515)): q = SA.inv([(1.17, a, z)])[0]; cv2.circle(L, (int(SA.tex(q[0])*AW), int((1-q[1])*HS)), 4, 255, -1, cv2.LINE_AA)
    L = np.maximum(L, np.uint8(255*(np.clip(1-(Xm-.010)/.006, 0, 1))*((Z < 1.493) & (Z > .44)))); j = L.astype(np.float32)/255          # la junta de las dos hojas del morro
    for lado, s in enumerate((-1, 1)):                 # x del modelo = s * Xm; derecha del tren, -X
        c = base.copy(); x = s*Xm; inc = 1.19
        ab = (Z < 1.5)*9.; c = pinta_renfe(c, x+.83+ab, (D-(1.275+.15*x*x))*inc, 1.29, .48); c = pinta_ave(c, x-.19+ab, (D-(1.045+.10*x*x))*inc, .65, .108)
        a = (3.50-D) if s < 0 else (D-2.80); c = pinta_renfe(c, a, Z-1.85, .68, .295)
        a = (3.06-D) if s < 0 else (D-2.55); c = pinta_ave(c, a, Z-1.695, .51, .105)
        a = (1.95-D) if s < 0 else (D-1.95); r = np.hypot(a, Z-1.41); q = (Xm > 1.0); c = mix(c, C_['logo'], aa(.150-r)*q); c = pinta_texto(c, a+(~q)*9., Z-1.41, '10', 'b', .135, 'blanco', True)
        a = (2.50-D) if s < 0 else (D-1.93); c = pinta_texto(c, a+(~q)*9., Z-.715, '96 71 9-100 210-4', 'n', .062, 'blanco')
        d = np.clip(.020+.010*m+.010*st+.20*np.clip((1.0-Z)/.6, 0, 1)*(1+.4*m)+.10*(f > 2.6)*(D < .9), 0, .5); c = mix(c, SU, d); c = mix(c, C_['negro'], .80*j); y0, x0 = PASO, AX[lado]; sl = (slice(y0, y0+HS), slice(x0, x0+AW))
        v = np.zeros((HS, AW), np.uint8); cv2.fillPoly(v, [np.int32(uv(linea('faro')))], 255, cv2.LINE_AA, 4); v = v.astype(np.float32)/255; c = mix(c, C_['negro'], v); q = cv2.GaussianBlur(np.exp(-(((Xm-.80)/.075)**2+((Z-1.70)/.065)**2)**2), (0, 0), 2)*v; c = mix(c, rgb('#fff0c8'), q)          # para el nivel lejano
        col[sl] = c; rough[sl] = np.clip((br0+.02*m+.25*d)*(1-v)+.08*v, .05, 1); hgt[sl] = -1.6*j
    # ---- cabina: gris oscuro, con el blanco del costado entrando por detras de la luna lateral
    U, V = np.meshgrid(SB.par((np.arange(BW)+.5)/BW), 1-(np.arange(HS)+.5)/HS); P = SB(U.ravel(), V.ravel()).reshape(HS, BW, 3).astype(np.float32); uv = lambda p: [(int(SB.tex(a)*BW*16), int((1-b)*HS*16)) for a, b in p]
    v = np.zeros((HS, BW), np.uint8); q = linea('blanco', SB); cv2.fillPoly(v, [np.int32(uv([(1, 1), *q, (q[-1][0], 0), (1, 0)]))], 255, cv2.LINE_AA, 4); v = v.astype(np.float32)/255; m, f, st = ruido(HS, BW, 40, 40, 71), ruido(HS, BW, 3, 3, 72), ruido(HS, BW, 3, 60, 73); g = v; c = mix(np.broadcast_to(C_['cab'], P.shape).copy(), C_['blanco'], v)
    d = np.clip(.05+.02*m+.02*st, 0, .4); c = mix(c, SU, d); L = np.zeros((HS, BW), np.uint8); cv2.polylines(L, [np.int32(uv(q))], False, 160, 2, cv2.LINE_AA, 4); cv2.polylines(L, [np.int32(uv([(a, .985) for a in np.linspace(0, 1, 30)]))], False, 200, 2, cv2.LINE_AA, 4)
    j = L.astype(np.float32)/255; c = mix(c, C_['negro'], .6*j)
    for k, cc in (('parabrisas', 'vidrio'), ('ventana', 'vidrio'), ('luz', 'optica')): v = np.zeros((HS, BW), np.uint8); cv2.fillPoly(v, [np.int32(uv([(0, a[1]) if abs(p[0]) < 1e-6 else a for a, p in zip(linea(k, SB), SB(*linea(k, SB).T))]))], 255, cv2.LINE_AA, 4); v = v.astype(np.float32)/255; c = mix(c, C_[cc], v)
    sl = (slice(PASO, PASO+HS), slice(BX, BX+BW)); col[sl] = c; rough[sl] = np.clip(.36-.06*g+.03*m, .05, 1); hgt[sl] = -1.4*j
    # ---- techos: el de la motriz, con costillas entre los ventiladores; el de los remolques, acanalado
    for y0, k, w, rs, mo in ((RY, KR, int(18.6*KR), RS, 1), (RY2, KR2, int(12.6*KR2), 1.6, 0)):
        h = int(rs*k); Y, S = np.meshgrid((np.arange(w)+.5)/k, (np.arange(h)+.5)/k); m = ruido(h, w, 60, 25, 51+mo); f = ruido(h, w, 4, 4, 53+mo); st = ruido(h, w, 4, 60, 55+mo); D = Y+3.62
        c = mix(np.broadcast_to(C_['carena'] if mo else C_['techo'], Y.shape+(3,)), rgb('#3d3a35'), np.clip(.12+.08*m+.03*f+.05*st+(.30*((D > 6.72) & (D < 13.25) & (S < 1.0)) if mo else 0), 0, .75)); H = np.zeros((h, w), np.float32)
        if mo:
            for v in np.arange(6.72, 13.4, .725): cv2.line(H, (int((v-3.62)*k), 0), (int((v-3.62)*k), int(1.0*k)), -1.5, 2)
            for s_ in np.arange(.10, 1.0, .11): cv2.line(H, (int(3.1*k), int(s_*k)), (int(9.6*k), int(s_*k)), .9, 2)
            for v in (13.3, 14.9, 16.5): cv2.line(H, (int((v-3.62)*k), 0), (int((v-3.62)*k), h), -1.5, 2)
        else:
            for s_ in np.arange(.16, 1.30, .125): cv2.line(H, (0, int(s_*k)), (w, int(s_*k)), 2.2, 6)
            for v in (3.1, 6.2, 9.3): cv2.line(H, (int(v*k), 0), (int(v*k), h), 1.2, 4)
        c = c*(1-.10*np.clip(-cv2.Sobel(cv2.GaussianBlur(H, (0, 0), 2), cv2.CV_32F, 0, 1, ksize=3), -1, 1))[..., None]; sl = (slice(y0, y0+h), slice(0, w)); col[sl] = c; rough[sl] = .60+.04*m; hgt[sl] = H+.08*f
    # ---- paleta
    for i, n in enumerate(names):
        hx, r_, m_ = PAL[n]; q = (slice(PY+(i//PN)*PC, PY+(i//PN+1)*PC), slice(PX+(i % PN)*PC, PX+(i % PN+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_
        if n in ('blanco', 'faldon', 'cab', 'carena', 'gris', 'morado'): col[q] = mix(col[q], SU, np.full(col[q].shape[:2], .05 if n != 'blanco' else .025, np.float32))
    # ---- rejilla de agujeros del morro, lamas y ventilador
    gx, gy, gw, gh = REJ; X2, Y2 = np.meshgrid(np.arange(gw)+.5, np.arange(gh)+.5); q = (slice(gy, gy+gh), slice(gx, gx+gw)); c = np.broadcast_to(C_['blanco'], (gh, gw, 3))*.97; H = np.full((gh, gw), 6., np.float32); bo = np.minimum(np.minimum(X2, gw-X2), np.minimum(Y2, gh-Y2)); c = mix(c, C_['negro'], np.clip((9-bo)/4, 0, 1)*.7)
    for a in range(6):
        for b in range(4): r = np.hypot(X2-gw*(.135+.146*a), (Y2-gh*(.17+.22*b))*1.0); e = np.clip((31-r)/2, 0, 1); c = mix(c, C_['negro'], e); H = H*(1-e)
    for a in (.05, .95):
        for b in (.06, .94): c = mix(c, C_['acero']*.6, np.clip(8-np.hypot(X2-gw*a, Y2-gh*b), 0, 1))
    col[q] = c; rough[q] = .4; hgt[q] = H
    gx, gy, gw, gh = LAM; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); t = (Y2*10/gh) % 1; q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = C_['rejaleta']*np.where(t < .5, .75, .16)[..., None]; rough[q] = .7; hgt[q] = 4*(t < .5)
    gx, gy, gw, gh = VEN; X2, Y2 = np.meshgrid(np.arange(gw)-gw/2, np.arange(gh)-gh/2); r = np.hypot(X2, Y2); a = r % 13 < 4; q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = np.where((r > 98)[..., None], C_['cofre'], np.where(a[..., None], rgb('#4a4e50'), rgb('#101112'))); rough[q] = .65; hgt[q] = np.where(r > 98, 5, 3*a)
    # ---- rotulos de los costados, con el fondo del tono que tiene la pintura
    y0 = 2*PASO+int((Z1-3.0)*K); fondo = col[y0:y0+60, 1200:1500].reshape(-1, 3).mean(0)
    for k, (w, h, cl, *_) in ROTULOS.items():
        gx, gy, gw, gh = RECT[k]; a, b = np.meshgrid((np.arange(gw)+.5)/KT, h-(np.arange(gh)+.5)/KT); c = np.broadcast_to(fondo, (gh, gw, 3)).astype(np.float32).copy(); r_ = .30
        caja = lambda x0, x1, z0, z1: np.minimum(np.clip(np.minimum(a-x0, x1-a)*KT+.5, 0, 1), np.clip(np.minimum(b-z0, z1-b)*KT+.5, 0, 1)).astype(np.float32)
        if cl == 'logo': c = pinta_renfe(c, a-.01, b-.01, w-.02, h-.02)
        elif cl == 'ave': c = pinta_ave(c, a-.01, b-.035, w-.02, .105)
        elif cl == 'panel': c = mix(c, C_['negro'], .45*(caja(.004, w-.004, .004, h-.004)-caja(.012, w-.012, .012, h-.012))); c = mix(c, C_['negro'], caja(.07, .23, .15, .32)); c = mix(c, C_['ocre']*.6, caja(.095, .205, .20, .28))
        elif cl == 'mandos': c = mix(c, C_['negro'], .9*caja(.006, w-.006, .006, h-.006)); c = mix(c, C_['gris'], caja(.02, .07, .02, .07)); c = mix(c, C_['gris'], caja(.09, .14, .02, .07))
        elif cl == 'registro': c = mix(c, C_['negro'], .7*(caja(.004, w-.004, .004, h-.004)-caja(.011, w-.011, .011, h-.011))); c = mix(c, C_['ocre'], caja(.05, .08, .17, .22)); c = mix(c, C_['negro'], caja(.03, .10, .05, .10))
        else: c = np.broadcast_to(C_['faldon'], c.shape).copy(); c = pinta_texto(c, a-.01, b-.01, 'RENFE  100-010   200,15 m', 'n', .048, 'letra')
        col[gy:gy+gh, gx:gx+gw] = c; rough[gy:gy+gh, gx:gx+gw] = r_
    # ---- guardar
    hb = cv2.GaussianBlur(hgt, (0, 0), .8); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.6, b*1.6, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(SAL+'/T_100_Color.png', np.uint8(np.clip(col+rng.normal(0, .6, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_100_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1])
    cv2.imwrite(SAL+'/T_100_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (2048, 2048), interpolation=cv2.INTER_AREA)*255))
if __name__ == '__main__': main()
