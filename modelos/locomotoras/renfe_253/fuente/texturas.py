"""Atlas 4096 de la Renfe 253-094 (color, normales y rugosidad/metal). Los dos costados son iguales y comparten tiras."""
import os, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
N = 4096; K = 440                                   # px por metro en costados, testero y chaflan
LM, Z0, Z1 = 8.90, .76, 3.31; HS = int((Z1-Z0)*K)   # dos tiras: mitad izquierda y mitad derecha de quien mira el costado
FY = 2*(HS+8); FW, FH = int(2.16*K), int(3.42*K)    # testero desarrollado: x por recorrido del perfil
CX, CW = FW+12, int(.74*K)                          # chaflan de la esquina, al lado
QX = CX+CW+12; KQ = 440
CUB = (QX, FY, int(6.12*KQ), int(.72*KQ)); KT = 150; TZ = {'techo': (QX, FY+CUB[3]+10, 1300, 300), 'blanco': (QX+1310, FY+CUB[3]+10, 1300, 300)}
EY = FY+CUB[3]+320; PC = 66; PX, PY = QX, EY
CIF = {'1': (QX+660, EY, 90, 130), '2': (QX+760, EY, 90, 130)}; EST = (QX+860, EY, 240, 240); AIRE = (QX+1110, EY, 560, 240); REJ = (QX+1680, EY, 560, 240); FAR = (QX+2250, EY, 420, 240)
PAL = {  # nombre: (hex, rugosidad, metal)
 'blanco':('#e4e4e0',.34,0),'gris':('#454a4f',.38,.05),'negro':('#17181a',.6,0),'purpura':('#84206c',.35,0),'cubierta':('#5d6a7b',.45,.1),'bastidor':('#2d2e2f',.72,.1),'cofre':('#3a3c3d',.65,.1),'acero':('#8b8e90',.35,.9),'pulido':('#c3c5c6',.2,1),
 'rueda':('#38302b',.72,.25),'muelle':('#34373a',.5,.3),'goma':('#111212',.85,0),'inox':('#b7babb',.3,.9),'oxido':('#5b3a26',.8,.1),'aislador':('#5a2418',.25,0),'carbon':('#1c1c1d',.5,.2),'amarillo':('#d8a414',.5,0),'azul':('#1c5fa8',.5,0),
 'interior':('#8b8e8a',.7,0),'mesa':('#34393b',.6,0),'asiento':('#26303c',.85,0),'optica':('#d5dadc',.10,.9),'optroja':('#9c1414',.15,.1),'cable':('#0f1011',.6,0),'polvo':('#4a4239',.85,.1),'hierro':('#4d4741',.6,.5),'rojo':('#4b4a47',.6,.4),'faldon':('#3d4043',.5,.1),'clima':('#8f7552',.8,.1),'cortina':('#c8ccc8',.8,0)}
