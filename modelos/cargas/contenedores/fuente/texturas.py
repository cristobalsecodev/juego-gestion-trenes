"""Una textura por contenedor: costado, puertas, frente, techo y franja lisa. La del nivel lejano lleva pintadas las ondas de la chapa."""
import os, sys, numpy as np, cv2; from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; os.makedirs(SAL, exist_ok=True)
AN, AL = 2.438, 2.591; K = 320; H = 2048; HL = int(AL*K)                        # px por metro; alto de la tira del costado
PASO = .278                                                                    # paso de las ondas
FT = '/usr/share/fonts/truetype/liberation/LiberationSans-'
class Hoja:
    """reparto de la textura segun el largo del contenedor"""
    def __init__(s, L): s.L = L; s.N = 2048 if L < 7 else 4096; s.y2 = HL+12; s.R = {'lado': (4, 4, L, AL), 'puerta': (4, s.y2, AN, AL), 'frente': (4+int(AN*K)+8, s.y2, AN, AL)}; s.yt = 2*(HL+12); s.RT = (4, s.yt, L, AN*.25); s.lisa = (4, s.yt+int(AN*.25*K)+8)
    def uv(s, z, u, v): x, y, w, h = s.R[z]; return ((x+np.clip(u, .004, w-.004)*K)/s.N, 1-(y+np.clip(h-v, .004, h-.004)*K)/H)
    def techo(s, y, x): a, b, w, h = s.RT; return ((a+np.clip(y, .004, w-.004)*K)/s.N, 1-(b+np.clip(x*.25, .004, h-.004)*K)/H)
    def liso(s, u, v): t = abs(u) % 11.6; t = min(t, 11.6-t); return ((4+(t % (s.N/K-.1))*K)/s.N, 1-(s.lisa[1]+4+np.clip(v, 0, .24)*K)/H)       # pintura sin rotulos
    def pal(s, k): return ((s.N-30-60*k)/s.N, 1-(H-30)/H)
PAL = [('#8c8a84', .4, .8), ('#17171a', .8, 0), ('#5b3a28', .8, .1), ('#c9c6bb', .6, 0)]        # zincado, goma, hierro oxidado, blanco
def control(c):                                                                # digito de control ISO 6346
    v = {}; n = 10
    for l in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
        if n % 11 == 0: n += 1
        v[l] = n; n += 1
    return str(sum((v[a] if a in v else int(a))*2**i for i, a in enumerate(c)) % 11 % 10)
assert control('CSQU305438') == '3'                                           # ejemplo de la norma
# nombre: largo, tonos de la pintura, codigo, rotulos(fn, w), tara y masa maxima
MODELOS = {
 'Contenedor_20_Renfe': (6.058, ('#cf9a1c', '#dcae35', '#b9851a'), 'RNFU204518', 'renfe', '22G1', 2230, 24000),
 'Contenedor_20_Rojo': (6.058, ('#a83a2c', '#b9503f', '#8e2e23'), 'IBMU318204', 'ibermar', '22G1', 2280, 24000),
 'Contenedor_20_Gris': (6.058, ('#76807d', '#8a9490', '#616b69'), 'NRCU640713', 'nortic', '22G1', 2250, 24000),
 'Contenedor_40_Azul': (12.192, ('#1f4a7a', '#2f5e90', '#173a62'), 'ATLU521960', 'atlantica', '42G1', 3780, 30480),
 'Contenedor_40_Verde': (12.192, ('#2c6a4e', '#3b7d5f', '#21523c'), 'CTBU807342', 'cantabrica', '42G1', 3750, 30480)}
def rotulo(d, x, y, t, alto, f, tp='Bold', est=1., centro=False):
    F = ImageFont.truetype(FT+tp+'.ttf', max(6, int(alto*K*1.38))); w = int(F.getlength(t))+int(F.size*.3); o = int(F.size*.35); m = Image.new('L', (w, int(F.size*1.4)+o)); ImageDraw.Draw(m).text((2, o-F.getbbox('H')[1]), t, font=F, fill=255); w2 = int(w*est); d.bitmap((int(x*K-(w2/2 if centro else 0)), int(y*K)-o), m.resize((w2, m.size[1]), Image.LANCZOS), fill=f)
