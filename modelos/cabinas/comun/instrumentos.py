"""Lamina de instrumentos de una cabina: esferas, pantallas, pulsadores y rotulos. 1024 x 768, dibujada al doble."""
import math
from PIL import Image, ImageDraw, ImageFont
N, ALTO = 1024, 768; F = '/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf'
ZONAS = {'vel': (0, 0, 256, 256), 'vel2': (256, 0, 512, 256), 'pan1': (512, 0, 768, 192), 'pan2': (768, 0, 1024, 192), 'bot': (512, 192, 768, 256), 'luces': (768, 192, 1024, 256), **{f'm{i}': (128*i, 256, 128*i+128, 384) for i in range(8)},
         'tecl': (0, 384, 128, 512), 'asfa': (128, 384, 256, 512), 'reloj': (256, 384, 384, 512), 'hoja': (384, 384, 512, 576), 'placa': (512, 384, 768, 448), 'aviso': (768, 384, 896, 448), 'etiq': (512, 448, 768, 512), 'registro': (0, 512, 128, 640), 'pan3': (128, 512, 384, 704), 'alta': (896, 384, 1024, 512), 'nivel': (384, 576, 448, 768), 'cinta': (512, 512, 768, 576)}
def uv(n, a=0, b=0):
    """a, b de 0 a 1 desde la esquina de abajo a la izquierda"""
    x0, y0, x1, y1 = ZONAS[n]; e = 1.2; return ((x0+e+(x1-x0-2*e)*a)/N, 1-(y1-e-(y1-y0-2*e)*b)/ALTO)
def _f(t, neg=True): return ImageFont.truetype(F % ('Bold' if neg else 'Regular'), max(7, round(t)))

