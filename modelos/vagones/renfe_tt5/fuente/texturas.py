"""Atlas 4096 de la tolva de cereales TT5 (color, normales, rugosidad/metal) y textura repetible del grano."""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
N = 4096; LM = 14.4; K = N/LM                        # px por metro
Z0, Z1 = 1.0, 4.22; HS = int((Z1-Z0)*K)              # tira lateral: una por costado
TECHO = (2*(HS+8), 440); ROJO = (TECHO[0]+448, 420); SUCIO = (ROJO[0]+428, 360); INT = (SUCIO[0]+368, 400)     # zonas genericas: (fila, alto)
PY = INT[0]+408; PC = 72
PAL = {  # nombre: (hex, rugosidad, metal)
 'negro':('#1b1a19',.65,0),'acero':('#85827d',.38,.9),'pulido':('#c3c4c4',.2,1),'rueda':('#3a2c25',.75,.25),'muelle':('#4b2f25',.62,.2),
 'goma':('#121212',.85,0),'hierro':('#544a42',.6,.5),'naranja':('#b8401c',.5,0),'blanco':('#d9d6cc',.5,0),'tope':('#2f2f2e',.42,.6),
 'grasa':('#1a1714',.35,.1),'amarillo':('#d2a01c',.5,0),'polvo':('#33291f',.85,0),'zapata':('#4a3a30',.8,.3)}
names = list(PAL)
CHAPA = (1060, PY, 330, 330); FRENTE = (1410, PY, 900, 350); FX, FZ0, FZ1 = 1.60, 3.0, 4.24      # chapa estriada y testero rotulado (metros que abarca)
def sw(n): return ((names.index(n)*PC+PC/2)/N, 1-(PY+PC/2)/N)
def uv_lado(y, z, s):                                              # s = +1 costado +X, -1 costado -X
    r = 0 if s > 0 else HS+8; return (np.clip((s*y+LM/2)*K, 1, N-1)/N, 1-(r+np.clip((Z1-z)*K, 1, HS-1))/N)
def uv_zona(Z, u, v):                                              # metros, con repeticion en espejo
    def esp(t, L): t = abs(t) % (2*L); return min(t, 2*L-t)
    return (np.clip(esp(u, LM)*K, 2, N-2)/N, 1-(Z[0]+2+np.clip(esp(v, (Z[1]-6)/K)*K, 0, Z[1]-6))/N)
def uv_rect(R, a, b): return ((R[0]+3+a*(R[2]-6))/N, 1-(R[1]+3+(1-b)*(R[3]-6))/N)
def uv_frente(x, z, e): return uv_rect(FRENTE, (-e*x+FX)/(2*FX), (z-FZ0)/(FZ1-FZ0))      # e = -1 extremo 1, +1 extremo 2

def digito(n):                                                     # digito de control UIC
    t = 0
    for i, c in enumerate(n): d = int(c)*(2 if i % 2 == 0 else 1); t += d//10+d % 10
    return str(-t % 10)
assert digito('81710662001') == '3' and digito('81710662400') == '7'   # extremos de la serie en la ficha de Renfe
NUM = '81710662137'; NUM = f'{NUM[:2]} {NUM[2:4]} {NUM[4:7]} {NUM[7]} {NUM[8:11]}-{digito(NUM)}'; NAC = '571.437'     # el mismo vagon en las dos numeraciones

