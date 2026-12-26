"""Una textura para los bultos: bidones, depositos de 1 000 litros, cajones de madera, lonas, sacas y bobinas de cable.
Cada zona es un rectangulo de la imagen y se le piden las UV con a y b de 0 a 1 (b hacia arriba). Las marcas son inventadas."""
import os, sys, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; os.makedirs(SAL, exist_ok=True)
N = 2048
ZONAS = {                                                                      # x, y, ancho, alto (pixeles, desde arriba)
    **{f'BID{i}': (0, 232*i, 480, 230) for i in range(4)}, **{f'TAP{i}': (482, 232*i, 230, 230) for i in range(4)},
    'SAC0': (716, 0, 380, 440), 'SAC1': (1098, 0, 380, 440), 'SACT': (1480, 0, 440, 440),
    'LON0': (716, 444, 440, 440), 'LON1': (1158, 444, 440, 440), 'LON2': (1600, 444, 440, 440), 'LON3': (0, 928, 440, 440),
    'DEP': (442, 928, 440, 440), 'JAU': (884, 928, 440, 440), 'JAUT': (1326, 928, 440, 440), 'PAL': (1770, 928, 276, 440),
    'CAJ0': (0, 1372, 480, 480), 'CAJ1': (482, 1372, 480, 480), 'DIS': (964, 1372, 480, 480),
    'CAB0': (1446, 1372, 150, 480), 'CAB1': (1598, 1372, 150, 480), 'LIS': (1750, 1372, 296, 480), 'MAD': (0, 1856, 1400, 188)}
COLORES = {'naranja': '#c8641e', 'negro': '#1d1e1f', 'zinc': '#a4a9ab', 'rojo': '#a52a22', 'blanco': '#d4d3cb', 'fleje': '#4b4f52', 'azul': '#234f86', 'hueco': '#0c0b0a'}
def uv(z, a, b):
    x, y, w, h = ZONAS[z]; return ((x+2+np.clip(a, 0, 1)*(w-4))/N, 1-(y+2+(1-np.clip(b, 0, 1))*(h-4))/N)
def espejo(t): t = abs(t) % 2; return min(t, 2-t)                              # repite sin costura
def mad(a, v): return uv('MAD', espejo(a/3.5), espejo(v/.47))                  # madera, en metros: a, a lo largo de la veta
def pal(c): i = list(COLORES).index(c); return uv('PAL', .5, 1-(i+.5)/len(COLORES))

