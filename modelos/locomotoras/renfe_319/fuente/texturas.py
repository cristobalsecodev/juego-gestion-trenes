"""Atlas 4096 de la Renfe 1920 (319-020-4): color, normales y rugosidad/metal. Los dos costados son distintos: cuatro tiras. Los dos frentes comparten la suya."""
import os, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
N = 4096; K = 321; KF = 370                          # px por metro en costados y en frente
YE, SP, Z0, Z1 = 9.14, .30, 1.14, 3.76; LW, HS = int((YE+SP)*K), int((Z1-Z0)*K); PASO = HS+8          # cada costado se parte en y = SP
FX = LW+14; FZ0, FZ1 = .45, 3.90; FW, FH = int(2.80*KF), int((FZ1-FZ0)*KF)
KT = 150; YB_ = 4*PASO+2; TZ = {'techo': (0, YB_, 1900, 340), 'bajo': (0, YB_+348, 1900, 200)}
PC = 60; PX, PY = 1914, YB_
Q0 = FH+12; LUZ = (FX, Q0, 500, 250); LAM = (FX+510, Q0, 500, 250); MAL = (FX, Q0+260, 500, 250); PAN = (FX+510, Q0+260, 500, 250); ROJA = (FX, Q0+520, 500, 290); ESC = (FX+510, Q0+520, 500, 290); QUI = (FX, Q0+820, 1010, 250); REJ = (FX, Q0+1080, 500, 500); AMA = (FX+510, Q0+1080, 500, 200)
PAL = {  # nombre: (hex, rugosidad, metal)
 'verde':('#2c5f47',.40,0),'oscuro':('#1c3d31',.45,0),'amarillo':('#dd9a2b',.42,0),'rojo':('#a3302a',.45,0),'negro':('#17181a',.6,0),'bastidor':('#59544b',.75,.1),'cofre':('#686358',.68,.1),'acero':('#8b8e90',.35,.9),'pulido':('#c3c5c6',.2,1),'alu':('#cfd1cc',.36,.30),'blanco':('#e2e2da',.45,0),
 'rueda':('#332c28',.72,.25),'muelle':('#45433e',.55,.3),'goma':('#111212',.85,0),'hierro':('#4d4741',.6,.5),'hollin':('#1a1917',.9,.1),'plato':('#3b3a3c',.5,.3),'grasa':('#232020',.5,.2),'manga':('#b9b3a0',.8,0),'polvo':('#4a4239',.85,.1),'interior':('#8f9a88',.7,0),
 'mesa':('#3b4245',.6,0),'asiento':('#3a2a24',.85,0),'optica':('#d5dadc',.10,.9),'optroja':('#a81612',.2,.1),'cromo':('#d6d8d8',.14,1),'hueco':('#1b1e1e',.85,0),'cobre':('#8a5a38',.45,.8),'toma':('#4a4538',.75,.1)}
