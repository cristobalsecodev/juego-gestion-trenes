"""Una textura para los pales de fruta: cajones de naranjas, cajas de platanos y la madera de los pales. Mismas funciones que la de modelos/cargas/palets, para usar su modelo."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'
N = 2048; K = 400                                                              # px por metro
ALTO = {'N': 1.60, 'P': 1.645}; CAPAS = {'N': 8, 'P': 7}; X0 = {'N': 0, 'P': 828}; MAD = (0, 1070, 1400, 240)
def cara(t, c, a, b):
    """t: tipo. c: 'x' (cara de 0,8 m), 'y' (de 1,2 m) o 'z' (encima). a, b: metros desde el centro y desde abajo (o desde el centro)"""
    x, y, h = X0[t], 0, ALTO[t]*K; w = 480 if c != 'x' else 320
    if c == 'z': y, h = 708, 320; b += .4
    elif c == 'x': x += 488
    return ((x+np.clip((a+w/K/2)*K, 2, w-2))/N, 1-(y+h-np.clip(b*K, 2, h-2))/N)
def mad(a, v): x, y, w, h = MAD; t = abs(v*K) % (2*(h-8)); return ((x+4+abs(a*K) % (w-8))/N, 1-(y+4+min(t, 2*(h-8)-t))/N)
def main():
    sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as c_; from PIL import Image, ImageDraw, ImageFont; ruido, mix, rgb = c_.ruido, c_.mix, c_.rgb; os.makedirs(SAL, exist_ok=True)
    C = np.zeros((N, N, 3), np.float32)+rgb('#6b5a42'); R = np.full((N, N), .8, np.float32); M = np.zeros((N, N), np.float32); H = np.zeros((N, N), np.float32); rn = np.random.default_rng(4); F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', s)
    def poner(x, y, c, h, r): q = (slice(y, y+c.shape[0]), slice(x, x+c.shape[1])); C[q] = c; H[q] = h; R[q] = r
    def fruta(w, h, r=14.5):
        """naranjas a granel, vistas de frente: cada una con su sombra y su brillo"""
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); c = np.zeros((h, w, 3), np.float32)+rgb('#3a1c08'); z = np.zeros((h, w), np.float32); p = [(i*r*1.9+(j % 2)*r*.95, j*r*1.62) for j in range(int(h/r/1.62)+2) for i in range(int(w/r/1.9)+2)]
        for a, b in p:
            a, b = a+rn.uniform(-2.5, 2.5), b+rn.uniform(-2.5, 2.5); d = np.hypot(xx-a, yy-b)/r; al = np.sqrt(np.clip(1-d*d, 0, 1))+rn.uniform(-.12, .12); m = (d < 1) & (al > z); t = rn.uniform(); base = rgb('#d9750f')*(1-t)+rgb('#e8921e')*t; c = np.where(m[..., None], base*(.45+.60*np.clip(al, 0, 1))[..., None], c); z = np.where(m, al, z)
        return np.clip(c, 0, 255), 7*z
    def cajon(w, h, etiqueta):
        """frente de un cajon de listones de pino, con la fruta asomando por las rendijas"""
        c, z = fruta(w, h); c *= .55; f = ruido(h, w, 1.5, 40, int(rn.integers(999))); g = ruido(h, w, 20, 30, int(rn.integers(999))); mad_ = mix(np.broadcast_to(rgb('#c9a873')*(1+rn.uniform(-.08, .06)), (h, w, 3)), rgb('#a47f4c'), np.clip(.3+.2*f+.15*g, 0, 1)); m = np.zeros((h, w), bool)
        for a, b in ((.03, .33), (.38, .68), (.73, .98)): m[int(a*h):int(b*h)] = True
        p = np.zeros_like(m); p[:, :16] = p[:, -16:] = True; p[-3:] = p[:2] = False; c = np.where((m | p)[..., None], mad_*np.where(p, 1.05, .97)[..., None], c); z = np.where(p, 9, np.where(m, 7.5+.4*f, z*.4)); c[:2] *= .4; c[-2:] *= .3; c[:, :2] *= .35; c[:, -2:] *= .35
        if etiqueta: im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); d = ImageDraw.Draw(im); a = w//2; d.rectangle((a-46, h*.40, a+46, h*.92), fill=(30, 84, 52)); d.text((a, h*.55), 'LA NORIA', font=F(16), fill=(240, 226, 170), anchor='mm'); d.text((a, h*.78), 'NARANJAS', font=F(12), fill=(238, 150, 40), anchor='mm'); c = np.float32(im)
        return c, z
    h = int(ALTO['N']*K/8)
    for j in range(8):
        for i in range(2): poner(240*i, j*h, *cajon(240, h, True), .85); poner(488+160*i, j*h, *cajon(160, h, True), .85)
    for i in range(2):
        for j in range(2): c, z = fruta(240, 160); e = np.minimum(np.minimum(*[np.minimum(k, n-1-k) for k, n in zip(np.mgrid[0:160, 0:240], (160, 240))]), 9); b = e < 5; c = np.where(b[..., None], rgb('#c4a26d'), c*np.clip(.35+.09*e, 0, 1)[..., None]); poner(240*i, 708+160*j, c, np.where(b, 12, z), np.where(b, .85, .5))
    def carton(w, h, encima=False):
        """caja telescopica de platanos, con sus agujeros de ventilacion"""
        g = 1+rn.uniform(-.05, .03); c = np.broadcast_to(rgb('#d8c98f')*g, (h, w, 3))*(1+.02*ruido(h, w, 3, 3, int(rn.integers(999))))[..., None]*(1+.03*ruido(h, w, 40, 40, int(rn.integers(999))))[..., None]; im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); d = ImageDraw.Draw(im); V, A, O = (28, 92, 58), (222, 176, 24), (38, 30, 20)
        if encima: d.rectangle((0, h*.40, w, h*.60), fill=V); d.text((w/2, h*.5), 'TEIDE', font=F(24), fill=A, anchor='mm'); [d.ellipse((w*a-13, h*b-8, w*a+13, h*b+8), fill=O) for a in (.25, .75) for b in (.2, .8)]
        else:
            d.rectangle((0, h*.06, w, h*.40), fill=V); d.text((w/2, h*.23), 'TEIDE', font=F(22), fill=A, anchor='mm'); d.text((w/2, h*.88), 'PLATANOS DE CANARIAS' if w > 130 else 'PLATANOS', font=F(10), fill=V, anchor='mm')
            d.rounded_rectangle((w*.36, h*.50, w*.64, h*.70), 8, fill=O); [d.ellipse((w*a-9, h*.60-7, w*a+9, h*.60+7), fill=O) for a in (.16, .84)]
        c = np.float32(im); yy, xx = np.mgrid[0:h, 0:w]; e = np.clip(np.minimum(np.minimum(xx, w-1-xx), np.minimum(yy, h-1-yy))/5, 0, 1); z = 1.5*np.sqrt(e)-2*(np.abs(c-np.array(O)).sum(2) < 20); return c*(.45+.55*e)[..., None], z
    h = int(ALTO['P']*K/7)
    for j in range(7): [poner(828+160*i, j*h, *carton(160, h), .78) for i in range(3)]; [poner(828+488+160*i, j*h, *carton(160, h), .78) for i in range(2)]
    [poner(828+160*i, 708+160*j, *carton(160, 160, True), .78) for i in range(3) for j in range(2)]
    x, y, w, h = MAD; g, l, f = ruido(h, w, 60, 20, 31), ruido(h, w, 70, 2, 32), ruido(h, w, 2, 2, 33); poner(x, y, mix(np.broadcast_to(rgb('#7f6a4a'), (h, w, 3)), rgb('#ab9166'), np.clip(.5+.2*g+.22*l, 0, 1))*(1+.03*f)[..., None], .5*l, .85); c_.guardar(SAL, 'Palets', C, R, M, H)
if __name__ == '__main__': main()
