"""Atlas de 4096 de la Renfe 310-039: costados rotulados, frente de la cabina, testero del capo, techo, pinturas lisas y bajos."""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
N = H = 4096; LM = 12.8; K = N/LM                       # 320 px por metro
Z0, Z1 = 1.20, 4.35; HS = int((Z1-Z0)*K)                # costados: uno por lado
FRE, COL, TEC = (0, 2032, 1024, HS), (1032, 2032, 576, HS), (1616, 2032, 2480, HS)    # x, y, ancho, alto
ROJO, SUCIO, INT = (3046, 328), (3376, 328), (3706, 328)             # nombres de la TT4: pintura roja, bajos y pintura gris
PY = 4038; PC = 56
PAL = {'negro':('#191817',.6,0),'acero':('#85827d',.38,.9),'pulido':('#c3c4c4',.2,1),'rueda':('#3a2c25',.75,.25),'muelle':('#3b322d',.62,.2),'goma':('#121212',.85,0),'hierro':('#4a4540',.6,.5),
 'baranda':('#b3242b',.45,0),'grasa':('#1a1714',.35,.1),'polvo':('#33291f',.85,0),'zapata':('#4a3a30',.8,.3),'farol':('#8d1f18',.35,0),'amarillo':('#d2a21f',.5,0),'blanco':('#d9d6cb',.5,0),
 'optica':('#e6e2d3',.12,.2),'cromo':('#b9babb',.18,1),'interior':('#7f979b',.7,0),'mesa':('#2b6690',.5,0),'suelo':('#3a3b3c',.8,0),'asiento':('#25262a',.8,0),'escape':('#5d2f25',.85,.2),'gris':('#a5b1b4',.5,0),'azul':('#2c5f9c',.5,0),'reja':('#5a605c',.6,.4)}
names = list(PAL)
def sw(n): return ((names.index(n)*PC+PC/2)/N, 1-(PY+PC/2)/H)
def uv_lado(y, z, s): r = 0 if s > 0 else HS+8; return (np.clip((s*y+LM/2)*K, 1, N-1)/N, 1-(r+np.clip((Z1-z)*K, 1, HS-1))/H)
def esp(t, L): t = abs(t) % (2*L); return min(t, 2*L-t)
def uv_zona(Z, u, v): return (np.clip(esp(u, LM)*K, 2, N-2)/N, 1-(Z[0]+2+np.clip(esp(v, (Z[1]-6)/K)*K, 0, Z[1]-6))/H)
def uv_rect(R, u, v): return ((R[0]+np.clip(u*K, 1, R[2]-1))/N, 1-(R[1]+np.clip(v*K, 1, R[3]-1))/H)
def uv_plano(c, p):                                     # proyecciones que no son del costado
    if c == '@frente': return uv_rect(FRE, p[0]+1.6, Z1-p[2])
    if c == '@cola': return uv_rect(COL, .9-p[0], Z1-p[2])
    return uv_rect(TEC, esp(p[1]+6.4, TEC[2]/K-.02), p[0]+1.55)
PUERTAS = [4.33, 3.78, 3.24, 2.72, 1.92, 1.46, 1.0, .52, .04, -.50, -1.05, -1.50, -1.96, -2.42]        # juntas de las puertas del motor
MANILLAS = [3.88, 3.12, 2.51, 1.57, 1.10, .40, -.14, -.65, -1.79, -2.26]; CAPOTA = [2.71, 1.87, .99, .12, -1.06, -2.44]
PERS = [(-1.46, -1.11), (-1.90, -1.55), (-2.36, -2.00)]; ZPER = [(1.66, 2.27), (2.35, 2.87)]                             # persianas
RAD = (4.42, 5.58, 1.52, 2.38); NUM, UIC = ('310', '039'), '310-039-3'