def main(c_):
    ruido, mix, sm, rgb = c_.ruido, c_.mix, c_.sm, c_.rgb
    col = np.zeros((N, N, 3), np.float32)+rgb('#7c3a26'); rough = np.full((N, N), .6, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32)
    BAJO = [rgb(h) for h in ('#6f2d20', '#823c29', '#5b261c')]; ALTO = [rgb(h) for h in ('#a2452a', '#b45838', '#8b3a25')]       # la parte alta, repintada, es mas clara en la foto
    OX, CB, GRANO = map(rgb, ('#43261a', '#2a2119', '#b79f74')); W = (214, 208, 196); TIPO = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
    def rotular(c, dibuja, n1, st):                                # letras algo gastadas
        im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); dibuja(ImageDraw.Draw(im)); t = np.asarray(im, np.float32); ch = np.abs(t-c).sum(2) > 12; return mix(c, t, np.clip(.88-.14*n1-.09*st, .4, 1)*ch)
    # ---- costados
    for row, s in ((0, 1), (1, -1)):
        h = HS+8; o = row*h; a = c_.pintura(h, N, BAJO, OX, 100+row*20); b = c_.pintura(h, N, ALTO, OX, 140+row*20, .35); st, m = a[3], a[4]
        y = s*((np.arange(N)+.5)/K-LM/2); z = Z1-(np.arange(h)+.5)/K; Y, Zz = np.meshgrid(y.astype(np.float32), z.astype(np.float32)); n1 = ruido(h, N, 40, 25, 150+row); g = ruido(h, N, 130, 110, 155+row)
        k = sm(3.03, 3.07, Zz); c = mix(a[0], b[0], k); r = a[1]*(1-k)+b[1]*k; H = a[2]*(1-k)+b[2]*k
        c = mix(c, CB, np.clip(sm(3.0, 1.5, Zz)*(.13+.16*g)+.30*np.exp(-((Zz-1.60)/.10)**2)*(1+.5*n1)+.38*sm(1.30, 1.0, Zz)*(1+.4*n1)+.04, 0, .75))      # mugre
        c = mix(c, GRANO, np.clip(.24*sm(3.3, 4.2, Zz)*sm(.2, 1.7, st+.5*n1)+.07*sm(1.2, 2.2, st)*(Zz < 3.03), 0, .4))                                  # polvo de grano que escurre desde la boca
        for yy in np.arange(-4.5, 4.6, 1.5): x = int((yy+LM/2)*K); cv2.line(H, (x, int((Z1-4.02)*K)), (x, int((Z1-1.58)*K)), .8, 2, cv2.LINE_AA)       # soldaduras
        cv2.line(H, (0, int((Z1-3.36)*K)), (N, int((Z1-3.36)*K)), .7, 2); H += 1.5*ruido(h, N, 60, 60, 160+row)*((Zz > 1.62) & (Zz < 3.0))             # y abolladuras suaves
        def dib(d):
            X = lambda q: (q+LM/2)*K; Q = lambda q: (Z1-q)*K; F = lambda h_: ImageFont.truetype(TIPO, int(h_*K*1.38)); T = lambda x, zz, t, h_, f=W: d.text((X(x), Q(zz)), t, font=F(h_), fill=f)
            T(-3.25, 2.62, 'RENFE', .13); T(-3.25, 2.44, NUM, .085); T(-3.25, 2.30, 'Tagpp', .105); d.rectangle((X(-3.24), Q(2.13), X(-3.06), Q(1.74)), outline=W, width=3)
            T(-2.05, 2.30, '75,0 m³', .085); T(-2.05, 2.16, '24 000 kg', .075); T(-2.05, 2.02, 'CEREALES', .085)
            bx, bz, cw, rh = 1.95, 2.30, .25, .12                  # cuadro de cargas: 16/18/20 t por eje menos la tara
            for i, fl in enumerate((('', 'A', 'B', 'C'), ('S', '40,0', '48,0', '56,0'))):
                for j, t in enumerate(fl):
                    p, q = (X(bx+j*cw), Q(bz-i*rh)), (X(bx+(j+1)*cw), Q(bz-(i+1)*rh)); d.rectangle((*p, *q), outline=W, width=2); f = F(.070); d.text(((p[0]+q[0])/2-f.getlength(t)/2, p[1]+.016*K), t, font=f, fill=W)
            x, q, e = X(.75), Q(2.62), .15*K; A = (214, 164, 38); d.polygon([(x, q-e*1.7), (x+e, q), (x, q+e*1.7), (x-e, q)], outline=A, width=9); d.rectangle((x-e*1.15, q-e*.34, x+e*1.15, q+e*.34), fill=A); f = F(.066); d.text((x-f.getlength('RENFE')/2, q-.045*K), 'RENFE', font=f, fill=(70, 32, 22))   # rombo amarillo
            T(-6.05, 1.215, f'TT {NAC}', .07); T(-2.35, 1.205, NUM, .06); T(-.35, 1.205, '14,16 m', .055); T(1.35, 1.205, '8,87 m', .055); T(3.2, 1.21, 'REV', .055); d.rectangle((X(3.42), Q(1.215), X(3.92), Q(1.13)), outline=W, width=2)
            for i in range(8):
                for j in range(3): x_ = X(4.55+i*.055); d.polygon([(x_, Q(1.225-.045*j)), (x_+.035*K, Q(1.225-.045*j)), (x_+.05*K, Q(1.195-.045*j)), (x_+.015*K, Q(1.195-.045*j))], fill=W)
        q = slice(o, o+h); col[q] = rotular(c, dib, n1, st); rough[q] = r; hgt[q] = H
    # ---- zonas genericas
    zona = lambda Z: slice(Z[0], Z[0]+Z[1])
    def polvo(Z, tonos, seed, mugre, grano):
        h = Z[1]; c, r, H, st, m = c_.pintura(h, N, tonos, OX, seed, .4); n = ruido(h, N, 30, 30, seed+10); q = zona(Z); c = mix(c, CB, np.clip(mugre+.10*n+.05*st, 0, .6)); col[q] = mix(c, GRANO, np.clip(grano*(1+.7*n+.4*st), 0, .6)); rough[q] = r+.05; hgt[q] = H
    polvo(TECHO, ALTO, 200, .08, .13); polvo(ROJO, BAJO, 300, .10, .03)
    h = SUCIO[1]; c, r, H, st, m = c_.pintura(h, N, BAJO, OX, 400); n = ruido(h, N, 14, 14, 410); f = ruido(h, N, 2.2, 2.2, 411); q = zona(SUCIO); col[q] = mix(c, rgb('#2c231c'), np.clip(.55+.16*n+.05*f, .15, .9)); rough[q] = .74+.06*n; hgt[q] = .10*n+.12*f
    h = INT[1]; n = ruido(h, N, 34, 60, 510); st = ruido(h, N, 4, 120, 512); f = ruido(h, N, 2.5, 2.5, 511); q = zona(INT); col[q] = mix(np.broadcast_to(rgb('#6d5a48'), (h, N, 3)), GRANO, np.clip(.35+.15*n+.12*st+.06*f, .05, .85)); rough[q] = .62+.08*n; hgt[q] = .12*f
    # ---- paleta
    for i, k in enumerate(names):
        hx, r_, m_ = PAL[k]; q = (slice(PY, PY+PC), slice(i*PC, (i+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_
    # ---- chapa estriada
    gx, gy, gw, gh = CHAPA; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); a = (X2//17+Y2//17) % 2; u = (X2 % 17-8)*(1-2*a)+(Y2 % 17-8); v = (X2 % 17-8)*(2*a-1)+(Y2 % 17-8)
    d = cv2.GaussianBlur(((np.abs(u) < 2.4) & (np.abs(v) < 12)).astype(np.float32), (0, 0), .8); q = (slice(gy, gy+gh), slice(gx, gx+gw)); n = ruido(gh, gw, 25, 25, 610)
    col[q] = mix(mix(np.broadcast_to(rgb('#4a2c20'), (gh, gw, 3)), rgb('#7d5a48'), d*.7), CB, np.clip(.3+.15*n, 0, .8)); rough[q] = .7-.15*d; hgt[q] = d*2.4
    # ---- testero
    gx, gy, gw, gh = FRENTE; mp = gw/(2*FX); c, r, H, st, m = c_.pintura(gh, gw, ALTO, OX, 620, .35); n = ruido(gh, gw, 30, 30, 630); c = mix(c, CB, np.clip(.10+.10*n, 0, .4)); c = mix(c, GRANO, np.clip(.16*sm(.2, 1.7, st), 0, .3))
    def df(d_):
        T = lambda x, z_, t, h_: d_.text(((x+FX)*mp, (FZ1-z_)*mp), t, font=ImageFont.truetype(TIPO, int(h_*mp*1.38)), fill=W)
        T(-1.36, 3.42, f'TT {NAC}', .115); T(.62, 3.50, 'RENFE', .12); T(.62, 3.34, NUM[6:], .10); T(.62, 3.20, 'Tagpp', .085)
    for x in (-.8, 0, .8): cv2.line(H, (int((x+FX)*mp), 0), (int((x+FX)*mp), gh), .8, 2, cv2.LINE_AA)
    q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = rotular(c, df, n, st); rough[q] = r; hgt[q] = H
    c_.guardar(SAL, 'TT5', col, rough, metal, hgt); grano(rgb, SAL)
def grano(rgb, sal):
    """granos alargados sueltos, repetible (0,6 m por lado)"""
    M = 1024; rng = np.random.default_rng(11); Hg = np.zeros((M, M), np.float32); C = np.full((M, M, 3), rgb('#7a5a2c'), np.float32); tonos = [rgb(h_) for h_ in ('#c79a4e', '#d6ae66', '#b8873c', '#e0c080', '#a87632')]
    for i in range(17000):
        x, y = rng.integers(0, M, 2); an = rng.uniform(0, 180); t = tonos[rng.integers(5)]*rng.uniform(.82, 1.08); z_ = i/17000
        for dx in (-M, 0, M) if x < 12 or x > M-12 else (0,):
            for dy in (-M, 0, M) if y < 12 or y > M-12 else (0,):
                p = (int(x+dx), int(y+dy)); cv2.ellipse(C, p, (8, 4), an, 0, 360, (t*.62).tolist(), -1, cv2.LINE_AA); cv2.ellipse(C, p, (6, 3), an, 0, 360, t.tolist(), -1, cv2.LINE_AA)
                cv2.ellipse(Hg, p, (8, 4), an, 0, 360, z_*.5, -1); cv2.ellipse(Hg, p, (5, 2), an, 0, 360, z_*.5+.5, -1)
    Hg = cv2.GaussianBlur(np.tile(Hg, (3, 3)), (0, 0), 1.2)[M:2*M, M:2*M]*7; gx_ = (np.roll(Hg, -1, 1)-np.roll(Hg, 1, 1))/2; gy_ = (np.roll(Hg, -1, 0)-np.roll(Hg, 1, 0))/2; n = np.dstack([-gx_, gy_, np.ones_like(gx_)*1.4]); n = np.uint8(np.round((n/np.linalg.norm(n, axis=2, keepdims=True)*.5+.5)*255))
    cv2.imwrite(sal+'/T_Grano_Color.png', np.uint8(np.clip(C, 0, 255))[..., ::-1]); cv2.imwrite(sal+'/T_Grano_Normal.png', n[..., ::-1])
if __name__ == '__main__':
    sys.path.insert(0, os.path.join(AQUI, '../../renfe_mm1/fuente')); import comun; main(comun)
