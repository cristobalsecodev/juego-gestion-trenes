"""Atlas 4096 de la unidad Renfe 440-096, comun a sus tres coches (color, normales y rugosidad/metal)."""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
N = 4096; K = 286                                    # px por metro en costados y testero
Z0, Z1 = .55, 3.30; HS = int((Z1-Z0)*K); PASO = HS+8 # tres tiras de medio costado, una debajo de otra
UA, UB, YC = -13.35, .80, .86                        # inicio de las tiras delantera y trasera; los costados se parten en y = YC
FY = 3*PASO; FZ0, FZ1 = .45, 3.72; FW, FH = 3*K, int((FZ1-FZ0)*K)
RX, RY, KR, RS = FW+20, FY, 236, 1.75                # medio techo: a lo largo |y|, a lo ancho el desarrollo desde el eje
PX, PY, PC = RX, RY+int(RS*KR)+12, 64                # paleta
RES = (RX, PY+3*PC+10, 620, 210); LAM = (RX+630, PY+3*PC+10, 420, 210); ROT = (RX+1070, PY, 0, 0)   # resistencias, lamas y comienzo de los rotulos
ZF, ZG = 1.62, 1.97                                  # franja del testero; en los costados solo ocupa la mitad de arriba
FR = (1.80, 1.97); AL = (3.165, 3.235)               # franja del costado y filete bajo el techo
PAL = {  # nombre: (hex, rugosidad, metal)
 'azul':('#1c62ad',.38,0),'amarillo':('#f9ba0c',.38,0),'techo':('#8a9498',.62,0),'gris':('#6f7a7f',.6,0),'bastidor':('#2b2c2c',.75,.1),'negro':('#141516',.7,0),
 'acero':('#85888a',.38,.9),'pulido':('#c3c5c6',.2,1),'rueda':('#38302b',.72,.25),'muelle':('#33383b',.5,.3),'goma':('#111212',.85,0),'alu':('#c9cccd',.34,.7),
 'rojo':('#b3231c',.42,0),'oxido':('#4d3024',.8,.1),'aislador':('#4a241c',.22,0),'carbon':('#1c1c1d',.5,.2),'hierro':('#4d4741',.6,.5),'cofre':('#3c4143',.7,.1),
 'interior':('#cdbb92',.7,0),'suelo':('#6d6a62',.85,0),'mesa':('#34393b',.6,0),'skai':('#8a1a22',.45,0),'optica':('#cdd2d4',.12,.9),'optroja':('#8c1216',.15,.1),'piloto':('#d8481c',.3,0),
 'cable':('#0f1011',.6,0),'polvo':('#4a4239',.85,.1),'espejo':('#aeb9bf',.05,1),'blanco':('#e4e4de',.4,0),'vidrio':('#14191c',.08,0),'cebado':('#8d7a55',.6,.4)}
