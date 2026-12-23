"""Atlas de 2048 px que comparten los carros de combate: verde, bajos con barro, acero de cadena, caras de rueda, rejillas y numeros."""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
N = H = 2048; LM = 6.4; K = N/LM                       # px por metro
ROJO = (0, 740); SUCIO = (748, 260); INT = (1016, 250) # nombres de la TT4: aqui verde, bajos y acero de cadena
PY = 1960; PC = 60; F = 330; YF = 1274
PAL = {'negro':('#1b1a19',.65,0),'acero':('#85827d',.38,.9),'hierro':('#3f3b36',.6,.5),'goma':('#232220',.88,0),'zapata':('#34312c',.9,0),'vidrio':('#1c2a2e',.08,0),'faro':('#c9ccc6',.12,.3),'piloto':('#7a1712',.35,0),'madera':('#75634b',.85,0),
 'cable':('#6b6660',.5,.7),'blanco':('#d9d6cc',.5,0),'lona':('#2b2c24',.95,0),'arma':('#252627',.4,.6),'amarillo':('#c79a1e',.5,0),'arena':('#6c6a50',.9,0),
 'crema':('#d2c7a0',.7,0),'naranja':('#b9682a',.7,0)}
names = list(PAL)
CARA = {k: (4+i*(F+6), YF, F, F) for i, k in enumerate(('AMX', 'US', 'PIN', 'TEN', 'REJA', 'MALLA'))}
ROT = {'N30': ('326', (4, 1612, 330, 150)), 'N47': ('114', (342, 1612, 330, 150)), 'N41': ('61-2-014', (680, 1612, 620, 150)), 'P30': ('ET 97316', (4, 1770, 300, 64)), 'P47': ('ET 52048', (312, 1770, 300, 64)), 'P41': ('ET 60127', (620, 1770, 300, 64))}
# lo que se anadio con el Leopardo 2E y el Pizarro, en el hueco que quedaba libre
G_ = 212; CARA |= {'LEO': (1312, 1616, G_, G_), 'PLE': (1530, 1616, G_, G_), 'PIZ': (1748, 1616, G_, G_), 'ERA': (4, 1840, 114, 114)}
ROT |= {'NLE': ('213', (1312, 1836, 300, 116)), 'NPZ': ('314', (1620, 1836, 300, 116)), 'PLE': ('ET 105217', (1312, 1960, 300, 64)), 'PPZ': ('ET 103068', (1620, 1960, 300, 64)), 'BAN': ('', (1930, 1836, 90, 60))}
def sw(n): return ((names.index(n)*PC+PC/2)/N, 1-(PY+PC/2)/H)
def uv_zona(Z, u, v):
    def esp(t, L): t = abs(t) % (2*L); return min(t, 2*L-t)
    return (np.clip(esp(u, LM)*K, 2, N-2)/N, 1-(Z[0]+2+np.clip(esp(v, (Z[1]-6)/K)*K, 0, Z[1]-6))/H)
