"""Atlas 4096 de la locomotora Renfe 256 (Euro 6000): color, normales y rugosidad/metal."""
import os, importlib.util, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
sp = importlib.util.spec_from_file_location('tex253', os.path.join(AQUI, '../../renfe_253/fuente/texturas.py')); t253 = importlib.util.module_from_spec(sp); sp.loader.exec_module(t253)          # de la 253: el trazado del logotipo
N = 4096; K = 372                                    # px por metro en costados y testero
Z0, Z1 = 1.20, 3.345; HS = int((Z1-Z0)*K); PASO = HS+6; LA = 10.95      # dos tiras: medio costado izquierdo y derecho segun se mira. 'a' va hacia la derecha de quien mira, asi que nada sale al reves
TY, TS = 2*PASO, .82; HT = int(TS*K)                 # faldon del techo: |a| a lo largo y el desarrollo desde el canto
LGW, LGZ = 4.36, (1.62, 3.12); LOG = (0, TY+HT+8, int(LGW*K), int((LGZ[1]-LGZ[0])*K)); LG0 = (-3.26, -2.16)          # logotipo con su letrero, y donde empieza en el costado +X y en el -X
FX0, FXW, FS = LOG[2]+14, .99, 2.90; FY0 = TY+HT+8; FW, FH = int(2*FXW*K), int(FS*K)          # testero: x y el desarrollo desde abajo por el eje
PX, PY, PC = FX0+FW+14, FY0, 60                      # paleta
REJ = (PX, PY+5*PC+8, 300, 220); LAM = (PX+310, PY+5*PC+8, 220, 220); PAN = (PX+540, PY+5*PC+8, 300, 180); FIL = (PX, PY+5*PC+240, 300, 400); LAR = (PX+310, PY+5*PC+240, 300, 420); FAR = (PX+620, PY+5*PC+240, 220, 120); PEL = (PX+850, PY+5*PC+8, 110, 110); ROT = (PX+620, PY+5*PC+380)
PAL = {  # nombre: (hex, rugosidad, metal)
 'blanco':('#e4e7ea',.34,0),'gris':('#454a55',.42,0),'morado':('#880b7e',.32,0),'claro':('#b4b9bf',.38,0),'banda':('#8b9097',.4,0),'plata':('#7c8492',.36,.15),'bastidor':('#42474c',.6,.1),'negro':('#131415',.7,0),
 'bogie':('#1b1c1e',.7,.1),'acero':('#8b8e90',.38,.9),'pulido':('#c3c5c6',.2,1),'rueda':('#4a3f38',.7,.3),'muelle':('#1d1e20',.4,.2),'goma':('#121313',.85,0),'alu':('#c9cccd',.34,.7),'rojo':('#b3231c',.42,0),
 'azul':('#2456b0',.5,0),'hierro':('#3f3c39',.6,.5),'cofre':('#26282a',.6,.1),'techo':('#5a5e62',.7,0),'interior':('#9a9c98',.7,0),'mesa':('#4b5054',.6,0),'asiento':('#26282c',.8,0),'optica':('#cdd2d4',.12,.9),
 'luzroja':('#7c1216',.15,.1),'cable':('#0f1011',.6,0),'polvo':('#54493c',.9,.1),'vidrio':('#161c22',.08,0),'placa':('#d8dadb',.5,0),'aislador':('#a9adb0',.35,0),'amarillo':('#d8b21e',.5,0),'panto':('#46535f',.5,.2),
 'carbon':('#1a1a1b',.6,.2),'oxido':('#6e3224',.5,0),'caja':('#8f9ba3',.3,.3),'tapa':('#54688c',.45,.2)}
