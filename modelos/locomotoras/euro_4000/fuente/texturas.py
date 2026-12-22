"""Atlas 4096 de la Euro 4000 335.001 (color, normales y rugosidad/metal)."""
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
REJ, MAL, EST = (X2, 8, 480, 300), (X2, 320, 480, 170), (X2, 500, 230, 230)     # rejilla del costado, malla del techo, chapa estriada
VEN, BAT = (X2+240, 500, 240, 230), (X2, 740, 480, 130)                         # ventilador, panel de baterias
NLA, V12 = (X2, 1100, 330, 64), (X2+340, 1100, 130, 64)      # rotulos sueltos
PX, PY, PC = X2, 1180, 60                           # paleta, 8 por fila
BL = '#e6e8e7'
PAL = {  # nombre: (hex, rugosidad, metal)
 'blanco':(BL,.36,0),'techo':('#2a2f35',.62,0),'bastidor':('#25282a',.68,.1),'negro':('#141516',.7,0),'acero':('#85888a',.38,.9),'pulido':('#c3c5c6',.2,1),
 'rueda':('#38322e',.72,.25),'disco':('#8d8a84',.45,.7),'muelle':('#2f3437',.5,.3),'goma':('#101112',.85,0),'rojo':('#b3180f',.35,0),'azul':('#1f3f9a',.5,0),'alu':('#b4b8ba',.38,.8),
 'interior':('#6f746f',.8,0),'mesa':('#2f3437',.7,0),'asiento':('#232a35',.85,0),'optica':('#d5dadc',.12,.9),'reja':('#0d0e0f',.8,0),'cable':('#0f1011',.6,0),'polvo':('#4a4239',.85,.1),
 'hierro':('#4d4741',.6,.5),'deposito':('#1d1f21',.33,.25),'tanque':('#3a3d3e',.75,.1),'tubo':('#b9bcba',.45,.3),'escape':('#a9adae',.45,.7),'tapa':('#caccca',.5,0),'verde':('#2f8f3a',.45,0),'ambar':('#c98512',.4,0)}
