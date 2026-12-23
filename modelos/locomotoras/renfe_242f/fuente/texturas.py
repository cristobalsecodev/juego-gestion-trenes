"""Atlas 4096 de la locomotora de vapor Renfe 242F «Confederacion» y su tender: color, normales y rugosidad/metal.
'd' es la distancia al primer eje del bogie delantero, creciendo hacia atras; 't', el desarrollo desde lo alto de la caldera."""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
N = 4096; K = 400                                    # px por metro en chapa pintada
D0, HC = 4.02, 3.36; CAL = (0, 0, 4040, int(HC*K))   # calorifugado de la caldera y caja de fuegos (los dos costados, reflejados)
T0, T1, TZ0, TZ1 = 16.04, 24.62, 1.54, 3.56; TEN = (0, CAL[3]+4, int((T1-T0)*K), int((TZ1-TZ0)*K))          # costado del tender y vuelta de la esquina
C0, C1, CZ0, CZ1 = 13.98, 15.78, 1.72, 3.98; Y2 = TEN[1]+TEN[3]+4; CAB = (0, Y2, int((C1-C0)*K), int((CZ1-CZ0)*K))          # costado de la cabina
DX0, DX1, DS = -1.06, 2.14, 1.50; DEF = (CAB[2]+6, Y2, int((DX1-DX0)*K), int(DS*K))          # deflector de humos, desarrollado
RX, RZ0, RZ1 = 1.20, 1.54, 2.74; REA = (DEF[0]+DEF[2]+6, Y2, int(2*RX*K), int((RZ1-RZ0)*K))          # testero trasero del tender
PC = 60; PX, PY = REA[0], REA[1]+REA[3]+8            # paleta
APR = (REA[0]+REA[2]+6, Y2, 300, 300); MAD = (APR[0]+306, Y2, 300, 300); PEL = (MAD[0]+306, Y2, 300, 300); HOG = (APR[0], Y2+306, 420, 420)          # chapa estriada, madera, rejilla y frente del hogar
PAL = {  # nombre: (hex, rugosidad, metal)
 'verde':('#2c7748',.34,0),'verdeo':('#245f3b',.4,0),'rojo':('#b22a20',.42,0),'negro':('#141516',.55,.05),'mate':('#1b1b1b',.85,0),'humo':('#202225',.5,.15),'gris':('#3a3c3e',.6,.1),'cilindro':('#45474a',.5,.25),
 'acero':('#8d8a84',.38,.85),'pulido':('#c6c6c4',.2,1),'llanta':('#5a4a3e',.6,.45),'rueda':('#26282a',.6,.1),'bronce':('#8a744a',.4,.7),'laton':('#b89a58',.28,.9),'cobre':('#8c4f34',.4,.8),'tubo':('#25272a',.5,.25),
 'blanco':('#d9d9d4',.4,0),'barra':('#b9b6ae',.45,.3),'techo':('#4d4e50',.7,0),'oxido':('#5b4335',.8,.2),'polvo':('#4b4238',.9,.1),'bastidor':('#1e1f20',.7,.1),'cuero':('#2a211b',.8,0),'esfera':('#e6e2d4',.4,0),
 'optica':('#d3d8da',.12,.9),'goma':('#5a5348',.9,0),'cubierta':('#6d6961',.85,.05),'interior':('#2a2c2b',.75,0),'rojoluz':('#8c1a16',.2,0),'biela':('#6d6860',.42,.75),'hueso':('#b9ac8f',.7,0),'visera':('#2d2f31',.65,0)}
