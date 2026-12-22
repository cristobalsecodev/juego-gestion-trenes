"""Una textura para los palets: cajas de carton de dos marcas inventadas, sacos de abono, madera y plastico."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; os.makedirs(SAL, exist_ok=True)
N = 2048; K = 400                                                              # px por metro
ALTO = {'A': 1.75, 'B': 1.75, 'S': 1.04}; CAPAS = {'A': 5, 'B': 5, 'S': 8}; X0 = {'A': 0, 'B': 828, 'S': 0}; Y0 = {'A': 0, 'B': 0, 'S': 1040}; MAD = (0, 1470, 1400, 240); PAL = (1420, 1470)
def cara(t, c, a, b):
    """t: tipo. c: 'x' (cara de 0,8 m), 'y' (de 1,2 m) o 'z' (encima). a, b: metros desde el centro y desde abajo (o desde el centro)"""
    x, y, h = X0[t], Y0[t], ALTO[t]*K; w = 480 if c != 'x' else 320
    if c == 'z': x, y, h = (x, 708, 320) if t != 'S' else (820, 1040, 320); b += .4
    elif c == 'x': x += 488
    return ((x+np.clip((a+w/K/2)*K, 2, w-2))/N, 1-(y+h-np.clip(b*K, 2, h-2))/N)
def mad(a, v): x, y, w, h = MAD; t = abs(v*K) % (2*(h-8)); return ((x+4+abs(a*K) % (w-8))/N, 1-(y+4+min(t, 2*(h-8)-t))/N)
def main():
    sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as c_, cv2; from PIL import Image, ImageDraw, ImageFont; ruido, mix, rgb = c_.ruido, c_.mix, c_.rgb
    C = np.zeros((N, N, 3), np.float32)+rgb('#6b5a42'); R = np.full((N, N), .8, np.float32); M = np.zeros((N, N), np.float32); H = np.zeros((N, N), np.float32); rn = np.random.default_rng(4); F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s)
    def carton(t, x, y, nx, ny, w, h, base, tinta, txt, tapa=False):
        for i in range(nx):
            for j in range(ny):
                g = 1+rn.uniform(-.07, .05); c = np.broadcast_to(rgb(base)*g, (h, w, 3))*(1+.02*ruido(h, w, 3, 3, i*7+j))[..., None]*(1+.03*ruido(h, w, 40, 40, i*7+j+90))[..., None]; im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); d = ImageDraw.Draw(im)
                if tapa: d.rectangle((0, h//2-9, w, h//2+9), fill=tuple(int(v*.80) for v in rgb(base)))
                else:
                    if t == 'B': d.rectangle((0, int(h*.60), w, int(h*.86)), fill=tinta)
                    d.text((w/2, h*.30), txt[0], font=F(20 if w > 130 else 16), fill=tinta, anchor='mm'); d.text((w/2, h*.52 if t == 'A' else h*.73), txt[1], font=F(12), fill=tinta if t == 'A' else (236, 234, 226), anchor='mm')
                    if t == 'A': d.rectangle((w*.08, h*.70, w*.36, h*.90), outline=tinta, width=2); [d.polygon([(w*q, h*.86), (w*q, h*.78), (w*q-5, h*.78), (w*q+2, h*.71), (w*q+9, h*.78), (w*q+4, h*.78), (w*q+4, h*.86)], fill=tinta) for q in (.15, .27)]
                c = np.float32(im); yy, xx = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(xx, w-1-xx), np.minimum(yy, h-1-yy)); s = np.clip(e/5, 0, 1); q = (slice(y+j*h, y+j*h+h), slice(x+i*w, x+i*w+w)); C[q] = c*(.45+.55*s)[..., None]; H[q] = 1.2*np.sqrt(s); R[q] = .78
    for t, b, ti, tx in (('A', '#a98455', (74, 34, 24), ('EL FARO', 'CONSERVAS')), ('B', '#c3b8a2', (36, 70, 112), ('LEVANTE', 'AZULEJO'))):
        x = X0[t]; carton(t, x, 0, 3, 5, 160, 140, b, ti, tx); carton(t, x+488, 0, 2, 5, 160, 140, b, ti, tx); carton(t, x, 708, 3, 2, 160, 160, b, ti, tx, True)
        f = ruido(700, 808, 10, 70, 60)*.5+ruido(700, 808, 3, 90, 61)*.5; br = np.clip(f-.5, 0, 1.5)       # film de plastico, con sus arrugas
        for a, w in ((x, 480), (x+488, 320)): q = (slice(0, 700), slice(a, a+w)); g = br[:, a-x:a-x+w]; C[q] = mix(C[q], rgb('#dfe3e4'), np.clip(.10+.22*g, 0, .6)); R[q] = .34-.1*np.clip(g, 0, 1); H[q] += .5*f[:, a-x:a-x+w]
    def saco(x, y, w, h, texto, encima=False):
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u, v = np.abs(2*xx/w-1), np.abs(2*yy/h-1); s = np.clip((1-u**6)*(1-v**4), 0, 1)**.5; ar = ruido(h, w, 14, 5, int(x+y))*(u**2); c = np.broadcast_to(rgb('#d9d7cc')*(1+rn.uniform(-.05, .04)), (h, w, 3)).copy(); im = Image.fromarray(np.uint8(c)); d = ImageDraw.Draw(im)
        if texto:
            if encima: d.rectangle((0, h*.30, w, h*.72), fill=(44, 112, 66)); d.text((w/2, h*.51), 'ABONO', font=F(int(h*.26)), fill=(238, 236, 226), anchor='mm'); d.text((w/2, h*.84), '15-15-15   25 kg', font=F(int(h*.10)), fill=(44, 112, 66), anchor='mm')
            else: d.rectangle((w*.10, h*.30, w*.90, h*.74), fill=(44, 112, 66)); d.text((w/2, h*.52), 'ABONO 25 kg', font=F(13), fill=(238, 236, 226), anchor='mm')
        q = (slice(y, y+h), slice(x, x+w)); C[q] = np.float32(im)*(.30+.70*s)[..., None]*(1+.05*ar)[..., None]; H[q] = 5*s+.9*ar; R[q] = .5
    for j in range(8):                                                          # cinco sacos por capa, trabados: cabezas a un lado, costados al otro
        y = 1040+52*j
        for x0, n, w in ((0, (2, 3)[j % 2], 480), (488, (2, 1)[j % 2], 320)): [saco(x0+i*(w//n), y, w//n, 52, w//n > 200) for i in range(n)]
    for i in range(3): saco(820+i*160, 1040, 160, 192, True, True)
    for i in range(2): saco(820+i*240, 1232, 240, 128, True, True)
    x, y, w, h = MAD; g, l, f = ruido(h, w, 60, 20, 31), ruido(h, w, 70, 2, 32), ruido(h, w, 2, 2, 33); c = mix(np.broadcast_to(rgb('#7f6a4a'), (h, w, 3)), rgb('#ab9166'), np.clip(.5+.2*g+.22*l, 0, 1)); q = (slice(y, y+h), slice(x, x+w)); C[q] = c*(1+.03*f)[..., None]; R[q] = .85; H[q] = .5*l
    c_.guardar(SAL, 'Palets', C, R, M, H)
if __name__ == '__main__': main()
