"""Atlas 4096 de la Euro 4000 335.001 con la decoracion de Captrain Espana (color, normales y rugosidad/metal)."""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
N = 4096; K = 320                                   # px por metro en costados y testero
YE = 10.55                                          # centro de la junta negra de la esquina del testero
LM = 11.2; Z0, Z1 = .66, 4.02; HS = int((Z1-Z0)*K)  # el costado son dos tiras de 11,2 m (mitad -Y y mitad +Y); los dos costados comparten tira, uno en espejo
CY0, CY1, CZ0, CZ1 = -7.36, 3.54, 1.58, 3.10        # paneles acanalados: cada lado tiene el suyo, porque llevan rotulo
CR, CH = 2*(HS+8), int((CZ1-CZ0)*K)+6
FY = CR+2*CH+8; FW = int(2.86*K); FZ0, FZ1 = 1.38, 4.10; FH = int((FZ1-FZ0)*K)
KR = 176; RL, RA = 16.8, 3.7; RX, RY = FW+16, FY    # techo entre cabinas: largo y desarrollo del arco
X2 = int(LM*K)+12                                   # columna libre a la derecha de los costados
REJ, MAL, EST = (X2, 1600, 480, 560), (X2, 320, 480, 170), (X2, 500, 230, 230)   # una hoja de la rejilla del costado, malla del techo, chapa estriada
VEN, BAT = (X2+240, 500, 240, 230), (X2, 740, 480, 130)                         # ventilador, panel de baterias
NLA, V12, AVI = (X2, 1100, 330, 64), (X2+340, 1100, 130, 64), (X2, 1030, 330, 64)      # rotulos sueltos del bastidor
PX, PY, PC = X2, 1180, 60                           # paleta, 8 por fila
BL, LI, BA = '#dfe2e2', '#afd01c', '#25282b'            # blanco, lima y negro de la banda del bastidor
ZF, YV = 1.45, 10.17                                # alto de la banda negra; donde acaba el lima bajo la ventanilla (medido en las fotos)
PAL = {  # nombre: (hex, rugosidad, metal)
 'blanco':(BL,.36,0),'lima':(LI,.34,0),'techo':('#5d6366',.55,0),'bastidor':('#2a2c2d',.70,.1),'viga':('#465257',.55,.1),'bogie':('#37332e',.82,.12),'tope':('#393430',.60,.25),'grasa':('#141210',.28,.35),'hollin':('#1f2021',.80,.1),'negro':('#141516',.7,0),'acero':('#85888a',.38,.9),'pulido':('#c3c5c6',.2,1),
 'rueda':('#38322e',.72,.25),'disco':('#8d8a84',.45,.7),'muelle':('#2f3437',.5,.3),'goma':('#101112',.85,0),'rojo':('#b3180f',.35,0),'azul':('#1f3f9a',.5,0),'alu':('#b4b8ba',.38,.8),
 'interior':('#6f746f',.8,0),'mesa':('#2f3437',.7,0),'asiento':('#232a35',.85,0),'optica':('#d5dadc',.12,.9),'reja':('#0d0e0f',.8,0),'cable':('#0f1011',.6,0),'polvo':('#4a4239',.85,.1),
 'hierro':('#4d4741',.6,.5),'deposito':('#7c8c91',.42,.25),'tanque':('#34322f',.80,.1),'tubo':('#b9bcba',.45,.3),'escape':('#34373a',.62,.35),'tapa':('#caccca',.5,0),'verde':('#2f8f3a',.45,0),'ambar':('#c98512',.4,0)}