names = list(PAL)
def sw(n): i = names.index(n); return ((PX+(i % 14)*PC+PC/2)/N, 1-(PY+(i//14)*PC+PC/2)/N)
def uv_lado(y, z, tira):                             # tira 0 y 2: mitad delantera de cada costado; tira 1: mitad trasera
    return (np.clip((y-(UB if tira == 1 else UA))*K, 1, N-2)/N, 1-(tira*PASO+np.clip((Z1-z)*K, 1, HS-1))/N)
def uv_frente(x, z): return (np.clip((x+1.5)*K, 1, FW-1)/N, 1-(FY+np.clip((FZ1-z)*K, 1, FH-1))/N)
def uv_techo(y, s): return ((RX+min(abs(y)*KR, N-RX-2))/N, 1-(RY+min(s*KR, RS*KR-2))/N)
def uv_rect(R, a, b): return ((R[0]+2+a*(R[2]-4))/N, 1-(R[1]+2+(1-b)*(R[3]-4))/N)

# ---- rotulos: clave -> (texto, alto del rectangulo en m, color de letra, color de fondo); el ancho sale del texto
COCHES = {'M': ('9-440-096-6', '26,747 m   60 t   68 plazas'), 'Ri': ('7-440-096-6', '26,670 m   40,4 t   100 plazas'), 'Rc': ('8-440-096-6', '26,747 m   50 t   92 plazas')}
ROTULOS = {'renfe_f': ('RENFE', .11, 'amarillo', 'azul'), 'renfe_l': ('RENFE', .17, 'amarillo', 'azul'), 'caf': ('CAF', .10, 'blanco', 'rojo')}
for c_, (n_, d_) in COCHES.items(): ROTULOS['num_'+c_] = (n_, .15, 'amarillo', 'azul'); ROTULOS['dat_'+c_] = (d_, .075, 'blanco', 'azul')
KT = 900; FUENTE = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
def _colocar():
    R = {}; x, y, fila = ROT[0], ROT[1], 0
    for k, (t, h, *_ ) in ROTULOS.items():
        ph = int(h*KT); w = int(ImageFont.truetype(FUENTE, int(ph*.86)).getlength(t))+int(ph*.5)
        if x+w > N-4: x = ROT[0]; y += fila+6; fila = 0
        R[k] = (x, y, w, ph); x += w+6; fila = max(fila, ph)
    assert y+fila < N, 'los rotulos no caben'; return R
RECT = _colocar(); ancho = lambda k: RECT[k][2]/KT; alto = lambda k: RECT[k][3]/KT

def main():
    rng = np.random.default_rng(4); rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)
    def ruido(h, w, sx, sy, seed):
        q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]
    aa = lambda d: np.clip(d*K+.5, 0, 1)
    A, Y, T, SU = rgb(PAL['azul'][0]), rgb(PAL['amarillo'][0]), rgb(PAL['techo'][0]), rgb('#4a4238')
    col = np.zeros((N, N, 3), np.float32)+A; rough = np.full((N, N), .5, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32)
    # ---- costados
    for r in range(3):
        o = r*PASO; y = (np.arange(N)+.5)/K+(UB if r == 1 else UA); z = Z1-(np.arange(PASO)+.5)/K; U, Z = np.meshgrid(y.astype(np.float32), z.astype(np.float32))
        fr = np.minimum(aa(Z-FR[0]), aa(FR[1]-Z))
        if r != 1: fr = fr*aa(np.abs(U)-.47-(FR[1]-Z)*.55)                                  # hueco de la franja para el rotulo central
        c = mix(np.broadcast_to(A, U.shape+(3,)), Y, np.maximum(fr, np.minimum(aa(Z-AL[0]), aa(AL[1]-Z)))); c = mix(c, T, aa(Z-AL[1]))
        st = ruido(PASO, N, 3, 90, 10+r); m = ruido(PASO, N, 70, 45, 20+r); f = ruido(PASO, N, 4, 4, 30+r)
        d = np.clip(.035+.02*m+.022*st+.24*np.clip((1.15-Z)/.5, 0, 1)**1.4*(1+.35*m)+.10*np.exp(-((Z-AL[0]+.03)/.05)**2)*(1+.6*st), 0, .6)
        c = mix(c, SU, d); c *= (1+.010*f)[..., None]; H = np.zeros(U.shape, np.float32)
        X = lambda v: int((v-(UB if r == 1 else UA))*K); Q = lambda v: int((Z1-v)*K)
        cv2.line(H, (0, Q(1.15)), (N, Q(1.15)), -1., 2); cv2.line(H, (0, Q(3.155)), (N, Q(3.155)), 1.2, 3)          # pliegue bajo y canalon
        for v in (-11.95, -10.9, -8.0, -6.25, -4.0, -2.5, 2.5, 4.0, 6.25, 8.0, 9.6, 11.3): cv2.line(H, (X(v), Q(3.15)), (X(v), Q(.7)), .22, 2)
        c *= (1-.35*np.clip(-H, 0, 1))[..., None]; H += .22*m*np.clip((1.9-Z)/.4, 0, 1)                                      # abolladuras suaves
        sl = slice(o, o+PASO); col[sl] = c; rough[sl] = np.where(Z > AL[1], .6, .36+.04*m+.35*d); hgt[sl] = H
    # ---- testero
    x = (np.arange(FW)+.5)/K-1.5; z = FZ1-(np.arange(FH)+.5)/K; X_, Zf = np.meshgrid(x.astype(np.float32), z.astype(np.float32))
    am = np.maximum(aa(Zf-3.18), np.minimum(aa(Zf-ZF), aa(ZG-Zf))); c = mix(np.broadcast_to(A, X_.shape+(3,)), Y, am); st = ruido(FH, FW, 3, 60, 41); m = ruido(FH, FW, 45, 45, 42)
    d = np.clip(.03+.015*m+.010*st+.16*np.clip((1.25-Zf)/.6, 0, 1)*(1+.4*m), 0, .5); c = mix(c, SU, d); H = np.zeros((FH, FW), np.float32); cv2.line(H, (0, int((FZ1-.84)*K)), (FW, int((FZ1-.84)*K)), -1.2, 3)
    sl = (slice(FY, FY+FH), slice(0, FW)); col[sl] = c*(1-.35*np.clip(-H, 0, 1))[..., None]; rough[sl] = .36+.03*m+.3*d; hgt[sl] = H
    # ---- techo: gris, con polvo pardo hacia el eje y juntas de las chapas
    h, w = int(RS*KR), N-RX; y = (np.arange(w)+.5)/KR; s = (np.arange(h)+.5)/KR; Y_, S_ = np.meshgrid(y, s); m = ruido(h, w, 60, 25, 51); f = ruido(h, w, 4, 4, 52); st = ruido(h, w, 4, 60, 53)
    c = mix(np.broadcast_to(T, Y_.shape+(3,)), rgb('#5b5044'), np.clip(.16+.10*m+.04*f+.05*st+.22*np.clip((.9-S_)/.5, 0, 1), 0, .7)); H = np.zeros((h, w), np.float32)
    for v in np.arange(.9, 13.3, 1.73): cv2.line(H, (int(v*KR), 0), (int(v*KR), h), .9, 3)
    cv2.line(H, (0, int(1.24*KR)), (w, int(1.24*KR)), -.8, 2); sl = (slice(RY, RY+h), slice(RX, RX+w)); col[sl] = c*(1-.3*np.clip(-H, 0, 1))[..., None]; rough[sl] = .68+.04*m; hgt[sl] = H+.08*f
    # ---- paleta
    for i, n in enumerate(names):
        hx, r_, m_ = PAL[n]; q = (slice(PY+(i//14)*PC, PY+(i//14+1)*PC), slice(PX+(i % 14)*PC, PX+(i % 14+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_
    # ---- bloque de resistencias: cajas con filas de aisladores claros, y lamas de ventilacion
    gx, gy, gw, gh = RES; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); cx = X2 % (gw/3); fila = (Y2-20) % 60; b = (cx < 12) | (Y2 < 12) | (Y2 > gh-12); ais = (np.abs(fila-30) < 9) & ((cx-20) % 26 < 17) & (cx > 20); reja = (Y2 % 12) < 5
    q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = np.where(b[..., None], rgb('#59636a'), np.where(ais[..., None], rgb('#a9aaa2'), np.where(reja[..., None], rgb('#3b4044'), rgb('#1a1c1e')))); rough[q] = .7; hgt[q] = np.where(b, 5, np.where(ais, 4, 2*reja))
    gx, gy, gw, gh = LAM; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); t = (Y2*9/gh) % 1; lam = np.clip(t*1.5, 0, 1)*(t < .78); b = (np.minimum(X2, gw-X2) < 9) | (np.abs(X2-gw/2) < 5); q = (slice(gy, gy+gh), slice(gx, gx+gw))
    col[q] = rgb('#4b5154')*np.where(b, .95, .2+.7*lam)[..., None]; rough[q] = .7; hgt[q] = np.where(b, 5, 4*lam)
    # ---- rotulos
    for k, (t, _, ct, cf) in ROTULOS.items():
        gx, gy, gw, gh = RECT[k]; im = Image.new('RGB', (gw, gh), tuple(int(v) for v in mix(rgb(PAL[cf][0])[None], SU, np.array([.045 if cf == 'azul' else 0]))[0])); dr = ImageDraw.Draw(im)
        dr.text((gw/2, gh/2), t, font=ImageFont.truetype(FUENTE, int(gh*.86)), fill=tuple(int(v) for v in rgb(PAL[ct][0])), anchor='mm')
        if k == 'caf': dr.rectangle((2, 2, gw-3, gh-3), outline=(230, 230, 224), width=3)
        col[gy:gy+gh, gx:gx+gw] = np.asarray(im, np.float32); rough[gy:gy+gh, gx:gx+gw] = .38
    # ---- guardar
    hb = cv2.GaussianBlur(hgt, (0, 0), .8); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.6, b*1.6, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(SAL+'/T_440_Color.png', np.uint8(np.clip(col+rng.normal(0, .8, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_440_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1])
    cv2.imwrite(SAL+'/T_440_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (2048, 2048), interpolation=cv2.INTER_AREA)*255))
if __name__ == '__main__': main()
