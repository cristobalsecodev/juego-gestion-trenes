"""Atlas de 4096 x 2048 de la plataforma MM1: costados rotulados, chapa, bajos, madera del piso y testeros."""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
N, H = 4096, 2048; LM = 12.6; K = N/LM                 # px por metro
Z0, Z1 = .48, 1.40; HS = int((Z1-Z0)*K)                # tira lateral: una por costado
ROJO = (2*(HS+8), 480); SUCIO = (ROJO[0]+488, 300); INT = (SUCIO[0]+308, 330)     # nombres de la TT4: chapa pintada, bajos y (aqui) madera
PY = INT[0]+338; PC = 60; TEST = (1300, PY, 958, 170)  # testero rotulado (2,90 x 0,50 m)
PAL = {'negro':('#1b1a19',.65,0),'acero':('#85827d',.38,.9),'pulido':('#c3c4c4',.2,1),'rueda':('#3a2c25',.75,.25),'muelle':('#3b322d',.62,.2),'goma':('#121212',.85,0),'hierro':('#4a4540',.6,.5),
 'blanco':('#d9d6cc',.5,0),'tope':('#2f2f2e',.42,.6),'grasa':('#1a1714',.35,.1),'polvo':('#33291f',.85,0),'zapata':('#4a3a30',.8,.3),'farol':('#8d1f18',.4,0),'carril':('#5a4538',.55,.5)}
names = list(PAL)
def sw(n): return ((names.index(n)*PC+PC/2)/N, 1-(PY+PC/2)/H)
def uv_lado(y, z, s): r = 0 if s > 0 else HS+8; return (np.clip((s*y+LM/2)*K, 1, N-1)/N, 1-(r+np.clip((Z1-z)*K, 1, HS-1))/H)
def uv_zona(Z, u, v):
    def esp(t, L): t = abs(t) % (2*L); return min(t, 2*L-t)
    return (np.clip(esp(u, LM)*K, 2, N-2)/N, 1-(Z[0]+2+np.clip(esp(v, (Z[1]-6)/K)*K, 0, Z[1]-6))/H)
def uv_rect(R, a, b): return ((R[0]+3+a*(R[2]-6))/N, 1-(R[1]+3+(1-b)*(R[3]-6))/H)
NUM = '250.137'