names = list(PAL)
def sw(n): i = names.index(n); return ((PX+(i % 9)*PC+PC/2)/N, 1-(PY+(i//9)*PC+PC/2)/N)
def uv_lado(u, z, der): return (np.clip((u+(0 if der else LM))*K, 1, LM*K-1)/N, 1-(bool(der)*(HS+8)+np.clip((Z1-z)*K, 1, HS-1))/N)
def uv_frente(x, s): return (np.clip((x+1.08)*K, 1, FW-1)/N, 1-(FY+np.clip(s*K, 1, FH-1))/N)          # x: hacia la derecha de quien mira; s: recorrido desde el techo
def uv_cham(a, s): return ((CX+np.clip(a*K, 1, CW-1))/N, 1-(FY+np.clip(s*K, 1, FH-1))/N)              # a: desde la arista del testero
def uv_cub(u, v): return ((CUB[0]+np.clip(u*KQ, 1, CUB[2]-1))/N, 1-(CUB[1]+np.clip((.70-v)*KQ, 1, CUB[3]-1))/N)          # u: desde el centro; v: hacia arriba
def uv_rect(R, a, b): return ((R[0]+3+a*(R[2]-6))/N, 1-(R[1]+3+(1-b)*(R[3]-6))/N)
def uv_zona(n, u, v):
    x, y, w, h = TZ[n]; esp = lambda t, L: min(abs(t) % (2*L), 2*L-abs(t) % (2*L)); return ((x+3+esp(u, (w-6)/KT)*KT)/N, 1-(y+3+esp(v, (h-6)/KT)*KT)/N)
# ---- perfil del testero (y, z) y su recorrido, medidos en el alzado de la E 483
PERF = [(7.93, 3.715), (8.03, 3.69), (8.09, 3.655), (8.16, 3.605), (8.225, 3.535), (8.33, 3.395), (8.455, 3.20), (8.555, 3.0), (8.655, 2.8), (8.745, 2.6), (8.825, 2.4), (8.90, 2.2), (8.96, 2.0), (8.99, 1.9), (9.005, 1.8), (9.01, 1.7), (9.01, 1.355)]
_s = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(PERF, PERF[1:])])]); _z = np.array([p[1] for p in PERF])
S_ = lambda z: float(np.interp(-z, -_z, _s))
FRANJA = (1.465, 1.66); ZG = 1.365; VID = (2.62, 3.40); PANEL = 2.16

