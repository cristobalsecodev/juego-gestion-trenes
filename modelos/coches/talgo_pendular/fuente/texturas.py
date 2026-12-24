"""Atlas 4096 de los coches Talgo Pendular, comun a todos (color, normales y rugosidad/metal), con la decoracion azul y crema de origen.
El costado se pinta una vez, por distancia a la mitad del coche y altura, y se refleja: las franjas son iguales en todos. Lo que cambia de un coche a otro va en rotulos sueltos."""
import os, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True); BASE = 'T_Talgo'
YO, ZT, ZK, DC, YC = 0., 3.34, 3.83, 12., 0.         # solo los piden al cargarse los modelos de los que se toman piezas
# ---- alturas de la pintura, medidas en las fotos (ver README)
ALTA, MEDIA, BAJA = (2.37, 2.90), (1.555, 1.745), (1.02, 1.23)          # banda crema bajo el techo, franja corta entre ventanas y franja baja
# ---- reparto del atlas
N = 4096; K = 420; Z0, Z1 = .50, 2.97; RL = (0, 0, int(6.70*K), int((Z1-Z0)*K))          # costado
KT = 300; RT_ = (0, RL[3]+6, int(6.70*KT), int(1.66*KT))                 # techo: desarrollo desde la linea central
KF = 420; FZ0, FZ1 = .28, 3.42; RF = (RL[2]+6, 0, int(1.52*KF)*2-60, int((FZ1-FZ0)*KF))          # testero, entero
PX, PY, PC, PN = 0, RT_[1]+RT_[3]+6, 64, 17           # paleta
ROT = (0, PY+3*PC+8)                                  # rotulos
PAL = {  # nombre: (hex, rugosidad, metal)
 'azul':('#23344b',.36,0),'crema':('#ddd3b6',.38,0),'blanco':('#dcdad0',.35,0),'negro':('#101112',.75,0),'visor':('#26292d',.5,0),'faldon':('#1b2532',.55,0),'techo':('#263750',.5,0),'gris':('#8c9094',.4,.1),'carena':('#23344b',.4,0),
 'bastidor':('#4a4d50',.7,.2),'acero':('#85888a',.38,.9),'pulido':('#c3c5c6',.2,1),'rueda':('#38302b',.72,.25),'disco':('#6d6a66',.35,.8),'muelle':('#34373a',.5,.3),'goma':('#161718',.85,0),'alu':('#b4b7b8',.32,.8),'oxido':('#4d3024',.8,.1),
 'aislador':('#8c2f24',.25,0),'hierro':('#4d4a45',.6,.4),'cofre':('#393c3f',.7,.1),'interior':('#bdb9ab',.65,0),'suelo':('#5d4b3f',.9,0),'mesa':('#3a332c',.6,0),'asiento':('#33473a',.88,0),'asiento1':('#6b3b2c',.88,0),'cabecero':('#ddd6c2',.75,0),
 'barra':('#9a9da0',.3,.8),'madera':('#8a5f3c',.5,0),'optica':('#cdd2d4',.12,.9),'optroja':('#a51a16',.15,.05),'cable':('#0f1011',.6,0),'polvo':('#4a4239',.85,.1),'vidrio':('#14191c',.08,0),'amarillo':('#e2b13a',.5,0),'rojo':('#9c2320',.5,0),
 'forro':('#a39c8c',.7,0),'ocre':('#d09a36',.4,0),'amort':('#6f787d',.4,.2),'inox':('#c4c7c8',.28,.9),'cortina':('#cdbf9c',.9,0),'lama':('#141a22',.6,.1),'uso':('#6b665c',.7,.1)}
