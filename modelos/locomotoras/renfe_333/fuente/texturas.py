"""Atlas 4096 de la Renfe 333-074 (color, normales y rugosidad/metal), con la decoracion verde y amarilla de origen."""
import os, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
N = 4096; K = 320                                   # px por metro en costados y testero
LM = 9.9; Z0, Z1 = .76, 4.14; HS = int((Z1-Z0)*K)   # el costado son dos tiras de 9,9 m (extremo 1 y extremo 2); los dos costados comparten tira, uno en espejo
FY = 2*(HS+8); FW = int(2.9*K); FH = HS             # testero, debajo de las tiras
KR = 158; RL, RA = 19.5, 3.0; RX, RY = FW+16, FY    # techo: largo y desarrollo del arco
X2 = int(LM*K)+12                                   # columna libre a la derecha de los costados
REJ, MAL, EST = (X2, 8, 520, 400), (X2, 420, 520, 210), (X2, 640, 230, 230)     # rejilla grande, malla de la pequena, chapa estriada
VEN, BAT = (X2+240, 640, 280, 280), (X2, 930, 640, 150)                         # ventilador, cofre de baterias
CEN, NLA, PLA = (X2+530, 8, 230, 300), (X2+530, 320, 330, 76), (X2+530, 410, 190, 130)     # panel central, marcas del bastidor, placa roja
UNO, DOS, RAY = (X2+530, 560, 60, 90), (X2+600, 560, 60, 90), (X2+530, 660, 300, 200)      # numeros de cabina y chapa a franjas del quitapiedras
PX, PY, PC = X2, 1100, 60                           # paleta, 8 por fila
ZG, A1, A0, B1, B0, ZR = 2.822, 2.822, 2.505, 1.92, 1.748, 1.60    # gris/amarillo, franja alta, franja baja, borde del rojo
CX0, CX1, CZ0, CZ1 = -.44, .45, 1.935, 2.49         # panel central verde, entre las dos franjas
VE, AM, RO, GR = '#1d4a39', '#dfa21a', '#ad2316', '#55625f'
PAL = {  # nombre: (hex, rugosidad, metal)
 'verde':(VE,.42,0),'amarillo':(AM,.42,0),'rojo':(RO,.45,0),'gris':(GR,.48,0),'techo':('#434d4c',.62,0),'bastidor':('#2b2a27',.75,.1),'negro':('#141516',.7,0),
 'acero':('#85888a',.38,.9),'pulido':('#c3c5c6',.2,1),'rueda':('#38322e',.72,.25),'muelle':('#3a352e',.6,.3),'goma':('#101112',.85,0),'alu':('#a9adaf',.4,.8),'interior':('#7d8478',.8,0),'mesa':('#30363a',.7,0),
 'asiento':('#232a35',.85,0),'optica':('#d5dadc',.12,.9),'reja':('#0d0e0f',.8,0),'cable':('#141312',.6,0),'polvo':('#6d6048',.88,.1),'hierro':('#4d4741',.6,.5),'bogie':('#5a5040',.85,.15),
 'deposito':('#26241f',.8,.1),'tubo':('#6d6656',.6,.3),'luzroja':('#c01c12',.25,0),'azul':('#2553a0',.5,0),'marfil':('#d9d2b4',.4,0),'espejo':('#aeb9bf',.05,1),'cobre':('#8a5a35',.5,.5),'retro':('#3a4a46',.5,0)}
