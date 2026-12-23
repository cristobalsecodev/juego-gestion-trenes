"""Atlas 4096 de la unidad de cercanias Renfe 447, comun a sus coches M y R (color, normales y rugosidad/metal).
Los dos costados de cada coche usan la misma pintura; lo que se lee (numeros, logotipos) va aparte, en rotulos."""
import os, math, importlib.util, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
sp_ = importlib.util.spec_from_file_location('t252', os.path.join(AQUI, '../../../locomotoras/renfe_252/fuente/texturas.py')); t252 = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(t252)     # el logotipo dibujado para la 252
# ---- medidas que comparten la pintura y la malla. En el coche M las fotos se midieron desde la junta entre el testero y el costado: Y = medida - YJ
YJ = 11.90; HOJA = .82                               # hoja de puerta: cada puerta ocupa 1,64 m
PUERTAS = {'M': (-6.04, -.24, 5.60), 'R': (-5.81, 0., 5.81)}
BANDA = {'M': (1.60-YJ, 23.60-YJ), 'R': (-12.05, 12.05)}; ZV0, ZV1 = 1.86, 2.80          # franja negra de ventanas
ZF, ZG, ZQ, ZT = .89, 1.21, 1.485, 3.42              # bajo de la caja, remate del paragolpes, quiebro del testero y canalon
VL0, VL1 = 2.23, 3.00                                # lunas de la cabina
atras = lambda z: -.15-.12*(z-VL0)/(VL1-VL0)-YJ      # borde trasero de la luna lateral
# ---- reparto del atlas
N = 4096; K = 286                                    # px por metro en costados y testero
Z0, Z1 = .20, 3.46; HS = int((Z1-Z0)*K); PASO = HS+8 # tres tiras: mitad delantera y trasera del M, y medio R
UI = (-13.25, .50, -.02); YC = .62                   # inicio de cada tira; el costado del M se parte detras de la puerta central
FY = 3*PASO; FZ0, FZ1 = .20, 3.82; FW, FH = 3*K, int((FZ1-FZ0)*K)
RX, RY, KR, RS = FW+20, FY, 236, 1.75                # medio techo: a lo largo |y|, a lo ancho el desarrollo desde el eje
PX, PY, PC = RX, RY+int(RS*KR)+12, 64                # paleta
REJ = (RX, PY+3*PC+10, 300, 210); LAM = (RX+310, PY+3*PC+10, 300, 210); VEN = (RX+620, PY+3*PC+10, 210, 210); ROT = (RX+1000, PY, 0, 0)
MOR = (2740, FY+680)                                 # pano en angulo del morro, lado derecho: el mismo del izquierdo con el logotipo del reves
MW, MH = int(1.24*K), int((Z1-1.44)*K)
PAL = {  # nombre: (hex, rugosidad, metal)
 'blanco':('#dedfdb',.32,0),'rojo':('#cf1b22',.32,0),'morado':('#6b2271',.34,0),'visor':('#565b5f',.40,0),'banda':('#0d0f11',.10,0),'faldon':('#4a4d4f',.58,0),'goma2':('#3a3d3f',.75,0),
 'techo':('#6d7275',.62,0),'gris':('#7f8588',.5,0),'equipo':('#4c5254',.55,.2),'lama':('#646b6e',.5,.3),'bastidor':('#4a443c',.8,.1),'negro':('#131415',.7,0),'acero':('#85888a',.38,.9),
 'pulido':('#c3c5c6',.2,1),'rueda':('#38302b',.72,.25),'muelle':('#4a4742',.6,.3),'goma':('#161718',.85,0),'alu':('#a9adaf',.36,.6),'oxido':('#4d3024',.8,.1),'aislador':('#6b2c20',.25,0),'carbon':('#1c1c1d',.5,.2),
 'hierro':('#5d5a55',.6,.4),'cofre':('#474b4d',.7,.1),'interior':('#d9c9a4',.65,0),'suelo':('#5c6064',.85,0),'mesa':('#2c3033',.6,0),'asiento':('#3b3338',.8,0),'cabecero':('#8f887a',.6,0),'barra':('#9a9da0',.3,.8),
 'optica':('#cdd2d4',.12,.9),'optroja':('#5a1215',.15,.1),'piloto':('#e01b1b',.3,0),'cable':('#0f1011',.6,0),'polvo':('#4a4239',.85,.1),'amarillo':('#f0b51d',.4,0),'vidrio':('#14191c',.08,0),'disco':('#6d6a66',.35,.8),
 'led':('#100c08',.12,0),'naranja':('#ff9a24',.4,0),'azul':('#3a3d3f',.6,0),'techo2':('#a02a2c',.5,0)}
