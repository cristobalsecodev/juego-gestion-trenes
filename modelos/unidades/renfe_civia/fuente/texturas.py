"""Atlas 4096 del Civia 465-206, comun a todos sus coches (color, normales y rugosidad/metal), y forma del morro, que comparten la pintura y la malla.
u = distancia a la punta del morro, hacia atras. Los costados son simetricos: los dos usan la misma pintura y los rotulos van aparte."""
import os, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator, CubicSpline
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)

# ================= FORMA DEL MORRO =================
W, LEXT, LINT = 2.940/2, 22.40, 17.75                # semiancho, de la punta a la articulacion, y entre articulaciones
Z1N, ALTN, RN = 3.30, 3.88, .45                      # seccion del morro: arranque de la curva, cresta y radio de la esquina
R2N = ((W-RN)**2+(Z1N-ALTN)**2-RN**2)/(2*(ALTN-Z1N-RN)); A1N = math.atan2(Z1N-ALTN+R2N, W-RN); ZTN = Z1N+RN*math.sin(A1N)
PM = 2.6                                             # exponente de la superelipse en planta
_pf = PchipInterpolator(*zip((.30, .32), (.50, .17), (.72, .07), (1.0, .02), (1.3, .0), (1.5, .03), (1.86, .17), (2.1, .31), (2.38, .50), (2.8, .84), (3.23, 1.23), (3.42, 1.43), (3.62, 1.72), (3.78, 2.05), (3.88, 2.46)))
_pd = PchipInterpolator((.30, 2.6, 3.0, 3.3, 3.5, 3.7, 3.88), (.78, .78, .70, .55, .42, .25, .03))
_pb = PchipInterpolator(*zip((.30, -.6), (1.38, -.01), (1.42, .02), (1.5, .11), (1.6, .25), (1.73, .42), (1.9, .62), (2.13, .86), (2.4, 1.13), (2.7, 1.43), (3.0, 1.72), (3.3, 2.00), (3.46, 2.13), (3.7, 2.33), (3.95, 2.54)))
perfil = lambda z: _pf(np.clip(z, .30, ALTN)); fondo = lambda z: _pd(np.clip(z, .30, ALTN)); borde = lambda z: _pb(np.clip(z, .30, 3.95))     # eje del morro, redondeo en planta y limite trasero del rojo
def semi(z):
    """semiancho de la seccion del morro a cada altura; el faldon se mete hacia abajo"""
    z = np.asarray(z, float); a = W-RN+np.sqrt(np.maximum(RN**2-np.maximum(z-Z1N, 0)**2, 0)); b = np.sqrt(np.maximum(R2N**2-np.maximum(z-ALTN+R2N, 0)**2, 0))
    return np.where(z < .94, W-.10*(.94-z)/.6, np.where(z <= Z1N, W, np.where(z < ZTN, a, b)))
def F(x, z):
    """distancia a la punta de cada punto del morro visto de frente"""
    r = np.clip(np.abs(x)/np.maximum(semi(z), 1e-6), 0, 1); return perfil(z)+fondo(z)*(1-(1-r**PM)**(1/PM))