names = list(PAL)
def sw(n): i = names.index(n); return ((PX+(i % PN)*PC+PC/2)/N, 1-(PY+(i//PN)*PC+PC/2)/N)
def uv_coche(a, z): return ((RL[0]+2+np.clip(abs(a)*K, 0, RL[2]-5))/N, 1-(RL[1]+np.clip((Z1-z)*K, 1, RL[3]-2))/N)
def uv_techo(a, s, *_): return ((RT_[0]+2+np.clip(abs(a)*KT, 0, RT_[2]-5))/N, 1-(RT_[1]+2+np.clip(s*KT, 0, RT_[3]-5))/N)
def uv_frente(x, z): return ((RF[0]+RF[2]/2+np.clip(x*KF, -RF[2]/2+2, RF[2]/2-2))/N, 1-(RF[1]+np.clip((FZ1-z)*KF, 1, RF[3]-2))/N)          # x: hacia la derecha de quien mira
def uv_rect(R, a, b): return ((R[0]+2+a*(R[2]-4))/N, 1-(R[1]+2+(1-b)*(R[3]-4))/N)
# ---- rotulos: clave -> (ancho, alto, clase, fondo, px por metro)
NUM = {'E': 'TB4z-10', 'T': 'T4z-27', 'P': 'TA4z-9', 'C': 'TR4z-6', 'G': 'TG4z-12'}          # matriculas de los setenta y ochenta; solo la primera esta tomada de una foto
ROTULOS = {'talgo': (.62, .50, 'talgo', 'azul', 520), 'renfe': (.78, .17, 'renfe', 'azul', 520), 'simbolo': (.36, .34, 'simbolo', 'bajo', 480), 'cabo_r': (.24, MEDIA[1]-MEDIA[0], 'cabo_r', 'azul', 520), 'cabo_t': (.24, MEDIA[1]-MEDIA[0], 'cabo_t', 'azul', 520), 'n1': (.20, .20, 'n1', 'azul', 520), 'n2': (.20, .20, 'n2', 'azul', 520),
           'bar': (.76, .16, 'bar', 'azul', 520), 'tara': (.62, .22, 'tara', 'bajo', 520), 'gato': (.10, .10, 'gato', 'bajo', 480), 'aviso': (.14, .13, 'aviso', 'azul', 480), 'mando': (.09, .16, 'mando', 'azul', 520), 'panel': (.44, .10, 'panel', 'azul', 520), **{'m_'+k: (.62, .13, 'm_'+k, 'azul', 520) for k in NUM}}
def _colocar():
    R = {}; x, y, fila = *ROT, 0
    for k, (w, h, _, _, q) in ROTULOS.items():
        w, h = int(w*q), int(h*q)
        if x+w > 2040: x = ROT[0]; y += fila+6; fila = 0
        R[k] = (x, y, w, h); x += w+6; fila = max(fila, h)
    assert y+fila < N, 'los rotulos no caben'; return R
RECT = _colocar(); ancho = lambda k: ROTULOS[k][0]; alto = lambda k: ROTULOS[k][1]
assert RF[0]+RF[2] <= N and len(PAL) <= 3*PN

# ================= PINTURA =================
rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32); C_ = {k: rgb(v[0]) for k, v in PAL.items()}; T_ = lambda c: tuple(int(v) for v in c)
mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]
LB = '/usr/share/fonts/truetype/liberation/Liberation'
def texto(im, x, base, t, alto_, fill, an=1., b='Sans-Bold', centro=False):
    """alto_: alto de las mayusculas, en px"""
    f = ImageFont.truetype(f'{LB}{b}.ttf', max(6, int(alto_*1.45))); w = int(f.getlength(t))+10; m = Image.new('L', (w, int(alto_*2.4)), 0); ImageDraw.Draw(m).text((2, alto_*1.7), t, font=f, fill=255, anchor='ls'); m = m.resize((max(1, int(w*an)), m.height), Image.LANCZOS)
    im.paste(Image.new('RGB', m.size, T_(fill)), (int(x-m.width/2 if centro else x), int(base-alto_*1.7)), m); return m.width
def poli(im, P, fill, q=4):
    P = np.float32(P); a = np.floor(P.min(0)).astype(int)-2; b = np.ceil(P.max(0)).astype(int)+2; m = np.zeros(((b[1]-a[1])*q, (b[0]-a[0])*q), np.uint8); cv2.fillPoly(m, [np.int32((P-a)*q)], 255); im.paste(Image.new('RGB', (int(b[0]-a[0]), int(b[1]-a[1])), T_(fill)), (int(a[0]), int(a[1])), Image.fromarray(cv2.resize(m, (int(b[0]-a[0]), int(b[1]-a[1])), interpolation=cv2.INTER_AREA)))
def simbolo(im, x, y, a, fill):
    """las dos flechas enfrentadas de la Renfe de los ochenta, a = ancho en px"""
    for s in (1, -1): poli(im, [(x+s*a*u, y+s*a*v) for u, v in ((-.52, -.035), (-.47, -.215), (-.14, -.215), (-.30, -.42), (-.09, -.50), (.52, -.035))], fill)
def pendulo(im, x, y, r, fill, fondo):
    """emblema del Pendular: un disco con una caja que se inclina entre dos lineas"""
    ImageDraw.Draw(im).ellipse((x-r, y-r, x+r, y+r), fill=T_(fill))
    for s in (-1, 0, 1): poli(im, [(x+s*r*.12-r*.07, y-r*.62), (x+s*r*.12+r*.07, y-r*.62), (x+s*r*.48+r*.09, y+r*.60), (x+s*r*.48-r*.09, y+r*.60)], fondo)
def talgo(im, x, base, ancho_, fill):
    """rotulo 'Talgo' a pluma, inclinado y cuesta arriba, como el de la 354"""
    q = 6; w = int(ancho_*1.25*q); m = np.zeros((int(ancho_*1.1*q), w), np.uint8); e = ancho_*q/5.0
    def tr(P, g): p = np.float32([((X+.36*(Y+.2))*e+e*.5, m.shape[0]-(Y+.42*X+1.35)*e) for X, Y in P]); [cv2.line(m, tuple(int(v) for v in a*16), tuple(int(v) for v in b*16), 255, max(1, int(e*g_*1.3)), cv2.LINE_AA, 4) for a, b, g_ in zip(p, p[1:], g if hasattr(g, '__len__') else [g]*len(p))]
    arc = lambda cx, cy, rx, ry, a0, a1, n=12: [(cx+rx*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+ry*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
    tr([(-.25, 1.18), (0, 1.42), (.6, 1.40), (1.25, 1.34), (1.75, 1.52)], [.07, .12, .13, .09]); tr([(.62, 1.40), (.52, .7), (.40, -.02), (.18, -.25)], [.17, .19, .12]); tr(arc(1.42, .33, .30, .34, 50, 340), .11); tr([(1.70, .66), (1.68, .10), (1.80, 0), (2.02, .20)], [.13, .12, .08])
    tr([(2.02, .20), (2.36, 1.15), (2.30, 1.42), (2.14, 1.20), (2.10, .20), (2.22, 0), (2.44, .20)], [.08, .08, .08, .13, .13, .08]); tr(arc(2.80, .33, .28, .33, 50, 345), .11); tr([(3.06, .66), (3.02, -.35), (2.80, -.72), (2.45, -.66), (2.62, -.40), (3.30, .15)], [.13, .13, .10, .07, .07]); tr(arc(3.70, .33, .30, .34, 0, 360, 18), .12); tr([(3.72, .67), (3.95, .55), (4.20, .64)], .07)
    m = cv2.resize(m, (m.shape[1]//q, m.shape[0]//q), interpolation=cv2.INTER_AREA); r = np.where(m.max(1) > 40)[0]; m = m[r[0]:r[-1]+1]; im.paste(Image.new('RGB', m.shape[::-1], T_(fill)), (int(x), int(base-m.shape[0])), Image.fromarray(m))

def main():
    rng = np.random.default_rng(4); SU = rgb('#5a4c3a'); AZ, CR = C_['azul'], C_['crema']; col = np.zeros((N, N, 3), np.float32)+AZ; rough = np.full((N, N), .5, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32)
    def ruido(h, w, sx, sy, seed):
        q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32); a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    def pon(R, c, r, h=0., m=0.): s = (slice(R[1], R[1]+c.shape[0]), slice(R[0], R[0]+c.shape[1])); col[s] = c; rough[s] = np.clip(r, .05, 1); hgt[s] = h; metal[s] = m
    # ---- costado
    w, h = RL[2:]; A, Z = np.meshgrid(((np.arange(w)-1.5)/K).astype(np.float32), (Z1-(np.arange(h)+.5)/K).astype(np.float32)); aa = lambda v: np.clip(v*K+.5, 0, 1); st, n, f = ruido(h, w, 3, 90, 81), ruido(h, w, 70, 45, 82), ruido(h, w, 4, 4, 83); H = np.zeros(Z.shape, np.float32)
    m = np.maximum(np.minimum(aa(Z-ALTA[0]), aa(ALTA[1]-Z)), np.minimum(aa(Z-BAJA[0]), aa(BAJA[1]-Z))); c = mix(np.broadcast_to(AZ, Z.shape+(3,)), CR, m); y = lambda z: int((Z1-z)*K)
    for z, g, v in ((.955, 2, -1.), (2.925, 3, -1.2), (.70, 2, -.5)): cv2.line(H, (0, y(z)), (w, y(z)), v, g, cv2.LINE_AA)          # solera, canal del techo y pliegue del bajo
    for a in np.arange(.55, 6.7, 1.10): cv2.line(H, (int(a*K), y(.95)), (int(a*K), y(.50)), -.8, 2, cv2.LINE_AA)          # registros del bajo
    for a in np.arange(.15, 6.7, .30): cv2.circle(H, (int(a*K), y(.985)), 2, .7, -1, cv2.LINE_AA)
    c = c*(1-.45*np.clip(-H, 0, 1))[..., None]; d = np.clip(.020+.016*n+.016*st+.16*np.clip((1.05-Z)/.5, 0, 1)**1.4*(1+.35*st)+.05*np.clip((Z-2.75)/.2, 0, 1)*(1+st), 0, .5)*(.55+.45*m+.5*(Z < 1)); c = mix(c, SU, d)*(1+.010*f)[..., None]; pon(RL, c, .33+.02*n+.28*d, H+.09*n)
    # ---- techo: chapas largas soldadas, con el borde mas limpio
    w, h = RT_[2:]; A, S = np.meshgrid((np.arange(w)+.5)/KT, (np.arange(h)+.5)/KT); n, f, st = ruido(h, w, 60, 25, 51), ruido(h, w, 4, 4, 53), ruido(h, w, 4, 60, 55); H = np.zeros((h, w), np.float32)
    for s in np.arange(.22, 1.35, .22): cv2.line(H, (0, int(s*KT)), (w, int(s*KT)), 1.2, 4, cv2.LINE_AA)
    for a in (2.2, 4.4): cv2.line(H, (int(a*KT), 0), (int(a*KT), h), -1.2, 2)
    c = mix(np.broadcast_to(C_['techo'], A.shape+(3,)), rgb('#57534b'), np.clip(.30+.12*n+.03*f+.07*st, 0, .7)*np.clip(1.75-S, .15, 1)); c = c*(1-.10*np.clip(-cv2.Sobel(cv2.GaussianBlur(H, (0, 0), 2), cv2.CV_32F, 0, 1, ksize=3), -1, 1))[..., None]; pon(RT_, c, .52+.05*n, H+.08*f)
    # ---- testero: ventanas y puerta son piezas; aqui, los dos recuadros crema con el emblema y las juntas
    w, h = RF[2:]; X, Z = np.meshgrid((np.arange(w)+.5-w/2)/KF, FZ1-(np.arange(h)+.5)/KF); aX = np.abs(X); n, st, f = ruido(h, w, 50, 50, 42), ruido(h, w, 3, 70, 41), ruido(h, w, 3, 3, 43); aa = lambda v: np.clip(v*KF+.5, 0, 1); q = lambda x, z: (int(w/2+x*KF), int((FZ1-z)*KF)); H = np.zeros(X.shape, np.float32)
    m = np.minimum(np.minimum(aa(aX-.47), aa(1.36-aX)), np.minimum(aa(Z-1.24), aa(2.12-Z))); c = mix(np.broadcast_to(AZ, X.shape+(3,)), CR, m); d = np.clip(.035+.022*n+.022*st+.14*np.clip((1.3-Z)/.6, 0, 1)*(1+.4*st)+.10*np.clip((Z-3.1)/.2, 0, 1), 0, .5); c = mix(c, SU, d)
    cv2.line(H, q(-1.45, 1.20), q(1.45, 1.20), -1.2, 3); [cv2.line(H, q(s*1.40, 1.2), q(s*1.36, 3.0), -.8, 2) for s in (1, -1)]; c = c*(1-.5*np.clip(-H, 0, 1))[..., None]; im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); D = ImageDraw.Draw(im)
    for s in (1, -1): a, b = q(s*.92-.25, 1.97); e = .50*KF; D.rounded_rectangle((a, b, a+e, b+e), 22, fill=T_(AZ*.8)); D.rectangle((a+e*.27, b+e*.27, a+e*.73, b+e*.73), fill=T_(CR)); pendulo(im, a+e/2, b+e/2, e*.19, AZ*.8, CR)
    r = np.random.default_rng(3); [D.ellipse((x-t, y_-t, x+t, y_+t), fill=(74, 62, 48)) for x, y_, t in zip(r.uniform(0, w, 200), r.uniform(.05*h, .7*h, 200), r.choice([.7, 1, 1.4], 200))]; pon(RF, np.asarray(im, np.float32), .34+.03*n+.25*d, H)
    # ---- paleta
    for i, k in enumerate(names): hx, r_, m_ = PAL[k]; q = (slice(PY+(i//PN)*PC, PY+(i//PN+1)*PC), slice(PX+(i % PN)*PC, PX+(i % PN+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_; hgt[q] = 0
    tono = {k: col[int((Z1-z)*K)-20:int((Z1-z)*K)+20, 300:900].reshape(-1, 3).mean(0) for k, z in (('azul', 1.8), ('crema', 2.6), ('bajo', .79))}
    for k in ('azul', 'crema'): i = names.index(k); col[PY+(i//PN)*PC:PY+(i//PN+1)*PC, PX+(i % PN)*PC:PX+(i % PN+1)*PC] = tono[k]          # la pintura suelta, del mismo tono que el costado
    # ---- rotulos
    for k, (w, h, cl, fo, e) in ROTULOS.items():
        gx, gy, gw, gh = RECT[k]; im = Image.new('RGB', (gw, gh), T_(np.round(tono[fo]))); D = ImageDraw.Draw(im); LE = T_(CR); T = lambda t, x, y, al, **o: texto(im, x*e, gh-y*e, t, al*e, LE, **o)
        if cl == 'talgo': talgo(im, 0, gh-6, .50*e, LE)
        elif cl == 'renfe': simbolo(im, .085*e, gh/2, .13*e, LE); T('RENFE', .18, .035, .10, b='Sans-Regular', an=1.02)
        elif cl == 'simbolo': simbolo(im, gw/2, gh/2, .32*e, LE)
        elif cl.startswith('cabo'):                      # remate redondo de la franja media, con su emblema
            D.rounded_rectangle((3, 0, gw*2, gh), gh/2, fill=T_(np.round(tono['crema'])));
            if cl == 'cabo_r': simbolo(im, 3+gh/2, gh/2, gh*.62, AZ)
            else: D.ellipse((3+gh*.13, gh*.13, 3+gh*.87, gh*.87), fill=T_(AZ)); pendulo(im, 3+gh/2, gh/2, gh*.30, CR, AZ)
        elif cl in ('n1', 'n2'): T(cl[1]+'ª', .02, .05, .12)
        elif cl == 'bar': T('CAFETERIA', .02, .045, .085, an=.95)
        elif cl[:2] == 'm_': T(NUM[cl[2:]], .02, .03, .075, b='Sans-Regular')
        elif cl == 'tara': [T(t, x, y, .028, b='Sans-Regular') for t, x, y in (('TARA', .02, .165), ('FRENO DE AIRE', .02, .105), ('VEL. MAX.', .02, .045), ('14,5 t', .42, .165), ('KE', .42, .105), ('180 km/h', .42, .045))]; D.rectangle((1, 1, gw-2, gh-2), outline=LE, width=2)
        elif cl == 'gato': D.polygon([(gw*.15, gh*.75), (gw*.85, gh*.75), (gw*.5, gh*.2)], fill=LE); D.rectangle((gw*.1, gh*.82, gw*.9, gh*.9), fill=LE)
        elif cl == 'aviso': D.polygon([(gw*.5, gh*.05), (gw*.95, gh*.92), (gw*.05, gh*.92)], fill=T_(C_['amarillo'])); D.polygon([(gw*.55, gh*.3), (gw*.38, gh*.62), (gw*.5, gh*.62), (gw*.44, gh*.86), (gw*.64, gh*.54), (gw*.52, gh*.54)], fill=(20, 20, 20))
        elif cl == 'mando': D.rounded_rectangle((2, 2, gw-3, gh-3), 8, fill=(30, 32, 34), outline=LE, width=2); D.ellipse((gw*.25, gh*.14, gw*.75, gh*.42), fill=T_(C_['ocre'])); D.ellipse((gw*.25, gh*.56, gw*.75, gh*.84), fill=T_(C_['rojo']))
        else: D.rectangle((0, 0, gw, gh), fill=(14, 15, 16)); T('MADRID', .05, .026, .045)
        pon((gx, gy), np.asarray(im, np.float32), np.full((gh, gw), .34))
    # ---- guardar
    hb = cv2.GaussianBlur(hgt, (0, 0), .8); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.6, b*1.6, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(f'{SAL}/{BASE}_Color.png', np.uint8(np.clip(col+rng.normal(0, .6, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(f'{SAL}/{BASE}_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1])
    cv2.imwrite(f'{SAL}/{BASE}_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (2048, 2048), interpolation=cv2.INTER_AREA)*255))
if __name__ == '__main__': main()