def lamina(ficha):
    S = 2; im = Image.new('RGB', (N*S, ALTO*S), (40, 40, 42)); d = ImageDraw.Draw(im); oscuro = ficha.get('esferas', 'negras') == 'negras'; fd, tx = ((20, 20, 22), (236, 236, 228)) if oscuro else ((236, 233, 220), (24, 24, 26))
    def z(n): return [k*S for k in ZONAS[n]]
    def centro(xy, t, f, c): d.text(xy, t, font=f, fill=c, anchor='mm')
    def esfera(n, mx, paso, rot, sub=5, rojo=None, div=1):
        x0, y0, x1, y1 = z(n); cx, cy, R = (x0+x1)/2, (y0+y1)/2, (x1-x0)/2; d.rectangle((x0, y0, x1, y1), fill=fd); k = round(mx/paso)*sub
        P = lambda a, r: (cx+R*r*math.sin(a), cy-R*r*math.cos(a)); A = lambda v: math.radians(-135+270*v/mx)
        if rojo: d.arc((cx-R*.93, cy-R*.93, cx+R*.93, cy+R*.93), math.degrees(A(rojo[0]))-90, math.degrees(A(rojo[1]))-90, fill=(200, 40, 30), width=round(R*.07))
        for i in range(k+1): a = math.radians(-135+270*i/k); g = i % sub == 0; d.line((P(a, .92), P(a, .76 if g else .84)), fill=tx, width=round(R*(.035 if g else .016)))
        for i in range(round(mx/paso)+1): v = i*paso; centro(P(A(v), .60), f'{v/div:g}', _f(R*(.17 if mx/paso < 9 else .135)), tx)
        centro((cx, cy+R*.42), rot, _f(R*.15), tx)
    vm = ficha.get('velocimetro', 160); esfera('vel', vm, 20 if vm <= 220 else 50, 'km/h', 4 if vm <= 220 else 5); esfera('vel2', ficha.get('esfuerzo', 300), ficha.get('esfuerzo', 300)/6, ficha.get('esfuerzo_u', 'kN'))
    MED = ficha.get('medidores') or [('bar', 12, 2, (0, 0)), ('bar', 12, 2, (0, 0)), ('bar', 6, 1, None), ('A', 1000, 200, (800, 1000)), ('A', 1000, 200, (800, 1000)), ('kV', 5, 1, (3.6, 5)), ('V bat', 120, 20, None), ('bar', 12, 2, None)]
    for i, (r, m, p, rj) in enumerate(MED): esfera(f'm{i}', m, p, r, 4 if m/p < 7 else 2, rj if rj and rj[1] else None)
    # pantallas
    def pantalla(n, tipo):
        x0, y0, x1, y1 = z(n); w, h = x1-x0, y1-y0; X = lambda a: x0+w*a; Yy = lambda b: y0+h*b; d.rectangle((x0, y0, x1, y1), fill=(8, 10, 14))
        if tipo == 'ertms':                                                      # velocidad circular con el arco de supervision
            cx, cy, R = X(.38), Yy(.46), h*.40; ve = ficha.get('velocimetro', 200); d.arc((cx-R, cy-R, cx+R, cy+R), 135, 405, fill=(150, 150, 150), width=round(R*.08))
            pa = 20 if ve <= 200 else 40 if ve <= 280 else 50; k = math.floor(ve/pa)
            for i in range(k+1): a = math.radians(-135+270*i*pa/ve); d.line(((cx+R*.88*math.sin(a), cy-R*.88*math.cos(a)), (cx+R*.72*math.sin(a), cy-R*.72*math.cos(a))), fill=(230, 230, 230), width=3); centro((cx+R*.56*math.sin(a), cy-R*.56*math.cos(a)), f'{i*pa}' if i % 2 == 0 or k < 8 else '', _f(R*.13), (230, 230, 230))
            d.ellipse((cx-R*.22, cy-R*.22, cx+R*.22, cy+R*.22), fill=(200, 200, 200)); centro((cx, cy), '0', _f(R*.24), (10, 10, 10)); d.rectangle((X(.04), Yy(.10), X(.075), Yy(.82)), outline=(120, 120, 120), width=2); d.rectangle((X(.045), Yy(.5), X(.07), Yy(.815)), fill=(190, 190, 190))
            for i in range(6): d.line((X(.74), Yy(.10+.12*i), X(.97), Yy(.10+.12*i)), fill=(60, 80, 110), width=2)
            d.polygon([(X(.80), Yy(.75)), (X(.80), Yy(.3)), (X(.88), Yy(.3)), (X(.88), Yy(.18)), (X(.95), Yy(.18)), (X(.95), Yy(.75))], fill=(36, 62, 96))
            for i in range(5): d.rectangle((X(.04+.19*i), Yy(.89), X(.20+.19*i), Yy(.98)), outline=(90, 100, 120), width=2)
        elif tipo == 'ambar':
            d.rectangle((x0, y0, x1, y1), fill=(66, 24, 6))
            for i, t in enumerate(('RENFE  %s' % ficha.get('numero', ''), 'TENSION CATENARIA     0.0 kV', 'ESFUERZO              0 kN', 'VELOCIDAD PREF.       0 km/h', 'FRENO ELECTRICO       OK', 'PANTOGRAFO            BAJADO', 'DISYUNTOR             ABIERTO')): d.text((X(.07), Yy(.08+.12*i)), t, font=_f(h*.066), fill=(255, 148, 42))
            d.line((X(.05), Yy(.19), X(.95), Yy(.19)), fill=(255, 148, 42), width=2)
        else:                                                                    # estado del tren
            d.rectangle((x0, y0, x1, Yy(.12)), fill=(24, 60, 110)); d.text((X(.03), Yy(.025)), ficha.get('nombre', ''), font=_f(h*.075), fill=(255, 255, 255))
            for i in range(4): x = .06+.23*i; d.rounded_rectangle((X(x), Yy(.22), X(x+.21), Yy(.36)), 6, fill=(52, 58, 66), outline=(170, 180, 190), width=2); d.rectangle((X(x+.03), Yy(.25), X(x+.18), Yy(.29)), fill=(120, 170, 210)); d.ellipse((X(x+.03), Yy(.34), X(x+.07), Yy(.39)), fill=(150, 150, 150)); d.ellipse((X(x+.14), Yy(.34), X(x+.18), Yy(.39)), fill=(150, 150, 150))
            for i, (t, v, c) in enumerate((('TRACCION', .0, (40, 190, 80)), ('FRENO', .35, (230, 160, 30)), ('BATERIA', .8, (70, 160, 230)))): d.text((X(.06), Yy(.47+.12*i)), t, font=_f(h*.055), fill=(220, 220, 220)); d.rectangle((X(.36), Yy(.475+.12*i), X(.94), Yy(.53+.12*i)), outline=(120, 120, 120), width=2); d.rectangle((X(.36), Yy(.475+.12*i), X(.36+.58*v), Yy(.53+.12*i)), fill=c)
            for i, c in enumerate(((40, 190, 80), (40, 190, 80), (60, 60, 64), (230, 160, 30), (60, 60, 64))): d.rectangle((X(.06+.18*i), Yy(.86), X(.21+.18*i), Yy(.96)), fill=c)
    for n, t in zip(('pan1', 'pan2', 'pan3'), ficha.get('pantallas', ('ertms', 'tren', 'tren'))): pantalla(n, t)
    # pulsadores y pilotos
    x0, y0, x1, y1 = z('bot'); d.rectangle((x0, y0, x1, y1), fill=(30, 28, 28)); C = [(210, 190, 60), (60, 90, 170), (220, 220, 214), (190, 50, 40), (60, 140, 80), (220, 220, 214)]
    for j in range(2):
        for i in range(12): a = x0+(x1-x0)*(.02+.0805*i); b = y0+(y1-y0)*(.09+.46*j); d.rounded_rectangle((a, b, a+(x1-x0)*.066, b+(y1-y0)*.36), 5, fill=C[(i*5+j*2) % 6]); d.line((a+7, b+13, a+22, b+13), fill=(30, 30, 30), width=3)
    x0, y0, x1, y1 = z('luces'); d.rectangle((x0, y0, x1, y1), fill=(24, 24, 26)); C = [(120, 26, 20), (130, 92, 20), (26, 96, 44), (120, 120, 112), (22, 60, 110), (130, 92, 20), (26, 96, 44), (120, 26, 20)]
    for i in range(8): a = x0+(x1-x0)*(.0625+.125*i); r = (y1-y0)*.18; b = (y0+y1)/2-6; d.ellipse((a-r-5, b-r-5, a+r+5, b+r+5), fill=(150, 150, 152)); d.ellipse((a-r, b-r, a+r, b+r), fill=C[i]); d.ellipse((a-r*.55, b-r*.6, a-r*.05, b-r*.1), fill=tuple(min(255, k+70) for k in C[i]))
    x0, y0, x1, y1 = z('tecl'); d.rectangle((x0, y0, x1, y1), fill=(46, 44, 46)); d.rectangle((x0+20, y0+16, x1-20, y0+80), fill=(110, 128, 92)); d.text((x0+30, y0+30), 'TREN-TIERRA', font=_f(26), fill=(24, 34, 20))
    for i in range(4):
        for j in range(4): a, b = x0+22+i*56, y0+98+j*38; d.rounded_rectangle((a, b, a+44, b+28), 5, fill=(190, 40, 34) if (i, j) == (3, 3) else (206, 200, 178)); centro((a+22, b+14), '123A456B789C*0#D'[j*4+i], _f(20), (30, 30, 30))
    x0, y0, x1, y1 = z('asfa'); d.rectangle((x0, y0, x1, y1), fill=(34, 34, 36)); centro(((x0+x1)/2, y0+24), 'ASFA', _f(30), (235, 235, 230))
    for i, c in enumerate(((190, 40, 30), (210, 160, 30), (40, 130, 60), (220, 220, 214), (40, 80, 160), (190, 40, 30))): a, b = x0+48+(i % 3)*80, y0+92+(i//3)*88; d.ellipse((a-32, b-32, a+32, b+32), fill=(160, 160, 162)); d.ellipse((a-26, b-26, a+26, b+26), fill=c)
    x0, y0, x1, y1 = z('reloj'); cx, cy = (x0+x1)/2, (y0+y1)/2; d.rectangle((x0, y0, x1, y1), fill=(240, 238, 228))
    for i in range(12): a = math.radians(30*i); d.line((cx+104*math.sin(a), cy-104*math.cos(a), cx+84*math.sin(a), cy-84*math.cos(a)), fill=(20, 20, 20), width=7)
    d.line((cx, cy, cx-44, cy-34), fill=(20, 20, 20), width=9); d.line((cx, cy, cx+38, cy-70), fill=(20, 20, 20), width=6)
    # papeles y rotulos
    x0, y0, x1, y1 = z('hoja'); d.rectangle((x0, y0, x1, y1), fill=(238, 236, 226)); d.text((x0+16, y0+14), 'HORARIO', font=_f(26), fill=(30, 30, 30))
    for i in range(14): b = y0+58+i*22; d.line((x0+14, b+18, x1-14, b+18), fill=(170, 170, 160), width=1); d.rectangle((x0+16, b+4, x0+66+(i*37) % 60, b+11), fill=(90, 90, 90)); d.rectangle((x1-100, b+4, x1-64, b+11), fill=(90, 90, 90)); d.rectangle((x1-50, b+4, x1-20, b+11), fill=(150, 60, 50) if i % 4 == 0 else (90, 90, 90))
    for n, t, a, b in (('placa', ficha.get('numero', 'RENFE'), (120, 24, 20), (236, 220, 170)), ('aviso', 'ALTA TENSIÓN', (226, 184, 40), (20, 20, 20)), ('etiq', 'FRENO    TRACCIÓN    INVERSOR', (26, 26, 28), (226, 226, 220))):
        x0, y0, x1, y1 = z(n); d.rectangle((x0, y0, x1, y1), fill=a); d.rectangle((x0+6, y0+6, x1-6, y1-6), outline=b, width=3); k = 58
        while d.textlength(t, font=_f(k)) > (x1-x0)*.86: k -= 2
        centro(((x0+x1)/2, (y0+y1)/2), t, _f(k), b)
    x0, y0, x1, y1 = z('registro'); d.rectangle((x0, y0, x1, y1), fill=(238, 234, 216))
    for i in range(1, 9): d.line((x0, y0+i*28, x1, y0+i*28), fill=(190, 170, 150), width=1); d.line((x0+i*28, y0, x0+i*28, y1), fill=(200, 190, 170), width=1)
    d.line([(x0+i*8, y0+130+50*math.sin(i*.31)*math.sin(i*.12)) for i in range(33)], fill=(60, 50, 120), width=4)
    x0, y0, x1, y1 = z('alta'); d.rectangle((x0, y0, x1, y1), fill=(226, 184, 40)); d.polygon([(x0+140, y0+30), (x0+80, y0+140), (x0+125, y0+140), (x0+100, y0+226), (x0+180, y0+110), (x0+132, y0+110)], fill=(20, 20, 20))
    x0, y0, x1, y1 = z('nivel'); d.rectangle((x0, y0, x1, y1), fill=(236, 236, 228)); d.rectangle((x0, y0+(y1-y0)*.45, x1, y1), fill=(96, 124, 128))
    for i in range(12): d.line((x0, y0+i*34, x0+30, y0+i*34), fill=(180, 30, 30), width=5)
    x0, y0, x1, y1 = z('cinta'); d.rectangle((x0, y0, x1, y1), fill=(30, 30, 32))
    for i in range(6): d.rounded_rectangle((x0+16+i*82, y0+14, x0+80+i*82, y1-14), 6, fill=(222, 222, 214)); centro((x0+48+i*82, (y0+y1)/2), ('LUZ', 'FARO', 'CALEF', 'ARENA', 'VENT', 'LIMP')[i], _f(18), (30, 30, 30))
    return im.resize((N, ALTO), Image.LANCZOS)
if __name__ == '__main__': import sys; lamina({'numero': '252-001', 'nombre': 'Renfe 252', 'velocimetro': 220, 'pantallas': ('ambar', 'ertms', 'tren')}).save(sys.argv[1])