def main():
    import comun as c_; ruido, mix, sm, rgb = c_.ruido, c_.mix, c_.sm, c_.rgb
    col = np.zeros((H, N, 3), np.float32)+rgb('#4c5255'); rough = np.full((H, N), .6, np.float32); metal = np.zeros((H, N), np.float32); hgt = np.zeros((H, N), np.float32)
    GR = [rgb(h) for h in ('#4f575b', '#626a6d', '#3f4649')]; OX = rgb('#5b3a29'); POLVO = rgb('#5a5146')
    F = lambda h, n='Sans-Bold': ImageFont.truetype(f'/usr/share/fonts/truetype/liberation/Liberation{n}.ttf', int(h*K*1.38)); W = (214, 211, 202); A = (205, 160, 40)
    def rotular(c, dibuja, n1, st):                    # letras algo gastadas
        im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); dibuja(ImageDraw.Draw(im)); t = np.asarray(im, np.float32); ch = np.abs(t-c).sum(2) > 12; return mix(c, t, np.clip(.88-.12*n1-.08*st, .45, 1)*ch)
    for row, s in ((0, 1), (1, -1)):
        o = row*(HS+8); h = HS+8; c, r, R, st, m = c_.pintura(h, N, GR, OX, 100+row*20); y = s*((np.arange(N)+.5)/K-LM/2); z = Z1-(np.arange(h)+.5)/K; Y, Zz = np.meshgrid(y.astype(np.float32), z.astype(np.float32))
        n1 = ruido(h, N, 40, 25, 150+row); bajo = np.interp(np.abs(Y), (1.2, 2.42, 5.75, 6.16), (.53, .905, .905, .83)).astype(np.float32)
        p = np.clip((.34*sm(.22, 0, Zz-bajo)+.22*sm(1.24, 1.34, Zz))*(1+.5*st+.35*n1)+.05, 0, .7); c = mix(c, POLVO, p); r += .2*p
        c = mix(c, OX, np.clip(.45*sm(1.1, 2.4, st+.4*n1)*sm(.75, 1.33, Zz), 0, .5))                          # oxido que baja de los carriles
        px = lambda yy, zz: (int((s*yy+LM/2)*K), int((Z1-zz)*K))
        cv2.polylines(R, [np.array([px(a, b) for a, b in ((-2.78, 1.12), (-1.2, .61), (1.2, .61), (2.70, 1.12))], np.int32)], True, 1.3, 3, cv2.LINE_AA)   # platabanda del vientre
        for yy in (-4.9, -3.0, 3.0, 4.9): cv2.line(R, px(yy, 1.33), px(yy, .91), .8, 2, cv2.LINE_AA)
        def dib(d):
            X = lambda q: (q+LM/2)*K; Q = lambda q: (Z1-q)*K; T = lambda x, zz, t, h_, col_=W: d.text((X(x), Q(zz)), t, font=F(h_), fill=col_)
            def mm(x, zz, h_): T(x, zz, 'MM', h_); w = F(h_).getlength('MM')/K; T(x+w+.01, zz, 'fv', h_*.55); T(x+w+h_*.75, zz, NUM, h_)
            mm(-5.25, 1.25, .11); mm(3.45, 1.25, .11)
            T(-.30, 1.27, 'R.', .15); T(.12, 1.27, 'N.', .15); d.rectangle((X(.015), Q(1.27), X(.04), Q(.62)), fill=W)
            for i in (0, 1):                           # velocidad admitida, en rombos amarillos
                x, q = X(1.42+i*.25), Q(1.10); e = .125*K; d.polygon([(x, q-e*1.25), (x+e, q), (x, q+e*1.25), (x-e, q)], fill=A); f = F(.055); d.text((x-f.getlength('100')/2, q-.042*K), '100', font=f, fill=(40, 38, 34))
            T(2.05, 1.25, 'TARA', .06); T(2.70, 1.25, '33 500 k', .06); T(2.05, 1.15, 'CARGA MÁX.', .06); T(2.70, 1.15, '60 000 k', .06)
            T(-1.62, 1.25, '13,70 m', .055); T(-1.62, 1.15, '7,80 m', .055); T(-5.95, 1.25, 'REV', .055)
        sl = slice(o, o+h); col[sl] = rotular(c, dib, n1, st); rough[sl] = r; hgt[sl] = R
    zona = lambda Z: slice(Z[0], Z[0]+Z[1])
    c, r, R, st, m = c_.pintura(ROJO[1], N, GR, OX, 300); p = np.clip(.12+.10*ruido(ROJO[1], N, 30, 30, 310)+.05*st, 0, .45); q = zona(ROJO); col[q] = mix(c, POLVO, p); rough[q] = r+.1*p; hgt[q] = R
    h = SUCIO[1]; c, r, R, st, m = c_.pintura(h, N, [rgb(x) for x in ('#33312f', '#3e3b37', '#282624')], OX, 400); n = ruido(h, N, 14, 14, 410); f = ruido(h, N, 2.2, 2.2, 411); q = zona(SUCIO)
    col[q] = mix(c, rgb('#463a2f'), np.clip(.35+.16*n+.05*f, .08, .75)); rough[q] = .76+.06*n; hgt[q] = .10*n+.12*f
    # madera vieja: veta a lo largo de u, grietas y manchas de grasa
    h = INT[1]; ve = ruido(h, N, 170, 1.6, 500); v2 = ruido(h, N, 90, 5, 501); n = ruido(h, N, 40, 30, 502); g = ruido(h, N, 60, 50, 503); q = zona(INT)
    c = mix(np.broadcast_to(rgb('#5e5348'), (h, N, 3)), rgb('#8a7c6a'), np.clip(.4+.22*ve+.18*v2, 0, 1)); c = mix(c, rgb('#2c2621'), np.clip(sm(1.5, 2.3, -ve)*.8+.35*sm(.9, 1.9, g), 0, .85)); col[q] = mix(c, POLVO, np.clip(.2+.15*n, 0, .5)); rough[q] = .85-.12*sm(.9, 1.9, g); hgt[q] = .45*ve+.3*v2
    for i, k in enumerate(names):
        hx, r_, m_ = PAL[k]; q = (slice(PY, PY+PC), slice(i*PC, (i+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_
    # testero
    gx, gy, gw, gh = TEST; c, r, R, st, m = c_.pintura(gh, gw, GR, OX, 600); c = mix(c, POLVO, np.clip(.12+.1*m, 0, .4)); mp = gw/2.90
    def dt(d):
        F2 = lambda h_: ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', int(h_*mp*1.38)); C = lambda x, z_, t, h_: d.text(((x+1.45)*mp-F2(h_).getlength(t)/2, (.5-z_)*mp), t, font=F2(h_), fill=W)
        C(-.28, .37, 'R.', .19); C(.28, .37, 'N.', .19)
        for x in (-.92, .92): C(x, .37, 'MM', .085); C(x, .24, NUM, .085)
    q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = rotular(c, dt, m, st); rough[q] = r; hgt[q] = R
    c_.guardar(SAL, 'MM1', col, rough, metal, hgt)
if __name__ == '__main__': sys.path.insert(0, AQUI); main()
