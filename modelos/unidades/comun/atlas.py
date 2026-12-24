"""Atlas de texturas para unidades modernas: color, normales y rugosidad/metal en una sola hoja por tren.
El costado se pinta una vez, como una tira corta que se refleja a lo largo del coche, porque las franjas son horizontales; lo que cambia de un coche a otro va en rotulos o piezas sueltas.
El morro tiene su propia zona: cada pixel conoce su punto (x, d, z), asi que se pinta con una funcion del espacio."""
import os, math, importlib.util, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); LB = '/usr/share/fonts/truetype/liberation/Liberation'
rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32) if isinstance(h, str) else np.float32(h)
mix = lambda a, b, m: a*(1-np.asarray(m)[..., None])+b*np.asarray(m)[..., None]
T_ = lambda c: tuple(int(v) for v in np.round(np.clip(c, 0, 255)))
PAL = {  # nombre: (hex, rugosidad, metal); cada tren puede cambiar o anadir los suyos
 'blanco':('#e4e3de',.30,0),'negro':('#101112',.75,0),'visor':('#2c3034',.45,0),'faldon':('#45474a',.6,0),'techo':('#a2a9af',.55,0),'gris':('#969ba1',.35,0),'franja':('#6b1d4b',.30,0),'azul':('#3a3d3f',.6,0),'carena':('#a8b0b7',.4,.05),
 'bastidor':('#5c5f60',.7,.2),'acero':('#85888a',.38,.9),'pulido':('#c3c5c6',.2,1),'rueda':('#38302b',.72,.25),'disco':('#6d6a66',.35,.8),'muelle':('#4a4742',.6,.3),'goma':('#161718',.85,0),'alu':('#a9adaf',.36,.6),'oxido':('#4d3024',.8,.1),
 'aislador':('#8c2f24',.25,0),'carbon':('#1c1c1d',.5,.2),'hierro':('#5d5a55',.6,.4),'cofre':('#474b4d',.7,.1),'chapa':('#857e74',.7,.1),'lama':('#8f8d88',.5,.2),'interior':('#d9d6cc',.65,0),'suelo':('#4b4e58',.85,0),'mesa':('#2c3033',.6,0),
 'asiento':('#3c4a78',.85,0),'asiento1':('#5a2f49',.8,0),'cabecero':('#d2cdc0',.7,0),'barra':('#9a9da0',.3,.8),'madera':('#a3754a',.5,0),'optica':('#cdd2d4',.12,.9),'optroja':('#a51a16',.15,.05),'cable':('#0f1011',.6,0),'polvo':('#4a4239',.85,.1),
 'vidrio':('#14191c',.08,0),'amarillo':('#e2b13a',.5,0),'rojo':('#5a6066',.5,.3),'rojo_p':('#a3221d',.4,0),'forro':('#8d8c88',.7,0),'ocre':('#d09a36',.4,0),'amort':('#7d878c',.4,.2),'inox':('#c4c7c8',.28,.9),'mampara':('#c9ccca',.35,0),'verde':('#2f8f5a',.4,0)}          # 'rojo' es el color de los brazos en el pantografo de la 269
def ruido(h, w, sx, sy, seed):
    q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32); a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
def texto(im, x, base, t, alto, fill, an=1., b='Sans-Bold', centro=False):
    """alto: el de las mayusculas, en px"""
    f = ImageFont.truetype(f'{LB}{b}.ttf', max(6, int(alto*1.45))); w = int(f.getlength(t))+10; m = Image.new('L', (w, int(alto*2.6)), 0); ImageDraw.Draw(m).text((2, alto*1.7), t, font=f, fill=255, anchor='ls'); m = m.resize((max(1, int(w*an)), m.height), Image.LANCZOS)
    im.paste(Image.new('RGB', m.size, T_(rgb(fill))), (int(x-m.width/2 if centro else x), int(base-alto*1.7)), m); return m.width
def poli(im, P, fill, q=4):
    P = np.float32(P); a = np.floor(P.min(0)).astype(int)-2; b = np.ceil(P.max(0)).astype(int)+2; s = (int(b[0]-a[0]), int(b[1]-a[1])); m = np.zeros((s[1]*q, s[0]*q), np.uint8); cv2.fillPoly(m, [np.int32((P-a)*q)], 255); im.paste(Image.new('RGB', s, T_(rgb(fill))), (int(a[0]), int(a[1])), Image.fromarray(cv2.resize(m, s, interpolation=cv2.INTER_AREA)))
