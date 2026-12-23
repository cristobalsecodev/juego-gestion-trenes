"""Atlas 4096 del automotor Renfe 592-022, comun a sus dos coches, Mc y R (color, normales y rugosidad/metal)."""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
N = 4096; K = 332                                    # px por metro en costados y testero
Z0, Z1 = .52, 3.35; HS = int((Z1-Z0)*K); PASO = HS+8 # tres tiras: Mc hasta YC, Mc desde YC y medio R (la otra mitad es igual, girada)
UA = {0: -11.62, 1: -.90, 2: -11.33}; YC = {'Mc': -.86, 'R': 1.02}
FY = 3*PASO; FZ0, FZ1 = .62, 3.62; FW, FH = 3*K, int((FZ1-FZ0)*K)
RX, RY, KR, RS = FW+16, FY, 236, 1.78                # medio techo: a lo largo |y|, a lo ancho el desarrollo desde el eje
PX, PY, PC = RX, RY+int(RS*KR)+10, 60                # paleta
LAM = (RX, PY+3*PC+8, 520, 200); REJ = (RX+530, PY+3*PC+8, 300, 200); PAN = (RX+840, PY+3*PC+8, 330, 200); ROT = (RX+1190, PY); FAR = (RX+850, PY+4, 200, 140)     # lamas, rejilla, pupitre y comienzo de los rotulos
ZB, ZF, ZG = 1.85, 1.49, 3.26                        # borde azul/amarillo en el costado y en el testero, y borde del techo azul en el testero
PUERTAS = {'Mc': (-3.83, 4.11), 'R': (-4.02, 4.02)}; HP = 1.10          # centro y ancho de las puertas
PAL = {  # nombre: (hex, rugosidad, metal)
 'azul':('#27599c',.38,0),'amarillo':('#f2bf22',.38,0),'techo':('#3f6596',.6,0),'gris':('#7a8386',.6,0),'bastidor':('#33312e',.8,.1),'negro':('#141516',.7,0),
 'acero':('#85888a',.38,.9),'pulido':('#c3c5c6',.2,1),'rueda':('#38302b',.72,.25),'muelle':('#4b4843',.6,.3),'goma':('#121313',.85,0),'alu':('#c9cccd',.34,.7),
 'rojo':('#b3231c',.42,0),'oxido':('#4d3024',.8,.1),'hierro':('#4d4741',.6,.5),'cofre':('#46443f',.75,.1),'bogie':('#6d675b',.8,.1),'granate':('#4e211c',.5,0),
 'interior':('#d8d0b4',.7,0),'suelo':('#77735a',.85,0),'mesa':('#6f7672',.6,0),'asiento':('#6a3526',.85,0),'cabezal':('#dcdad0',.8,0),'brazo':('#8e3222',.45,0),'optica':('#cdd2d4',.12,.9),'optroja':('#7c1216',.15,.1),'piloto':('#d8481c',.3,0),
 'cable':('#0f1011',.6,0),'polvo':('#4a4239',.85,.1),'blanco':('#e4e4de',.4,0),'vidrio':('#1b2226',.08,0),'cebado':('#6f6350',.6,.4),'lona':('#5d3a2b',.7,0),'escalon':('#3a3a38',.8,0)}