def main():
    sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as c_; ruido, mix, sm, rgb = c_.ruido, c_.mix, c_.sm, c_.rgb
    col = np.zeros((H, N, 3), np.float32)+rgb('#a5b1b4'); rough = np.full((H, N), .5, np.float32); metal = np.zeros((H, N), np.float32); hgt = np.zeros((H, N), np.float32)
    GR = [rgb(h) for h in ('#a7b3b6', '#b4bfc1', '#96a2a3')]; RJ = [rgb(h) for h in ('#b0202a', '#bd2c33', '#981b24')]; NE = [rgb(h) for h in ('#3a3b3a', '#454644', '#2d2e2d')]
    OX, POLVO, NEGRO = rgb('#6a3b22'), rgb('#76695a'), rgb('#17181a')
    fnt = lambda h, b=True, it=False: ImageFont.truetype('/usr/share/fonts/truetype/liberation/Liberation'+('Serif-Italic' if it else 'Sans-Bold' if b else 'Sans-Regular')+'.ttf', max(6, int(h*K*1.38)))      # h = altura de la mayuscula en metros
    def escribe(d, x, y, t, f, c, est=1., centro=False):
        """texto con la mayuscula arriba en y (px), estrechado"""
        w = int(f.getlength(t))+8; im = Image.new('L', (w, int(f.size*1.4))); b = f.getbbox('H'); ImageDraw.Draw(im).text((2, -b[1]), t, font=f, fill=255); im = im.resize((max(1, int(w*est)), im.size[1]), Image.LANCZOS); d.bitmap((int(x-(im.size[0]/2 if centro else 0)), int(y)), im, fill=tuple(int(v) for v in c))
    AM, W = (214, 170, 40), (222, 220, 210)
    for row, s in ((0, 1), (1, -1)):
        h = HS; o = row*(HS+8); y = s*((np.arange(N)+.5)/K-LM/2); z = Z1-(np.arange(h)+.5)/K; Y, Z = np.meshgrid(y.astype(np.float32), z.astype(np.float32))
        gr, r1, R1, st, m = c_.pintura(h, N, GR, OX, 100+row*20, .35); ro, r2, R2, st2, m2 = c_.pintura(h, N, RJ, rgb('#7a2a22'), 140+row*20, .25); ne, r3, R3, _, _ = c_.pintura(h, N, NE, OX, 180+row*20, .6); n1 = ruido(h, N, 40, 25, 190+row); fi = ruido(h, N, 5, 60, 195+row)
        cab = (Y < -3.13) | ((s < 0) & (Y < -2.55) & (Z < 2.24)); sill = Z < 1.437
        c = np.where(cab[..., None], ro, gr); r = np.where(cab, r2-.12, r1-.05); R = np.where(cab, R2, R1)*.6
        c = mix(c, POLVO, np.clip((.34*sm(1.85, 1.44, Z)+.05)*(1+.45*n1+.25*st), 0, .6)*np.where(cab, .55, 1))                       # polvo de abajo
        c = mix(c, rgb('#8a6a42'), np.clip(sm(3.36, 3.64, Z)*.50*(1+.5*n1)+sm(.7, 2.2, fi)*.40*sm(2.5, 3.5, Z), 0, .75)*~cab)              # cerco ocre y churretes desde la capota
        c = mix(c, NEGRO, np.clip(.45*np.exp(-((Y-1.75)/.35)**2)*sm(-.6, 1.6, fi)*sm(2.2, 3.5, Z), 0, .5)*~cab)                                   # hollin junto al escape
        c = np.where(sill[..., None], mix(ne, POLVO, np.clip(.14+.10*n1, 0, .4)), c); r = np.where(sill, .62, r)
        def raya(y0, y1, z0, z1, a=.75, tono=rgb('#2b2a28')):                                   # junta: linea oscura hundida
            q = (Y > min(y0, y1)) & (Y < max(y0, y1)) & (Z > z0) & (Z < z1); c[q] = c[q]*(1-a)+tono*a; R[q] -= 1.6
        w = .0055
        for k in PUERTAS: raya(k-w, k+w, 1.50, 3.03)
        raya(-2.52, 4.35, 3.024, 3.036); raya(-2.52, 4.35, 1.497, 1.507); raya(-3.13, 5.8, 3.072, 3.086, .85)
        for k in CAPOTA: raya(k-w, k+w, 3.08, 3.7, .7)
        for k in PUERTAS: q = np.exp(-np.abs(Y-k)/.02)*(Z < 3.02)*(Z > 1.5)*(Y > -3.1)*sm(0, 1.5, fi+.5*n1); c[...] = mix(c, OX, np.clip(q*.45, 0, .5))        # oxido en las juntas
        for a, b in ((4.35, 5.68),):                                                          # tapa sobre el radiador
            raya(a, b, 2.70, 2.706); raya(a, b, 2.495, 2.503); raya(a, b, 2.985, 2.993); raya(a-w, a+w, 2.5, 2.99); raya(b-w, b+w, 2.5, 2.99)
        a, b, z0, z1 = RAD; q = (Y > a) & (Y < b) & (Z > z0) & (Z < z1); al = ((np.abs((Y-a) % .043) < .006) | (np.abs((Z-z0) % .043) < .006)); ve = np.abs((Y-a) % .115) < .03
        c[q] = np.where(al[q][:, None], rgb('#6d6a60'), np.where(ve[q][:, None], rgb('#2f2a25'), rgb('#141312')))*(1+.08*n1[q])[:, None]; R[q] = np.where(al[q], 1.5, 0); r[q] = .7                                                               # malla del radiador
        for a, b in PERS:
            for z0, z1 in ZPER: q = (Y > a) & (Y < b) & (Z > z0) & (Z < z1); c[q] = rgb('#2a1f1a')*(1+.1*n1[q])[:, None]; R[q] = 0; r[q] = .8
        for a, b, z0, z1 in ((-4.91, -3.17, 1.455, 2.155),): raya(a, b, z0, z0+.007, .6); raya(a, b, z1, z1+.007, .6); raya(a-w, a+w, z0, z1, .6); raya(b-w, b+w, z0, z1, .6)            # tapa bajo la cabina
        raya(-5.79, -3.13, 2.196, 2.202, .45); raya(-5.45, -3.13, 2.993, 3.0, .35)
        im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); d = ImageDraw.Draw(im); X = lambda q_: (q_+LM/2)*K; Q = lambda zz: (Z1-zz)*K
        T = lambda x, zz, t, h_, c__, est=1., centro=False, **k: escribe(d, X(x), Q(zz), t, fnt(h_, **k), c__, est, centro)
        x0 = -.92 if s > 0 else -4.17                                                       # el numero grande: 310 a gran tamano y .039
        for i, t in enumerate(NUM[0]): T(x0+.41+.83*i, 2.83, t, 1.185, NEGRO, .90, True)
        d.ellipse((X(x0+2.52), Q(1.80), X(x0+2.69), Q(1.63)), fill=tuple(int(v) for v in NEGRO))
        for i, t in enumerate(NUM[1]): T(x0+2.95+.47*i, 2.225, t, .585, NEGRO, 1., True)
        cx = -s*4.02 if s > 0 else 4.02                                                     # cabina: numero, emblema de Cargas y letrero
        T(cx, 1.66, UIC, .095, AM, .92, True); ce = (118, 188, 208); xe = (-4.10 if s > 0 else 4.02)
        d.rectangle((X(xe-.17), Q(2.87), X(xe+.17), Q(2.66)), fill=ce); d.rectangle((X(xe-.21), Q(2.66), X(xe+.21), Q(2.50)), fill=ce); RO = (178, 34, 42)
        d.line([(X(xe-.17), Q(2.70)), (X(xe), Q(2.80)), (X(xe+.17), Q(2.70))], fill=RO, width=11); d.line([(X(xe-.17), Q(2.67)), (X(xe-.17), Q(2.565)), (X(xe+.17), Q(2.565)), (X(xe+.17), Q(2.67))], fill=RO, width=9)
        for i, t in enumerate(('Cargas', 'Renfe')): T(xe-.19, 2.40-.125*i, t, .085, (150, 120, 122), 1., it=True)
        if s > 0:                                                                            # doble flecha de Renfe, detras de la cabina
            for k, cc in ((1, (222, 184, 60)), (-1, (92, 150, 190))): a = lambda u, v: (X(-2.78+k*u), Q(2.72+k*v)); d.polygon([a(-.14, .015), a(.03, .015), a(-.05, .11), a(.03, .16), a(.15, .015), a(.15, .005), a(-.14, .005)], fill=cc)
        sg = lambda y_: s*y_
        def caja(yc, an, z0, z1): d.rectangle((X(sg(yc)-an/2), Q(z1), X(sg(yc)+an/2), Q(z0)), outline=AM, width=2)                # rotulos amarillos del bastidor
        caja(-3.02, .22, 1.27, 1.395); T(sg(-3.02), 1.378, '110', .085, AM, .85, True); T(sg(-2.55), 1.388, '+12,55 m+', .036, AM, .9, True); T(sg(-2.55), 1.328, '-6,95 m-', .036, AM, .9, True)
        caja(-3.70, .40, 1.27, 1.395); [T(sg(-3.70)-.18, 1.383-.037*i, t, .022, AM) for i, t in enumerate(('PESOS DE FRENO', 'Ch-R/P   G  45 tm', '               P  53 tm'))]; caja(-1.75, .50, 1.285, 1.38); [T(sg(-1.75)-.235, 1.366-.038*i, t, .022, AM, .74) for i, t in enumerate(('FRENO DE ESTACIONAMIENTO  17 tm', 'FRENO MANUAL SIN CARGA  11 tm'))]
        for yc in (-3.42, 3.45): d.line((X(sg(yc)-.05), Q(1.385), X(sg(yc)+.05), Q(1.385)), fill=AM, width=5); d.line((X(sg(yc)), Q(1.385), X(sg(yc)), Q(1.345)), fill=AM, width=5)
        t = np.asarray(im, np.float32); ch = np.abs(t-np.clip(c, 0, 255)).sum(2) > 10; c = mix(c, t, np.clip(.93-.05*n1-.05*st, .55, 1)*ch)
        for k in PUERTAS: q = (np.abs(Y-k) < .004) & (Z > 1.5) & (Z < 3.03); c[q] = c[q]*.4+rgb('#2b2a28')*.6                                            # las juntas cortan las letras
        sl = slice(o, o+h); col[sl] = c; rough[sl] = np.clip(r, .3, .9); hgt[sl] = R
    # ---- frente de la cabina, a la derecha +X
    def panel(Rz, tonos, oxi, seed, dano):
        x, y_, w_, h_ = Rz; c, r, R, st, m = c_.pintura(h_, w_, tonos, oxi, seed, dano); return (slice(y_, y_+h_), slice(x, x+w_)), c, r-.1, R*.6, st, m
    q, c, r, R, st, m = panel(FRE, RJ, rgb('#7a2a22'), 300, .3); X_, Z_ = np.meshgrid((np.arange(FRE[2])+.5)/K-1.6, Z1-(np.arange(HS)+.5)/K)
    c = mix(c, POLVO, np.clip(.30*sm(1.9, 1.44, Z_)+.16*sm(.4, 1.8, st)*sm(3.2, 2.2, Z_)+.04, 0, .5)); u = np.abs(X_)
    def rq(mask, a=.6): c[mask] = c[mask]*(1-a)+rgb('#2a1412')*a; R[mask] -= 1.6 if a < .8 else 0
    rq((np.abs(u-.38) < .0055) & (Z_ > 2.12) & (Z_ < 3.98)); rq((np.abs(Z_-3.98) < .0055) & (u < .38)); rq((np.abs(u-.95) < .005) & (Z_ < 2.13)); rq((np.abs(Z_-2.13) < .004) & (u < .95), .4)
    for k in range(6): xk = -.80+.32*k; rq((np.abs(X_-xk) < .10) & (np.abs((Z_-1.985) % .028-.014) < .006) & (Z_ > 1.97) & (Z_ < 2.05), .85)               # rendijas de ventilacion
    col[q] = c; rough[q] = r; hgt[q] = R
    # ---- testero del capo
    q, c, r, R, st, m = panel(COL, GR, OX, 330, .4); X_, Z_ = np.meshgrid(.9-(np.arange(COL[2])+.5)/K, Z1-(np.arange(HS)+.5)/K)
    c = mix(c, POLVO, np.clip(.34*sm(1.95, 1.44, Z_)+.20*sm(.3, 1.8, st)+.06, 0, .55)); im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); d = ImageDraw.Draw(im); escribe(d, .9*K, (Z1-2.50)*K, UIC, fnt(.075), AM, .92, True); col[q] = np.asarray(im, np.float32); rough[q] = r; hgt[q] = R
    # ---- techo y pasarelas: pintura tapada por oxido y grasa
    x, y_, w_, h_ = TEC; c, r, R, st, m = c_.pintura(h_, w_, [rgb(t) for t in ('#5b463a', '#6a5444', '#48372f')], rgb('#6e3f27'), 360, 1.); g = ruido(h_, w_, 9, 9, 366); c = mix(c, rgb('#857a6c'), np.clip(.14+.14*g, 0, .5)); col[y_:y_+h_, x:x+w_] = c; rough[y_:y_+h_, x:x+w_] = .85; hgt[y_:y_+h_, x:x+w_] = R*.5+.08*g
    # ---- pinturas lisas y bajos
    for (y_, h_), t, oxi, seed, dn in ((ROJO, RJ, rgb('#7a2a22'), 400, .3), (INT, GR, OX, 430, .4)):
        c, r, R, st, m = c_.pintura(h_, N, t, oxi, seed, dn); p = np.clip(.08+.08*ruido(h_, N, 30, 30, seed+8)+.05*st, 0, .4); col[y_:y_+h_] = mix(c, POLVO, p); rough[y_:y_+h_] = r-.05+.1*p; hgt[y_:y_+h_] = R*.5
    y_, h_ = SUCIO; c, r, R, st, m = c_.pintura(h_, N, [rgb(x) for x in ('#35312d', '#413b35', '#292623')], OX, 460); n = ruido(h_, N, 14, 14, 466); f = ruido(h_, N, 2.2, 2.2, 467); col[y_:y_+h_] = mix(c, rgb('#514233'), np.clip(.36+.16*n+.05*f, .08, .75)); rough[y_:y_+h_] = .78+.05*n; hgt[y_:y_+h_] = .10*n+.12*f
    for i, k in enumerate(names):
        hx, r_, m_ = PAL[k]; q = (slice(PY, PY+PC), slice(i*PC, (i+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_
    c_.guardar(SAL, '310', col, rough, metal, hgt)
if __name__ == '__main__': main()