names = list(PAL); NC = 14
def sw(n): i = names.index(n); return ((PX+(i % NC)*PC+PC/2)/N, 1-(PY+(i//NC)*PC+PC/2)/N)
def _uv(R, a, b): return ((R[0]+np.clip(a, 1.5, R[2]-1.5))/N, 1-(R[1]+np.clip(b, 1.5, R[3]-1.5))/N)
def uv_cal(d, t): return _uv(CAL, (d-D0)*K, t*K)
def uv_ten(d, z): return _uv(TEN, (d-T0)*K, (TZ1-z)*K)
def uv_cab(d, z): return _uv(CAB, (d-C0)*K, (CZ1-z)*K)
def uv_def(d, s): return _uv(DEF, (d-DX0)*K, (DS-s)*K)
def uv_tra(x, z): return _uv(REA, (x+RX)*K, (RZ1-z)*K)
def uv_rect(R, a, b): return ((R[0]+2+a*(R[2]-4))/N, 1-(R[1]+2+(1-b)*(R[3]-4))/N)
BAN = [4.10, 5.38, 6.76, 8.16, 9.56, 10.78, 11.46, 12.97]               # flejes del calorifugado
COL = [(24.09, 1), (23.48, 0), (22.51, 0), (21.76, 0), (20.51, 2), (19.63, 0), (18.55, 0), (17.52, 0), (17.26, 0)]          # columnas de remaches del tender: 0 sueltos, 1 junta, 2 junta doble
# ---- placas: clave -> (ancho y alto en m)
KT = 760; PLACAS = {'num': (.60, .18), 'oval': (.36, .21), 'rombo': (.19, .25), 'datos': (.62, .19), 'frente1': (.50, .20), 'frente2': (.60, .20), 'faro': (.26, .13), 'cat': (.80, .55)}
def _colocar():
    R = {}; x, y, fila, x0 = HOG[0]+HOG[2]+6, HOG[1], 0, HOG[0]+HOG[2]+6
    for k, (w, h) in sorted(PLACAS.items(), key=lambda q: -q[1][1]):
        w, h = int(w*KT*(.5 if k == 'cat' else 1)), int(h*KT*(.5 if k == 'cat' else 1))
        if x+w > N-4: x = x0; y += fila+5; fila = 0
        R[k] = (x, y, w, h); x += w+5; fila = max(fila, h)
    assert y+fila < N, 'las placas no caben'; return R
RECT = _colocar()
rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32); T_ = lambda c: tuple(int(v) for v in c)
DIR = '/usr/share/fonts/truetype/'; NEG = DIR+'liberation/LiberationSans-Bold.ttf'

def main():
    rng = np.random.default_rng(242)
    def ruido(h, w, sx, sy, seed):
        q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]; aa = lambda d, k=K: np.clip(d*k+.5, 0, 1); P_ = {k: rgb(v[0]) for k, v in PAL.items()}
    G, R_, SU, HO, CL = P_['verde'], P_['rojo'], rgb('#3c3b30'), rgb('#1d1c1a'), rgb('#6fa47e')
    col = np.zeros((N, N, 3), np.float32)+G; rough = np.full((N, N), .5, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32)
    def malla(R, a0, a1, b0, b1): return np.meshgrid(np.linspace(a0, a1, R[2]).astype(np.float32), np.linspace(b0, b1, R[3]).astype(np.float32))
    def pinta(R, c, r, h): s = (slice(R[1], R[1]+R[3]), slice(R[0], R[0]+R[2])); col[s] = c; rough[s] = r; hgt[s] = h
    def remache(H, x, y, r=3, v=1.1): cv2.circle(H, (int(round(x*16)), int(round(y*16))), int(r*16), float(v), -1, cv2.LINE_AA, 4)
    def chapa(R, seed, sucio, base=G):                                  # pintura verde envejecida: vetas verticales, manchas y roces claros
        h, w = R[3], R[2]; st, m, f, g = ruido(h, w, 3, 110, seed), ruido(h, w, 90, 60, seed+1), ruido(h, w, 4, 4, seed+2), ruido(h, w, 14, 9, seed+3)
        c = np.broadcast_to(base, (h, w, 3))*(1+.030*m+.018*st+.012*f)[..., None]; c = mix(c, CL, np.clip(.05*(g-1.4), 0, .25)); d = np.clip(sucio*(1+.35*m+.30*st), 0, .75); return mix(c, SU, d), .33+.45*d+.02*f, d
    # ---- caldera
    U, T = malla(CAL, D0, D0+CAL[2]/K, 0, HC); H = np.zeros(U.shape, np.float32); X = lambda d: (d-D0)*K; Y = lambda t: t*K
    c, r, _ = chapa(CAL, 10, .03+.30*np.clip((T-1.9)/1.1, 0, 1)**1.4+.05*np.exp(-T/.35)); hol = np.zeros(U.shape, np.float32)
    for b in BAN: hol = np.maximum(hol, np.exp(-((np.abs(U-b)-.026)/.006)**2)); H += 2.2*aa(.024-np.abs(U-b))
    for a, b in ((11.47, 12.95), (12.99, 14.05)):                       # paneles de la caja de fuegos con sus tornillos
        for t in (1.28, 1.92): cv2.line(H, (int(X(a)), int(Y(t))), (int(X(b)), int(Y(t))), -1.6, 3); [remache(H, X(x), Y(t+o)) for x in np.arange(a+.08, b, .16) for o in (-.035, .035)]
    cv2.line(H, (int(X(12.2)), int(Y(1.28))), (int(X(12.2)), int(Y(2.8))), -1.4, 3)
    for a, b in zip(BAN, BAN[1:]): cv2.line(H, (int(X(a+.03)), int(Y(2.35))), (int(X(b-.03)), int(Y(2.35))), -1.3, 3)          # junta horizontal, baja
    for t in np.arange(.06, HC, .115): remache(H, X(4.055), Y(t), 4, 1.6)
    chor = np.zeros(U.shape, np.float32)                                # chorretones de vapor bajo valvulas y griferia
    for x, t, w, l in ((9.6, .5, .10, 1.4), (10.9, .3, .12, 1.0), (6.3, .8, .07, 1.7), (5.1, .9, .06, 1.5), (7.5, .5, .05, 1.0), (13.3, .8, .06, 1.4), (4.8, 1.3, .05, 1.2)): chor = np.maximum(chor, np.exp(-((U-x)/w)**2)*np.clip((T-t)*4, 0, 1)*np.clip(1-(T-t)/l, 0, 1))
    c = mix(c, rgb('#8fb09a'), np.clip(.30*chor*(1+.5*ruido(*U.shape, 2, 60, 77)), 0, .5)); c = mix(c, HO, np.clip(.42*hol+.30*np.clip(-H, 0, 1), 0, .8)); pinta(CAL, c, r+.12*chor, H)
    # ---- costado del tender
    U, Z = malla(TEN, T0, T0+TEN[2]/K, TZ1, TZ0); H = np.zeros(U.shape, np.float32); X = lambda d: (d-T0)*K; Y = lambda z: (TZ1-z)*K
    c, r, _ = chapa(TEN, 30, .03+.26*np.clip((2.05-Z)/.5, 0, 1)**1.6+.10*np.clip((Z-3.2)/.3, 0, 1))
    for x, k in COL:
        if k: cv2.line(H, (int(X(x)), 0), (int(X(x)), TEN[3]), -1.8, 3)
        for z in np.arange(1.62, 3.52, .055 if k else .28):
            if k: remache(H, X(x+.035), Y(z)); remache(H, X(x-.035), Y(z+.027)) if k == 2 else None
            else: [remache(H, X(x), Y(z+o)) for o in (0, .055)]
    for x in np.arange(17.32, T1, .05): remache(H, X(x), Y(2.52+.018*(int(round(x/.05)) % 2)), 2.6)
    cv2.line(H, (int(X(17.24)), int(Y(2.50))), (TEN[2], int(Y(2.50))), -1.3, 2); cv2.line(H, (int(X(17.20)), 0), (int(X(17.20)), TEN[3]), -2.2, 5)
    for x in np.arange(17.3, 24.6, .09): remache(H, X(x), Y(1.60), 2.6)
    for z in (2.72, 2.70, 2.0, 3.2, 3.24): [remache(H, X(16.9+.06*i), Y(z)) for i in range(5)]
    chor = np.zeros(U.shape, np.float32)
    for x, t, w, l in ((18.3, 3.5, .05, 1.5), (19.2, 3.5, .08, 1.1), (20.9, 3.5, .06, 1.7), (21.5, 3.3, .10, 1.3), (23.0, 2.6, .07, .9)): chor = np.maximum(chor, np.exp(-((U-x)/w)**2)*np.clip((t-Z)*5, 0, 1)*np.clip(1-(t-Z)/l, 0, 1))
    c = mix(c, HO, np.clip(.22*chor+.35*np.clip(-H, 0, 1), 0, .7)); pinta(TEN, c, r+.1*chor, H)
    # ---- cabina
    U, Z = malla(CAB, C0, C1, CZ1, CZ0); H = np.zeros(U.shape, np.float32); X = lambda d: (d-C0)*K; Y = lambda z: (CZ1-z)*K
    c, r, _ = chapa(CAB, 50, .025+.22*np.clip((2.05-Z)/.35, 0, 1)**1.6+.05*np.clip((Z-3.7)/.2, 0, 1)); cv2.line(H, (0, int(Y(3.035))), (CAB[2], int(Y(3.035))), -1.8, 4); cv2.line(H, (int(X(14.06)), 0), (int(X(14.06)), CAB[3]), -1.2, 3)
    for x in (14.09, 15.67): [remache(H, X(x), Y(z), 2.8) for z in np.arange(1.85, 3.9, .15)]
    for x in np.arange(14.16, 15.66, .15): remache(H, X(x), Y(1.83), 2.8); remache(H, X(x), Y(3.07), 2.4)
    for x, z in ((15.46, 2.50), (15.38, 2.50), (15.30, 2.50), (15.46, 2.78), (15.38, 2.78), (15.6, 2.0), (15.6, 2.32)): remache(H, X(x), Y(z), 3.4)
    pinta(CAB, mix(c, HO, np.clip(-.35*H, 0, .6)), r, H)
    # ---- deflector
    U, S = malla(DEF, DX0, DX1, DS, 0); H = np.zeros(U.shape, np.float32); X = lambda d: (d-DX0)*K; Y = lambda s: (DS-s)*K
    c, r, _ = chapa(DEF, 70, .03+.10*np.clip((.35-S)/.35, 0, 1)); [remache(H, X(x), Y(s), 3) for x in (.55, ) for s in np.arange(.15, 1.4, .15)]; [remache(H, X(DX0+.12), Y(s), 2.6) or remache(H, X(DX1-.12), Y(s), 2.6) for s in np.arange(.2, 1.35, .12)]; pinta(DEF, c, r, H)
    # ---- testero trasero del tender
    U, Z = malla(REA, -RX, RX, RZ1, RZ0); H = np.zeros(U.shape, np.float32); X = lambda x: (x+RX)*K; Y = lambda z: (RZ1-z)*K
    c, r, _ = chapa(REA, 90, .05+.32*np.clip((2.0-Z)/.5, 0, 1)**1.5); [remache(H, X(x), Y(z+.018*(i % 2)), 2.6) for z in (2.50, 1.62) for i, x in enumerate(np.arange(-RX+.02, RX, .05))]
    for x in (-.80, .80, -.27, .27): [remache(H, X(x), Y(z+o)) for z in np.arange(1.75, 2.45, .24) for o in (0, .05)]
    pinta(REA, mix(c, HO, np.clip(-.3*H, 0, .6)), r, H)
    # ---- paleta
    for i, n in enumerate(names): hx, r_, m_ = PAL[n]; q = (slice(PY+(i//NC)*PC, PY+(i//NC+1)*PC), slice(PX+(i % NC)*PC, PX+(i % NC+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_; hgt[q] = 0
    assert PX+NC*PC < HOG[0]
    # ---- chapa estriada de la plataforma, madera de los pisos, rejilla y puerta del hogar
    X2, Y2_ = np.meshgrid(np.arange(300), np.arange(300)); a = ((X2//12+Y2_//12) % 2 == 0); u, v = (X2 % 12)-5.5, (Y2_ % 12)-5.5; e = np.where(a, (u+v)**2/30+(u-v)**2/4, (u-v)**2/30+(u+v)**2/4) < 1; n = ruido(300, 300, 25, 25, 5); pinta(APR, np.where(e[..., None], rgb('#4c4e50'), rgb('#2e3032'))*(1+.10*n)[..., None], .5+.05*n, e*2.4)
    b = (Y2_ % 50 < 3); n = ruido(300, 300, 60, 2, 6); pinta(MAD, np.where(b[..., None], rgb('#1c1713'), rgb('#54483b')*(1+.12*n)[..., None]), .85, np.where(b, -2., .3*n)); b = (X2 % 20 < 4) | (Y2_ % 20 < 4); pinta(PEL, np.where(b[..., None], rgb('#55585a'), rgb('#101112')), .7, b*2.)
    im = Image.new('RGB', (HOG[2], HOG[3]), T_(P_['interior'])); D = ImageDraw.Draw(im); w = HOG[2]        # frente del hogar: puerta, manometros, grifos y tubos (algo de todo, visto de lejos)
    D.rounded_rectangle((.33*w, .52*w, .67*w, .84*w), 24, fill=(24, 24, 24), outline=(70, 68, 64), width=6); D.ellipse((.45*w, .57*w, .55*w, .64*w), outline=(150, 140, 120), width=5)
    for x, y, q in ((.30, .13, .045), (.70, .14, .05), (.62, .22, .035), (.40, .20, .035), (.83, .30, .035), (.17, .30, .035)): D.ellipse([(x-q)*w, (y-q)*w, (x+q)*w, (y+q)*w], fill=(226, 222, 208), outline=(170, 140, 80), width=5); D.line((x*w, y*w, (x+q*.6)*w, (y-q*.5)*w), fill=(30, 30, 30), width=3)
    for x0, y0, x1, y1, c_ in ((.25, .2, .25, .95, 'cobre'), (.21, .3, .21, .95, 'cobre'), (.29, .35, .29, .95, 'laton'), (.75, .25, .75, .95, 'cobre'), (.79, .4, .79, .95, 'laton'), (.71, .3, .71, .5, 'cobre'), (.36, .3, .36, .5, 'laton'), (.5, .03, .47, .22, 'acero')): D.line((x0*w, y0*w, x1*w, y1*w), fill=T_(P_[c_]), width=6)
    for x, y in ((.25, .55), (.21, .72), (.75, .6), (.79, .75), (.29, .62), (.71, .42)): D.ellipse([(x-.03)*w, (y-.03)*w, (x+.03)*w, (y+.03)*w], outline=(150, 60, 40), width=6)
    pinta(HOG, np.asarray(im, np.float32), .6, 0)
    # ---- placas
    ORO, FR, AM = (206, 172, 104), T_(rgb('#a5281f')), (222, 178, 40)
    def placa(k, f, met=0.):
        gx, gy, gw, gh = RECT[k]; e = 4; im = Image.new('RGB', (gw*e, gh*e), T_(G*.97+SU*.03)); D = ImageDraw.Draw(im); h = np.zeros((gh*e, gw*e), np.uint8); im2 = Image.fromarray(h); f(D, ImageDraw.Draw(im2), gw*e, gh*e); s = (slice(gy, gy+gh), slice(gx, gx+gw)); m = np.asarray(im2.resize((gw, gh), Image.LANCZOS), np.float32)/255
        col[s] = np.asarray(im.resize((gw, gh), Image.LANCZOS), np.float32)*(1+.02*ruido(gh, gw, 12, 8, len(k)))[..., None]; hgt[s] = 3.5*m; rough[s] = .42-.12*m*met; metal[s] = met*m*.8
    def letras(D, H, xy, t, h, w, c=ORO):
        """rotulo de altura h y anchura w, centrado en xy: el tipo de las placas es alto y estrecho"""
        f = ImageFont.truetype(NEG, int(h/.72)); g = Image.new('L', (int(f.getlength(t))+8, int(2*h)), 0); ImageDraw.Draw(g).text((4, h), t, font=f, fill=255, anchor='lm'); g = g.crop(g.getbbox()).resize((int(w), int(h)), Image.LANCZOS)
        for d, q in ((D, c), (H, 255)): d._image.paste(Image.new(d._image.mode, g.size, q), (int(xy[0]-w/2), int(xy[1]-h/2)), g)
    def num(D, H, w, h):
        D.rectangle((0, 0, w, h), fill=FR); [d.rectangle((q*h, q*h, w-q*h, h-q*h), outline=c, width=int(.05*h)) for d, c in ((D, ORO), (H, 255)) for q in (.02,)]; letras(D, H, (.24*w, .5*h), '242', .60*h, .36*w); letras(D, H, (.475*w, .39*h), 'F', .36*h, .06*w); letras(D, H, (.735*w, .5*h), '2009', .60*h, .42*w); D.line((.445*w, .72*h, .505*w, .72*h), fill=ORO, width=int(.06*h))
    placa('num', num, 1.)
    def oval(D, H, w, h):
        D.ellipse((0, 0, w-1, h-1), fill=FR, outline=ORO, width=int(.05*h)); D.ellipse((.13*w, .19*h, .87*w, .81*h), outline=ORO, width=int(.025*h)); letras(D, H, (.5*w, .5*h), 'Nº  703', .22*h, .52*w)
        f = ImageFont.truetype(NEG, int(.092*h))
        for t, up in (('LA MAQUINISTA TERRESTRE Y MARITIMA', 1), ('BARCELONA 1956', 0)):          # rotulo en arco, letra a letra
            n = len(t); s = 2.7 if up else 1.2
            for i, ch in enumerate(t):
                a = (i/(n-1)-.5)*s; x, y = .5*w+.435*w*np.sin(a)*(1 if up else 1), .5*h-.405*h*np.cos(a)*(1 if up else -1); g = Image.new('L', (int(.2*h),)*2, 0); ImageDraw.Draw(g).text((.1*h, .1*h), ch, font=f, fill=255, anchor='mm'); ang = np.degrees(np.arctan2(.405*h*np.sin(a), .435*w*np.cos(a)))*(1 if up else -1); g = g.rotate(-ang, resample=Image.BICUBIC); D._image.paste(Image.new('RGB', g.size, ORO), (int(x-.1*h), int(y-.1*h)), g)
    placa('oval', oval, 1.)
    def rombo(D, H, w, h): D.polygon([(w/2, 0), (w, h/2), (w/2, h), (0, h/2)], fill=AM); D.polygon([(w/2, .10*h), (.88*w, h/2), (w/2, .90*h), (.12*w, h/2)], fill=(36, 34, 28)); D.polygon([(w/2, .125*h), (.855*w, h/2), (w/2, .875*h), (.145*w, h/2)], fill=AM); D.text((w/2, h/2), '125', font=ImageFont.truetype(NEG, int(.24*h)), fill=(36, 34, 28), anchor='mm')
    placa('rombo', rombo)
    def datos(D, H, w, h):
        D.rectangle((.01*w, .03*h, .985*w, .965*h), outline=AM, width=int(.035*h)); f = ImageFont.truetype(NEG, int(.155*h))
        for i, (a, b) in enumerate((('TARA', '126 T.'), ('FRENO AUTO EN SERVICIO', '89  »'), ('FRENO AUTO REMOLCADA', '—'), ('PESO EN SERVICIO', '143  »'))): y = (.19+.205*i)*h; D.text((.05*w, y), a, font=f, fill=AM, anchor='lm'); D.text((.93*w, y), b, font=f, fill=AM, anchor='rm')
        D.line((.72*w, .03*h, .72*w, .965*h), fill=AM, width=int(.02*h))
    placa('datos', datos)
    for k, t in (('frente1', 'RENFE'), ('frente2', None)):              # letras de laton en la traviesa delantera
        def fr(D, H, w, h, t=t):
            D.rectangle((0, 0, w, h), fill=T_(R_))
            if t: letras(D, H, (.5*w, .5*h), t, .66*h, .88*w, (196, 164, 96))
            else: letras(D, H, (.22*w, .5*h), '242', .66*h, .36*w, (196, 164, 96)); letras(D, H, (.465*w, .36*h), 'F', .36*h, .06*w, (196, 164, 96)); letras(D, H, (.745*w, .5*h), '2009', .66*h, .43*w, (196, 164, 96)); D.line((.435*w, .70*h, .495*w, .70*h), fill=(196, 164, 96), width=int(.06*h))
        placa(k, fr, 1.)
    placa('faro', lambda D, H, w, h: (D.rectangle((0, 0, w, h), fill=(38, 40, 42)), letras(D, H, (w/2, h/2), '2009', .60*h, .8*w, (170, 168, 158))), .6)
    def cat(D, H, w, h):                                                # aviso de la catenaria, a los dos lados de la trasera
        x = .5*w; D.polygon([(x+.05*w, .03*h), (x-.05*w, .34*h), (x-.005*w, .32*h), (x-.05*w, .58*h), (x+.055*w, .25*h), (x+.012*w, .27*h)], fill=AM); f = ImageFont.truetype(NEG, int(.115*h)); [D.text((x, y*h), t, font=f, fill=AM, anchor='mm') for t, y in (('¡ATENCIÓN', .72), ('A LA CATENARIA!', .88))]
    placa('cat', cat)
    # ---- guardar
    hb = cv2.GaussianBlur(hgt, (0, 0), .8); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.6, b*1.6, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(SAL+'/T_242F_Color.png', np.uint8(np.clip(col+rng.normal(0, .8, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_242F_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1])
    cv2.imwrite(SAL+'/T_242F_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (2048, 2048), interpolation=cv2.INTER_AREA)*255))
if __name__ == '__main__': main()