def _suave(P, n=12):
    """curva suave por medio contorno, de arriba a abajo por +X"""
    P = np.array(P, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; return CubicSpline(t, P, bc_type=((1, (1, 0)), (1, (-1, 0))))(np.linspace(0, t[-1], n*len(P)))
VISOR = _suave([(0, 3.64), (.62, 3.62), (.92, 3.54), (1.10, 3.38), (1.18, 3.20), (1.20, 3.0), (1.17, 2.74), (1.08, 2.50), (.94, 2.29), (.74, 2.10), (.50, 1.96), (.25, 1.88), (0, 1.86)])
PZ0, PZ1 = 2.39, 3.235                               # luna: el visor entre estas dos alturas, 4 cm mas estrecha
def luna(n):
    """medio contorno de la luna, de arriba a abajo, con las esquinas redondeadas"""
    zs = np.linspace(PZ1-.05, PZ0+.05, n); v = VISOR[np.argsort(VISOR[:, 1])]; x = lambda z: float(np.interp(z, v[:, 1], v[:, 0]))-.045
    return [(0, PZ1), (x(PZ1)-.06, PZ1), (x(PZ1-.02)-.015, PZ1-.018)]+[(x(z), float(z)) for z in zs]+[(x(PZ0)-.02, PZ0+.012), (x(PZ0)-.07, PZ0), (0, PZ0)]

# ================= REPARTO DEL ATLAS =================
N = 4096; K = 286                                    # px por metro en costados y morro
Z0, Z1 = .30, 3.47; HS = int((Z1-Z0)*K); PASO = HS+8
UI = (-.02, 13.50, -.02); YC = 13.56                 # tiras: 0 y 1, costado del coche extremo partido en u = YC; 2, mitad de piso bajo del A3, contada desde su articulacion
FX, FY = 2580, PASO; FZ1 = 3.92; FW, FH = int(3*K), int((FZ1-Z0)*K)
RX, RY, KR, RS = 0, 3*PASO, 236, 1.75                # medio techo: a lo largo |y|, a lo ancho el desarrollo desde el eje
PX, PY, PC = 0, RY+int(RS*KR)+12, 64                 # paleta
LAM = (0, PY+3*PC+10, 420, 210); REJ = (430, PY+3*PC+10, 300, 210); VEN = (740, PY+3*PC+10, 210, 210); ROT = (3450, PASO+4)
PAL = {  # nombre: (hex, rugosidad, metal)
 'blanco':('#dfe0dc',.33,0),'rojo':('#cb1a22',.33,0),'morado':('#5a1c63',.35,0),'visor':('#4c5154',.42,0),'techo':('#565b5e',.6,0),'faldon':('#45494b',.55,0),'banda':('#0c0e10',.12,0),
 'gris':('#7b8184',.55,0),'bastidor':('#2b2d2e',.75,.1),'negro':('#131415',.7,0),'acero':('#85888a',.38,.9),'pulido':('#c3c5c6',.2,1),'rueda':('#38302b',.72,.25),'goma':('#161718',.85,0),
 'alu':('#c9cccd',.34,.7),'oxido':('#4d3024',.8,.1),'aislador':('#6b2c20',.25,0),'carbon':('#1c1c1d',.5,.2),'hierro':('#4d4741',.6,.5),'cofre':('#3a3e40',.7,.1),'equipo':('#a4a8a9',.5,.3),
 'interior':('#d5d6d2',.6,0),'suelo':('#5b5f63',.85,0),'mesa':('#2c3033',.6,0),'asiento':('#4b4f86',.75,0),'barra':('#e0b21c',.4,0),'optica':('#cdd2d4',.12,.9),'optroja':('#a3141a',.15,.1),'piloto':('#e01b1b',.3,0),
 'cable':('#0f1011',.6,0),'polvo':('#4a4239',.85,.1),'amarillo':('#f0b51d',.4,0),'vidrio':('#14191c',.08,0),'disco':('#6d6a66',.35,.8),'verde':('#2a9a3c',.4,0),'fuelle':('#8c9093',.8,0),'led':('#100c08',.12,0),'naranja':('#ff8a1c',.4,0)}
names = list(PAL)
def sw(n): i = names.index(n); return ((PX+(i % 14)*PC+PC/2)/N, 1-(PY+(i//14)*PC+PC/2)/N)
def uv_lado(u, z, tira): return (np.clip((u-UI[tira])*K, 1, N-2)/N, 1-(tira*PASO+np.clip((Z1-z)*K, 1, HS-1))/N)
def uv_frente(x, z): return ((FX+np.clip((x+1.5)*K, 1, FW-1))/N, 1-(FY+np.clip((FZ1-z)*K, 1, FH-1))/N)
def uv_techo(y, s): return ((RX+min(abs(y)*KR, 2700))/N, 1-(RY+min(s*KR, RS*KR-2))/N)
def uv_rect(R, a, b): return ((R[0]+2+a*(R[2]-4))/N, 1-(R[1]+2+(1-b)*(R[3]-4))/N)

# ---- rotulos: clave -> (trozos (texto, color), alto en m, fondo, fuente); el ancho sale del texto
FU = '/usr/share/fonts/truetype/liberation/LiberationSans-'; LET = {'b': FU+'Bold.ttf', 'i': FU+'BoldItalic.ttf', 'n': FU+'Regular.ttf'}
ROTULOS = {'renfe_g': ((('renfe', 'morado'),), .34, 'blanco', 'i'), 'renfe_p': ((('renfe', 'morado'),), .16, 'blanco', 'i'), 'led': ((('CERCANÍAS', 'naranja'),), .125, 'led', 'b'),
 **{f'num_{c}': (((n, 'rojo'), (l, 'amarillo')), .17, 'blanco', 'b') for c, n, l in (('A1', '206', 'M'), ('A2', '706', 'M'), ('A3', '206', 'R'), ('A4', '806', 'R'), ('A5', '906', 'R'))},
 **{f'fre_{c}': (((n, 'rojo'), (' M', 'amarillo')), .14, 'visor', 'b') for c, n in (('A1', '206'), ('A2', '706'))},
 **{f'dat_{c}': (((n, 'visor'),), .075, 'blanco', 'n') for c, n in (('A1', '9-465-206'), ('A2', '9-465-706'), ('A3', '6-465-206'), ('A4', '6-465-806-8'), ('A5', '6-465-906'))}}
KT = 640; LOGO = {'logo_r': .20, 'logo_b': .24}      # emblema rojo sobre blanco, y blanco sobre rojo
def _colocar():
    R = {}; x, y, fila = ROT[0], ROT[1], 0; T = [(k, sum(ImageFont.truetype(LET[v[3]], int(v[1]*KT*.86)).getlength(t) for t, _ in v[0])+v[1]*KT*.35, v[1]*KT) for k, v in ROTULOS.items()]+[(k, v*KT, v*KT) for k, v in LOGO.items()]
    for k, w, h in T:
        w, h = int(w), int(h)
        if x+w > N-4: x = ROT[0]; y += fila+6; fila = 0
        assert x+w <= N-4, k; R[k] = (x, y, w, h); x += w+6; fila = max(fila, h)
    assert y+fila < RY, 'los rotulos no caben'; return R
RECT = _colocar(); ancho = lambda k: RECT[k][2]/KT; alto = lambda k: RECT[k][3]/KT

# ================= PINTURA =================
rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32); C_ = {k: rgb(v[0]) for k, v in PAL.items()}
mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]; aa = lambda d: np.clip(d*K+.5, 0, 1)
def poli(U, Z, P):
    """poligono convexo con bordes suaves"""
    P = np.array(P, float); s = np.sign(sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P)))); d = np.full(U.shape, 9., np.float32)
    for a, b in zip(P, np.roll(P, -1, 0)): t = (b-a)/np.hypot(*(b-a)); d = np.minimum(d, s*(t[0]*(Z-a[1])-t[1]*(U-a[0])))
    return aa(d)
