"""Atlas 4096 de la Renfe 354-005 (color, normales y rugosidad/metal). Los dos costados y los dos extremos son iguales y comparten tiras."""
import os, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
N = 4096; K = 440                                   # px por metro en costados y testero
LM, Z0, Z1 = 9.28, .70, 2.76; HS = int((Z1-Z0)*K)   # dos tiras: mitad izquierda y mitad derecha de quien mira el costado; u se mide por el contorno de la caja
FY = 2*(HS+8); FW, FH = int(2.44*K), HS             # testero, proyectado
QX = FW+14; 
KF = 300; FAL = (QX, FY, int(7.36*KF), int(.80*KF))             # faldon central
KT = 150; TZ = {'techo': (QX, FAL[1]+FAL[3]+8, 1480, 420), 'bajo': (QX+1490, FAL[1]+FAL[3]+8, 1480, 420)}
EY = TZ['techo'][1]+428; PC = 66; PX, PY = QX, EY
REJ = (QX+620, EY, 330, 240); EST = (QX+960, EY, 240, 240); RAD = (QX+1210, EY, 760, 240); PAN = (QX+1980, EY, 420, 240)
PAL = {  # nombre: (hex, rugosidad, metal)
 'azul':('#23344b',.36,0),'crema':('#ddd3b6',.38,0),'negro':('#17181a',.6,0),'naranja':('#dd8420',.45,0),'bastidor':('#2b2c2e',.72,.1),'cofre':('#393b3d',.65,.1),'acero':('#8b8e90',.35,.9),'pulido':('#c3c5c6',.2,1),'disco':('#a9a7a2',.28,.95),
 'rueda':('#332c28',.72,.25),'muelle':('#34373a',.5,.3),'goma':('#111212',.85,0),'inox':('#c4c7c8',.28,.9),'aro':('#d9d9d2',.4,.1),'oxido':('#5b3a26',.8,.1),'rojo':('#a5221f',.4,0),'faldon':('#1e2c3f',.5,0),'polvo':('#4a4239',.85,.1),
 'interior':('#8e938c',.7,0),'mesa':('#3b4245',.6,0),'asiento':('#3a2a24',.85,0),'optica':('#d5dadc',.10,.9),'optroja':('#9c1414',.15,.1),'cable':('#0f1011',.6,0),'hierro':('#4d4741',.6,.5),'hollin':('#1a1917',.9,.1),'cortina':('#b9b49c',.8,0)}
