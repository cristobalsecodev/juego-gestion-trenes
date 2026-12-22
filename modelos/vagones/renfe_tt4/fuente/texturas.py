"""Atlas 4096 de la tolva TT4 (color, normales, rugosidad/metal) y textura repetible del carbon."""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
N = 4096; LM = 18.2; K = N/LM                       # px por metro
Z0, Z1 = .85, 4.15; HS = int((Z1-Z0)*K)             # tira lateral: una por costado
ROJO = (2*(HS+8), 700); SUCIO = (ROJO[0]+708, 360); INT = (SUCIO[0]+368, 640)   # zonas genericas: (fila, alto)
PY = INT[0]+650; PC = 72
PAL = {  # nombre: (hex, rugosidad, metal)
 'negro':('#1b1a19',.65,0),'acero':('#85827d',.38,.9),'pulido':('#c3c4c4',.2,1),'rueda':('#3a2c25',.75,.25),'muelle':('#4b2f25',.62,.2),
 'goma':('#121212',.85,0),'hierro':('#544a42',.6,.5),'naranja':('#b8401c',.5,0),'blanco':('#d9d6cc',.5,0),'tope':('#2f2f2e',.42,.6),
 'grasa':('#1a1714',.35,.1),'amarillo':('#c99a1e',.5,0),'polvo':('#33291f',.85,0),'zapata':('#4a3a30',.8,.3)}
names = list(PAL)
CHAPA = (1100, PY, 340, 340); PIZ = (1460, PY, 320, 220)          # chapa estriada y pizarra de pesos
def sw(n): return ((names.index(n)*PC+PC/2)/N, 1-(PY+PC/2)/N)
def uv_lado(y, z, s):                                              # s = +1 costado +X, -1 costado -X
    r = 0 if s > 0 else HS+8; return (np.clip((s*y+LM/2)*K, 1, N-1)/N, 1-(r+np.clip((Z1-z)*K, 1, HS-1))/N)
def uv_zona(Z, u, v):                                              # metros, con repeticion en espejo
    def esp(t, L): t = abs(t) % (2*L); return min(t, 2*L-t)
    return (np.clip(esp(u, LM)*K, 2, N-2)/N, 1-(Z[0]+2+np.clip(esp(v, (Z[1]-6)/K)*K, 0, Z[1]-6))/N)
def uv_rect(R, a, b): return ((R[0]+3+a*(R[2]-6))/N, 1-(R[1]+3+(1-b)*(R[3]-6))/N)

def digito(n):                                                     # digito de control UIC
    t = 0
    for i, c in enumerate(n): d = int(c)*(2 if i % 2 == 0 else 1); t += d//10+d % 10
    return str(-t % 10)
assert digito('32716625000') == '8' and digito('32716625892') == '8'   # extremos de la serie en la ficha de Renfe
NUM = '32716625214'; NUM = f'{NUM[:2]} {NUM[2:4]} {NUM[4:7]} {NUM[7]} {NUM[8:11]}-{digito(NUM)}'

