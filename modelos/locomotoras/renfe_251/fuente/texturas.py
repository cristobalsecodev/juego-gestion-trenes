"""Atlas 4096 de la Renfe 251-004, en su decoracion de origen (color, normales y rugosidad/metal)."""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
N = 4096; K = 350                                   # px por metro en los costados
LM, Z0, Z1 = 9.75, 1.24, 3.66; HS = int((Z1-Z0)*K)  # cuatro tiras de 9,75 m: cada costado, mitad izquierda y mitad derecha segun se mira
FY, KF, FZ0, FZ1 = 4*(HS+8), 262, 1.24, 3.76; FW, FH = int(3.3*KF), int((FZ1-FZ0)*KF)          # testero, debajo de las tiras
TZ = {'techo': (900, FY, 2000, 320), 'capota': (900, FY+328, 2000, 320)}; KT = 105             # chapas del techo, en repeticion de espejo
RX, PC = 3430, 72                                   # columna de la derecha: paleta y piezas sueltas
PLACA = (RX, 520, 640, 142); LAM = (RX, 680, 640, 220); BAT = (RX, 910, 480, 320); EST = (RX, 1240, 320, 320)
PAL = {  # nombre: (hex, rugosidad, metal)
 'azul':('#1c55a8',.36,0),'azul_osc':('#123a78',.45,0),'amarillo':('#edb417',.38,0),'gris':('#b6b4ab',.45,.1),'gris_osc':('#6f706c',.6,.1),'bastidor':('#4a453e',.75,.1),'negro':('#161718',.65,0),
 'acero':('#85888a',.38,.9),'pulido':('#c3c5c6',.2,1),'rueda':('#38302b',.72,.25),'muelle':('#4d473f',.6,.3),'goma':('#111212',.85,0),
 'rojo':('#a8281f',.45,0),'oxido':('#4d3024',.8,.1),'aislador':('#4a241c',.22,0),'alu':('#b9bcbd',.36,.8),'carbon':('#1c1c1d',.5,.2),
 'interior':('#80857a',.7,0),'mesa':('#34393b',.6,0),'asiento':('#26303c',.85,0),'optica':('#cdd2d4',.12,.9),'optroja':('#b01a14',.15,.1),
 'cable':('#0f1011',.6,0),'polvo':('#4a4239',.85,.1),'hierro':('#4d4741',.6,.5),'cofre':('#5b564d',.65,.1),'espejo':('#aeb9bf',.05,1),'blanco':('#dcdcd4',.4,0),'techo':('#8d8c87',.7,.1),'rejilla':('#2c2c29',.6,.2),'cromo':('#a89368',.3,.8)}
