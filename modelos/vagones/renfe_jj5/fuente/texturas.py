"""Atlas de la portabobinas con toldo JJ5: bastidor pardo muy oscuro, toldo gris y testeros y placas verdes."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_mmc3/fuente')); import plataforma as pl; from PIL import Image, ImageDraw, ImageFont; co = pl.co
mmb = co.cargar('texturas_mmb2', co.RAIZ+'/vagones/renfe_mmb/fuente/texturas.py')
NUM = '32714774226'; DC = pl.digito(NUM); assert pl.digito('32714774100') == '0' and pl.digito('32714774341') == '0'         # extremos de la serie (*) en la ficha
PARDO = ('#3d3430', '#483d38', '#2f2825'); VERDE = ('#2f5240', '#38604b', '#274536'); L2 = 5.4; HL, HP = 676, 232; PZ = (.86, .62)          # medio largo util de la tira; altos del toldo y de las placas; ancho y alto de una placa
AR = [-5.18+10.36*i/12 for i in range(13)]                      # arcos del toldo
F = lambda px: ImageFont.truetype(pl.FT+'Bold.ttf', max(6, int(px)))
def lona(h, N=4096):
    """media seccion del toldo, del borde de abajo (v = 0, arriba en la tira) a la cumbrera; u = distancia al centro hacia la derecha de quien mira"""
    ruido, mix, sm, rgb = co.ruido, co.mix, co.sm, co.rgb; K = N/(2*L2); r = ((np.arange(N)+.5)/K-L2)[None]; v = ((np.arange(h)+.5)/h)[:, None]
    a = ruido(h, N, 34, 70, 81); b = ruido(h, N, 40, 8, 82); c = ruido(h, N, 14, 60, 83); d = ruido(h, N, 1.2, 1.2, 84); w = ruido(h, N, 120, 30, 85); al = sm(.45, .8, v)
    R = 5.*a*(.4+al)+1.4*b*(.1+al)+.8*c+4*w+.05*d; col = mix(np.broadcast_to(rgb('#8b867a'), (h, N, 3)), rgb('#a5a298'), np.clip(.45+.07*a+.09*w, 0, 1)); col = mix(col, rgb('#5d5a52'), np.clip(np.float32(.035)*c+.02*b+.06+.38*sm(.16, 0, v)+.10*al, 0, .55))
    for y in AR: k = np.exp(-((r-y)/.030)**2); R = R+7*np.exp(-((r-y)/.05)**2)*sm(.35, .6, v); col = mix(col, rgb('#6b685f'), .22*k*np.ones_like(v)*sm(.35, .6, v))
    for q in (.03, .50): R = R+1.6*(np.abs(v-q) < .006); col = mix(col, rgb('#6a675e'), .35*(np.abs(v-q) < .004)*np.ones_like(r))
    im = Image.fromarray(np.uint8(np.clip(col, 0, 255))); g = ImageDraw.Draw(im); X = lambda t: (t+L2)*K; kv = h/3.35; Q = lambda t: t*kv          # rotulos: t = metros desde el borde de abajo, y la tira crece hacia abajo, asi que van volteados
    y0, y1 = 1.28, 1.72; lab = Image.new('RGB', (int(.92*K), int((y1-y0)*kv)), (201, 74, 40)); l = ImageDraw.Draw(lab)
    for i in range(2):
        for j in range(4): x = 8+j*(lab.width-10)/4; y = 6+i*(lab.height-6)/2; l.rectangle((x, y, x+lab.width/4-10, y+lab.height/2-10), fill=(226, 222, 212)); l.rectangle((x+12, y+14, x+lab.width/4-24, y+lab.height/2-26), outline=(60, 56, 52), width=3)
    im.paste(lab.transpose(Image.FLIP_TOP_BOTTOM), (int(X(3.92)), int(Q(y0)))); return np.asarray(im, np.float32), np.clip(.46+.08*a+.05*c, .3, .8)*np.ones((h, N), np.float32), R
def placas(h, N=4096):
    """las dos placas verdes de cada costado, izquierda y derecha segun se mira, una al lado de otra"""
    c = np.broadcast_to(co.rgb(VERDE[0]), (h, N, 3)); c = co.mix(c, co.rgb(VERDE[1]), np.clip(.4+.2*co.ruido(h, N, 30, 30, 91), 0, 1)); im = Image.fromarray(np.uint8(c)); d = ImageDraw.Draw(im); k = (h-6)/PZ[1]; W = (222, 220, 210); o = PZ[0]*k; T = lambda x, y, t, a, f=W: d.text((x*k+2, y*k+2), t, font=F(a*k*1.38), fill=f); Q = lambda a, b, x, y, f=W, g=2, ll=None: d.rectangle((a*k+2, b*k+2, x*k+2, y*k+2), outline=f, width=g, fill=ll)
    for i, t in enumerate(('32 RIV', '71 RENFE', f'{NUM[4:7]} {NUM[7]} {NUM[8:]}-{DC}', 'Shimms')): T(.04, .035+.095*i, t, .062)
    T(.04, .44, '23 400 kg', .042); T(.04, .51, '12,04 m   JJ5', .042)
    for i, fl in enumerate((('', 'A', 'B', 'C'), ('S', '40,6', '48,6', '56,6'))):                    # 16, 18 y 20 t por eje menos la tara
        for j, t in enumerate(fl): x, y = .46+.095*j, .05+.075*i; Q(x, y, x+.095, y+.075); T(x+.008, y+.018, t, .032)
    Q(.50, .28, .80, .56, ll=(196, 190, 178)); [T(.515, .295+.052*i, t, .028, (50, 40, 36)) for i, t in enumerate(('CUNA         t', '1  2250  28,5', '2-4 1700  15', '3  2700    45', '5  2250  28,3'))]
    x = PZ[0]; Q(x+.03, .03, x+.30, .14); T(x+.04, .05, 'REV', .036); T(x+.04, .21, '- 7,00 m -', .046); Q(x+.10, .32, x+.22, .41, ll=(222, 220, 210)); T(x+.12, .335, '●', .045, (40, 40, 40)); Q(x+.10, .49, x+.62, .57); T(x+.12, .50, '6 REV  AGU  17.4.00', .034)
    cx, cy, r = (x+.56)*k, .25*k, .185*k; d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=(190, 48, 38)); r *= .82; d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=(224, 220, 212)); d.rectangle((cx-.09*k, cy-.05*k, cx+.09*k, cy+.03*k), fill=(38, 36, 34)); [d.ellipse((cx+q*k-7, cy+.03*k, cx+q*k+7, cy+.03*k+14), fill=(38, 36, 34)) for q in (-.06, .06)]; d.line((cx-r*.7, cy-r*.7, cx+r*.7, cy+r*.7), fill=(190, 48, 38), width=int(.032*k)); return np.asarray(im, np.float32), np.full((h, N), .5, np.float32), .3*co.ruido(h, N, 5, 5, 93)
tex = pl.Atlas(.48, 1.84, 150, True, largo=2*L2, iguales=True, altos=(110, 90), zonas={'lona': (HL, lona), 'placas': (HP, placas), 'verde': (112, VERDE)})
def rotulos(T, R, sd):
    n = f'{NUM[:2]} {NUM[2:4]} {NUM[4:7]} {NUM[7]} {NUM[8:]}-{DC}'; W = (206, 202, 192)
    T(-1.18, .74, 'Shimms', .07, W); T(-.72, .74, n, .07, W); T(-1.18, 1.20, 'CARGA MAX. 56 600 kg', .05, W); T(.42, 1.20, '- 12,04 m -', .05, W); T(-2.6, 1.20, 'JJTD  005.226', .06, W); T(2.45, 1.10, 'Y 21-Cse', .05, W)
    R(-1.18, -.62, .82, 1.02, W, 2); R(-.55, -.25, .82, 1.02, W, 2); R(.42, .72, .90, 1.10, W, 2); T(.45, 1.06, 'REV', .045, W); R(3.98, 4.42, 1.40, 1.82, W, 2, (47, 82, 64)); [T(4.01, 1.80-.085*i, t, .05, W) for i, t in enumerate(('TOLDO', 'CERRADO', 'Y FIJADO', 'ANTES DE', 'CIRCULAR'))]
def cunas(h, N=4096): c, r, R = mmb.cunas(h, N); g = c.mean(2, keepdims=True); return co.mix(np.repeat(g, 3, 2), c, np.full((h, N), .35))*.9, r, R
def main(): tex.pintar(SAL, 'JJ5', PARDO, ('#2e2826', '#383130', '#211d1c'), '#4a2e24', rotulos, cunas, mugre=.10, dano=.45)
if __name__ == '__main__': main()