def main():
    rng = np.random.default_rng(7)
    rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)
    def ruido(h, w, sx, sy, seed):
        q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]
    sm = lambda a, b, x: np.clip((x-a)/(b-a), 0, 1)**2*(3-2*np.clip((x-a)/(b-a), 0, 1))
    col = np.zeros((N, N, 3), np.float32)+rgb('#7c3a26'); rough = np.full((N, N), .6, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32)
    R0, R1, R2, OX, CB = map(rgb, ('#83391f', '#9c4c2b', '#6d3021', '#4a261a', '#1d1b1a'))
    def pintura(h, w, seed):
        """rojo oxido envejecido: decoloracion, churretes verticales y desconchones"""
        g = ruido(h, w, 160, 90, seed); m = ruido(h, w, 26, 22, seed+1); f = ruido(h, w, 3, 3, seed+2); st = ruido(h, w, 3.5, 110, seed+3)
        c = mix(np.broadcast_to(R0, (h, w, 3)), R1, np.clip(.38+.22*g+.10*m, 0, 1)); c = mix(c, R2, np.clip(.16*st+.10*m, 0, .55))
        d = sm(1.55, 2.0, m*.75+f*.35+g*.45); c = mix(c, OX, d*.8); c *= (1+.022*f)[..., None]
        return c, .52+.06*m+.2*d, -.35*d+.05*f, st, g
    # ---- costados
    for row, s in ((0, 1), (1, -1)):
        o = row*(HS+8); c, r, H, st, g = pintura(HS+8, N, 100+row*20)
        y = s*((np.arange(N)+.5)/K-LM/2); z = Z1-(np.arange(HS+8)+.5)/K; Y, Zz = np.meshgrid(y.astype(np.float32), z.astype(np.float32))
        n1 = ruido(HS+8, N, 40, 25, 150+row)
        p = .50*sm(3.45, 3.95, Zz)*(Zz > 3.4)+.30*np.exp(-((Zz-1.95)/.12)**2)+.34*sm(1.45, .95, Zz)      # polvo de carbon
        p = np.clip(p*(1+.45*st+.35*n1)+.05, 0, .85); c = mix(c, CB, p); r += .22*p
        c = mix(c, rgb('#5a4838'), np.clip(.25*sm(1.35, .9, Zz)*(1+.6*n1), 0, .5))
        for yy in np.arange(-4.28, 4.3, 1.07):                                     # soldaduras entre chapas
            x = int((s*yy+LM/2)*K); cv2.line(H, (x, int((Z1-3.95)*K)), (x, int((Z1-1.3)*K)), .9, 2, cv2.LINE_AA)
        H += 1.6*ruido(HS+8, N, 55, 60, 160+row)*((Zz > 1.35) & (Zz < 3.27))      # abolladuras suaves
        im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); dr = ImageDraw.Draw(im); W = (212, 206, 194)
        F = lambda h, b=True: ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans%s.ttf' % ('-Bold' if b else '-Regular'), int(h*K*1.38))
        X = lambda q: (q+LM/2)*K; Q = lambda q: (Z1-q)*K
        def T(x, zz, t, h, b=True): dr.text((X(x), Q(zz)), t, font=F(h, b), fill=W)
        T(-3.22, 3.18, 'RENFE', .14); T(-3.22, 2.96, NUM, .092); T(-3.22, 2.80, 'Faoos', .11)
        T(-1.92, 3.12, '70,0 m³', .09); T(-1.92, 2.94, '27 000 kg', .075); T(-1.92, 2.78, 'E', .12)
        bx, bz, cw, rh = .90, 3.10, .262, .125                                       # cuadro de cargas: 20/18/16 t por eje menos la tara
        for i, fl in enumerate((('', 'A', 'B', 'C'), ('S', '37,0', '45,0', '53,0'))):
            for j, t in enumerate(fl):
                a = X(bx+j*cw), Q(bz-i*rh); b = X(bx+(j+1)*cw), Q(bz-(i+1)*rh); dr.rectangle((*a, *b), outline=W, width=2)
                f_ = F(.072); dr.text(((a[0]+b[0])/2-f_.getlength(t)/2, a[1]+.016*K), t, font=f_, fill=W)
        # larguero
        T(-7.95, 1.215, NUM, .062); T(-.95, 1.215, '18,0 m', .06); T(3.2, 1.215, '12,96 m', .06); T(5.55, 1.225, 'REV', .06)
        dr.rectangle((X(5.98), Q(1.225), X(6.5), Q(1.13)), outline=W, width=2)
        for i in range(8):
            for j in range(3): x_ = X(-5.75+i*.055); dr.polygon([(x_, Q(1.225-.04*j)), (x_+.035*K, Q(1.225-.04*j)), (x_+.05*K, Q(1.20-.04*j)), (x_+.015*K, Q(1.20-.04*j))], fill=W)
        t = np.asarray(im, np.float32); ch = np.abs(t-c).sum(2) > 12; w = np.clip(.86-.16*n1-.1*st, .35, 1)*ch   # rotulos gastados
        sl = slice(o, o+HS+8); col[sl] = mix(c, t, w); rough[sl] = r; hgt[sl] = H
    # ---- zonas genericas
    def zona(Z): return slice(Z[0], Z[0]+Z[1])
    c, r, H, st, g = pintura(ROJO[1], N, 300); n = ruido(ROJO[1], N, 30, 30, 310); p = np.clip(.13+.10*n+.05*st, 0, .5); col[zona(ROJO)] = mix(c, CB, p); rough[zona(ROJO)] = r+.1*p; hgt[zona(ROJO)] = H
    h = SUCIO[1]; c, r, H, st, g = pintura(h, N, 400); n = ruido(h, N, 14, 14, 410); f = ruido(h, N, 2.2, 2.2, 411)
    col[zona(SUCIO)] = mix(c, rgb('#2c231c'), np.clip(.55+.16*n+.05*f+.1*g, .15, .9)); rough[zona(SUCIO)] = .74+.06*n; hgt[zona(SUCIO)] = .10*n+.12*f
    h = INT[1]; c, r, H, st, g = pintura(h, N, 500); n = ruido(h, N, 34, 60, 510); f = ruido(h, N, 2.5, 2.5, 511)
    col[zona(INT)] = mix(mix(c, rgb('#4d463f'), np.clip(.35+.2*n, 0, .8)), CB, np.clip(.45+.18*n+.12*st+.06*f, .1, .92)); rough[zona(INT)] = .6+.08*n; hgt[zona(INT)] = .15*f+.10*n
    # ---- paleta
    for i, k in enumerate(names):
        hx, r_, m_ = PAL[k]; q = (slice(PY, PY+PC), slice(i*PC, (i+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_
    # ---- chapa estriada
    gx, gy, gw, gh = CHAPA; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); a = (X2//17+Y2//17) % 2; u = (X2 % 17-8)*(1-2*a)+(Y2 % 17-8); v = (X2 % 17-8)*(2*a-1)+(Y2 % 17-8)
    d = cv2.GaussianBlur(((np.abs(u) < 2.4) & (np.abs(v) < 12)).astype(np.float32), (0, 0), .8); q = (slice(gy, gy+gh), slice(gx, gx+gw)); n = ruido(gh, gw, 25, 25, 610)
    col[q] = mix(mix(np.broadcast_to(rgb('#4a2c20'), (gh, gw, 3)), rgb('#7d5a48'), d*.7), CB, np.clip(.3+.15*n, 0, .8)); rough[q] = .7-.15*d; hgt[q] = d*2.4
    # ---- pizarra
    gx, gy, gw, gh = PIZ; im = Image.new('RGB', (gw, gh), (24, 25, 24)); dr = ImageDraw.Draw(im); dr.rectangle((5, 5, gw-6, gh-6), outline=(205, 202, 192), width=3); f1 = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', 30)
    for i, (a_, b_) in enumerate((('SERIE', 'Faoos'), ('TARA', '27,0 t'), ('CARGA', '53,0 t'), ('VOL.', '70 m³'), ('LONG.', '18,0 m'))): dr.text((18, 12+39*i), a_, font=f1, fill=(205, 202, 192)); dr.text((165, 12+39*i), b_, font=f1, fill=(205, 202, 192))
    q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = np.asarray(im, np.float32); rough[q] = .5
    # ---- guardar
    def normales(H, k):
        gx_ = cv2.Sobel(H, cv2.CV_32F, 1, 0, ksize=3)/8; gy_ = cv2.Sobel(H, cv2.CV_32F, 0, 1, ksize=3)/8
        n = np.dstack([-gx_*k, gy_*k, np.ones_like(gx_)]); return np.uint8(np.round((n/np.linalg.norm(n, axis=2, keepdims=True)*.5+.5)*255))[..., ::-1]
    cv2.imwrite(SAL+'/T_TT4_Color.png', np.uint8(np.clip(col+rng.normal(0, 1, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_TT4_Normal.png', normales(cv2.GaussianBlur(hgt, (0, 0), .8), 1.6))
    cv2.imwrite(SAL+'/T_TT4_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (2048, 2048), interpolation=cv2.INTER_AREA)*255))
    # ---- carbon: celdas de Voronoi repetibles, dos tamanos de trozo
    M = 1024; from scipy.spatial import cKDTree
    yy, xx = np.mgrid[0:M, 0:M]; P = np.c_[xx.ravel(), yy.ravel()].astype(np.float32); H = np.zeros((M, M), np.float32); C = np.zeros((M, M), np.float32)
    for cnt, amp in ((900, 1.), (5200, .42)):
        q = rng.uniform(0, M, (cnt, 2)); al = rng.uniform(.3, 1, cnt); sl_ = rng.normal(0, .028, (cnt, 2)); T9 = np.concatenate([q+[a_*M, b_*M] for a_ in (-1, 0, 1) for b_ in (-1, 0, 1)])
        d_, i_ = cKDTree(T9).query(P, k=2); e = np.clip((d_[:, 1]-d_[:, 0])/(M/cnt**.5)*2.2, 0, 1); k = i_[:, 0]; v = P-T9[k]
        H += (amp*(e**.6*(.45+.55*al[k % cnt])+(v*sl_[k % cnt]).sum(1)*.5)).reshape(M, M); C += (amp*al[k % cnt]*e**.5).reshape(M, M)
    C = (C-C.min())/(C.max()-C.min()); cc = rgb('#08080a')+C[..., None]**1.4*(rgb('#45454a')-rgb('#08080a'))
    cv2.imwrite(SAL+'/T_Carbon_Color.png', np.uint8(np.clip(cc, 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_Carbon_Normal.png', normales(H*14, 1.3))
if __name__ == '__main__': main()
