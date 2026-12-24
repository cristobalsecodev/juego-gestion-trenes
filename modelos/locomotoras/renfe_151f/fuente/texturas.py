"""Atlas 4096 de la Renfe 151F «Santa Fe» y su tender. Usa el atlas del molde comun: la caldera, la cabina y el tender son zonas pintadas; lo demas, paleta y placas.
'd' es la distancia al eje delantero, creciendo hacia atras; 't', el desarrollo desde lo alto de la caldera."""
import os, sys, numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, AQUI+'/../../../unidades/comun')
import atlas as at; from atlas import rgb, mix, ruido, texto, Image, ImageDraw
CAL, TEN, CAB = (2.30, 12.80, 0., 3.30), (15.05, 23.95, 1.52, 3.66), (12.62, 14.85, 1.62, 3.76); K = 345          # d0, d1 y t o z de cada zona
BAN = [2.42, 3.85, 5.25, 6.65, 8.05, 9.45, 10.78]                       # flejes
NEG, ROJO, ORO = '#1b1d1f', '#a5261d', '#cda968'
def base(w, h, seed, sucio):
    """chapa negra envejecida: vetas, manchas y suciedad"""
    st, m, f = ruido(h, w, 3, 110, seed), ruido(h, w, 90, 60, seed+1), ruido(h, w, 4, 4, seed+2); c = np.broadcast_to(rgb(NEG), (h, w, 3))*(1+.05*m+.03*st+.02*f)[..., None]; d = np.clip(sucio*(1+.35*m+.3*st), 0, .7); return mix(c, rgb('#4a4438'), d), .36+.35*d+.02*f
def rem(H, x, y, r=3, v=1.1): cv2.circle(H, (int(round(x*16)), int(round(y*16))), int(r*16), float(v), -1, cv2.LINE_AA, 4)
def chorros(c, U, V, L, col='#8d9087', k=.28):
    q = np.zeros(U.shape, np.float32)
    for x, t, w, l in L: q = np.maximum(q, np.exp(-((U-x)/w)**2)*np.clip((V-t)*4, 0, 1)*np.clip(1-(V-t)/l, 0, 1))
    return mix(c, rgb(col), np.clip(k*q*(1+.5*ruido(*U.shape, 2, 60, 77)), 0, .45))
def z_cal(A, w, h):
    d0, d1, t0, t1 = CAL; U, T = np.meshgrid(np.linspace(d0, d1, w, dtype=np.float32), np.linspace(t0, t1, h, dtype=np.float32)); X = lambda d: (d-d0)*w/(d1-d0); Y = lambda t: t*h/t1; H = np.zeros((h, w), np.float32); c, r = base(w, h, 10, .03+.25*np.clip((T-1.9)/1.2, 0, 1)**1.4+.06*np.exp(-T/.35))
    for b in BAN: H += 2.2*np.clip((.024-np.abs(U-b))*K+.5, 0, 1)
    for t in (1.30, 1.95): cv2.line(H, (int(X(10.85)), int(Y(t))), (int(X(12.7)), int(Y(t))), -1.6, 3); [rem(H, X(x), Y(t+o)) for x in np.arange(10.9, 12.7, .15) for o in (-.035, .035)]
    for a, b in zip(BAN, BAN[1:]): cv2.line(H, (int(X(a+.03)), int(Y(2.4))), (int(X(b-.03)), int(Y(2.4))), -1.3, 3)
    c = chorros(c, U, T, ((9.0, .5, .10, 1.4), (6.2, .4, .14, 1.2), (4.7, .5, .08, 1.6), (3.0, .5, .06, 1.2), (11.8, .6, .07, 1.5), (7.6, .6, .05, 1.0))); return mix(c, rgb('#0c0c0c'), np.clip(-.4*H, 0, .7)), r, H, 0.
def z_ten(A, w, h):
    d0, d1, z0, z1 = TEN; U, Z = np.meshgrid(np.linspace(d0, d1, w, dtype=np.float32), np.linspace(z1, z0, h, dtype=np.float32)); X = lambda d: (d-d0)*w/(d1-d0); Y = lambda z: (z1-z)*h/(z1-z0); H = np.zeros((h, w), np.float32); c, r = base(w, h, 30, .03+.25*np.clip((2.1-Z)/.5, 0, 1)**1.6)
    for x, k in ((16.30, 1), (17.45, 0), (18.55, 1), (19.70, 2), (20.85, 1), (21.95, 0), (23.0, 1)):
        if k: cv2.line(H, (int(X(x)), 0), (int(X(x)), h), -1.6, 3)
        for z in np.arange(1.66, 3.6, .055 if k else .25): rem(H, X(x+.035), Y(z)); rem(H, X(x-.035), Y(z+.027)) if k == 2 else None
    for x in np.arange(16.3, 23.6, .05): rem(H, X(x), Y(2.62+.02*(int(round(x/.05)) % 2)), 2.6); rem(H, X(x), Y(1.68), 2.4) if int(round(x/.05)) % 2 else None
    cv2.line(H, (int(X(16.3)), int(Y(2.59))), (w, int(Y(2.59))), -1.2, 2); c = chorros(c, U, z1-Z, ((17.6, .1, .06, 1.6), (18.8, .1, .10, 1.2), (20.3, .1, .06, 1.8), (22.6, .9, .08, 1.0)), '#7d7a6e', .22); return mix(c, rgb('#0c0c0c'), np.clip(-.4*H, 0, .6)), r, H, 0.
