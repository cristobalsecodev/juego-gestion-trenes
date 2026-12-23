"""Atlas 4096 de la Renfe 7621 (276-021): color, normales y rugosidad/metal. Los dos costados y los dos extremos son iguales y comparten tiras."""
import os, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
N = 4096; K = 400                                   # px por metro en costados y testero
LM, Z0, Z1 = 8.80, .40, 3.48; LW, HS = int(LM*K), int((Z1-Z0)*K)          # dos tiras: mitad izquierda y mitad derecha de quien mira el costado
FY = 2*(HS+8); FZ1 = 3.66; FW, FH = int(2.80*K), int((FZ1-Z0)*K)          # testero, proyectado
KT = 150; TZ = {'techo': (FW+14, FY, 1900, 440), 'bajo': (FW+14, FY+448, 1900, 330)}
PC = 66; PX, PY = FW+14, FY+790
QX = LW+16
EMB = (QX, 0, 480, 480); NUM = (QX, 490, 540, 250); LUZ = (QX, 750, 540, 280); ROT_ = (QX, 1040, 540, 200); ESC = (QX, 1250, 540, 330); PAN = (QX, 1590, 540, 260); LAM = (QX, 1860, 540, 240); PER = (QX, 2110, 540, 240)
PAL = {  # nombre: (hex, rugosidad, metal)
 'claro':('#86aa9d',.36,0),'oscuro':('#28524a',.36,0),'negro':('#17181a',.6,0),'bastidor':('#4a4b45',.72,.1),'cofre':('#5a5c55',.62,.1),'acero':('#8b8e90',.35,.9),'pulido':('#c3c5c6',.2,1),'alu':('#c9ccc8',.36,.30),'cromo':('#d6d8d8',.14,1),
 'rueda':('#332c28',.72,.25),'muelle':('#4b4a45',.5,.3),'goma':('#111212',.85,0),'hierro':('#4d4741',.6,.5),'hollin':('#1a1917',.9,.1),'rojo':('#a32a22',.42,0),'plato':('#b9b8ac',.55,.15),'grasa':('#26221e',.5,.2),'manga':('#c9c2ac',.8,0),
 'polvo':('#4a4239',.85,.1),'interior':('#9fa79c',.7,0),'mesa':('#3b4245',.6,0),'asiento':('#3a2a24',.85,0),'optica':('#d5dadc',.10,.9),'optroja':('#9c1414',.15,.1),'cable':('#0f1011',.6,0),'aislador':('#5e2f1e',.22,0),'panto':('#7c8483',.5,.3),
 'carbon':('#1d1d1e',.5,.3),'blanco':('#dcdbd2',.5,0),'laton':('#b08d4a',.35,.9),'hueco':('#23292a',.8,0),'cobre':('#8a5a38',.45,.8)}