def lateral(d, L, m, B):
    """rotulos del costado; coordenadas en metros desde la esquina superior izquierda"""
    if m == 'renfe':                                                          # amarillo, blanco y azul, como en la foto de la ficha de la MMC3
        d.rectangle((0, 1.62*K, L*K, 1.98*K), fill=(206, 204, 194)); d.rectangle((0, 1.98*K, L*K, 2.6*K), fill=(196, 194, 184))
        for x0, x1 in ((.0, .9), (2.15, 4.0), (5.1, L)): d.polygon([(x0*K, 2.6*K), (x0*K, 1.80*K), (x1*K, 1.80*K), ((x1+.25)*K, 2.6*K)], fill=(38, 86, 150))
        rotulo(d, 1.75, .72, 'RENFE', .46, (38, 86, 150), est=1.05); az = (38, 86, 150); a = lambda k: [((1.05+k*u)*K, (.95+k*v)*K) for u, v in ((-.42, -.03), (.10, -.03), (-.14, -.30), (.12, -.40), (.45, -.02), (-.42, -.01))]; d.polygon(a(1), fill=az); d.polygon(a(-1), fill=az)
    elif m == 'ibermar': rotulo(d, L/2, .82, 'IBERMAR', .62, B, est=1.12, centro=True); rotulo(d, L/2, 1.62, 'LÍNEAS MARÍTIMAS', .17, B, centro=True)
    elif m == 'nortic': d.rectangle((.55*K, .75*K, 1.45*K, 1.65*K), fill=(184, 52, 38)); rotulo(d, 1.0, .88, 'N', .64, B, centro=True); rotulo(d, 1.75, .88, 'nortic', .62, (28, 34, 38), 'BoldItalic')
    elif m == 'atlantica':
        rotulo(d, L/2, .66, 'ATLÁNTICA', .98, B, est=1.15, centro=True)
        for i in range(3): d.line([((1.0+t*.1)*K, (1.98+.11*i+.05*np.sin(t*.55))*K) for t in range(103)], fill=(150, 184, 210), width=int(.05*K))
    else: rotulo(d, .9, .70, 'CANTÁBRICA', .80, (226, 200, 90), 'BoldItalic', 1.05); rotulo(d, .95, 1.72, 'CONTENEDORES', .30, B)
def matricula(d, x, y, cod, tipo, B, col=False):
    t = f'{cod[:4]} {cod[4:]} {control(cod)}'
    if col: [rotulo(d, x, y+.155*i, c, .11, B) for i, c in enumerate(cod[:4]+cod[4:]+control(cod))]
    else: rotulo(d, x, y, t, .11, B); rotulo(d, x, y+.16, tipo, .11, B)
