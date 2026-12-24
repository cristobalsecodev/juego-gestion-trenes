"""Hoja de tiras para personas y animales: telas, piel, pelo y pelajes, casi blancas para que las tina el color de vertice, y las caras.   Uso: python telas.py   -> ../texturas/Vida_{Color,Normal,ORM}.jpg"""
import os; AQUI = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.abspath(os.path.join(AQUI, '..', 'texturas')); W, A, BORDE = 1024, 2048, 8
TIRAS_V = {'tela': (160, 256), 'vaquero': (160, 256), 'punto': (160, 256), 'piel': (160, 256), 'pelo': (160, 256), 'lana': (160, 256), 'pelaje': (160, 256), 'vaca': (160, 72), 'pluma': (160, 256)}       # alto en px, px por metro
CARAS = {'hombre': (0, 1700, 256, 320), 'mujer': (256, 1700, 256, 320), 'nino': (512, 1700, 256, 320), 'mayor': (768, 1700, 256, 320)}
def uv(n, a, b): x, y, w, h = CARAS[n]; return ((x+2+a*(w-4))/W, 1-(y+2+(1-b)*(h-4))/A)
def main():
    import cv2, numpy as np
    def ruido(h, w, sx, sy, s): f = np.fft.rfft2(np.random.default_rng(s).normal(size=(h, w))); ky = np.fft.fftfreq(h)[:, None]; kx = np.fft.rfftfreq(w)[None]; a = np.fft.irfft2(f*np.exp(-2*np.pi**2*((kx*sx)**2+(ky*sy)**2)), (h, w)); return (a-a.mean())/a.std()
    sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); G = lambda h, w, g: np.repeat(np.clip(g, 0, 1)[..., None], 3, 2)*255
    def tela(h, w): f = ruido(h, w, 1, .6, 1)+ruido(h, w, .6, 1, 2); p = ruido(h, w, 26, 8, 3); return G(h, w, .90+.02*f+.035*p), .92, .5*f+5*p
    def vaquero(h, w): yy, xx = np.mgrid[0:h, 0:w]; d = np.sin((xx+yy)*np.pi/2); f = ruido(h, w, 1, 1, 5); p = ruido(h, w, 34, 14, 6); return G(h, w, .82+.03*d+.03*f+.07*p), .9, .6*d+4*p
    def punto(h, w): yy, xx = np.mgrid[0:h, 0:w]; d = np.sin(yy*np.pi/4)+.5*np.sin(xx*np.pi/4); p = ruido(h, w, 24, 10, 7); return G(h, w, .87+.035*d+.03*p), .95, 1.5*d+4*p
    def piel(h, w): p = ruido(h, w, 12, 12, 8); c = G(h, w, .94+.012*p); c[..., 1] *= .985; return c, .55, .4*p
    def pelo(h, w): f = ruido(h, w, 40, .8, 9)+.6*ruido(h, w, 26, 2.4, 10); return G(h, w, .82+.055*f), .6, .9*f
    def lana(h, w): f = ruido(h, w, 3.2, 3.2, 11)+.5*ruido(h, w, 1.5, 1.5, 12); return G(h, w, .84+.07*f), .97, 6*f
    def pelaje(h, w): f = ruido(h, w, 3, 1., 13); p = ruido(h, w, 40, 26, 14); return G(h, w, .87+.018*f+.035*p), .85, .35*f
    def vaca(h, w): m = sm(-.06, .06, ruido(h, w, 17, 15, 15)+.25*ruido(h, w, 5, 5, 16)-.1); f = ruido(h, w, 2.5, .6, 17); return G(h, w, .93-.86*m+.02*f), .8, .8*f
    def pluma(h, w): yy, xx = np.mgrid[0:h, 0:w]; o = (yy//10 % 2)*8; u = ((xx+o) % 16)/16-.5; v = (yy % 10)/10; m = sm(.0, .35, v-1.6*u*u); f = ruido(h, w, 3, .7, 18); return G(h, w, .72+.2*m+.03*f), .7, 2*m
    F = locals(); C = np.full((A, W, 3), 200., np.float32); R = np.full((A, W), .8, np.float32); H = np.zeros((A, W), np.float32); y = 0
    for n, (p, _) in TIRAS_V.items():
        c, r, h = F[n](p, W); C[y+BORDE:y+BORDE+p] = c; C[y:y+BORDE] = c[-BORDE:]; C[y+BORDE+p:y+p+2*BORDE] = c[:BORDE]; R[y:y+p+2*BORDE] = r; H[y+BORDE:y+BORDE+p] = h; y += p+2*BORDE
    assert y <= 1700
    # caras: rasgos oscuros sobre blanco. La piel la da el color de vertice
    for n, (x, y, w, h) in CARAS.items():
        c = np.full((h, w, 3), (240, 238, 240), np.uint8); e = 1.12 if n == 'nino' else 1.; oy = int(h*(.50 if n != 'nino' else .55)); d = int(w*.165)
        som = np.zeros((h, w), np.float32); cv2.ellipse(som, (w//2, int(h*.71)), (30, 12), 0, 0, 360, .35, -1); [cv2.ellipse(som, (w//2+s*d, oy), (30, 17), 0, 0, 360, .9, -1) for s in (-1, 1)]; som = cv2.GaussianBlur(som, (0, 0), 9); c = (c*(1-.17*som[..., None])).astype(np.uint8)
        for s in (-1, 1):
            q = (w//2+s*d, oy); cv2.ellipse(c, q, (int(15*e), int(7*e)), 0, 0, 360, (250, 250, 250), -1, cv2.LINE_AA); cv2.circle(c, q, int(7*e), (40, 52, 70), -1, cv2.LINE_AA); cv2.circle(c, q, 3, (10, 10, 10), -1, cv2.LINE_AA); cv2.ellipse(c, q, (int(16*e), int(8*e)), 0, 185, 355, (40, 40, 45), 2+(n == 'mujer'), cv2.LINE_AA); b = (70, 80, 90) if n != 'mayor' else (170, 170, 172); cv2.ellipse(c, (q[0], q[1]-8), (20, 11), 0, 205, 335, b, 5 if n in ('hombre', 'mayor') else 3, cv2.LINE_AA)
            if n == 'mayor': cv2.ellipse(c, (w//2+s*26, int(h*.70)), (10, 26), -s*18, 90-60, 90+60, (190, 190, 196), 2, cv2.LINE_AA)
        [cv2.circle(c, (w//2+s*9, int(h*.645)), 3, (130, 135, 150), -1, cv2.LINE_AA) for s in (-1, 1)]; m = (120, 120, 205) if n == 'mujer' else (140, 145, 190); cv2.ellipse(c, (w//2, int(h*.755)), (int(22*e), 5), 0, 0, 360, m, -1, cv2.LINE_AA); cv2.line(c, (w//2-int(20*e), int(h*.755)), (w//2+int(20*e), int(h*.755)), (90, 90, 120), 2, cv2.LINE_AA); C[y:y+h, x:x+w] = c[..., ::-1].astype(np.float32); R[y:y+h, x:x+w] = .55
    J = [cv2.IMWRITE_JPEG_QUALITY, 88]; gx = (np.roll(H, -1, 1)-np.roll(H, 1, 1))/2*.25; gy = (np.roll(H, -1, 0)-np.roll(H, 1, 0))/2*.25; v = np.dstack([-gx, gy, np.ones_like(gx)]); v = np.uint8((v/np.linalg.norm(v, axis=2, keepdims=True)*.5+.5)*255)
    os.makedirs(TEX, exist_ok=True); cv2.imwrite(TEX+'/Vida_Color.jpg', np.uint8(np.clip(C, 0, 255))[..., ::-1], J); cv2.imwrite(TEX+'/Vida_Normal.jpg', v[..., ::-1], J); cv2.imwrite(TEX+'/Vida_ORM.jpg', np.dstack([np.zeros_like(R), R*255, np.full_like(R, 255)]).astype(np.uint8), J)
if __name__ == '__main__': main()