def z_cab(A, w, h):
    d0, d1, z0, z1 = CAB; U, Z = np.meshgrid(np.linspace(d0, d1, w, dtype=np.float32), np.linspace(z1, z0, h, dtype=np.float32)); X = lambda d: (d-d0)*w/(d1-d0); Y = lambda z: (z1-z)*h/(z1-z0); H = np.zeros((h, w), np.float32); c, r = base(w, h, 50, .03+.20*np.clip((2.05-Z)/.35, 0, 1)**1.6); cv2.line(H, (0, int(Y(2.80))), (w, int(Y(2.80))), -1.6, 3)
    for x in (12.76, 14.68): [rem(H, X(x), Y(z), 2.8) for z in np.arange(1.78, 3.66, .13)]
    for x in np.arange(12.85, 14.65, .13): rem(H, X(x), Y(1.76), 2.8); rem(H, X(x), Y(2.76), 2.4)
    return mix(c, rgb('#0c0c0c'), np.clip(-.4*H, 0, .6)), r, H, 0.
def z_apr(A, w, h):                                                     # chapa estriada en rombos
    X, Y = np.meshgrid(np.arange(w), np.arange(h)); u, v = (X+Y) % 26, (X-Y) % 26; e = (np.minimum(u, 26-u) < 2.2) | (np.minimum(v, 26-v) < 2.2); n = ruido(h, w, 25, 25, 5); return np.where(e[..., None], rgb('#55534e'), rgb('#26272a'))*(1+.12*n)[..., None], .55+.05*n, e*2.4, 0.
def z_carb(A, w, h): n = ruido(h, w, 7, 7, 8); g = ruido(h, w, 22, 18, 9); return np.clip(rgb('#17171a')*(1+.45*n+.25*g)[..., None], 5, 90), .45+.12*n, 3*n+3*g, 0.
def z_hog(A, w, h):
    im = Image.new('RGB', (w, h), (44, 44, 42)); D = ImageDraw.Draw(im); D.rounded_rectangle((.33*w, .52*w, .67*w, .84*w), 24, fill=(22, 22, 22), outline=(80, 76, 70), width=6)
    for x, y, q in ((.30, .13, .045), (.70, .14, .05), (.62, .22, .035), (.40, .20, .035), (.83, .30, .035), (.17, .30, .035)): D.ellipse([(x-q)*w, (y-q)*w, (x+q)*w, (y+q)*w], fill=(226, 222, 208), outline=(170, 140, 80), width=5); D.line((x*w, y*w, (x+q*.6)*w, (y-q*.5)*w), fill=(30, 30, 30), width=3)
    for x0, y0, y1, c in ((.25, .2, .95, (140, 79, 52)), (.21, .3, .95, (140, 79, 52)), (.29, .35, .95, (184, 154, 88)), (.75, .25, .95, (140, 79, 52)), (.79, .4, .95, (184, 154, 88)), (.71, .3, .5, (140, 79, 52)), (.36, .3, .5, (184, 154, 88))): D.line((x0*w, y0*w, x0*w, y1*w), fill=c, width=6)
    for x, y in ((.25, .55), (.21, .72), (.75, .6), (.79, .75), (.29, .62), (.71, .42)): D.ellipse([(x-.03)*w, (y-.03)*w, (x+.03)*w, (y+.03)*w], outline=(170, 50, 36), width=6)
    return np.asarray(im, np.float32), .6, 0., 0.