def main():
    sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as co, cv2; from PIL import Image, ImageDraw, ImageFont
    ruido, mix, rgb, sm = co.ruido, co.mix, co.rgb, co.sm; F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', int(s))
    C = np.zeros((N, N, 3), np.float32)+rgb('#5a5a58'); R = np.full((N, N), .7, np.float32); M = np.zeros((N, N), np.float32); H = np.zeros((N, N), np.float32)
    def pon(z, c, r=.6, h=0., m=0.): x, y, w, k = ZONAS[z]; q = (slice(y, y+k), slice(x, x+w)); C[q] = c; R[q] = r; H[q] = h; M[q] = m
    def liso(z, c): return np.broadcast_to(rgb(c), (ZONAS[z][3], ZONAS[z][2], 3)).copy()
    def dibuja(c, f): im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); f(ImageDraw.Draw(im)); return np.float32(im)
    def malla(z): x, y, w, h = ZONAS[z]; return np.mgrid[0:h, 0:w].astype(np.float32)

    def veta(h, w, s, a='#8a7148', b='#b89c6b', largo=70):
        g, l, f = ruido(h, w, 60, 20, s), ruido(h, w, largo, 2, s+1), ruido(h, w, 2, 2, s+2)
        return mix(np.broadcast_to(rgb(a), (h, w, 3)), rgb(b), np.clip(.5+.2*g+.22*l, 0, 1))*(1+.03*f)[..., None], .5*l
    # bidones: chapa con dos nervios, etiqueta y rombo de aviso
    for i, (col, lin) in enumerate((('#1f4f8c', '#e6e3d8'), ('#26282a', '#d9a020'), ('#9c2a20', '#e6e3d8'), ('#2f6b45', '#e6e3d8'))):
        z = f'BID{i}'; yy, xx = malla(z); h, w = yy.shape; g, m, f = ruido(h, w, 30, 60, 11+i), ruido(h, w, 9, 9, 21+i), ruido(h, w, 2, 2, 31+i)
        c = liso(z, col)*(1+.07*g+.03*f)[..., None]
        def et(d):
            d.rectangle((40, 88, 160, 142), fill=(226, 223, 212)); d.text((100, 104), 'LUBRIMAR', font=F(17), fill=(30, 44, 70), anchor='mm'); d.text((100, 126), 'DISOLVENTE 200 L', font=F(10), fill=(60, 60, 60), anchor='mm')
            d.polygon([(205, 115), (229, 91), (253, 115), (229, 139)], fill=(214, 96, 28), outline=(20, 20, 20)); d.text((229, 115), '3', font=F(16), fill=(20, 20, 20), anchor='mm')
            d.text((370, 115), ('AZ-40', 'HD-90', 'TR-15', 'HV-46')[i], font=F(26), fill=tuple(int(v) for v in rgb(lin)), anchor='mm')
        c = dibuja(c, et); hh = np.zeros((h, w), np.float32)
        for y in (h*.33, h*.67): hh += 7*np.exp(-((yy-y)/5)**2)
        d = sm(1.5, 2.1, m*.8+f*.3+.9*np.exp(-((yy-h)/14)**2)+.5*(hh > 5)); suc = .22*np.exp(-((yy-h)/40)**2); c = mix(c, rgb('#5b3a26'), d*.75)*(1-suc)[..., None]
        pon(z, c, .42+.35*d+.05*m, hh-.4*d)
        z = f'TAP{i}'; yy, xx = malla(z); h, w = yy.shape; r = np.hypot(xx-w/2, yy-h/2)/(w/2); g, m = ruido(h, w, 14, 14, 41+i), ruido(h, w, 5, 5, 51+i)
        c = liso(z, col if i != 1 else '#8d9294')*(1+.05*g)[..., None]; d = sm(1.4, 2.1, .7*g+.6*m)*(r < .9); c = mix(c, rgb('#6b4630'), .6*d)
        hh = 4*np.exp(-((r-.80)/.03)**2)
        for a, b, q in ((.42, .30, .16), (-.5, -.25, .10)): t = np.hypot((xx-w/2)/(w/2)-a, (yy-h/2)/(h/2)-b); k = sm(q, q-.03, t); hh += 5*k; c = mix(c, rgb('#b9bcbc'), k*.8); c *= (1-.45*np.exp(-((t-q)/.03)**2))[..., None]
        pon(z, c*(1-.35*np.exp(-((r-.92)/.05)**2))[..., None], .45+.3*d, hh, .0)
    # sacas: rafia blanca con arrugas y el rotulo
    for i in range(3):
        z = ('SAC0', 'SAC1', 'SACT')[i]; yy, xx = malla(z); h, w = yy.shape; a, b, t = ruido(h, w, 9, 60, 61+i), ruido(h, w, 40, 14, 71+i), (np.sin(xx*1.6)+np.sin(yy*1.6))*.25
        c = liso(z, '#d8d5c8')*(1+.035*a+.035*b+.02*t)[..., None]; hh = 2.2*a+2.5*b+.3*t
        if i < 2:
            ti = (32, 74, 122) if i == 0 else (150, 44, 32)
            def et(d):
                if i == 0: d.rectangle((70, 130, 310, 330), outline=ti, width=5); d.text((190, 175), 'CUARZO', font=F(44), fill=ti, anchor='mm'); d.text((190, 232), 'SÍLICES DEL ARLA', font=F(21), fill=ti, anchor='mm'); d.text((190, 288), '1 000 kg', font=F(36), fill=ti, anchor='mm')
                else: d.polygon([(190, 105), (268, 235), (112, 235)], outline=ti, width=7); d.text((190, 200), 'S', font=F(52), fill=ti, anchor='mm'); d.text((190, 275), 'SAL GRUESA', font=F(34), fill=ti, anchor='mm'); d.text((190, 322), '1 000 kg', font=F(28), fill=ti, anchor='mm')
            c = mix(c, dibuja(c, et), np.full((h, w), .88)*(1-.12*np.clip(a, 0, 2)))
            for x in (14, w-14): k = np.exp(-((xx-x)/9)**4); c = mix(c, rgb('#2f5c93' if i == 0 else '#8f3a2c'), .8*k); hh += 3*k
            c *= (1-.28*np.exp(-((yy-h)/45)**2))[..., None]
        else: r = np.hypot(xx-w/2, yy-h/2); an = np.arctan2(yy-h/2, xx-w/2); k = np.sin(an*23+2*np.sin(an*5))*np.clip(1-r/170, 0, 1); hh += 5*k; c *= (1+.16*k-.18*np.exp(-(r/60)**2))[..., None]
        pon(z, c, .78, hh)
    # lonas: tela plastificada con pliegues, dobladillo y ojales
    for i, col in enumerate(('#2c5a3c', '#27508a', '#8b8f8e', '#b98a2c')):
        z = f'LON{i}'; yy, xx = malla(z); h, w = yy.shape; a, b, e, f = ruido(h, w, 7, 80, 81+i), ruido(h, w, 55, 45, 91+i), ruido(h, w, 22, 22, 101+i), ruido(h, w, 2, 2, 111+i)
        p = .5*a*np.clip(.3+yy/h, 0, 1)+.6*b+.25*e; c = liso(z, col)*(1+.075*p+.015*f)[..., None]; c = mix(c, rgb('#b9b5a8'), np.clip(.04+.04*b+.03*e, 0, .2)); hh = 3.4*p
        hh += 2.5*sm(h-26, h-24, yy); c *= (1-.35*np.exp(-((yy-(h-25))/2.)**2))[..., None]
        for x in np.arange(27.5, w, 55): t = np.hypot(xx-x, yy-(h-12)); k = sm(7, 5.5, t); c = mix(c, rgb('#b7bbbc'), k); c = mix(c, rgb('#15130f'), sm(3.5, 2.5, t)); hh += 2*k
        c = mix(c, rgb('#6f6248'), .35*np.exp(-((yy-h)/50)**2)); pon(z, c, np.clip(.44+.06*b, .3, .7), hh)
    # depositos: plastico translucido con el liquido a la vista; JAU es el mismo con la jaula pintada, para verlo de lejos
    for z in ('DEP', 'JAU', 'JAUT'):
        yy, xx = malla(z); h, w = yy.shape; g, b = ruido(h, w, 50, 50, 121), ruido(h, w, 80, 6, 122); c = liso(z, '#d3d6d0')*(1+.02*g)[..., None]; hh = np.zeros((h, w), np.float32)
        if z != 'JAUT':
            c = mix(c, rgb('#a3b0a6'), .75*sm(h*.17, h*.20, yy)); c = mix(c, rgb('#e6e8e3'), .25*np.exp(-((yy-h*.165)/4)**2))
            for y in np.linspace(.12, .88, 5)*h: hh += 5*np.exp(-((yy-y)/9)**4)
            c *= (1-.25*np.exp(-((yy-h)/30)**2))[..., None]
        if z == 'DEP': pon(z, c, .38, hh); continue
        def lineas(vs, hs):
            k = np.zeros((h, w), np.float32)
            for x in vs: k = np.maximum(k, np.exp(-((xx-x*w)/4.5)**4))
            for y in hs: k = np.maximum(k, np.exp(-((yy-y*h)/4.5)**4))
            return k
        k = lineas((.02, .25, .5, .75, .98), (.03, .26, .5, .74, .97)) if z == 'JAU' else lineas((.02, .33, .67, .98), (.02, .98)); so = np.roll(k, (5, 3), (0, 1)); c *= (1-.35*so)[..., None]; c = mix(c, rgb('#8f9597'), k)
        if z == 'JAUT': t = np.hypot(xx-w/2, yy-h/2); c = mix(c, rgb('#a52a22'), sm(44, 41, t)); hh += 5*sm(46, 40, t)
        pon(z, c, .42, hh+6*k)
    # cajones: tablero contrachapado con sus rotulos; LIS lleva ademas los listones, para verlo de lejos
    for i, z in enumerate(('CAJ0', 'CAJ1', 'LIS')):
        yy, xx = malla(z); h, w = yy.shape; c, hh = veta(h, w, 131+5*i, '#b39664', '#d2b685', 26); hh = hh*.45; ti = (38, 34, 30)
        nud = np.zeros((h, w), np.float32); rn = np.random.default_rng(i)
        for _ in range(7): nud += np.exp(-(((xx-rn.uniform(0, w))/9)**2+((yy-rn.uniform(0, h))/5)**2))
        c = mix(c, rgb('#5e4426'), np.clip(.7*nud, 0, .8))
        def et(d):
            if i == 0:
                d.text((240, 120), 'TALLERES ARLA', font=F(34), fill=ti, anchor='mm'); d.text((240, 164), 'MAQUINARIA', font=F(26), fill=ti, anchor='mm'); d.text((130, 380), 'BRUTO 1 850 kg', font=F(17), fill=ti, anchor='mm'); d.text((130, 404), 'NETO 1 620 kg', font=F(17), fill=ti, anchor='mm')
                d.rectangle((285, 225, 415, 262), fill=(168, 38, 30)); d.text((350, 244), 'FRÁGIL', font=F(25), fill=(236, 230, 214), anchor='mm')
                for x in (322, 378): d.polygon([(x-6, 410), (x-6, 340), (x-20, 340), (x, 308), (x+20, 340), (x+6, 340), (x+6, 410)], fill=ti)
                d.rectangle((298, 418, 402, 424), fill=ti); d.rectangle((70, 215, 180, 290), fill=(224, 220, 206)); [d.line((80, y, 170-(y*7 % 30), y), fill=(70, 70, 70), width=2) for y in range(228, 284, 10)]
            elif i == 1:
                d.text((240, 210), 'Nº 27', font=F(48), fill=ti, anchor='mm'); d.text((240, 270), 'NO VOLCAR', font=F(28), fill=ti, anchor='mm')
                d.polygon([(330, 330), (390, 330), (378, 372), (364, 380), (364, 404), (378, 412), (342, 412), (356, 404), (356, 380), (342, 372)], fill=ti)
        c = mix(c, dibuja(c, et), np.clip(.86-.1*np.abs(hh*2), .5, 1))
        if z == 'LIS':
            l, lh = veta(h, w, 150, '#8f7347', '#b3935f'); k = np.zeros((h, w), np.float32)
            for a in (.0, .5, 1.): k = np.maximum(k, (np.abs(xx/w-a) < (.075 if a in (0, 1) else .035)).astype(np.float32))
            for a in (0, 1.): k = np.maximum(k, (np.abs(yy/h-a) < .075).astype(np.float32))
            so = cv2.GaussianBlur(k, (0, 0), 5)*(1-k); c = mix(c*(1-.6*so)[..., None], l, k); hh = hh+6*k
        pon(z, c, .82, hh)
    # bobinas: disco de tablas con sus pernos y el cable enrollado
    z = 'DIS'; yy, xx = malla(z); h, w = yy.shape; c, hh = veta(h, w, 161, '#836a44', '#ab8f60'); r = np.hypot(xx-w/2, yy-h/2)/(w/2); T = h/9
    for i in range(9): q = slice(int(i*T), int((i+1)*T)); c[q] *= 1+(.09, -.05, .03, -.08, .06, -.02, .08, -.06, .02)[i]
    j = np.exp(-((((yy+T/2) % T)-T/2)/2.2)**2); c *= (1-.6*j)[..., None]; hh -= 4*j
    def et(d): d.text((w/2, h*.225), 'HILATEC', font=F(46), fill=(28, 60, 100), anchor='mm'); d.text((w/2, h*.79), 'CABLE 3 x 95', font=F(26), fill=(40, 36, 30), anchor='mm'); d.arc((w*.12, h*.12, w*.88, h*.88), 150, 210, fill=(150, 40, 30), width=7); d.polygon([(w*.135, h*.27), (w*.215, h*.30), (w*.155, h*.36)], fill=(150, 40, 30))
    c = mix(c, dibuja(c, et), np.full((h, w), .85)); k = sm(.21, .20, r); c = mix(c, rgb('#7d8487'), k); hh += 4*k; k0 = sm(.10, .09, r)
    for i in range(6): t = np.hypot((xx-w/2)/(w/2)-.42*np.cos(i*np.pi/3), (yy-h/2)/(h/2)-.42*np.sin(i*np.pi/3)); k = sm(.040, .034, t); c = mix(c*(1-.4*np.exp(-((t-.04)/.012)**2))[..., None], rgb('#83898b'), k); hh += 5*k
    pon(z, mix(c, rgb('#0c0b0a'), k0), .8, hh-6*k0)
    for i, col in enumerate(('#232426', '#b4531c')):
        z = f'CAB{i}'; yy, xx = malla(z); h, w = yy.shape; p = np.abs(np.sin(np.pi*(xx/w*13+yy/h*1.))); g = ruido(h, w, 20, 60, 171+i); pon(z, liso(z, col)*(.35+.75*p**.6+.04*g)[..., None], .5, 5*p**.5)
    x, y, w, h = ZONAS['MAD']; c, hh = veta(h, w, 181, '#7f6a4a', '#ab9166'); pon('MAD', c, .85, hh)
    x, y, w, h = ZONAS['PAL']; n = len(COLORES)
    for i, (k, c) in enumerate(COLORES.items()):
        q = (slice(y+i*h//n, y+(i+1)*h//n), slice(x, x+w)); C[q] = rgb(c); R[q] = .45 if k in ('zinc', 'fleje') else .62; M[q] = .6 if k in ('zinc', 'fleje') else 0
    co.guardar(SAL, 'Bultos', C, R, M, H)
if __name__ == '__main__': main()
