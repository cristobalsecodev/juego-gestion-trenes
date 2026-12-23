"""Atlas 4096 de la locomotora Renfe 333-301 (color, normales y rugosidad/metal)."""
import os, importlib.util, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
sp = importlib.util.spec_from_file_location('tex253', os.path.join(AQUI, '../../renfe_253/fuente/texturas.py')); t253 = importlib.util.module_from_spec(sp); sp.loader.exec_module(t253)          # de la 253: el trazado del logotipo
N = 4096; K = 372                                    # px por metro en costados y testero
Z0, Z1 = 1.15, 3.52; HS = int((Z1-Z0)*K); PASO = HS+8 # dos tiras: medio costado hacia la cabina 1 y medio hacia la 2; el otro lado es igual, en espejo
FY = 2*PASO; FZ0, FZ1 = 1.28, 4.10; FW, FH = int(2.9*K), int((FZ1-FZ0)*K)
RX, RY, KR, RS = FW+16, FY, 270, 1.75                # medio techo: a lo largo |y|, a lo ancho el desarrollo desde el eje
LGX, LGZ = 2.40, (1.50, 3.20); LOG = (0, FY+FH+8, int(2*LGX*280), int((LGZ[1]-LGZ[0])*280))          # panel acanalado con el logotipo: se lee bien desde los dos lados
PX, PY, PC = RX, RY+int(RS*KR)+10, 60                # paleta
REJ = (RX, PY+3*PC+8, 420, 260); LAM = (RX+430, PY+3*PC+8, 260, 260); PAN = (RX+700, PY+3*PC+8, 300, 180); VEN = (RX+1010, PY+3*PC+8, 260, 260); ROT = (RX+1290, PY)      # malla, lamas, pupitre, ventilador y comienzo de los rotulos
J0, SP0, SP1, ZCAN, ZBL = 7.86, 8.00, 8.81, 3.44, 1.46                 # junta cabina/caja, montantes de la puerta, canto del techo y bajo de lo blanco
PAL = {  # nombre: (hex, rugosidad, metal)
 'blanco':('#e6e6e2',.38,0),'gris':('#3f464e',.5,0),'morado':('#7d1f63',.4,0),'bastidor':('#33363a',.7,.1),'negro':('#131415',.7,0),'bogie':('#4a443c',.85,.1),
 'acero':('#85888a',.38,.9),'pulido':('#c3c5c6',.2,1),'rueda':('#38302b',.72,.25),'muelle':('#5b5349',.7,.3),'goma':('#121313',.85,0),'alu':('#c9cccd',.34,.7),
 'rojo':('#b3231c',.42,0),'azul':('#2657a8',.5,0),'hierro':('#4d4741',.6,.5),'cofre':('#464039',.8,.1),'techo':('#b9b8b0',.6,0),'interior':('#9a9c98',.7,0),
 'mesa':('#4b5054',.6,0),'asiento':('#26282c',.8,0),'optica':('#cdd2d4',.12,.9),'luzroja':('#7c1216',.15,.1),'cable':('#0f1011',.6,0),'polvo':('#54493c',.9,.1),
 'vidrio':('#1b2226',.08,0),'placa':('#d8d6cc',.5,0),'disco':('#c4c2b8',.7,0),'amarillo':('#d8a81e',.5,0)}
