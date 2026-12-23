"""Atlas de 4096 x 2048 de la plataforma PMM: costados rotulados, chapa verde, bajos, chapa lagrimada y rotulo del testero."""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
N, H = 4096, 2048; LM = 11.6; K = N/LM                 # px por metro
Z0, Z1 = .54, 1.21; HS = int((Z1-Z0)*K)                # tira lateral: una por costado
ROJO = (2*(HS+8), 560); SUCIO = (ROJO[0]+568, 330); INT = (SUCIO[0]+338, 420)     # nombres de la TT4: aqui verde, bajos y chapa lagrimada
PY = INT[0]+428; PC = 60; TEST = (1300, PY, 1460, 72)  # larguero alto del testero (2,92 x 0,14 m)
PAL = {'negro':('#1b1a19',.65,0),'acero':('#85827d',.38,.9),'pulido':('#c3c4c4',.2,1),'rueda':('#3a2c25',.75,.25),'muelle':('#3b322d',.62,.2),'goma':('#121212',.85,0),'hierro':('#4a4540',.6,.5),
 'crema':('#d8cfae',.55,0),'grasa':('#1a1714',.35,.1),'polvo':('#33291f',.85,0),'zapata':('#4a3a30',.8,.3),'farol':('#8d1f18',.4,0),'amarillo':('#c8951c',.5,0)}
names = list(PAL)
def sw(n): return ((names.index(n)*PC+PC/2)/N, 1-(PY+PC/2)/H)
def uv_lado(y, z, s): r = 0 if s > 0 else HS+8; return (np.clip((s*y+LM/2)*K, 1, N-1)/N, 1-(r+np.clip((Z1-z)*K, 1, HS-1))/H)
def uv_zona(Z, u, v):
    def esp(t, L): t = abs(t) % (2*L); return min(t, 2*L-t)
    return (np.clip(esp(u, LM)*K, 2, N-2)/N, 1-(Z[0]+2+np.clip(esp(v, (Z[1]-6)/K)*K, 0, Z[1]-6))/H)
def uv_rect(R, a, b): return ((R[0]+3+a*(R[2]-6))/N, 1-(R[1]+3+(1-b)*(R[3]-6))/H)
UIC, PMM, ZETA = '83 71 397 1 047-4', 'PMM ce3.073', 'Z-23374'     # numero verosimil de la serie, con su digito de control bien calculado
TABLA, MTAB = (-.72, .55, .80, 1.19), (1.05, 1.44, .86, 1.19)      # carteles colgados del larguero: q0, q1, z0, z1