PUERTA = 13.06, 4.695                                # centro de las puertas, desde la articulacion trasera
def librea(U, Z, bajo=False, frente=False):
    """color de la caja segun la distancia a la punta y la altura. bajo: mitad de piso bajo del A3, con U desde su articulacion"""
    c = np.broadcast_to(C_['blanco'], U.shape+(3,)).copy(); br = np.full(U.shape, .33, np.float32); b = borde(Z); dm = (U-b)*.72; cab = np.zeros(U.shape, np.float32)
    ps = [LINT-PUERTA[0]] if bajo else [LEXT-p for p in PUERTA]; dp = np.min([np.abs(U-p) for p in ps], 0)-.795; fuera = aa(dp)
    # ---- filetes bajo las ventanas; en la cabina doblan hacia el bajo del morro
    r = np.minimum(aa(Z-1.42), aa(1.54-Z)); m = np.minimum(aa(Z-1.18), aa(1.36-Z))
    if not bajo: r = np.maximum(r*aa(U-1.7), poli(U, Z, [(1.22, 1.54), (2.05, 1.54), (1.91, 1.42), (1.22, .70), (.30, .60)])); m = np.maximum(m*aa(U-2.3), poli(U, Z, [(2.07, 1.36), (2.65, 1.36), (2.55, 1.18), (2.22, .85), (1.56, .85)]))
    c = mix(c, C_['rojo'], r*fuera); c = mix(c, C_['morado'], m*fuera); al = np.minimum(aa(Z-3.275), aa(3.40-Z)); c = mix(c, C_['rojo'], al)
    # ---- banda de ventanas
    v = np.minimum(aa(Z-1.905), aa(2.855-Z))*(1 if bajo else aa(U-3.13))
    if bajo: v = np.maximum(v, np.minimum(np.minimum(aa(Z-1.54), aa(2.855-Z)), np.minimum(aa(U-2.10), aa(8.90-U))))
    c = mix(c, C_['banda'], v); br = br*(1-v)+.10*v
    # ---- faldon gris
    zg = np.where(U < 2.2, .67+.27*np.sin(np.clip(U/2.2, 0, 1)*np.pi/2)**1.3, .94) if not bajo else np.full(U.shape, .94); g = aa(zg-Z)
    if bajo: g = g*np.maximum(fuera, aa(.795-Z))
    c = mix(c, C_['faldon'], g); br = br*(1-g)+.55*g
    if not bajo:                                     # mascara roja, filete blanco, filete rojo y zona gris de la cabina
        cab = np.minimum.reduce([aa(dm-.13), aa(Z-2.21), aa(3.275-Z), poli(U, Z, [(1.0, 2.21), (2.51, 2.21), (3.56, 3.275), (1.0, 3.275)])]); c = mix(c, C_['visor'], cab)
        c = mix(c, C_['rojo'], np.minimum.reduce([aa(dm-.075), aa(.135-dm), aa(Z-2.21), aa(3.40-Z)])); c = mix(c, C_['blanco'], np.minimum.reduce([aa(dm), aa(.075-dm), aa(Z-1.55)])); c = mix(c, C_['rojo'], aa(-dm))
    te = aa(Z-3.46)*(0 if frente else 1); return mix(c, C_['techo'], te), br*(1-te)+.6*te, g

