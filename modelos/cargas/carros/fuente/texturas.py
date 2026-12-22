"""Atlas de 2048 px que comparten los carros de combate: verde, bajos con barro, acero de cadena, caras de rueda, rejillas y numeros."""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
N = H = 2048; LM = 6.4; K = N/LM                       # px por metro
ROJO = (0, 740); SUCIO = (748, 260); INT = (1016, 250) # nombres de la TT4: aqui verde, bajos y acero de cadena
PY = 1960; PC = 60; F = 330; YF = 1274
PAL = {'negro':('#1b1a19',.65,0),'acero':('#85827d',.38,.9),'hierro':('#3f3b36',.6,.5),'goma':('#232220',.88,0),'zapata':('#34312c',.9,0),'vidrio':('#1c2a2e',.08,0),'faro':('#c9ccc6',.12,.3),'piloto':('#7a1712',.35,0),'madera':('#75634b',.85,0),
 'cable':('#6b6660',.5,.7),'blanco':('#d9d6cc',.5,0),'lona':('#2b2c24',.95,0),'arma':('#252627',.4,.6),'amarillo':('#c79a1e',.5,0),'arena':('#6c6a50',.9,0)}
names = list(PAL)
CARA = {k: (4+i*(F+6), YF, F, F) for i, k in enumerate(('AMX', 'US', 'PIN', 'TEN', 'REJA', 'MALLA'))}
ROT = {'N30': ('326', (4, 1612, 330, 150)), 'N47': ('114', (342, 1612, 330, 150)), 'N41': ('61-2-014', (680, 1612, 620, 150)), 'P30': ('ET 97316', (4, 1770, 300, 64)), 'P47': ('ET 52048', (312, 1770, 300, 64)), 'P41': ('ET 60127', (620, 1770, 300, 64))}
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
    for i, k in enumerate(names):
        hx, r_, m_ = PAL[k]; q = (slice(PY, PY+PC), slice(i*PC, (i+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_
    for k, (t, (gx, gy, gw, gh)) in ROT.items():
        placa = k[0] == 'P'; im = Image.new('L', (gw, gh)); d = ImageDraw.Draw(im); f = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', 50 if placa else 140)
        d.text((gw/2-f.getlength(t)/2, 4 if placa else -8), t, font=f, fill=255); a = np.asarray(im, np.float32)/255; q = (slice(gy, gy+gh), slice(gx, gx+gw)); fondo = np.broadcast_to(rgb('#d6d3ca'), (gh, gw, 3)) if placa else col[200:200+gh, gx:gx+gw]
        col[q] = mix(fondo, rgb('#1a1a1a') if placa else rgb('#cfccc0'), a*(1 if placa else np.clip(.9-.12*ruido(gh, gw, 5, 5, 500), .4, 1))); rough[q] = .6 if placa else rough[200:200+gh, gx:gx+gw]
    c_.guardar(SAL, 'Carros', col, rough, metal, hgt)
if __name__ == '__main__': main()
