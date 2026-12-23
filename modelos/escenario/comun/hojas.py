"""Texturas compartidas por todo el escenario: dos hojas de tiras que se repiten y una de rotulos.
Cada tira se repite a lo largo (U) y a lo ancho (V), asi que una pared o una via de cualquier tamano sale de la misma textura.
Las tiras claras (metal, chapa, revoco...) se pintan del color que haga falta con el color de vertice.
Uso: python hojas.py [rotulos]   (con rotulos, solo esa hoja)   -> ../texturas/{Via,Escenario,Rotulos}_{Color,Normal,ORM}.jpg"""
import os, sys, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(AQUI, '..', 'texturas'); BORDE = 8

# nombre: (alto en px, px por metro). El ancho es siempre 4096 px
VIA = {'balasto': (860, 4096/6), 'trav_madera': (144, 4096/6), 'trav_hormigon': (200, 4096/6), 'carril': (96, 4096/6), 'rodadura': (48, 4096/6), 'v_metal': (160, 4096/6), 'v_oxido': (160, 4096/6), 'v_asfalto': (200, 4096/6)}
ESC = {'ladrillo': (448, 512), 'hormigon': (448, 256), 'revoco': (320, 256), 'piedra': (448, 256), 'chapa': (256, 256), 'teja': (256, 256), 'metal': (256, 256), 'oxido': (256, 256), 'asfalto': (256, 256), 'grava': (256, 256), 'madera': (416, 512), 'corteza': (192, 512), 'rejilla': (80, 256)}
HOJAS = {'Via': (4096, 2048, VIA), 'Escenario': (4096, 4096, ESC)}
TIRAS = {}
for _h, (_w, _a, _t) in HOJAS.items():
    _y = 0
    for _n, (_p, _k) in _t.items(): TIRAS[_n] = (_h, _y+BORDE, _p, _k, _w, _a); _y += _p+2*BORDE
    assert _y <= _a, (_h, _y)

def alto(t): return TIRAS[t][2]/TIRAS[t][3]                      # metros que cubre la tira a lo ancho
def uv(t, u, v):
    """metros -> UV. v tiene que estar entre 0 y alto(t)"""
    _, y, p, k, w, a = TIRAS[t]; return (u*k/w, 1-(y+min(max(v*k, 0), p))/a)

# ----- rotulos: (x, y, ancho, alto) en px de una hoja de 2048 -----
ROT = {}; _x = _y = _f = 0
def _pon(n, w, h):
    global _x, _y, _f
    if _x+w > 2048: _x = 0; _y += _f+4; _f = 0
    ROT[n] = (_x, _y, w, h); _x += w+4; _f = max(_f, h); assert _y+h <= 2048, n
CARTELES = [('reloj', 400, 400), ('tronco', 256, 256), ('cruz_andres', 400, 200), ('piquete', 100, 200), ('silbar', 256, 256), ('v30', 256, 256), ('v60', 256, 256), ('v100', 256, 256), ('anuncio60', 256, 256), ('km', 200, 256), ('hm', 128, 128), ('limite', 128, 128), ('fin_via', 256, 160), ('prox1', 110, 340), ('prox2', 110, 340), ('prox3', 110, 340), ('panto', 200, 200),
 ('placa_m', 128, 256), ('placa_s', 128, 256), ('placa_e', 128, 256), ('anden1', 200, 200), ('anden2', 200, 200), ('salida', 400, 130), ('nombre', 1200, 200), ('bascula', 800, 130), ('gasoleo', 500, 130), ('cemento', 800, 200), ('cereales', 800, 160), ('mercancias', 800, 130), ('deposito', 800, 130), ('riesgo', 200, 200), ('franjas', 512, 64), ('horario', 300, 400), ('mapa', 400, 300), ('enclavamiento', 800, 130), ('subestacion', 800, 130), ('banda', 512, 64), ('tunel', 400, 130), ('esfera_bascula', 256, 256), ('ascensor', 200, 200), ('paso', 400, 130), ('dado', 128, 128), ('fin', 256, 256), ('caballete', 256, 128)]