def emblema(n, disco, trazo):
    """disco con el trazo en espiral de Cercanias, simplificado"""
    q = 4*n; im = Image.new('RGB', (q, q), disco); d = ImageDraw.Draw(im); r = lambda k: (q*(.5-k), q*(.5-k), q*(.5+k), q*(.5+k)); d.arc(r(.34), -60, 215, trazo, int(q*.125)); d.ellipse((q*.40, q*.24, q*.62, q*.46), trazo); return np.asarray(im.resize((n, n), Image.LANCZOS), np.float32)
def disco(n): y, x = np.mgrid[:n, :n]+.5; return np.clip(n/2-1-np.hypot(x-n/2, y-n/2), 0, 1).astype(np.float32)

def main():
    rng = np.random.default_rng(4); t3 = lambda c: tuple(int(v) for v in c)
    def ruido(h, w, sx, sy, seed):
        q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    SU = rgb('#51483d'); col = np.zeros((N, N, 3), np.float32)+C_['blanco']; rough = np.full((N, N), .5, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32)
    # ---- costados
    for t, (x0, x1) in enumerate(((0, N), (0, 2570), (0, 2570))):
        U, Z = np.meshgrid(((np.arange(x0, x1)+.5)/K+UI[t]).astype(np.float32), (Z1-(np.arange(PASO)+.5)/K).astype(np.float32)); c, br, g = librea(U, Z, t == 2); w = x1-x0
        st = ruido(PASO, w, 3, 90, 10+t); m = ruido(PASO, w, 70, 45, 20+t); f = ruido(PASO, w, 4, 4, 30+t)
        d = np.clip(.018+.012*m+.012*st+.20*np.clip((1.10-Z)/.6, 0, 1)**1.5*(1+.35*m), 0, .5); c = mix(c, SU, d); c *= (1+.007*f)[..., None]; H = np.zeros(U.shape, np.float32); Q = lambda v: int((Z1-v)*K)
        for v in (.94, 3.44): cv2.line(H, (0, Q(v)), (w, Q(v)), -1., 2)                                             # union del faldon y canalon
        c *= (1-.35*np.clip(-H, 0, 1))[..., None]; sl = (slice(t*PASO, (t+1)*PASO), slice(x0, x1)); col[sl] = c; rough[sl] = np.clip(br+.03*m+.3*d, .05, 1); hgt[sl] = H
    # ---- morro, visto de frente
    X, Z = np.meshgrid((np.arange(FW)+.5)/K-1.5, FZ1-(np.arange(FH)+.5)/K); c, br, _ = librea(F(X, np.minimum(Z, ALTN-.001)).astype(np.float32), Z.astype(np.float32), frente=True); H = np.zeros((FH, FW), np.float32)
    px = lambda P: np.int32(np.round([((x+1.5)*K*16, (FZ1-z)*K*16) for x, z in P])); esp = lambda P: [*P, *[(-x, z) for x, z in list(P)[::-1]]]
    def masc(P): m = np.zeros((FH, FW), np.uint8); cv2.fillPoly(m, [px(P)], 255, cv2.LINE_AA, 4); return m.astype(np.float32)/255
    c = mix(c, C_['negro'], masc(esp([(x*1.012, 2.75+(z-2.75)*1.012) for x, z in VISOR]))); v = masc(esp(VISOR)); c = mix(c, C_['visor'], v); br = br*(1-v)+.38*v
    v = masc(esp(luna(12))); c = mix(c, C_['vidrio'], v); br = br*(1-v)+.08*v
    cv2.line(H, (0, int((FZ1-2.345)*K)), (FW, int((FZ1-2.345)*K)), -1.2, 2); H *= masc(esp(VISOR))                       # junta entre la luna y el panel de abajo
    rr_ = lambda x0, z0, x1, z1, r: [(x0+r-r*math.cos(a), z1-r+r*math.sin(a)) for a in np.linspace(0, math.pi/2, 6)]+[(x1-r+r*math.sin(a), z1-r+r*math.cos(a)) for a in np.linspace(0, math.pi/2, 6)]+[(x1-r+r*math.cos(a), z0+r-r*math.sin(a)) for a in np.linspace(0, math.pi/2, 6)]+[(x0+r-r*math.sin(a), z0+r-r*math.cos(a)) for a in np.linspace(0, math.pi/2, 6)]
    v = masc(rr_(-.72, 2.055, .72, 2.275, .05)); c = mix(c, C_['negro'], v); v = masc(rr_(-.70, 2.075, .70, 2.255, .04)); c = mix(c, C_['led'], v); br = br*(1-v)+.12*v
    for x in (-1.0, -.55, 0, .55, 1.0): cv2.circle(c, (int((x+1.5)*K), int((FZ1-2.31)*K)), 3, (150, 155, 158), -1, cv2.LINE_AA)
    # tapa del enganche: junta y muescas
    T = [(0, 1.80), (.52, 1.80), (.70, 1.775), (.86, 1.69), (.955, 1.56), (.99, 1.42), (.995, .92), (.97, .82), (.90, .775), (.80, .765), (0, .765)]; im = np.zeros((FH, FW), np.uint8)
    for s in (1, -1): cv2.polylines(im, [px([(s*x, z) for x, z in T])], False, 255, 3, cv2.LINE_AA, 4)
    j = im.astype(np.float32)/255; H -= 2.2*j; c = mix(c, C_['negro'], .75*j)
    for s in (1, -1): v = masc([(s*x, z) for x, z in ((.62, .76), (.62, .81), (.74, .81), (.74, .76))]); c = mix(c, C_['negro'], v)
    v = masc([(-.07, .76), (-.07, .90), (-.04, .95), (.04, .95), (.07, .90), (.07, .76)]); c = mix(c, C_['negro'], v)
    # rotulos pintados
    pil = Image.fromarray(np.uint8(np.clip(c, 0, 255))); dr = ImageDraw.Draw(pil); X_ = lambda x: (x+1.5)*K; Y_ = lambda z: (FZ1-z)*K
    dr.text((X_(0), Y_(1.20)), 'renfe', font=ImageFont.truetype(LET['i'], int(.27*K)), fill=t3(C_['morado']), anchor='mm'); dr.text((X_(0), Y_(2.165)), 'CERCANÍAS', font=ImageFont.truetype(LET['b'], int(.165*K)), fill=t3(C_['naranja']), anchor='mm')
    c = np.asarray(pil, np.float32).copy(); n = int(.24*K); e = emblema(n, t3(C_['blanco']), t3(C_['rojo'])); a, b = int(X_(0)-n/2), int(Y_(1.58)-n/2); q = (slice(b, b+n), slice(a, a+n)); c[q] = mix(c[q], e, disco(n))
    m = ruido(FH, FW, 45, 45, 42); f = ruido(FH, FW, 3, 3, 43); d = np.clip(.015+.010*m+.14*np.clip((1.15-Z)/.7, 0, 1)*(1+.4*m)+.10*(f > 2.6), 0, .5); c = mix(c, SU, d); sl = (slice(FY, FY+FH), slice(FX, FX+FW)); col[sl] = c; rough[sl] = np.clip(br+.02*m+.25*d, .05, 1); hgt[sl] = H
    # ---- techo: gris, con polvo hacia el eje y juntas de las chapas
    h, w = int(RS*KR), 2710; Y, S = np.meshgrid((np.arange(w)+.5)/KR, (np.arange(h)+.5)/KR); m = ruido(h, w, 60, 25, 51); f = ruido(h, w, 4, 4, 52); st = ruido(h, w, 4, 60, 53)
    c = mix(np.broadcast_to(C_['techo'], Y.shape+(3,)), rgb('#4b443b'), np.clip(.12+.08*m+.03*f+.05*st+.25*np.clip((1.0-S)/.5, 0, 1), 0, .7)); H = np.zeros((h, w), np.float32)
    for v in np.arange(.9, 11.4, 2.2): cv2.line(H, (int(v*KR), 0), (int(v*KR), h), .9, 3)
    sl = (slice(RY, RY+h), slice(RX, RX+w)); col[sl] = c; rough[sl] = .62+.04*m; hgt[sl] = H+.08*f
    # ---- paleta
    for i, n in enumerate(names):
        hx, r_, m_ = PAL[n]; q = (slice(PY+(i//14)*PC, PY+(i//14+1)*PC), slice(PX+(i % 14)*PC, PX+(i % 14+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_
        if n in ('blanco', 'rojo', 'faldon'): col[q] = mix(col[q], SU, np.full(col[q].shape[:2], .02, np.float32))
    # ---- lamas del carenado del techo, rejilla de los equipos y ventilador del climatizador
    gx, gy, gw, gh = LAM; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); t = (Y2*7/gh) % 1; lam = np.where(t < .58, 1, .16); q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = C_['techo']*lam[..., None]; rough[q] = .6; hgt[q] = 5*(t < .58)
    gx, gy, gw, gh = REJ; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); b = (np.minimum(X2, gw-X2) < 14) | (np.minimum(Y2, gh-Y2) < 14) | (np.abs(X2-gw/2) < 7); g = (X2 % 12 < 5) | (Y2 % 12 < 5); q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = np.where(b[..., None], C_['techo'], np.where(g[..., None], rgb('#383c3e'), rgb('#0f1011'))); rough[q] = .65; hgt[q] = np.where(b, 5, 3*g)
    gx, gy, gw, gh = VEN; X2, Y2 = np.meshgrid(np.arange(gw)-gw/2, np.arange(gh)-gh/2); r = np.hypot(X2, Y2); an = np.arctan2(Y2, X2); a = (r % 13 < 4) | (np.abs(np.sin(2*an)) < .05); q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = np.where((r > 98)[..., None], C_['techo'], np.where(a[..., None], rgb('#4a4e50'), rgb('#101112'))); rough[q] = .65; hgt[q] = np.where(r > 98, 5, 3*a)
    # ---- rotulos
    for k, (tt, _, cf, fu) in ROTULOS.items():
        gx, gy, gw, gh = RECT[k]; im = Image.new('RGB', (gw, gh), t3(mix(C_[cf][None], SU, np.array([.02]))[0])); dr = ImageDraw.Draw(im); ft = ImageFont.truetype(LET[fu], int(gh*.86)); x = gh*.17
        for t, ct in tt: dr.text((x, gh/2), t, font=ft, fill=t3(C_[ct]), anchor='lm'); x += ft.getlength(t)
        col[gy:gy+gh, gx:gx+gw] = np.asarray(im, np.float32); rough[gy:gy+gh, gx:gx+gw] = PAL[cf][1]
    for k, (a, b) in (('logo_r', ('rojo', 'blanco')), ('logo_b', ('blanco', 'rojo'))): gx, gy, n, _ = RECT[k]; m = disco(n); col[gy:gy+n, gx:gx+n] = mix(np.broadcast_to(C_[b], (n, n, 3)), emblema(n, t3(C_[a]), t3(C_[b])), m); rough[gy:gy+n, gx:gx+n] = .33
    # ---- guardar
    hb = cv2.GaussianBlur(hgt, (0, 0), .8); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.6, b*1.6, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(SAL+'/T_Civia_Color.png', np.uint8(np.clip(col+rng.normal(0, .6, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_Civia_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1])
    cv2.imwrite(SAL+'/T_Civia_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (2048, 2048), interpolation=cv2.INTER_AREA)*255))
if __name__ == '__main__': main()
