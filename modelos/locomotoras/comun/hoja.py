"""Hoja de texturas de una locomotora: color, normales y rugosidad/metal en un solo atlas de 4096 px.
A diferencia de la de las unidades (atlas.py), cada costado se pinta entero, de punta a punta, asi que admite juntas, rejillas, franjas que suben y bajan y chorretones donde toca.
Zonas: 'izq' y 'der' (los costados), 'techo' (medio, simetrico), 'morro' y otras que se pidan, la paleta y los rotulos, que van aparte a mas resolucion."""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(AQUI+'/../../..'); sys.path.insert(0, RAIZ+'/modelos/unidades/comun')
from atlas import PAL as PAL_, rgb, mix, T_, ruido, texto, poli, LB          # colores y utiles de dibujo, compartidos con las unidades
PAL = {**PAL_, 'panto':('#8f1f22',.45,.1), 'laton':('#b08a3c',.35,.85), 'cobre':('#9a5a36',.4,.8), 'blanco_p':('#e9e8e2',.4,0), 'faro_int':('#e8e2cf',.15,.6), 'amarillo_p':('#d9b021',.45,0), 'azul_p':('#24549c',.45,0), 'tope':('#3a3b3c',.45,.5), 'biela':('#9a9c9c',.32,.85), 'reja_o':('#232527',.8,.1), 'zapata':('#5a4a40',.85,.2)}

class Lienzo:
    """trozo de atlas en metros: (a, z) con a de izquierda a derecha y z hacia arriba. Lo que se pinta es color, rugosidad, metal y relieve"""
    def __init__(s, w, h, K, a0, z1, base, r=.45, m=0.):
        s.w, s.h, s.K, s.a0, s.z1 = w, h, K, a0, z1; s.c = np.zeros((h, w, 3), np.float32)+rgb(base); s.r = np.full((h, w), r, np.float32); s.m = np.full((h, w), m, np.float32); s.H = np.zeros((h, w), np.float32); s.sucio = np.zeros((h, w), np.float32)
    def px(s, p): return np.array([[(a-s.a0)*s.K, (s.z1-z)*s.K] for a, z in p], np.float32)
    def mascara(s, p):
        """poligono suavizado, de 0 a 1"""
        q = s.px(p); a = np.maximum(np.floor(q.min(0)).astype(int)-2, 0); b = np.minimum(np.ceil(q.max(0)).astype(int)+3, (s.w, s.h))
        if (b <= a).any(): return (slice(0, 0), slice(0, 0)), np.zeros((0, 0), np.float32)
        m = np.zeros(((b[1]-a[1])*4, (b[0]-a[0])*4), np.uint8); cv2.fillPoly(m, [np.int32(np.round((q-a)*4*16))], 255, cv2.LINE_AA, 4); return (slice(a[1], b[1]), slice(a[0], b[0])), cv2.resize(m, (b[0]-a[0], b[1]-a[1]), interpolation=cv2.INTER_AREA).astype(np.float32)/255
    def poli(s, p, color, r=None, m=None, h=None):
        q, k = s.mascara(p); s.c[q] = mix(s.c[q], rgb(color), k)
        for A, v in ((s.r, r), (s.m, m), (s.H, h)):
            if v is not None: A[q] = A[q]*(1-k)+v*k
    def rect(s, a0, a1, z0, z1, color, **o): s.poli([(a0, z0), (a1, z0), (a1, z1), (a0, z1)], color, **o)
    def banda(s, z0, z1, color, **o): s.rect(s.a0-1, s.a0+s.w/s.K+1, z0, z1, color, **o)
    def linea(s, p, px=2, v=-1., cerrada=False): cv2.polylines(s.H, [np.int32(np.round(s.px(p)*16))], cerrada, v, px, cv2.LINE_AA, 4)          # junta de chapa
    def trazo(s, p, ancho, color, cerrada=False):
        m = np.zeros((s.h, s.w), np.uint8); cv2.polylines(m, [np.int32(np.round(s.px(p)*16))], cerrada, 255, max(1, int(round(ancho*s.K))), cv2.LINE_AA, 4); s.c = mix(s.c, rgb(color), m.astype(np.float32)/255)
    def remaches(s, p, q, paso, r=2, v=1.):
        n = max(1, int(np.hypot(q[0]-p[0], q[1]-p[1])/paso)); [cv2.circle(s.H, tuple(int(v_*16) for v_ in s.px([(p[0]+(q[0]-p[0])*i/n, p[1]+(q[1]-p[1])*i/n)])[0]), r*16, v, -1, cv2.LINE_AA, 4) for i in range(n+1)]
    def chorro(s, a0, a1, z, largo, k=.25):
        """suciedad que escurre por debajo de una rejilla o de una ventana"""
        q, m = s.mascara([(a0, z), (a1, z), (a1, z-largo), (a0, z-largo)]); n, w = m.shape
        if n: s.sucio[q] += m*k*np.linspace(1, 0, n)[:, None]*(.6+.5*np.clip(ruido(n, w, 3, max(n, 9), int(a0*97) % 999), -1, 1))
    def texto(s, a, z, t, alto, color, **o):
        im = Image.fromarray(np.uint8(np.clip(s.c, 0, 255))); p = s.px([(a, z)])[0]; texto(im, p[0], p[1], t, alto*s.K, color, **o); s.c = np.asarray(im, np.float32).copy()

