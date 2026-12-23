"""Atlas 4096 de la locomotora de vapor Renfe 141F «Mikado» y su tender: color, normales y rugosidad/metal.
'd' es la distancia al eje delantero, creciendo hacia atras; 't', el desarrollo desde lo alto de la caldera."""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
N = 4096; K = 400                                    # px por metro en chapa pintada
D0, HC = 0., 3.13; CAL = (0, 0, 4092, int(HC*K))     # caja de humos, calorifugado de la caldera y caja de fuegos (los dos costados, reflejados)
T0, T1, TZ0, TZ1 = 12.40, 21.00, 1.56, 3.90; TEN = (0, CAL[3]+4, int((T1-T0)*K), int((TZ1-TZ0)*K))          # costado del tender, con su media cabina
C0, C1, CZ0, CZ1 = 10.38, 12.26, 1.74, 3.96; Y2 = TEN[1]+TEN[3]+4; CAB = (0, Y2, int((C1-C0)*K), int((CZ1-CZ0)*K))          # costado de la cabina
DX0, DX1, DZ0, DZ1 = -.42, 2.06, 1.44, 3.44; DEF = (CAB[2]+6, Y2, int((DX1-DX0)*K), int((DZ1-DZ0)*K))          # pantalla deflectora
RX, RZ0, RZ1 = 1.50, 1.58, 2.74; REA = (DEF[0]+DEF[2]+6, Y2, int(2*RX*K), int((RZ1-RZ0)*K))          # testero trasero del tender
PC = 60; PX, PY = REA[0], REA[1]+REA[3]+8            # paleta
X3 = REA[0]+REA[2]+6; APR = (X3, Y2, 300, 300); MAD = (X3+306, Y2, 300, 300); PEL = (X3, Y2+306, 300, 300); HOG = (X3+306, Y2+306, 420, 420)          # chapa estriada, madera, rejilla y frente del hogar
PAL = {  # nombre: (hex, rugosidad, metal)
 'negro':('#17181a',.38,.05),'mate':('#141414',.85,0),'humo':('#1b1c1e',.45,.1),'gris':('#2b2c2e',.55,.1),'rojo':('#c4332a',.38,0),'blanco':('#dcdad2',.4,0),'cilindro':('#1d1e20',.35,.15),
 'acero':('#8d8a84',.38,.85),'pulido':('#c6c6c4',.2,1),'llanta':('#2c2a27',.5,.3),'rueda':('#191a1c',.5,.1),'bronce':('#97814f',.45,.6),'laton':('#b89a58',.28,.9),'cobre':('#8c4f34',.4,.8),'tubo':('#202123',.42,.2),
 'bastidor':('#19191a',.6,.1),'polvo':('#3d352d',.9,.1),'cubierta':('#4a4a49',.8,.05),'interior':('#22302b',.7,0),'techo':('#2a2c2e',.55,0),'cuero':('#4a2f22',.8,0),'esfera':('#e6e2d4',.4,0),
 'optica':('#d3d8da',.12,.9),'goma':('#4a4540',.9,0),'oxido':('#4a392e',.8,.2),'hueso':('#8a8272',.7,0),'verdin':('#8fb9a4',.5,.1),'biela':('#4c4a48',.4,.6),'rojoluz':('#8c1a16',.2,0)}
