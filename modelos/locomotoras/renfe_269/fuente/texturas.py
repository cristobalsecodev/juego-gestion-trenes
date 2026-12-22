"""Atlas 4096 de la Renfe 269-038 (color, normales y rugosidad/metal)."""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
N = 4096; K = 400                                   # px por metro en costados y testero
LM = 8.3; Z0, Z1 = .52, 3.82; HS = int((Z1-Z0)*K)   # cada costado son dos tiras de 8,3 m (mitad -Y y mitad +Y)
FY = 2*(HS+8); FW = int(3.3*K)                      # testero, debajo de las tiras
RX, RY, KR = FW+20, FY, 165; RL, RA = 16.4, 3.1     # techo, a la derecha del testero
PX, PY, PC = RX, RY+int(RA*KR)+16, 72               # paleta
REJ = (3400, 10, 640, 380); LAM = (3400, 410, 640, 200); EST = (3400, 630, 320, 320); BAT = (3400, 970, 480, 320); EMB = (3400, 1310, 420, 150)   # rejilla, lamas del techo, chapa estriada, cofre, letrero del emblema
PAL = {  # nombre: (hex, rugosidad, metal)
 'gris':('#3d515d',.45,0),'amarillo':('#e8b812',.40,0),'bastidor':('#2c2e2f',.72,.1),'negro':('#161718',.65,0),'faldon':('#35454f',.5,0),
 'acero':('#85888a',.38,.9),'pulido':('#c3c5c6',.2,1),'rueda':('#38302b',.72,.25),'muelle':('#33383b',.5,.3),'goma':('#111212',.85,0),
 'rojo':('#b3231c',.42,0),'oxido':('#4d3024',.8,.1),'aislador':('#4a241c',.22,0),'alu':('#b4b8ba',.38,.8),'carbon':('#1c1c1d',.5,.2),
 'interior':('#80857a',.7,0),'mesa':('#34393b',.6,0),'asiento':('#26303c',.85,0),'optica':('#cdd2d4',.12,.9),'optroja':('#8c1216',.15,.1),
 'cable':('#0f1011',.6,0),'polvo':('#4a4239',.85,.1),'hierro':('#4d4741',.6,.5),'cofre':('#434f55',.6,.1),'espejo':('#aeb9bf',.05,1),'blanco':('#dcdcd4',.4,0),'techo':('#584f43',.85,0)}
