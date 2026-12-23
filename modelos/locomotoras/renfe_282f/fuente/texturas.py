"""Atlas 4096 de la locomotora articulada Garratt Renfe 282F: color, normales y rugosidad/metal.
'd' es la distancia al primer eje, creciendo hacia atras; 't', el desarrollo desde lo alto de la caldera o del deposito."""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
N = 4096; K = 390; KV = 312                          # px por metro en chapa pintada y en las vigas
D0, D1, HC = 6.17, 13.98, 3.30; CAL = (0, 0, int((D1-D0)*K), int(HC*K))          # caldera (los dos costados, reflejados)
C0, C1, CZ0, CZ1 = 13.90, 16.43, 1.72, 3.88; CAB = (CAL[2]+6, 0, int((C1-C0)*K), int((CZ1-CZ0)*K))          # costado de la cabina
HT = 2.90; Y2 = CAL[3]+4; T0, T1 = .34, 5.18; DEL = (0, Y2, int((T1-T0)*K), int(HT*K)); R0, R1 = .34, 5.96; TRA = (DEL[2]+6, Y2, int((R1-R0)*K), int(HT*K))          # depositos delantero y trasero, cada uno en la distancia a su eje extremo
Y3 = Y2+DEL[3]+4; U0, U1, HU = 1.35, 5.96, 1.62; TOL = (0, Y3, int((U1-U0)*K), int(HU*K)); FX, FZ0, FZ1 = 1.52, 1.73, 3.34; FRE = (TOL[2]+6, Y3, int(2*FX*K), int((FZ1-FZ0)*K))          # deposito de fuel alto y testero
Y4 = Y3+TOL[3]+4; V0, V1, VZ0, VZ1 = 5.40, 17.20, .90, 1.75; VIG = (0, Y4, int((V1-V0)*KV), int((VZ1-VZ0)*KV))          # vigas del bastidor de la caldera
X3 = FRE[0]+FRE[2]+6; APR = (X3, Y3, 300, 300); PEL = (X3+306, Y3, 300, 300); PC = 60; PX, PY = X3, Y3+306; NC = 14; HOG = (CAB[0], CAB[3]+6, 420, 420); LAG = (CAB[0]+426, CAB[3]+6, 300, 300)          # chapa estriada, rejilla, paleta, frente del hogar y manguera calorifugada
PAL = {  # nombre: (hex, rugosidad, metal)
 'negro':('#17181b',.34,.05),'mate':('#141414',.85,0),'humo':('#1a1b1d',.42,.1),'gris':('#6d6a66',.45,.55),'rojo':('#c2261f',.36,0),'blanco':('#8d8984',.38,.65),'cilindro':('#1b1c1f',.28,.15),'hierro':('#232427',.42,.15),
 'acero':('#8d8a84',.38,.85),'pulido':('#c0c0be',.2,1),'llanta':('#26231f',.5,.3),'rueda':('#191a1d',.42,.1),'bronce':('#97814f',.45,.6),'laton':('#b89a58',.28,.9),'cobre':('#a8603a',.32,.85),'tubo':('#1f2023',.38,.2),
 'bastidor':('#19191b',.55,.1),'polvo':('#302a25',.9,.1),'cubierta':('#2f3032',.8,.05),'interior':('#22302b',.7,0),'techo':('#292b2e',.5,0),'cuero':('#4a2f22',.8,0),'esfera':('#e6e2d4',.4,0),
 'optica':('#d3d8da',.12,.9),'goma':('#2c2a29',.9,0),'oxido':('#4a392e',.8,.2),'hueso':('#cfcabb',.6,0),'aluminio':('#b9bcbe',.35,.8),'biela':('#6d6a66',.4,.6),'rojoluz':('#8c1a16',.2,0),'amarillo':('#cdb04a',.5,0),'lona':('#8f8b80',.85,0)}
