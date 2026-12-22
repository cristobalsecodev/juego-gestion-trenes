"""Atlas 4096 del vagon abierto XX (color, normales, rugosidad/metal) y textura de los troncos."""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
N = 4096; LM = 13.2; K = N/LM                        # px por metro
Z0, Z1 = .97, 3.25; HS = int((Z1-Z0)*K)              # tira lateral: una por costado
VERDE = (2*(HS+8), 420); GRIS = (VERDE[0]+428, 360); SUCIO = (GRIS[0]+368, 360); INT = (SUCIO[0]+368, 640)     # zonas genericas: (fila, alto)
ROJO = VERDE                                         # el constructor llama ROJO a la pintura principal; modelo.py la cambia a GRIS para el bastidor
PY = INT[0]+648; PC = 72; FRENTE = (4, PY+PC+8, 940, 700); FX, FZ0, FZ1 = 1.50, 1.0, 3.234
PAL = {  # nombre: (hex, rugosidad, metal)
 'negro':('#141312',.7,0),'acero':('#85827d',.38,.9),'pulido':('#c3c4c4',.2,1),'rueda':('#3a2c25',.75,.25),'muelle':('#3d2b24',.62,.2),
 'goma':('#121212',.85,0),'hierro':('#4c443d',.6,.5),'naranja':('#b8401c',.5,0),'blanco':('#d9d6cc',.5,0),'tope':('#2f2f2e',.42,.6),
 'grasa':('#1a1714',.35,.1),'amarillo':('#d9a514',.5,0),'polvo':('#33291f',.85,0),'zapata':('#4a3a30',.8,.3)}
names = list(PAL)
def sw(n): return ((names.index(n)*PC+PC/2)/N, 1-(PY+PC/2)/N)
def uv_lado(y, z, s):                                              # s = +1 costado +X, -1 costado -X
    r = 0 if s > 0 else HS+8; return (np.clip((s*y+LM/2)*K, 1, N-1)/N, 1-(r+np.clip((Z1-z)*K, 1, HS-1))/N)
def uv_zona(Z, u, v):                                              # metros, con repeticion en espejo
    def esp(t, L): t = abs(t) % (2*L); return min(t, 2*L-t)
    return (np.clip(esp(u, LM)*K, 2, N-2)/N, 1-(Z[0]+2+np.clip(esp(v, (Z[1]-6)/K)*K, 0, Z[1]-6))/N)
def uv_frente(x, z, e): a, b = (-e*x+FX)/(2*FX), (z-FZ0)/(FZ1-FZ0); R = FRENTE; return ((R[0]+3+a*(R[2]-6))/N, 1-(R[1]+3+(1-b)*(R[3]-6))/N)
# troncos: tres tiras de 256 px (a lo largo x contorno) y ocho cuadros abajo: siete cortes y uno oscuro para el fondo
def uv_tronco(k, u, v): return (.004+.992*u, 1-(k*256+3+250*v)/1024)
def uv_corte(k, x, y): return ((k*256+128+118*x)/2048, 1-(896+118*y)/1024)

def digito(n):                                                     # digito de control UIC
    t = 0
    for i, c in enumerate(n): d = int(c)*(2 if i % 2 == 0 else 1); t += d//10+d % 10
    return str(-t % 10)
assert digito('32715928301') == '6' and digito('32715928500') == '3' and digito('32715928439') == '4'      # extremos de la serie en la ficha de Renfe y el XX 287.139 de las fotos
NAC = '287.064'; NUM = '32715928364'; DC = digito(NUM)             # el numero UIC es el nacional mas 300