class Hoja:
    """largo: el del costado que se pinta. z: (abajo, arriba) del costado. lado(L, i): pinta el Lienzo del costado i (0 izquierda, 1 derecha) con a = d, la distancia desde el frente 1. techo(L): lo mismo con el medio techo, z = -distancia al eje.
    frentes: {zona: (Frente, px por metro)}. rotulos: {nombre: (ancho_m, alto_m, color de fondo, px por metro, funcion(im, D, e))}"""
    N = 4096; PC, PN = 48, 20
    def __init__(s, base, sal, largo, z, pal=None, color='verde', lado=None, techo=None, c_techo='techo', semitecho=1.8, frentes=None, rotulos=None, mugre=1., mugre_techo=1., K=None, KT=None, polvo='#5b5144', iguales=False):
        s.base, s.sal, s.LG, s.Z0, s.Z1 = base, sal, largo, *z; s.pal = {**PAL, **(pal or {})}; s.names = list(s.pal); s.C = {k: rgb(v[0]) for k, v in s.pal.items()}; s.color, s.fl, s.ft, s.ct, s.fr, s.rot, s.mugre, s.mt, s.SU = color, lado, techo, c_techo, frentes or {}, rotulos or {}, mugre, mugre_techo, rgb(polvo); s.iguales = iguales
        s.K = K or min(330, (s.N-12)/largo); s.KT = KT or min(s.K, 200); w, h = int(largo*s.K), int((z[1]-z[0])*s.K)
        R = {'izq': (w, h), **({} if iguales else {'der': (w, h)}), 'techo': (int(largo*s.KT), int(semitecho*s.KT)), '#pal': (s.PN*s.PC, -(-len(s.names)//s.PN)*s.PC), **{k: (int(f.LU*q), int(f.LV*q)) for k, (f, q) in s.fr.items()}, **{'r:'+k: (int(a*e), int(b*e)) for k, (a, b, _, e, _) in s.rot.items()}}; s.RECT = {}; hu = [[0, 0, s.N, s.N]]
        for k, (w, h) in sorted(R.items(), key=lambda q: (-q[1][1], -q[1][0])):          # huecos libres: el mas bajo en que cabe
            c = [i for i in hu if i[2] >= w+4 and i[3] >= h+4]; assert c, f'{k} ({w}x{h}) no cabe en el atlas'; i = min(c, key=lambda i: (i[1]+h, i[0])); hu.remove(i); x, y, W, H = i; s.RECT[k] = (x, y, w, h); hu += [[x+w+4, y, W-w-4, h+4], [x, y+h+4, W, H-h-4]]
        if iguales: s.RECT['der'] = s.RECT['izq']
    # ---- coordenadas
    def sw(s, n): i = s.names.index(n); P = s.RECT['#pal']; return ((P[0]+(i % s.PN+.5)*s.PC)/s.N, 1-(P[1]+(i//s.PN+.5)*s.PC)/s.N)
    def _uv(s, R, x, y): return ((R[0]+min(max(x, 1.5), R[2]-1.5))/s.N, 1-(R[1]+min(max(y, 1.5), R[3]-1.5))/s.N)
    def uv_lado(s, d, z, i): return s._uv(s.RECT['der' if i else 'izq'], d*s.K, (s.Z1-z)*s.K)
    def uv_techo(s, d, t): return s._uv(s.RECT['techo'], d*s.KT, t*s.KT)
    def uv_zona(s, k, a, b): R = s.RECT[k]; return s._uv(R, a*R[2], b*R[3])
    def uv_rect(s, R, a, b): return ((R[0]+1.5+a*(R[2]-3))/s.N, 1-(R[1]+1.5+(1-b)*(R[3]-3))/s.N)
    def rect(s, k): return s.RECT['r:'+k]
    ancho = lambda s, k: s.rot[k][0]; alto = lambda s, k: s.rot[k][1]
    def es_rotulo(s, u, v): x, y = u*s.N, (1-v)*s.N; return any(R[0] <= x <= R[0]+R[2] and R[1] <= y <= R[1]+R[3] for k, R in s.RECT.items() if k[:2] == 'r:')
    # ---- pintura
    def sucia(s, c, r, H, Z, suc, k, seed, vert=True):
        """capa de uso: velo de polvo, mas denso abajo, y vetas verticales"""
        h, w = Z.shape; n = ruido(h, w, 70, 50, seed); st = ruido(h, w, 3, 90, seed+1) if vert else ruido(h, w, 60, 4, seed+1); f = ruido(h, w, 3, 3, seed+2)
        d = np.clip(.014+.011*n+.012*st+.22*np.clip((1.25-Z)/.7, 0, 1)**1.5*(1+.35*n), 0, .55)*k+suc; c = c*(1-.55*np.clip(-H, 0, 1))[..., None]; return mix(c, s.SU, np.clip(d, 0, .8))*(1+.006*f)[..., None], r+.03*n+.3*d
    def pintar(s):
        N = s.N; os.makedirs(s.sal, exist_ok=True); col = np.zeros((N, N, 3), np.float32)+s.C[s.color]; rough = np.full((N, N), .5, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32)
        def pon(R, c, r, h=0., m=0.): q = (slice(R[1], R[1]+R[3]), slice(R[0], R[0]+R[2])); col[q] = c; rough[q] = np.clip(r, .05, 1); hgt[q] = h; metal[q] = m
        for i, k in enumerate(('izq',) if s.iguales else ('izq', 'der')):
            R = s.RECT[k]; L = Lienzo(R[2], R[3], s.K, 0, s.Z1, s.C[s.color], s.pal[s.color][1]); s.fl(L, i) if s.fl else None; Z = np.repeat(s.Z1-(np.arange(R[3])[:, None]+.5)/s.K, R[2], 1).astype(np.float32); c, r = s.sucia(L.c, L.r, L.H, Z, L.sucio*s.mugre, s.mugre, 80+i*5); pon(R, c, r, L.H, L.m)
        R = s.RECT['techo']; L = Lienzo(R[2], R[3], s.KT, 0, 0, s.C[s.ct], s.pal[s.ct][1]); s.ft(L) if s.ft else None; T = np.repeat((np.arange(R[3])[:, None]+.5)/s.KT, R[2], 1).astype(np.float32); n, st = ruido(R[3], R[2], 50, 25, 51), ruido(R[3], R[2], 4, 60, 55)
        pon(R, mix(L.c*(1-.5*np.clip(-L.H, 0, 1))[..., None], rgb('#37342f'), np.clip((.08+.05*n+.05*st)*np.clip(1.7-T, .15, 1)*s.mt+L.sucio, 0, .7)), L.r+.05*n, L.H, L.m)
        P = s.RECT['#pal']
        for i, k in enumerate(s.names): hx, r_, m_ = s.pal[k]; q = (slice(P[1]+(i//s.PN)*s.PC, P[1]+(i//s.PN+1)*s.PC), slice(P[0]+(i % s.PN)*s.PC, P[0]+(i % s.PN+1)*s.PC)); col[q] = rgb(hx)*(1-.02*s.mugre)+s.SU*.02*s.mugre; rough[q] = r_; metal[q] = m_
        for k, (f, _) in s.fr.items():
            R = s.RECT[k]; X, D, Z = f.campo(R[2], R[3]); c, r, H = f.pintura(X, D, Z, s); H = np.zeros(Z.shape, np.float32) if H is None else H
            for a in f.relieve: p = f.param(a[0], a[1]); cv2.polylines(H, [np.int32(np.c_[p[:, 0]*(R[2]-1), p[:, 1]*(R[3]-1)]*16)], a[1], -1.2, a[2] if len(a) > 2 else 2, cv2.LINE_AA, 4)
            c, r = s.sucia(c, r, H, Z, np.zeros(Z.shape, np.float32), s.mugre, 91); pon(R, c, r, H)
        for k, (w, h, fo, e, fn) in s.rot.items(): R = s.RECT['r:'+k]; im = Image.new('RGB', (R[2], R[3]), T_(s.C[fo] if fo in s.C else rgb(fo))); fn(im, ImageDraw.Draw(im), e); pon(R, mix(np.asarray(im, np.float32), s.SU, np.float32(.028*s.mugre)), .32)
        hb = cv2.GaussianBlur(hgt, (0, 0), .7); a = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)/8; b = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-a*1.8, b*1.8, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True); g = np.random.default_rng(4).normal(0, .6, (N, N, 1)).astype(np.float32)
        cv2.imwrite(f'{s.sal}/{s.base}_Color.png', np.uint8(np.clip(col+g, 0, 255))[..., ::-1]); cv2.imwrite(f'{s.sal}/{s.base}_Normal.png', np.uint8(np.round((n*.5+.5)*255))[..., ::-1]); cv2.imwrite(f'{s.sal}/{s.base}_ORM.png', np.uint8(cv2.resize(np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]), (N//2, N//2), interpolation=cv2.INTER_AREA)*255))
def sello(t, alto, fuente='Sans-Bold', an=1.):
    """texto para pintarlo dentro de la funcion de color de un frente, sin placa: devuelve f(u, v) -> 0..1, con u hacia donde se lee y v hacia arriba, en metros desde el centro. alto: el de las mayusculas"""
    from PIL import Image, ImageDraw, ImageFont
    F = ImageFont.truetype(f'{LB}{fuente}.ttf', 128); a = F.getbbox('H'); h = a[3]-a[1]; w = int(F.getlength(t))+16; I = Image.new('L', (w, h+16), 0); ImageDraw.Draw(I).text((8, 8-a[1]), t, 255, F); M = np.asarray(I, np.float32)/255; k = h/alto
    return lambda u, v: cv2.remap(cv2.GaussianBlur(M, (0, 0), max(.6, k/900)), (np.asarray(u)*k/an+w/2).astype(np.float32), (h/2+8-np.asarray(v)*k).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
# ---- rotulos frecuentes
def letrero(t, color, k=.70, base=.84, fuente='Sans-Bold', an=1., orla=None, centro=True):
    """texto centrado en su placa; orla: (color, grosor en px)"""
    def f(im, D, e):
        w, h = im.size; q = 1e9; v = an
        if orla: D.rectangle((1, 1, w-2, h-2), outline=T_(rgb(orla[0])), width=orla[1])
        from PIL import ImageFont; lw = ImageFont.truetype(f'{LB}{fuente}.ttf', max(6, int(h*k*1.45))).getlength(t)*an
        if lw > w*.94: v = an*w*.94/lw
        texto(im, w/2 if centro else 4, h*base, t, h*k, color, an=v, b=fuente, centro=centro)
    return f
def lineas(L, color, k=.66, fuente='Sans-Regular', orla=None, m=.06):
    """varias lineas de texto pequeno; k: alto de la letra respecto al del renglon"""
    def f(im, D, e):
        from PIL import ImageFont
        w, h = im.size; n = len(L); al = h*.92/n
        if orla: D.rectangle((1, 1, w-2, h-2), outline=T_(rgb(orla[0])), width=orla[1])
        lw = max(ImageFont.truetype(f'{LB}{fuente}.ttf', max(6, int(al*k*1.45))).getlength(t) for t in L); v = min(1., w*(1-2*m)/max(lw, 1))
        for i, t in enumerate(L): texto(im, w*m, h*.04+al*(i+.5+k*.5), t, al*k, color, an=v, b=fuente)
    return f