names = list(PAL)
def sw(n): i = names.index(n); return ((PX+(i % 14)*PC+PC/2)/N, 1-(PY+(i//14)*PC+PC/2)/N)
def uv_tira(t, y, z): return (np.clip((y-UA[t])*K, 1, N-2)/N, 1-(t*PASO+np.clip((Z1-z)*K, 1, HS-1))/N)
def uv_lado(c, y, z, tras):
    """costado del coche c; 'tras' dice si el trozo es el de detras de YC"""
    if c == 'Mc': return uv_tira(1 if tras else 0, y, z)
    return uv_tira(2, -y if tras else y, z)
def uv_frente(x, z): return (np.clip((x+1.5)*K, 1, FW-1)/N, 1-(FY+np.clip((FZ1-z)*K, 1, FH-1))/N)
def uv_techo(y, s): return ((RX+min(abs(y)*KR, N-RX-2))/N, 1-(RY+min(max(s*KR, 1), RS*KR-2))/N)
def uv_rect(R, a, b): return ((R[0]+2+a*(R[2]-4))/N, 1-(R[1]+2+(1-b)*(R[3]-4))/N)

# ---- rotulos: clave -> (texto, alto del rectangulo en m, color de letra, color de fondo); el ancho sale del texto
NUM = {'Mc': '9-592-022-8', 'R': '7-592-022-9'}
ROTULOS = {'num_f': (NUM['Mc'], .15, 'azul', 'amarillo'), 'num_Mc': (NUM['Mc'], .17, 'amarillo', 'azul'), 'num_R': (NUM['R'], .17, 'amarillo', 'azul'), 'nump_Mc': (NUM['Mc'], .09, 'amarillo', 'azul'), 'nump_R': (NUM['R'], .09, 'amarillo', 'azul'),
           'dat_Mc': ('MC   23,54 m   46 t   72 PLAZAS', .065, 'amarillo', 'azul'), 'dat_R': ('R   23,13 m   39 t   84 PLAZAS', .065, 'amarillo', 'azul'), 'rev': ('REV. VA. 11.83', .065, 'amarillo', 'azul'), 'clase': ('2', .33, 'azul', 'amarillo'), 'macosa': ('MACOSA', .10, 'azul', 'blanco'),
           'renfe': ('RENFE', .17, 'azul', 'amarillo'), 'simb_a': ('@', .24, 'azul', 'amarillo'), 'simb_z': ('@', .56, 'amarillo', 'azul'), 'rombo': ('120', .19, 'amarillo', 'azul'), 'carga': ('CARGA MAX.|FURGON 0,7 t', .16, 'amarillo', 'azul'), 'dest': ('', .34, 'blanco', 'blanco')}
KT = 620; FUENTE = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
def _medida(k, t, ph):
    if t == '@': return int(ph*1.0)
    if k == 'rombo': return int(ph*1.62)
    if k == 'dest': return int(ph*2.35)
    if k == 'renfe': return int(ph*3.4)
    f = ImageFont.truetype(FUENTE, int(ph*(.86 if '|' not in t else .40))); return int(max(f.getlength(q) for q in t.split('|')))+int(ph*(.5 if '|' not in t else .2))
def _colocar():
    R = {}; x, y, fila = ROT[0], ROT[1], 0
    for k, (t, h, *_ ) in sorted(ROTULOS.items(), key=lambda q: -q[1][1]):
        ph = int(h*KT); w = _medida(k, t, ph)
        if x+w > N-4: x = ROT[0]; y += fila+4; fila = 0
        R[k] = (x, y, w, ph); x += w+4; fila = max(fila, ph)
    assert y+fila < N, 'los rotulos no caben'; return R
RECT = _colocar(); ancho = lambda k: RECT[k][2]/KT; alto = lambda k: RECT[k][3]/KT

def main():
    rng = np.random.default_rng(4); rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)
    def ruido(h, w, sx, sy, seed):
        q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]; aa = lambda d: np.clip(d*K+.5, 0, 1)
    A, Y, T, SU, CL = rgb(PAL['azul'][0]), rgb(PAL['amarillo'][0]), rgb(PAL['techo'][0]), rgb('#4a4238'), rgb('#d9d6bd')
    col = np.zeros((N, N, 3), np.float32)+A; rough = np.full((N, N), .5, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32)
    # ---- costados
    for r in range(3):
        o = r*PASO; y = (np.arange(N)+.5)/K+UA[r]; z = Z1-(np.arange(PASO)+.5)/K; U, Z = np.meshgrid(y.astype(np.float32), z.astype(np.float32)); coche = 'R' if r == 2 else 'Mc'
        borde = np.full_like(U, ZB); techo = np.full_like(U, 9.)
        if r == 0: borde = np.minimum(borde, ZF+(U+11.575)*(ZB-ZF)/1.225); techo = np.where(U < -10.4, ZG+(U+11.30)*.10, 9.)          # hacia el morro, la franja baja y el azul del techo tambien
        am = aa(Z-borde)
        for c in PUERTAS[coche]: d = np.abs(U-c)-HP/2; am = np.minimum(np.maximum(am, aa(.075+(Z-.57)*.44-d)), aa(np.maximum(d, Z-3.12)))                                # trapecios amarillos junto a las puertas, y la hoja azul
        am = np.minimum(am, aa(techo-Z)); c = mix(np.broadcast_to(A, U.shape+(3,)), Y, am); H = np.zeros(U.shape, np.float32); X = lambda v: int((v-UA[r])*K); Q = lambda v: int((Z1-v)*K)
        st = ruido(PASO, N, 3, 90, 10+r); m = ruido(PASO, N, 70, 45, 20+r); f = ruido(PASO, N, 4, 4, 30+r)
        d = np.clip(.03+.02*m+.020*st+.20*np.clip((1.20-Z)/.5, 0, 1)**1.3*(1+.35*m+.2*st)+.08*np.exp(-((Z-3.21)/.05)**2)*(1+.6*st)+.05*np.exp(-((Z-1.87)/.04)**2)*(1+st), 0, .6)
        cv2.line(H, (0, Q(1.205)), (N, Q(1.205)), -1., 2); cv2.line(H, (X(-10.75) if r == 0 else 0, Q(3.24)), (N, Q(3.24)), -1.6, 5); cv2.line(H, (X(-10.75) if r == 0 else 0, Q(3.255)), (N, Q(3.255)), 1.5, 3)
        for v in {0: (-10.02, -8.05, -6.85, -4.98, -2.7), 1: (-.86, 1.15, 3.0, 5.25, 7.06, 9.0, 11.0), 2: (-10.75, -8.88, -6.95, -5.15, -2.95, -1.02)}[r]: cv2.line(H, (X(v), Q(3.2)), (X(v), Q(1.0)), .22, 2)
        linea = np.zeros(U.shape, np.float32)
        if r == 0:
            cv2.rectangle(H, (X(-9.80), Q(3.17)), (X(-8.61), Q(1.23)), -1.4, 5); cv2.rectangle(linea, (X(-9.785), Q(3.155)), (X(-8.625), Q(1.245)), .8, 3)          # puerta corredera del furgon
            for i in range(5):
                for j in range(3): cv2.line(H, (X(-10.02), Q(3.13-.115*i-.025*j)), (X(-9.86), Q(3.13-.115*i-.025*j)), 2.4, 3)          # respiraderos
        for c_ in PUERTAS[coche]:
            s_ = -1 if c_ > 0 else 1; cv2.line(H, (X(c_-HP/2), Q(3.10)), (X(c_-HP/2), Q(.55)), -1.2, 3); cv2.line(H, (X(c_+HP/2), Q(3.10)), (X(c_+HP/2), Q(.55)), -1.2, 3)
            for u in (-.31, .13):
                for j in range(12): cv2.line(H, (X(c_+u), Q(1.20-.035*j)), (X(c_+u+.18), Q(1.20-.035*j)), 2.2, 3)          # respiraderos de la hoja
        for v in np.arange(-11.2, 11.4, .42): cv2.circle(H, (X(v), Q(1.03)), 2, .9, -1, cv2.LINE_AA)
        c = mix(c, CL, linea); c = mix(c, SU, d); c *= (1+.010*f)[..., None]; c *= (1-.38*np.clip(-H, 0, 1))[..., None]; H += .20*m*np.clip((1.9-Z)/.4, 0, 1)
        sl = slice(o, o+PASO); col[sl] = c; rough[sl] = .36+.03*m+.35*d; hgt[sl] = H
    # ---- testero
    x = (np.arange(FW)+.5)/K-1.5; z = FZ1-(np.arange(FH)+.5)/K; X_, Zf = np.meshgrid(x.astype(np.float32), z.astype(np.float32)); q_ = lambda a, b: (int((a+1.5)*K), int((FZ1-b)*K))
    c = mix(np.broadcast_to(A, X_.shape+(3,)), Y, np.minimum(aa(Zf-ZF), aa(ZG-Zf))); st = ruido(FH, FW, 3, 60, 41); m = ruido(FH, FW, 45, 45, 42)
    d = np.clip(.03+.015*m+.012*st+.22*np.clip((1.40-Zf)/.6, 0, 1)*(1+.4*m+.2*st), 0, .5); c = mix(c, SU, d); H = np.zeros((FH, FW), np.float32); cv2.line(H, q_(-1.5, 1.20), q_(1.5, 1.20), -1.2, 3)
    im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); dr = ImageDraw.Draw(im); r_ = np.random.default_rng(3); [dr.ellipse((a-t, b-t, a+t, b+t), fill=(92, 70, 40)) for a, b, t in zip(r_.uniform(0, FW, 420), r_.uniform(.05*FH, .72*FH, 420), r_.choice([.6, .9, 1.3], 420))]          # mosquitos
    sl = (slice(FY, FY+FH), slice(0, FW)); col[sl] = np.asarray(im, np.float32)*(1-.35*np.clip(-H, 0, 1))[..., None]; rough[sl] = .36+.03*m+.3*d; hgt[sl] = H
    # ---- techo: azul, comido por el sol y el hollin hacia el eje
    h, w = int(RS*KR), N-RX; y = (np.arange(w)+.5)/KR; s = (np.arange(h)+.5)/KR; Y_, S_ = np.meshgrid(y, s); m = ruido(h, w, 60, 25, 51); f = ruido(h, w, 4, 4, 52); st = ruido(h, w, 4, 60, 53); g = np.clip((1.15-S_)/.5, 0, 1)
    c = mix(np.broadcast_to(A, Y_.shape+(3,)), rgb('#6f7a86'), np.clip(.10+.42*g+.08*m*g, 0, .8)); c = mix(c, rgb('#4c4640'), np.clip(.08+.07*m+.03*f+.05*st+.14*g, 0, .6)); H = np.zeros((h, w), np.float32)
    for v in np.arange(1.0, 11.6, 1.9): cv2.line(H, (int(v*KR), 0), (int(v*KR), h), .9, 3)
    sl = (slice(RY, RY+h), slice(RX, RX+w)); col[sl] = c; rough[sl] = .42+.22*g+.04*m; hgt[sl] = H+.08*f
    # ---- paleta, lamas, rejilla y pupitre
    for i, n in enumerate(names):
        hx, r_, m_ = PAL[n]; q = (slice(PY+(i//14)*PC, PY+(i//14+1)*PC), slice(PX+(i % 14)*PC, PX+(i % 14+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_; hgt[q] = 0
    gx, gy, gw, gh = LAM; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); t = (Y2*10/gh) % 1; lam = np.clip(t*1.5, 0, 1)*(t < .74); b = (np.minimum(X2, gw-X2) < 8) | (np.abs((X2+gw/8) % (gw/4)-gw/8) > gw/8-4); q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = rgb('#46433c')*np.where(b, .95, .18+.7*lam)[..., None]; rough[q] = .7; hgt[q] = np.where(b, 5, 4*lam)
    gx, gy, gw, gh = REJ; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); b = ((X2 % 14) < 4) | ((Y2 % 14) < 4) | (np.minimum(X2, gw-X2) < 9) | (np.minimum(Y2, gh-Y2) < 9); q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = np.where(b[..., None], rgb('#4d4a43'), rgb('#141412')); rough[q] = .75; hgt[q] = b*2.5
    gx, gy, gw, gh = PAN; im = Image.new('RGB', (gw, gh), tuple(int(v) for v in rgb(PAL['mesa'][0]))); dr = ImageDraw.Draw(im)
    for a, b, r_, cl in ((70, 60, 34, (225, 224, 214)), (212, 60, 34, (22, 23, 24)), (268, 36, 16, (22, 23, 24)), (268, 78, 16, (22, 23, 24)), (306, 58, 20, (22, 23, 24))): dr.ellipse((a-r_, b-r_, a+r_, b+r_), fill=cl, outline=(40, 42, 42), width=3); dr.line((a, b, a+r_*.5, b-r_*.6), fill=(200, 60, 40) if cl[0] < 99 else (20, 20, 20), width=2)
    dr.rectangle((116, 30, 168, 92), fill=(24, 25, 26)); [dr.ellipse((24+24*i, 128, 38+24*i, 142), fill=((190, 40, 30), (214, 170, 40), (60, 130, 70), (225, 225, 215))[i % 4]) for i in range(12)]; dr.rectangle((20, 160, 310, 186), fill=(30, 31, 32)); col[gy:gy+gh, gx:gx+gw] = np.asarray(im, np.float32); rough[gy:gy+gh, gx:gx+gw] = .5; hgt[gy:gy+gh, gx:gx+gw] = 0
    gx, gy, gw, gh = FAR; X2, Y2 = np.meshgrid(np.linspace(-1, 1, gw), np.linspace(-1, 1, gh)); d = np.hypot(X2, Y2); t = .62+.34*np.exp(-(d/.42)**2)-.20*np.exp(-((d-.55)/.10)**2)+.07*np.sin(X2*42)-.12*np.clip(d-.9, 0, 1)          # cristal estriado y parabola
    q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = np.clip(rgb('#e9ecea')*t[..., None], 0, 255); rough[q] = .12; metal[q] = .35; hgt[q] = 1.5*np.sin(X2*42)
    # ---- rotulos
    def poli(d, P, fill): d.polygon([tuple(p) for p in P], fill=fill)
    for k, (t, _, ct, cf) in ROTULOS.items():
        gx, gy, gw, gh = RECT[k]; e = 4; fondo = tuple(int(v) for v in mix(rgb(PAL[cf][0])[None], SU, np.array([.03 if cf in ('azul', 'amarillo') else 0]))[0]); tinta = tuple(int(v) for v in rgb(PAL[ct][0])); im = Image.new('RGB', (gw*e, gh*e), fondo); dr = ImageDraw.Draw(im); L, M = gw*e, gh*e
        if t == '@':                                                    # las dos flechas de la Renfe de los ochenta
            for s in (1, -1): poli(dr, [(L/2+s*u*L*.94, M/2+s*v*M*.94) for u, v in ((-.52, -.035), (-.47, -.215), (-.14, -.215), (-.30, -.42), (-.09, -.50), (.52, -.035))], tinta)
        elif k == 'renfe':                                              # letras anchas de doble trazo: parecidas a las del rotulo de 1983
            h = M*.62; an = L*.165; y0 = (M-h)/2; g = h*.27
            for i, l in enumerate('RENFE'):
                x0 = L*.05+i*L*.186; x1 = x0+an; ym = y0+h/2; tr = {'R': [[(x0, y0+h), (x0, y0), (x1, y0), (x1, ym), (x0, ym)], [(x0+an*.45, ym), (x1, y0+h)]], 'E': [[(x1, y0), (x0, y0), (x0, y0+h), (x1, y0+h)], [(x0, ym), (x1*.98, ym)]], 'N': [[(x0, y0+h), (x0, y0), (x1, y0), (x1, y0+h)]], 'F': [[(x1, y0), (x0, y0), (x0, y0+h)], [(x0, ym), (x1*.98, ym)]]}[l]
                for w_, cl in ((g, tinta), (g*.30, fondo)): [dr.line(q, fill=cl, width=int(w_), joint='curve') for q in tr]
        elif k == 'rombo':
            for m_, cl in ((.97, tinta), (.80, fondo)): poli(dr, [(L/2-L/2*m_, M/2), (L/2, M/2-M/2*m_), (L/2+L/2*m_, M/2), (L/2, M/2+M/2*m_)], cl)
            dr.text((L/2, M/2), t, font=ImageFont.truetype(FUENTE, int(M*.36)), fill=tinta, anchor='mm')
        elif '|' in t:
            dr.rectangle((4, 4, L-5, M-5), outline=tinta, width=int(M*.04)); [dr.text((L/2, M*(.29+.42*i)), q, font=ImageFont.truetype(FUENTE, int(M*.34)), fill=tinta, anchor='mm') for i, q in enumerate(t.split('|'))]
        elif k == 'dest':
            dr.rectangle((0, 0, L, M), fill=(196, 196, 188)); dr.rectangle((M*.05, M*.05, L-M*.05, M*.95), fill=(228, 227, 219)); [dr.text((M*.16, M*(.24+.25*i)), q, font=ImageFont.truetype(FUENTE, int(M*.17)), fill=(38, 40, 46), anchor='lm') for i, q in enumerate(('VALENCIA', 'TERUEL', 'ZARAGOZA'))]
        else:
            f = ImageFont.truetype(FUENTE, int(M*.86)); dr.text((L/2, M/2), t, font=f, fill=tinta, anchor='mm')
            if k.startswith('num') and k != 'num_f' or k == 'num_f': w0 = f.getlength(t); a = L/2-w0/2+f.getlength(t[:2]); dr.rectangle((a, M*.88, a+f.getlength(t[2:9]), M*.93), fill=tinta)
        col[gy:gy+gh, gx:gx+gw] = np.asarray(im.resize((gw, gh), Image.LANCZOS), np.float32); rough[gy:gy+gh, gx:gx+gw] = .38; hgt[gy-2:gy+gh+2, gx-2:gx+gw+2] = 0
        col[gy-2:gy, gx:gx+gw] = col[gy, gx:gx+gw]; col[gy+gh:gy+gh+2, gx:gx+gw] = col[gy+gh-1, gx:gx+gw]; col[gy-2:gy+gh+2, gx-2:gx] = col[gy-2:gy+gh+2, gx:gx+1]; col[gy-2:gy+gh+2, gx+gw:gx+gw+2] = col[gy-2:gy+gh+2, gx+gw-1:gx+gw]          # margen: a lo lejos no asoma el color de al lado
    # ---- guardar
    hb = cv2.GaussianBlur(hgt, (0, 0), .8); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.6, b*1.6, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(SAL+'/T_592_Color.png', np.uint8(np.clip(col+rng.normal(0, .8, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_592_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1])
    cv2.imwrite(SAL+'/T_592_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (2048, 2048), interpolation=cv2.INTER_AREA)*255))
if __name__ == '__main__': main()