names = list(PAL)
def sw(n): i = names.index(n); return ((RX+(i % 9)*PC+PC/2)/N, 1-((i//9)*PC+PC/2)/N)
def uv_lado(y, z, sd, der):
    """sd: +1 el costado +X, -1 el -X; der: mitad derecha de quien lo mira"""
    u = sd*y; r = (0 if sd > 0 else 2)+bool(der); return (np.clip((u+(0 if der else LM))*K, 1, LM*K-1)/N, 1-(r*(HS+8)+np.clip((Z1-z)*K, 1, HS-1))/N)
def uv_frente(x, z): return (np.clip((x+1.65)*KF, 1, FW-1)/N, 1-(FY+np.clip((FZ1-z)*KF, 1, FH-1))/N)
def uv_rect(R, a, b): return ((R[0]+3+a*(R[2]-6))/N, 1-(R[1]+3+(1-b)*(R[3]-6))/N)
def uv_zona(n, u, v):
    x, y, w, h = TZ[n]; esp = lambda t, L: min(abs(t) % (2*L), 2*L-abs(t) % (2*L)); return ((x+3+esp(u, (w-6)/KT)*KT)/N, 1-(y+3+esp(v, (h-6)/KT)*KT)/N)
# ---- lo que hay en cada costado, en metros hacia la derecha de quien lo mira (medido en fotos)
ZR0, ZR1 = 2.41, 3.53
REJ = {1: [(-7.58, -5.74, 1), (-5.38, -4.13, 0), (-3.82, -2.57, 0), (-2.19, -.30, 1), (.23, 2.08, 1), (2.51, 3.76, 0), (4.09, 5.34, 0), (5.68, 7.55, 1)],          # 1: con ventanilla
       -1: [(-7.58, -5.66, 1), (-5.37, -4.08, 0), (-3.79, -2.51, 0), (-2.19, -.81, 2), (-.63, .72, 2), (.92, 2.28, 2), (2.58, 3.84, 0), (4.14, 5.40, 0), (5.70, 7.57, 1)]}          # 2: rejilla entera, oscura
def columnas(a, b, t):
    """columnas de lamas de una rejilla"""
    L = b-a; return [(a+.055, b-.055)] if t == 2 else [(a+L*p, a+L*q) for p, q in (((.09, .325), (.375, .615), (.66, .90)) if t else ((.10, .46), (.52, .88)))]
def ventanilla(a, b): c = (a+b)/2; return (c-.28, c+.28, 3.29, 3.46)
BULTO = [(-1.66, 1.36), (-1.27, 1.71), (1.21, 1.71), (1.60, 1.36)]
FRANJA = (1.93, 2.065); AMA = (2.39, 2.69)          # franja del costado y banda del morro
finama = lambda z: 9.44-(z-2.39)*.433               # donde acaba la banda del morro en el costado

def main():
    rng = np.random.default_rng(9); rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)
    def ruido(h, w, sx, sy, seed):
        q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]; C = {k: rgb(v[0]) for k, v in PAL.items()}; A, AM, GR, SU = C['azul'], C['amarillo'], C['gris'], rgb('#453a2e')
    col = np.zeros((N, N, 3), np.float32)+A; rough = np.full((N, N), .5, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32); LET = tuple(int(v) for v in AM)
    def texto(im, x, base, t, h, fill, k, an=1., b='Sans-Bold', centro=False):
        f = ImageFont.truetype(f'/usr/share/fonts/truetype/liberation/Liberation{b}.ttf', int(h*k*1.45)); w = int(f.getlength(t))+8; m = Image.new('L', (w, int(h*k*2.2)), 0); ImageDraw.Draw(m).text((2, h*k*1.6), t, font=f, fill=255, anchor='ls'); m = m.resize((max(1, int(w*an)), m.height), Image.LANCZOS)
        x = x-m.width/2 if centro else x; im.paste(Image.new('RGB', m.size, fill), (int(x), int(base-h*k*1.6)), m); return m.width
    # ---- costados
    W = int(LM*K); aa = lambda d: np.clip(d*K+.5, 0, 1)
    for sd in (1, -1):
        for der in (0, 1):
            r = (0 if sd > 0 else 2)+der; o = r*(HS+8); u = (np.arange(W)+.5)/K-(0 if der else LM); z = Z1-(np.arange(HS+8)+.5)/K; U, Z = np.meshgrid(u.astype(np.float32), z.astype(np.float32)); X = lambda q: (q+(0 if der else LM))*K; Q = lambda q: (Z1-q)*K
            fr = np.minimum(aa(Z-FRANJA[0]), aa(FRANJA[1]-Z)); am = np.minimum(np.minimum(aa(Z-AMA[0]), aa(AMA[1]-Z)), aa(np.abs(U)-finama(Z))); c = mix(np.broadcast_to(A, U.shape+(3,)), AM, np.maximum(fr*(np.abs(U) < 9.5), am))
            st = ruido(HS+8, W, 3, 90, 10+r); m = ruido(HS+8, W, 60, 45, 20+r); f = ruido(HS+8, W, 4, 4, 30+r); H = np.zeros(U.shape, np.float32); ro = .36+.05*m; me_ = np.zeros(U.shape, np.float32)
            def linea(a, b, w=2, v=-1.): cv2.line(H, (int(X(a[0])*8), int(Q(a[1])*8)), (int(X(b[0])*8), int(Q(b[1])*8)), v, w, cv2.LINE_AA, 3)
            linea((-9.7, 1.545), (9.7, 1.545), 3, -1.1); H += .35*m                                  # canto del bastidor y chapa algo ondulada
            for y in (-7.62, 7.62, -8.32, 8.32, -8.90, 8.90): linea((y, 1.3), (y, 3.6), 2, -.7)
            # rejillas: marco claro con tornillos, columnas de lamas
            im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); d = ImageDraw.Draw(im)
            for a, b, t in REJ[sd]:
                if (a+b > 0) != bool(der) and a*b > 0: continue
                d.rounded_rectangle((X(a), Q(ZR1), X(b), Q(ZR0)), .09*K, fill=tuple(int(v) for v in GR))
            c = np.asarray(im, np.float32).copy()
            for a, b, t in REJ[sd]:
                if (a+b > 0) != bool(der) and a*b > 0: continue
                x0, x1, y0, y1 = X(a), X(b), Q(ZR1), Q(ZR0); q = (slice(max(0, int(y0)), int(y1)), slice(max(0, int(x0)), min(W, int(x1)))); mk = np.zeros(U.shape, np.float32); cv2.rectangle(mk, (int(x0+.05*K), int(y0)), (int(x1-.05*K), int(y1)), 1, -1); cv2.rectangle(mk, (int(x0), int(y0+.05*K)), (int(x1), int(y1-.05*K)), 1, -1); H += 2.2*cv2.GaussianBlur(mk, (0, 0), 1.2); me_[q] = .1
                za, zb = (2.46, 3.48) if t == 2 else (2.52, 3.21); n = 26 if t == 2 else 17
                for e, g in columnas(a, b, t):
                    k = (U > e) & (U < g) & (Z > za) & (Z < zb+(0 if t == 2 else .025*((U-e)/(g-e) > .3)*((U-e)/(g-e) < .7))); v = ((Z-za)*n/(zb-za)) % 1; lam = np.where(v < .62, .30+.5*v, .08); H[k] += (6*lam)[k]
                    base = C['rejilla']*1.5 if t == 2 else GR*.93; c[k] = (base*np.where(v < .62, .72+.45*v, .10)[..., None])[k]; ro[k] = .6
                if t != 2:
                    for i in range(8): [cv2.circle(c, (int(x), int(y)), 3, (90, 88, 82), -1, cv2.LINE_AA) for x, y in ((x0+(x1-x0)*(i+.5)/8, y0+9), (x0+(x1-x0)*(i+.5)/8, y1-9), (x0+9, y0+(y1-y0)*(i+.5)/8), (x1-9, y0+(y1-y0)*(i+.5)/8))]
            # suciedad: churretes bajo las rejillas y polvo hacia abajo
            bajo = np.clip((1.95-Z)/.7, 0, 1)**1.4; cho = np.clip((2.46-Z)/.06, 0, 1)*np.clip((Z-1.3)/1.1, 0, 1)*(np.abs(U) < 7.6); su = np.clip(.04+.03*m+.02*st+.17*bajo*(1+.35*st)+.10*cho*(.5+.6*st)+.10*np.exp(-((Z-3.58)/.05)**2)*(1+.5*st), 0, .55); c = mix(c, SU, su); c *= (1+.010*f)[..., None]; ro += .22*su
            c *= (1-.35*np.clip(-(H-.35*m), 0, 1))[..., None]; im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); d = ImageDraw.Draw(im); BL = (206, 205, 196)
            if not der:                                                 # emblema antiguo de RENFE, a la izquierda del rotulo
                x, y, R = X(-.30), Q(2.235), .105*K; d.ellipse((x-R, y-R, x+R, y+R), fill=LET); g = tuple(int(v) for v in A); w = R*.17
                for s in (1, -1): d.polygon([(x-R*1.1, y+s*R*.10), (x+R*1.1, y+s*R*.10), (x+R*1.1, y+s*R*.10+s*w), (x-R*1.1, y+s*R*.10+s*w)], fill=g); d.polygon([(x-s*R*.1, y-s*R), (x-s*R*.1+w*s, y-s*R), (x+s*R*.85, y-s*R*.12), (x+s*R*.55, y-s*R*.12)], fill=g)
            texto(im, X(-.165), Q(2.165), 'RENFE', .135, LET, K, 1.02); texto(im, X(-.33), Q(1.785), '251-004-8', .085, LET, K)
            cab = 2 if (sd > 0) == bool(der) else 1; s = 1 if der else -1; texto(im, X(s*9.02), Q(1.74), str(cab), .11, LET, K, centro=True); texto(im, X(s*9.02), Q(2.20), 'T', .10, LET, K, centro=True) if sd > 0 else None
            if der:
                for a, b, L in ((4.72, 5.05, ('MATR.',)), (5.44, 6.05, ('PESO 138 t', '20,70 m')), (6.66, 7.18, ("B'B'B'  3 kV", '4 650 kW', 'V 160 km/h'))):
                    d.rectangle((X(a), Q(1.495), X(b), Q(1.355)), outline=LET, width=1); [texto(im, X(a+.02), Q(1.455-.043*i), t, .027, LET, K) for i, t in enumerate(L)]
                x, y = X(7.43), Q(1.425); d.polygon([(x-.06*K, y), (x, y-.085*K), (x+.06*K, y), (x, y+.085*K)], outline=LET, width=2)
            q = (slice(o, o+HS+8), slice(0, W)); col[q], rough[q], hgt[q], metal[q] = np.asarray(im, np.float32), ro, H, me_
    # ---- testero
    aa = lambda d: np.clip(d*KF+.5, 0, 1); x = (np.arange(FW)+.5)/KF-1.65; z = FZ1-(np.arange(FH)+.5)/KF; X_, Z = np.meshgrid(x.astype(np.float32), z.astype(np.float32)); m = ruido(FH, FW, 40, 40, 42); st = ruido(FH, FW, 3, 60, 41)
    c = mix(np.broadcast_to(A, X_.shape+(3,)), AM, np.minimum(aa(Z-1.765), aa(AMA[1]-Z))*np.maximum(aa(1.10-np.abs(X_)), aa(Z-AMA[0]))); su = np.clip(.05+.035*m+.03*st+.13*np.clip((2.1-Z)/.6, 0, 1)*(1+.3*st)+.10*np.clip((Z-2.7)/.25, 0, 1)*np.clip((3.02-Z)/.1, 0, 1), 0, .5); c = mix(c, SU, su)
    q = (slice(FY, FY+FH), slice(0, FW)); col[q], rough[q], hgt[q] = c, .38+.04*m+.2*su, .3*m
    # ---- techo y capota
    for i, (n, a, b, k) in enumerate((('techo', '#23487f', '#3b352d', .50), ('capota', '#adaca6', '#6a5d4c', .20))):
        gx, gy, w, h = TZ[n]; m = ruido(h, w, 40, 30, 51+i); f = ruido(h, w, 5, 5, 61+i); st = ruido(h, w, 60, 3, 71+i); q = (slice(gy, gy+h), slice(gx, gx+w)); col[q] = mix(np.broadcast_to(rgb(a), (h, w, 3)), rgb(b), np.clip(k+(.17, .08)[i]*m+.06*f+.05*st, 0, .9)); rough[q] = .75+.05*m; hgt[q] = .12*f
        for y in np.arange(0, w, 1.45*KT): hgt[gy:gy+h, gx+int(y):gx+int(y)+2] -= 1.; col[gy:gy+h, gx+int(y):gx+int(y)+2] *= .6
    # ---- placa de matricula
    gx, gy, gw, gh = PLACA; im = Image.new('RGB', (gw, gh), (24, 78, 150)); d = ImageDraw.Draw(im); w = texto(im, 26, 104, '251-004', .075, (232, 232, 226), 1000, 1.10, 'Serif-Bold'); texto(im, 26+w-4, 104, '-8', .075, (232, 232, 226), 1000, 1.10, 'Serif-Bold'); d.rectangle((30, 117, 26+w-12, 122), fill=(232, 232, 226)); d.rectangle((2, 2, gw-3, gh-3), outline=(16, 52, 104), width=4)
    q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = np.asarray(im, np.float32); rough[q] = .4; hgt[q] = 3*(np.asarray(im.convert('L')) > 150)
    # ---- paleta
    for i, n in enumerate(names): hx, r_, m_ = PAL[n]; q = (slice((i//9)*PC, (i//9+1)*PC), slice(RX+(i % 9)*PC, RX+(i % 9+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_; hgt[q] = 0
    # ---- rejilla de lamas, cofre y chapa estriada
    gx, gy, gw, gh = LAM; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); t = (Y2*11/gh) % 1; b = (np.minimum(X2, gw-X2) < 12) | (np.minimum(Y2, gh-Y2) < 10); q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = np.where(b[..., None], A*.95, A*(.25+.75*np.clip(t*1.5, 0, 1)*(t < .75))[..., None]); rough[q] = .5; hgt[q] = np.where(b, 6, 5*t)
    gx, gy, gw, gh = BAT; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); b = (np.minimum(X2 % (gw/2), gw/2-X2 % (gw/2)) < 6) | (np.minimum(Y2, gh-Y2) < 10); q = (slice(gy, gy+gh), slice(gx, gx+gw)); s = ruido(gh, gw, 40, 60, 77); col[q] = mix(np.where(b[..., None], C['cofre']*.6, C['cofre']), SU, np.clip(.25+.12*s, 0, .6)); rough[q] = .75; hgt[q] = np.where(b, -3, 0)
    gx, gy, gw, gh = EST; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); b = ((X2 % 20) < 5) | ((Y2 % 20) < 5); q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = np.where(b[..., None], rgb('#4a4a46'), rgb('#151515')); rough[q] = .75; hgt[q] = b*2.5
    # ---- guardar
    hb = cv2.GaussianBlur(hgt, (0, 0), .8); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.6, b*1.6, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(SAL+'/T_251_Color.png', np.uint8(np.clip(col+rng.normal(0, .8, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_251_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1])
    cv2.imwrite(SAL+'/T_251_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (2048, 2048), interpolation=cv2.INTER_AREA)*255))
if __name__ == '__main__': main()