S_ = lambda t, col=ORO, k=.62, an=.78, b='Sans-Bold': (lambda im, D, e: texto(im, im.width/2, im.height*(.5+k/2), t, im.height*k, col, an=an, centro=True, b=b))
def p_num(im, D, e): w, h = im.size; D.rectangle((3, 3, w-4, h-4), outline=at.T_(rgb(ORO)), width=6); S_('151-3101', k=.52, an=.68)(im, D, e)
def p_oval(im, D, e): w, h = im.size; o = at.T_(rgb(ORO)); D.ellipse((2, 2, w-3, h-3), fill=(150, 34, 26), outline=o, width=6); D.ellipse((.14*w, .22*h, .86*w, .78*h), outline=o, width=3); texto(im, w/2, h*.56, 'Nº 574', h*.14, ORO, centro=True); texto(im, w/2, h*.185, 'M.T.M.', h*.09, ORO, centro=True); texto(im, w/2, h*.91, 'BARCELONA 1942', h*.075, ORO, centro=True, an=.8)
def p_rombo(im, D, e): w, h = im.size; a = (222, 178, 40); D.line([(w/2, 5), (w-5, h/2), (w/2, h-5), (5, h/2), (w/2, 5)], fill=a, width=5); texto(im, w/2, h*.60, '90', h*.22, '#deb228', centro=True)
def p_datos(im, D, e):
    w, h = im.size; D.rectangle((2, 2, w-3, h-3), outline=(222, 178, 40), width=3)
    for i, t in enumerate(('TARA  144 T.', 'FRENO AUTO  105 T.', 'PESO EN SERVICIO  163 T.')): texto(im, .05*w, h*(.30+.28*i), t, h*.13, '#deb228', b='Sans-Regular')
ROT = {'num': (.60, .20, 'rojo', 620, p_num), 'oval': (.34, .22, 'verde', 620, p_oval), 'rombo': (.20, .27, 'verde', 620, p_rombo), 'datos': (.60, .21, 'verde', 620, p_datos), 'frente1': (.56, .22, 'rojo', 620, S_('RENFE', k=.62, an=.68)), 'frente2': (.62, .22, 'rojo', 620, S_('151-3101', k=.62, an=.56)), 'faro': (.26, .14, 'negro', 620, S_('3101', '#d6d3c6', .60, .9)), 'tanque': (.62, .20, 'negro', 520, S_('3101', '#d6d3c6', .66, .95))}
PAL = {'verde': (NEG, .36, .05), 'verdeo': ('#141516', .45, .05), 'rojo': (ROJO, .42, 0), 'negro': ('#141516', .55, .05), 'mate': ('#1b1b1b', .85, 0), 'humo': ('#1c1d1f', .5, .15), 'gris': ('#303234', .6, .1), 'cilindro': ('#1d1f21', .45, .15), 'acero': ('#8d8a84', .38, .85), 'pulido': ('#c6c6c4', .2, 1), 'llanta': ('#a39c8e', .5, .1), 'rueda': ('#1d1f21', .55, .1), 'bronce': ('#8a744a', .4, .7), 'laton': ('#b89a58', .28, .9), 'cobre': ('#8c4f34', .4, .8), 'tubo': ('#232527', .5, .25), 'blanco': ('#d9d9d4', .4, 0), 'barra': ('#c4c1b8', .45, .2), 'techo': ('#26282a', .7, 0), 'oxido': ('#5b4335', .8, .2), 'polvo': ('#3e382f', .9, .1), 'bastidor': ('#1a1b1c', .7, .1), 'cuero': ('#2a211b', .8, 0), 'esfera': ('#e6e2d4', .4, 0), 'optica': ('#d3d8da', .12, .9), 'goma': ('#5a5348', .9, 0), 'cubierta': ('#4d4b46', .85, .05), 'interior': ('#3a4038', .75, 0), 'biela': ('#8f3027', .42, .1), 'hueso': ('#d8d4c6', .6, 0), 'visera': ('#232527', .65, 0)}
A = at.Atlas('T_151F', SAL, [], ROT, pal=PAL, base_lado='verde', z=(0, 1), largo=1., K=100, KT=100, des=1., zonas={'cal': (3622, int(3.30*K), z_cal), 'ten': (3070, int(2.14*K), z_ten), 'cab': (770, int(2.14*K), z_cab), 'apr': (300, 300, z_apr), 'hog': (420, 420, z_hog), 'carb': (400, 400, z_carb)}, mugre=.8)
# ---- lo que espera el codigo de la 242F
N, sw, uv_rect, main = A.N, A.sw, A.uv_rect, A.pintar; RECT = {k: r for k, r in A.RECT.items() if k[0] != '#'}; APR, HOG, CARB = (A.RECT['#'+k] for k in ('apr', 'hog', 'carb'))
def _uv(k, Q, d, b): return A.uv_zona(k, float(np.clip((d-Q[0])/(Q[1]-Q[0]), 0, 1)), float(np.clip(b, 0, 1)))
def uv_cal(d, t): return _uv('cal', CAL, d, t/CAL[3])
def uv_ten(d, z): return _uv('ten', TEN, d, (TEN[3]-z)/(TEN[3]-TEN[2]))
def uv_cab(d, z): return _uv('cab', CAB, d, (CAB[3]-z)/(CAB[3]-CAB[2]))
if __name__ == '__main__': main()