names = list(PAL)
def sw(n): i = names.index(n); return ((PX+(i % 14)*PC+PC/2)/N, 1-(PY+(i//14)*PC+PC/2)/N)
def uv_lado(a, z, der): return (np.clip((a if der else a+LA)*K, 1, N-2)/N, 1-(der*PASO+np.clip((Z1-z)*K, 1, HS-1))/N)
def uv_techo(a, t): return (np.clip(abs(a)*K, 1, N-2)/N, 1-(TY+np.clip((TS-t)*K, 1, HT-1))/N)
def uv_frente(x, s): return ((FX0+np.clip((x+FXW)*K, 1, FW-1))/N, 1-(FY0+np.clip((FS-s)*K, 1, FH-1))/N)
def uv_rect(R, a, b): return ((R[0]+2+a*(R[2]-4))/N, 1-(R[1]+2+(1-b)*(R[3]-4))/N)
def uv_logo(a, z, izq): return uv_rect(LOG, (a-LG0[0 if izq else 1])/LGW, (z-LGZ[0])/(LGZ[1]-LGZ[0]))
# ---- trazado de la librea en el costado: |a| de cada linea a la altura z
dentro = lambda z: 6.42-(z-1.51)*.567                                   # borde interior del panel blanco
fuera = lambda z: 8.405-(z-1.51)*.529                                   # borde del panel con el morado
banda = lambda z: 7.124+(3.28-z)*.523                                   # borde de la sombra gris
ZM, ZG, ZBL = 1.515, 2.636, 3.20                                        # bajo del morado, linea entre morado y gris, y franja blanca de arriba
# ---- desarrollo del testero por el eje: alturas (z -> s)
SZ = [(1.55, 0), (1.80, .25), (2.02, .47), (2.05, .555), (2.33, .835), (2.68, 1.226), (3.72, 2.427), (3.845, 2.594), (3.95, 2.753), (4.02, 2.90)]
s_de = lambda z: float(np.interp(z, [a for a, _ in SZ], [b for _, b in SZ]))
# ---- rotulos: clave -> (texto, alto del rectangulo en m, color de letra, color de fondo)
ROTULOS = {'num_b': ('91 71 6256 101-4 E-RENFM', .085, 'placa', 'gris'), 'datos': ('23,02 m   14,00 m   120 t', .06, 'placa', 'gris'), 'rev': ('KE-GP-E mZ   P 140 t   G 120 t', .06, 'placa', 'gris'), 'c1': ('1', .20, 'blanco', 'morado'), 'c2': ('2', .20, 'blanco', 'morado')}
KT = 520; NARROW = '/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Italic.ttf'; ITAL = NARROW if os.path.exists(NARROW) else NARROW.replace('SansNarrow', 'Sans'); REG = '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'
def fuente(k, h): return ImageFont.truetype(REG, int(h))
def _colocar():
    R = {}; x, y, fila = ROT[0], ROT[1], 0
    for k, (t, h, *_ ) in sorted(ROTULOS.items(), key=lambda q: -q[1][1]):
        ph = int(h*KT); w = int(fuente(k, ph*.86).getlength(t)+ph*.35)
        if x+w > N-4: x = ROT[0]; y += fila+5; fila = 0
        R[k] = (x, y, w, ph); x += w+5; fila = max(fila, ph)
    assert y+fila < N, 'los rotulos no caben'; return R
RECT = _colocar(); ancho = lambda k: RECT[k][2]/KT; alto = lambda k: RECT[k][3]/KT
rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32); T_ = lambda c: tuple(int(v) for v in c)
def marca(im, x0, y0, w, h, tinta):
    """el 'renfe' de la 253, encajado en un rectangulo"""
    m, _ = t253.renfe(160); ys, xs = np.where(m > 40); m = m[ys.min():ys.max()+1, xs.min():xs.max()+1]; m = cv2.resize(m, (int(w), int(h)), interpolation=cv2.INTER_AREA); im.paste(Image.new('RGB', m.shape[::-1], tinta), (int(x0), int(y0)), Image.fromarray(m))
def cursiva(im, x, y, w, h, tinta, t):
    """texto en cursiva estrecha: x, y, esquina de abajo a la izquierda; w, ancho; h, alto de la mayuscula"""
    f = ImageFont.truetype(ITAL, int(h/.72)); m = Image.new('L', (int(f.getlength(t))+int(h*.3), int(h*2)), 0); ImageDraw.Draw(m).text((h*.05, h*1.5), t, font=f, fill=255, anchor='ls'); m = m.crop(m.getbbox()[:1]+(0,)+m.getbbox()[2:3]+(m.size[1],)).resize((int(w), m.size[1]), Image.LANCZOS); im.paste(Image.new('RGB', m.size, tinta), (int(x), int(y-h*1.5)), m)

def main():
    rng = np.random.default_rng(6)
    def ruido(h, w, sx, sy, seed):
        q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]; aa = lambda d, k=K: np.clip(d*k+.5, 0, 1); P_ = {k: rgb(v[0]) for k, v in PAL.items()}
    B, G, M, SU = P_['blanco'], P_['gris'], P_['morado'], rgb('#6a5f50')
    col = np.zeros((N, N, 3), np.float32)+G; rough = np.full((N, N), .5, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32)
    E = 3
    def suciedad(Z, sd): h, w = Z.shape; st = ruido(h, w, 3, 90, 10+sd); m = ruido(h, w, 70, 45, 20+sd); return np.clip(.018+.012*m+.012*st+.16*np.clip((1.75-Z)/.55, 0, 1)**1.5*(1+.35*m+.25*st), 0, .5)          # locomotora nueva: poca
    # ---- costados
    for r in (0, 1):
        o = r*PASO; a = (np.arange(N)+.5)/K-(0 if r else LA); z = Z1-(np.arange(PASO)+.5)/K; U, Z = np.meshgrid(a.astype(np.float32), z.astype(np.float32)); A = np.abs(U); e = 1 if r else -1; X = lambda v: int((v+(0 if r else LA))*K); Q = lambda v: int((Z1-v)*K)
        mn = lambda *L: np.minimum.reduce(L); c = np.broadcast_to(G, U.shape+(3,))
        c = mix(c, M, mn(aa(A-fuera(Z)), aa(Z-ZM), aa(ZG-Z))); borde = np.where(Z < ZG, fuera(Z), 7.291+(3.286-Z)*.523); c = mix(c, P_['claro'], mn(aa(A-dentro(Z)), aa(borde-A), aa(Z-ZM)))
        c = mix(c, P_['banda'], mn(aa(A-banda(Z)), aa(borde-A), aa(Z-1.67))); c = mix(c, P_['claro'], mn(aa(6.0-A), aa(Z-ZBL))); c = mix(c, B, mn(aa(5.30-A), aa(Z-3.265)))
        c = np.array(c); H = np.zeros(U.shape, np.float32); L = lambda p, q, v=-1.2, w=3: cv2.line(H, (X(e*p[0]), Q(p[1])), (X(e*q[0]), Q(q[1])), v, w)
        L((8.45, 3.34), (8.45, 1.2), -2., 5); L((9.90, 3.34), (9.90, 1.53), -2.2, 7); L((9.90, 1.53), (10.8, 1.53), -1.2, 4); L((8.47, 1.512), (9.9, 1.512), -.4, 2)          # juntas de la cabina
        rec = lambda y0, y1, z0, z1, v, w: [L(p, q, v, w) for p, q in (((y0+.10, z0), (y1-.10, z0)), ((y0+.10, z1), (y1-.10, z1)), ((y0, z0+.10), (y0, z1-.10)), ((y1, z0+.10), (y1, z1-.10)), ((y0, z0+.10), (y0+.03, z0+.03)), ((y0+.03, z0+.03), (y0+.10, z0)), ((y1, z0+.10), (y1-.03, z0+.03)), ((y1-.03, z0+.03), (y1-.10, z0)), ((y0, z1-.10), (y0+.03, z1-.03)), ((y0+.03, z1-.03), (y0+.10, z1)), ((y1, z1-.10), (y1-.03, z1-.03)), ((y1-.03, z1-.03), (y1-.10, z1)))]
        rec(8.63, 9.27, 1.55, 3.30, -1.4, 4); rec(8.69, 9.21, 1.61, 3.24, -1.0, 3)          # puerta
        d = suciedad(Z, r); d = np.clip(d+.06*np.exp(-((A-8.45)/.02)**2), 0, .5); c = mix(c, SU, d)*(1-.45*np.clip(-H, 0, 1))[..., None]; f = ruido(PASO, N, 4, 4, 30+r); c *= (1+.008*f)[..., None]
        # ---- letreros, a triple resolucion
        im = Image.fromarray(np.uint8(np.clip(c, 0, 255))).resize((N*E, PASO*E), Image.BICUBIC); D = ImageDraw.Draw(im); q = lambda a, z: ((a+(0 if r else LA))*K*E, (Z1-z)*K*E); k = K*E; f_ = lambda h, F=REG: ImageFont.truetype(F, int(h*k))
        x0 = 10.02 if r else -10.66; x, y = q(x0, 2.565); marca(im, x, y, .62*k, .23*k, T_(B))          # 'renfe' bajo la ventanilla
        xa = 10.10 if r else -10.12; x, y = q(xa, 1.74); D.ellipse((x-.105*k, y-.105*k, x+.105*k, y+.105*k), fill=(236, 236, 234), outline=(196, 24, 22), width=int(.028*k)); D.polygon([(x-.035*k, y-.055*k), (x+.035*k, y-.055*k), (x+.022*k, y), (x-.022*k, y)], fill=(20, 20, 20)); D.line((x, y, x, y+.05*k), fill=(20, 20, 20), width=int(.012*k)); D.line((x-.03*k, y+.052*k, x+.03*k, y+.052*k), fill=(20, 20, 20), width=int(.012*k)); D.line((x-.07*k, y-.07*k, x+.07*k, y+.07*k), fill=(196, 24, 22), width=int(.022*k))
        xb = 10.40 if r else -10.42; x, y = q(xb, 1.71); D.polygon([(x-.075*k, y+.06*k), (x+.075*k, y+.06*k), (x, y-.075*k)], fill=(226, 184, 24), outline=(20, 20, 20)); D.line([(x+.012*k, y-.03*k), (x-.014*k, y+.012*k), (x+.014*k, y+.010*k), (x-.006*k, y+.046*k)], fill=(20, 20, 20), width=int(.012*k))
        if r:                                                           # «cero CO2»
            x, y = q(6.40, 2.555); cursiva(im, x, y, .57*k, .175*k, (52, 55, 58), 'cero'); gr = (116, 120, 124); w = int(.052*k); x, y = q(6.70, 2.19); D.arc((x-.295*k, y-.30*k, x+.295*k, y+.30*k), 48, 312, fill=gr, width=w); x, y = q(7.265, 2.19); D.ellipse((x-.275*k, y-.30*k, x+.275*k, y+.30*k), outline=gr, width=w); x, y = q(7.52, 1.845); D.text((x, y), '2', font=f_(.36), fill=(52, 55, 58), anchor='ls')
        else:                                                           # hoja con el enchufe: transporte sostenible
            ve = (36, 150, 48); hoja = lambda x, z, w, h, g: im.paste(Image.new('RGB', (2*int(w*k),)*2, ve), tuple(int(v-w*k) for v in q(x, z)), Image.fromarray(np.uint8((np.hypot(*(lambda u, v: ((np.abs(u*np.cos(g)+v*np.sin(g))+h*1.0)/np.hypot(h*1.0, .5*w), (-u*np.sin(g)+v*np.cos(g))/(.95*w)))(*np.meshgrid(np.linspace(-w, w, 2*int(w*k)), np.linspace(-w, w, 2*int(w*k))))) < 1)*255)))
            hoja(-7.13, 2.60, .20, .10, .35); hoja(-7.24, 2.22, .15, .06, -.5); x, y = q(-7.09, 2.36); D.rounded_rectangle((x-.055*k, y-.075*k, x+.055*k, y+.10*k), int(.02*k), outline=ve, width=int(.022*k)); D.line((x, y+.10*k, x, y+.23*k), fill=ve, width=int(.022*k)); D.line((x-.05*k, y+.17*k, x+.05*k, y+.17*k), fill=ve, width=int(.02*k))
            for t, z_ in (('transporte', 1.98), ('sostenible', 1.88)): x, y = q(-7.18, z_); D.text((x, y), t, font=f_(.095), fill=(96, 176, 104), anchor='ms')
        for a_, t in ((9.05, '6'), (7.0, '5'), (5.2, '4')): x, y = q(e*a_, 1.37); D.text((x, y), t if r else str(7-int(t)), font=f_(.085), fill=(214, 216, 218), anchor='ms')
        sl = slice(o, o+PASO); col[sl] = np.asarray(im.resize((N, PASO), Image.LANCZOS), np.float32); rough[sl] = .34+.5*d; hgt[sl] = H
    # ---- faldon del techo: blanco entre las cabinas, morado en los extremos
    a = (np.arange(N)+.5)/K; t = TS-(np.arange(HT)+.5)/K; A, T = np.meshgrid(a.astype(np.float32), t.astype(np.float32)); c = mix(np.broadcast_to(B, A.shape+(3,)), M, aa(A-5.30-T*1.42)); H = np.zeros(A.shape, np.float32); X = lambda v: int(v*K); Q = lambda v: int((TS-v)*K)
    cv2.line(H, (0, Q(.27)), (X(5.02), Q(.27)), -1.5, 4); cv2.line(H, (X(5.02), Q(.27)), (X(5.45), Q(.66)), -.9, 3); cv2.line(H, (X(8.52), Q(.40)), (X(9.86), Q(.40)), -1.5, 4)
    for v in (1.7, 8.45): cv2.line(H, (X(v), 0), (X(v), HT), -1.4, 4)
    cv2.line(H, (X(9.90), 0), (X(9.90), HT), -2.2, 7)
    for x in np.arange(.4, 9.8, .62): [cv2.circle(H, (X(x), Q(q)), 3, .9, -1, cv2.LINE_AA) for q in ((.16, .50) if x < 5 else (.10, .54))]
    st, m = ruido(HT, N, 4, 60, 53), ruido(HT, N, 60, 25, 51); d = np.clip(.03+.015*m+.02*st+.10*np.clip((T-.45)/.3, 0, 1), 0, .4); c = mix(c, SU, d)*(1-.4*np.clip(-H, 0, 1))[..., None]
    im = Image.fromarray(np.uint8(np.clip(c, 0, 255))).resize((N*E, HT*E), Image.BICUBIC); D = ImageDraw.Draw(im); x, y = 9.62*k, (TS-.56)*k; D.polygon([(x-.14*k, y+.11*k), (x+.14*k, y+.11*k), (x, y-.14*k)], fill=(226, 200, 24), outline=(20, 20, 20)); D.line([(x+.02*k, y-.06*k), (x-.025*k, y+.02*k), (x+.025*k, y+.018*k), (x-.01*k, y+.085*k)], fill=(20, 20, 20), width=int(.02*k))
    sl = slice(TY, TY+HT); col[sl] = np.asarray(im.resize((N, HT), Image.LANCZOS), np.float32); rough[sl] = .33+.6*d; hgt[sl] = H
    # ---- logotipo con su letrero
    gx, gy, gw, gh = LOG; im = Image.new('RGB', (gw*2, gh*2), T_(G)); k2 = 2*K; p = lambda a, z: ((a+3.26)*k2, (LGZ[1]-z)*k2); x, y = p(-3.14, 3.03); marca(im, x, y, 2.40*k2, .87*k2, T_(B)); x, y = p(-1.55, 1.705); cursiva(im, x, y, 2.50*k2, .42*k2, T_(B), 'Mercancías')
    z = LGZ[1]-(np.arange(gh)+.5)/K; d = suciedad(np.repeat(z[:, None], gw, 1).astype(np.float32), 7); f = ruido(gh, gw, 4, 4, 63); sl = (slice(gy, gy+gh), slice(gx, gx+gw)); col[sl] = mix(np.asarray(im.resize((gw, gh), Image.LANCZOS), np.float32), SU, d)*(1+.008*f)[..., None]; rough[sl] = .36+.5*d; hgt[sl] = 0
    # ---- testero, desarrollado por el eje
    x = (np.arange(FW)+.5)/K-FXW; s = FS-(np.arange(FH)+.5)/K; X_, S_ = np.meshgrid(x.astype(np.float32), s.astype(np.float32)); AX = np.abs(X_); st = ruido(FH, FW, 3, 60, 41); m = ruido(FH, FW, 45, 45, 42)
    c = np.broadcast_to(P_['plata'], X_.shape+(3,)); c = mix(c, M, aa(s_de(1.84)-S_)); c = mix(c, P_['bastidor'], np.minimum(aa(S_-s_de(2.33)), aa(s_de(2.69)-S_))); c = mix(c, P_['bastidor']*1.25, aa(S_-s_de(3.70))); d = np.clip(.02+.012*m+.012*st, 0, .3); c = np.array(mix(c, SU, d)); H = np.zeros((FH, FW), np.float32)
    im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); dr = ImageDraw.Draw(im); r_ = np.random.default_rng(3); [dr.ellipse((a-t, b-t, a+t, b+t), fill=(96, 82, 66)) for a, b, t in zip(r_.uniform(0, FW, 240), r_.uniform(.12*FH, .93*FH, 240), r_.choice([.5, .8, 1.1], 240))]          # mosquitos
    g = im.resize((FW*E, FH*E), Image.BICUBIC); D = ImageDraw.Draw(g); q = lambda x, z: ((x+FXW)*k, (FS-s_de(z))*k); x, y = q(-.33, 2.268); marca(g, x, y, .66*k, .185*k, T_(B))
    D.polygon([q(-.60, 1.74), q(.60, 1.74), q(.69, 2.035), q(-.69, 2.035)], fill=(26, 27, 29))          # rejilla de panal con la placa en medio
    for i, z in enumerate(np.arange(1.752, 2.03, .019)):
        w = .60+(z-1.74)*.305
        for x in np.arange(-.72+(i % 2)*.011, .72, .022):
            if abs(x) < w-.008: a, b = q(x, z); D.ellipse((a-.0068*k, b-.0065*k, a+.0068*k, b+.0065*k), fill=(8, 8, 9), outline=(74, 78, 82))
    D.polygon([q(-.42, 1.80), q(.42, 1.80), q(.47, 2.03), q(-.47, 2.03)], fill=T_(P_['bastidor']*1.12)); [D.rectangle((*q(s_*.36-.055, 1.715), *q(s_*.36+.055, 1.665)), fill=(24, 12, 24)) for s_ in (1, -1)]
    D.polygon([q(-.265, 3.735), q(.265, 3.735), q(.215, 3.94), q(-.215, 3.94)], fill=(12, 15, 22)); [D.text(q(0, z), t, font=f_(.066), fill=(236, 188, 90), anchor='mm') for z, t in ((3.865, 'MERCANCÍAS'), (3.80, 'PAJARES'))]          # cartel de destino
    sl = (slice(FY0, FY0+FH), slice(FX0, FX0+FW)); col[sl] = np.asarray(g.resize((FW, FH), Image.LANCZOS), np.float32); rough[sl] = .36+.03*m+.3*d+.42*(S_ > s_de(3.70)); hgt[sl] = H
    # ---- paleta y piezas sueltas
    for i, n in enumerate(names): hx, r_, m_ = PAL[n]; q = (slice(PY+(i//14)*PC, PY+(i//14+1)*PC), slice(PX+(i % 14)*PC, PX+(i % 14+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_; hgt[q] = 0
    def zona(R, c, r_, h=0.): gx, gy, gw, gh = R; q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = c; rough[q] = r_; hgt[q] = h
    mal = lambda R: np.meshgrid(np.arange(R[2]), np.arange(R[3]))
    X2, Y2 = mal(REJ); b = (X2 % 10 < 3) | (Y2 % 10 < 3); zona(REJ, np.where(b[..., None], rgb('#7d8488'), rgb('#22262a')), .5, b*2.)          # malla de la caja del techo
    X2, Y2 = mal(LAM); t = (Y2*13/LAM[3]) % 1; lam = np.clip(t*1.5, 0, 1)*(t < .74); zona(LAM, rgb('#34373a')*(.18+.8*lam)[..., None], .7, 4*lam)
    X2, Y2 = mal(FIL); t = (X2*36/FIL[2]) % 1; b = np.min([np.abs(Y2-FIL[3]*v) for v in (.25, .5, .75)], 0) < 5; lam = np.clip(np.sin(t*np.pi), 0, 1); zona(FIL, np.where(b[..., None], rgb('#c9ccce'), rgb('#d5d7d6')*(.42+.58*lam)[..., None]), .6, np.where(b, 4, 3*lam))          # filtro claro del costado +X
    X2, Y2 = mal(LAR); t = (Y2*52/LAR[3]) % 1; b = np.min([np.abs(Y2-LAR[3]*v) for v in (.25, .5, .75)], 0) < 5; lam = np.clip(t*1.4, 0, 1)*(t < .8); zona(LAR, np.where(b[..., None], rgb('#4c5357'), rgb('#4c5458')*(.42+.62*lam)[..., None]), .6, np.where(b, 4, 3*lam))          # rejillas del costado -X
    c = np.full((FAR[3], FAR[2], 3), 12, np.uint8)
    for x0 in (26, 118):                                                # dos opticas de cuatro diodos
        c[20:100, x0:x0+72] = 176
        for i in range(4): p = (x0+20+32*(i % 2), 38+44*(i//2)); cv2.circle(c, p, 12, (238, 242, 246), -1, cv2.LINE_AA); cv2.circle(c, p, 12, (90, 94, 98), 2, cv2.LINE_AA)
    zona(FAR, c.astype(np.float32), .2); X2, Y2 = mal(PEL); b = ((X2+Y2) % 14 < 4); zona(PEL, np.where(b[..., None], rgb('#54585c'), rgb('#2c2f32')), .7, b*2.)
    gx, gy, gw, gh = PAN; im = Image.new('RGB', (gw, gh), T_(P_['mesa'])); dr = ImageDraw.Draw(im); [dr.rectangle(q, fill=(16, 26, 40), outline=(90, 94, 96), width=3) for q in ((12, 16, 100, 84), (108, 16, 196, 84), (204, 16, 288, 84))]; [dr.ellipse((20+24*i, 108, 34+24*i, 122), fill=((190, 40, 30), (214, 170, 40), (60, 130, 70), (225, 225, 215))[i % 4]) for i in range(11)]; dr.rectangle((20, 140, 280, 166), fill=(30, 31, 32)); zona(PAN, np.asarray(im, np.float32), .4)
    for k_, (t, _, ct, cf) in ROTULOS.items():
        gx, gy, gw, gh = RECT[k_]; e = 4; im = Image.new('RGB', (gw*e, gh*e), T_(mix(P_[cf][None], SU, np.array([.018]))[0])); ImageDraw.Draw(im).text((gw*e/2, gh*e/2), t, font=fuente(k_, gh*e*.86), fill=T_(P_[ct]), anchor='mm')
        q = np.pad(np.asarray(im.resize((gw, gh), Image.LANCZOS), np.float32), ((2, 2), (2, 2), (0, 0)), mode='edge'); sl = (slice(gy-2, gy+gh+2), slice(gx-2, gx+gw+2)); col[sl] = q; rough[sl] = .4; hgt[sl] = 0
    # ---- guardar
    hb = cv2.GaussianBlur(hgt, (0, 0), .8); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.6, b*1.6, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(SAL+'/T_256_Color.png', np.uint8(np.clip(col+rng.normal(0, .8, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_256_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1])
    cv2.imwrite(SAL+'/T_256_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (2048, 2048), interpolation=cv2.INTER_AREA)*255))
if __name__ == '__main__': main()