def main():
    sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as c_; ruido, mix, sm, rgb = c_.ruido, c_.mix, c_.sm, c_.rgb
    for j, (n, (L, tonos, cod, marca, tipo, tara, bruto)) in enumerate(MODELOS.items()):
        if sys.argv[1:] and n not in sys.argv[1:]: continue
        s = Hoja(L); N = s.N; sd = 1000+50*j; B = (222, 220, 210); OX, OX2 = rgb('#5a2f1d'), rgb('#7c4527'); im = Image.new('RGBA', (N, H), (0, 0, 0, 0))
        def capa(z, f): x, y, w, h = s.R[z]; t = Image.new('RGBA', (int(w*K), int(h*K)), (0, 0, 0, 0)); f(ImageDraw.Draw(t)); im.paste(t, (x, y))
        def lado(d): lateral(d, L, marca, B); matricula(d, L-1.95, .20, cod, tipo, (30, 34, 40) if marca in ('renfe', 'nortic') else B)
        def fren(d): d.rectangle((0, 1.62*K, AN*K, 2.6*K), fill=(206, 204, 194)) if marca == 'renfe' else None; matricula(d, .80, .22, cod, tipo, (30, 34, 40) if marca in ('renfe', 'nortic') else B)
        def puer(d):
            C = (30, 34, 40) if marca in ('renfe', 'nortic') else B; d.rectangle((0, 1.62*K, AN*K, 2.6*K), fill=(206, 204, 194)) if marca == 'renfe' else None; matricula(d, 1.36, .24, cod, tipo, C)
            for i, (a, b) in enumerate((('MAX. GROSS', bruto), ('TARE', tara), ('NET', bruto-tara), ('CU. CAP.', None))): rotulo(d, 1.36, .66+.20*i, a, .055, C); rotulo(d, 1.36, .74+.20*i, f'{b:,} KG'.replace(',', ' ') if b else ('33,2 M³' if L < 7 else '67,6 M³'), .062, C)
            d.rectangle((.42*K, 1.30*K, .66*K, 1.52*K), fill=(196, 194, 186)); d.rectangle((.42*K, 1.30*K, .66*K, 1.34*K), fill=(60, 60, 60)); rotulo(d, .30, .30, {'renfe': 'RENFE', 'ibermar': 'IBERMAR', 'nortic': 'nortic', 'atlantica': 'ATLÁNTICA', 'cantabrica': 'CANTÁBRICA'}[marca], .17, C, est=.62 if len(marca) > 8 else 1)
        capa('lado', lado); capa('frente', fren); capa('puerta', puer)
        c, r, R, st, m = c_.pintura(H, N, [rgb(t) for t in tonos], OX, sd, .7); t = np.asarray(im, np.float32); a = t[..., 3]/255*np.clip(.92-.05*m-.05*st, .5, 1); c = mix(c, t[..., :3], a)
        # suciedad por zonas: oxido abajo y en los cantos, churretes desde arriba
        for z, (x, y, w, h) in list(s.R.items())+[('techo', s.RT)]:
            q = (slice(y, y+int(h*K)), slice(x, x+int(w*K))); hh, ww = c[q].shape[:2]; V = np.linspace(h, 0, hh, dtype=np.float32)[:, None]; n1, n2, n3 = ruido(hh, ww, 6, 14, sd+7), ruido(hh, ww, 60, 40, sd+8), ruido(hh, ww, 2.5, 90, sd+9)
            ab = np.clip(.55*sm(.45, .05, V)*(1+.5*n2)+.25*sm(h-.25, h-.05, V), 0, .8) if z != 'techo' else np.full((hh, ww), .5, np.float32); c[q] = mix(c[q], rgb('#6b5a48'), np.clip(.10+.07*n2+.10*np.clip(n3, 0, 2)+ab*.45+(.25 if z == 'techo' else 0), 0, .75))
            g = sm(2.0, 2.35, n1*.75+n2*.55+ab*.9); c[q] = mix(c[q], OX2, np.clip(cv2.GaussianBlur(g, (0, 0), 3)*.5, 0, .6)); c[q] = mix(c[q], OX, g*.9); r[q] += .2*g; R[q] -= .6*g
        met = np.zeros((H, N), np.float32); y = s.lisa[1]; q = slice(y, y+90); c[q] = mix(c[q], OX2, np.clip(.18+.2*sm(1., 1.8, ruido(90, N, 8, 8, sd+20)), 0, 1))
        lej = c.copy()                                                        # version del nivel lejano: ondas pintadas
        for z in ('lado', 'frente'): x, y, w, h = s.R[z]; q = (slice(y+int(.10*K), y+int((h-.16)*K)), slice(x, x+int(w*K))); u = ((np.arange(int(w*K))/K-.09) % PASO)/PASO; som = np.interp(u, (0, .26, .30, .48, .52, .75, .80, .97, 1), (1.03, 1.03, .72, .72, .86, .86, 1.12, 1.12, 1.03)); lej[q] *= som[None, :, None]
        x, y, w, h = s.R['puerta']; q = slice(y, y+int(h*K)); [lej.__setitem__((q, slice(x+int(b*K), x+int((b+.035)*K))), rgb('#8c8a84')*.8) for b in (.30, .86, 1.54, 2.10)]
        for i, (hx, ro, me) in enumerate(PAL): q = (slice(H-60, H), slice(N-60*(i+1), N-60*i)); c[q] = lej[q] = rgb(hx); r[q] = ro; met[q] = me
        c_.guardar(SAL, n, c, r, met, R); cv2.imwrite(f'{SAL}/T_{n}_Lejos.png', cv2.resize(np.uint8(np.clip(lej, 0, 255))[..., ::-1], None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)); print(n, cod, control(cod))
if __name__ == '__main__': main()