names = list(PAL)
def sw(n): i = names.index(n); return ((PX+(i % 8)*PC+PC/2)/N, 1-(PY+(i//8)*PC+PC/2)/N)
def uv_lado(y, z, mitad): return (np.clip((LM-abs(y) if mitad == 0 else abs(y))*K, 1, LM*K-1)/N, 1-(mitad*(HS+8)+np.clip((Z1-z)*K, 1, HS-1))/N)
def uv_frente(x, z): return (np.clip((x+1.45)*K, 1, FW-1)/N, 1-(FY+np.clip((Z1-z)*K, 1, FH-1))/N)
def uv_techo(t, y): return ((RX+(y+RL/2)*KR)/N, 1-(RY+(np.clip(t, -1.49, 1.49)+RA/2)*KR)/N)      # t: desarrollo desde el centro
def uv_rect(R, a, b): return ((R[0]+3+a*(R[2]-6))/N, 1-(R[1]+3+(1-b)*(R[3]-6))/N)

# ---- letras de RENFE con el trazo triple de los setenta: poligonales en una caja de 1 x 1
_a = lambda cx, cy, r, a, b, n=8, ry=None: [(cx+r*math.cos(math.radians(a+(b-a)*k/n)), cy+(ry or r)*math.sin(math.radians(a+(b-a)*k/n))) for k in range(n+1)]
LETRAS = {'R': [[(0, 0), (0, 1), (.55, 1)]+_a(.55, .72, .28, 90, -90)+[(.35, .44)], [(.45, .44), (.62, .40), (.80, 0)]],
          'E': [[(.85, 1), (.35, 1)]+_a(.35, .65, .35, 90, 180)+[(0, .35)]+_a(.35, .35, .35, 180, 270)+[(.85, 0)], [(0, .5), (.8, .5)]],
          'N': [[(0, 0), (0, .62)]+_a(.42, .60, .42, 180, 0, 12, .40)+[(.84, 0)]],
          'F': [[(.85, 1), (.35, 1)]+_a(.35, .65, .35, 90, 180)+[(0, 0)], [(0, .5), (.75, .5)]]}
def renfe(im, x, base, alto, ancho, tinta, fondo):
    """escribe RENFE en una imagen numpy (px, linea de base abajo)"""
    g = alto*.27; w = (ancho-4*g*.35)/5; S = 16
    for grueso, c in ((1., tinta), (.62, fondo), (.24, tinta)):
        for i, ch in enumerate('RENFE'):
            for t in LETRAS[ch]:
                q = np.array([((x+i*(w+g*.35)+g/2+a*(w-g)/.85), base-g/2-b*(alto-g)) for a, b in t]); cv2.polylines(im, [np.int32(q*S)], False, c, max(1, int(round(g*grueso))), cv2.LINE_AA, 4)
def emblema(im, cx, cy, r, tinta, fondo):
    """aro con las dos flechas; formas medidas sobre la foto de la 333-031"""
    S = 16; I = lambda q: np.int32(np.array(q)*S); cv2.circle(im, (int(cx*S), int(cy*S)), int(r*S), tinta, -1, cv2.LINE_AA, 4); q = r*.90
    arc = lambda a, b: [(math.cos(math.radians(a+(b-a)*k/14)), math.sin(math.radians(a+(b-a)*k/14))) for k in range(15)]
    for F in ([(-.17, .40), *arc(156, 124)], [*arc(103, 4), (.95, -.03), (-.95, -.03), (-.95, .06), (.62, .06)]):
        for s in (1, -1): cv2.fillPoly(im, [I([(cx+s*a*q, cy-s*b*q) for a, b in F])], fondo, cv2.LINE_AA, 4)

def main():
    rng = np.random.default_rng(4); rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32); T3 = lambda h: tuple(int(v) for v in rgb(h))
    def ruido(h, w, sx, sy, seed):
        q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]; F_ = lambda px, b='liberation/LiberationSans-Bold': ImageFont.truetype(f'/usr/share/fonts/truetype/{b}.ttf', int(px)); SLAB = 'dejavu/DejaVuSerif-Bold'
    aa = lambda d: np.clip(d*K+.5, 0, 1)
    SU = rgb('#4c4334'); NG = (20, 21, 20)
    col = np.zeros((N, N, 3), np.float32)+rgb(GR); rough = np.full((N, N), .5, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32)
    # ---- costados: Y = distancia al centro de la locomotora
    W_ = int(LM*K)
    for r in (0, 1):
        o = r*(HS+8); y = (np.arange(W_)+.5)/K; y = LM-y if r == 0 else y; z = Z1-(np.arange(HS)+.5)/K; Y, Z = np.meshgrid(y.astype(np.float32), z.astype(np.float32))
        c = np.broadcast_to(rgb(GR), Y.shape+(3,)); c = mix(c, rgb(AM), aa(ZG-Z)); c = mix(c, rgb(VE), aa(A0-Z)); c = mix(c, rgb(AM), aa(np.minimum(B1-Z, Z-B0))); c = mix(c, rgb(RO), aa(np.minimum(ZR-Z, Y-9.33)))
        st = ruido(HS, W_, 3, 90, 10+r); m = ruido(HS, W_, 60, 45, 20+r); d = np.clip(.05+.025*m+.03*st+.20*np.clip((1.75-Z)/.8, 0, 1)**1.4*(1+.3*st+.2*m)+.10*np.clip((Z-2.82)/.9, 0, 1)*(1+.5*st), 0, .5); c = mix(c, SU, d); H = np.zeros(Y.shape, np.float32)
        X = lambda q: (LM-q if r == 0 else q)*K; Q = lambda q: (Z1-q)*K
        def linea(ps, w=2, v=-1.): cv2.polylines(H, [np.int32([[X(a)*8, Q(b)*8] for a, b in ps])], False, v, w, cv2.LINE_AA, 3)
        # puerta, junta de la cabina, panel central, soldadura del bastidor
        t = [(6.90, 1.90), (6.90, 3.44), (6.96, 3.48), (7.46, 3.48), (7.52, 3.44), (7.52, 1.90), (7.46, 1.83), (6.96, 1.83), (6.90, 1.90)]; linea(t, 3, -1.6); linea([(8.10, 1.25), (8.10, 2.82)], 2, -.7); linea([(8.10, 2.82), (8.06, 3.72)], 5, -1.4)
        linea([(8.13, 1.60), (9.33, 1.60)], 2, -.6); linea([(9.33, .78), (9.33, 1.60)], 2, -.6); e = .44 if r == 0 else .45; linea([(0, 1.745), (e, 1.745), (e, 2.80), (0, 2.80)], 3, -1.5); linea([(0, 1.45), (6.8, 1.45)], 1, -.25)
        for q in (2.2, 4.33, 5.55): linea([(q, 1.25), (q, 1.62)], 1, -.3)
        sl = (slice(o, o+HS), slice(0, W_)); col[sl] = c*(1-.55*np.clip(-H, 0, 1))[..., None]; rough[sl] = .42+.05*m+.4*d; hgt[sl] = H
    # ---- testero: franjas en V
    x = (np.arange(FW)+.5)/K-1.45; z = Z1-(np.arange(FH)+.5)/K; X_, Zf = np.meshgrid(x.astype(np.float32), z.astype(np.float32)); SS = 4
    q = lambda a, b: (np.array([(a+1.45)*K, (Z1-b)*K])*SS); im = np.zeros((FH*SS, FW*SS, 3), np.uint8); im[:] = T3(VE); im[:int((Z1-ZG)*K*SS)] = T3(GR)
    def curva(a, b, c, n=12): return [tuple((1-t)**2*np.array(a)+2*t*(1-t)*np.array(b)+t*t*np.array(c)) for t in np.linspace(0, 1, n)]    # quiebro redondeado
    def poli(ps, c): cv2.fillPoly(im, [np.int32([q(*p)*16 for p in ps])], T3(c), cv2.LINE_AA, 4)
    def hacia(p, t, f): return (p[0]+(t[0]-p[0])*f, p[1]+(t[1]-p[1])*f)
    PA, PB_ = (0, 1.635), (0, 1.295)
    for s in (1, -1):
        k = lambda L: [(s*a, b) for a, b in L]
        poli(k([(1.45, .7), (1.45, ZR), (1.02, ZR), PB_, (0, .7)]), RO)
        v = (.97, A1); w = (1.13, A0); poli(k([(1.45, A1)]+curva((1.09, A1), v, hacia(v, PA, .12))+[PA]+curva(hacia(w, PA, .12), w, (1.26, A0))+[(1.45, A0)]), AM)
        v = (.935, B1); w = (.945, B0); poli(k([(1.45, B1)]+curva((1.05, B1), v, hacia(v, PB_, .12))+[PB_]+curva(hacia(w, PB_, .10), w, (1.05, B0))+[(1.45, B0)]), AM)
    im = cv2.resize(im, (FW, FH), interpolation=cv2.INTER_AREA); q1 = lambda a, b: ((a+1.45)*K, (Z1-b)*K)
    pi_ = Image.fromarray(im); dr = ImageDraw.Draw(pi_)
    def numero(dr, x0, x1, base, alto, tinta, im_, K_=1.):
        """333-074-3 en letra con remates, con la raya bajo la serie y el numero"""
        f = F_(alto*1.37*3, SLAB); s = '333·074·3'; w = f.getlength(s); t = Image.new('L', (int(w)+6, int(alto*3*1.5)), 0); ImageDraw.Draw(t).text((3, alto*3*1.25), s, font=f, fill=255, anchor='ls'); t = t.resize((max(1, int(x1-x0)), int(alto*1.5)), Image.LANCZOS)
        im_.paste(Image.new('RGB', t.size, tinta), (int(x0), int(base-alto*1.25)), t); ImageDraw.Draw(im_).line([(x0, base+alto*.27), (x0+(x1-x0)*f.getlength('333·074')/w, base+alto*.27)], fill=tinta, width=max(2, int(alto*.09)))
    a, b = q1(-.375, 2.395); numero(dr, a, q1(.405, 0)[0], b, .105*K, T3(AM), pi_); im = np.array(pi_)
    emblema(im, *q1(0, 2.21), .135*K, T3(AM), T3(VE)); a, b = q1(-.25, 1.912); renfe(im, a, b, .128*K, .50*K, T3(AM), T3(VE))
    st = ruido(FH, FW, 3, 60, 41); m = ruido(FH, FW, 45, 45, 42); d = np.clip(.05+.025*m+.03*st+.12*np.clip((1.7-Zf)/.8, 0, 1)*(1+.4*m)+.08*np.clip((Zf-2.82)/.9, 0, 1), 0, .4); H = np.zeros((FH, FW), np.float32); I = lambda a, b: tuple(int(v) for v in q1(a, b))
    cv2.line(H, I(-1.45, 1.625), I(1.45, 1.625), -1.2, 3)
    sl = (slice(FY, FY+FH), slice(0, FW)); col[sl] = mix(im.astype(np.float32), SU, d)*(1-.35*np.clip(-H, 0, 1))[..., None]; rough[sl] = .42+.04*m+.4*d; hgt[sl] = H
    # ---- techo desarrollado; t = 0 en el centro
    h, w = int(RA*KR), int(RL*KR); y = (np.arange(w)+.5)/KR-RL/2; t = (np.arange(h)+.5)/KR-RA/2; Y, T = np.meshgrid(y, t); m = ruido(h, w, 40, 30, 51); f = ruido(h, w, 5, 5, 52); st = ruido(h, w, 3, 40, 53)
    c = mix(np.broadcast_to(rgb(PAL['techo'][0]), Y.shape+(3,)), rgb('#2d2a25'), np.clip(.16+.07*m+.03*f+.45*np.exp(-((Y+1.2)/2.6)**2)*np.clip(1.2-np.abs(T), 0, 1), 0, .7)); c = mix(c, rgb(GR), np.clip((np.abs(T)-1.18)*8, 0, 1)*.8); H = np.zeros((h, w), np.float32); q = lambda y, t: (int((y+RL/2)*KR), int((t+RA/2)*KR))
    for yy in (-8.08, -7.2, -3.0, .2, 2.55, 8.08): cv2.line(H, q(yy, -1.5), q(yy, 1.5), -1.2, 2)
    for s in (1, -1): cv2.line(H, q(-8.08, s*.98), q(8.08, s*.98), -.8, 2)
    sl = (slice(RY, RY+h), slice(RX, RX+w)); col[sl] = c*(1-.45*np.clip(-H, 0, 1))[..., None]; rough[sl] = .64+.05*m; hgt[sl] = H+.05*f
    # ---- paleta
    for i, n in enumerate(names):
        hx, r_, m_ = PAL[n]; q = (slice(PY+(i//8)*PC, PY+(i//8+1)*PC), slice(PX+(i % 8)*PC, PX+(i % 8+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_
    # ---- rejilla grande: persiana de lamas finas, con polvo y montantes por detras
    zona = lambda R: ((slice(R[1], R[1]+R[3]), slice(R[0], R[0]+R[2])), *np.meshgrid(np.arange(R[2]), np.arange(R[3])))
    q, A, D = zona(REJ); la = D % 10; mt = (np.abs((A+20) % 104-52) < 4); sb = .45+.55*np.clip(D/REJ[3], 0, 1)**1.5; c = np.where((la < 4)[..., None], rgb('#5c5344')*sb[..., None], rgb('#15130f')); c = np.where(mt[..., None], rgb('#6e6654')*sb[..., None], c); col[q] = c; rough[q] = .8; hgt[q] = np.where(la < 4, 1.8, 0)
    q, A, D = zona(MAL); per = (A % 21 < 4) | (D % 21 < 4); col[q] = np.where(per[..., None], rgb('#6b7470'), rgb('#101214')); rough[q] = .7; hgt[q] = per*1.8
    q, A, D = zona(EST); d = ((A % 16) < 4) | ((D % 16) < 4); col[q] = np.where(d[..., None], rgb('#3f4142'), rgb('#141516')); rough[q] = .75; hgt[q] = d*2.
    q, A, D = zona(VEN); a, b = A-139.5, D-139.5; R_ = np.hypot(a, b); an = np.arctan2(b, a); asp = ((an/(2*np.pi)*8+R_/300) % 1); c = rgb('#3d4142')*(.30+.75*asp[..., None])*(R_ > 30)[..., None]+rgb('#2e3235')*(R_ <= 30)[..., None]; ar = (np.abs(R_ % 12-6) < 1.2) | (np.abs(a) < 2) | (np.abs(b) < 2)
    col[q] = np.where(ar[..., None], rgb('#4a4d4c'), c*.7); rough[q] = .7; hgt[q] = ar*2.
    q, A, D = zona(BAT); c = np.zeros(A.shape+(3,), np.float32)+rgb('#59513f'); m = ruido(BAT[3], BAT[2], 14, 40, 77); c = mix(c, rgb('#2c2923'), np.clip(.35+.18*m-.35*D/BAT[3], 0, .8)); ag = np.zeros(A.shape, bool); ju = np.abs(A-320) < 1.5
    for x_ in (45, 105, 205, 250, 390, 440, 560): ag |= (np.abs(A-x_) < 4) & (np.abs(D-24) < 8)
    ju |= np.abs(D-52) < 1.2; c[ag] = rgb('#0e0d0c'); c[ju] = c[ju]*.5; col[q] = c; rough[q] = .85; hgt[q] = ju*-1.5-ag*2.
    # ---- rotulos sueltos
    fx, fy, fw, fh = CEN; im = np.zeros((fh, fw, 3), np.uint8); im[:] = T3(VE); e = fh/(CZ1-CZ0); ex = fw/(CX1-CX0)
    emblema(im, fw*.21, fh*.27, fw*.155, T3(AM), T3(VE)); renfe(im, fw*.41, fh*.34, fh*.145, fw*.53, T3(AM), T3(VE)); p_ = Image.fromarray(im); numero(None, fw*.08, fw*.92, fh*.84, fh*.125, T3(AM), p_); a = np.asarray(p_, np.float32); m = ruido(fh, fw, 40, 40, 91); col[fy:fy+fh, fx:fx+fw] = mix(a, SU, np.clip(.07+.03*m, 0, .3)); rough[fy:fy+fh, fx:fx+fw] = .44
    def rotulo(R, dibuja, fondo):
        im = Image.new('RGB', R[2:], T3(fondo)); dibuja(ImageDraw.Draw(im)); a = mix(np.asarray(im, np.float32), SU, np.full((R[3], R[2]), .09)); col[R[1]:R[1]+R[3], R[0]:R[0]+R[2]] = a; rough[R[1]:R[1]+R[3], R[0]:R[0]+R[2]] = .46
    def marcas(dr):
        f = F_(15); A_ = T3(AM); dr.rectangle((6, 10, 74, 66), outline=A_, width=2); dr.rectangle((110, 10, 190, 66), outline=A_, width=2)
        for i, (a, b) in enumerate((('CO-CO', '146 km/h'), ('120 t', 'MD'), ('20,7 m', 'S-A'))): dr.text((40, 21+17*i), a, font=f, fill=A_, anchor='mm'); dr.text((150, 21+17*i), b, font=f, fill=A_, anchor='mm')
        dr.polygon([(240, 10), (256, 38), (240, 66), (224, 38)], outline=A_, width=2); dr.text((240, 38), '74', font=F_(13), fill=A_, anchor='mm')
    rotulo(NLA, marcas, VE)
    def placa(dr):
        c = (226, 220, 205); dr.rectangle((3, 3, 186, 126), outline=c, width=5); dr.rectangle((20, 22, 58, 92), fill=c); f = F_(17)
        for i, t in enumerate(('MACOSA', 'GENERAL', 'MOTORS')): dr.text((70, 24+24*i), t, font=f, fill=c)
        dr.text((95, 110), 'VALENCIA', font=F_(14), fill=c, anchor='mm')
    rotulo(PLA, placa, '#8e1d17')
    for R, t in ((UNO, '1'), (DOS, '2')): rotulo(R, lambda dr: dr.text((30, 46), t, font=F_(88), fill=T3(AM), anchor='mm'), VE)
    q, A, D = zona(RAY); s = (A//37) % 2 == 0; m = ruido(RAY[3], RAY[2], 8, 40, 95); c = np.where(s[..., None], rgb('#b98a22'), rgb('#1b1a17')); col[q] = mix(c, rgb('#3a3225'), np.clip(.30+.16*m+.25*D/RAY[3], 0, .8)); rough[q] = .75
    # ---- guardar
    hb = cv2.GaussianBlur(hgt, (0, 0), .8); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.6, b*1.6, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(SAL+'/T_Renfe333_Color.png', np.uint8(np.clip(col+rng.normal(0, .7, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_Renfe333_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1])
    cv2.imwrite(SAL+'/T_Renfe333_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (2048, 2048), interpolation=cv2.INTER_AREA)*255))
if __name__ == '__main__': main()