def uv_rect(R, a, b): return ((R[0]+2+a*(R[2]-4))/N, 1-(R[1]+2+(1-b)*(R[3]-4))/H)
def main():
    sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as c_; ruido, mix, sm, rgb = c_.ruido, c_.mix, c_.sm, c_.rgb
    col = np.zeros((H, N, 3), np.float32)+rgb('#454a34'); rough = np.full((H, N), .7, np.float32); metal = np.zeros((H, N), np.float32); hgt = np.zeros((H, N), np.float32); POLVO = rgb('#7d705a'); zona = lambda Z: slice(Z[0], Z[0]+Z[1])
    VERDE = [rgb(x) for x in ('#4a5036', '#565b3f', '#3d432e')]; OX = rgb('#4f3a2a')
    h = ROJO[1]; c, r, R, st, m = c_.pintura(h, N, VERDE, OX, 100, .30); q = zona(ROJO); col[q] = mix(c, POLVO, np.clip(.08+.06*ruido(h, N, 40, 40, 110)+.03*st, 0, .3)); rough[q] = r+.12; hgt[q] = R+.05*ruido(h, N, 2, 2, 111)
    h = SUCIO[1]; c, r, R, st, m = c_.pintura(h, N, [rgb(x) for x in ('#34382a', '#3f4230', '#2a2d22')], OX, 200); n = ruido(h, N, 18, 14, 210); q = zona(SUCIO); col[q] = mix(c, rgb('#6a5c47'), np.clip(.32+.2*n, .03, .75)); rough[q] = .86; hgt[q] = .3*n
    h = INT[1]; a = ruido(h, N, 14, 9, 300); b = ruido(h, N, 4, 4, 301); q = zona(INT); c = mix(np.broadcast_to(rgb('#4d443a'), (h, N, 3)), rgb('#6d4b34'), np.clip(.35+.25*a, 0, .8)); col[q] = mix(c, rgb('#7b6d58'), np.clip(.2+.2*b, 0, .5)); rough[q] = .74; metal[q] = .35; hgt[q] = .3*b
    # caras de rueda: relieve y suciedad en coordenadas polares
    y, x = np.mgrid[0:F, 0:F]; X = (x-F/2+.5)/(F/2); Y = -(y-F/2+.5)/(F/2); rr = np.hypot(X, Y); an = np.arctan2(Y, X)
    def tornillos(n, rad, t, f=0): return np.max([sm(t, t*.6, np.hypot(X-rad*np.cos(2*np.pi*i/n+f), Y-rad*np.sin(2*np.pi*i/n+f))) for i in range(n)], 0)
    def radios(n, w, f=0): d = np.abs((an-f+np.pi/n) % (2*np.pi/n)-np.pi/n)*rr; return sm(w, w*.55, d)
    for k in ('AMX', 'US', 'PIN', 'TEN'):
        g = np.zeros((F, F), np.float32); hueco = g.copy()
        if k == 'AMX': g = 14*radios(5, .075, .3)*sm(.95, .85, rr)*sm(.28, .36, rr)+16*sm(.36, .32, rr)+5*tornillos(8, .26, .035)+8*sm(.16, .13, rr)
        if k == 'US': g = 12*sm(.62, .56, rr)-9*sm(.17, .13, np.abs(rr-.75))+7*tornillos(10, .46, .05)+12*sm(.30, .26, rr)+5*tornillos(8, .22, .03)
        if k == 'PIN': hueco = tornillos(8, .66, .15); g = 6*tornillos(16, .90, .03)-16*hueco+12*sm(.42, .37, rr)+6*tornillos(10, .32, .04)
        if k == 'TEN': hueco = sm(.86, .82, rr)*sm(.40, .44, rr)*(1-radios(8, .10)); g = -18*hueco+10*sm(.36, .32, rr)+6*tornillos(8, .26, .04)
        s = CARA[k]; q = (slice(s[1], s[1]+F), slice(s[0], s[0]+F)); c, r, R, st, m = c_.pintura(F, F, VERDE, OX, 400+len(k)*7, .5); n = ruido(F, F, 16, 16, 420)
        c = mix(c, rgb('#6f624c'), np.clip(.24+.12*n+.02*np.clip(-g, 0, 12), .05, .6)); col[q] = mix(c, rgb('#15140f'), hueco*.9)*(1+.012*np.clip(g, -14, 22))[..., None]; rough[q] = .82; hgt[q] = g*.55
    s = CARA['REJA']; q = (slice(s[1], s[1]+F), slice(s[0], s[0]+F)); b = np.broadcast_to(sm(.30, .42, np.abs((x*12/F) % 1-.5)), (F, F)); col[q] = mix(np.broadcast_to(rgb('#14140f'), (F, F, 3)), VERDE[0], b*.95+.02); rough[q] = .75; hgt[q] = 8*b
    s = CARA['MALLA']; q = (slice(s[1], s[1]+F), slice(s[0], s[0]+F)); b = np.maximum(sm(.34, .44, np.abs(((x+y)*13/F) % 1-.5)), sm(.34, .44, np.abs(((x-y)*13/F) % 1-.5))); col[q] = mix(np.broadcast_to(rgb('#1a1812'), (F, F, 3)), VERDE[0], b); rough[q] = .75; hgt[q] = 5*b
    # caras de rueda del Leopardo y del Pizarro, y losa del blindaje anadido del Pizarro
    Y, X = np.mgrid[0:G_, 0:G_]; X = (X-G_/2+.5)/(G_/2); Y = -(Y-G_/2+.5)/(G_/2); rr = np.hypot(X, Y); an = np.arctan2(Y, X)
    for k in ('LEO', 'PLE', 'PIZ'):
        hueco = np.zeros((G_, G_), np.float32); aro = hueco.copy()
        if k == 'LEO': g = 6*sm(.90, .86, rr)-7*sm(.12, .08, np.abs(rr-.72))+5*tornillos(8, .46, .045)+12*sm(.26, .22, rr)+4*sm(.11, .08, rr); aro = sm(.035, .02, np.abs(rr-.955))
        if k == 'PLE': hueco = sm(.80, .77, rr)*sm(.44, .47, rr)*(1-radios(10, .055)); g = -14*hueco+7*tornillos(20, .88, .03)+6*sm(.42, .38, rr)+6*tornillos(10, .33, .035)+5*sm(.18, .14, rr)
        if k == 'PIZ': g = 7*sm(.88, .84, rr)-6*sm(.13, .08, np.abs(rr-.66))+10*sm(.46, .42, rr)+5*tornillos(10, .37, .035)+6*sm(.24, .20, rr)
        s = CARA[k]; q = (slice(s[1], s[1]+G_), slice(s[0], s[0]+G_)); c, r, R, st, m = c_.pintura(G_, G_, VERDE, OX, 440+len(k), .4); n = ruido(G_, G_, 12, 12, 450)
        c = mix(c, rgb('#8a8168'), np.clip(.30+.12*n+.02*np.clip(-g, 0, 12), .05, .6)); c = mix(c, rgb('#c9c6b8'), aro*.8); col[q] = mix(c, rgb('#15140f'), hueco*.9)*(1+.012*np.clip(g, -14, 22))[..., None]; rough[q] = .8; hgt[q] = g*.45
        if k == 'LEO': col[q] = mix(col[q], rgb('#8e3324'), sm(.085, .06, rr))
    s = CARA['ERA']; e = s[2]; y, x = np.mgrid[0:e, 0:e]/(e-1.)*2-1; b = np.maximum(abs(x), abs(y)); q = (slice(s[1], s[1]+e), slice(s[0], s[0]+e)); c, r, R, st, m = c_.pintura(e, e, VERDE, OX, 470, .2)
    t = np.max([sm(.055, .03, np.hypot(x-a, y-d)) for a in (-.86, 0, .86) for d in (-.86, 0, .86) if a or d], 0); g = 5*sm(.72, .67, b)-9*sm(.94, .99, b)+3*t; col[q] = mix(c, rgb('#20231a'), .8*sm(.93, .98, b))*(.93+.028*g)[..., None]; rough[q] = .75; hgt[q] = g*.5
    for i, k in enumerate(names):
        hx, r_, m_ = PAL[k]; q = (slice(PY, PY+PC), slice(i*PC, (i+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_
    for k, (t, (gx, gy, gw, gh)) in ROT.items():
        if k == 'BAN': q = (slice(gy, gy+gh), slice(gx, gx+gw)); v = np.linspace(0, 1, gh)[:, None]; col[q] = np.where(((v > .27) & (v < .73))[..., None], rgb('#c79a1e'), rgb('#9a2a1c')); rough[q] = .6; continue
        placa = k[0] == 'P'; osc = k in ('NLE', 'NPZ'); im = Image.new('L', (gw, gh)); d = ImageDraw.Draw(im); f = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', 50 if placa else 108 if osc else 140)
        d.text((gw/2-f.getlength(t)/2, 4 if placa else -4 if osc else -8), t, font=f, fill=255); a = np.asarray(im, np.float32)/255; q = (slice(gy, gy+gh), slice(gx, gx+gw)); fondo = np.broadcast_to(rgb('#d6d3ca'), (gh, gw, 3)) if placa else col[200:200+gh, gx:gx+gw]
        col[q] = mix(fondo, rgb('#1a1a1a') if placa or osc else rgb('#cfccc0'), a*(1 if placa else np.clip(.9-.12*ruido(gh, gw, 5, 5, 500), .4, 1))); rough[q] = .6 if placa else rough[200:200+gh, gx:gx+gw]
    c_.guardar(SAL, 'Carros', col, rough, metal, hgt)
if __name__ == '__main__': main()
