"""Atlas de 2048 px que comparten los vehiculos militares: verde, bajos con barro, lona y matriculas."""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); os.makedirs(SAL, exist_ok=True)
N = H = 2048; LM = 6.4; K = N/LM                       # px por metro
ROJO = (0, 800); SUCIO = (808, 300); INT = (1116, 640) # nombres de la TT4: aqui verde, bajos y lona
PY = 1764; PC = 60
PAL = {'negro':('#1b1a19',.65,0),'acero':('#85827d',.38,.9),'hierro':('#3f3b36',.6,.5),'goma':('#1d1c1a',.88,0),'barro':('#4b4236',.92,0),'vidrio':('#1c2526',.08,0),'faro':('#c9ccc6',.12,.3),'ambar':('#b5661a',.35,0),
 'piloto':('#7a1712',.35,0),'madera':('#8a6f4c',.85,0),'cable':('#6b6660',.5,.7),'blanco':('#d9d6cc',.5,0),'asiento':('#3c3b2c',.9,0),'gancho':('#a8801c',.5,.1)}
names = list(PAL); ROT = {n: (8+i*250, 1840, 240, 60) for i, n in enumerate(('P1', 'P2', 'P3', 'J1', 'AGUA'))}
TXT = {'P1': 'ET 30461', 'P2': 'ET 30462', 'P3': 'ET 30463', 'J1': 'ET 20417', 'AGUA': 'AGUA'}
def sw(n): return ((names.index(n)*PC+PC/2)/N, 1-(PY+PC/2)/H)
def uv_zona(Z, u, v):
    def esp(t, L): t = abs(t) % (2*L); return min(t, 2*L-t)
    return (np.clip(esp(u, LM)*K, 2, N-2)/N, 1-(Z[0]+2+np.clip(esp(v, (Z[1]-6)/K)*K, 0, Z[1]-6))/H)
def uv_rect(R, a, b): return ((R[0]+2+a*(R[2]-4))/N, 1-(R[1]+2+(1-b)*(R[3]-4))/H)
def main():
    sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as c_; ruido, mix, sm, rgb = c_.ruido, c_.mix, c_.sm, c_.rgb
    col = np.zeros((H, N, 3), np.float32)+rgb('#3f4430'); rough = np.full((H, N), .7, np.float32); metal = np.zeros((H, N), np.float32); hgt = np.zeros((H, N), np.float32); POLVO = rgb('#7d705a'); zona = lambda Z: slice(Z[0], Z[0]+Z[1])
    h = ROJO[1]; c, r, R, st, m = c_.pintura(h, N, [rgb(x) for x in ('#414a32', '#4d563b', '#363e2b')], rgb('#4a3a2b'), 100, .45); q = zona(ROJO); col[q] = mix(c, POLVO, np.clip(.07+.06*ruido(h, N, 40, 40, 110)+.03*st, 0, .3)); rough[q] = r+.12; hgt[q] = R
    h = SUCIO[1]; c, r, R, st, m = c_.pintura(h, N, [rgb(x) for x in ('#2f3227', '#393b2d', '#26281f')], rgb('#4a3a2b'), 200); n = ruido(h, N, 18, 14, 210); q = zona(SUCIO); col[q] = mix(c, rgb('#5e5342'), np.clip(.3+.2*n, .03, .75)); rough[q] = .85; hgt[q] = .3*n
    h = INT[1]; pl = ruido(h, N, 22, 70, 300); p2 = ruido(h, N, 90, 14, 301); g = ruido(h, N, 120, 90, 302); y, x = np.mgrid[0:h, 0:N]; tr = ((x % 4 < 2) ^ (y % 4 < 2)).astype(np.float32)      # lona: pliegues, trama y descolorido
    c = mix(np.broadcast_to(rgb('#565a3f'), (h, N, 3)), rgb('#737556'), np.clip(.4+.2*g+.1*pl, 0, 1)); c = mix(c, rgb('#393c2a'), np.clip(.10*p2-.06*pl, 0, .35))*(1+.05*(tr-.5))[..., None]; q = zona(INT); col[q] = mix(c, POLVO, np.clip(.08+.08*g, 0, .3)); rough[q] = .94; hgt[q] = 1.1*pl+.8*p2+.25*tr
    for i, k in enumerate(names):
        hx, r_, m_ = PAL[k]; q = (slice(PY, PY+PC), slice(i*PC, (i+1)*PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_
    for k, (gx, gy, gw, gh) in ROT.items():
        agua = k == 'AGUA'; im = Image.new('RGB', (gw, gh), (65, 74, 50) if agua else (214, 211, 202)); d = ImageDraw.Draw(im); f = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', 46)
        d.text((gw/2-f.getlength(TXT[k])/2, 3), TXT[k], font=f, fill=(214, 211, 202) if agua else (26, 26, 26)); q = (slice(gy, gy+gh), slice(gx, gx+gw)); col[q] = np.asarray(im, np.float32); rough[q] = .5
    c_.guardar(SAL, 'Militar', col, rough, metal, hgt)
if __name__ == '__main__': main()