names = list(PAL)
def sw(n): i = names.index(n); return ((PX+(i % 14)*PC+PC/2)/N, 1-(PY+(i//14)*PC+PC/2)/N)
def uv_lado(u, z, mitad):                           # u: hacia la derecha de quien mira el costado; mitad 0 = izquierda
    r = mitad*(HS+8); a = u+LM if mitad == 0 else u; return (np.clip(a*K, 1, LM*K-1)/N, 1-(r+np.clip((Z1-z)*K, 1, HS-1))/N)
def uv_frente(x, z): return (np.clip((x+1.65)*K, 1, FW-1)/N, 1-(FY+np.clip((Z1-z)*K, 1, HS-1))/N)
def uv_techo(x, y): return ((RX+(y+RL/2)*KR)/N, 1-(RY+(x+RA/2)*KR)/N)
def uv_rect(R, a, b): return ((R[0]+3+a*(R[2]-6))/N, 1-(R[1]+3+(1-b)*(R[3]-6))/N)
ZL, ZT, YC = 1.54, 3.45, 6.30                       # linea del bastidor, linea del techo y frontera gris/amarillo

def main():
    rng = np.random.default_rng(9); rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)
    def ruido(h, w, sx, sy, seed):
        q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]
    aa = lambda d: np.clip(d*K+.5, 0, 1)
    G, A, F, SU = rgb(PAL['gris'][0]), rgb(PAL['amarillo'][0]), rgb(PAL['faldon'][0]), rgb('#40372c')
    col = np.zeros((N, N, 3), np.float32)+G; rough = np.full((N, N), .5, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32)
    F_ = lambda h, b='Sans-Bold': ImageFont.truetype(f'/usr/share/fonts/truetype/liberation/Liberation{b}.ttf', int(h*K*1.45))   # h = altura de las mayusculas
    def texto(im, x, base, t, h, fill, an=1., b='Sans-Bold'):
        """rotulo con su linea de base en (x, base) px; an = compresion horizontal; devuelve el ancho en px"""
        f = F_(h, b); w = int(f.getlength(t))+8; m = Image.new('L', (w, int(h*K*2.2)), 0); ImageDraw.Draw(m).text((2, h*K*1.6), t, font=f, fill=255, anchor='ls'); m = m.resize((max(1, int(w*an)), m.height), Image.LANCZOS)
        im.paste(Image.new('RGB', m.size, fill), (int(x), int(base-h*K*1.6)), m); return m.width
    # ---- costados
    W = int(LM*K)
    for r in (0, 1):
        o = r*(HS+8); u = (np.arange(W)+.5)/K-(LM if r == 0 else 0); z = Z1-(np.arange(HS+8)+.5)/K; U, Z = np.meshgrid(u.astype(np.float32), z.astype(np.float32))
        c = mix(np.broadcast_to(G, U.shape+(3,)), A, np.maximum(aa(np.abs(U)-YC), aa(Z-ZT))); c = mix(c, F, aa(ZL-Z))
        st = ruido(HS+8, W, 3, 110, 10+r); m = ruido(HS+8, W, 60, 45, 20+r); f = ruido(HS+8, W, 4, 4, 30+r)
        bajo = np.clip((2.15-Z)/.9, 0, 1)**1.5; rej = np.clip((2.65-Z)/.1, 0, 1)*np.clip((Z-1.6)/.8, 0, 1)*((np.abs(U) > .6) & (np.abs(U) < 4.5))
        d = np.clip(.05+.035*m+.035*st*(.5+rej)+.15*bajo*(1+.3*st)+.10*rej*(.6+.5*st)+.10*np.exp(-((Z-ZT-.03)/.05)**2)*(1+.5*st), 0, .6)
        c = mix(c, SU, d); c *= (1+.012*f)[..., None]; ro = .42+.05*m+.22*d
        H = np.zeros(U.shape, np.float32); X = lambda y: (y+(LM if r == 0 else 0))*K; Q = lambda q: (Z1-q)*K; sg = -1 if r == 0 else 1
        def linea(a, b, w=2, v=-1.): cv2.line(H, (int(X(a[0])*8), int(Q(a[1])*8)), (int(X(b[0])*8), int(Q(b[1])*8)), v, w, cv2.LINE_AA, 3)
        linea((-8.2, ZL), (8.2, ZL), 3, -1.2); linea((sg*YC, ZL), (sg*YC, ZT), 2, -.7); linea((sg*4.55, ZL), (sg*4.55, ZT), 2, -.5); linea((-YC, ZT), (YC, ZT), 2, .5)
        for y in (sg*.42, sg*2.55): linea((y, ZL), (y, ZT), 2, .22)                       # soldaduras de las chapas
        c *= (1-.4*np.clip(-H, 0, 1))[..., None]; H += .3*m*(Z > ZL)*np.clip((2.8-Z)/.5, 0, 1)      # abolladuras suaves
        im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); dr = ImageDraw.Draw(im); BL = (222, 221, 212)
        if r == 1:
            x = X(1.40); x += texto(im, x, Q(1.61), '269', .88, BL, .88)-6; dr.ellipse((x, Q(1.72), x+.11*K, Q(1.61)), fill=BL); texto(im, x+.15*K, Q(1.61), '038', .50, BL, .92)
            texto(im, X(.02), Q(1.385), '269-038-6', .085, BL); texto(im, X(7.60), Q(1.92), 'T', .11, (34, 36, 36))
            dr.rectangle((X(.72), Q(1.475), X(1.22), Q(1.37)), outline=BL)
            for k, t in enumerate(('17,27 m     88 t', "B'B'     3 kV")): texto(im, X(.74), Q(1.433-.045*k), t, .026, BL)
        else:
            q = X(-.62), Q(1.425); dr.polygon([(q[0]-.09*K, q[1]), (q[0], q[1]-.055*K), (q[0]+.09*K, q[1]), (q[0], q[1]+.055*K)], outline=BL, width=2); dr.rectangle((X(-.46), Q(1.475), X(-.12), Q(1.37)), outline=BL, width=2)
            texto(im, X(-.43), Q(1.40), 'C.B.', .045, BL); texto(im, X(-7.43), Q(1.80), 'RENFE', .105, (40, 58, 120))
        sl = (slice(o, o+HS+8), slice(0, W)); col[sl] = np.asarray(im, np.float32); rough[sl] = ro; hgt[sl] = H
    # ---- testero
    x = (np.arange(FW)+.5)/K-1.65; z = Z1-(np.arange(HS)+.5)/K; X_, Zf = np.meshgrid(x.astype(np.float32), z.astype(np.float32))
    c = mix(np.broadcast_to(A, X_.shape+(3,)), F, aa(ZL-Zf)); st = ruido(HS, FW, 3, 70, 41); m = ruido(HS, FW, 45, 45, 42)
    d = np.clip(.06+.04*m+.05*st*np.clip((3.0-Zf)/.4, 0, 1)+.20*np.clip((1.95-Zf)/.6, 0, 1)*(1+.4*m), 0, .6); c = mix(c, SU, d)
    H = np.zeros((HS, FW), np.float32); q = lambda x, z: (int((x+1.65)*K), int((Z1-z)*K)); cv2.line(H, q(-1.65, ZL), q(1.65, ZL), -1.2, 3); cv2.line(H, q(-1.65, ZT), q(1.65, ZT), .4, 2)
    c *= (1-.4*np.clip(-H, 0, 1))[..., None]; im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); texto(im, q(-.36, 0)[0], q(0, 1.61)[1], '269-038-6', .105, (28, 30, 30))
    sl = (slice(FY, FY+HS), slice(0, FW)); col[sl] = np.asarray(im, np.float32); rough[sl] = .42+.04*m+.2*d; hgt[sl] = H
    # ---- techo: polvo de freno y de frotador sobre pintura gastada
    h, w = int(RA*KR), int(RL*KR); y = (np.arange(w)+.5)/KR-RL/2; x = (np.arange(h)+.5)/KR-RA/2; Y, Xr = np.meshgrid(y, x); m = ruido(h, w, 40, 30, 51); f = ruido(h, w, 5, 5, 52)
    c = mix(np.broadcast_to(A, Y.shape+(3,)), rgb(PAL['techo'][0]), np.clip((1.30-np.abs(Xr))/.12+.15*m, 0, .97)*np.clip((8.0-np.abs(Y))/.35+.2*m, .15, 1)); c = mix(c, rgb('#33261b'), np.clip(.2+.13*m+.06*f, 0, .6)); H = np.zeros((h, w), np.float32)
    for yy in (-6.6, -4.0, -1.35, 1.35, 4.0, 6.6): cv2.line(H, (int((yy+RL/2)*KR), 0), (int((yy+RL/2)*KR), h), -1, 2)
    sl = (slice(RY, RY+h), slice(RX, RX+w)); col[sl] = c*(1-.35*np.clip(-H, 0, 1))[..., None]; rough[sl] = .78+.04*m; hgt[sl] = H+.1*f
    # ---- paleta
    for i, n in enumerate(names):
        hx, r_, m_ = PAL[n]; q = (slice(PY+(i//14)*PC, PY+(i//14+1)*PC), slice(PX+(i % 14)*PC, PX+(i % 14+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_
    # ---- rejillas: lamas horizontales; la lateral lleva tres montantes
    for (gx, gy, gw, gh), n, hexa, mont in ((REJ, 20, '#46535a', 3), (LAM, 7, '#4a3a33', 6)):
        X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); t = (Y2*n/gh) % 1; lam = np.clip(t*1.5, 0, 1)*(t < .78); q = (slice(gy, gy+gh), slice(gx, gx+gw)); s = ruido(gh, gw, 20, 40, gy+60)
        b = np.zeros((gh, gw), bool)
        for k in range(mont+1): b |= np.abs(X2-k*gw/mont) < 7
        v = np.where(b, .95, .16+.75*lam); col[q] = mix(rgb(hexa)*v[..., None], SU, np.clip(.22+.10*s, 0, .6)); rough[q] = .68; hgt[q] = np.where(b, 6, 5*lam)
    # ---- chapa estriada y cofre de baterias
    gx, gy, gw, gh = EST; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); d = ((X2 % 20) < 5) | ((Y2 % 20) < 5); q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = np.where(d[..., None], rgb('#4a4a46'), rgb('#151515')); rough[q] = .75; hgt[q] = d*2.5
    gx, gy, gw, gh = BAT; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); b = (np.minimum(X2 % (gw/2), gw/2-X2 % (gw/2)) < 9) | (np.minimum(Y2, gh-Y2) < 12) | (np.abs(Y2-gh/2) < 6); q = (slice(gy, gy+gh), slice(gx, gx+gw)); t = (Y2 % 14)/14
    col[q] = np.where(b[..., None], rgb('#3c464b'), rgb('#22272a')*(.5+.8*t[..., None])); rough[q] = .7; hgt[q] = np.where(b, 5, 3*t)
    gx, gy, gw, gh = EMB; im = Image.new('RGB', (gw, gh), tuple(int(v) for v in A*.93)); dr = ImageDraw.Draw(im); dr.text((gw/2, gh/2), 'RENFE', font=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', 118), fill=(34, 34, 30), anchor='mm'); col[gy:gy+gh, gx:gx+gw] = np.asarray(im, np.float32); rough[gy:gy+gh, gx:gx+gw] = .45
    # ---- guardar
    hb = cv2.GaussianBlur(hgt, (0, 0), .8); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.6, b*1.6, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(SAL+'/T_269_Color.png', np.uint8(np.clip(col+rng.normal(0, .8, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_269_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1])
    cv2.imwrite(SAL+'/T_269_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (2048, 2048), interpolation=cv2.INTER_AREA)*255))
if __name__ == '__main__': main()