_logo = []
def renfe(im, x, y, w, h, fill):
    """logotipo de 2005, el dibujado para la 252, dentro del rectangulo (x, y, w, h) en px"""
    if not _logo:
        sp = importlib.util.spec_from_file_location('t252', AQUI+'/../../locomotoras/renfe_252/fuente/texturas.py'); t = importlib.util.module_from_spec(sp); sp.loader.exec_module(t); q = 240; i = Image.new('RGB', (int(4.4*q), 3*q), (0, 0, 0)); t.pon_renfe(i, .1*q, 2*q, q, q, (255, 255, 255)); m = np.asarray(i)[..., 0]; a, b = np.nonzero(m.max(1) > 127)[0], np.nonzero(m.max(0) > 127)[0]; _logo.append(m[a[0]:a[-1]+1, b[0]:b[-1]+1])
    im.paste(Image.new('RGB', (int(w), int(h)), T_(rgb(fill))), (int(x), int(y)), Image.fromarray(cv2.resize(_logo[0], (int(w), int(h)), interpolation=cv2.INTER_AREA)))
LOGO_AN = 2.54                                       # ancho del logotipo entre su alto
class Atlas:
    """bandas: [(z0, z1, color)] sobre el color base del costado. lados: {nombre: bandas}, otros dibujos del costado; un coche elige el suyo con lado='#lado_nombre'. lineas: [(z, px, relieve)]. zonas: {nombre: (ancho_px, alto_px, funcion(atlas, w, h) -> color, rugosidad, relieve, metal)}.
    rotulos: {nombre: (ancho_m, alto_m, fondo, px por metro, funcion(im, D, e))}, con fondo como nombre de la paleta o altura z del costado de la que toma el tono"""
    N = 4096; PC, PN = 64, 17
    def __init__(s, base, sal, bandas, rotulos, pal=None, base_lado='blanco', z=(.30, 3.0), largo=6.7, K=420, KT=300, des=1.75, techo='techo', limpio=None, lineas=(), zonas=None, mugre=1., mugre_techo=1., lados=None):
        s.base, s.sal, s.bandas, s.pal, s.bl, s.Z0, s.Z1, s.LG, s.K, s.KT, s.ct, s.limpio, s.lineas, s.zonas, s.mugre, s.mt = base, sal, bandas, {**PAL, **(pal or {})}, base_lado, z[0], z[1], largo, K, KT, techo, limpio, lineas, zonas or {}, mugre, mugre_techo; s.rot = rotulos; s.lados = {'#lado': bandas, **{'#lado_'+k: b for k, b in (lados or {}).items()}}; s.names = list(s.pal); s.C = {k: rgb(v[0]) for k, v in s.pal.items()}
        R = {**{k: (int(largo*K), int((z[1]-z[0])*K)) for k in s.lados}, '#techo': (int(largo*KT), int(des*KT)), '#pal': (s.PN*s.PC, -(-len(s.names)//s.PN)*s.PC), **{'#'+k: (w, h) for k, (w, h, _) in s.zonas.items()}, **{k: (int(w*q), int(h*q)) for k, (w, h, _, q, _) in rotulos.items()}}; s.RECT = {}; hu = [[0, 0, s.N, s.N]]
        for k, (w, h) in sorted(R.items(), key=lambda q: (-q[1][1], -q[1][0])):          # huecos libres: se toma el mas bajo en que cabe
            c = [i for i in hu if i[2] >= w+4 and i[3] >= h+4]; assert c, f'{k} no cabe en el atlas'; i = min(c, key=lambda i: (i[1]+h, i[0])); hu.remove(i); x, y, W, H = i; s.RECT[k] = (x, y, w, h); hu += [[x+w+4, y, W-w-4, h+4], [x, y+h+4, W, H-h-4]]
        s.L, s.T, s.P = (s.RECT[k] for k in ('#lado', '#techo', '#pal')); s.ROT = (0, 0)
    def sw(s, n): i = s.names.index(n); return ((s.P[0]+(i % s.PN)*s.PC+s.PC/2)/s.N, 1-(s.P[1]+(i//s.PN)*s.PC+s.PC/2)/s.N)
    def uv_coche(s, a, z): R = s.L; return ((R[0]+2+np.clip(abs(a)*s.K, 0, R[2]-5))/s.N, 1-(R[1]+np.clip((s.Z1-z)*s.K, 1, R[3]-2))/s.N)
    def uv_techo(s, a, t, *_): R = s.T; return ((R[0]+2+np.clip(abs(a)*s.KT, 0, R[2]-5))/s.N, 1-(R[1]+2+np.clip(t*s.KT, 0, R[3]-5))/s.N)
    def uv_rect(s, R, a, b): return ((R[0]+2+a*(R[2]-4))/s.N, 1-(R[1]+2+(1-b)*(R[3]-4))/s.N)
    def uv_zona(s, k, a, b): R = s.RECT['#'+k]; return ((R[0]+1.5+a*(R[2]-3))/s.N, 1-(R[1]+1.5+b*(R[3]-3))/s.N)
    ancho = lambda s, k: s.rot[k][0]; alto = lambda s, k: s.rot[k][1]
    def es_rotulo(s, u, v): x, y = u*s.N, (1-v)*s.N; return any(R[0] <= x <= R[0]+R[2] and R[1] <= y <= R[1]+R[3] for k, R in s.RECT.items() if k[0] != '#')
    def pintar(s):
        N, K, C = s.N, s.K, s.C; os.makedirs(s.sal, exist_ok=True); rng = np.random.default_rng(4); s.SU = SU = rgb('#5b5144'); col = np.zeros((N, N, 3), np.float32)+C[s.bl]; rough = np.full((N, N), .5, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32)
        def pon(R, c, r, h=0., m=0.): q = (slice(R[1], R[1]+c.shape[0]), slice(R[0], R[0]+c.shape[1])); col[q] = c; rough[q] = np.clip(r, .05, 1); hgt[q] = h; metal[q] = m
        w, h = s.L[2:]; A, Z = np.meshgrid(((np.arange(w)-1.5)/K).astype(np.float32), (s.Z1-(np.arange(h)+.5)/K).astype(np.float32)); aa = lambda v: np.clip(v*K+.5, 0, 1); st, n, f = ruido(h, w, 3, 80, 81), ruido(h, w, 60, 40, 82), ruido(h, w, 4, 4, 83); H = np.zeros(Z.shape, np.float32); c = np.broadcast_to(C[s.bl], Z.shape+(3,)).copy()
        for kl, ba in s.lados.items():
            H[:] = 0; c = np.broadcast_to(C[s.bl], Z.shape+(3,)).copy()
            for a, b, k in ba: c = mix(c, C[k], np.minimum(aa(Z-a), aa(b-Z)))
            for z, g, v in s.lineas: cv2.line(H, (0, int((s.Z1-z)*K)), (w, int((s.Z1-z)*K)), v, g, cv2.LINE_AA)
            c = c*(1-.55*np.clip(-H, 0, 1))[..., None]; d = np.clip(.016+.010*n+.011*st+.18*np.clip((1.05-Z)/.6, 0, 1)**1.5*(1+.35*n), 0, .5)*s.mugre; c = mix(c, SU, d)*(1+.006*f)[..., None]; pon(s.RECT[kl], c, s.pal[s.bl][1]+.03*n+.25*d, H)
        w, h = s.T[2:]; A, S = np.meshgrid((np.arange(w)+.5)/s.KT, (np.arange(h)+.5)/s.KT); n, f, st = ruido(h, w, 60, 25, 51), ruido(h, w, 4, 4, 53), ruido(h, w, 4, 60, 55); H = np.zeros((h, w), np.float32); c = np.broadcast_to(C[s.ct], A.shape+(3,)).copy(); [cv2.line(H, (int(a*s.KT), 0), (int(a*s.KT), h), -1.2, 2) for a in (2.2, 4.4)]
        if s.limpio: q = np.clip((S-s.limpio[0])*s.KT*.25, 0, 1); c = mix(c, C[s.limpio[1]], q)          # el borde del techo, del color del costado
        c = mix(c, rgb('#3d3a35'), np.clip(.09+.06*n+.02*f+.04*st, 0, .6)*np.clip(1.6-S, .1, 1)*s.mt)*(1-.3*np.clip(-H, 0, 1))[..., None]; pon(s.T, c, .55+.04*n, H+.08*f)
        for i, k in enumerate(s.names):
            hx, r_, m_ = s.pal[k]; q = (slice(s.P[1]+(i//s.PN)*s.PC, s.P[1]+(i//s.PN+1)*s.PC), slice(s.P[0]+(i % s.PN)*s.PC, s.P[0]+(i % s.PN+1)*s.PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_; hgt[q] = 0
            if k in {s.bl, s.ct, 'faldon', *(b[2] for q in s.lados.values() for b in q)}: col[q] = col[q]*(1-.025*s.mugre)+SU*.025*s.mugre          # la pintura suelta, algo sucia, como el costado
        for k, (w, h, fn) in s.zonas.items(): pon(s.RECT['#'+k], *fn(s, w, h))
        for k, (w, h, fo, e, fn) in s.rot.items():
            gx, gy, gw, gh = s.RECT[k]
            if isinstance(fo, str): t = C[fo]*(1-.025*s.mugre)+SU*.025*s.mugre
            else: y = s.L[1]+int((s.Z1-fo)*K); t = np.median(col[y-12:y+12, s.L[0]+300:s.L[0]+1500].reshape(-1, 3), axis=0)
            im = Image.new('RGB', (gw, gh), T_(t)); fn(im, ImageDraw.Draw(im), e); pon((gx, gy), np.asarray(im, np.float32), np.full((gh, gw), .30))
        hb = cv2.GaussianBlur(hgt, (0, 0), .8); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.6, b*1.6, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
        cv2.imwrite(f'{s.sal}/{s.base}_Color.png', np.uint8(np.clip(col+rng.normal(0, .6, (N, N, 1)), 0, 255))[..., ::-1]); cv2.imwrite(f'{s.sal}/{s.base}_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1])
        cv2.imwrite(f'{s.sal}/{s.base}_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (N//2, N//2), interpolation=cv2.INTER_AREA)*255))