for _c in sorted(CARTELES, key=lambda c: (-c[2], -c[1])): _pon(*_c)
def uv_rot(n, a, b): x, y, w, h = ROT[n]; return ((x+1.5+a*(w-3))/2048, 1-(y+1.5+(1-b)*(h-3))/2048)      # a, b de 0 a 1, desde abajo a la izquierda

# ================= PINTURA =================
def main():
    import cv2; from scipy.spatial import cKDTree; from PIL import Image, ImageDraw, ImageFont
    os.makedirs(TEX, exist_ok=True); rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)
    def mix(a, b, m): return a*(1-np.clip(m, 0, 1)[..., None])+b*np.clip(m, 0, 1)[..., None]
    def sm(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
    def ruido(h, w, sx, sy, s):                                  # ruido suave que se repite sin costura en las dos direcciones
        f = np.fft.rfft2(np.random.default_rng(s).normal(size=(h, w)).astype(np.float32)); ky = np.fft.fftfreq(h)[:, None]; kx = np.fft.rfftfreq(w)[None]
        a = np.fft.irfft2(f*np.exp(-2*np.pi**2*((kx*sx)**2+(ky*sy)**2)), (h, w)).astype(np.float32); return (a-a.mean())/a.std()
    def celdas(h, w, n, s, est=1.):                              # celdas de Voronoi periodicas: distancia al borde, indice y desplazamiento al centro
        r = np.random.default_rng(s); p = r.random((n, 2))*(w, h*est); t = cKDTree(p, boxsize=(w, h*est)); yy, xx = np.mgrid[0:h, 0:w]; q = np.stack([xx+.5, (yy+.5)*est], -1).reshape(-1, 2); d, i = t.query(q, k=2, workers=-1); e = q-p[i[:, 0]]; e[:, 0] -= w*np.round(e[:, 0]/w); e[:, 1] -= h*est*np.round(e[:, 1]/(h*est))
        return (d[:, 1]-d[:, 0]).reshape(h, w).astype(np.float32), i[:, 0].reshape(h, w), e.reshape(h, w, 2).astype(np.float32)
    B = lambda h, w, c: np.zeros((h, w, 3), np.float32)+rgb(c)
    # cada tira devuelve color, rugosidad, metal, relieve
    def balasto(h, w, c0='#8b857c', c1='#5d5a56', c2='#a79a88', n=5200, s=1):
        col = np.zeros((h, w, 3), np.float32); hh = np.full((h, w), -9., np.float32)
        for k, (m, z) in enumerate(((n, 0), (n//2, 7))):         # dos capas: la de arriba deja ver la de abajo
            d, i, e = celdas(h, w, m, s+k, 1.25); r = np.random.default_rng(s+10+k); g = r.normal(size=(m, 2))*.16; t = r.normal(size=m); tono = r.random(m); al = z+np.clip(d*.55, 0, 6)+(e*g[i]).sum(-1)*1.1; al = np.where((d < 2) | ((k == 1) & (r.random(m)[i] < .45)), -8, al)
            c = mix(B(h, w, c0), rgb(c1), .45+.3*t[i]); c = mix(c, rgb(c2), sm(.72, .95, tono[i])*.8); c *= (1+.06*(e*g[i]).sum(-1)[..., None]*.8); up = al > hh; col[up] = c[up]; hh = np.maximum(hh, al)
        f = ruido(h, w, 1.2, 1.2, s+30); g = ruido(h, w, 200, 90, s+31); oc = sm(-8, 5, hh); col = mix(col*(.25+.75*oc)[..., None], rgb('#6e5846'), .10+.06*g)*(1+.05*f)[..., None]; return col, .9+0*f, 0*f, hh*.9+.4*f
    def trav_madera(h, w):
        g = ruido(h, w, 260, 3, 40); f = ruido(h, w, 60, 1.1, 41); m = ruido(h, w, 160, 30, 42); gr = sm(1.5, 2.3, f+.5*g); c = mix(B(h, w, '#4a3f36'), rgb('#6f6355'), .4+.22*g+.12*f); c = mix(c, rgb('#2b2520'), .22+.2*m); c = mix(c, rgb('#17120f'), gr*.8); return c, .88+0*g, 0*g, .8*f-3*gr
    def horm(h, w, a='#a29c92', b='#7c766d', s=50, esc=1.):
        g = ruido(h, w, 120*esc, 60*esc, s); m = ruido(h, w, 12, 9, s+1); f = ruido(h, w, 1.3, 1.3, s+2); st = ruido(h, w, 5, 90, s+3); p = sm(2.3, 2.9, ruido(h, w, 2.2, 2.2, s+4)); c = mix(B(h, w, a), rgb(b), .35+.2*g+.1*m+.12*st); c = mix(c*(1+.03*f)[..., None], rgb('#4d4841'), p*.7); return c, .85+.03*m, 0*g, .25*f-2.2*p+.3*m
    def oxid(h, w, s=60, a='#5b3a29', b='#7f4e30', c_='#3f2c23'):
        g = ruido(h, w, 90, 40, s); f = ruido(h, w, 2, 2, s+1); m = ruido(h, w, 14, 10, s+2); c = mix(B(h, w, a), rgb(b), .4+.22*g+.14*m); c = mix(c, rgb(c_), .15+.2*ruido(h, w, 30, 14, s+3)); return c*(1+.04*f)[..., None], .82+.04*f, .15+0*f, .5*f+.4*m
    def carril(h, w): c, r, m, z = oxid(h, w, 70, '#54382a', '#6c4732', '#3a2a22'); return c, r, m, z
    def rodad(h, w): l = ruido(h, w, 400, 1.2, 80); g = ruido(h, w, 200, 20, 81); y = np.abs((np.arange(h)+.5)/h-.5)[:, None]*2; b = sm(.72, 1., y+.05*g); c = mix(B(h, w, '#b4b3b0'), rgb('#8a8783'), .35+.22*l+.1*g); c = mix(c, rgb('#5a4236'), b*.85); return c, .24+.04*l+.5*b, .9-.7*b, .1*l
    def metal(h, w, s=90):                                       # pintura gastada, en blanco: el color lo pone el vertice
        g = ruido(h, w, 120, 60, s); st = ruido(h, w, 3, 70, s+1); f = ruido(h, w, 1.5, 1.5, s+2); d = sm(2.35, 2.8, ruido(h, w, 6, 5, s+3)+.35*ruido(h, w, 40, 40, s+4)); c = B(h, w, '#f4f2ee')*(1-.05*np.clip(g, -1.5, 2)-.045*np.clip(st, -1, 2.5)+.01*f)[..., None]; c = mix(c, rgb('#8a5a3c'), d*.85); return c, .5+.05*g+.3*d, 0*g, -.8*d+.08*f
    def asfal(h, w, s=100): f = ruido(h, w, 1.3, 1.3, s); g = ruido(h, w, 160, 90, s+1); m = ruido(h, w, 3, 3, s+2); c = mix(B(h, w, '#4d4c4a'), rgb('#6b6863'), .35+.2*g+.2*f*.6); d, _, _ = celdas(h, w, 60, s+3); gr = (1-sm(.5, 2.2, d+1.2*m))*sm(.2, 1.2, ruido(h, w, 120, 60, s+4)); return mix(c, rgb('#262422'), gr*.8), .92+0*f, 0*f, 1.1*f-2*gr
    def ladrillo(h, w):
        n = 12; ph = h/n; nb = 32; pw = w/nb; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); y = yy+1.2*ruido(h, w, 40, 6, 110)*.5; fi = np.floor(y/ph).astype(int) % n; x = (xx+(fi % 2)*pw/2) % w; co = np.floor(x/pw).astype(int) % nb; dx = np.minimum(x % pw, pw-x % pw); dy = np.minimum(y % ph, ph-y % ph); j = np.minimum(dx, dy)+.5*ruido(h, w, 3, 3, 111); k = sm(2., 4., j); t = np.random.default_rng(3).normal(size=(n, nb))[fi, co]; t2 = np.random.default_rng(4).random((n, nb))[fi, co]; f = ruido(h, w, 1.6, 1.6, 112)
        c = mix(B(h, w, '#9a5a40'), rgb('#7c4431'), .45+.28*t); c = mix(c, rgb('#b27a55'), (t2 > .86)*.6)*(1+.05*f)[..., None]; c = mix(B(h, w, '#a79d8e')*(1+.04*f)[..., None], c, k); c = mix(c, rgb('#3e342d'), .10+.08*ruido(h, w, 160, 60, 113)); return c, .88+0*k, 0*k, 3*k+.5*f
    def revoco(h, w): g = ruido(h, w, 160, 60, 120); st = ruido(h, w, 5, 80, 121); f = ruido(h, w, 1.4, 1.4, 122); d = sm(2.5, 2.9, ruido(h, w, 14, 12, 123)+.3*g); c = B(h, w, '#f1eee6')*(1-.04*g-.04*np.clip(st, 0, 3)+.012*f)[..., None]; return mix(c, rgb('#b8ac98'), d*.7), .92+0*g, 0*g, .5*f-1.2*d
    def piedra(h, w):
        n = 5; ph = h/n; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); y = yy+1.5*ruido(h, w, 30, 10, 130); fi = np.floor(y/ph).astype(int) % n; r = np.random.default_rng(6); dx = np.zeros((h, w), np.float32); idx = np.zeros((h, w), int)
        for q in range(n):
            c = np.sort((np.arange(27)+r.uniform(-.28, .28, 27))*w/27+r.uniform(0, 40)); m = fi == q; X = xx[m] % w; i = np.searchsorted(c, X); a = c[i-1]-np.where(i == 0, w, 0); b = c[i % 27]+np.where(i == 27, w, 0); dx[m] = np.minimum(X-a, b-X); idx[m] = q*27+i % 27
        j = np.minimum(dx, np.minimum(y % ph, ph-y % ph))+ruido(h, w, 3, 3, 131); k = sm(1.5, 5, j); t = r.normal(size=n*27)[idx]; f = ruido(h, w, 1.6, 1.6, 132); g = ruido(h, w, 9, 7, 133); c = mix(B(h, w, '#a89c86'), rgb('#85796a'), .4+.25*t+.12*g)*(1+.05*f)[..., None]; c = mix(B(h, w, '#7b7263'), c, k); c = mix(c, rgb('#4b463c'), .1+.1*ruido(h, w, 120, 50, 134)); return c, .9+0*k, 0*k, 3*k+1.2*g*k+.5*f
    def chapa(h, w): x = (np.arange(w)+.5)/(w/80); o = .5+.5*np.cos(2*np.pi*x); o = sm(.25, .75, o)[None]; g = ruido(h, w, 160, 60, 140); st = ruido(h, w, 4, 100, 141); y = np.zeros((h, w), np.float32); c = B(h, w, '#f0efec')*(.80+.20*o-.04*g-.04*np.clip(st, 0, 3))[..., None]; d = sm(2.3, 2.8, ruido(h, w, 5, 20, 142)); return mix(c, rgb('#8a5a3c'), d*.6), .5+.2*d+y, y+.1, np.broadcast_to(5*o, (h, w)).astype(np.float32)
    def teja(h, w):
        n = 3; nb = 80; ph = h/n; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); fi = np.floor(yy/ph).astype(int) % n; x = xx/(w/nb); co = np.floor(x).astype(int) % nb; o = np.abs(np.sin(np.pi*x)); t = np.random.default_rng(8).normal(size=(n, nb))[fi, co]; fy = (yy % ph)/ph; c = mix(B(h, w, '#a9633f'), rgb('#7d4630'), .4+.25*t); c = mix(c, rgb('#c08a62'), .15+.15*ruido(h, w, 20, 14, 150)); c *= (.35+.65*sm(0, .8, o))[..., None]*(.6+.4*sm(0, .12, 1-fy))[..., None]; c = mix(c, rgb('#4a4336'), .12+.12*ruido(h, w, 90, 40, 151)); return c, .88+0*o, 0*o, 6*o+4*fy
    def grava(h, w): c, r, m, z = balasto(h, w, '#c9c6c0', '#8f8c87', '#dedad2', 14000, 160); return c, r, m, z*.7
    def madera(h, w):
        n = 4; p = h/n; yy = np.arange(h)[:, None]; fi = (yy//p).astype(int) % n; g = ruido(h, w, 200, 3, 170); f = ruido(h, w, 50, 1.1, 171); m = ruido(h, w, 90, 30, 172); xx = np.arange(w)[None]; r = np.random.default_rng(9); corte = np.array([(xx+int(r.integers(w))) % (w//2) for _ in range(n)])[:, 0][fi[:, 0]]; q = ((xx+0) // (w//2)); t = r.normal(size=(n, 3))[fi, np.minimum(q, 2)]; j = np.minimum(np.minimum(yy % p, p-yy % p), corte); k = sm(.8, 3., j.astype(np.float32)); c = mix(B(h, w, '#c9b79a'), rgb('#94826a'), .4+.2*g+.14*f+.14*t); c = mix(c, rgb('#5b4d3d'), .1+.12*m+.3*sm(1.6, 2.4, f)); return c*(.25+.75*k)[..., None], .85+0*g, 0*g, .7*f+3*k
    def corteza(h, w): g = ruido(h, w, 30, 5, 180); f = ruido(h, w, 6, 1.6, 181); d = sm(.3, 1.4, g+.4*f); c = mix(B(h, w, '#7a5b42'), rgb('#4a382b'), d); c = mix(c, rgb('#a27c58'), .3*sm(.5, 1.6, ruido(h, w, 60, 20, 182))); return c, .92+0*g, 0*g, -2.5*d+.8*f
    def rejilla(h, w): yy, xx = np.mgrid[0:h, 0:w]; a = (xx % 8) < 2; b = (yy % 16) < 3; k = (a | b).astype(np.float32); return mix(B(h, w, '#15161a'), rgb('#a9acad'), k), .5+0*k, .3*k, 4*k
    F = {'balasto': balasto, 'trav_madera': trav_madera, 'trav_hormigon': horm, 'carril': carril, 'rodadura': rodad, 'v_metal': metal, 'v_oxido': oxid, 'v_asfalto': asfal, 'ladrillo': ladrillo, 'hormigon': lambda h, w: horm(h, w, '#aba69b', '#87827a', 55, 1.4), 'revoco': revoco, 'piedra': piedra, 'chapa': chapa, 'teja': teja, 'metal': lambda h, w: metal(h, w, 95), 'oxido': lambda h, w: oxid(h, w, 65), 'asfalto': lambda h, w: asfal(h, w, 105), 'grava': grava, 'madera': madera, 'corteza': corteza, 'rejilla': rejilla}
    def guardar(n, C, R, M, H, fuerza=1.5):
        gx = cv2.Sobel(H, cv2.CV_32F, 1, 0, ksize=3)/8; gy = cv2.Sobel(H, cv2.CV_32F, 0, 1, ksize=3)/8; v = np.dstack([-gx*fuerza, gy*fuerza, np.ones_like(gx)]); v = np.uint8(np.round((v/np.linalg.norm(v, axis=2, keepdims=True)*.5+.5)*255))
        J = [cv2.IMWRITE_JPEG_QUALITY, 88]; cv2.imwrite(f'{TEX}/{n}_Color.jpg', np.uint8(np.clip(C, 0, 255))[..., ::-1], J); cv2.imwrite(f'{TEX}/{n}_Normal.jpg', cv2.resize(v, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)[..., ::-1], J); o = np.dstack([np.ones_like(R), np.clip(R, .05, 1), np.clip(M, 0, 1)]); cv2.imwrite(f'{TEX}/{n}_ORM.jpg', np.uint8(cv2.resize(o, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)*255)[..., ::-1], J)
    for hoja, (w, a, t) in HOJAS.items() if 'rotulos' not in sys.argv else ():
        C = np.zeros((a, w, 3), np.float32)+128; R = np.ones((a, w), np.float32)*.8; M = np.zeros((a, w), np.float32); H = np.zeros((a, w), np.float32)
        for n, (p, _) in t.items():
            y = TIRAS[n][1]; q = [np.concatenate([x[-BORDE:], x, x[:BORDE]]) for x in map(np.asarray, F[n](p, w))]; s = slice(y-BORDE, y+p+BORDE); C[s], R[s], M[s], H[s] = q
        guardar(hoja, C, R, M, H); print(hoja)
    # rotulos
    im = Image.new('RGB', (2048, 2048), '#8a8a88'); D = ImageDraw.Draw(im); FT = '/usr/share/fonts/truetype/liberation/LiberationSans'
    def letra(px, neg=True, estrecha=False): return ImageFont.truetype(f'{FT}{"Narrow" if estrecha and os.path.exists(FT+"Narrow-Bold.ttf") else ""}-{"Bold" if neg else "Regular"}.ttf', px)
    def hoja(n, fondo, borde=None, g=8): x, y, w, h = ROT[n]; D.rectangle((x, y, x+w-1, y+h-1), fill=fondo, outline=borde, width=g if borde else 0); return x, y, w, h
    def texto(n, t, fondo, color, px, borde=None, dy=0): x, y, w, h = hoja(n, fondo, borde); f = letra(px); D.multiline_text((x+w/2, y+h/2+dy), t, font=f, fill=color, anchor='mm', align='center', spacing=px*.15)
    BL, NE, AM, RO, AZ = '#ecebe4', '#17171a', '#e8b51c', '#b3241c', '#1d3f78'
    x, y, w, h = hoja('reloj', '#26282b'); c = (x+w/2, y+h/2); D.ellipse((x+6, y+6, x+w-7, y+h-7), fill=BL, outline=NE, width=6)
    for i in range(60): a = i*np.pi/30; r0, g = (150, 9) if i % 5 == 0 else (172, 3); D.line((c[0]+r0*np.sin(a), c[1]-r0*np.cos(a), c[0]+184*np.sin(a), c[1]-184*np.cos(a)), fill=NE, width=g)
    x, y, w, h = hoja('tronco', '#5b4433'); 
    for i in range(24): r = 126-i*5; D.ellipse((x+w/2-r, y+h/2-r*.98, x+w/2+r, y+h/2+r*.98), fill=['#4a382b', '#c39a68', '#b4895a'][0 if i < 2 else 1+i % 2])
    for a in (.4, 2.3, 3.9): D.line((x+w/2, y+h/2, x+w/2+85*np.cos(a), y+h/2+85*np.sin(a)), fill='#6d4f35', width=3)
    x, y, w, h = hoja('cruz_andres', BL); D.rectangle((x, y, x+w-1, y+h-1), outline=RO, width=34)
    x, y, w, h = hoja('piquete', BL); [D.rectangle((x, y+22+i*62, x+w-1, y+52+i*62), fill=NE) for i in range(3)]
    texto('silbar', 'S', NE, BL, 210)
    def velocidad(n, v, rombo):                                  # disco (anuncio) o rombo (inicio), con orla negra de la novena parte
        x, y, w, h = hoja(n, NE); m, k = (x+w/2, y+h/2), w/2
        for r, c in ((1, NE), (7/9, BL)): D.polygon([(m[0], m[1]-k*r), (m[0]+k*r, m[1]), (m[0], m[1]+k*r), (m[0]-k*r, m[1])], fill=c) if rombo else D.ellipse((m[0]-k*r, m[1]-k*r, m[0]+k*r-1, m[1]+k*r-1), fill=c)
        D.text(m, v, font=letra((92 if len(v) < 3 else 70) if rombo else 128), fill=NE, anchor='mm')
    velocidad('v30', '30', 1); velocidad('v60', '60', 1); velocidad('v100', '100', 1); velocidad('anuncio60', '60', 0)
    texto('km', '247\n3', BL, NE, 96); texto('hm', '3', BL, NE, 100); texto('fin', 'FIN\nDE VÍA', RO, BL, 62, BL); texto('limite', 'M', BL, NE, 104)
    x, y, w, h = hoja('fin_via', NE); [D.ellipse((x+w/2+s*62-40, y+18, x+w/2+s*62+40, y+98), fill=BL) for s in (-1, 1)]; D.text((x+w/2, y+128), 'A 20 m', font=letra(40), fill=BL, anchor='mm')
    for n in (1, 2, 3):                                          # pantallas de proximidad
        x, y, w, h = hoja(f'prox{n}', BL)
        for i in range(n): b = y+h/2+(i-(n-1)/2)*84; D.polygon([(x, b+30), (x+w-1, b-34), (x+w-1, b-2), (x, b+62)], fill=NE)
    x, y, w, h = hoja('panto', AZ); D.rectangle((x+24, y+h/2-20, x+w-25, y+h/2+20), fill=BL)
    texto('placa_m', 'M\n3', NE, BL, 96); texto('placa_s', 'S1\n2', NE, BL, 84); texto('placa_e', "E'\n1", NE, BL, 84); texto('anden1', '1', AZ, BL, 150, BL); texto('anden2', '2', AZ, BL, 150, BL); texto('salida', 'SALIDA', AZ, BL, 88); texto('nombre', 'VALDERRÍO', AZ, BL, 150, BL)
    texto('bascula', 'BÁSCULA · 100 t', BL, NE, 84, NE); texto('gasoleo', 'GASÓLEO', BL, RO, 90, RO); texto('cemento', 'CEMENTO', BL, '#33475c', 160); texto('cereales', 'CEREALES', BL, '#6a4c1e', 130); texto('mercancias', 'MERCANCÍAS', BL, NE, 100, NE); texto('deposito', 'DEPÓSITO', BL, NE, 100, NE); texto('enclavamiento', 'VALDERRÍO', BL, NE, 100, NE); texto('subestacion', 'SUBESTACIÓN', BL, NE, 96, NE); texto('tunel', '1957', '#a89c86', '#4b463c', 100); texto('paso', 'PASO ENTRE VÍAS', BL, NE, 44, NE); texto('dado', 'A', BL, NE, 100, NE)
    for n in ('riesgo',): x, y, w, h = hoja(n, AM, NE); D.polygon([(x+w/2+14, y+26), (x+62, y+110), (x+96, y+110), (x+80, y+176), (x+140, y+86), (x+104, y+86)], fill=NE)
    for n, a, b in (('franjas', AM, NE), ('banda', BL, RO)):
        x, y, w, h = hoja(n, a)
        for i in range(-1, 9): D.polygon([(max(x, min(x+w-1, x+i*64+q)), y+z) for q, z in ((0, h-1), (32, h-1), (32+(64 if n == 'franjas' else 0), 0), ((64 if n == 'franjas' else 0), 0))], fill=b)
    r = np.random.default_rng(2); x, y, w, h = hoja('horario', BL, NE, 4); D.rectangle((x+10, y+10, x+w-11, y+60), fill=AM); D.text((x+w/2, y+35), 'SALIDAS', font=letra(36), fill=NE, anchor='mm')
    for i in range(16): yy = y+76+i*19; D.text((x+16, yy), f'{6+i:02d}:{r.integers(60):02d}', font=letra(15, False), fill=NE); D.text((x+80, yy), ['Cercanías', 'Regional', 'Expreso', 'Rápido'][r.integers(4)], font=letra(15, False), fill=NE); D.text((x+w-50, yy), str(r.integers(1, 4)), font=letra(15, False), fill=NE)
    x, y, w, h = hoja('mapa', BL, NE, 4)
    for c, p in ((RO, ((30, 60), (150, 150), (370, 170))), (AZ, ((40, 250), (150, 150), (250, 60), (370, 50))), ('#2f7d45', ((150, 280), (150, 150), (100, 40)))): D.line([(x+a, y+b) for a, b in p], fill=c, width=9); [D.ellipse((x+a-9, y+b-9, x+a+9, y+b+9), fill=BL, outline=NE, width=3) for a, b in p]
    x, y, w, h = hoja('esfera_bascula', '#26282b'); D.ellipse((x+4, y+4, x+w-5, y+h-5), fill=BL)
    for i in range(41): a = (-150+i*7.5)*np.pi/180; r0 = 96 if i % 5 == 0 else 106; D.line((x+128+r0*np.sin(a), y+128-r0*np.cos(a), x+128+116*np.sin(a), y+128-116*np.cos(a)), fill=NE, width=4 if i % 5 == 0 else 2)
    D.line((x+128, y+128, x+70, y+60), fill=RO, width=5)
    texto('ascensor', '↑↓', AZ, BL, 110, BL); x, y, w, h = hoja('caballete', RO); D.rectangle((x+20, y+40, x+w-21, y+h-41), fill=BL)
    a = np.asarray(im, np.float32); z = ruido(2048, 2048, 60, 40, 200); f = ruido(2048, 2048, 2, 30, 201); a = a*(1-.03*z-.025*np.clip(f, 0, 3))[..., None]; guardar('Rotulos', a, np.full((2048, 2048), .5, np.float32), np.zeros((2048, 2048), np.float32), np.zeros((2048, 2048), np.float32))
if __name__ == '__main__': main()