names = list(PAL)
def sw(n): i = names.index(n); return ((PX+(i % 14)*PC+PC/2)/N, 1-(PY+(i//14)*PC+PC/2)/N)
def uv_lado(y, z, tira): return (np.clip(((abs(y) if tira == 2 else y)-UI[tira])*K, 1, N-2)/N, 1-(tira*PASO+np.clip((Z1-z)*K, 1, HS-1))/N)
def uv_morro(y, z, s): return uv_lado(y, z, 0) if s > 0 else ((MOR[0]+np.clip((y-UI[0])*K, 1, MW-1))/N, 1-(MOR[1]+np.clip((Z1-z)*K, 1, MH-1))/N)
def uv_frente(x, z): return (np.clip((x+1.5)*K, 1, FW-1)/N, 1-(FY+np.clip((FZ1-z)*K, 1, FH-1))/N)
def uv_techo(y, s): return ((RX+min(abs(y)*KR, N-RX-2))/N, 1-(RY+min(s*KR, RS*KR-2))/N)
def uv_rect(R, a, b): return ((R[0]+2+a*(R[2]-4))/N, 1-(R[1]+2+(1-b)*(R[3]-4))/N)

# ---- rotulos: clave -> (trozos (texto, color), alto en m, fondo). 'renfe*' lleva el logotipo; el ancho sale del texto
FUENTE = '/usr/share/fonts/truetype/liberation/LiberationSans'; LET = {'b': FUENTE+'Narrow-Bold.ttf', 'n': FUENTE+'-Regular.ttf'}
if not os.path.exists(LET['b']): LET['b'] = FUENTE+'-Bold.ttf'
ROTULOS = {'num_M': ((('037', 'blanco'), ('M', 'amarillo')), .19, 'rojo', 'b'), 'num_R': ((('019', 'visor'), ('R', 'amarillo')), .16, 'blanco', 'b'), 'renfe_l': (.86, .325, 'blanco'),
 'dat_M': ((('9-447-037-9   25,4 m   58 t', 'visor'),), .07, 'blanco', 'n'), 'dat_R': ((('7-447-019-9   25,2 m   41 t', 'visor'),), .07, 'blanco', 'n')}
KT = 700; LOGO = {'logo_r': .20, 'logo_b': .21}      # emblema rojo sobre blanco, y blanco sobre rojo
def _colocar():
    R = {}; x, y, fila = ROT[0], ROT[1], 0
    T = [(k, v[0]*KT if len(v) == 3 else sum(ImageFont.truetype(LET[v[3]], int(v[1]*KT*.86)).getlength(t) for t, _ in v[0])+v[1]*KT*.35, v[1]*KT) for k, v in ROTULOS.items()]+[(k, v*KT, v*KT) for k, v in LOGO.items()]
    for k, w, h in T:
        w, h = int(w), int(h)
        if x+w > N-4: x = ROT[0]; y += fila+6; fila = 0
        assert x+w <= N-4, k; R[k] = (x, y, w, h); x += w+6; fila = max(fila, h)
    assert y+fila < N, 'los rotulos no caben'; return R
RECT = _colocar(); assert all(y+h < MOR[1] or x+w < MOR[0] for x, y, w, h in RECT.values()) and MOR[1]+MH < N; ancho = lambda k: RECT[k][2]/KT; alto = lambda k: RECT[k][3]/KT

# ================= PINTURA =================
rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32); C_ = {k: rgb(v[0]) for k, v in PAL.items()}
mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]; aa = lambda d: np.clip(d*K+.5, 0, 1); entre = lambda v, a, b: np.minimum(aa(v-a), aa(b-v))
def poli(U, Z, P):
    """poligono convexo con bordes suaves"""
    P = np.array(P, float); s = np.sign(sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P)))); d = np.full(U.shape, 9., np.float32)
    for a, b in zip(P, np.roll(P, -1, 0)): t = (b-a)/np.hypot(*(b-a)); d = np.minimum(d, s*(t[0]*(Z-a[1])-t[1]*(U-a[0])))
    return aa(d)