names = list(PAL)
def sw(n): i = names.index(n); return ((PX+(i % 8)*PC+PC/2)/N, 1-(PY+(i//8)*PC+PC/2)/N)
def uv_lado(y, z, mitad): return (np.clip((y+LM if mitad == 0 else y)*K, 1, LM*K-1)/N, 1-(mitad*(HS+8)+np.clip((Z1-z)*K, 1, HS-1))/N)
def uv_acan(s, y, z): return ((4+((y-CY0) if s > 0 else (CY1-y))*K)/N, 1-(CR+(0 if s > 0 else CH)+3+(CZ1-z)*K)/N)
def uv_frente(x, z): return (np.clip((x+1.43)*K, 1, FW-1)/N, 1-(FY+np.clip((FZ1-z)*K, 1, FH-1))/N)
def uv_techo(t, y): return ((RX+(y+RL/2)*KR)/N, 1-(RY+(t+RA/2)*KR)/N)      # t: desarrollo desde el centro
def uv_rect(R, a, b): return ((R[0]+3+a*(R[2]-6))/N, 1-(R[1]+3+(1-b)*(R[3]-6))/N)

def main():
    rng = np.random.default_rng(4); rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)
    def ruido(h, w, sx, sy, seed):
        q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]; F_ = lambda px, b='Sans-Bold': ImageFont.truetype(f'/usr/share/fonts/truetype/liberation/Liberation{b}.ttf', int(px))
    B, SU, NG = rgb(BL), rgb('#5a5044'), (24, 26, 27)
    col = np.zeros((N, N, 3), np.float32)+B; rough = np.full((N, N), .4, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32)
    # ---- costados
    W = int(LM*K)
    for r in (0, 1):
        o = r*(HS+8); sg = -1 if r == 0 else 1; y = (np.arange(W)+.5)/K-(LM if r == 0 else 0); z = Z1-(np.arange(HS)+.5)/K; Y, Z = np.meshgrid(y.astype(np.float32), z.astype(np.float32))
        st = ruido(HS, W, 3, 90, 10+r); m = ruido(HS, W, 60, 45, 20+r); d = np.clip(.02+.015*m+.02*st+.16*np.clip((1.75-Z)/.8, 0, 1)**1.4*(1+.3*st+.2*m), 0, .5)
        c = mix(np.broadcast_to(B, Y.shape+(3,)), SU, d); H = np.zeros(Y.shape, np.float32); X = lambda q: (q+(LM if r == 0 else 0))*K; Q = lambda q: (Z1-q)*K
        im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); dr = ImageDraw.Draw(im)
        def linea(ps, w=2, v=-1., tinta=None):
            q = np.int32([[X(a)*8, Q(b)*8] for a, b in ps]); cv2.polylines(H, [q], False, v, w, cv2.LINE_AA, 3)
            if tinta: dr.line([(X(a), Q(b)) for a, b in ps], fill=tinta, width=w, joint='curve')
        # junta negra entre la cabina y el resto de la caja, y esquina del testero
        linea([(sg*11.1, 2.41), (sg*9.39, 2.41), (sg*8.5, 3.26), (sg*8.335, 3.42), (sg*8.335, 4.02)], 9, -1.5, NG); linea([(sg*YE, 1.40), (sg*YE, 2.41)], 24, -.4, NG)
        def marco_(a, b, z0, z1, rr=.07):
            t = [(a+rr, z0), (b-rr, z0), (b, z0+rr), (b, z1-rr), (b-rr, z1), (a+rr, z1), (a, z1-rr), (a, z0+rr), (a+rr, z0)]; linea(t, 2, -1.2, (150, 152, 150))
        linea([(-8.33, 1.50), (8.33, 1.50)], 2, -.6); linea([(-8.33, 3.20), (8.33, 3.20)], 1, -.5)
        if r == 1: marco_(3.84, 4.56, 1.62, 2.87)
        for q in ((sg*8.33, sg*7.42),): linea([(q[1], 1.50), (q[1], 3.20)], 2, -.6)
        g = F_(.105*K*1.37, 'Sans-Regular'); dr.text((X(sg*9.98), Q(2.215)), 'EURO 4000', font=g, fill=NG, anchor='ms')
        sl = (slice(o, o+HS), slice(0, W)); col[sl] = np.asarray(im, np.float32)*(1-.25*np.clip(-H, 0, 1))[..., None]; rough[sl] = .34+.04*m+.4*d; hgt[sl] = H
    # ---- paneles acanalados, con el nombre del fabricante escrito con letra corriente
    cw = int((CY1-CY0)*K)+8
    for k, s in enumerate((1, -1)):
        z = CZ1-(np.arange(CH)-2.5)/K; Z = np.repeat(z[:, None], cw, 1).astype(np.float32); st = ruido(CH, cw, 4, 40, 30+k); m = ruido(CH, cw, 60, 40, 33+k); fase = ((Z-1.66)/.1255+.5) % 1
        d = np.clip(.02+.015*m+.02*st+.10*np.exp(-((fase-.80)/.10)**2)*(1+.4*st)+.05*np.clip((1.9-Z)/.4, 0, 1), 0, .4); im = Image.fromarray(np.uint8(mix(np.broadcast_to(B, Z.shape+(3,)), SU, d)))
        f = F_(.72*K*1.37); t = 'vossloh'; anc = f.getlength(t); tmp = Image.new('RGBA', (int(anc)+10, int(.72*K*1.6)), (0, 0, 0, 0)); td = ImageDraw.Draw(tmp); x = 4
        for ch in range(len(t)): td.text((x, .72*K*1.2), t[ch], font=f, fill=(58, 160, 62, 255) if ch == 1 else (34, 38, 42, 255), anchor='ls'); x += f.getlength(t[ch])
        an = int(3.55*K); tmp = tmp.resize((an, tmp.height), Image.LANCZOS); y0 = -5.71 if s > 0 else -2.16; x0 = ((y0-CY0) if s > 0 else (CY1-y0))*K+4; im.paste(tmp, (int(x0), int((CZ1-2.27)*K+3-.72*K*1.2)), tmp)
        sl = (slice(CR+k*CH, CR+(k+1)*CH), slice(0, cw)); col[sl] = np.asarray(im, np.float32); rough[sl] = .36+.3*d
    # ---- testero
    x = (np.arange(FW)+.5)/K-1.43; z = FZ1-(np.arange(FH)+.5)/K; X_, Zf = np.meshgrid(x.astype(np.float32), z.astype(np.float32)); st = ruido(FH, FW, 3, 60, 41); m = ruido(FH, FW, 45, 45, 42)
    d = np.clip(.02+.015*m+.02*st+.10*np.clip((1.8-Zf)/.4, 0, 1)*(1+.4*m), 0, .4); im = Image.fromarray(np.uint8(mix(np.broadcast_to(B, X_.shape+(3,)), SU, d))); dr = ImageDraw.Draw(im); H = np.zeros((FH, FW), np.float32); q = lambda x, z: (int((x+1.43)*K), int((FZ1-z)*K))
    dr.line([q(-1.43, 2.41), q(1.43, 2.41)], fill=NG, width=9); cv2.line(H, q(-1.43, 2.41), q(1.43, 2.41), -1.5, 9)
    for a, b in (((-.90, 2.55), (.90, 2.55)), ((-.90, 2.55), (-.86, 2.76)), ((.90, 2.55), (.86, 2.76))): dr.line([q(*a), q(*b)], fill=(135, 137, 135), width=2); cv2.line(H, q(*a), q(*b), -1.2, 2)
    for x_ in (-.88, -.45, 0, .45, .88): dr.ellipse((q(x_, 2.575)[0]-3, q(x_, 2.575)[1]-3, q(x_, 2.575)[0]+3, q(x_, 2.575)[1]+3), fill=(110, 112, 110))
    f = F_(.115*K*1.37, 'Sans-Regular'); w = f.getlength('335.001-4'); x0, y0 = q(0, 1.87); dr.text((x0-w/2, y0), '335.001-4', font=f, fill=NG, anchor='ls'); dr.line([(x0-w/2, y0+9), (x0-w/2+f.getlength('335.001'), y0+9)], fill=NG, width=4)
    sl = (slice(FY, FY+FH), slice(0, FW)); col[sl] = np.asarray(im, np.float32); rough[sl] = .34+.03*m+.4*d; hgt[sl] = H
    # ---- techo entre cabinas, desarrollado; t = 0 en el centro
    h, w = int(RA*KR), int(RL*KR); y = (np.arange(w)+.5)/KR-RL/2; t = (np.arange(h)+.5)/KR-RA/2; Y, T = np.meshgrid(y, t); m = ruido(h, w, 40, 30, 51); f = ruido(h, w, 5, 5, 52); st = ruido(h, w, 3, 40, 53)
    c = mix(np.broadcast_to(rgb(PAL['techo'][0]), Y.shape+(3,)), rgb('#5d564c'), np.clip(.10+.07*m+.03*f+.25*np.exp(-(Y/1.8)**2)*np.clip(1.1-np.abs(T), 0, 1), 0, .5)); c = mix(c, B, np.clip((np.abs(T)-1.665)*KR+.5, 0, 1)); H = np.zeros((h, w), np.float32); q = lambda y, t: (int((y+RL/2)*KR), int((t+RA/2)*KR))
    for s in (1, -1):
        for yy in (-5.25, -2.0, 1.04, 3.25): cv2.line(H, q(yy, 0), q(yy, s*1.665), -1, 2)
        for a, b in (((-8.4, 1.665), (8.4, 1.665)), ((-8.4, .84), (8.4, .84)), ((-1.75, 1.45), (.98, 1.45)), ((1.10, 1.45), (3.1, 1.45)), ((-1.75, .84), (-1.75, 1.45)), ((-.4, .84), (-.4, 1.45)), ((2.1, .84), (2.1, 1.45))): cv2.line(H, q(a[0], s*a[1]), q(b[0], s*b[1]), -1.2, 2)
    sl = (slice(RY, RY+h), slice(RX, RX+w)); col[sl] = c*(1-.45*np.clip(-H, 0, 1))[..., None]; rough[sl] = .62+.05*m; hgt[sl] = H+.05*f
    # ---- paleta
    for i, n in enumerate(names):
        hx, r_, m_ = PAL[n]; q = (slice(PY+(i//8)*PC, PY+(i//8+1)*PC), slice(PX+(i % 8)*PC, PX+(i % 8+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_
    # ---- rejilla de aire del costado: chapa perforada blanca con la V de refuerzo por detras
    zona = lambda R: ((slice(R[1], R[1]+R[3]), slice(R[0], R[0]+R[2])), *np.meshgrid(np.arange(R[2]), np.arange(R[3])))
    q, A, D = zona(REJ); w, h = REJ[2:]; u = A/w; v = D/h; per = (((A+(D//6 % 2)*3) % 6 < 4) & (D % 6 < 4)); br = np.zeros((h, w), bool)
    for a, b in ((.03, .47), (.97, .53)): br |= np.abs(u-(a+(b-a)*v))*w < 13
    on = np.abs(np.sin(A*.42))*.25; fon = np.where(br[..., None], rgb('#b9bbb9'), rgb('#6d6a64')*(.75+on[..., None])); col[q] = np.where(per[..., None], fon, B*.93); rough[q] = .55; hgt[q] = np.where(per, -1.5, 0)
    q, A, D = zona(MAL); per = ((A+D) % 8 < 2) | ((A-D) % 8 < 2); col[q] = np.where(per[..., None], rgb('#33383c'), rgb('#090a0b')); rough[q] = .7; hgt[q] = per*1.5
    q, A, D = zona(EST); d = ((A % 16) < 4) | ((D % 16) < 4); col[q] = np.where(d[..., None], rgb('#3f4142'), rgb('#141516')); rough[q] = .75; hgt[q] = d*2.
    q, A, D = zona(VEN); a, b = A-119.5, D-114.5; R_ = np.hypot(a, b*240/230); an = np.arctan2(b, a); asp = ((an/(2*np.pi)*8+R_/260) % 1); c = rgb('#4a4f52')*(.35+.75*asp[..., None])*(R_ > 26)[..., None]+rgb('#2e3235')*(R_ <= 26)[..., None]; ar = (np.abs(R_ % 11-5) < 1.1) | (np.abs(a) < 2) | (np.abs(b) < 2)
    col[q] = np.where(ar[..., None], rgb('#565b5e'), c*.7); rough[q] = .7; hgt[q] = ar*2.
    q, A, D = zona(BAT); c = np.zeros(A.shape+(3,), np.float32)+rgb('#2b2e30'); to = np.zeros(A.shape, bool)
    for x_ in np.linspace(18, 462, 12):
        for y_ in (52, 120): to |= np.hypot(A-x_, D-y_) < 2.6
    ju = np.zeros(A.shape, bool)
    for x_ in (120, 240, 360): ju |= np.abs(A-x_) < 1.2
    c[to] = rgb('#b7babb'); c[ju] = rgb('#101112'); col[q] = c; rough[q] = .6; hgt[q] = to*2.-ju*2.
    # ---- rotulos sueltos
    def rotulo(R, tx, alto, sub=None, b='Sans-Regular'):
        im = Image.new('RGB', R[2:], tuple(int(v) for v in B*.98)); dr = ImageDraw.Draw(im); f = F_(alto*1.37, b); w = f.getlength(tx); x = (R[2]-w)/2; y = (R[3]+alto)/2-4; dr.text((x, y), tx, font=f, fill=(30, 32, 33), anchor='ls')
        if sub: dr.line([(x, y+9), (x+f.getlength(sub), y+9)], fill=(30, 32, 33), width=max(3, int(alto*.07)))
        col[R[1]:R[1]+R[3], R[0]:R[0]+R[2]] = np.asarray(im, np.float32); rough[R[1]:R[1]+R[3], R[0]:R[0]+R[2]] = .36
    rotulo(NLA, '335.001-4', 36, '335.001'); rotulo(V12, '120', 36)
    # ---- guardar
    hb = cv2.GaussianBlur(hgt, (0, 0), .8); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.6, b*1.6, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(SAL+'/T_Euro4000_Color.png', np.uint8(np.clip(col+rng.normal(0, .7, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_Euro4000_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1])
    cv2.imwrite(SAL+'/T_Euro4000_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (2048, 2048), interpolation=cv2.INTER_AREA)*255))
if __name__ == '__main__': main()