def main(c_):
    ruido, mix, sm, rgb = c_.ruido, c_.mix, c_.sm, c_.rgb
    col = np.zeros((N, N, 3), np.float32)+rgb('#235f49'); rough = np.full((N, N), .6, np.float32); metal = np.zeros((N, N), np.float32); hgt = np.zeros((N, N), np.float32)
    VE = [rgb(h) for h in ('#1d5f49', '#296f57', '#174b3a')]; GR = [rgb(h) for h in ('#67645b', '#79756a', '#524f47')]
    OX, OX2, CB = map(rgb, ('#4f2a1d', '#6e3b25', '#262019')); W = (216, 214, 204); FT = '/usr/share/fonts/truetype/liberation/LiberationSans-'
    def rotular(c, dibuja, n1, st):                                # letras algo gastadas
        im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); dibuja(ImageDraw.Draw(im)); t = np.asarray(im, np.float32); ch = np.abs(t-c).sum(2) > 12; return mix(c, t, np.clip(.88-.14*n1-.09*st, .4, 1)*ch)
    def golpes(c, r, H, h, w, seed, k=1., lim=1.75):               # desconchones alargados: la madera y las pinzas rascan la chapa
        a = ruido(h, w, 5, 15, seed); b = ruido(h, w, 3, 4, seed+1); g = ruido(h, w, 110, 80, seed+2); d = sm(lim, lim+.35, a*.85+b*.4+g*.55)*k
        t = mix(np.broadcast_to(OX, (h, w, 3)), OX2, np.clip(.5+.3*b, 0, 1)); hal = cv2.GaussianBlur(d, (0, 0), 4); c = mix(c, OX2, np.clip(hal*.35, 0, .4)); return mix(c, t, d*.92), r+.18*d, H-.7*d
    # ---- costados
    for row, s in ((0, 1), (1, -1)):
        h = HS+8; o = row*h; a = c_.pintura(h, N, VE, OX, 100+row*20, .5); b = c_.pintura(h, N, GR, OX, 140+row*20, .8); st, m = a[3], a[4]
        y = s*((np.arange(N)+.5)/K-LM/2); z = Z1-(np.arange(h)+.5)/K; Y, Zz = np.meshgrid(y.astype(np.float32), z.astype(np.float32)); n1 = ruido(h, N, 40, 25, 150+row); g = ruido(h, N, 130, 110, 155+row)
        k = sm(1.232, 1.222, Zz); c = mix(a[0], b[0], k); r = a[1]*(1-k)+b[1]*k; H = a[2]*(1-k)+b[2]*k
        c = c*(1+.09*sm(1.86, 1.90, Zz)-.05*sm(2.48, 2.52, Zz)*(1-k))[..., None]                                     # las tres tiras de chapa no se han gastado igual
        c = mix(c, CB, np.clip(sm(2.2, 1.25, Zz)*(.08+.12*g)+.20*sm(3.0, 3.2, Zz)*(1+.4*st)+.10*np.clip(st, 0, 2)+.30*sm(1.12, .98, Zz)*(1+.4*n1), 0, .6))      # mugre
        c, r, H = golpes(c, r, H, h, N, 700+row*10)
        pu = np.exp(-((np.abs(np.abs(Y)-4.2)/1.15)**6))*sm(1.26, 1.18, Zz); c = mix(c, OX2, np.clip(pu*(.45+.3*n1+.2*st), 0, .85))      # oxido en el larguero, bajo las puertas
        for zz in (1.88, 2.50): cv2.line(H, (0, int((Z1-zz)*K)), (N, int((Z1-zz)*K)), 1., 2)                         # solapes de la chapa
        H += 4.5*ruido(h, N, 75, 85, 160+row)*sm(1.35, 1.7, Zz)*sm(3.15, 2.9, Zz)+1.1*ruido(h, N, 24, 28, 165+row)*sm(1.35, 1.7, Zz)*sm(3.15, 2.9, Zz)      # abolladuras
        def dib(d):
            X = lambda q: (q+LM/2)*K; Q = lambda q: (Z1-q)*K; F = lambda h_, t='Bold': ImageFont.truetype(FT+t+'.ttf', int(h_*K*1.38)); T = lambda x, zz, t, h_, f=W, tp='Bold': d.text((X(x), Q(zz)), t, font=F(h_, tp), fill=f)
            for zz, t in ((2.62, '32 RIV'), (2.47, '71 RENFE'), (2.32, f'{NUM[4:8]} {NUM[8:]}-{DC}'), (2.17, 'Ealos')): T(-6.27, zz, t, .105)
            cw, rh, bx, bz = .185, .095, -6.22, 1.83                # cuadro de cargas: 16, 18 y 20 t por eje menos la tara
            for i, fl in enumerate((('', 'A', 'B', 'C'), ('S', '40,8', '48,8', '56,8'))):
                for j, t in enumerate(fl):
                    p, q = (X(bx+j*cw), Q(bz-i*rh)), (X(bx+(j+1)*cw), Q(bz-(i+1)*rh)); d.rectangle((*p, *q), outline=W, width=2); f = F(.055); d.text(((p[0]+q[0])/2-f.getlength(t)/2, p[1]+.012*K), t, font=f, fill=W)
            hx = [(-6.24, 1.38), (-6.18, 1.43), (-5.96, 1.43), (-5.90, 1.38), (-5.96, 1.33), (-6.18, 1.33)]; d.polygon([(X(a_), Q(b_)) for a_, b_ in hx], outline=W, width=2); T(-6.17, 1.415, '35,3 m²', .05)
            T(-2.80, 2.22, f'XX  {NAC}', .10); T(-2.80, 1.70, '23 200 kg', .065); T(-2.95, 1.36, 'CAPACIDAD 70 m³', .055); T(1.10, 2.86, 'renfe', .20, tp='BoldItalic'); T(1.42, 2.60, 'Mercancías', .105, tp='Italic')
            d.rectangle((X(-1.80), Q(1.74), X(-1.57), Q(1.40)), fill=(30, 30, 30), outline=W, width=5); T(5.42, 1.62, 'REV', .055); d.rectangle((X(5.42), Q(1.54), X(5.98), Q(1.44)), outline=W, width=2)
            T(-4.65, 1.16, '14,04 m', .05); T(-4.65, 1.09, '9,00 m', .05); T(-.55, 1.15, f'Ealos {NUM}-{DC}', .065)
            for x, t in ((-2.0, 'R 35 m'), (-1.5, '< 3° 30')): d.rectangle((X(x), Q(1.16), X(x+.36), Q(1.07)), outline=W, width=2); T(x+.05, 1.147, t, .05)
        q = slice(o, o+h); col[q] = rotular(c, dib, n1, st); rough[q] = r; hgt[q] = H
    # ---- zonas genericas
    def zona(Z, tonos, seed, mugre, k, lim):
        h = Z[1]; c, r, H, st, m = c_.pintura(h, N, tonos, OX, seed, .4); n = ruido(h, N, 30, 30, seed+10); c = mix(c, CB, np.clip(mugre+.10*n+.05*st, 0, .6)); q = slice(Z[0], Z[0]+h); col[q], rough[q], hgt[q] = golpes(c, r, H, h, N, seed+20, k, lim)
    zona(VERDE, VE, 200, .10, 1., 1.75); zona(GRIS, GR, 300, .20, .9, 1.55)
    h = SUCIO[1]; c, r, H, st, m = c_.pintura(h, N, GR, OX, 400); n = ruido(h, N, 14, 14, 410); f = ruido(h, N, 2.2, 2.2, 411); q = slice(SUCIO[0], SUCIO[0]+h); col[q] = mix(c, rgb('#2a221b'), np.clip(.70+.14*n+.05*f, .3, .95)); rough[q] = .76+.06*n; hgt[q] = .10*n+.12*f
    h = INT[1]; n = ruido(h, N, 34, 60, 510); st = ruido(h, N, 60, 3, 512); f = ruido(h, N, 2.5, 2.5, 511); q = slice(INT[0], INT[0]+h); c = mix(np.broadcast_to(rgb('#5c4032'), (h, N, 3)), rgb('#8a5a3c'), np.clip(.4+.2*n+.12*f, 0, 1)); c = mix(c, VE[0], np.clip(sm(.9, 1.9, .8*ruido(h, N, 60, 45, 514)+.55*ruido(h, N, 9, 5, 515)+.35*f+.4*st)*.6, 0, .6)); col[q] = mix(c, rgb('#8f8578'), np.clip(.12+.16*st, 0, .5)); rough[q] = .7+.07*n; hgt[q] = .15*f+.3*st     # chapa oxidada y rascada
    # ---- paleta
    for i, k in enumerate(names):
        hx, r_, m_ = PAL[k]; q = (slice(PY, PY+PC), slice(i*PC, (i+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_
    # ---- testero
    gx, gy, gw, gh = FRENTE; c, r, H, st, m = c_.pintura(gh, gw, VE, OX, 620, .5); n = ruido(gh, gw, 30, 30, 630); Zz = np.linspace(FZ1, FZ0, gh, dtype=np.float32)[:, None]; c = c*(1+.08*sm(1.86, 1.90, Zz))[..., None]
    c = mix(c, CB, np.clip(.12+.10*n+.08*st, 0, .45)); c, r, H = golpes(c, r, H, gh, gw, 640, 1., 1.6); H += (4.5*ruido(gh, gw, 70, 80, 650)+1.1*ruido(gh, gw, 22, 24, 651))*sm(1.3, 1.6, Zz)*sm(3.1, 2.9, Zz)
    for zz in (1.88, 2.50): cv2.line(H, (0, int((FZ1-zz)*K)), (gw, int((FZ1-zz)*K)), 1., 2)
    q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = c; rough[q] = r; hgt[q] = H
    c_.guardar(SAL, 'XX', col, rough, metal, hgt); madera(c_, SAL)
def madera(c_, SAL):
    """textura de los troncos; la usan tambien el X7 y el X8"""
    ruido, mix, sm, rgb = c_.ruido, c_.mix, c_.sm, c_.rgb
    # ---- troncos de eucalipto descortezados, con restos de corteza
    C = np.zeros((1024, 2048, 3), np.float32)+rgb('#1d1610'); Hh = np.zeros((1024, 2048), np.float32); T3 = (('#c6a273', '#dcc298', '#a57c52'), ('#b8946a', '#cfb48c', '#93704c'), ('#cbae85', '#e0cca8', '#ab8a63'))
    for k, t in enumerate(T3):
        w = np.clip((np.arange(256)-200)/56., 0, 1)[:, None].astype(np.float32)
        def P(sx, sy, sd): a = ruido(312, 2048, sx, sy, sd); return a[56:312]*(1-w)+np.vstack([np.zeros((200, 2048), np.float32), a[:56]])*w      # cierra el contorno sin costura
        g = P(260, 30, 800+k*10); f = P(150, 2.2, 801+k*10); m = P(60, 14, 802+k*10); q = slice(k*256, (k+1)*256)
        c = mix(np.broadcast_to(rgb(t[0]), (256, 2048, 3)), rgb(t[1]), np.clip(.4+.3*g+.15*f, 0, 1)); c = mix(c, rgb(t[2]), np.clip(.25*m+.18*f, 0, .7)); c = mix(c, rgb('#8d8a80'), np.clip(.10+.12*P(200, 40, 806+k*10), 0, .35))
        b = sm(1.55-.25*(k == 1), 1.8-.25*(k == 1), P(190, 26, 803+k*10)+.25*P(12, 5, 804+k*10)); c = mix(c, rgb('#7a5a42'), b*.75); c *= (1-.10*np.clip(P(8, 1.4, 805+k*10)-1, 0, 1))[..., None]; C[q] = c; Hh[q] = .5*f+1.6*b
    yy, xx = np.mgrid[-128:128, -128:128].astype(np.float32)/118
    for k in range(7):
        w1, w2 = ruido(256, 256, 40, 40, 900+k), ruido(256, 256, 3, 3, 920+k); R = np.hypot(xx+.10*np.sin(k*2.1), yy+.10*np.cos(k*1.7))+.018*w1; an = np.arctan2(yy, xx); an_ = .5+.5*np.sin(R*(62+4*k))
        c = mix(np.broadcast_to(rgb('#d9bd90'), (256, 256, 3)), rgb('#b98a5c'), np.clip(1.1-1.7*R, 0, .8)); c = mix(c, rgb('#94683f'), .30*an_); c = mix(c, rgb('#8d8375'), np.clip(.12+.10*w2+.12*w1, 0, .4)); gr = np.zeros((256, 256), np.float32)
        for j in range(3+k % 3): a0 = k*1.3+j*2.2; gr = np.maximum(gr, np.exp(-((np.abs(np.angle(np.exp(1j*(an-a0-.1*w1))))*R)/.012)**2)*(R < .55+.12*j))
        c = mix(c, rgb('#3a281b'), gr*.85); c = mix(c, rgb('#6a4a35'), sm(.955, .985, np.hypot(xx, yy))*.8); q = (slice(768, 1024), slice(k*256, (k+1)*256)); C[q] = c; Hh[q] = .4*an_-1.5*gr
    gx_ = cv2.Sobel(Hh, cv2.CV_32F, 1, 0, ksize=3)/8; gy_ = cv2.Sobel(Hh, cv2.CV_32F, 0, 1, ksize=3)/8; n = np.dstack([-gx_*1.5, gy_*1.5, np.ones_like(gx_)]); n = np.uint8(np.round((n/np.linalg.norm(n, axis=2, keepdims=True)*.5+.5)*255))
    cv2.imwrite(SAL+'/T_Madera_Color.png', np.uint8(np.clip(C, 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_Madera_Normal.png', n[..., ::-1])
if __name__ == '__main__':
    sys.path.insert(0, os.path.join(AQUI, '../../renfe_mm1/fuente')); import comun; main(comun)