names = list(PAL)
def sw(n): i = names.index(n); return ((PX+(i % 14)*PC+PC/2)/N, 1-(PY+(i//14)*PC+PC/2)/N)
def tira(s, y): return (0 if s > 0 else 2)+(y > SP)
def u_de(s, y, t): return y+YE if t == 0 else y-SP if t == 1 else SP-y if t == 2 else YE-y          # metros desde el borde izquierdo de la tira
def uv_lado(s, y, z, a=False): t = (0 if s > 0 else 2)+(0 if a else 1); return (np.clip(u_de(s, y, t)*K, 1, LW-1)/N, 1-(t*PASO+np.clip((Z1-z)*K, 1, HS-1))/N)          # a: mitad de -Y
def uv_frente(x, z): return ((FX+np.clip((x+1.40)*KF, 1, FW-1))/N, 1-np.clip((FZ1-z)*KF, 1, FH-1)/N)
def uv_rect(R, a, b): return ((R[0]+3+a*(R[2]-6))/N, 1-(R[1]+3+(1-b)*(R[3]-6))/N)
def uv_zona(n, u, v):
    x, y, w, h = TZ[n]; esp = lambda t, L: min(abs(t) % (2*L), 2*L-abs(t) % (2*L)); return ((x+3+esp(u, (w-6)/KT)*KT)/N, 1-(y+3+esp(v, (h-6)/KT)*KT)/N)
# ---- cotas de las franjas y de lo que se repite en los costados; y es la real, la misma en los dos lados
B = (2.728, 2.412, 1.883, 1.720)                      # alta (arriba, abajo) y baja
RENV = ((2.352, .052), (2.088, .052))                 # nervios embutidos: z del centro y alto
NERV = {1: [(-9.02, -8.17), (-7.40, -6.43), (-6.00, -4.71), (-4.43, -3.17), (-2.88, -1.60), (-1.18, 1.66), (2.97, 4.27), (8.17, 9.02)],
       -1: [(-9.02, -8.17), (-7.40, -6.43), (-6.00, -4.75), (-4.48, -3.19), (-2.95, -1.63), (-1.25, 1.66), (2.91, 4.24), (4.64, 5.93), (6.20, 7.40), (8.17, 9.02)]}
OJOS = {1: (-3.725, -.16, 3.105), -1: (-3.725, -.16, 3.085, 6.06)}; ZO, RO = 3.053, .285
LUM = {1: ((-5.895, -4.60, 2), (-2.85, -1.545, 2)), -1: ((-5.895, -4.60, 2), (-2.85, -1.545, 2), (3.61, 4.25, 1))}; LZ = (2.964, 3.655)
TOMA = (-4.465, -2.965, 3.415, 3.855); REJI = (4.69, 7.40, 1.90, 3.27); JUNTAS = (-6.19, -1.46, 4.435); PUERTAS = ((-8.02, -7.50), (2.05, 2.60), (7.50, 8.02))
FRANJA_A = ([(1.41, 2.728), (1.0, 2.728), (.91, 2.716), (.83, 2.690), (.755, 2.645), (.685, 2.565), (.62, 2.465), (.55, 2.35), (.25, 1.85), (0, 1.425)], [(1.41, 2.412), (1.07, 2.412), (1.005, 2.398), (.95, 2.36), (.81, 2.222), (.56, 1.97), (.28, 1.70), (0, 1.425)])
FRANJA_B = ([(1.41, 1.883), (.77, 1.883), (.71, 1.870), (.66, 1.838), (.47, 1.650), (.29, 1.463), (.10, 1.265)], [(1.41, 1.720), (.735, 1.720), (.69, 1.708), (.65, 1.680), (.47, 1.522), (.23, 1.325), (.16, 1.265)])
def zq(x): return float(np.interp(min(abs(x), 1.325), (0, .10, .27, .58, 1.0, 1.42), (1.232, 1.250, 1.300, 1.405, 1.562, 1.712)))          # donde el verde del frente se mete contra el faldon rojo

def main():
    rng = np.random.default_rng(19); rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)
    def ruido(h, w, sx, sy, seed):
        q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]; C = {k: rgb(v[0]) for k, v in PAL.items()}; VE, AM, RJ, SU = C['verde'], C['amarillo'], C['rojo'], rgb('#564a3a'); T_ = lambda c: tuple(int(v) for v in c); LB = '/usr/share/fonts/truetype/liberation/Liberation'
    col = np.zeros((N, N, 3), np.float32)+VE; rough = np.full((N, N), .45, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32); aa = lambda d: np.clip(d*K+.5, 0, 1)
    def fuente(px, b='Sans-Bold'): return ImageFont.truetype(f'{LB}{b}.ttf', max(6, int(px)))
    def texto(im, x, base, t, alto, fill, an=1., b='Sans-Bold', centro=False):
        """alto en px de las mayusculas"""
        f = fuente(alto*1.38, b); w = int(f.getlength(t))+10; m = Image.new('L', (w, int(alto*2.4)), 0); ImageDraw.Draw(m).text((4, alto*1.7), t, font=f, fill=255, anchor='ls'); m = m.resize((max(1, int(w*an)), m.height), Image.LANCZOS)
        x = x-m.width/2 if centro else x; im.paste(Image.new('RGB', m.size, T_(fill)) if im.mode == 'RGB' else fill, (int(x), int(base-alto*1.7), int(x)+m.width, int(base-alto*1.7)+m.height), m); return m.width
    def pega(R, c, r, h=None, m=0.):
        q = (slice(R[1], R[1]+R[3]), slice(R[0], R[0]+R[2])); col[q] = np.asarray(c, np.float32); rough[q] = r; metal[q] = m; hgt[q] = 0 if h is None else h
    # ---- costados
    for t in range(4):
        s = 1 if t < 2 else -1; u = (np.arange(LW)+.5)/K; y = (u-YE, u+SP, SP-u, YE-u)[t]; z = Z1-(np.arange(PASO)+.5)/K; Y, Z = np.meshgrid(y.astype(np.float32), z.astype(np.float32)); H = np.zeros(Y.shape, np.float32)
        X = lambda q: u_de(s, q, t)*K; Q = lambda q: (Z1-q)*K; A = np.abs(Y)
        def linea(a, b, w=2, v=-1.): cv2.line(H, (int(X(a[0])*8), int(Q(a[1])*8)), (int(X(b[0])*8), int(Q(b[1])*8)), v, w, cv2.LINE_AA, 3)
        c = mix(np.broadcast_to(VE, Y.shape+(3,)), AM, np.maximum(np.minimum(aa(B[0]-Z), aa(Z-B[1])), np.minimum(aa(B[2]-Z), aa(Z-B[3]))))
        c = mix(c, RJ, aa(A-9.018)*aa(zq(1.4)-Z))                                       # la esquina de abajo es del faldon rojo
        st = ruido(PASO, LW, 3, 110, 10+t); n = ruido(PASO, LW, 90, 60, 20+t); f = ruido(PASO, LW, 4, 4, 30+t); ch = ruido(PASO, LW, 9, 170, 40+t)
        for j in JUNTAS: linea((j, 3.76), (j, 1.82), 2, -1.4)
        linea((-6.19, 1.822), (4.435, 1.822), 2, -1.2); linea((-9.1, 1.712), (9.1, 1.712), 2, -.7)
        for j in (-4.55, -2.91, 3.0, 5.9) if s < 0 else (-4.55, -2.91, 3.0): linea((j, 1.70), (j, 1.25), 1, -.35)
        for a, b in PUERTAS:                                                          # contorno redondeado, manilla y bisagras
            P = [(a, 1.76), (a, 3.52)]+[(a+.09-.09*math.cos(v), 3.52+.09*math.sin(v)) for v in np.linspace(.2, 1.57, 6)]+[(b-.09+.09*math.sin(v), 3.52+.09*math.cos(v)) for v in np.linspace(0, 1.4, 6)]+[(b, 1.76)]
            cv2.polylines(H, [np.int32([(X(p)*8, Q(q)*8) for p, q in P])], True, -2.0, 3, cv2.LINE_AA, 3); linea(((a+b)/2, 1.76), ((a+b)/2, 2.70), 1, -.45) if abs(a) < 5 else None
        for zc, h in RENV:                                                            # nervios: luz arriba y sombra abajo
            for a, b in NERV[s]: m = np.minimum(np.clip((h/2-np.abs(Z-zc))/.012, 0, 1), np.clip((np.minimum(Y-a, b-Y))/.02, 0, 1)); H += 2.6*m
        for a in np.arange(-8.95, 9.0, .15): cv2.circle(H, (int(X(a)), int(Q(1.695))), 2, .8, -1, cv2.LINE_AA)
        for j in JUNTAS: [cv2.circle(H, (int(X(j+e*.05)), int(Q(z_))), 1, .7, -1, cv2.LINE_AA) for e in (1, -1) for z_ in np.arange(1.9, 3.7, .17)]
        c *= (1-.42*np.clip(-H, 0, 1))[..., None]
        L = [(p+e*.26, 2.78) for p in OJOS[s] for e in (1, -1)]+[(p, 2.94) for a, b, k in LUM[s] for p in np.linspace(a+.1, b-.1, 5)]+[(p, 1.72) for p in (-8.07, -7.42, 2.0, 2.66, 7.42, 8.07)]+[(p, 1.80) for p in np.linspace(4.8, 7.3, 6) if s > 0]
        ll = sum(np.exp(-((Y-p)/.05)**2)*np.clip((q-Z)/.05, 0, 1)*np.exp(-np.clip(q-Z, 0, 9)/.45) for p, q in L); bajo = np.clip((1.50-Z)/.40, 0, 1)**1.3; alto = np.exp(-np.clip(3.74-Z, 0, 9)/.06)
        su = np.clip(.050+.024*n+.018*st+.26*bajo*(1+.35*st+.25*n)+.16*alto*(1+.4*ch)+.10*ll*(1+.4*st)+.045*np.clip(ch, 0, 3)*np.clip((Z-1.7)/1.6, 0, 1), 0, .6); c = mix(c, SU, su); c *= (1+.012*f)[..., None]; ro = .38+.018*n+.28*su
        im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); d = ImageDraw.Draw(im); BL, AT = (214, 212, 198), (214, 160, 62)
        rec = lambda a, b, z0, z1, **k: d.rectangle((min(X(a), X(b)), Q(z1), max(X(a), X(b)), Q(z0)), **k); iz = lambda a, b: min(X(a), X(b))
        texto(im, X(.255), Q(2.165), 'RENFE', .115*K, BL, .82, centro=True); texto(im, X(.255), Q(1.905), '319·020·4', .092*K, AT, .86, 'Serif-Bold', True); rec(-.09, .60, 1.886, 1.893, fill=AT)          # rotulo del costado
        rec(.02, .49, 1.345, 1.615, fill=(150, 44, 38), outline=(196, 120, 100)); [texto(im, X(.255), Q(1.56-.055*i), w_, .030*K, (226, 206, 190), .85, centro=True) for i, w_ in enumerate(('SERIE 319', 'PESO 105 t', 'LONG. 19,55 m', 'FRENO 81 t'))]          # tablilla roja de datos
        e = 1 if s > 0 else -1; [rec(e*a, e*b, 1.375, 1.565, outline=AT) for a, b in ((4.95, 5.22), (5.25, 5.50))]; [texto(im, X(e*p), Q(1.515-.055*i), w_, .026*K, AT, .8, centro=True) for p, W_ in ((5.085, ('REV. VAL', '12-81', 'R.G.')), (5.375, ('T.T.', 'C-C', '120'))) for i, w_ in enumerate(W_)]
        p, q = X(e*5.90), Q(1.47); d.polygon([(p-.055*K, q), (p, q-.11*K), (p+.055*K, q), (p, q+.11*K)], fill=AT); texto(im, p, q+.018*K, '120', .034*K, (40, 60, 46), .8, centro=True)
        for a in (-2.0, 1.0, 1.55, 3.4): rec(a-.035, a+.035, 1.42, 1.47, fill=(196, 196, 182))
        q = (slice(t*PASO, (t+1)*PASO), slice(0, LW)); col[q], rough[q], hgt[q] = np.asarray(im, np.float32), ro, H+.10*n
    # ---- frente
    x = (np.arange(FW)+.5)/KF-1.40; z = FZ1-(np.arange(FH)+.5)/KF; Xf, Zf = np.meshgrid(x.astype(np.float32), z.astype(np.float32)); A = np.abs(Xf); n = ruido(FH, FW, 60, 60, 42); st = ruido(FH, FW, 3, 80, 41); f = ruido(FH, FW, 4, 4, 43); q_ = lambda x, z: (int((x+1.40)*KF*8), int((FZ1-z)*KF*8)); H = np.zeros(Xf.shape, np.float32)
    m = np.zeros((FH, FW), np.uint8)
    for a, b in (FRANJA_A, FRANJA_B): [cv2.fillPoly(m, [np.int32([q_(s*p[0], p[1]) for p in a+b[::-1]])], 255, cv2.LINE_AA, 3) for s in (1, -1)]
    c = mix(np.broadcast_to(VE, Xf.shape+(3,)), AM, m.astype(np.float32)/255); zb = np.interp(np.abs(x), (0, .10, .27, .58, 1.0, 1.325), [zq(v) for v in (0, .10, .27, .58, 1.0, 1.325)]).astype(np.float32); c = mix(c, RJ, np.clip((zb[None]-Zf)*KF+.5, 0, 1))
    so = np.clip(1-(Zf-zb[None])/.10, 0, 1)*(Zf > zb[None])*np.clip((1.45-A)/1.0, 0, 1); c *= (1-.35*so)[..., None]          # vientre del morro, que se mete hacia dentro
    for a, b in (((-.27, 2.00), (-.27, 2.89)), ((.27, 2.00), (.27, 2.89)), ((-.27, 2.89), (.27, 2.89)), ((-.27, 2.00), (.27, 2.00)), ((0, 2.02), (0, 2.88))): cv2.line(H, q_(*a), q_(*b), -.9, 1, cv2.LINE_AA, 3)          # puerta de intercomunicacion condenada
    cv2.ellipse(H, q_(.62, 1.31), (int(.17*KF*8), int(.17*KF*8)), 0, 0, 360, -.8, 1, cv2.LINE_AA, 3); cv2.line(H, q_(0, .5), q_(0, 1.24), -.7, 1, cv2.LINE_AA, 3)
    c *= (1-.42*np.clip(-H, 0, 1))[..., None]; ll = sum(np.exp(-((A-q)/.045)**2)*np.clip((zt-Zf)/.04, 0, 1)*np.exp(-np.clip(zt-Zf, 0, 9)/.35) for q, zt in ((.14, 2.98), (1.22, 2.98), (1.04, 2.17), (.27, 2.0), (.49, 3.86)))
    su = np.clip(.045+.022*n+.018*st+.42*np.clip((1.10-Zf)/.6, 0, 1)*(1+.3*st)+.10*np.clip((1.7-Zf)/.4, 0, 1)*(Zf < zb[None])*(1+.4*st)+.10*ll*(1+.4*st)+.10*np.clip((Zf-3.76)/.1, 0, 1), 0, .7); c = mix(c, SU*.8, su); c *= (1+.012*f)[..., None]; im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); d = ImageDraw.Draw(im); p_ = lambda x, z: ((x+1.40)*KF, (FZ1-z)*KF)
    texto(im, *p_(0, 2.442), '319·020·4', .098*KF, AT, 1.03, 'Serif-Bold', True); d.rectangle((*p_(-.45, 2.416), *p_(.45, 2.408)), fill=AT)
    for s in (1, -1): texto(im, *p_(s*1.035, 1.888), '1920', .200*KF, BL, .72, centro=True)
    texto(im, *p_(0, 1.800), 'RENFE', .155*KF, BL, .70, centro=True); r_ = np.random.default_rng(3); [d.ellipse((x_-t, y_-t, x_+t, y_+t), fill=(74, 98, 78)) for x_, y_, t in zip(r_.uniform(.05*FW, .95*FW, 90), r_.uniform(.10*FH, .6*FH, 90), r_.choice([.5, .7, 1], 90))]          # mosquitos
    q = (slice(0, FH), slice(FX, FX+FW)); col[q], rough[q], hgt[q] = np.asarray(im, np.float32), .37+.02*n+.28*su, H
    # ---- techo y bajos de la caja, que se repiten en espejo
    for i, (k, a, b, g) in enumerate((('techo', VE*.95, '#443f36', .40), ('bajo', VE*.75, '#544a3c', .55))):
        gx, gy, w, h = TZ[k]; n = ruido(h, w, 40, 30, 51+i); f = ruido(h, w, 5, 5, 61+i); st = ruido(h, w, 5, 60, 71+i); q = (slice(gy, gy+h), slice(gx, gx+w)); col[q] = mix(np.broadcast_to(a, (h, w, 3)), rgb(b), np.clip((g if i else .07+.38*np.clip((1.36-np.arange(h)/KT)/.6, 0, 1)[:, None])+.07*n+.02*f+.05*st, 0, .9)); rough[q] = .58+.03*n; hgt[q] = .05*f
    for i, k in enumerate(names): hx, r_, m_ = PAL[k]; q = (slice(PY+(i//14)*PC, PY+(i//14+1)*PC), slice(PX+(i % 14)*PC, PX+(i % 14+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_; hgt[q] = 0
    # ---- placas y rejillas
    w, h = LUZ[2:]; im = Image.new('RGB', (w, h), (226, 224, 210)); texto(im, w/2, h/2+72, '1920', 144, (24, 25, 25), .72, centro=True); pega(LUZ, im, .3)
    def lamas(R, paso, c0, f, rel): gx, gy, gw, gh = R; Y2 = np.mgrid[:gh, :gw][0]; t = (Y2 % paso)/paso; pega(R, c0*(.35+.95*np.where(t < f, t/f, .1))[..., None], .7, rel*np.where(t < f, t, 0))
    lamas(LAM, 31, VE*.8, .72, 6); lamas(REJ, 20, C['toma']*.8, .65, 5)
    gx, gy, gw, gh = MAL; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); b = (X2 % 14 < 4) | (Y2 % 14 < 4); pega(MAL, np.where(b[..., None], C['toma'], C['toma']*.38), .75, b*2.)
    w, h = ROJA[2:]; im = Image.new('RGB', (w, h), (150, 44, 38)); pega(ROJA, im, .5)
    w, h = ESC[2:]; im = Image.new('RGB', (w, h), (70, 74, 74)); d = ImageDraw.Draw(im); d.rectangle((14, 14, w-15, h-15), outline=(196, 198, 194), width=5); [texto(im, w/2, y, t, a, (206, 208, 204), .85, centro=True) for y, t, a in ((74, 'MACOSA', 40), (120, 'VALENCIA', 26), (168, 'LICENCIA GENERAL MOTORS', 20), (236, '1920', 42))]; q = np.asarray(im, np.float32); pega(ESC, q, .4, (q.mean(2) > 130)*3., .6)
    gx, gy, gw, gh = PAN; im = Image.new('RGB', (gw, gh), T_(C['mesa'])); d = ImageDraw.Draw(im); [(d.ellipse((14+96*i, 20, 98+96*i, 104), fill=(222, 220, 206), outline=(30, 32, 32), width=6), d.line((56+96*i, 62, 56+96*i+28*math.cos(i*1.3+3.6), 62+28*math.sin(i*1.3+3.6)), fill=(20, 20, 20), width=4)) for i in range(5)]
    [d.ellipse((20+39*i, 132, 44+39*i, 156), fill=((190, 40, 30), (214, 170, 40), (60, 130, 70), (210, 210, 200))[i % 4]) for i in range(12)]; d.rectangle((30, 186, 470, 236), fill=(24, 26, 27)); pega(PAN, im, .5)
    gx, gy, gw, gh = QUI; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); n = ruido(gh, gw, 30, 30, 81); st = ruido(gh, gw, 5, 60, 82); b = ((X2+(X2 > gw/2)*(-2*X2+gw)-Y2*.30) % 146 < 73); q = mix(np.where(b[..., None], AM*.86, C['negro']*1.5), SU*.62, np.clip(.50+.16*n+.08*st+.12*Y2/gh, 0, .92)); pega(QUI, q, .75)          # franjas del quitapiedras, muy sucias
    pega(AMA, AM, .45)
    # ---- guardar
    hb = cv2.GaussianBlur(hgt, (0, 0), .8); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.6, b*1.6, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(SAL+'/T_319_Color.png', np.uint8(np.clip(col+rng.normal(0, .8, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_319_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1])
    cv2.imwrite(SAL+'/T_319_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (2048, 2048), interpolation=cv2.INTER_AREA)*255))
if __name__ == '__main__': print(LW, HS, YB_, FX+FW, FH); main()