def renfe(h):
    """rotulo 'renfe' a trazos; h = altura de la x en px. Devuelve mascara y posicion de la linea de base"""
    q = 4; H = h*q; g = H*.235; im = np.zeros((int(H*2.6), int(H*7.4)), np.uint8); bx, by = H*.25, H*1.75
    def tr(ps, w=1.):
        p = np.float32([(bx+x*H*1.16+y*H*.13, by-y*H) for x, y in ps]); cv2.polylines(im, [np.int32(p*16)], False, 255, max(1, int(g*w)), cv2.LINE_AA, 4)
    def arco(cx, cy, rx, ry, a0, a1, n=14): return [(cx+rx*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+ry*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
    def e(x): tr([(x+.09, .47), (x+.62, .47)]+arco(x+.40, .56, .26, .34, -10, 180)[1:]+[(x+.14, .42)]+arco(x+.44, .40, .30, .31, 180, 285))
    tr([(.30, .08), (.30, .90)]); tr([(.30, .55)]+arco(.62, .53, .32, .38, 170, 78)); e(.92)
    tr([(1.95, .08), (1.95, .90)]); tr([(1.95, .55)]+arco(2.25, .60, .30, .31, 160, 15)+[(2.55, .08)])
    tr(arco(2.92, -.30, .26, .26, 250, 350)+[(3.20, .2), (3.24, 1.2)]+arco(3.56, 1.25, .32, .38, 180, 80)); tr([(2.98, .86), (3.52, .86)], .85); e(3.72)
    c = np.where(im.max(0) > 40)[0]; r = np.where(im.max(1) > 40)[0]; im = im[r[0]:r[-1]+1, c[0]:c[-1]+1]; return cv2.resize(im, (im.shape[1]//q, im.shape[0]//q), interpolation=cv2.INTER_AREA), (by-r[0])/q

def main():
    rng = np.random.default_rng(9); rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)
    def ruido(h, w, sx, sy, seed):
        q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]; C = {k: rgb(v[0]) for k, v in PAL.items()}; BL, GR, PU, SU = C['blanco'], C['gris'], C['purpura'], rgb('#5a4c3a'); T_ = lambda c: tuple(int(v) for v in c)
    col = np.zeros((N, N, 3), np.float32)+BL; rough = np.full((N, N), .45, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32)
    def texto(im, x, base, t, h, fill, k=K, an=1., b='Sans-Bold', centro=False):
        f = ImageFont.truetype(f'/usr/share/fonts/truetype/liberation/Liberation{b}.ttf', max(6, int(h*k*1.45))); w = int(f.getlength(t))+10; m = Image.new('L', (w, int(h*k*2.4)), 0); ImageDraw.Draw(m).text((2, h*k*1.7), t, font=f, fill=255, anchor='ls'); m = m.resize((max(1, int(w*an)), m.height), Image.LANCZOS)
        x = x-m.width/2 if centro else x; im.paste(Image.new('RGB', m.size, T_(fill)), (int(x), int(base-h*k*1.7)), m); return m.width
    def marca(im, x, base, ancho, fill):
        """'renfe' con el ancho dado en px y la base en (x, base)"""
        m, b = renfe(100); e = ancho/m.shape[1]; m = cv2.resize(m, (int(ancho), int(m.shape[0]*e)), interpolation=cv2.INTER_AREA); im.paste(Image.new('RGB', m.shape[::-1], T_(fill)), (int(x), int(base-b*e)), Image.fromarray(m))
    def merca(im, x, base, ancho, h, fill, k=K):
        f = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Italic.ttf' if os.path.exists('/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Italic.ttf') else '/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf', int(h*k*1.45)*2); w = int(f.getlength('Mercancías'))+16; m = Image.new('L', (w, int(h*k*4.4)), 0); ImageDraw.Draw(m).text((4, h*k*3.4), 'Mercancías', font=f, fill=255, anchor='ls')
        m = m.resize((int(ancho), int(h*k*2.2)), Image.LANCZOS); im.paste(Image.new('RGB', m.size, T_(fill)), (int(x), int(base-h*k*1.7)), m)
    aa = lambda d: np.clip(d*K+.5, 0, 1); W = int(LM*K)
    # ---- costados: tira 0 = mitad izquierda, 1 = mitad derecha
    for der in (0, 1):
        o = der*(HS+8); u = (np.arange(W)+.5)/K-(0 if der else LM); z = Z1-(np.arange(HS+8)+.5)/K; U, Z = np.meshgrid(u.astype(np.float32), z.astype(np.float32)); X = lambda q: (q+(0 if der else LM))*K; Q = lambda q: (Z1-q)*K; A = np.abs(U); sg = 1 if der else -1
        rail = np.maximum(aa(.105-np.abs(A-6.31)), aa(.105-np.abs(A-7.18))); bla = np.maximum(aa(Z-3.11), np.minimum(aa(A-6.10), np.maximum(aa(Z-ZG), rail*aa(Z-1.24)))); c = mix(np.broadcast_to(GR, U.shape+(3,)), BL, bla)
        c = mix(c, PU, np.minimum(np.minimum(aa(Z-FRANJA[0]), aa(FRANJA[1]-Z)), aa(A-7.27)))
        st = ruido(HS+8, W, 3, 100, 10+der); m = ruido(HS+8, W, 70, 50, 20+der); f = ruido(HS+8, W, 4, 4, 30+der); H = np.zeros(U.shape, np.float32)
        def linea(a, b, w=2, v=-1.): cv2.line(H, (int(X(a[0])*8), int(Q(a[1])*8)), (int(X(b[0])*8), int(Q(b[1])*8)), v, w, cv2.LINE_AA, 3)
        linea((-6.1, 1.53), (6.1, 1.53), 2, -.6); linea((sg*6.1, .95), (sg*6.1, 3.3), 3, -1.); linea((sg*6.1, ZG), (sg*8.5, ZG), 2, -.8); linea((sg*7.86, .76), (sg*7.86, ZG), 2, -.8); linea((-6.1, 3.27), (6.1, 3.27), 3, -.8)
        def caja_r(a0, a1, z0, z1, r, v, w):
            P = []
            for cx, cz, t0 in ((a1-r, z1-r, 0), (a0+r, z1-r, 90), (a0+r, z0+r, 180), (a1-r, z0+r, 270)): P += [(X(sg*(cx+r*math.cos(math.radians(t0+15*i))))*8, Q(cz+r*math.sin(math.radians(t0+15*i)))*8) for i in range(7)]
            cv2.polylines(H, [np.int32(P)], True, v, w, cv2.LINE_AA, 3)
        caja_r(6.41, 7.07, 1.565, 3.245, .10, -1.2, 4)                      # puerta
        c *= (1-.45*np.clip(-H, 0, 1))[..., None]
        bajo = np.clip((1.75-Z)/.9, 0, 1)**1.4; su = np.clip(.03+.022*m+.020*st+.17*bajo*(1+.35*st+.2*m)+.05*np.exp(-((Z-3.2)/.08)**2)*(1+st)+.05*np.clip((A-6.1)*2, 0, 1)*np.exp(-((Z-1.42)/.06)**2)*(1+.6*st), 0, .5); c = mix(c, SU, su); c *= (1+.010*f)[..., None]; ro = .36+.02*m+.25*su
        im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); d = ImageDraw.Draw(im); LE = (222, 223, 220)
        marca(im, X(-1.81), Q(2.345), 2.22*K, LE); merca(im, X(-.31), Q(1.675), 2.30*K, .345, LE); texto(im, X(-.535), Q(1.17), '95.71.0253.094-7', .085, LE, an=.86, b='SansNarrow-Bold' if os.path.exists('/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Bold.ttf') else 'Sans-Bold')
        x0 = -8.33 if not der else 7.34; marca(im, X(x0), Q(2.13), .50*K, PU); merca(im, X(x0+.37), Q(1.985), .52*K, .075, (120, 122, 126))
        if not der:
            d.rectangle((X(-5.68), Q(1.34), X(-5.50), Q(1.18)), outline=LE, width=2); texto(im, X(-5.59), Q(1.225), '140', .065, LE, an=.8, centro=True); d.rectangle((X(-3.95), Q(1.32), X(-3.70), Q(1.20)), fill=(58, 48, 42)); texto(im, X(-3.05), Q(1.275), '18,90 m', .032, LE); texto(im, X(-3.05), Q(1.215), '10,44 m', .032, LE); d.rectangle((X(-7.05), Q(1.01), X(-6.84), Q(.93+.01)), outline=LE); texto(im, X(-7.03), Q(.952), 'R 100 m', .036, LE, an=.8)
            [texto(im, X(-3.62), Q(1.285-.045*i), t, .018, LE) for i, t in enumerate(('Renfe Mercancías', 'Serie 253'))]
        else:
            d.rectangle((X(3.62), Q(1.315), X(4.05), Q(1.245)), outline=LE, width=2); texto(im, X(3.64), Q(1.26), 'REV', .036, LE); [d.line((X(a), Q(1.315), X(a), Q(1.245)), fill=LE, width=1) for a in (3.76, 3.90)]; texto(im, X(4.24), Q(1.262), 'KE-GPR-E mZ', .034, LE, an=.85); q = (X(4.19), Q(1.28)); d.polygon([(q[0]-15, q[1]), (q[0], q[1]-15), (q[0]+15, q[1]), (q[0], q[1]+15)], outline=(214, 160, 40), width=2); q = X(4.60), Q(1.28); d.ellipse((q[0]-15, q[1]-15, q[0]+15, q[1]+15), outline=(214, 160, 40), width=2)
            for i, (a, b) in enumerate((('R', '134 t'), ('P', '93 t'), ('G', '76 t'), ('', '46 t'))): texto(im, X(5.04), Q(1.30-.05*i), a, .028, LE) if a else None; texto(im, X(5.17), Q(1.30-.05*i), b, .028, LE)
            texto(im, X(4.92), Q(1.22), '88 t', .028, LE)
            x, y = X(8.45), Q(.95); d.polygon([(x-.155*K, y), (x+.155*K, y), (x, y-.27*K)], fill=(222, 176, 30), outline=(20, 20, 20), width=4); d.line((x-20, y-22, x+4, y-60, x+18, y-38), fill=(20, 20, 20), width=7)
        for a in (-7.7, -6.45, -5.22, -3.92, -2.6, -1.15, -.95, .35, 1.2, 2.6, 3.92, 5.22, 6.45, 7.7):          # recuadros blancos de apoyo y revision
            if (a > 0) == bool(der): d.rectangle((X(a)-9, Q(1.035), X(a)+9, Q(.985)), fill=LE)
        for a in (-5.85, -4.55, 4.55, 5.85):
            if (a > 0) == bool(der): x, y = X(a), Q(1.0); d.polygon([(x-14, y-14), (x+14, y-14), (x, y+4)], fill=LE)
        q = (slice(o, o+HS+8), slice(0, W)); col[q], rough[q], hgt[q] = np.asarray(im, np.float32), ro, H+.15*m
    # ---- testero desarrollado y chaflan
    x = (np.arange(FW)+.5)/K-1.08; s = (np.arange(FH)+.5)/K; Xf, Sf = np.meshgrid(x.astype(np.float32), s.astype(np.float32)); A = np.abs(Xf); m = ruido(FH, FW, 50, 50, 42); st = ruido(FH, FW, 3, 70, 41)
    en = lambda za, zb: np.minimum(aa(Sf-S_(za)), aa(S_(zb)-Sf)); NG = rgb('#1b1c22'); c = np.broadcast_to(BL, Xf.shape+(3,)).copy()
    c = mix(c, rgb('#474b54'), en(2.58, PANEL)); c = mix(c, NG, en(3.43, 2.56)); lin = .30+(Sf-S_(3.655))*.28; c = mix(c, NG, np.minimum(en(3.655, 3.42), aa(lin-A))); c = mix(c, NG, np.minimum(en(3.66, PANEL), aa(A-1.03)))
    H = np.zeros(Xf.shape, np.float32); q_ = lambda x, z: (int((x+1.08)*K), int(S_(z)*K))
    for a, b in (((-1.06, 3.66), (1.06, 3.66)), ((-1.05, 1.70), (-.50, 1.70)), ((.50, 1.70), (1.05, 1.70)), ((-.50, 1.70), (-.50, 1.39)), ((.50, 1.70), (.50, 1.39)), ((-1.05, PANEL), (1.05, PANEL)), ((-1.05, PANEL), (-1.05, 1.39)), ((1.05, PANEL), (1.05, 1.39)), ((-1.05, 1.39), (1.05, 1.39)), ((-.62, 2.50), (-.30, 2.50)), ((-.62, 2.36), (-.30, 2.36)), ((.62, 2.50), (.30, 2.50)), ((.62, 2.36), (.30, 2.36))): cv2.line(H, q_(*a), q_(*b), -1., 3, cv2.LINE_AA)
    c *= (1-.5*np.clip(-H, 0, 1))[..., None]; su = np.clip(.03+.025*m+.02*st+.10*np.clip((S_(3.44)-Sf)/.35, 0, 1)*(1+.35*st)*(A > .3)+.10*np.clip((Sf-S_(1.65))/.35, 0, 1)*(1+.3*st), 0, .5); c = mix(c, SU, su); im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); d = ImageDraw.Draw(im)
    marca(im, q_(-.42, 0)[0], q_(0, 1.81)[1], .50*K, PU); merca(im, q_(-.07, 0)[0], q_(0, 1.645)[1], .55*K, .082, (122, 124, 128)); texto(im, q_(0, 0)[0]+4, q_(0, 1.44)[1], '253 094-7', .115, (62, 64, 74), an=.92, b='Sans-Bold', centro=True)
    for a in (-1, 1): x, y = q_(a*.93, 3.45); d.polygon([(x-18, y), (x+18, y), (x, y-32)], fill=(226, 178, 30), outline=(20, 20, 20)); d.line((x+3, y-24, x-4, y-12, x+4, y-12, x-2, y-3), fill=(20, 20, 20), width=2)
    q = (slice(FY, FY+FH), slice(0, FW)); col[q], rough[q], hgt[q] = np.asarray(im, np.float32), .34+.04*m+.25*su, H
    a = (np.arange(CW)+.5)/K; Ac, Sc = np.meshgrid(a.astype(np.float32), s.astype(np.float32)); m = ruido(FH, CW, 50, 50, 43); st = ruido(FH, CW, 3, 70, 44); c = mix(np.broadcast_to(BL, Ac.shape+(3,)), PU, np.minimum(aa(Sc-S_(FRANJA[1])), aa(S_(FRANJA[0])-Sc)))
    su = np.clip(.03+.025*m+.025*st+.12*np.clip((Sc-S_(1.7))/.35, 0, 1)*(1+.4*st), 0, .5); c = mix(c, SU, su); im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); d = ImageDraw.Draw(im); x, y = .20*K, S_(1.575)*K; d.polygon([(x-17, y), (x+17, y), (x, y-30)], fill=(226, 178, 30), outline=(20, 20, 20), width=2); y = S_(1.50)*K; d.ellipse((x-19, y-19, x+19, y+19), fill=(214, 120, 26), outline=(20, 20, 20), width=3); d.rectangle((x-8, y-8, x+8, y+9), fill=(30, 26, 24))
    q = (slice(FY, FY+FH), slice(CX, CX+CW)); col[q], rough[q], hgt[q] = np.asarray(im, np.float32), .34+.04*m+.25*su, 0
    # ---- cubiertas inclinadas del techo: desde el centro (u = 0) hasta la cabina (u = 6,1)
    gx, gy, w, h = CUB; u = (np.arange(w)+.5)/KQ; v = .70-(np.arange(h)+.5)/KQ; U, Vv = np.meshgrid(u, v); m = ruido(h, w, 60, 40, 45); st = ruido(h, w, 3, 60, 46); H = np.zeros((h, w), np.float32); c = np.broadcast_to(C['cubierta'], (h, w, 3)).copy(); px = lambda a, b: (int(a*KQ), int((.70-b)*KQ))
    for a0, a1 in ((3.45, 4.665), (4.755, 5.905)):
        k = (U > a0) & (U < a1) & (Vv > .095) & (Vv < .345); t = ((U-a0)*31/(a1-a0)) % 1; c[k] = (rgb('#39414c')*np.where(t < .55, .55+.9*t, .28)[..., None])[k]; H[k] = (4*np.where(t < .55, t, 0))[k]; cv2.rectangle(H, px(a0-.03, .37), px(a1+.03, .07), 1.2, 4)
    cv2.line(H, px(0, .052), px(6.1, .052), -1., 3); cv2.line(H, px(2.08, 0), px(2.08, .7), -2., 5); cv2.line(H, px(6.03, 0), px(6.03, .7), -1., 3)
    for i in range(24):
        a = .13+i*.255
        if abs(a-2.08) > .06: cv2.rectangle(c, px(a-.035, .050), px(a+.035, .024), (24, 24, 26), -1)
        for b in (.075, .383 if a > 2.08 else .61): cv2.circle(c, px(a+.10, b), 3, (62, 70, 82), -1, cv2.LINE_AA)
    c *= (1-.5*np.clip(-H, 0, 1))[..., None]; su = np.clip(.08+.05*m+.04*st, 0, .5); q = (slice(gy, gy+h), slice(gx, gx+w)); col[q], rough[q], hgt[q] = mix(c, SU, su), .45+.2*su, H
    for i, (n, a, b, k) in enumerate((('techo', '#57504a', '#5f4632', .40), ('blanco', PAL['blanco'][0], '#5a4c3a', .10))):
        gx, gy, w, h = TZ[n]; m = ruido(h, w, 40, 30, 51+i); f = ruido(h, w, 5, 5, 61+i); st = ruido(h, w, 5, 60, 71+i); q = (slice(gy, gy+h), slice(gx, gx+w)); col[q] = mix(np.broadcast_to(rgb(a), (h, w, 3)), rgb(b), np.clip(k+(.13, .035)[i]*m+(.06, .012)[i]*f+(.05, .03)[i]*st, 0, .9)); rough[q] = (.8, .42)[i]; hgt[q] = (.12, .02)[i]*f
    # ---- cifras de cabina, chapa estriada, climatizador, rejilla y cristal de los faros
    for n, (gx, gy, gw, gh) in CIF.items(): im = Image.new('RGB', (gw, gh), T_(PU*.95+SU*.05)); texto(im, gw/2, gh-28, n, .080, (232, 232, 230), 1000, centro=True); col[gy:gy+gh, gx:gx+gw] = np.asarray(im, np.float32); rough[gy:gy+gh, gx:gx+gw] = .36; hgt[gy:gy+gh, gx:gx+gw] = 0
    for i, n in enumerate(names): hx, r_, m_ = PAL[n]; q = (slice(PY+(i//9)*PC, PY+(i//9+1)*PC), slice(PX+(i % 9)*PC, PX+(i % 9+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_; hgt[q] = 0
    gx, gy, gw, gh = EST; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); b = ((X2 % 16) < 4) | ((Y2 % 16) < 4); q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = np.where(b[..., None], rgb('#44454a'), rgb('#121214')); rough[q] = .7; hgt[q] = b*2.5
    gx, gy, gw, gh = AIRE; q = (slice(gy, gy+gh), slice(gx, gx+gw)); m = ruido(gh, gw, 50, 40, 81); st = ruido(gh, gw, 4, 60, 82); c = mix(np.broadcast_to(rgb('#cfcdc4'), (gh, gw, 3)), rgb('#7d5a30'), np.clip(.45+.28*m+.12*st, 0, .95)); im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); d = ImageDraw.Draw(im)
    for x in range(330, 530, 14): [d.rectangle((x, y, x+7, y+9), fill=(48, 46, 44)) for y in range(40, 200, 18)]
    d.rectangle((60, 40, 180, 74), fill=(60, 56, 52)); [d.ellipse((x-3, y-3, x+3, y+3), fill=(80, 70, 60)) for x in range(20, gw, 60) for y in (14, gh-14)]; col[q] = np.asarray(im, np.float32); rough[q] = .75
    gx, gy, gw, gh = REJ; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); t = (Y2*12/gh) % 1; b = (np.minimum(X2 % (gw/2), gw/2-X2 % (gw/2)) < 8) | (np.minimum(Y2, gh-Y2) < 8); q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = np.where(b[..., None], C['cofre'], C['cofre']*(.3+.8*np.clip(t*1.5, 0, 1)*(t < .7))[..., None]); rough[q] = .65; hgt[q] = np.where(b, 5, 4*t)
    gx, gy, gw, gh = FAR; q = (slice(gy, gy+gh), slice(gx, gx+gw)); im = Image.new('RGB', (gw, gh), (228, 228, 224)); d = ImageDraw.Draw(im); d.rectangle((26, 26, gw-26, gh-26), fill=(18, 19, 22)); d.rectangle((38, 38, gw-38, gh-38), fill=(196, 206, 204)); [d.ellipse((x-5, y-5, x+5, y+5), fill=(70, 70, 72)) for x in (12, gw//2, gw-12) for y in (12, gh-12)]; col[q] = np.asarray(im, np.float32); rough[q] = .12; hgt[q] = 0
    # ---- guardar
    hb = cv2.GaussianBlur(hgt, (0, 0), .8); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.6, b*1.6, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(SAL+'/T_253_Color.png', np.uint8(np.clip(col+rng.normal(0, .8, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_253_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1])
    cv2.imwrite(SAL+'/T_253_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (2048, 2048), interpolation=cv2.INTER_AREA)*255))
if __name__ == '__main__': main()