names = list(PAL)
def sw(n): i = names.index(n); return ((PX+(i % 8)*PC+PC/2)/N, 1-(PY+(i//8)*PC+PC/2)/N)
def uv_lado(y, z, mitad): return (np.clip((y+LM if mitad == 0 else y)*K, 1, LM*K-1)/N, 1-(mitad*(HS+8)+np.clip((Z1-z)*K, 1, HS-1))/N)
def uv_acan(s, y, z): return ((4+((y-CY0) if s > 0 else (CY1-y))*K)/N, 1-(CR+(0 if s > 0 else CH)+3+(CZ1-z)*K)/N)
def uv_frente(x, z): return (np.clip((x+1.43)*K, 1, FW-1)/N, 1-(FY+np.clip((FZ1-z)*K, 1, FH-1))/N)
def uv_techo(t, y): return ((RX+(y+RL/2)*KR)/N, 1-(RY+(t+RA/2)*KR)/N)      # t: desarrollo desde el centro
def uv_rect(R, a, b): return ((R[0]+3+a*(R[2]-6))/N, 1-(R[1]+3+(1-b)*(R[3]-6))/N)

# ---- el rotulo CAPTRAIN: trazos medidos en las fotos, con la altura de las letras como unidad
TRAZOS = [[(.86, .92), (.36, .92), (.10, .72), (.10, .28), (.34, .08), (.72, .08), (.90, .26), (1.28, 1.0)], [(1.28, 1.0), (1.62, 0)], [(.98, .33), (1.46, .33)],
 [(1.82, 0), (1.82, .92), (2.38, .92), (2.54, .80), (2.54, .56), (2.38, .44), (1.86, .44)], [(2.66, .92), (4.12, .92), (4.27, .80), (4.27, .56), (4.12, .44), (3.58, .44)], [(3.03, .92), (3.03, 0)], [(3.55, .92), (3.55, 0)], [(3.92, .44), (4.26, 0)],
 [(4.42, 0), (4.92, 1.0), (5.26, 0)], [(4.62, .33), (5.10, .33)], [(5.48, 0), (5.48, 1.0)], [(5.80, 0), (5.80, 1.0), (6.42, .02), (6.42, 1.0)]]
OVALOS = [(.33, 1.48, .20, .24), (1.06, 1.49, .21, .24), (-.31, 1.09, .19, .22), (-.49, .38, .16, .19), (-.17, -.29, .165, .175), (.44, -.53, .14, .13), (.93, -.30, .135, .12), (1.22, .10, .12, .10)]   # x, z, semiejes
def rotulo_captrain(im, x0, y0, alto, ancho):
    """x0, y0: pie izquierdo de la C; alto de las letras y ancho del rotulo, en px. Se dibuja al triple y se reduce"""
    q = 3; kx = ancho/6.6; mx, my = alto*.9, alto*1.0; w, h = int(ancho+2*mx), int(alto*2+2*my); INC = .16
    def capa(dib): m = Image.new('L', (w*q, h*q), 0); dib(ImageDraw.Draw(m)); return m.resize((w, h), Image.LANCZOS)
    pt = lambda x, z: ((mx+x*kx+z*INC*alto)*q, (my+alto*1.0-z*alto+alto*.0)*q)
    def letras(d):
        g = .165*alto*q
        for t in TRAZOS:
            p = [pt(x, .08+z*.84 if z not in (0, 1.0) else z) for x, z in t]; d.line(p, fill=255, width=round(g), joint='curve')
        d.rectangle((0, 0, w*q, pt(0, 1.0)[1]), fill=0); d.rectangle((0, pt(0, 0)[1], w*q, h*q), fill=0)
    def puntos(d):
        for x, z, a, b in OVALOS:
            c = pt(x, z); t = np.linspace(0, 2*np.pi, 40); d.polygon([(c[0]+(a*kx*np.cos(k)+b*INC*alto*np.sin(k))*q, c[1]-b*alto*np.sin(k)*q) for k in t], fill=255)
    o = (int(x0-mx), int(y0-my-alto)); im.paste(Image.new('RGB', (w, h), LI), o, capa(puntos)); im.paste(Image.new('RGB', (w, h), '#1c2029'), o, capa(letras))

def main():
    rng = np.random.default_rng(4); rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)
    def ruido(h, w, sx, sy, seed):
        q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]; F_ = lambda px, b='Sans-Bold': ImageFont.truetype(f'/usr/share/fonts/truetype/liberation/Liberation{b}.ttf', int(px))
    B, LIM, NEG, SU, NG = rgb(BL), rgb(LI), rgb(BA), rgb('#5a5044'), (24, 26, 27)
    col = np.zeros((N, N, 3), np.float32)+B; rough = np.full((N, N), .4, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32)
    # ---- costados
    W = int(LM*K)
    for r in (0, 1):
        o = r*(HS+8); sg = -1 if r == 0 else 1; y = (np.arange(W)+.5)/K-(LM if r == 0 else 0); z = Z1-(np.arange(HS)+.5)/K; Y, Z = np.meshgrid(y.astype(np.float32), z.astype(np.float32))
        st = ruido(HS, W, 3, 90, 10+r); m = ruido(HS, W, 60, 45, 20+r); d = np.clip(.02+.012*m+.010*st+.13*np.clip((1.95-Z)/.5, 0, 1)**1.6*(1+.25*st+.3*m)+.10*np.clip((Z-3.0)/.35, 0, 1)*(1+.3*st)*(np.abs(Y) < 8.3), 0, .45); aY = np.abs(Y)
        # decoracion: cabina lima, menos el triangulo de debajo y detras de la ventanilla; banda negra abajo
        junta = np.interp(Z, [2.41, 3.26, 3.42, 4.02], [9.39, 8.5, 8.335, 8.335]); borde = np.interp(Z, [1.4, 2.41, 2.69, 3.28, 3.34], [YV, 10.12, 10.05, 9.72, 8.40]); lima = np.where(Z > 2.41, np.clip((aY-junta)*K+.5, 0, 1), 1)*np.where(Z > 3.30, 1, np.clip((aY-borde)*K+.5, 0, 1))
        c = mix(np.broadcast_to(B, Y.shape+(3,)), LIM, lima); c = mix(c, NEG, np.clip((ZF-Z)*K+.5, 0, 1)); c = mix(c, SU, d); H = np.zeros(Y.shape, np.float32); X = lambda q: (q+(LM if r == 0 else 0))*K; Q = lambda q: (Z1-q)*K
        im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); dr = ImageDraw.Draw(im)
        def linea(ps, w=2, v=-1., tinta=None):
            q = np.int32([[X(a)*8, Q(b)*8] for a, b in ps]); cv2.polylines(H, [q], False, v, w, cv2.LINE_AA, 3)
            if tinta: dr.line([(X(a), Q(b)) for a, b in ps], fill=tinta, width=w, joint='curve')
        # junta negra entre la cabina y el resto de la caja, y esquina del testero
        linea([(sg*11.1, 2.41), (sg*9.39, 2.41), (sg*8.5, 3.26), (sg*8.335, 3.42), (sg*8.335, 4.02)], 9, -1.5, NG); linea([(sg*YE, 1.40), (sg*YE, 2.41)], 16, -.4, NG)
        def marco_(a, b, z0, z1, rr=.07):
            t = [(a+rr, z0), (b-rr, z0), (b, z0+rr), (b, z1-rr), (b-rr, z1), (a+rr, z1), (a, z1-rr), (a, z0+rr), (a+rr, z0)]; linea(t, 2, -1.2, (150, 152, 150))
        linea([(-11.1, ZF), (11.1, ZF)], 3, -.8); linea([(-8.33, 3.20), (8.33, 3.20)], 1, -.5)
        if r == 1: marco_(3.84, 4.56, 1.62, 2.87)
        for q in ((sg*8.33, sg*7.42),): linea([(q[1], ZF), (q[1], 3.20)], 2, -.6)
        sl = (slice(o, o+HS), slice(0, W)); col[sl] = np.asarray(im, np.float32)*(1-.25*np.clip(-H, 0, 1))[..., None]; rough[sl] = np.where(Z < ZF, .6, .32+.03*m+.4*d); hgt[sl] = H
    # ---- paneles acanalados, con el rotulo de Captrain
    cw = int((CY1-CY0)*K)+8
    for k, s in enumerate((1, -1)):
        z = CZ1-(np.arange(CH)-2.5)/K; Z = np.repeat(z[:, None], cw, 1).astype(np.float32); st = ruido(CH, cw, 4, 40, 30+k); m = ruido(CH, cw, 60, 40, 33+k); fase = ((Z-1.66)/.1255+.5) % 1
        d = np.clip(.02+.012*m+.008*st+.13*np.exp(-((fase-.80)/.10)**2)*(1+.2*st)+.08*np.clip((1.95-Z)/.4, 0, 1)*(1+.3*m), 0, .4); im = Image.fromarray(np.uint8(mix(np.broadcast_to(B, Z.shape+(3,)), SU, d)))
        y0, an = (-1.83, 4.33) if s > 0 else (2.03, 4.57); rotulo_captrain(im, ((y0-CY0) if s > 0 else (CY1-y0))*K+4, (CZ1-2.0)*K+3, .63*K, an*K)      # a cada lado, donde va en las fotos
        sl = (slice(CR+k*CH, CR+(k+1)*CH), slice(0, cw)); col[sl] = np.asarray(im, np.float32); rough[sl] = .36+.3*d
    # ---- testero
    x = (np.arange(FW)+.5)/K-1.43; z = FZ1-(np.arange(FH)+.5)/K; X_, Zf = np.meshgrid(x.astype(np.float32), z.astype(np.float32)); st = ruido(FH, FW, 3, 60, 41); m = ruido(FH, FW, 45, 45, 42)
    d = np.clip(.02+.012*m+.010*st+.07*np.clip((1.7-Zf)/.3, 0, 1)*(1+.4*m), 0, .4)
    c = np.broadcast_to(LIM, X_.shape+(3,)); blan = np.clip((.925-np.abs(X_))*K+.5, 0, 1)*np.clip((Zf-1.78)*K+.5, 0, 1)*np.clip((2.86-Zf)*K+.5, 0, 1); im = Image.fromarray(np.uint8(mix(mix(c, B, blan), SU, d)))      # lima con el centro blanco hasta el parabrisas
    dr = ImageDraw.Draw(im); H = np.zeros((FH, FW), np.float32); q = lambda x, z: (int((x+1.43)*K), int((FZ1-z)*K))
    dr.line([q(-1.43, 2.41), q(1.43, 2.41)], fill=NG, width=9); cv2.line(H, q(-1.43, 2.41), q(1.43, 2.41), -1.5, 9)
    for a, b in (((-.90, 2.55), (.90, 2.55)), ((-.90, 2.55), (-.86, 2.76)), ((.90, 2.55), (.86, 2.76))): dr.line([q(*a), q(*b)], fill=(135, 137, 135), width=2); cv2.line(H, q(*a), q(*b), -1.2, 2)
    for x_ in (-.88, -.45, 0, .45, .88): dr.ellipse((q(x_, 2.575)[0]-3, q(x_, 2.575)[1]-3, q(x_, 2.575)[0]+3, q(x_, 2.575)[1]+3), fill=(110, 112, 110))
    rotulo_captrain(im, q(-.31, 0)[0], q(0, 1.87)[1], .082*K, .62*K); f = F_(.088*K*1.37, 'Sans-Italic'); dr = ImageDraw.Draw(im); dr.text(q(0, 1.555), '335. 001. 4', font=f, fill=NG, anchor='ms')
    sl = (slice(FY, FY+FH), slice(0, FW)); col[sl] = np.asarray(im, np.float32); rough[sl] = .34+.03*m+.4*d; hgt[sl] = H
    # ---- techo entre cabinas, desarrollado; t = 0 en el centro
    h, w = int(RA*KR), int(RL*KR); y = (np.arange(w)+.5)/KR-RL/2; t = (np.arange(h)+.5)/KR-RA/2; Y, T = np.meshgrid(y, t); m = ruido(h, w, 40, 30, 51); f = ruido(h, w, 5, 5, 52); st = ruido(h, w, 3, 40, 53)
    c = mix(np.broadcast_to(rgb(PAL['techo'][0]), Y.shape+(3,)), rgb('#5d564c'), np.clip(.06+.05*m+.02*f, 0, .4)); c = mix(c, rgb('#1d1e1f'), np.clip(.62*np.clip((1.0-np.abs(T))/.35, 0, 1)+.45*np.exp(-((Y-1.2)/2.6)**2)*np.clip((1.75-np.abs(T))/.9, 0, 1)*(1+.25*st+.2*m), 0, .85)); c = mix(c, B, np.clip((np.abs(T)-1.665)*KR+.5, 0, 1)); H = np.zeros((h, w), np.float32); q = lambda y, t: (int((y+RL/2)*KR), int((t+RA/2)*KR))
    for s in (1, -1):
        for yy in (-5.25, -2.0, 1.04, 3.25): cv2.line(H, q(yy, 0), q(yy, s*1.665), -1, 2)
        for a, b in (((-8.4, 1.665), (8.4, 1.665)), ((-8.4, .84), (8.4, .84)), ((-1.75, 1.45), (.98, 1.45)), ((1.10, 1.45), (3.1, 1.45)), ((-1.75, .84), (-1.75, 1.45)), ((-.4, .84), (-.4, 1.45)), ((2.1, .84), (2.1, 1.45))): cv2.line(H, q(a[0], s*a[1]), q(b[0], s*b[1]), -1.2, 2)
    sl = (slice(RY, RY+h), slice(RX, RX+w)); col[sl] = c*(1-.45*np.clip(-H, 0, 1))[..., None]; rough[sl] = .62+.05*m; hgt[sl] = H+.05*f
    # ---- paleta
    for i, n in enumerate(names):
        hx, r_, m_ = PAL[n]; q = (slice(PY+(i//8)*PC, PY+(i//8+1)*PC), slice(PX+(i % 8)*PC, PX+(i % 8+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_
    # ---- una hoja de la rejilla de aire del costado: chapa ondulada en vertical y perforada, tostada por el polvo
    zona = lambda R: ((slice(R[1], R[1]+R[3]), slice(R[0], R[0]+R[2])), *np.meshgrid(np.arange(R[2]), np.arange(R[3])))
    q, A, D = zona(REJ); w, h = REJ[2:]; on = .5+.5*np.cos(A*2*np.pi/24); aguj = np.hypot((A+6) % 12-6, (D+(A//12 % 2)*6) % 12-6) < 3.1; m = ruido(h, w, 30, 60, 61); st = ruido(h, w, 5, 90, 62)
    c = mix(np.broadcast_to(rgb('#c2c0b6'), A.shape+(3,)), rgb('#7d6348'), np.clip(.50+.12*m+.13*st+.25*(D/h-.4), .1, .9)); c = c*(.72+.28*on)[..., None]; col[q] = np.where(aguj[..., None], c*.42, c); rough[q] = .75; hgt[q] = on*5-aguj*2.
    q, A, D = zona(MAL); per = ((A+D) % 8 < 2) | ((A-D) % 8 < 2); col[q] = np.where(per[..., None], rgb('#33383c'), rgb('#090a0b')); rough[q] = .7; hgt[q] = per*1.5
    q, A, D = zona(EST); d = ((A % 16) < 4) | ((D % 16) < 4); col[q] = np.where(d[..., None], rgb('#3f4142'), rgb('#141516')); rough[q] = .75; hgt[q] = d*2.
    q, A, D = zona(VEN); a, b = A-119.5, D-114.5; R_ = np.hypot(a, b*240/230); an = np.arctan2(b, a); asp = ((an/(2*np.pi)*8+R_/260) % 1); c = rgb('#4a4f52')*(.35+.75*asp[..., None])*(R_ > 26)[..., None]+rgb('#2e3235')*(R_ <= 26)[..., None]; ar = (np.abs(R_ % 11-5) < 1.1) | (np.abs(a) < 2) | (np.abs(b) < 2)
    col[q] = np.where(ar[..., None], rgb('#565b5e'), c*.7); rough[q] = .7; hgt[q] = ar*2.
    q, A, D = zona(BAT); c = np.zeros(A.shape+(3,), np.float32)+rgb('#46453f')*(1-.18*(D/130.))[..., None]; to = np.zeros(A.shape, bool)
    for x_ in np.linspace(18, 462, 12):
        for y_ in (52, 120): to |= np.hypot(A-x_, D-y_) < 2.6
    ju = np.zeros(A.shape, bool)
    for x_ in (120, 240, 360): ju |= np.abs(A-x_) < 1.2
    c[to] = rgb('#b7babb'); c[ju] = rgb('#101112'); col[q] = c; rough[q] = .6; hgt[q] = to*2.-ju*2.
    # ---- rotulos sueltos
    def rotulo(R, tx, alto, sub=None, b='Sans-Regular'):
        im = Image.new('RGB', R[2:], tuple(int(v) for v in NEG)); dr = ImageDraw.Draw(im); f = F_(alto*1.37, b); w = f.getlength(tx); x = (R[2]-w)/2; y = (R[3]+alto)/2-4; dr.text((x, y), tx, font=f, fill=(214, 217, 217), anchor='ls')
        if sub: dr.line([(x, y+9), (x+f.getlength(sub), y+9)], fill=(214, 217, 217), width=max(3, int(alto*.07)))
        col[R[1]:R[1]+R[3], R[0]:R[0]+R[2]] = np.asarray(im, np.float32); rough[R[1]:R[1]+R[3], R[0]:R[0]+R[2]] = .6
    rotulo(NLA, '335.001-4', 36, '335.001'); rotulo(V12, '120', 36); rotulo(AVI, 'CAPTRAIN ESPAÑA', 24)
    # ---- guardar
    hb = cv2.GaussianBlur(hgt, (0, 0), .8); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.6, b*1.6, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(SAL+'/T_Euro4000_Color.png', np.uint8(np.clip(col+rng.normal(0, .7, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_Euro4000_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1])
    cv2.imwrite(SAL+'/T_Euro4000_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (2048, 2048), interpolation=cv2.INTER_AREA)*255))
if __name__ == '__main__': main()