names = list(PAL)
def sw(n): i = names.index(n); return ((PX+(i % 11)*PC+PC/2)/N, 1-(PY+(i//11)*PC+PC/2)/N)
def uv_lado(u, z, der): return (np.clip((u+(0 if der else LM))*K, 1, LW-1)/N, 1-(bool(der)*(HS+8)+np.clip((Z1-z)*K, 1, HS-1))/N)          # u: hacia la derecha de quien mira
def uv_frente(x, z): return (np.clip((x+1.40)*K, 1, FW-1)/N, 1-(FY+np.clip((FZ1-z)*K, 1, FH-1))/N)
def uv_rect(R, a, b): return ((R[0]+3+a*(R[2]-6))/N, 1-(R[1]+3+(1-b)*(R[3]-6))/N)
def uv_zona(n, u, v):
    x, y, w, h = TZ[n]; esp = lambda t, L: min(abs(t) % (2*L), 2*L-abs(t) % (2*L)); return ((x+3+esp(u, (w-6)/KT)*KT)/N, 1-(y+3+esp(v, (h-6)/KT)*KT)/N)
# ---- cotas medidas en las fotos de fabrica (ver README)
B1, B2, B3 = 1.68, 1.49, 1.395                      # molduras: alta, fina y baja
ZF = B1; ARCO = (.825, 1.80, .315, B1)        # moldura del testero y su arco sobre cada faro: x, z, radio, z de los pies
PUERTA = (6.13, 6.76, 1.27, 3.29, .15)
def arco(n=14, f=.075):
    """moldura del testero desde el eje hacia fuera, con el arco sobre el faro: puntos (x, z)"""
    x, z, r, zp = ARCO; P = [(0, ZF)]; q = lambda c, s, a, b: [(c+f*math.cos(math.radians(a+(b-a)*i/5)), s+f*math.sin(math.radians(a+(b-a)*i/5))) for i in range(6)]
    P += q(x-r-f, zp+f, -90, 0)+[(x-r*math.cos(math.pi*i/n), z+r*math.sin(math.pi*i/n)) for i in range(n+1)]+q(x+r+f, zp+f, 180, 270); return P

def main():
    rng = np.random.default_rng(76); rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)
    def ruido(h, w, sx, sy, seed):
        q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]; C = {k: rgb(v[0]) for k, v in PAL.items()}; CL, OS, SU = C['claro'], C['oscuro'], rgb('#574a3b'); T_ = lambda c: tuple(int(v) for v in c); LB = '/usr/share/fonts/truetype/liberation/Liberation'
    col = np.zeros((N, N, 3), np.float32)+CL; rough = np.full((N, N), .45, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32); aa = lambda d: np.clip(d*K+.5, 0, 1)
    def fuente(px, b='Sans-Bold'): return ImageFont.truetype(f'{LB}{b}.ttf', max(6, int(px)))
    def texto(im, x, base, t, alto, fill, an=1., b='Sans-Bold', centro=False):
        """alto en px de las mayusculas"""
        f = fuente(alto*1.38, b); w = int(f.getlength(t))+10; m = Image.new('L', (w, int(alto*2.4)), 0); ImageDraw.Draw(m).text((4, alto*1.7), t, font=f, fill=255, anchor='ls'); m = m.resize((max(1, int(w*an)), m.height), Image.LANCZOS)
        x = x-m.width/2 if centro else x; im.paste(Image.new('RGB', m.size, T_(fill)) if im.mode == 'RGB' else fill, (int(x), int(base-alto*1.7), int(x)+m.width, int(base-alto*1.7)+m.height), m)
    def pega(R, c, r, h=None, m=0.):
        q = (slice(R[1], R[1]+R[3]), slice(R[0], R[0]+R[2])); col[q] = np.asarray(c, np.float32); rough[q] = r; metal[q] = m; hgt[q] = 0 if h is None else h
    # ---- costados: tira 0 = mitad izquierda, 1 = mitad derecha
    for der in (0, 1):
        o = der*(HS+8); u = (np.arange(LW)+.5)/K-(0 if der else LM); z = Z1-(np.arange(HS+8)+.5)/K; U, Z = np.meshgrid(u.astype(np.float32), z.astype(np.float32)); A = np.abs(U); sg = 1 if der else -1
        X = lambda q: (sg*q+(0 if der else LM))*K; Q = lambda q: (Z1-q)*K; H = np.zeros(U.shape, np.float32)
        c = mix(np.broadcast_to(CL, U.shape+(3,)), OS, np.minimum(aa(B1-Z), aa(Z-B3)))
        st = ruido(HS+8, LW, 3, 110, 10+der); n = ruido(HS+8, LW, 90, 60, 20+der); f = ruido(HS+8, LW, 4, 4, 30+der); ch = ruido(HS+8, LW, 9, 170, 40+der)
        def linea(a, b, w=2, v=-1.): cv2.line(H, (int(X(a[0])*8), int(Q(a[1])*8)), (int(X(b[0])*8), int(Q(b[1])*8)), v, w, cv2.LINE_AA, 3)
        linea((0, 3.265), (5.93, 3.265), 2, -.8); linea((5.93, 3.265), (5.93, 1.21), 2, -.35); linea((2.55, 3.265), (2.55, 1.21), 2, -.25); linea((0, 1.205), (6.7, 1.205), 2, -.9)          # juntas de chapa
        a, b, z0, z1, r = PUERTA; P = [(a, z0), (b, z0)]+[(b-r+r*math.cos(t), z1-r+r*math.sin(t)) for t in np.linspace(0, math.pi/2, 9)]+[(a+r-r*math.sin(t), z1-r+r*math.cos(t)) for t in np.linspace(0, math.pi/2, 9)]
        cv2.polylines(H, [np.int32([(X(p)*8, Q(q)*8) for p, q in P])], True, -2.2, 4, cv2.LINE_AA, 3)
        for p in (.10, .75): linea((b+.01, 1.45+p*1.7), (b+.05, 1.45+p*1.7), 6, 1.2)          # bisagras
        for z_ in (3.33, 1.235): [cv2.circle(H, (int(X(a_)), int(Q(z_))), 2, .7, -1, cv2.LINE_AA) for a_ in np.arange(.1, 6.0 if z_ > 3 else 6.6, .12)]
        c *= (1-.40*np.clip(-H, 0, 1))[..., None]
        ojos = sum(np.exp(-((A-q)/.035)**2)*np.clip((2.62-Z)/.05, 0, 1)*np.exp(-np.clip(2.62-Z, 0, 9)/.5) for q in (1.20, 1.64, 3.53, 3.97, 6.09, 6.81))          # chorretones bajo ojos de buey y puerta
        bajo = np.clip((1.45-Z)/.95, 0, 1)**1.3; alto = np.exp(-np.clip(3.44-Z, 0, 9)/.05)
        su = np.clip(.030+.018*n+.016*st+.17*bajo*(1+.35*st+.25*n)+.18*alto*(1+.4*ch)+.10*ojos*(1+.4*st)+.035*np.clip(ch, 0, 3)*np.clip((Z-1.7)/1.6, 0, 1), 0, .55); c = mix(c, SU, su); c *= (1+.010*f)[..., None]; ro = .34+.018*n+.30*su
        im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); G_ = (48, 62, 58)
        if not der: x = X(4.75); [texto(im, x, Q(1.315-.05*i), t, .024*K, G_) for i, t in enumerate(('RENFE  7621', 'LONG. 18,932 m   PESO 120 t'))]
        texto(im, X(7.05), Q(1.29), 'LEVANTAR AQUI', .020*K, G_, centro=True)
        q = (slice(o, o+HS+8), slice(0, LW)); col[q], rough[q], hgt[q] = np.asarray(im, np.float32), ro, H+.10*n
    # ---- testero
    x = (np.arange(FW)+.5)/K-1.40; z = FZ1-(np.arange(FH)+.5)/K; Xf, Zf = np.meshgrid(x.astype(np.float32), z.astype(np.float32)); A = np.abs(Xf); n = ruido(FH, FW, 60, 60, 42); st = ruido(FH, FW, 3, 80, 41); f = ruido(FH, FW, 4, 4, 43); q_ = lambda x, z: (int((x+1.40)*K*8), int((FZ1-z)*K*8)); H = np.zeros(Xf.shape, np.float32)
    P = arco(24); L = P+[(1.41, ZF), (1.41, B3)]; L = L+[(-a, b) for a, b in L[::-1]]; m = np.zeros((FH, FW), np.uint8); cv2.fillPoly(m, [np.int32([q_(*p) for p in L])], 255, cv2.LINE_AA, 3); c = mix(np.broadcast_to(CL, Xf.shape+(3,)), OS, m.astype(np.float32)/255)
    cv2.line(H, q_(-1.4, 1.205), q_(1.4, 1.205), -.9, 2, cv2.LINE_AA, 3); cv2.line(H, q_(0, 2.60), q_(0, 1.70), -.4, 2, cv2.LINE_AA, 3)
    c *= (1-.40*np.clip(-H, 0, 1))[..., None]; ll = sum(np.exp(-((A-q)/.045)**2)*np.clip((zt-Zf)/.04, 0, 1)*np.exp(-np.clip(zt-Zf, 0, 9)/.35) for q, zt in ((.10, 2.62), (1.02, 2.64), (.825, 1.52), (.46, 2.41), (1.12, 2.41)))
    su = np.clip(.035+.020*n+.018*st+.20*np.clip((1.30-Zf)/.8, 0, 1)*(1+.4*st)+.10*ll*(1+.4*st)+.24*np.clip((Zf-3.40)/.14, 0, 1)*(1+.3*st), 0, .55); c = mix(c, SU, su); c *= (1+.010*f)[..., None]; im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); d = ImageDraw.Draw(im)
    r_ = np.random.default_rng(3); [d.ellipse((x_-t, y_-t, x_+t, y_+t), fill=(104, 116, 102)) for x_, y_, t in zip(r_.uniform(.1*FW, .9*FW, 110), r_.uniform(.10*FH, .72*FH, 110), r_.choice([.5, .7, 1], 110))]          # mosquitos
    q = (slice(FY, FY+FH), slice(0, FW)); col[q], rough[q], hgt[q] = np.asarray(im, np.float32), .34+.02*n+.30*su, H
    # ---- techo y bajos de la caja, que se repiten en espejo
    for i, (k, a, b, g) in enumerate((('techo', CL*.94, '#4a463f', .24), ('bajo', CL*.9, '#544a3c', .30))):
        gx, gy, w, h = TZ[k]; n = ruido(h, w, 40, 30, 51+i); f = ruido(h, w, 5, 5, 61+i); st = ruido(h, w, 5, 60, 71+i); q = (slice(gy, gy+h), slice(gx, gx+w)); col[q] = mix(np.broadcast_to(a, (h, w, 3)), rgb(b), np.clip(g+.06*n+.02*f+.05*st, 0, .9)); rough[q] = .52+.03*n; hgt[q] = .05*f
    for i, k in enumerate(names): hx, r_, m_ = PAL[k]; q = (slice(PY+(i//11)*PC, PY+(i//11+1)*PC), slice(PX+(i % 11)*PC, PX+(i % 11+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_; hgt[q] = 0
    # ---- emblema: RENFE en letras altas y estrechas, con los dos arcos
    w, h = EMB[2:]; im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); e = w/.345; cx = cy = w/2; g = .0165*e; pt = lambda a, b: (cx+a*e, cy-b*e)
    def tr(*p): d.line([pt(*q) for q in p], fill=255, width=int(g), joint='curve')
    y0, y1 = -.064, .064; k = g/e/2; xs = [-.138+.0565*i for i in range(5)]; L_ = .040
    for x0, t in zip(xs, 'RENFE'):
        a, b = x0, x0+L_
        if t == 'R': tr((a+k, y0), (a+k, y1)); tr((a, y1-k), (b-k, y1-k), (b-k, .010)); tr((a, .010), (b-.006, .010)); tr((a+.018, .010), (b-k, y0))
        if t in 'EF': tr((a+k, y0), (a+k, y1)); tr((a, y1-k), (b, y1-k)); tr((a, .0), (b-.006, .0)); t == 'E' and tr((a, y0+k), (b, y0+k))
        if t == 'N': tr((a+k, y0), (a+k, y1)); tr((b-k, y0), (b-k, y1)); tr((a+k, y1-k), (b-k, y0+k))
    r = .128*e
    for s in (0, 180): d.arc((cx-r, cy-r, cx+r, cy+r), 218+s, 322+s, fill=255, width=int(.020*e))
    m = np.asarray(im.filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(1)), np.float32)/255; pega(EMB, mix(np.broadcast_to(OS*.75, (h, w, 3)), rgb('#d3d6d1'), m), .35, m*5, m*.3)
    def placa(R, t, alto, fondo, tinta, borde, an=.9, rel=4., b='Sans-Bold', met=0.):
        w, h = R[2:]; im = Image.new('L', (w, h), 0); texto(im, w/2, h/2+alto/2, t, alto, 255, an, b, True); m = np.asarray(im, np.float32)/255; c = mix(np.broadcast_to(rgb(fondo), (h, w, 3)), rgb(tinta), m); pega(R, c, .4, m*rel, m*met)
    placa(NUM, '7621', 150, '#1c2c29', '#dfe0d8', None, .93, 5.); placa(LUZ, '7621', 150, '#e8e6d8', '#1b1c1c', None, .80, 0.); placa(ROT_, 'RENFE', 120, '#28524a', '#d5d8d2', None, .86, 5.)
    w, h = ESC[2:]; im = Image.new('RGB', (w, h), T_(C['laton']*.5)); d = ImageDraw.Draw(im); d.rectangle((16, 16, w-17, h-17), outline=(205, 180, 120), width=6); [texto(im, w/2, y, t, a, (214, 192, 136), .85, centro=True) for y, t, a in ((78, 'GENERAL ELECTRICA ESPAÑOLA', 24), (128, 'LICENCIA ALSTHOM', 22), (218, '7621', 62), (284, '3000 V   2200 kW   1956', 24))]; q = np.asarray(im, np.float32); pega(ESC, q, .4, (q.mean(2) > 130)*3., .8)
    gx, gy, gw, gh = PAN; im = Image.new('RGB', (gw, gh), T_(C['mesa'])); d = ImageDraw.Draw(im); [(d.ellipse((24+100*i, 20, 108+100*i, 104), fill=(222, 220, 206), outline=(30, 32, 32), width=6), d.line((66+100*i, 62, 66+100*i+28*math.cos(i*1.3+3.6), 62+28*math.sin(i*1.3+3.6)), fill=(20, 20, 20), width=4)) for i in range(5)]
    for i in range(12): d.ellipse((26+42*i, 136, 50+42*i, 160), fill=((190, 40, 30), (214, 170, 40), (60, 130, 70), (210, 210, 200))[i % 4])
    d.rectangle((30, 190, 510, 240), fill=(24, 26, 27)); pega(PAN, np.asarray(im), .5)
    gx, gy, gw, gh = LAM; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); t = (Y2 % 20)/20; pega(LAM, C['hueco']*(.5+.9*np.where(t < .6, t, .1))[..., None], .7, 6*np.where(t < .6, t, 0))
    gx, gy, gw, gh = PER; X2, Y2 = np.meshgrid(np.arange(gw), np.arange(gh)); b = ((X2+Y2) % 22 < 4) | ((X2-Y2) % 22 < 4); pega(PER, np.where(b[..., None], C['bastidor'], C['bastidor']*.72), .7, b*2.)
    # ---- guardar
    hb = cv2.GaussianBlur(hgt, (0, 0), .8); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.6, b*1.6, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(SAL+'/T_276_Color.png', np.uint8(np.clip(col+rng.normal(0, .8, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_276_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1])
    cv2.imwrite(SAL+'/T_276_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (2048, 2048), interpolation=cv2.INTER_AREA)*255))
if __name__ == '__main__': main()