names = list(PAL)
def sw(n): i = names.index(n); return ((PX+(i % 9)*PC+PC/2)/N, 1-(PY+(i//9)*PC+PC/2)/N)
def uv_lado(u, z, der): return (np.clip((u+(0 if der else LM))*K, 1, LM*K-1)/N, 1-(bool(der)*(HS+8)+np.clip((Z1-z)*K, 1, HS-1))/N)
def uv_frente(x, z): return (np.clip((x+1.22)*K, 1, FW-1)/N, 1-(FY+np.clip((Z1-z)*K, 1, FH-1))/N)          # x: hacia la derecha de quien mira
def uv_fal(u, v): return ((FAL[0]+np.clip((u+3.68)*KF, 1, FAL[2]-1))/N, 1-(FAL[1]+np.clip(v*KF, 1, FAL[3]-1))/N)          # v: recorrido hacia abajo
def uv_rect(R, a, b): return ((R[0]+3+a*(R[2]-6))/N, 1-(R[1]+3+(1-b)*(R[3]-6))/N)
def uv_zona(n, u, v):
    x, y, w, h = TZ[n]; esp = lambda t, L: min(abs(t) % (2*L), 2*L-abs(t) % (2*L)); return ((x+3+esp(u, (w-6)/KT)*KT)/N, 1-(y+3+esp(v, (h-6)/KT)*KT)/N)
# ---- huecos y rotulos, medidos en el plano y las fotos del album de Renfe (distancias al centro)
ALTAS = (.515, 1.445, 2.48, 3.51, 4.55, 5.60, 6.635); BAJAS = (.515, 1.445, 6.635); ZA, ZBJ = (2.055, 2.66), (1.39, 2.01)
CIN_Z = (1.45, 1.73); BANDA = (1.73, 2.06); SILL = 1.29
def alto_crema(a):
    """borde superior de la franja crema de abajo, con sus escalones en S"""
    s = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1)); return 1.285+.17*(s((a-1.93)/.30)-s((a-5.25)/.45)+s((a-8.05)/.40))

def main():
    rng = np.random.default_rng(9); rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)
    def ruido(h, w, sx, sy, seed):
        q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]; C = {k: rgb(v[0]) for k, v in PAL.items()}; AZ, CR, NA, SU = C['azul'], C['crema'], C['naranja'], rgb('#5a4c3a'); T_ = lambda c: tuple(int(v) for v in c); LE = (214, 208, 188)
    col = np.zeros((N, N, 3), np.float32)+AZ; rough = np.full((N, N), .45, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32); LB = '/usr/share/fonts/truetype/liberation/Liberation'
    def texto(im, x, base, t, h, fill, k=K, an=1., b='Sans-Bold', centro=False):
        f = ImageFont.truetype(f'{LB}{b}.ttf', max(6, int(h*k*1.45))); w = int(f.getlength(t))+10; m = Image.new('L', (w, int(h*k*2.4)), 0); ImageDraw.Draw(m).text((2, h*k*1.7), t, font=f, fill=255, anchor='ls'); m = m.resize((max(1, int(w*an)), m.height), Image.LANCZOS)
        x = x-m.width/2 if centro else x; im.paste(Image.new('RGB', m.size, T_(fill)), (int(x), int(base-h*k*1.7)), m); return m.width
    def poli(im, P, fill, q=4):
        """poligono suavizado"""
        P = np.float32(P); a = np.floor(P.min(0)).astype(int)-2; b = np.ceil(P.max(0)).astype(int)+2; m = np.zeros(((b[1]-a[1])*q, (b[0]-a[0])*q), np.uint8); cv2.fillPoly(m, [np.int32((P-a)*q)], 255); im.paste(Image.new('RGB', (b[0]-a[0], b[1]-a[1]), T_(fill)), (int(a[0]), int(a[1])), Image.fromarray(cv2.resize(m, (b[0]-a[0], b[1]-a[1]), interpolation=cv2.INTER_AREA)))
    def simbolo(im, x, y, a, fill):
        """las dos flechas enfrentadas de la Renfe de los ochenta, a = ancho en px"""
        for s in (1, -1): poli(im, [(x+s*a*u, y+s*a*v) for u, v in ((-.52, -.035), (-.47, -.215), (-.14, -.215), (-.30, -.42), (-.09, -.50), (.52, -.035))], fill)
    def talgo(im, x, base, ancho, fill):
        """rotulo 'Talgo' a pluma, inclinado y cuesta arriba; parecido al de las fotos"""
        q = 6; w = int(ancho*1.25*q); m = np.zeros((int(ancho*1.1*q), w), np.uint8); e = ancho*q/5.0
        def tr(P, g): p = np.float32([((X+.36*(Y+.2))*e+e*.5, m.shape[0]-(Y+.42*X+1.35)*e) for X, Y in P]); [cv2.line(m, tuple(np.int32(a*16)), tuple(np.int32(b*16)), 255, max(1, int(e*g_*1.3)), cv2.LINE_AA, 4) for a, b, g_ in zip(p, p[1:], g if hasattr(g, '__len__') else [g]*len(p))]
        arc = lambda cx, cy, rx, ry, a0, a1, n=12: [(cx+rx*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+ry*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
        tr([(-.25, 1.18), (0, 1.42), (.6, 1.40), (1.25, 1.34), (1.75, 1.52)], [.07, .12, .13, .09]); tr([(.62, 1.40), (.52, .7), (.40, -.02), (.18, -.25)], [.17, .19, .12])          # T
        tr(arc(1.42, .33, .30, .34, 50, 340), .11); tr([(1.70, .66), (1.68, .10), (1.80, 0), (2.02, .20)], [.13, .12, .08])          # a
        tr([(2.02, .20), (2.36, 1.15), (2.30, 1.42), (2.14, 1.20), (2.10, .20), (2.22, 0), (2.44, .20)], [.08, .08, .08, .13, .13, .08])          # l
        tr(arc(2.80, .33, .28, .33, 50, 345), .11); tr([(3.06, .66), (3.02, -.35), (2.80, -.72), (2.45, -.66), (2.62, -.40), (3.30, .15)], [.13, .13, .10, .07, .07]); tr(arc(3.70, .33, .30, .34, 0, 360, 18), .12); tr([(3.72, .67), (3.95, .55), (4.20, .64)], .07)          # g, o
        m = cv2.resize(m, (m.shape[1]//q, m.shape[0]//q), interpolation=cv2.INTER_AREA); r = np.where(m.max(1) > 40)[0]; m = m[r[0]:r[-1]+1]; im.paste(Image.new('RGB', m.shape[::-1], T_(fill)), (int(x), int(base-m.shape[0])), Image.fromarray(m))
    aa = lambda d: np.clip(d*K+.5, 0, 1); W = int(LM*K)
    def cap(A, Z, a0, a1, z0, z1, r0, r1):
        """rectangulo con el extremo a0 (r0) y el a1 (r1) redondeados"""
        c = (z0+z1)/2; h = (z1-z0)/2
        def esq(d, r): return np.where(d < r, r-np.hypot(np.maximum(r-d, 0), np.maximum(np.abs(Z-c)-(h-r), 0)), 9) if r > 0 else d
        return np.minimum(np.minimum(aa(h-np.abs(Z-c)), aa(np.minimum(A-a0, a1-A))), np.minimum(aa(esq(A-a0, r0)), aa(esq(a1-A, r1))))
    # ---- costados: tira 0 = mitad izquierda, 1 = mitad derecha
    for der in (0, 1):
        o = der*(HS+8); u = (np.arange(W)+.5)/K-(0 if der else LM); z = Z1-(np.arange(HS+8)+.5)/K; U, Z = np.meshgrid(u.astype(np.float32), z.astype(np.float32)); X = lambda q: (q+(0 if der else LM))*K; Q = lambda q: (Z1-q)*K; A = np.abs(U); sg = 1 if der else -1
        m = np.maximum(aa(alto_crema(A)-Z), np.maximum(cap(A, Z, 8.17, 99, *BANDA, .160, 0), cap(A, Z, 1.965, 5.53, 1.705, 2.015, .02, .150))); c = mix(np.broadcast_to(AZ, U.shape+(3,)), CR, m); H = np.zeros(U.shape, np.float32)
        st = ruido(HS+8, W, 3, 90, 10+der); n = ruido(HS+8, W, 70, 50, 20+der); f = ruido(HS+8, W, 4, 4, 30+der)
        def linea(a, b, w=2, v=-1.): cv2.line(H, (int(X(sg*a[0])*8), int(Q(a[1])*8)), (int(X(sg*b[0])*8), int(Q(b[1])*8)), v, w, cv2.LINE_AA, 3)
        def caja_r(a0, a1, z0, z1, r, v=-1., w=2):
            P = []
            for cx, cz, t0 in ((a1-r, z1-r, 0), (a0+r, z1-r, 90), (a0+r, z0+r, 180), (a1-r, z0+r, 270)): P += [(X(sg*(cx+r*math.cos(math.radians(t0+15*i))))*8, Q(cz+r*math.sin(math.radians(t0+15*i)))*8) for i in range(7)]
            cv2.polylines(H, [np.int32(P)], True, v, w, cv2.LINE_AA, 3)
        linea((0, SILL), (9.2, SILL), 2, -.6)
        for a in ALTAS: caja_r(a-.42, a+.42, *ZA, .01)
        for a in BAJAS: caja_r(a-.42, a+.42, *ZBJ, .01)
        caja_r(5.20, 6.0, 1.41, 2.0, .06, -.8); caja_r(2.05, 2.37, 1.30, 1.64, .03, -.9); caja_r(7.44, 8.02, 1.38, 2.72+.1, .06, -1.6, 4); caja_r(8.58, 8.86, 1.105, 1.275, .025, -1., 3); linea((8.60, 1.10), (8.84, 1.10), 5, 1.)
        for a in (.98, 4.03): caja_r(a-.035, a+.035, 1.09, 1.22, .015, -.8)
        for a in np.arange(.2, 9.0, .30): cv2.circle(H, (int(X(sg*a)), int(Q(1.265))), 2, .8, -1, cv2.LINE_AA)
        for a, z_ in ((5.37, 1.86), (2.05, 1.86)): c[(A-a)**2+(Z-z_)**2 < .036**2] = (26, 28, 32); H[(A-a)**2+(Z-z_)**2 < .036**2] = -3
        c *= (1-.42*np.clip(-H, 0, 1))[..., None]; bajo = np.clip((1.45-Z)/.7, 0, 1)**1.4; clar = m*.6+.4
        su = np.clip(.025+.020*n+.018*st+.13*bajo*(1+.35*st+.2*n)+.05*np.exp(-((Z-2.03)/.05)**2)*(1+st)*(A < 7), 0, .5)*clar; c = mix(c, SU, su); c *= (1+.010*f)[..., None]; ro = .34+.02*n+.25*su
        im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); d = ImageDraw.Draw(im); G_ = (58, 60, 60)
        x0 = -5.99 if not der else 5.45; talgo(im, X(x0)-12, Q(1.47), .50*K, LE)
        ab = lambda a, L: X(sg*a)-(0 if der else L*K)          # borde izquierdo de un rotulo que ocupa de a a a+L contando desde el centro
        texto(im, X(sg*7.77), Q(1.50), '1' if not der else '2', .095, LE, an=.8, centro=True); simbolo(im, X(sg*8.33), Q(1.895), .125*K, NA)
        a, L = 8.20, .46; x = ab(a, L); y = Q(1.675); d.rectangle((x, y, x+L*K, y+.17*K), outline=T_(NA), width=2); [texto(im, x+7, y+(.040+.038*i)*K, t, .020, NA, an=.8) for i, t in enumerate(('PESO EN SERVICIO', 'FRENO AUT. EN SERVICIO', 'FRENO AUT. REMOLCADA', 'FRENO MANO MAXIMO'))]; [texto(im, x+L*K-32, y+(.040+.038*i)*K, t, .020, NA, an=.8) for i, t in enumerate(('80 t', '96 t', '72 t', '24 t'))]
        cx, cy = X(sg*8.95), Q(1.59); r = .125*K; poli(im, [(cx-r*.78, cy), (cx, cy-r), (cx+r*.78, cy), (cx, cy+r)], NA); poli(im, [(cx-r*.60, cy), (cx-r*.42, cy-r*.25), (cx-r*.28, cy-r*.42), (cx+r*.28, cy-r*.42), (cx+r*.42, cy-r*.25), (cx+r*.60, cy), (cx+r*.42, cy+r*.25), (cx+r*.28, cy+r*.42), (cx-r*.28, cy+r*.42), (cx-r*.42, cy+r*.25)], AZ); texto(im, cx, cy+r*.24, '180', .056, NA, an=.70, centro=True)
        x = ab(4.62, .30); d.rectangle((x, Q(1.425), x+.30*K, Q(1.325)), outline=G_, width=2); d.line((x+.21*K, Q(1.425), x+.21*K, Q(1.325)), fill=G_, width=2); [texto(im, x+6, Q(1.385-.035*i), t, .018, G_) for i, t in enumerate(('FRENO DE AIRE', 'KE-R-A D'))]; texto(im, x+.225*K, Q(1.36), '80 t', .018, G_)
        texto(im, X(sg*4.72), Q(1.10), 'AGUA', .034, G_, centro=True); y = Q(1.11); x = X(sg*5.10); d.polygon([(x-13, y-6), (x+13, y-6), (x, y+9)], fill=G_); x = X(sg*5.52); texto(im, x, y+6, '120', .034, G_, centro=True); [(d.line((x+s*28, y-2, x+s*50, y-2), fill=G_, width=2), d.polygon([(x+s*28, y-2), (x+s*38, y-8), (x+s*38, y+4)], fill=G_)) for s in (1, -1)]
        if not der: x = X(-2.75); d.rectangle((x, Q(1.19), x+.62*K, Q(1.06)), outline=G_, width=2); texto(im, x+8, Q(1.145), 'RENFE  354-005-1', .030, G_); texto(im, x+8, Q(1.09), '19,92 m    80 t    180 km/h', .024, G_)
        simbolo(im, X(sg*6.55), Q(1.14), .085*K, NA)
        q = (slice(o, o+HS+8), slice(0, W)); col[q], rough[q], hgt[q] = np.asarray(im, np.float32), ro, H+.10*n
    # ---- testero
    x = (np.arange(FW)+.5)/K-1.22; z = Z1-(np.arange(FH)+.5)/K; Xf, Zf = np.meshgrid(x.astype(np.float32), z.astype(np.float32)); A = np.abs(Xf); n = ruido(FH, FW, 50, 50, 42); st = ruido(FH, FW, 3, 70, 41); q_ = lambda x, z: (int((x+1.22)*K), int((Z1-z)*K)); H = np.zeros(Xf.shape, np.float32)
    m = np.maximum(aa(CIN_Z[0]-Zf), np.minimum(aa(Zf-BANDA[0]), aa(BANDA[1]-Zf))); c = mix(np.broadcast_to(AZ, Xf.shape+(3,)), CR, m)
    for a, b in (((-.30, 1.32), (.30, 1.32)), ((-.30, 1.32), (-.30, 2.76)), ((.30, 1.32), (.30, 2.76)), ((-1.2, 1.24), (1.2, 1.24))): cv2.line(H, q_(*a), q_(*b), -1.2, 3 if a[1] != 1.24 else 2, cv2.LINE_AA)
    for a in np.arange(-1.1, 1.15, .22): cv2.circle(H, q_(a, 1.215), 3, 1., -1, cv2.LINE_AA)
    for i in range(8): cv2.line(H, q_(.99+.027*i, 1.295), q_(.99+.027*i, 1.415), -3., 5, cv2.LINE_AA)
    c *= (1-.55*np.clip(-H, 0, 1.5)/1.5)[..., None]; su = np.clip(.03+.022*n+.02*st+.13*np.clip((1.25-Zf)/.45, 0, 1)*(1+.4*st), 0, .5); c = mix(c, SU, su); im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); d = ImageDraw.Draw(im)
    texto(im, q_(0, 0)[0], q_(0, 1.795)[1], '354-005-1', .105, NA, an=.80, b='Sans-Regular', centro=True); a, b = q_(-.285, 1.772); d.rectangle((a, b, a+.475*K, b+4), fill=T_(NA))
    med = lambda t, k: ImageFont.truetype(LB+'Sans-Bold.ttf', max(6, int(k*K*1.45))).getlength(t)*.90; T3 = (('VIRGEN', .104), ('DEL', .050), ('PILAR', .104)); a = q_(0, 0)[0]-(sum(med(t, k) for t, k in T3)+2*.034*K)/2          # el nombre va pintado en la franja azul
    for t, k in T3: texto(im, a, q_(0, 1.540)[1], t, k, (226, 224, 212), an=.90); a += med(t, k)+.034*K
    r_ = np.random.default_rng(3); [d.ellipse((x_-t, y_-t, x_+t, y_+t), fill=(84, 66, 48)) for x_, y_, t in zip(r_.uniform(0, FW, 260), r_.uniform(.05*FH, .75*FH, 260), r_.choice([.7, 1, 1.5], 260))]          # mosquitos
    q = (slice(FY, FY+FH), slice(0, FW)); col[q], rough[q], hgt[q] = np.asarray(im, np.float32), .34+.03*n+.25*su, H
    # ---- faldon central, con el simbolo naranja
    gx, gy, w, h = FAL; n = ruido(h, w, 50, 30, 46); st = ruido(h, w, 3, 50, 47); u = (np.arange(w)+.5)/KF-3.68; v = (np.arange(h)+.5)/KF; U, Vv = np.meshgrid(u, v); H = np.zeros((h, w), np.float32); px = lambda a, b: (int((a+3.68)*KF), int(b*KF))
    [cv2.line(H, px(a, 0), px(a, .56), -1.2, 3) for a in (-2.58, -.26, .83, 2.61)]; cv2.line(H, px(-2.58, .56), px(2.61, .56), -1.2, 3); [cv2.circle(H, px(a, b), 14, -1., 3, cv2.LINE_AA) for a, b in ((-2.28, .16), (-1.24, .16), (-.86, .38))]
    for a in (1.05, 1.5, 1.95, 2.38): cv2.rectangle(H, px(a-.05, .33), px(a+.05, .37), -2.5, -1)
    su = np.clip(.12+.05*n+.05*st+.30*np.clip(Vv/.75, 0, 1)**1.5*(1+.3*st), 0, .65); c = mix(np.broadcast_to(C['faldon']*1.12, (h, w, 3)), rgb('#5d5446'), su)*(1-.45*np.clip(-H, 0, 1.2))[..., None]; im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); a, b = px(.28, .27); simbolo(im, a, b, .36*KF, NA*.93)
    q = (slice(gy, gy+h), slice(gx, gx+w)); col[q], rough[q], hgt[q] = np.asarray(im, np.float32), .42+.3*su, H
    # ---- techo y faldones, que se repiten en espejo
    for i, (k, a, b, g) in enumerate((('techo', C['azul'], '#5c5a55', .10), ('bajo', C['faldon']*1.1, '#5d5446', .20))):
        gx, gy, w, h = TZ[k]; n = ruido(h, w, 40, 30, 51+i); f = ruido(h, w, 5, 5, 61+i); st = ruido(h, w, 5, 60, 71+i); q = (slice(gy, gy+h), slice(gx, gx+w)); col[q] = mix(np.broadcast_to(a, (h, w, 3)), rgb(b), np.clip(g+(.045, .07)[i]*n+(.012, .02)[i]*f+(.030, .05)[i]*st, 0, .9)); rough[q] = (.40, .55)[i]+.03*n; hgt[q] = (.02, .06)[i]*f
    # ---- paleta, rejilla lejana, chapa estriada, radiadores y pupitre
    for i, k in enumerate(names): hx, r_, m_ = PAL[k]; q = (slice(PY+(i//9)*PC, PY+(i//9+1)*PC), slice(PX+(i % 9)*PC, PX+(i % 9+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_; hgt[q] = 0
    gx, gy, gw, gh = REJ; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); t = (X2*9/gw) % 1; b = (np.minimum(X2, gw-X2) < 10) | (np.minimum(Y2, gh-Y2) < 10); q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = AZ*np.where(b, .9, np.where(t < .55, .55+.75*t, .30))[..., None]; rough[q] = .5; hgt[q] = np.where(b, 4, 5*np.where(t < .55, t, 0))
    gx, gy, gw, gh = EST; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); b = ((X2 % 16) < 4) | ((Y2 % 16) < 4); q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = np.where(b[..., None], rgb('#4a4b4c'), rgb('#121214')); rough[q] = .7; hgt[q] = b*2.5
    gx, gy, gw, gh = RAD; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); t = (Y2 % 12)/12; b = np.minimum(X2 % 190, 190-X2 % 190) < 6; q = (slice(gy, gy+gh), slice(gx, gx+gw)); n = ruido(gh, gw, 40, 30, 83); col[q] = np.where(b[..., None], rgb('#2a3442'), rgb('#33363a')*(.35+.75*np.clip(t*1.4, 0, 1)*(t < .72))[..., None]*(1+.10*n)[..., None]); rough[q] = .7; hgt[q] = np.where(b, 5, 4*t)
    gx, gy, gw, gh = PAN; im = Image.new('RGB', (gw, gh), T_(C['mesa'])); d = ImageDraw.Draw(im); [(d.ellipse((40+88*i, 24, 110+88*i, 94), fill=(18, 19, 20), outline=(150, 152, 150), width=4), d.line((75+88*i, 59, 75+88*i+22*math.cos(i*1.3+3.6), 59+22*math.sin(i*1.3+3.6)), fill=(230, 230, 220), width=3)) for i in range(4)]
    for i in range(11): d.ellipse((30+34*i, 130, 50+34*i, 150), fill=((190, 40, 30), (214, 170, 40), (60, 130, 70), (210, 210, 200))[i % 4])
    d.rectangle((30, 176, 200, 214), fill=(26, 28, 29)); d.rectangle((230, 176, 390, 214), fill=(26, 28, 29)); col[gy:gy+gh, gx:gx+gw] = np.asarray(im, np.float32); rough[gy:gy+gh, gx:gx+gw] = .5; hgt[gy:gy+gh, gx:gx+gw] = 0
    # ---- guardar
    hb = cv2.GaussianBlur(hgt, (0, 0), .8); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.6, b*1.6, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(SAL+'/T_354_Color.png', np.uint8(np.clip(col+rng.normal(0, .8, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_354_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1])
    cv2.imwrite(SAL+'/T_354_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (2048, 2048), interpolation=cv2.INTER_AREA)*255))
if __name__ == '__main__': main()