names = list(PAL); NC = 14
def sw(n): i = names.index(n); return ((PX+(i % NC)*PC+PC/2)/N, 1-(PY+(i//NC)*PC+PC/2)/N)
def _uv(R, a, b): return ((R[0]+np.clip(a, 1.5, R[2]-1.5))/N, 1-(R[1]+np.clip(b, 1.5, R[3]-1.5))/N)
def uv_cal(d, t): return _uv(CAL, (d-D0)*K, t*K)
def uv_ten(d, z): return _uv(TEN, (d-T0)*K, (TZ1-z)*K)
def uv_cab(d, z): return _uv(CAB, (d-C0)*K, (CZ1-z)*K)
def uv_def(d, z): return _uv(DEF, (d-DX0)*K, (DZ1-z)*K)
def uv_tra(x, z): return _uv(REA, (x+RX)*K, (RZ1-z)*K)
def uv_rect(R, a, b): return ((R[0]+2+a*(R[2]-4))/N, 1-(R[1]+2+(1-b)*(R[3]-4))/N)
BAN = [2.62, 4.62, 5.62, 6.98, 8.10]                                    # flejes del calorifugado
COL = [(13.95, 1), (14.80, 1), (15.96, 1), (16.60, 1), (16.75, 2), (16.96, 1), (18.16, 1), (19.30, 1), (19.95, 1), (20.62, 1)]          # columnas de remaches del tender: 1 sencilla, 2 junta doble
# ---- placas: clave -> (ancho y alto en m)
KT = 1400; PLACAS = {'num': (.58, .19), 'fab': (.29, .205), 'rombo': (.36, .36), 'datosm': (.57, .235), 'datost': (.57, .235), 'frente1': (.42, .16), 'frente2': (.44, .16), 'faro': (.36, .19)}
def _colocar():
    R = {}; x, y, fila, x0 = 0, Y2+CAB[3]+6, 0, 0
    for k, (w, h) in sorted(PLACAS.items(), key=lambda q: -q[1][1]):
        w, h = int(w*KT), int(h*KT)
        if x+w > N-4: x = x0; y += fila+5; fila = 0
        R[k] = (x, y, w, h); x += w+5; fila = max(fila, h)
    assert y+fila < N, 'las placas no caben'; return R
RECT = _colocar(); assert X3+306+420 < N and PX+NC*PC < HOG[0] and HOG[1]+HOG[3] < Y2+CAB[3]
rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32); T_ = lambda c: tuple(int(v) for v in c)
DIR = '/usr/share/fonts/truetype/'; NEG = DIR+'liberation/LiberationSans-Bold.ttf'

def main():
    rng = np.random.default_rng(141)
    def ruido(h, w, sx, sy, seed):
        q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]; aa = lambda d, k=K: np.clip(d*k+.5, 0, 1); P_ = {k: rgb(v[0]) for k, v in PAL.items()}
    G, R_, SU, HO, CL = P_['negro'], P_['rojo'], rgb('#3a332b'), rgb('#070707'), rgb('#4b5058')
    col = np.zeros((N, N, 3), np.float32)+G; rough = np.full((N, N), .5, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32)
    def malla(R, a0, a1, b0, b1): return np.meshgrid(np.linspace(a0, a1, R[2]).astype(np.float32), np.linspace(b0, b1, R[3]).astype(np.float32))
    def pinta(R, c, r, h): s = (slice(R[1], R[1]+R[3]), slice(R[0], R[0]+R[2])); col[s] = c; rough[s] = r; hgt[s] = h
    def remache(H, x, y, r=3, v=1.1): cv2.circle(H, (int(round(x*16)), int(round(y*16))), int(r*16), float(v), -1, cv2.LINE_AA, 4)
    def chapa(R, seed, sucio, base=G):                                  # esmalte negro: vetas verticales, manchas, roces claros y polvo pardo
        h, w = R[3], R[2]; st, m, f, g = ruido(h, w, 3, 110, seed), ruido(h, w, 90, 60, seed+1), ruido(h, w, 4, 4, seed+2), ruido(h, w, 14, 9, seed+3)
        c = np.broadcast_to(base, (h, w, 3))*(1+.06*m+.05*st+.02*f)[..., None]; c = mix(c, CL, np.clip(.10*(g-1.3)+.03*(st-.6), 0, .25)); d = np.clip(sucio*(1+.35*m+.30*st), 0, .75); return mix(c, SU, d), .30+.035*m+.03*st+.5*d+.015*f, d
    def chorros(U, T, L):                                               # chorretones: (posicion, inicio, ancho, largo), t hacia abajo
        q = np.zeros(U.shape, np.float32)
        for x, t, w, l in L: q = np.maximum(q, np.exp(-((U-x)/w)**2)*np.clip((T-t)*4, 0, 1)*np.clip(1-(T-t)/l, 0, 1))
        return q
    # ---- caldera
    U, T = malla(CAL, D0, D0+CAL[2]/K, 0, HC); H = np.zeros(U.shape, np.float32); X = lambda d: (d-D0)*K; Y = lambda t: t*K
    c, r, _ = chapa(CAL, 10, .03+.30*np.clip((T-1.9)/1.1, 0, 1)**1.4+.05*np.exp(-T/.35)); hol = np.zeros(U.shape, np.float32)
    for b in BAN: hol = np.maximum(hol, np.exp(-((np.abs(U-b)-.026)/.006)**2)); H += 2.0*aa(.024-np.abs(U-b))
    H += 1.6*aa(2.30-U)*aa(U-.0); hol = np.maximum(hol, np.exp(-((U-2.31)/.007)**2))          # la caja de humos es de chapa mas gruesa
    for i, t in enumerate(np.arange(.05, HC, .075)): remache(H, X(2.255), Y(t), 5, 3.2)
    for x in (.17, 1.92): [remache(H, X(x), Y(t), 3.4, 2.6) for t in np.arange(1.2, 2.6, .12)]
    for x, t0, t1 in ((8.90, 1.02, HC), (9.96, 1.02, HC)): cv2.line(H, (int(X(x)), int(Y(t0))), (int(X(x)), int(Y(t1))), -1.6, 3); [remache(H, X(x+o), Y(t), 2.2) for t in np.arange(t0+.1, t1, .22) for o in (-.03, .03)]
    for t in (.99, 2.62): cv2.line(H, (int(X(8.12)), int(Y(t))), (int(X(10.2)), int(Y(t))), -1.6, 3); [remache(H, X(x), Y(t+.03), 2.2) for x in np.arange(8.2, 10.2, .16)]
    for a, b in zip([2.31]+BAN, BAN): cv2.line(H, (int(X(a+.03)), int(Y(2.05))), (int(X(b-.03)), int(Y(2.05))), -1.3, 3)
    ch = chorros(U, T, ((3.0, 1.0, .10, 1.6), (4.3, .7, .16, 1.9), (5.9, .5, .12, 1.7), (7.3, .2, .14, 1.4), (7.6, .9, .05, 1.8), (9.3, 1.0, .10, 1.2), (3.6, .9, .06, 1.7), (1.2, .3, .25, 1.2), (6.5, .9, .05, 1.6)))
    c = mix(c, rgb('#6a6660'), np.clip(.22*ch*(1+.6*ruido(*U.shape, 2, 60, 77)), 0, .5)); c = mix(c, HO, np.clip(.6*hol+.45*np.clip(-H, 0, 1), 0, .85)); pinta(CAL, c, r+.12*ch, H)
    # ---- costado del tender
    U, Z = malla(TEN, T0, T0+TEN[2]/K, TZ1, TZ0); H = np.zeros(U.shape, np.float32); X = lambda d: (d-T0)*K; Y = lambda z: (TZ1-z)*K
    c, r, _ = chapa(TEN, 30, .03+.30*np.clip((2.05-Z)/.5, 0, 1)**1.6+.06*np.clip((Z-3.2)/.3, 0, 1))
    for x, k in COL:
        if k == 2: cv2.line(H, (int(X(x)), 0), (int(X(x)), TEN[3]), -1.8, 3)
        for i, z in enumerate(np.arange(1.66, 3.52, .055 if k == 2 else .105)): [remache(H, X(x+o), Y(z+(.027 if o > 0 else 0)), 3.2, 1.8) for o in ((-.035, .035) if k == 2 else (0,))]
    for x in np.arange(13.72, 20.98, .055): remache(H, X(x), Y(2.545), 2.6, 1.7); 13.72 < x < 18.15 and remache(H, X(x), Y(3.50), 2.6, 1.6); x > 19.2 and remache(H, X(x), Y(2.685), 2.6, 1.6)
    cv2.line(H, (int(X(13.67)), int(Y(2.52))), (TEN[2], int(Y(2.52))), -1.3, 2); cv2.line(H, (int(X(13.665)), 0), (int(X(13.665)), TEN[3]), -2.4, 5); [remache(H, X(13.61), Y(z), 2.8, 1.6) for z in np.arange(1.95, 3.5, .10)]
    for x in np.arange(18.2, 19.25, .055): remache(H, X(x), Y(3.50-max(0, x-18.45)*.88-.035), 2.6, 1.6)
    ch = chorros(U, 3.6-Z, ((14.3, .1, .05, 1.5), (15.2, .1, .08, 1.1), (16.9, .1, .06, 1.7), (17.5, .2, .10, 1.3), (19.7, .9, .07, .9), (13.2, .3, .06, 1.2)))
    c = mix(c, rgb('#5c564e'), np.clip(.25*ch*(1+.5*ruido(*U.shape, 2, 50, 78)), 0, .5)); c = mix(c, HO, np.clip(.45*np.clip(-H, 0, 1), 0, .7)); pinta(TEN, c, r+.1*ch, H)
    # ---- cabina
    U, Z = malla(CAB, C0, C1, CZ1, CZ0); H = np.zeros(U.shape, np.float32); X = lambda d: (d-C0)*K; Y = lambda z: (CZ1-z)*K
    c, r, _ = chapa(CAB, 50, .025+.24*np.clip((2.05-Z)/.35, 0, 1)**1.6+.04*np.clip((Z-3.7)/.2, 0, 1)); cv2.line(H, (0, int(Y(2.80))), (CAB[2], int(Y(2.80))), -1.8, 4)
    for x in np.arange(10.46, 12.1, .115): [remache(H, X(x+(.057 if z in (2.76, 3.66) else 0)), Y(z), 3.2, 2.0) for z in (2.84, 2.76, 3.70, 3.66)]
    for z in np.arange(1.85, 3.9, .11): remache(H, X(10.44), Y(z), 3, 1.7); z < 2.75 and remache(H, X(11.93), Y(z), 3, 1.7)
    for x in np.arange(10.5, 12.0, .11): remache(H, X(x), Y(1.80), 2.8, 1.6)
    ch = chorros(U, 3.9-Z, ((10.9, 1.1, .04, .9), (11.6, 1.1, .05, 1.0), (11.35, .1, .03, .8))); c = mix(c, rgb('#5c564e'), .2*ch); pinta(CAB, mix(c, HO, np.clip(-.45*H, 0, .6)), r, H)
    # ---- pantalla deflectora
    U, Z = malla(DEF, DX0, DX1, DZ1, DZ0); H = np.zeros(U.shape, np.float32); c, r, _ = chapa(DEF, 70, .03+.10*np.clip((1.9-Z)/.45, 0, 1)); cv2.line(H, (int((.30-DX0)*K), 0), (int((.30-DX0)*K), DEF[3]), -.9, 2); pinta(DEF, c, r+.05, H)
    # ---- testero trasero del tender
    U, Z = malla(REA, -RX, RX, RZ1, RZ0); H = np.zeros(U.shape, np.float32); X = lambda x: (x+RX)*K; Y = lambda z: (RZ1-z)*K
    c, r, _ = chapa(REA, 90, .05+.32*np.clip((2.0-Z)/.5, 0, 1)**1.5); [remache(H, X(x), Y(z), 2.6, 1.7) for z in (2.545, 2.685, 1.64) for x in np.arange(-RX+.02, RX, .055)]
    for x in (-1.0, 1.0, -.35, .35): [remache(H, X(x), Y(z), 3, 1.7) for z in np.arange(1.75, 2.5, .105)]
    pinta(REA, mix(c, HO, np.clip(-.3*H, 0, .6)), r, H)
    # ---- paleta
    for i, n in enumerate(names): hx, r_, m_ = PAL[n]; q = (slice(PY+(i//NC)*PC, PY+(i//NC+1)*PC), slice(PX+(i % NC)*PC, PX+(i % NC+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_; hgt[q] = 0
    # ---- chapa estriada, madera de los peldanos (roja), rejilla y puerta del hogar
    X2, Y2_ = np.meshgrid(np.arange(300), np.arange(300)); q = lambda a, p: np.minimum(a % p, p-a % p); e = (q(X2+2*Y2_, 60) < 4) | (q(X2-2*Y2_, 60) < 4); n = ruido(300, 300, 25, 25, 5); pinta(APR, np.where(e[..., None], rgb('#33353a'), rgb('#1b1c1f'))*(1+.10*n)[..., None], .42+.05*n, e*2.2)
    b = (Y2_ % 75 < 3); n = ruido(300, 300, 60, 2, 6); pinta(MAD, np.where(b[..., None], rgb('#5a1d18'), rgb('#b5423a')*(1+.10*n)[..., None]), .8, np.where(b, -2., .4*n)); b = (X2 % 20 < 4) | (Y2_ % 20 < 4); pinta(PEL, np.where(b[..., None], rgb('#55585a'), rgb('#101112')), .7, b*2.)
    im = Image.new('RGB', (HOG[2], HOG[3]), (44, 58, 62)); D = ImageDraw.Draw(im); w = HOG[2]           # frente del hogar segun las fotos: puerta, tapones, manometros y volantes rojos
    for x in np.arange(.06, 1, .09): [D.ellipse((x*w-3, y*w-3, x*w+3, y*w+3), fill=(28, 36, 38)) for y in (.47, .95)]
    for x, y in ((.22, .56), (.40, .55), (.58, .55), (.76, .56), (.16, .30), (.84, .30)): D.ellipse(((x-.045)*w, (y-.045)*w, (x+.045)*w, (y+.045)*w), fill=(24, 28, 30), outline=(120, 120, 112), width=3); D.rectangle(((x-.018)*w, (y-.018)*w, (x+.018)*w, (y+.018)*w), fill=(150, 146, 132))
    D.rounded_rectangle((.30*w, .64*w, .70*w, .93*w), 30, fill=(58, 34, 24), outline=(30, 24, 20), width=5); D.polygon([(.38*w, .68*w), (.64*w, .68*w), (.67*w, .88*w), (.35*w, .88*w)], fill=(20, 22, 24)); D.rectangle((.43*w, .76*w, .47*w, .84*w), fill=(196, 40, 34))
    for x, y, q_ in ((.34, .11, .042), (.70, .12, .05), (.60, .20, .035), (.83, .19, .035), (.20, .16, .03)): D.ellipse([(x-q_)*w, (y-q_)*w, (x+q_)*w, (y+q_)*w], fill=(226, 222, 208), outline=(170, 140, 80), width=5); D.line((x*w, y*w, (x+q_*.6)*w, (y-q_*.5)*w), fill=(30, 30, 30), width=3)
    for x0, y0, x1, y1, c_ in ((.27, .2, .27, .95, 'cobre'), (.10, .3, .10, .95, 'laton'), (.75, .25, .75, .95, 'cobre'), (.90, .4, .90, .95, 'laton'), (.66, .24, .72, .5, 'laton'), (.44, .2, .44, .45, 'laton'), (.5, .02, .52, .36, 'acero')): D.line((x0*w, y0*w, x1*w, y1*w), fill=T_(P_[c_]), width=6)
    for x, y, c_ in ((.46, .06, (190, 40, 34)), (.56, .07, (190, 40, 34)), (.62, .05, (190, 40, 34)), (.42, .26, (190, 160, 90)), (.38, .32, (190, 160, 90)), (.10, .80, (190, 160, 90)), (.90, .62, (190, 40, 34))): D.ellipse([(x-.032)*w, (y-.032)*w, (x+.032)*w, (y+.032)*w], outline=c_, width=6); D.line(((x-.03)*w, y*w, (x+.03)*w, y*w), fill=c_, width=3); D.line((x*w, (y-.03)*w, x*w, (y+.03)*w), fill=c_, width=3)
    pinta(HOG, np.asarray(im, np.float32), .5, 0)
    # ---- placas
    ORO, BL = (206, 176, 112), (226, 228, 206)
    def placa(k, f, met=0., fondo=G):
        gx, gy, gw, gh = RECT[k]; e = 4; im = Image.new('RGB', (gw*e, gh*e), T_(fondo)); D = ImageDraw.Draw(im); h = np.zeros((gh*e, gw*e), np.uint8); im2 = Image.fromarray(h); f(D, ImageDraw.Draw(im2), gw*e, gh*e); s = (slice(gy, gy+gh), slice(gx, gx+gw)); m = np.asarray(im2.resize((gw, gh), Image.LANCZOS), np.float32)/255
        col[s] = np.asarray(im.resize((gw, gh), Image.LANCZOS), np.float32)*(1+.02*ruido(gh, gw, 12, 8, len(k)))[..., None]; hgt[s] = 3.5*m; rough[s] = .42-.12*m*met; metal[s] = met*m*.8
    def letras(D, H, xy, t, h, w, c=ORO):
        """rotulo de altura h y anchura w, centrado en xy"""
        f = ImageFont.truetype(NEG, int(h/.72)); g = Image.new('L', (int(f.getlength(t))+8, int(2*h)), 0); ImageDraw.Draw(g).text((4, h), t, font=f, fill=255, anchor='lm'); g = g.crop(g.getbbox()).resize((int(w), int(h)), Image.LANCZOS)
        for d, q in ((D, c), (H, 255)): d._image.paste(Image.new(d._image.mode, g.size, q), (int(xy[0]-w/2), int(xy[1]-h/2)), g)
    def serie(D, H, w, h, y, a, x0, x1, c=ORO):                         # 141 F 2295, con la F pequena y subrayada
        L = x1-x0; letras(D, H, (x0+.15*L, y), '141', a, .29*L, c); letras(D, H, (x0+.36*L, y-.17*a), 'F', .66*a, .085*L, c); letras(D, H, (x0+.71*L, y), '2295', a, .57*L, c); [d.rectangle((x0+.32*L, y+.38*a, x0+.40*L, y+.5*a), fill=q) for d, q in ((D, c), (H, 255))]
    def num(D, H, w, h):
        D.rectangle((0, 0, w, h), fill=ORO); H.rectangle((0, 0, w, h), fill=255); b = .115*h; D.rectangle((b, b, w-b, h-b), fill=T_(R_)); H.rectangle((b, b, w-b, h-b), fill=0); serie(D, H, w, h, .5*h, .56*h, .10*w, .91*w)
        [D.ellipse((x-.025*h, y-.025*h, x+.025*h, y+.025*h), fill=(214, 206, 190)) for x in (.068*w, .932*w) for y in (.20*h, .80*h)]
    placa('num', num, 1.)
    def fab(D, H, w, h):                                                # placa del constructor
        a = np.linspace(-1, 1, 25); b = [((.5+.485*q)*w, (.10*q*q+.015)*h) for q in a]+[((.5+.485*q)*w, (.985-.10*q*q)*h) for q in a[::-1]]; LA = (178, 156, 104); D.rectangle((0, 0, w, h), fill=LA); H.rectangle((0, 0, w, h), fill=90); [d.line(b+b[:1], fill=c, width=int(.03*h)) for d, c in ((D, (220, 196, 140)), (H, 255))]; cl = (226, 204, 150); f = ImageFont.truetype(NEG, int(.15*h)); t = 'COMPAÑIA EUSKALDUNA'; n = len(t)
        for i, ch in enumerate(t):
            q = i/(n-1)*2-1; g = Image.new('L', (int(.3*h),)*2, 0); ImageDraw.Draw(g).text((.15*h, .15*h), ch, font=f, fill=255, anchor='mm'); g = g.resize((int(.155*h), int(.3*h)), Image.LANCZOS); [d._image.paste(Image.new(d._image.mode, g.size, c), (int(w*(.5+.41*q)-g.width/2), int((.19+.085*q*q)*h-g.height/2)), g) for d, c in ((D, cl), (H, 255))]
        letras(D, H, (.19*w, .52*h), 'Nº155', .12*h, .27*w, cl); letras(D, H, (.82*w, .52*h), '1955', .12*h, .25*w, cl); letras(D, H, (.5*w, .81*h), 'BILBAO', .13*h, .56*w, cl)
        B = [(.40, .62), (.60, .66), (.63, .40), (.44, .42)]; [d.polygon([(x*w, y*h) for x, y in B], outline=c, width=int(.02*h)) for d, c in ((D, cl), (H, 255))]; [d.line([(B[i][0]*w, B[i][1]*h), (B[j][0]*w, B[j][1]*h)], fill=c, width=int(.025*h)) for d, c in ((D, cl), (H, 255)) for i, j in ((0, 2), (1, 3))]; [d.line([(.645*w, .34*h), (.59*w, .72*h)], fill=c, width=int(.025*h)) for d, c in ((D, cl), (H, 255))]
    placa('fab', fab, .9)
    def rombo(D, H, w, h):
        q = lambda e: [(w/2, e*h), (w-e*w, h/2), (w/2, h-e*h), (e*w, h/2)]; D.polygon(q(0), fill=BL); D.polygon(q(.035), fill=T_(G)); D.polygon([(w/2, .035*h), (.74*w, .275*h), (.26*w, .275*h)], fill=BL); D.polygon([(w/2, .965*h), (.74*w, .725*h), (.26*w, .725*h)], fill=BL); letras(D, ImageDraw.Draw(Image.new('L', (w, h))), (w/2, h/2), '90', .30*h, .42*w, (240, 240, 226))
    placa('rombo', rombo)
    def datos(L):
        def f_(D, H, w, h):
            D.rectangle((.006*w, .015*h, .994*w, .985*h), outline=BL, width=int(.035*h)); f = ImageFont.truetype(NEG, int(.165*h))
            for i, (a, b, u) in enumerate(L):
                y = (.19+.205*i)*h; D.text((.055*w, y), a, font=f, fill=BL, anchor='lm')
                if b: D.text((.835*w, y), b, font=f, fill=BL, anchor='rm'); D.text((.848*w, y-(.03*h if u != 'Tm.' else 0)), u, font=f, fill=BL, anchor='lm'); x0, x1 = .055*w+f.getlength(a), .835*w-f.getlength(b); [D.ellipse((x-.012*h, y+.045*h, x+.012*h, y+.069*h), fill=BL) for x in np.arange(x0+.03*h, x1-.02*h, .05*h)]
        return f_
    placa('datosm', datos([('TARA', '99', 'Tm.'), ('PESO EN SERVICIO', '105', '“'), ('FRENO AUT', '65', '“'), ('FRENO AUT. REMOLCADA', '', '')])); placa('datost', datos([('TARA', '26', 'Tm.'), ('PESO EN SERVICIO', '67', '“'), ('FRENO AUT', '30', '“'), ('FRENO MANO AUT', '20', '“')]))
    LT = (176, 140, 96); placa('frente1', lambda D, H, w, h: letras(D, H, (.5*w, .5*h), 'RENFE', .82*h, .96*w, LT), .8, R_); placa('frente2', lambda D, H, w, h: serie(D, H, w, h, .5*h, .82*h, .02*w, .98*w, LT), .8, R_)
    placa('faro', lambda D, H, w, h: (D.rectangle((0, 0, w, h), fill=(24, 25, 27)), D.rectangle((.06*w, .10*h, .94*w, .90*h), fill=(150, 142, 120)), letras(D, H, (w/2, h/2), '2295', .50*h, .70*w, (206, 206, 196))), .3)
    # ---- guardar
    hb = cv2.GaussianBlur(hgt, (0, 0), .8); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.6, b*1.6, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(SAL+'/T_141F_Color.png', np.uint8(np.clip(col+rng.normal(0, .8, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_141F_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1])
    cv2.imwrite(SAL+'/T_141F_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (2048, 2048), interpolation=cv2.INTER_AREA)*255))
if __name__ == '__main__': main()