names = list(PAL)
def sw(n): i = names.index(n); return ((PX+(i % 14)*PC+PC/2)/N, 1-(PY+(i//14)*PC+PC/2)/N)
YA, YZ = 7.66, 10.72; CAB = (int((YZ-YA)*K), HS); CX, CY = 1352, 2716        # costados de cabina del lado -X, aparte para que sus rotulos no salgan al reves
def uv_lado(y, z, aparte=False):
    if aparte: t = y > 0; return ((CX+t*(CAB[0]+8)+np.clip((y-YA if t else y+YZ)*K, 1, CAB[0]-2))/N, 1-(CY+np.clip((Z1-z)*K, 1, HS-1))/N)
    t = y > 0; return (np.clip((y if t else y+11.0)*K, 1, N-2)/N, 1-(t*PASO+np.clip((Z1-z)*K, 1, HS-1))/N)
def uv_frente(x, z): return (np.clip((x+1.45)*K, 1, FW-1)/N, 1-(FY+np.clip((FZ1-z)*K, 1, FH-1))/N)
def uv_techo(y, s): return ((RX+min(abs(y)*KR, N-RX-2))/N, 1-(RY+min(max(s*KR, 1), RS*KR-2))/N)
def uv_logo(a, z): return uv_rect(LOG, (a+LGX)/(2*LGX), (z-LGZ[0])/(LGZ[1]-LGZ[0]))          # a: hacia la derecha de quien mira
def uv_rect(R, a, b): return ((R[0]+2+a*(R[2]-4))/N, 1-(R[1]+2+(1-b)*(R[3]-4))/N)
# ---- rotulos: clave -> (texto, alto del rectangulo en m, color de letra, color de fondo)
ROTULOS = {'datos': ('120 t   120 km/h   22,33 m   14,4 m', .075, 'placa', 'bastidor'), 'num_b': ('333-301-0   RENFE', .085, 'placa', 'bastidor'), 'rev': ('REV. 03.02', .06, 'placa', 'bastidor')}
KT = 620; NARROW = '/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Italic.ttf'; ITAL = NARROW if os.path.exists(NARROW) else NARROW.replace('SansNarrow', 'Sans'); BOLD = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'; REG = BOLD.replace('Bold', 'Regular')
def fuente(k, h): return ImageFont.truetype(REG, int(h))
def _colocar():
    R = {}; x, y, fila = ROT[0], ROT[1], 0
    for k, (t, h, *_ ) in sorted(ROTULOS.items(), key=lambda q: -q[1][1]):
        ph = int(h*KT); w = int(fuente(k, ph*.86).getlength(t)+ph*.35)
        if x+w > N-4: x = ROT[0]; y += fila+5; fila = 0
        R[k] = (x, y, w, ph); x += w+5; fila = max(fila, ph)
    assert y+fila < N, 'los rotulos no caben'; return R
RECT = _colocar(); ancho = lambda k: RECT[k][2]/KT; alto = lambda k: RECT[k][3]/KT
rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32); T_ = lambda c: tuple(int(v) for v in c)
def marca(im, x0, y0, w, h, tinta):
    """el 'renfe' de la 253, encajado en un rectangulo"""
    m, _ = t253.renfe(160); ys, xs = np.where(m > 40); m = m[ys.min():ys.max()+1, xs.min():xs.max()+1]; e = min(w/m.shape[1], h/m.shape[0]); m = cv2.resize(m, (int(m.shape[1]*e), int(m.shape[0]*e)), interpolation=cv2.INTER_AREA)
    im.paste(Image.new('RGB', m.shape[::-1], tinta), (int(x0+(w-m.shape[1])/2), int(y0+(h-m.shape[0])/2)), Image.fromarray(m))

def cursiva(im, x, y, w, h, tinta, t='Mercancías'):
    """texto en cursiva estrecha: x, y, esquina de abajo a la izquierda; w, ancho; h, alto de la mayuscula"""
    f = ImageFont.truetype(ITAL, int(h/.72)); m = Image.new('L', (int(f.getlength(t))+int(h*.3), int(h*2)), 0); ImageDraw.Draw(m).text((h*.05, h*1.5), t, font=f, fill=255, anchor='ls'); m = m.crop(m.getbbox()[:1]+(0,)+m.getbbox()[2:3]+(m.size[1],)).resize((int(w), m.size[1]), Image.LANCZOS); im.paste(Image.new('RGB', m.size, tinta), (int(x), int(y-h*1.5)), m)

def main():
    rng = np.random.default_rng(5)
    def ruido(h, w, sx, sy, seed):
        q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]; aa = lambda d, k=K: np.clip(d*k+.5, 0, 1)
    B, G, M, SU, HO, BA = rgb(PAL['blanco'][0]), rgb(PAL['gris'][0]), rgb(PAL['morado'][0]), rgb('#6a5a45'), rgb('#4a4a48'), rgb(PAL['bastidor'][0])
    col = np.zeros((N, N, 3), np.float32)+G; rough = np.full((N, N), .5, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32)
    # ---- costados
    for r in (0, 1):
        o = r*PASO; y = (np.arange(N)+.5)/K-(0 if r else 11.0); z = Z1-(np.arange(PASO)+.5)/K; U, Z = np.meshgrid(y.astype(np.float32), z.astype(np.float32)); A = np.abs(U); X = lambda v: int((v+(0 if r else 11.0))*K); Q = lambda v: int((Z1-v)*K); e = 1 if r else -1
        blanco = np.maximum(np.minimum(aa(A-J0), aa(Z-ZBL)), aa(Z-ZCAN)); c = mix(np.broadcast_to(G, U.shape+(3,)), B, blanco); c = mix(c, M, np.minimum.reduce([aa(A-8.91), aa(10.44-A), aa(Z-1.585), aa(1.765-Z)])); c = mix(c, BA, aa(1.32-Z)); H = np.zeros(U.shape, np.float32)
        st = ruido(PASO, N, 3, 90, 10+r); m = ruido(PASO, N, 70, 45, 20+r); f = ruido(PASO, N, 4, 4, 30+r)
        d = np.clip(.045+.03*m+.030*st+.28*np.clip((1.95-Z)/.8, 0, 1)**1.4*(1+.35*m+.25*st)+.10*np.exp(-((Z-3.39)/.06)**2)*(1+.7*st)*np.clip((9.9-A)/.5, 0, 1)+.10*np.exp(-((A-J0)/.03)**2)*(1+.4*st), 0, .6)
        L = lambda a, b, v=-1.2, w=3: cv2.line(H, (X(e*a[0]), Q(a[1])), (X(e*b[0]), Q(b[1])), v, w)
        L((J0, 3.44), (J0, 1.42), -1.8, 5)                              # junta entre cabina y caja
        for a, b in (((8.12, 3.27), (8.12, 1.60)), ((8.70, 3.27), (8.70, 1.60)), ((8.16, 3.31), (8.66, 3.31)), ((8.16, 1.56), (8.66, 1.56)), ((8.12, 3.27), (8.16, 3.31)), ((8.70, 3.27), (8.66, 3.31)), ((8.12, 1.60), (8.16, 1.56)), ((8.70, 1.60), (8.66, 1.56))): L(a, b)
        L((8.9, 1.545), (10.44, 1.545), -.8, 2); L((9.45, 1.545), (9.45, 1.46), -.8, 2); L((9.75, 1.545), (9.75, 1.46), -.8, 2)
        if r:                                                           # puerta de la sala de maquinas, entre los dos paneles acanalados
            for a, b in (((3.86, 3.13), (3.86, 1.56)), ((4.50, 3.13), (4.50, 1.56)), ((3.90, 3.17), (4.46, 3.17)), ((3.86, 1.56), (4.50, 1.56))): L(a, b)
        for v in np.arange(-10.6, 10.7, .30): cv2.circle(H, (X(v), Q(1.36)), 2, .9, -1, cv2.LINE_AA) if (v > 0) == bool(r) else None
        c = mix(c, SU, d); c = mix(c, HO, np.clip(.02+.02*st, 0, .1)); c *= (1+.010*f)[..., None]; c *= (1-.42*np.clip(-H, 0, 1))[..., None]; sl = slice(o, o+PASO); col[sl] = c; rough[sl] = .38+.03*m+.4*d+.10*(1-blanco); hgt[sl] = H
    # ---- rotulos de las cabinas, pintados en cada costado: junto a la ventanilla, sobre ella y el numero de cabina
    def rotula(a, frente_dcha, n):
        e = 4; g = Image.fromarray(np.uint8(np.clip(a, 0, 255))).resize((a.shape[1]*e, a.shape[0]*e), Image.BICUBIC); d = ImageDraw.Draw(g); q = lambda y, z: (((y-YA) if frente_dcha else (YZ-y))*K*e, (Z1-z)*K*e); sg = 1 if frente_dcha else -1; gr = T_(G+18)
        x, y = q(10.03, 2.36); marca(g, x-.24*K*e, y-.115*K*e, .48*K*e, .23*K*e, T_(M)); x, y = q(10.03, 2.10); cursiva(g, x+(-.05 if frente_dcha else -.24)*K*e, y, .44*K*e, .072*K*e, gr); x, y = q(9.72, 3.30); cursiva(g, x-.26*K*e, y, .52*K*e, .085*K*e, gr, '333-301-0'); x, y = q(10.33, 1.475); d.text((x, y), n, font=ImageFont.truetype(REG, int(.10*K*e)), fill=gr, anchor='ms')
        return np.asarray(g.resize(a.shape[1::-1], Image.LANCZOS), np.float32)
    w, h = CAB
    for r, n in ((0, '1'), (1, '2')):
        x0 = int((YA if r else 11.0-YZ)*K); o = (slice(r*PASO, r*PASO+h), slice(x0, x0+w)); d = (slice(CY, CY+h), slice(CX+r*(w+8), CX+r*(w+8)+w)); base = col[o].copy()
        for m_ in (rough, hgt): m_[d] = m_[o]
        col[o] = rotula(base, r == 1, n); col[d] = rotula(base[:, ::-1], r == 0, n)[:, ::-1]
    # ---- testero
    x = (np.arange(FW)+.5)/K-1.45; z = FZ1-(np.arange(FH)+.5)/K; X_, Zf = np.meshgrid(x.astype(np.float32), z.astype(np.float32)); q_ = lambda a, b: (int((a+1.45)*K), int((FZ1-b)*K)); st = ruido(FH, FW, 3, 60, 41); m = ruido(FH, FW, 45, 45, 42)
    c = mix(np.broadcast_to(BA, X_.shape+(3,)), B, aa(Zf-1.455)); d = np.clip(.05+.02*m+.018*st+.20*np.clip((1.9-Zf)/.6, 0, 1)*(1+.4*m+.2*st)+.10*np.exp(-((Zf-2.36)/.05)**2)*(1+.5*m)*np.clip((1.15-np.abs(X_))/.3, 0, 1), 0, .5); c = mix(c, SU, d); H = np.zeros((FH, FW), np.float32)
    for a, b in (((-.28, 2.60), (.28, 2.60)), ((-.28, 2.50), (.28, 2.50)), ((-.28, 2.60), (-.28, 2.50)), ((.28, 2.60), (.28, 2.50))): cv2.line(H, q_(*a), q_(*b), -.7, 2)
    im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); dr = ImageDraw.Draw(im); r_ = np.random.default_rng(3); [dr.ellipse((a-t, b-t, a+t, b+t), fill=(110, 92, 66)) for a, b, t in zip(r_.uniform(0, FW, 520), r_.uniform(.12*FH, .93*FH, 520), r_.choice([.6, .9, 1.3], 520))]          # mosquitos
    E = 4; g = im.resize((FW*E, FH*E), Image.BICUBIC); p = lambda a, b: ((a+1.45)*K*E, (FZ1-b)*K*E); G_ = ImageDraw.Draw(g)          # letras del testero, iguales en las dos cabinas
    a, b = p(-.55, 2.09); marca(g, a, b, .74*K*E, .36*K*E, T_(M)); cursiva(g, *p(-.03, 1.630), .72*K*E, .145*K*E, T_(G)); G_.text(p(.93, 1.390), '333-301-0', font=ImageFont.truetype(BOLD, int(.128*K*E)), fill=T_(rgb(PAL['blanco'][0])), anchor='mm'); im = g.resize((FW, FH), Image.LANCZOS)
    sl = (slice(FY, FY+FH), slice(0, FW)); col[sl] = np.asarray(im, np.float32)*(1-.35*np.clip(-H, 0, 1))[..., None]; rough[sl] = .36+.03*m+.3*d; hgt[sl] = H
    # ---- techo: blanco, con el hollin del escape hacia el eje
    h, w = int(RS*KR), N-RX; y = (np.arange(w)+.5)/KR; s = (np.arange(h)+.5)/KR; Y_, S_ = np.meshgrid(y, s); m = ruido(h, w, 60, 25, 51); f = ruido(h, w, 4, 4, 52); st = ruido(h, w, 4, 60, 53); g = np.clip((1.05-S_)/.5, 0, 1)*np.clip((8.2-Y_)/1.0, .25, 1)
    c = mix(np.broadcast_to(B, Y_.shape+(3,)), rgb('#6d675c'), np.clip(.07+.38*g+.08*m*(.3+g)+.05*st+.02*f, 0, .8)); H = np.zeros((h, w), np.float32)
    for v in (.9, 2.55, 7.86): cv2.line(H, (int(v*KR), 0), (int(v*KR), h), -1.4, 4)
    sl = (slice(RY, RY+h), slice(RX, RX+w)); col[sl] = c*(1-.35*np.clip(-H, 0, 1))[..., None]; rough[sl] = .45+.25*g+.04*m; hgt[sl] = H+.025*f
    # ---- panel con el logotipo
    gx, gy, gw, gh = LOG; kl = gw/(2*LGX); z = LGZ[1]-(np.arange(gh)+.5)/kl; Z = np.repeat(z[:, None], gw, 1); im = Image.new('RGB', (gw, gh), T_(G)); tin = T_(rgb('#dfe0dd')); P = lambda a, b: (int((a+LGX)*kl), int((LGZ[1]-b)*kl))
    x0, y1 = P(-2.30, 1.86); x1, y0 = P(-.15, 2.72); marca(im, x0, y0, x1-x0, y1-y0, tin); f_ = ImageFont.truetype(ITAL, int(.44*kl)); m_ = Image.new('L', (int(f_.getlength('Mercancías'))+12, int(.6*kl)), 0); ImageDraw.Draw(m_).text((4, .48*kl), 'Mercancías', font=f_, fill=255, anchor='ls'); m_ = m_.resize((int(2.15*kl), m_.size[1])); p = P(-.02, 2.12); im.paste(Image.new('RGB', m_.size, tin), p, m_)
    st, m = ruido(gh, gw, 3, 70, 61), ruido(gh, gw, 55, 35, 62); d = np.clip(.045+.03*m+.030*st+.28*np.clip((1.95-Z)/.8, 0, 1)**1.4*(1+.35*m+.25*st), 0, .6); sl = (slice(gy, gy+gh), slice(gx, gx+gw)); col[sl] = mix(np.asarray(im, np.float32), SU, d); rough[sl] = .48+.35*d; hgt[sl] = 0
    # ---- paleta, malla, lamas, ventilador y pupitre
    for i, n in enumerate(names): hx, r_, m_ = PAL[n]; q = (slice(PY+(i//14)*PC, PY+(i//14+1)*PC), slice(PX+(i % 14)*PC, PX+(i % 14+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_; hgt[q] = 0
    gx, gy, gw, gh = REJ; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); b = ((X2+Y2) % 12 < 3) | ((X2-Y2) % 12 < 3); q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = np.where(b[..., None], rgb('#3b3a37'), rgb('#0f0f0f')); rough[q] = .75; hgt[q] = b*2.
    gx, gy, gw, gh = LAM; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); t = (Y2*13/gh) % 1; q = (slice(gy, gy+gh), slice(gx, gx+gw)); lam = np.clip(t*1.5, 0, 1)*(t < .74); col[q] = rgb('#4a4640')*(.18+.8*lam)[..., None]; rough[q] = .75; hgt[q] = 4*lam
    gx, gy, gw, gh = VEN; X2, Y2 = np.meshgrid(np.linspace(-1, 1, gw), np.linspace(-1, 1, gh)); rr, th = np.hypot(X2, Y2), np.arctan2(Y2, X2); asp = (np.sin(th*8+rr*2.5) > -.1)*(rr > .24); b = (np.abs((rr*9) % 1-.5) > .40) | (np.abs(((th/np.pi*4) % 1)-.5)*rr > .47*rr); c = np.where(asp[..., None], rgb('#3c3a36'), rgb('#0c0c0c')); c = np.where(b[..., None], rgb('#55524b'), c); q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = c; rough[q] = .75; hgt[q] = b*2.
    gx, gy, gw, gh = PAN; im = Image.new('RGB', (gw, gh), T_(rgb(PAL['mesa'][0]))); dr = ImageDraw.Draw(im); [dr.rectangle(q, fill=(16, 22, 26), outline=(90, 94, 96), width=3) for q in ((20, 16, 110, 84), (124, 16, 214, 84))]; [dr.ellipse((a-22, 28, a+22, 72), fill=(20, 21, 22), outline=(150, 150, 146), width=3) for a in (244,)]; [dr.ellipse((20+24*i, 108, 34+24*i, 122), fill=((190, 40, 30), (214, 170, 40), (60, 130, 70), (225, 225, 215))[i % 4]) for i in range(11)]; dr.rectangle((20, 140, 280, 166), fill=(30, 31, 32)); col[gy:gy+gh, gx:gx+gw] = np.asarray(im, np.float32); hgt[gy:gy+gh, gx:gx+gw] = 0
    # ---- rotulos
    for k, (t, _, ct, cf) in ROTULOS.items():
        gx, gy, gw, gh = RECT[k]; e = 4
        im = Image.new('RGB', (gw*e, gh*e), T_(mix(rgb(PAL[cf][0])[None], SU, np.array([.05]))[0])); ImageDraw.Draw(im).text((gw*e/2, gh*e/2), t, font=fuente(k, gh*e*.86), fill=T_(rgb(PAL[ct][0])), anchor='mm')
        q = np.asarray(im.resize((gw, gh), Image.LANCZOS), np.float32); q = np.pad(q, ((2, 2), (2, 2), (0, 0)), mode='edge'); sl = (slice(gy-2, gy+gh+2), slice(gx-2, gx+gw+2)); col[sl] = q; rough[sl] = .42; hgt[sl] = 0
    # ---- guardar
    hb = cv2.GaussianBlur(hgt, (0, 0), .8); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.6, b*1.6, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(SAL+'/T_3333_Color.png', np.uint8(np.clip(col+rng.normal(0, .8, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_3333_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1])
    cv2.imwrite(SAL+'/T_3333_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (2048, 2048), interpolation=cv2.INTER_AREA)*255))
if __name__ == '__main__': main()