def librea(Y, Z, t):
    """decoracion de Cercanias sobre el costado. Y es la coordenada del coche (en el R, |y|)"""
    c = np.broadcast_to(C_['blanco'], Y.shape+(3,)).copy(); br = np.full(Y.shape, .32, np.float32); dp = np.min([np.abs(Y-p) for p in PUERTAS[t]], 0); fuera = aa(dp-HOJA)
    P = lambda *p: poli(Y, Z, [(a-YJ, b) for a, b in p]); cab = t == 'M'
    r, m = entre(Z, 1.415, 1.485)*fuera, entre(Z, 1.225, 1.345)*fuera
    if cab: r = np.maximum(r*aa(Y+YJ-.95), P((.60, 1.485), (1.08, 1.485), (1.0, 1.415), (.555, .80), (-.06, .80))); m = np.maximum(m*aa(Y+YJ-1.45), P((1.17, 1.345), (1.62, 1.345), (1.51, 1.225), (1.07, .80), (.62, .80)))
    c = mix(c, C_['rojo'], r); c = mix(c, C_['morado'], m); c = mix(c, C_['rojo'], entre(Z, 3.205, 3.29)*(aa(Y+YJ-.80) if cab else 1))
    a, b = BANDA[t]; v = np.minimum(entre(Z, ZV0, ZV1), entre(Y, a, b)); c = mix(c, C_['banda'], v); br = br*(1-v)+.10*v
    v = np.minimum(entre(Z, ZV0-.02, ZV1+.02), entre(dp, .685, HOJA)); c = mix(c, C_['visor'], v); br = br*(1-v)+.4*v                          # montantes grises de las puertas
    if cab:                                          # rojo de la cabina, paralelogramo gris y luna lateral
        c = mix(c, C_['rojo'], np.maximum(P((-2, 3.6), (1.30, 3.6), (.81, 3.19), (.72, 3.09), (-.21, 2.135), (-2, 2.135)), P((-2, 2.23), (-.12, 2.23), (-.21, 2.135), (-2, 2.135)))); v = P((-.21, 2.135), (.54, 2.135), (1.44, 3.05), (1.44, 3.09), (.72, 3.09)); c = mix(c, C_['visor'], v)
        v = np.minimum(entre(Z, VL0-.015, VL1+.03), aa(atras(Z)+.03-Y)); c = mix(c, C_['banda'], v); br = br*(1-v)+.10*v
        v = np.minimum(entre(Z, ZF, ZG), aa(-YJ-.012-Y)); c = mix(c, C_['goma2'], v); br = br*(1-v)+.75*v
    g = aa(ZF-Z)*fuera; c = mix(c, C_['faldon'], g); br = br*(1-g)+.58*g; te = aa(Z-ZT+.012)*(aa(Y+YJ-1.10) if cab else 1); return mix(c, C_['techo'], te), br*(1-te)+.6*te

def emblema(n, disco, trazo):
    """disco con el trazo en espiral de Cercanias, simplificado (el mismo de la Civia)"""
    q = 4*n; im = Image.new('RGB', (q, q), disco); d = ImageDraw.Draw(im); r = lambda k: (q*(.5-k), q*(.5-k), q*(.5+k), q*(.5+k)); d.arc(r(.34), -60, 215, trazo, int(q*.125)); d.ellipse((q*.40, q*.24, q*.62, q*.46), trazo); return np.asarray(im.resize((n, n), Image.LANCZOS), np.float32)
def disco(n): y, x = np.mgrid[:n, :n]+.5; return np.clip(n/2-1-np.hypot(x-n/2, y-n/2), 0, 1).astype(np.float32)