names = list(PAL)
def sw(n): i = names.index(n); return ((PX+(i % NC)*PC+PC/2)/N, 1-(PY+(i//NC)*PC+PC/2)/N)
def _uv(R, a, b): return ((R[0]+np.clip(a, 1.5, R[2]-1.5))/N, 1-(R[1]+np.clip(b, 1.5, R[3]-1.5))/N)
def uv_cal(d, t): return _uv(CAL, (d-D0)*K, t*K)
def uv_cab(d, z): return _uv(CAB, (d-C0)*K, (CZ1-z)*K)
def uv_dep(tras, d, t): return _uv(TRA, (d-R0)*K, t*K) if tras else _uv(DEL, (d-T0)*K, t*K)
def uv_tol(d, t): return _uv(TOL, (d-U0)*K, t*K)
def uv_fre(x, z): return _uv(FRE, (x+FX)*K, (FZ1-z)*K)
def uv_vig(d, z): return _uv(VIG, (d-V0)*KV, (VZ1-z)*KV)
def uv_rect(R, a, b): return ((R[0]+2+a*(R[2]-4))/N, 1-(R[1]+2+(1-b)*(R[3]-4))/N)
PIELES = (CAL, CAB, DEL, TRA, TOL, FRE, VIG)         # llevan la suciedad pintada: sin oclusion por vertice
BAN = [7.90, 8.84, 9.81, 10.78, 11.72, 12.83, 13.60]                    # flejes del calorifugado
JD, JT = (1.60, 2.80, 4.00), (1.60, 2.90, 4.02)      # costuras de los depositos
# ---- placas: clave -> (ancho y alto en m)
KT = 1400; PLACAS = {'num': (.595, .185), 'fab': (.40, .30), 'rombo': (.15, .20), 'freno': (.29, .17), 'datos': (.27, .20), 'uic': (.32, .045), 'renfe': (.60, .19), 'numt': (.78, .19), 'faro': (.42, .17)}
def _colocar():
    R = {}; x, y, fila = 0, Y4+VIG[3]+6, 0
    for k, (w, h) in sorted(PLACAS.items(), key=lambda q: -q[1][1]):
        w, h = int(w*KT), int(h*KT)
        if x+w > N-4: x = 0; y += fila+5; fila = 0
        R[k] = (x, y, w, h); x += w+5; fila = max(fila, h)
    assert y+fila < N, 'las placas no caben'; return R
RECT = _colocar(); assert X3+NC*PC < N and CAB[0]+CAB[2] < N and TRA[0]+TRA[2] < N and VIG[2] < N and PY+3*PC < Y4 and HOG[1]+HOG[3] < Y2
rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32); T_ = lambda c: tuple(int(v) for v in c)
NEG = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'

def main():
    rng = np.random.default_rng(282)
    def ruido(h, w, sx, sy, seed):
        q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]; aa = lambda d, k=K: np.clip(d*k+.5, 0, 1); P_ = {k: rgb(v[0]) for k, v in PAL.items()}
    G, R_, SU, HO, CL = P_['negro'], P_['rojo'], rgb('#37312a'), rgb('#070707'), rgb('#454a52')
    col = np.zeros((N, N, 3), np.float32)+G; rough = np.full((N, N), .5, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32)
    def malla(R, a0, b0, b1, k=K): return np.meshgrid((a0+np.arange(R[2])/k).astype(np.float32), np.linspace(b0, b1, R[3]).astype(np.float32))
    def pinta(R, c, r, h): s = (slice(R[1], R[1]+R[3]), slice(R[0], R[0]+R[2])); col[s] = c; rough[s] = r; hgt[s] = h
    def remache(H, x, y, r=3, v=1.5): cv2.circle(H, (int(round(x*16)), int(round(y*16))), int(r*16), float(v), -1, cv2.LINE_AA, 4)
    def chapa(R, seed, sucio):                                          # esmalte negro de locomotora cuidada: vetas, manchas, roces y algo de polvo
        h, w = R[3], R[2]; st, m, f, g = ruido(h, w, 3, 110, seed), ruido(h, w, 90, 60, seed+1), ruido(h, w, 4, 4, seed+2), ruido(h, w, 14, 9, seed+3)
        c = np.broadcast_to(G, (h, w, 3))*(1+.05*m+.04*st+.015*f)[..., None]; c = mix(c, CL, np.clip(.08*(g-1.4)+.02*(st-.6), 0, .2)); d = np.clip(sucio*(1+.35*m+.30*st), 0, .7); return mix(c, SU, d), .27+.03*m+.02*st+.5*d+.01*f
    def chorros(U, T, L):                                               # chorretones: (posicion, inicio, ancho, largo), t hacia abajo
        q = np.zeros(U.shape, np.float32)
        for x, t, w, l in L: q = np.maximum(q, np.exp(-((U-x)/w)**2)*np.clip((T-t)*4, 0, 1)*np.clip(1-(T-t)/l, 0, 1))
        return q
    lin = lambda H, a, b, v, w: cv2.line(H, tuple(int(q) for q in a), tuple(int(q) for q in b), v, w)
    fin = lambda R, c, r, H: pinta(R, mix(c, HO, np.clip(.45*np.clip(-H, 0, 1), 0, .7)), r, H)
    # ---- caldera
    U, T = malla(CAL, D0, 0, HC); H = np.zeros(U.shape, np.float32); X = lambda d: (d-D0)*K; Y = lambda t: t*K
    c, r = chapa(CAL, 10, .02+.24*np.clip((T-2.0)/1.2, 0, 1)**1.4+.04*np.exp(-T/.35)); hol = np.zeros(U.shape, np.float32)
    for b in BAN: hol = np.maximum(hol, np.exp(-((np.abs(U-b)-.030)/.006)**2)); H += 2.0*aa(.028-np.abs(U-b))
    for t in np.arange(.05, HC, .10): remache(H, X(6.23), Y(t), 4, 2.6); remache(H, X(7.76), Y(t), 3.4, 2.2)
    lin(H, (X(7.81), 0), (X(7.81), CAL[3]), -2, 4)
    for x in (12.35, 13.12): lin(H, (X(x), Y(.8)), (X(x), CAL[3]), -1.6, 3); [remache(H, X(x+o), Y(t), 2.2) for t in np.arange(1., HC, .22) for o in (-.03, .03)]
    for a, b in zip([7.81]+BAN, BAN): lin(H, (X(a+.03), Y(2.2)), (X(b-.03), Y(2.2)), -1.3, 3)
    lin(H, (X(11.9), Y(1.52)), (X(D1), Y(1.52)), -1.3, 3); [remache(H, X(x), Y(1.55), 2.4) for x in np.arange(12., D1, .13)]
    ch = chorros(U, T, ((9.2, .5, .16, 1.6), (8.2, .8, .06, 1.7), (11.0, .3, .10, 1.7), (12.7, .2, .20, 1.2), (7.1, .4, .30, 1.6), (12.4, 1., .05, 1.2), (10.2, .9, .05, 1.8)))
    c = mix(c, rgb('#5c5853'), np.clip(.16*ch*(1+.6*ruido(*U.shape, 2, 60, 77)), 0, .4)); c = mix(c, HO, np.clip(.6*hol, 0, .85)); fin(CAL, c, r+.10*ch, H)
    # ---- cabina
    U, Z = malla(CAB, C0, CZ1, CZ0); H = np.zeros(U.shape, np.float32); X = lambda d: (d-C0)*K; Y = lambda z: (CZ1-z)*K
    c, r = chapa(CAB, 50, .015+.18*np.clip((2.0-Z)/.3, 0, 1)**1.6+.03*np.clip((Z-3.6)/.2, 0, 1)); lin(H, (0, Y(2.87)), (X(15.30), Y(2.87)), -1.6, 3)
    for x in np.arange(14.02, 16.34, .09): [remache(H, X(x), Y(z), 2.4, 1.5) for z in (3.78, 1.80)]
    for z in np.arange(1.85, 3.8, .10): [remache(H, X(x), Y(z), 2.4, 1.5) for x in (14.01, 16.30)]
    for z in np.arange(1.85, 2.9, .10): [remache(H, X(x), Y(z), 2.4, 1.5) for x in (16.00,)]
    fin(CAB, c, r, H)
    # ---- depositos
    for R, a0, J, fin_, seed in ((DEL, T0, JD, 5.12, 30), (TRA, R0, JT, 5.92, 40)):
        U, T = malla(R, a0, 0, HT); H = np.zeros(U.shape, np.float32); X = lambda d: (d-a0)*K; Y = lambda t: t*K; c, r = chapa(R, seed, .02+.22*np.clip((T-2.45)/.4, 0, 1)**1.6+.05*np.exp(-T/.5))
        for x in J: lin(H, (X(x), 0), (X(x), R[3]), -1.8, 3); [remache(H, X(x+o), Y(t+(.03 if o > 0 else 0)), 3.0, 1.9) for t in np.arange(.02, HT, .06) for o in (-.032, .032)]
        for x in (a0+.05, fin_): [remache(H, X(x), Y(t), 3.0, 1.9) for t in np.arange(.02, HT, .06)]
        for x in np.arange(a0+.05, fin_, .10): remache(H, X(x), Y(2.80 if a0 == T0 else 2.76), 2.4, 1.5)
        if R is TRA:                                                    # medianera entre el agua y el fuel, y chapa que la dobla
            [remache(H, X(x), Y(1.93), 2.4, 1.7) for x in np.arange(1.65, 4.9, .055)]; lin(H, (X(1.6), Y(1.60)), (X(4.62), Y(1.60)), 2.2, 4)
        ch = chorros(U, T, ((1.2, .9, .05, 1.4), (2.2, .4, .20, 1.7), (3.3, 1., .06, 1.5), (4.5, .9, .10, 1.3), (1.9, 1.5, .04, 1.1))); c = mix(c, rgb('#514c46'), np.clip(.18*ch*(1+.5*ruido(*U.shape, 2, 50, seed+8)), 0, .4)); fin(R, c, r+.08*ch, H)
    U, T = malla(TOL, U0, 0, HU); H = np.zeros(U.shape, np.float32); c, r = chapa(TOL, 60, .03+.06*np.clip((T-1.3)/.3, 0, 1))
    for x in (2.95, 4.02): lin(H, ((x-U0)*K, 0), ((x-U0)*K, TOL[3]), -1.4, 3)
    for x in np.arange(U0+.05, U1, .12): remache(H, (x-U0)*K, .62*K, 2.2, 1.4)
    ch = chorros(U, T, ((2.6, .1, .2, 1.4), (4.6, .1, .15, 1.4), (3.4, .2, .08, 1.3))); fin(TOL, mix(c, rgb('#514c46'), .16*ch), r+.08*ch, H)
    # ---- testero de los depositos
    U, Z = malla(FRE, -FX, FZ1, FZ0); H = np.zeros(U.shape, np.float32); X = lambda x: (x+FX)*K; Y = lambda z: (FZ1-z)*K; c, r = chapa(FRE, 90, .02+.16*np.clip((2.0-Z)/.3, 0, 1)**1.5)
    q = [(-1.455, z) for z in np.arange(1.80, 2.88, .055)]+[(-1.075-.38*np.cos(a), 2.88+.38*np.sin(a)) for a in np.arange(.14, 1.57, .145)]+[(x, 3.262) for x in np.arange(-1.07, .01, .055)]
    [remache(H, X(e*x), Y(z), 3.0, 1.9) for x, z in q for e in (1, -1)]; lin(H, (X(0), Y(3.25)), (X(0), Y(1.75)), -1.8, 3)
    for x in (-.03, .03): [remache(H, X(x), Y(z+x/2), 3.0, 1.9) for z in np.arange(1.78, 3.2, .06)]
    for x in np.arange(-1.45, 1.46, .10): remache(H, X(x), Y(1.80), 2.4, 1.5)
    fin(FRE, c, r, H)
    # ---- vigas
    U, Z = malla(VIG, V0, VZ1, VZ0, KV); H = np.zeros(U.shape, np.float32); c, r = chapa(VIG, 110, .10+.10*np.clip((1.3-Z)/.4, 0, 1)); [remache(H, (x-V0)*KV, (VZ1-1.66)*KV, 2.4, 1.6) for x in np.arange(5.5, 17.1, .16)]
    for x in (7.35, 8.75, 11.70, 13.97, 15.2): [remache(H, (x-V0)*KV, (VZ1-z)*KV, 2.4, 1.6) for z in np.arange(1.15, 1.65, .10)]
    fin(VIG, c, r+.08, H)
    # ---- paleta
    for i, n in enumerate(names): hx, r_, m_ = PAL[n]; q = (slice(PY+(i//NC)*PC, PY+(i//NC+1)*PC), slice(PX+(i % NC)*PC, PX+(i % NC+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_; hgt[q] = 0
    # ---- chapa estriada, rejilla, manguera y puerta del hogar
    X2, Y2_ = np.meshgrid(np.arange(300), np.arange(300)); q = lambda a, p: np.minimum(a % p, p-a % p); e = (q(X2+2*Y2_, 60) < 4) | (q(X2-2*Y2_, 60) < 4); n = ruido(300, 300, 25, 25, 5); pinta(APR, np.where(e[..., None], rgb('#363a42'), rgb('#1c1e23'))*(1+.10*n)[..., None], .58+.05*n, e*2.0)
    b = (X2 % 20 < 4) | (Y2_ % 20 < 4); pinta(PEL, np.where(b[..., None], rgb('#55585a'), rgb('#101112')), .7, b*2.)
    b = np.cos(2*np.pi*X2/20); n = ruido(300, 300, 30, 12, 7); pinta(LAG, rgb('#8f8b80')*(.86+.14*b+.09*n)[..., None], .85, 3.*b)
    im = Image.new('RGB', (HOG[2], HOG[3]), (30, 32, 34)); D = ImageDraw.Draw(im); w = HOG[2]           # frente del hogar: aparatos aproximados
    for x in np.arange(.06, 1, .09): [D.ellipse((x*w-3, y*w-3, x*w+3, y*w+3), fill=(58, 60, 62)) for y in (.47, .95)]
    for x, y in ((.22, .56), (.40, .55), (.58, .55), (.76, .56), (.16, .30), (.84, .30)): D.ellipse(((x-.045)*w, (y-.045)*w, (x+.045)*w, (y+.045)*w), fill=(20, 22, 24), outline=(120, 120, 112), width=3)
    D.rounded_rectangle((.32*w, .66*w, .68*w, .93*w), 30, fill=(44, 40, 38), outline=(18, 18, 18), width=5); D.ellipse((.46*w, .76*w, .54*w, .84*w), fill=(250, 170, 70), outline=(90, 80, 60), width=4)
    for x, y, q_ in ((.34, .11, .042), (.70, .12, .05), (.60, .20, .035), (.83, .19, .035), (.20, .16, .03)): D.ellipse([(x-q_)*w, (y-q_)*w, (x+q_)*w, (y+q_)*w], fill=(226, 222, 208), outline=(170, 140, 80), width=5); D.line((x*w, y*w, (x+q_*.6)*w, (y-q_*.5)*w), fill=(30, 30, 30), width=3)
    for x0, y0, x1, y1, c_ in ((.27, .2, .27, .95, 'cobre'), (.10, .3, .10, .95, 'laton'), (.75, .25, .75, .95, 'cobre'), (.90, .4, .90, .95, 'laton'), (.66, .24, .72, .5, 'laton'), (.44, .2, .44, .45, 'laton')): D.line((x0*w, y0*w, x1*w, y1*w), fill=T_(P_[c_]), width=6)
    for x, y in ((.46, .06), (.56, .07), (.62, .05), (.90, .62), (.10, .80)): D.ellipse([(x-.032)*w, (y-.032)*w, (x+.032)*w, (y+.032)*w], outline=(190, 40, 34), width=6); D.line(((x-.03)*w, y*w, (x+.03)*w, y*w), fill=(190, 40, 34), width=3)
    pinta(HOG, np.asarray(im, np.float32), .5, 0)
    # ---- placas
    ORO, AM = (212, 192, 140), (206, 186, 74)
    def placa(k, f, met=0., fondo=G):
        gx, gy, gw, gh = RECT[k]; e = 4; im = Image.new('RGB', (gw*e, gh*e), T_(fondo)); D = ImageDraw.Draw(im); im2 = Image.fromarray(np.zeros((gh*e, gw*e), np.uint8)); f(D, ImageDraw.Draw(im2), gw*e, gh*e); s = (slice(gy, gy+gh), slice(gx, gx+gw)); m = np.asarray(im2.resize((gw, gh), Image.LANCZOS), np.float32)/255
        col[s] = np.asarray(im.resize((gw, gh), Image.LANCZOS), np.float32)*(1+.02*ruido(gh, gw, 12, 8, len(k)))[..., None]; hgt[s] = 3.5*m; rough[s] = .42-.12*m*met; metal[s] = met*m*.7
    def letras(D, H, xy, t, h, w, c=ORO):
        """rotulo de altura h y anchura w, centrado en xy"""
        f = ImageFont.truetype(NEG, int(h/.72)); g = Image.new('L', (int(f.getlength(t))+8, int(2*h)), 0); ImageDraw.Draw(g).text((4, h), t, font=f, fill=255, anchor='lm'); g = g.crop(g.getbbox()).resize((max(1, int(w)), max(1, int(h))), Image.LANCZOS)
        for d, q in ((D, c), (H, 255)):
            if d is not None: d._image.paste(Image.new(d._image.mode, g.size, q), (int(xy[0]-w/2), int(xy[1]-h/2)), g)
    def serie(D, H, y, a, x0, x1, c=ORO):                               # 282 F 0421, con la F pequena y subrayada
        L = x1-x0; letras(D, H, (x0+.155*L, y), '282', a, .31*L, c); letras(D, H, (x0+.375*L, y-.15*a), 'F', .68*a, .08*L, c); letras(D, H, (x0+.715*L, y), '0421', a, .56*L, c); [d.rectangle((x0+.335*L, y+.36*a, x0+.415*L, y+.48*a), fill=q) for d, q in ((D, c), (H, 255)) if d is not None]
    def num(D, H, w, h):
        D.rectangle((0, 0, w, h), fill=ORO); H.rectangle((0, 0, w, h), fill=255); b = .10*h; D.rectangle((b, b, w-b, h-b), fill=T_(R_)); H.rectangle((b, b, w-b, h-b), fill=0); serie(D, H, .5*h, .52*h, .08*w, .92*w)
    placa('num', num, 1.)
    def fab(D, H, w, h):                                                # placa del constructor: Galindo, 1960, numero 730
        for e_, c_, v in ((0, ORO, 255), (.035, (24, 24, 26), 0), (.06, ORO, 255), (.075, (24, 24, 26), 0)): q = [(e_*w+.0*w, (.16+e_*.7)*h)]+[(w*(.5-.42*np.cos(a)), h*(.10+e_-.10*np.sin(a)+.0)) for a in np.linspace(0, np.pi, 15)]+[((1-e_)*w, (.16+e_*.7)*h), ((1-e_)*w, (.84-e_*.7)*h)]+[(w*(.5+.42*np.cos(a)), h*(.90-e_+.10*np.sin(a))) for a in np.linspace(0, np.pi, 15)]+[(e_*w, (.84-e_*.7)*h)]; D.polygon(q, fill=c_); H.polygon(q, fill=v)
        letras(D, H, (.5*w, .19*h), 'SOCIEDAD ESPAÑOLA DE CONSTRUCCIONES', .07*h, .72*w); letras(D, H, (.5*w, .32*h), 'GALINDO', .11*h, .34*w); letras(D, H, (.22*w, .49*h), 'AÑO 1960', .10*h, .28*w); letras(D, H, (.78*w, .49*h), 'Nº 730', .10*h, .24*w); letras(D, H, (.5*w, .66*h), 'BILBAO', .11*h, .30*w); letras(D, H, (.5*w, .81*h), 'BABCOCK & WILCOX', .12*h, .74*w)
        [d.ellipse((.5*w-.065*h, .425*h, .5*w+.065*h, .555*h), fill=c_) for d, c_ in ((D, (226, 222, 210)), (H, 255))]
    placa('fab', fab, .9)
    def rombo(D, H, w, h):
        q = lambda e: [(w/2, e*h), (w-e*w, h/2), (w/2, h-e*h), (e*w, h/2)]; D.polygon(q(.01), fill=AM); D.polygon(q(.07), fill=T_(G)); letras(D, None, (w/2, h/2), '70', .23*h, .42*w, AM)
    placa('rombo', rombo)
    def tabla(L):
        def f_(D, H, w, h):
            D.rectangle((.008*w, .015*h, .992*w, .985*h), outline=AM, width=int(.035*h)); n = len(L)
            for i, (a, b) in enumerate(L):
                y = (.5+i)/n*h*.86+.07*h; f = ImageFont.truetype(NEG, int(.13*h)); D.text((.055*w, y), a, font=f, fill=AM, anchor='lm'); D.text((.95*w, y), b, font=f, fill=AM, anchor='rm')
        return f_
    placa('freno', tabla([('FRENO DE AIRE', ''), ('K - Fm. II', 'P 70 tm.')])); placa('datos', tabla([('TARA', '132 tm'), ('SERVICIO', '173 tm'), ('FRENO AUT.', '78 tm'), ('F. MANO', '42 tm')])); placa('uic', lambda D, H, w, h: letras(D, None, (w/2, h/2), '92 71 69 33107-5', .8*h, .98*w, AM))
    placa('renfe', lambda D, H, w, h: letras(D, H, (.5*w, .5*h), 'RENFE', .80*h, .96*w, AM), .3, R_); placa('numt', lambda D, H, w, h: serie(D, H, .5*h, .80*h, .02*w, .98*w, AM), .3, R_)
    placa('faro', lambda D, H, w, h: (D.rectangle((0, 0, w, h), fill=(150, 152, 154)), D.rectangle((.03*w, .07*h, .97*w, .93*h), fill=(214, 214, 206)), serie(D, None, .5*h, .52*h, .08*w, .92*w, (34, 34, 36))), .2)
    # ---- guardar
    hb = cv2.GaussianBlur(hgt, (0, 0), .8); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.6, b*1.6, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(SAL+'/T_282F_Color.png', np.uint8(np.clip(col+rng.normal(0, .8, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_282F_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1])
    cv2.imwrite(SAL+'/T_282F_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (2048, 2048), interpolation=cv2.INTER_AREA)*255))
if __name__ == '__main__': main()
