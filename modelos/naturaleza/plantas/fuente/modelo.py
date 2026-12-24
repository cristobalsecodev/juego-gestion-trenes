"""Matorrales, hierbas, flores, cultivos y plantas del desierto. Uso: python modelo.py [nombre | Prefijo*]..."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from nat import *
MODELOS = {}; AT, AL, ME, MD, DE, BO = 'atlantico', 'alpino', 'meseta', 'mediterraneo', 'desierto', 'boreal'
def pon(n, fn, nombre, climas, alto, notas='', tipo='planta', **k): MODELOS[n] = (fn, {'nombre': nombre, 'tipo': tipo, 'climas': climas, 'altura_m': alto, 'niveles': 3, **k, 'notas': notas})
def ma(*a, **k): return lambda g: mata(g, *a, **k)
# ---- matorral ----
pon('Tojo', ma(1.0, 1.35, ['tojo'], .85, 46, 1), 'Tojo en flor', [AT], 1.35); pon('Brezo', ma(.75, .75, ['brezo'], .62, 38, 2), 'Brezo', [AT, AL], .75); pon('Zarza', ma(1.3, 1.25, ['zarza'], .95, 54, 3, alza=.6), 'Zarza', [AT, ME], 1.25); pon('Retama', ma(1.0, 1.7, ['retama'], 1.1, 44, 4, alza=1.2), 'Retama en flor', [ME, MD, DE], 1.7)
pon('Rododendro', ma(.95, 1.0, ['rododendro'], .75, 44, 5), 'Rododendro', [AL], 1.0); pon('Arandano', ma(.55, .42, ['arandano'], .42, 26, 6), 'Arándano', [AL, AT, BO], .42); pon('Tomillo', ma(.38, .36, ['tomillo'], .36, 22, 7), 'Tomillo', [ME, MD, DE], .36); pon('Azufaifo', ma(1.5, 1.6, ['azufaifo'], 1.05, 56, 8, alza=.8), 'Azufaifo', [DE], 1.6, 'Matorral espinoso típico de Almería.'); pon('Adelfa', ma(1.2, 2.3, ['adelfa'], 1.25, 60, 9, alza=1.1), 'Adelfa en flor', [DE, MD], 2.3, 'En las ramblas.')
pon('Coscoja', ma(1.1, 1.3, ['encina'], .85, 52, 10), 'Coscoja', [ME, MD], 1.3); pon('Matorral_Seco', ma(.8, .9, ['seca'], .85, 26, 11), 'Matorral seco', [DE, ME, BO], .9); pon('Matorral_Nevado', ma(.8, .9, ['seca_nieve'], .9, 26, 12, var=.03), 'Matorral nevado', [BO, AL], .9)
def helecho(g):
    B = g.hojas('Hojas'); r = np.random.default_rng(5)
    for i in range((15, 9, 5)[g.lv]):
        a = i*2.39996; el = r.uniform(.75, 1.15); L = r.uniform(.8, 1.1); hz, lat = V((cos(a), sin(a), 0)), V((-sin(a), cos(a), 0)); s = (4, 2, 1)[g.lv]; p = [V((0, 0, 0))]; e = el
        for j in range(s): p.append(p[-1]+(hz*cos(e)+Z*sin(e))*L/s); e -= 1.15/s
        w = .42*(1, 1.15, 1.4)[g.lv]; b = r.uniform(.85, 1.05); [B.cara([p[j]-lat*w/2, p[j]+lat*w/2, p[j+1]+lat*w/2, p[j+1]-lat*w/2], 'helecho', [Z+hz*.3]*4, (b, b, b*.95), [(0, j/s), (1, j/s), (1, (j+1)/s), (0, (j+1)/s)]) for j in range(s)]
pon('Helecho', helecho, 'Helecho', [AT, AL], .8)
# ---- hierbas y flores: grupos de tarjetas verticales, para sembrar a miles ----
def mancha(R, H, celdas, w, n, sem, fila=None, h_=None, abre=.18, planta=False):
    def f(g):
        B = g.hojas('Hojas'); r = np.random.default_rng(sem); m = max(2, int(n*(1, .5, .25)[g.lv])); e0 = (1, 1.25, 1.6)[g.lv]
        for i in range(m):
            if fila: x, y = -R+2*R*((i % fila)+.5)/fila+r.normal(0, .04), -R+2*R*(i//fila+.5)/max(1, m//fila)+r.normal(0, .04)
            else: a, q = r.uniform(0, 6.28), R*math.sqrt(r.random()); x, y = q*cos(a), q*sin(a)
            an = r.uniform(0, pi); H_ = H*r.uniform(.78, 1.08); b = r.uniform(.84, 1.02); ti = r.normal(0, .04); B.tarjeta((x, y, -.02), (r.normal(0, abre), r.normal(0, abre), 1), (cos(an), sin(an), 0), w*e0*r.uniform(.85, 1.15), H_, celdas[int(r.integers(len(celdas)))], None, (min(1, b*(1+ti)), b, b*(1-ti)*.98))
    return f
for n, a, t, c, al in (('Hierba', (.55, .34, ['hierba'], .55, 14, 21), 'Hierba', [AT, AL], .34), ('Hierba_Alta', (.6, .75, ['hierba_alta'], .75, 14, 22), 'Hierba alta', [AT, AL, ME], .75), ('Hierba_Seca', (.55, .48, ['hierba_seca'], .6, 13, 23), 'Hierba seca', [ME, MD, DE, BO], .48), ('Esparto', (.30, .85, ['esparto'], .95, 10, 24), 'Esparto', [DE, MD, ME], .85), ('Junco', (.45, 1.15, ['junco'], .9, 11, 25), 'Juncos', [AT, ME, BO], 1.15), ('Canaveral', (1.1, 3.2, ['cana'], 1.6, 22, 26), 'Cañaveral', [ME, MD, DE], 3.2), ('Amapolas', (.8, .55, ['amapola'], .62, 13, 27), 'Amapolas', [ME, MD], .55), ('Margaritas', (.8, .48, ['margarita'], .60, 13, 28), 'Margaritas', [AT, AL, ME], .48)): pon(n, mancha(*a), t, c, al)
pon('Trigo', mancha(1.5, .88, ['trigo'], .95, 49, 31, 7, abre=.05), 'Trigo maduro, 3 × 3 m', [ME], .88, 'Casa con el de al lado: se repite para llenar un campo.', 'cultivo', lado_m=3.0)
def girasoles(g):
    B = g.hojas('Hojas'); r = np.random.default_rng(6); n = (16, 16, 9)[g.lv]; k = int(math.sqrt(n))
    for i in range(n):
        x, y = -1.5+3*(i % k+.5)/k+r.normal(0, .07), -1.5+3*(i//k+.5)/k+r.normal(0, .07); h = r.uniform(1.45, 1.75); a0 = r.normal(0, .3)
        for a in ((0, pi/2) if g.lv == 0 else (0,)): b = r.uniform(.88, 1.02); B.tarjeta((x, y, -.02), (.03, -.10, 1), (cos(a+a0), sin(a+a0), 0), h*.52*(1, 1, 1.5)[g.lv], h, 'girasol', None, (b, b, b))
pon('Girasoles', girasoles, 'Girasoles, 3 × 3 m', [ME], 1.7, 'Casa con el de al lado. Todas las flores miran a −Z, hacia el sol.', 'cultivo', lado_m=3.0)
def vina(hojas_):
    def f(g):
        """linea de vid de 6 m, con cinco cepas"""
        M = g.pieza('Cepas'); r = np.random.default_rng(8)
        for i in range(5):
            y = -3+1.2*(i+.5); x = r.normal(0, .04); M.tubo([(x, y, -.15), (x+.05, y+.03, .16), (x-.05, y-.03, .32), (x+.02, y, .48)], .05, 'cor_olivo', None, 7); [M.tubo([(x+.02, y, .44), (x+.13*s, y+.17*s, .54), (x+.2*s, y+.30*s, .66)], .025, 'cor_olivo', None, 5) for s in (1, -1)] if g.lv < 2 else None
            if hojas_:
                B = g.hojas('Hojas')
                for _ in range((13, 6, 3)[g.lv]): a = r.uniform(0, 6.28); e = (1, 1.35, 1.8)[g.lv]; B.tarjeta((x+r.normal(0, .12), y+r.normal(0, .24), .46+r.uniform(0, .28)), (cos(a)*.9, sin(a)*.9, .55), (-sin(a), cos(a), .2), .62*e, .62*e, 'vid', (x, y, .2), (1, 1, 1), .15)
    return f
pon('Vina', vina(True), 'Viña, 6 m de hilera', [ME, MD], 1.0, 'Se repite a lo largo. Las hileras van a unos 2,5 m.', 'cultivo', lado_m=6.0); pon('Vina_Invierno', vina(False), 'Viña en invierno, 6 m de hilera', [ME, MD], .7, '', 'cultivo', lado_m=6.0)
# ---- desierto ----
def pita(flor):
    def f(g):
        """agave: roseta de hojas gruesas con pincho; una vez en la vida echa un tallo de 6 m con flores"""
        M = g.pieza('Planta'); r = np.random.default_rng(3); n = (30, 20, 12)[g.lv]; s = (5, 3, 2)[g.lv]
        for i in range(n):
            t = i/(n-1); a = i*2.39996; el = .25+1.15*t+r.normal(0, .05); L = r.uniform(1.15, 1.4)*(1-.22*t); hz, lat = V((cos(a), sin(a), 0)), V((-sin(a), cos(a), 0)); p = V((0, 0, .02))+hz*.10; e = el; R = []
            for j in range(s+1):
                u = j/s; w = .125*(.62+1.0*u*(1-u)*2.1)*(1-u**5)+.004; up = (hz*-sin(e)+Z*cos(e)); th = .035*(1-u)+.006; R.append([p-lat*w+up*w*.42, p-up*th, p+lat*w+up*w*.42, p+up*th*.4]); p = p+(hz*cos(e)+Z*sin(e))*L/s; e += (.35 if t < .5 else .05)/s-.22*(1-t)/s
            M.piel(R, 'pita', (1, 1, 1) if t > .12 else '#c9b27a', tapas=False)
        if flor:
            M.tubo([(0, 0, .2), (.03, .02, 2.5), (.02, 0, 5.8)], .055, 'pita', '#c8c08a', 8)
            for i in range(14):
                z = 3.2+2.5*i/13; a = i*2.4; l = .95*(1-.72*i/13); e = V((cos(a)*l, sin(a)*l, z+l*.32)); M.tubo([(0, 0, z), V((cos(a)*l*.6, sin(a)*l*.6, z+.05)), e], .018, 'pita', '#c8c08a', 5); M.torno(e-Z*.05, (0, 0, 1), [(.05, 0), (.20*(1-.4*i/13), .08), (.17*(1-.4*i/13), .15), (.03, .2)], 's_musgo', '#ffe27a', 7)
    return f
pon('Pita', pita(False), 'Pita', [DE, MD], 1.3); pon('Pita_Flor', pita(True), 'Pita en flor', [DE, MD], 5.9, 'El tallo seco se queda en pie años: es la silueta típica de Tabernas y del Cabo de Gata.')
def chumbera(g):
    M = g.pieza('Planta'); r = np.random.default_rng(9); fr = np.random.default_rng(10)
    def pala(o, d, lado, w, h, k):
        o, d, l = V(o), V(d).normalized(), V(lado).normalized(); l = (l-d*l.dot(d)).normalized(); n = d.cross(l); m = (9, 6, 4)[g.lv]; A = [2*pi*i/m-pi/2 for i in range(m)]; c = o+d*h*.5; b = [(cos(a)*w/2*(1-.18*(1-sin(a))/2), sin(a)*h/2) for a in A]; q = r.uniform(.85, 1.05); M.piel([[c+l*x*e+d*y*e+n*t for x, y in b] for t, e in (((-.026, .84), (0, 1), (.026, .84)) if g.lv == 0 else ((-.018, 1), (.018, 1)))], 'chumbera', (q, q, q*.95))
        if g.lv == 0 and k <= 1 and fr.random() < .6: [M.torno(c+l*cos(a)*w*.46+d*sin(a)*h*.48, l*cos(a)+d*sin(a), [(.018, -.01), (.030, .03), (.026, .065), (0, .07)], 'chumbera', '#d8622e', 6) for a in fr.uniform(.4, 2.7, 2)]
        if k > 0:
            for _ in range(int(r.integers(1, 4))): a = r.uniform(-.9, .9); f = o+d*h*.95*cos(a*.75)+l*sin(a)*w*.46; pala(f-d*.02, d*cos(a)+l*sin(a)+n*r.normal(0, .35)+Z*.35, l+n*r.normal(0, .8), w*r.uniform(.78, .98), h*r.uniform(.78, .95), k-1)
    for i in range(7): a = i*2.39996; q = .16*math.sqrt(i); pala((q*2.0*cos(a), q*2.0*sin(a), -.03), (cos(a)*.35, sin(a)*.35, 1), (-sin(a)+r.normal(0, .5), cos(a), 0), .27, .40, 3 if i % 3 == 0 else 2)
pon('Chumbera', chumbera, 'Chumbera', [DE, MD], 1.6)
# ---- flores, Mediterraneo y norte de Europa ----
NO = 'nordico'
pon('Brezo_Flor', ma(.95, .5, ['brezo', 'almendro', 'almendro'], .52, 48, 60, color=(.92, .56, .84), alza=.7), 'Brezo en flor, bajo', [NO, AT], .5, 'Para cubrir una ladera entera.'); pon('Lavanda', ma(.55, .7, ['tomillo', 'almendro'], .62, 44, 61, color=(.66, .58, 1), alza=1.3), 'Lavanda', [MD, ME], .7, 'En hileras, cada 1,5 m.'); pon('Buganvilla', ma(1.5, 2.6, ['rododendro'], 1.0, 62, 62, color=(1, .62, .92), alza=1.0), 'Buganvilla', [MD], 2.6, 'Pegada a una pared blanca.'); pon('Colza', ma(.9, 1.15, ['abedul_otono', 'abedul_otono', 'hierba_alta'], .85, 44, 63, color=(1, 1, .62), var=.06, alza=1.4), 'Colza en flor', [AT, AL, ME], 1.15, 'Para un campo amarillo.'); pon('Romero', ma(.7, .95, ['tomillo'], .62, 38, 64, color=(.8, .92, .95), alza=1.1), 'Romero', [MD, ME], .95)
for n in ('Hierba', 'Hierba_Alta', 'Helecho', 'Arandano', 'Tojo', 'Margaritas', 'Brezo', 'Junco'): MODELOS[n][1]['climas'] = [*MODELOS[n][1]['climas'], *([NO] if NO not in MODELOS[n][1]['climas'] else [])]
if __name__ == '__main__': lanzar('plantas', MODELOS)