def main():
    sys.path.insert(0, os.path.join(AQUI, '../../renfe_mm1/fuente')); import comun as c_; ruido, mix, sm, rgb = c_.ruido, c_.mix, c_.sm, c_.rgb
    col = np.zeros((H, N, 3), np.float32)+rgb('#5f6148'); rough = np.full((H, N), .6, np.float32); metal = np.zeros((H, N), np.float32); hgt = np.zeros((H, N), np.float32)
    VE = [rgb(h) for h in ('#64664a', '#74755a', '#50523b')]; OX = rgb('#5e3826'); POLVO = rgb('#6a5f4d')
    F = lambda h: ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', max(6, int(h*K*1.38))); W = (222, 220, 210); EST = .74      # letra estrechada, como la del vagon
    def escribe(d, x, y, t, f, col_, est=EST, centro=False):
        w = int(f.getlength(t))+4; im = Image.new('L', (w, int(f.size*1.3))); ImageDraw.Draw(im).text((2, 0), t, font=f, fill=255); im = im.resize((max(1, int(w*est)), im.size[1]), Image.LANCZOS); d.bitmap((int(x-(im.size[0]/2 if centro else 0)), int(y)), im, fill=col_)
    def rotular(c, dibuja, n1, st):                    # letras algo gastadas
        im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); dibuja(ImageDraw.Draw(im)); t = np.asarray(im, np.float32); ch = np.abs(t-c).sum(2) > 12; return mix(c, t, np.clip(.92-.10*n1-.06*st, .5, 1)*ch)
    for row, s in ((0, 1), (1, -1)):
        o = row*(HS+8); h = HS+8; c, r, R, st, m = c_.pintura(h, N, VE, OX, 100+row*20, .7); y = s*((np.arange(N)+.5)/K-LM/2); z = Z1-(np.arange(h)+.5)/K; Y, Zz = np.meshgrid(y.astype(np.float32), z.astype(np.float32)); n1 = ruido(h, N, 40, 25, 150+row)
        p = np.clip((.26*sm(1.02, .94, Zz)*(Zz > .93)+.30*sm(.75, .56, Zz))*(1+.5*st+.35*n1)+.05, 0, .7); c = mix(c, POLVO, p); r += .2*p
        c = mix(c, OX, np.clip(.75*sm(1.0, 2.2, st*.7+.8*n1)*sm(1.12, 1.19, Zz), 0, .8))                     # oxido del borde del piso
        def dib(d):
            X = lambda q: (q+LM/2)*K; Q = lambda q: (Z1-q)*K
            def T(x, zz, t, h_, col_=W, centro=False): escribe(d, X(x), Q(zz), t, F(h_), col_, centro=centro)
            def caja(x0, x1, z0, z1, c_=W, g=2): d.rectangle((X(x0), Q(z1), X(x1), Q(z0)), outline=c_, width=g)
            for x, t in ((-5.12, 'c'), (-4.12, 'b'), (-2.15, 'a'), (1.90, 'a'), (3.84, 'b'), (4.97, 'c')): T(x, 1.125, t, .085)
            caja(-5.03, -4.67, .985, 1.135); [T(-4.85, 1.13-.046*i, t, .032, centro=True) for i, t in enumerate(('PROHIBIDO CIRCULAR', 'CON', 'TESTEROS ABATIDOS'))]
            def cota(xc, t):
                T(xc, 1.095, t, .058, centro=True); w = F(.058).getlength(t)*EST/K/2+.02
                for e in (-1, 1): a, b = X(xc+e*w), X(xc+e*(w+.07)); d.line((a, Q(1.055), b, Q(1.055)), fill=W, width=3); p_ = b if '12' in t else a; g = -1 if (e > 0) == ('12' in t) else 1; d.line((p_, Q(1.055), p_+g*8, Q(1.055)-7), fill=W, width=3); d.line((p_, Q(1.055), p_+g*8, Q(1.055)+7), fill=W, width=3)
            cota(-4.40, '12.50m'); cota(4.28, '7.26m')
            T(-3.66, 1.12, 'Rmms '+UIC, .080); T(-1.99, 1.125, ZETA, .098); T(2.77, 1.13, PMM, .105)
            x, q = X(-1.20), Q(1.07); d.polygon([(x-.22*K, q), (x-.15*K, q-.055*K), (x+.15*K, q-.055*K), (x+.22*K, q), (x+.15*K, q+.055*K), (x-.15*K, q+.055*K)], outline=W, width=3); T(-1.20, 1.115, '37,0 m²', .062, centro=True)
            a, b, z0, z1 = TABLA; B0 = a+.03; f3 = z1-.035; caja(a+.36, b-.03, f3-.24, f3, g=3); caja(B0, a+.36, f3-.36, f3-.24, g=3); caja(a+.36, b-.03, f3-.36, f3-.24, g=3); caja(a+.26, a+.36, f3-.24, f3-.12, g=3); d.line((X(a+.36), Q(f3-.12), X(b-.03), Q(f3-.12)), fill=W, width=3)
            an = (b-.03-a-.36)/7; X7 = [a+.36+an*(i+.5) for i in range(7)]
            for i, t in enumerate(('A', 'B1', 'B2', 'C', 'D2', 'D3', 'D4')): T(X7[i], f3-.018, t, .075, centro=True); d.line((X(X7[i]+an/2), Q(f3-.02), X(X7[i]+an/2), Q(f3-.10)), fill=W, width=2) if i < 6 else None
            for i0, i1, t in ((0, 1, '41.4'), (2, 2, '50.9'), (3, 4, '58.9'), (5, 6, '68.9')): T((X7[i0]+X7[i1])/2, f3-.138, t, .066, centro=True); d.line((X(X7[i1]+an/2), Q(f3-.12), X(X7[i1]+an/2), Q(f3-.24)), fill=W, width=2)
            T(a+.31, f3-.138, 'S', .075, centro=True); T(a+.195, f3-.262, '120km/h', .066, centro=True); T((a+.36+b)/2, f3-.258, '00.0t', .075, centro=True)
            caja(.70, .98, 1.072, 1.155); T(.84, 1.145, '21 100 kg', .048, centro=True); caja(.70, .98, .99, 1.07, (178, 92, 66)); T(.84, 1.065, '20.0 t', .052, centro=True)
            a, b, z0, z1 = MTAB; caja(a+.03, b-.03, z0+.025, z1-.02, g=3)
            for i, t in enumerate(('       m    –t–', 'a-a   2   48 48', 'b-b   4   58 58', 'c-c   5   68 68')): T(a+.045, z1-.03-.066*i, t, .046)
            T(1.56, 1.135, 'APLICAR FRENO', .026); d.arc((X(1.58), Q(1.09), X(1.80), Q(1.03)), 180, 350, fill=W, width=3)
            caja(4.52, 4.80, 1.05, 1.10); T(4.53, 1.097, '6 REV V-869  15-11-11', .027); caja(4.52, 4.80, .99, 1.045); T(4.53, 1.042, '6 RS  27-11-12 +3M', .030); caja(5.33, 5.62, .985, 1.035); T(5.34, 1.032, '6 RSI  08-04-15', .034)
            T(.18, .80, 'FRENO KE-GP', .042); T(.18, .735, 'REGULADOR DRV 2A 600', .042)
        sl = slice(o, o+h); col[sl] = rotular(c, dib, n1, st); rough[sl] = r; hgt[sl] = R
    zona = lambda Z: slice(Z[0], Z[0]+Z[1])
    c, r, R, st, m = c_.pintura(ROJO[1], N, VE, OX, 300, .8); p = np.clip(.10+.10*ruido(ROJO[1], N, 30, 30, 310)+.05*st, 0, .45); q = zona(ROJO); col[q] = mix(c, POLVO, p); rough[q] = r+.1*p; hgt[q] = R
    h = SUCIO[1]; c, r, R, st, m = c_.pintura(h, N, [rgb(x) for x in ('#33312f', '#3e3b37', '#282624')], OX, 400); n = ruido(h, N, 14, 14, 410); f = ruido(h, N, 2.2, 2.2, 411); q = zona(SUCIO)
    col[q] = mix(c, rgb('#463a2f'), np.clip(.35+.16*n+.05*f, .08, .75)); rough[q] = .76+.06*n; hgt[q] = .10*n+.12*f
    # chapa lagrimada gastada: verde que asoma, oxido y polvo
    h = INT[1]; yy, xx = np.mgrid[0:h, 0:N].astype(np.float32); g1 = ruido(h, N, 60, 40, 500); g2 = ruido(h, N, 7, 7, 501); q = zona(INT); P_ = 22.; lag = np.zeros((h, N), np.float32)
    for k in (0, 1): u = (xx+k*P_/2) % P_-P_/2; v = (yy+k*P_/2) % P_-P_/2; a = (u+v)/1.414 if k else (u-v)/1.414; b = (u-v)/1.414 if k else (u+v)/1.414; lag = np.maximum(lag, sm(1.25, .6, np.hypot(a/6.5, b/1.9)))
    c = mix(np.broadcast_to(rgb('#57402f'), (h, N, 3)), rgb('#6b5a45'), np.clip(.45+.25*g1+.12*g2, 0, 1)); c = mix(c, VE[2], np.clip(sm(.6, 1.6, g1*.8-.5*g2)*.7, 0, .7)); c = mix(c, rgb('#8a7a66'), lag*.28); col[q] = c; rough[q] = .78-.18*lag; metal[q] = .15; hgt[q] = 2.2*lag+.08*g2
    for i, k in enumerate(names):
        hx, r_, m_ = PAL[k]; q = (slice(PY, PY+PC), slice(i*PC, (i+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_
    gx, gy, gw, gh = TEST; c, r, R, st, m = c_.pintura(gh, gw, VE, OX, 600, .8); mp = gw/2.92
    def dt(d):
        f = ImageFont.truetype(F(.1).path, int(.075*mp*1.38))
        for x in (-.92, .92): escribe(d, (x+1.46)*mp, gh*.5-.055*mp, PMM, f, W, .82, True)
    q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = rotular(c, dt, m, st); rough[q] = r; hgt[q] = R
    c_.guardar(SAL, 'PMM', col, rough, metal, hgt)
if __name__ == '__main__': main()