def main():
    rng = np.random.default_rng(4); t3 = lambda c: tuple(int(v) for v in c)
    def ruido(h, w, sx, sy, seed):
        q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    SU = rgb('#574d41'); col = np.zeros((N, N, 3), np.float32)+C_['blanco']; rough = np.full((N, N), .5, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32)
    # ---- costados
    for i, t in enumerate(('M', 'M', 'R')):
        Y, Z = np.meshgrid(((np.arange(N)+.5)/K+UI[i]).astype(np.float32), (Z1-(np.arange(PASO)+.5)/K).astype(np.float32)); c, br = librea(Y, Z, t); st = ruido(PASO, N, 3, 90, 10+i); m = ruido(PASO, N, 70, 45, 20+i); f = ruido(PASO, N, 4, 4, 30+i)
        d = np.clip(.020+.012*m+.012*st+.22*np.clip((1.15-Z)/.6, 0, 1)**1.5*(1+.35*m)+.07*np.exp(-((Z-3.38)/.05)**2)*(1+.6*st), 0, .5); c = mix(c, SU, d); c *= (1+.007*f)[..., None]; H = np.zeros(Y.shape, np.float32)
        X = lambda v: int((v-UI[i])*K); Q = lambda v: int((Z1-v)*K); dp = np.min([np.abs(Y-p) for p in PUERTAS[t]], 0); L = np.zeros(Y.shape, np.uint8)
        cv2.line(H, (0, Q(1.47)), (N, Q(1.47)), -1.2, 3); cv2.line(H, (0, Q(3.405)), (N, Q(3.405)), 1.3, 3)          # acanaladura del costado y canalon
        for a, b in (((-10.75, -7.05), (6.55, 10.5)) if t == 'M' else ((6.75, 10.4),)):                              # registro sobre cada bogie
            if a > UI[i]-1 and b < UI[i]+15: cv2.polylines(L, [np.int32([(X(a-.12), Q(ZF)), (X(a), Q(1.085)), (X(b), Q(1.085)), (X(b), Q(ZF))])], False, 255, 2, cv2.LINE_AA)
        if i == 0:                                                                                                   # union del testero con el costado, nervios del paragolpes y pasamanos
            cv2.line(L, (X(-YJ), Q(3.40)), (X(-YJ), Q(.25)), 255, 2, cv2.LINE_AA); H += 2.5*np.minimum(entre(Z, .92, 1.18), entre(Y, -YJ-.95, -YJ-.05))*((Y*K/11) % 1 < .5)
            cv2.rectangle(L, (X(-YJ+.955), Q(2.16)), (X(-YJ+1.005), Q(1.52)), 255, -1); cv2.rectangle(L, (X(-YJ-.19), Q(1.62)), (X(-YJ-.13), Q(1.50)), 255, -1)
            for a, b, z0, z1 in ((.24, .53, .95, 1.09), (.22, .47, .55, .70)): cv2.rectangle(L, (X(a-YJ), Q(z1)), (X(b-YJ), Q(z0)), 255, -1)
            cv2.circle(L, (X(.10-YJ), Q(1.02)), int(.035*K), 255, 2, cv2.LINE_AA)
        for p in PUERTAS[t]:                                                                                         # rejilla de ventilacion sobre la puerta central
            if abs(p) < 1 and UI[i]-1 < p-.3: cv2.rectangle(L, (X(p-.24), Q(3.365)), (X(p+.24), Q(3.315)), 255, -1); [cv2.line(H, (X(p-.24), Q(3.32+.012*k)), (X(p+.24), Q(3.32+.012*k)), 2., 1) for k in range(4)]
        j = L.astype(np.float32)/255; H -= 1.5*j; c = mix(c, C_['negro'], .80*j)
        c *= (1-.30*np.clip(-H, 0, 1))[..., None]; H += .10*m*np.clip((1.8-Z)/.4, 0, 1); r_ = np.clip(br+.03*m+.3*d, .05, 1)
        if i == 0:                                                                                                   # logotipo del morro
            q = np.uint8(np.clip(c[:MH, :MW], 0, 255)); pil = Image.fromarray(q); t252.pon_renfe(pil, X(-YJ-.88), Q(1.80), .56*K/4.20, .56*K/4.20, t3(C_['morado'])); inv = Image.fromarray(q[:, ::-1]); t252.pon_renfe(inv, MW-X(-YJ-.32), Q(1.80), .56*K/4.20, .56*K/4.20, t3(C_['morado']))
            c[:MH, :MW] = np.asarray(pil, np.float32); a, b = MOR; col[b:b+MH, a:a+MW] = np.asarray(inv, np.float32)[:, ::-1]; rough[b:b+MH, a:a+MW] = r_[:MH, :MW]; hgt[b:b+MH, a:a+MW] = H[:MH, :MW]
        sl = slice(i*PASO, (i+1)*PASO); col[sl] = c; rough[sl] = r_; hgt[sl] = H
    # ---- testero, visto de frente
    X, Z = np.meshgrid((np.arange(FW)+.5)/K-1.5, FZ1-(np.arange(FH)+.5)/K); X, Z = X.astype(np.float32), Z.astype(np.float32); c = np.broadcast_to(C_['blanco'], X.shape+(3,)).copy(); br = np.full(X.shape, .32, np.float32); H = np.zeros(X.shape, np.float32)
    c = mix(c, C_['rojo'], aa(Z-2.135)); v = entre(Z, VL0-.015, VL1+.03); c = mix(c, C_['banda'], v); br = br*(1-v)+.08*v
    v = aa(ZG-Z); c = mix(c, C_['goma2'], v); br = br*(1-v)+.75*v; v = aa(ZF-Z); c = mix(c, C_['faldon'], v); Q = lambda x, z: (int((x+1.5)*K), int((FZ1-z)*K)); cv2.line(H, Q(-1.5, ZQ), Q(1.5, ZQ), -1.2, 3); cv2.line(H, Q(-1.5, .47), Q(1.5, .47), -1., 2)
    pil = Image.fromarray(np.uint8(np.clip(c, 0, 255))); dr = ImageDraw.Draw(pil)
    def caja_(x0, x1, z0, z1, r, cc): a, b = Q(x0, z1), Q(x1, z0); dr.rounded_rectangle((*a, *b), int(r*K), fill=t3(C_[cc]))
    caja_(-.575, .575, 3.105, 3.305, .02, 'negro'); caja_(-.555, .555, 3.125, 3.285, .01, 'led'); f = ImageFont.truetype(LET['b'], int(.15*K)); dr.text(Q(0, 3.205), 'CERCANÍAS', font=f, fill=t3(C_['naranja']), anchor='mm')
    f = ImageFont.truetype(LET['b'], int(.205*K)); x, z = Q(-1.09, 3.165); dr.text((x, z), '037', font=f, fill=t3(C_['blanco']), anchor='lm'); dr.text((x+f.getlength('037'), z), 'M', font=f, fill=t3(C_['amarillo']), anchor='lm')
    t252.pon_renfe(pil, (1.5-.385)*K, (FZ1-1.86)*K, .77*K/4.20, .77*K/4.20, t3(C_['morado'])); c = np.asarray(pil, np.float32).copy(); n = int(.25*K); e = emblema(n, t3(C_['rojo']), t3(C_['blanco'])); a, b = Q(0, 1.65); q = (slice(b-n//2, b-n//2+n), slice(a-n//2, a-n//2+n)); c[q] = mix(c[q], e, disco(n))
    m = ruido(FH, FW, 45, 45, 42); f = ruido(FH, FW, 3, 3, 43); st = ruido(FH, FW, 3, 70, 44); d = np.clip(.018+.010*m+.008*st+.18*np.clip((1.05-Z)/.7, 0, 1)*(1+.4*m+.3*st)+.09*(f > 2.7), 0, .5); c = mix(c, SU, d); sl = (slice(FY, FY+FH), slice(0, FW)); col[sl] = c*(1-.35*np.clip(-H, 0, 1))[..., None]; rough[sl] = np.clip(br+.02*m+.25*d, .05, 1); hgt[sl] = H
    # ---- techo: gris, con polvo hacia el eje y juntas de las chapas
    h, w = int(RS*KR), N-RX; Y, S = np.meshgrid((np.arange(w)+.5)/KR, (np.arange(h)+.5)/KR); m = ruido(h, w, 60, 25, 51); f = ruido(h, w, 4, 4, 52); st = ruido(h, w, 4, 60, 53)
    c = mix(np.broadcast_to(C_['techo'], Y.shape+(3,)), rgb('#4a4640'), np.clip(.14+.09*m+.03*f+.05*st+.30*np.clip((1.15-S)/.35, 0, 1), 0, .75)); H = np.zeros((h, w), np.float32)
    for v in np.arange(1.1, 13, 2.9): cv2.line(H, (int(v*KR), 0), (int(v*KR), h), .8, 3)
    cv2.line(H, (0, int(1.22*KR)), (w, int(1.22*KR)), -.7, 2); sl = (slice(RY, RY+h), slice(RX, RX+w)); col[sl] = c; rough[sl] = .64+.04*m; hgt[sl] = H+.08*f
    # ---- paleta
    for i, n in enumerate(names):
        hx, r_, m_ = PAL[n]; q = (slice(PY+(i//14)*PC, PY+(i//14+1)*PC), slice(PX+(i % 14)*PC, PX+(i % 14+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_
        if n in ('blanco', 'rojo', 'faldon'): col[q] = mix(col[q], SU, np.full(col[q].shape[:2], .025, np.float32))
    # ---- rejilla del techo, lamas de los bajos y ventilador
    gx, gy, gw, gh = REJ; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); b = np.minimum(np.minimum(X2, gw-X2), np.minimum(Y2, gh-Y2)) < 6; g = (X2 % 10 < 3) | (Y2 % 10 < 3); q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = np.where(b[..., None], C_['lama'], np.where(g[..., None], rgb('#474c4e'), rgb('#1a1c1d'))); rough[q] = .65; hgt[q] = np.where(b, 4, 3*g)
    gx, gy, gw, gh = LAM; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); t = (Y2*8/gh) % 1; b = np.minimum(np.minimum(X2, gw-X2), np.minimum(Y2, gh-Y2)) < 12; lam = np.where(t < .55, 1, .22); q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = C_['cofre']*np.where(b, 1, lam)[..., None]; rough[q] = .7; hgt[q] = np.where(b, 5, 5*(t < .55))
    gx, gy, gw, gh = VEN; X2, Y2 = np.meshgrid(np.arange(gw)-gw/2, np.arange(gh)-gh/2); r = np.hypot(X2, Y2); a = r % 13 < 4; q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = np.where((r > 98)[..., None], C_['cofre'], np.where(a[..., None], rgb('#4a4e50'), rgb('#101112'))); rough[q] = .65; hgt[q] = np.where(r > 98, 5, 3*a)
    # ---- rotulos, con el fondo del tono que tiene la pintura en su sitio
    def tono(y, z, an, al): x0, x1, a, b = int((y-an/2-UI[0])*K), int((y+an/2-UI[0])*K), int((Z1-z-al/2)*K), int((Z1-z+al/2)*K); return col[a:b, x0:x1].reshape(-1, 3).mean(0)
    SITIO = {'num_M': (.20-YJ, 3.27, .06, .04), 'num_R': (-9.6, 3.0, .8, .2), 'renfe_l': (1.98-YJ, 2.985, .8, .25), 'dat_M': (-3.1, 1.02, .8, .06), 'dat_R': (-3.1, 1.02, .8, .06), 'logo_r': (-3.1, 3.03, .2, .2), 'logo_b': (.60-YJ, 1.36, .05, .05)}
    for k, v in ROTULOS.items():
        gx, gy, gw, gh = RECT[k]; cf = v[2]; im = Image.new('RGB', (gw, gh), t3(tono(*SITIO[k])+.5))
        if len(v) == 3: e = (gw-6)/4.20; t252.pon_renfe(im, 3, gh*.70, e, e, t3(C_['morado']))
        else:
            dr = ImageDraw.Draw(im); ft = ImageFont.truetype(LET[v[3]], int(gh*.86)); x = gh*.17
            for t, ct in v[0]: dr.text((x, gh/2), t, font=ft, fill=t3(C_[ct]), anchor='lm'); x += ft.getlength(t)
        col[gy:gy+gh, gx:gx+gw] = np.asarray(im, np.float32); rough[gy:gy+gh, gx:gx+gw] = PAL[cf][1]
    for k, (a, b) in (('logo_r', ('rojo', 'blanco')), ('logo_b', ('blanco', 'rojo'))): gx, gy, n, _ = RECT[k]; fo = tono(*SITIO[k]); col[gy:gy+n, gx:gx+n] = mix(np.broadcast_to(fo, (n, n, 3)), emblema(n, t3(C_[a]), t3(fo)), disco(n)); rough[gy:gy+n, gx:gx+n] = .32
    # ---- guardar
    hb = cv2.GaussianBlur(hgt, (0, 0), .8); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.6, b*1.6, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(SAL+'/T_447_Color.png', np.uint8(np.clip(col+rng.normal(0, .6, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_447_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1])
    cv2.imwrite(SAL+'/T_447_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (2048, 2048), interpolation=cv2.INTER_AREA)*255))
if __name__ == '__main__': main()
