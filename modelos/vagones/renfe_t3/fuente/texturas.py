"""Atlas de media tolva T3, rojo oxido, y textura repetible de balasto."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_m1/fuente')); import dos_ejes as de; pl = de.pl; co = pl.co
NUM = '40719561341'; DC = pl.digito(NUM); assert pl.digito('40719551984') == '5' and pl.digito('40719561583') == '3' and DC == '6'         # extremos de la serie en la ficha y el de la foto
ROJO = ('#a3492b', '#b55735', '#8c3c24'); LADO = 1.04         # metros de balasto por lado de la textura
def interior(h, N=4096):
    c = co.ruido(h, N, 60, 14, 5); f = co.ruido(h, N, 9, 3, 6); return co.mix(np.broadcast_to(co.rgb('#5e4438'), (h, N, 3)), co.rgb('#9a938a'), np.clip(.45+.2*c+.1*f, 0, .9)), np.full((h, N), .6, np.float32), .5*f
tex = pl.Atlas(.90, 2.27, 260, True, None, largo=7.6, iguales=True, lado=[(0, ROJO)], altos=(330, 300))
def rotulos(T, R, sd):
    W = (222, 214, 204)
    for i, t in enumerate(('40', '71', f'{NUM[4:7]} {NUM[7:]} {DC}', 'U')): T(-1.72+.10*i, 2.12-.16*i, t, .095) if i < 2 else T(-1.62, 2.12-.16*i, t, .095)
    R(-1.42, -1.10, 1.20, 1.60, W, 8, (48, 50, 46)); T(-1.55, 1.10, 'T  171358', .085); T(-.55, 1.09, f'40 71 {NUM[4:7]} {NUM[7:]} {DC}', .055)
    for i, t in enumerate(('TARA    13 200 kg', 'CARGA  23 000 kg', 'VOL.      15 m³')): T(-.92, 1.62-.075*i, t, .05)
    for i, fl in enumerate((('', 'A', 'B', 'C'), ('S', '18,8', '22,8', '23,0'))):
        for j, t in enumerate(fl): x, y = -.12+.15*j, 1.70-.085*i; R(x, x+.15, y-.085, y, W, 2); T(x+.02, y-.014, t, .046)
    for i in range(3):
        for j in range(4): x, y = .90+.15*j, 1.97-.075*i; R(x, x+.15, y-.075, y, W, 2)
    T(.93, 1.955, 'REV', .04); T(.93, 1.88, '6 A', .04); T(.62, 1.24, 'BALASTO', .05); T(.45, 1.09, 'KE-GP', .05); T(1.62, 1.09, '-4,73 m-', .05); T(-2.35, 1.09, '7,97 m', .045)
    for x0, x1 in ((.12, .24), (.27, .39)): R(x0, x1, 1.04, 1.10, W, 2)
def balasto(N=1024, n=1150):
    """piedras machacadas: celdas de Voronoi repetibles, cada una con su tono y su cara inclinada"""
    from scipy.spatial import cKDTree; import cv2; g = np.random.default_rng(5); Y, X = np.mgrid[:N, :N].astype(np.float32); base = [co.rgb(h) for h in ('#8b8781', '#7a7772', '#9b958c', '#6c6a68', '#8f8272', '#a39d95')]
    P = np.stack([X, Y], -1).reshape(-1, 2)+.5; P += np.stack([co.ruido(N, N, 9, 9, 3), co.ruido(N, N, 9, 9, 4)], -1).reshape(-1, 2)*2.5*np.clip(np.minimum(P, N-P).min(1)/40, 0, 1)[:, None]; P %= N
    p = g.uniform(0, N, (n, 2)); d, i = cKDTree(p, boxsize=N).query(P, k=2); k = i[:, 0]; e = np.clip((d[:, 1]-d[:, 0])/9, 0, 1); a = (P-p[k]+N/2) % N-N/2; s = g.uniform(-.35, .35, (n, 2)); H = (e**.6*12+(a*s[k]).sum(1)*.35+g.uniform(0, 9, n)[k]*e).reshape(N, N).astype(np.float32)
    C = (np.array(base)[g.integers(0, 6, n)]*g.uniform(.8, 1.12, (n, 1)))[k]*(.16+.84*np.clip(e*1.15, 0, 1))[:, None]; C = C.reshape(N, N, 3)*(1+.09*co.ruido(N, N, 2, 2, 8))[..., None]
    H = cv2.GaussianBlur(np.tile(H, (3, 3)), (0, 0), 1.3)[N:2*N, N:2*N]; gx = (np.roll(H, -1, 1)-np.roll(H, 1, 1))/2; gy = (np.roll(H, -1, 0)-np.roll(H, 1, 0))/2; m = np.dstack([-gx, gy, np.ones_like(gx)*1.3]); m = np.uint8(np.round((m/np.linalg.norm(m, axis=2, keepdims=True)*.5+.5)*255))
    cv2.imwrite(SAL+'/T_Balasto_Color.png', np.uint8(np.clip(C, 0, 255))[..., ::-1]); cv2.imwrite(SAL+'/T_Balasto_Normal.png', m[..., ::-1])
def main(): tex.pintar(SAL, 'T3', ROJO, ('#5f3a2c', '#6d4535', '#472b22'), '#5b2a1c', rotulos, interior, mugre=.05, dano=.35); balasto()
if __name__ == '__main__': main()
