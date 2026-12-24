"""Arboles de los climas europeos y del desierto de Tabernas. Uso: python modelo.py [nombre | Prefijo*]...
Cada especie tiene varias formas (A, B...) para que un bosque no parezca copiado. Las _Nevado llevan nieve en las ramas."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from nat import *
MODELOS = {}
def pon(n, fn, nombre, climas, alto, notas='', **k): MODELOS[n] = (fn, {'nombre': nombre, 'tipo': 'arbol', 'climas': climas, 'altura_m': alto, 'niveles': 4, **k, 'notas': notas})
def fr(*a, **k): return lambda g: frondoso(g, *a, **k)
def co(*a, **k): return lambda g: conifera(g, *a, **k)
AT, AL, ME, MD, DE, BO = 'atlantico', 'alpino', 'meseta', 'mediterraneo', 'desierto', 'boreal'
# ---- hoja ancha ----
pon('Roble_A', fr(15, 3.4, 6.2, 'redonda', 'cor_roble', ['roble'], 1.55, 602, .42, 1, 560), 'Roble', [AT], 15)
pon('Roble_B', fr(11.5, 2.4, 5.4, 'ancha', 'cor_roble', ['roble'], 1.45, 532, .34, 5, 460, tronco_dobla=.25), 'Roble', [AT], 11.5)
pon('Haya_A', fr(21, 5., 5.6, 'huevo', 'cor_haya', ['haya'], 1.65, 658, .40, 11, 560, huecos=.18), 'Haya', [AT, AL], 21); pon('Haya_B', fr(17, 5.5, 4.4, 'huevo', 'cor_haya', ['haya'], 1.5, 532, .30, 12, 460), 'Haya', [AT, AL], 17)
pon('Haya_Otono', fr(19, 4.6, 5.2, 'huevo', 'cor_haya', ['haya_otono'], 1.6, 616, .37, 13, 520, huecos=.18), 'Haya en otoño', [AT, AL], 19)
pon('Castano', fr(16, 3., 6.6, 'redonda', 'cor_roble', ['castano'], 1.75, 560, .55, 21, 520, pie_=2.1), 'Castaño', [AT], 16)
pon('Abedul_A', fr(15, 3.6, 3.0, 'llama', 'cor_abedul', ['abedul'], 1.15, 532, .17, 31, 420, huecos=.32, colgante=.45), 'Abedul', [AT, AL, BO], 15); pon('Abedul_B', fr(11, 2.4, 2.5, 'llama', 'cor_abedul', ['abedul'], 1.0, 420, .13, 32, 340, huecos=.34, colgante=.45, inclina=.7), 'Abedul', [AT, AL, BO], 11)
pon('Abedul_Otono', fr(14, 3.2, 2.9, 'llama', 'cor_abedul', ['abedul_otono'], 1.1, 503, .16, 33, 400, huecos=.32, colgante=.4), 'Abedul en otoño', [AL, BO], 14); pon('Abedul_Nevado', fr(14, 3., 2.8, 'llama', 'cor_abedul', ['seca_nieve'], 1.35, 237, .16, 34, 420, huecos=.3, var=.03), 'Abedul sin hojas, nevado', [BO, AL], 14)
pon('Eucalipto_A', fr(26, 11, 4.3, 'huevo', 'cor_eucalipto', ['eucalipto'], 1.6, 461, .36, 41, 420, huecos=.42, colgante=.6, pie_=1.5), 'Eucalipto', [AT], 26, 'Plantado para papel en Galicia y Asturias.'); pon('Eucalipto_B', fr(20, 9.5, 3., 'huevo', 'cor_eucalipto', ['eucalipto'], 1.4, 322, .23, 42, 320, huecos=.42, colgante=.6, pie_=1.4), 'Eucalipto', [AT], 20)
pon('Encina_A', fr(7.6, 1.9, 4.4, 'ancha', 'cor_roble', ['encina'], 1.15, 602, .34, 51, 480, huecos=.16, tronco_dobla=.3), 'Encina', [ME, MD], 7.6); pon('Encina_B', fr(5.4, 1.3, 3.2, 'ancha', 'cor_roble', ['encina'], .95, 461, .24, 52, 380, huecos=.2, tronco_dobla=.35), 'Encina', [ME, MD], 5.4)
pon('Olivo_A', fr(4.6, 1.1, 2.7, 'redonda', 'cor_olivo', ['olivo'], .85, 461, .34, 61, 360, huecos=.32, tronco_dobla=.5, pie_=2.2), 'Olivo', [ME, MD], 4.6); pon('Olivo_B', fr(3.9, .9, 2.3, 'redonda', 'cor_olivo', ['olivo'], .78, 392, .27, 62, 320, huecos=.36, tronco_dobla=.6, pie_=2.3), 'Olivo', [ME, MD], 3.9)
pon('Chopo_A', fr(22, 2.2, 1.9, 'columna', 'cor_roble', ['chopo'], 1.2, 588, .30, 71, 460, huecos=.12), 'Chopo lombardo', [ME, AT], 22, 'En hileras, junto a ríos y acequias.'); pon('Chopo_B', fr(17, 3.4, 3.8, 'huevo', 'cor_abedul', ['chopo'], 1.35, 532, .27, 72, 420, color=(.92, .95, .9)), 'Álamo', [ME], 17)
pon('Almendro', fr(4.2, 1.1, 2.3, 'redonda', 'cor_olivo', ['almendro'], .85, 364, .16, 81, 340, huecos=.3, var=.05), 'Almendro en flor', [ME, MD], 4.2); pon('Acebo', fr(6.5, .8, 2.0, 'llama', 'cor_haya', ['acebo'], .95, 461, .14, 85, 320), 'Acebo', [AT, AL], 6.5)
pon('Arbol_Seco_A', fr(9, 2.4, 3.2, 'abierta', 'cor_seca', ['seca'], 1.3, 125, .20, 91, 300, huecos=.35, var=.04), 'Árbol sin hojas', [AT, AL, ME, BO, DE], 9, 'Para invierno o para un árbol muerto.'); pon('Arbol_Seco_Nevado', fr(11, 2.8, 3.8, 'redonda', 'cor_seca', ['seca_nieve'], 1.5, 237, .24, 92, 380, huecos=.3, var=.03), 'Árbol sin hojas, nevado', [AL, BO], 11)
pon('Taray', fr(4.6, .5, 2.4, 'redonda', 'cor_olivo', ['taray'], .95, 461, .13, 95, 320, huecos=.35, colgante=.2), 'Taray', [DE, ME, MD], 4.6, 'En las ramblas.')
# ---- pinos ----
P = dict(huecos=.34, var=.10)
pon('Pino_Pinonero', fr(12, 7.4, 5.4, 'parasol', 'cor_pino', ['pino'], 1.35, 588, .34, 101, 480, tronco_dobla=.16, huecos=.12, pie_=1.5), 'Pino piñonero', [ME, MD], 12); pon('Pino_Carrasco_A', fr(10.5, 3.4, 3.9, 'redonda', 'cor_pino', ['pino'], 1.2, 461, .24, 103, 380, tronco_dobla=.5, color=(1, 1, .9), **P), 'Pino carrasco', [MD, ME, DE], 10.5); pon('Pino_Carrasco_B', fr(7.5, 2., 3.1, 'huevo', 'cor_pino', ['pino'], 1.1, 364, .18, 104, 320, tronco_dobla=.7, inclina=.9, color=(1, 1, .9), **P), 'Pino carrasco', [MD, ME, DE], 7.5)
pon('Pino_Gallego_A', fr(20, 10, 3.9, 'huevo', 'cor_pino', ['pino'], 1.45, 461, .31, 105, 400, pie_=1.4, **P), 'Pino gallego', [AT], 20); pon('Pino_Gallego_B', fr(15, 6.4, 3.3, 'huevo', 'cor_pino', ['pino'], 1.3, 392, .23, 106, 340, pie_=1.4, **P), 'Pino gallego', [AT], 15)
for s, c, cl, t in (('', 'pino_corto', [AL, BO, ME], ''), ('_Nevado', 'pino_corto_nieve', [AL, BO], ', nevado')): pon('Pino_Silvestre_A'+s, fr(19, 9.4, 3.5, 'redonda', 'cor_pino', [c], 1.35, 461, .28, 107, 400, pie_=1.4, var=.10 if not s else .03, huecos=.34), 'Pino silvestre'+t, cl, 19); pon('Pino_Silvestre_B'+s, fr(14, 4.4, 3.0, 'huevo', 'cor_pino', [c], 1.2, 420, .21, 108, 360, pie_=1.4, var=.10 if not s else .03, huecos=.36), 'Pino silvestre'+t, cl, 14)
# ---- abetos, alerces y cipres ----
for s, c, cl, t in (('', 'picea', [AL, BO], ''), ('_Nevada', 'picea_nieve', [AL, BO], ', nevado')):
    pon('Picea_A'+s, co(22, .9, 4.3, 'cor_pino', c, .28, 201, 50, 10, potencia=.95), 'Abeto rojo'+t, cl, 22); pon('Picea_B'+s, co(16, .5, 3.6, 'cor_pino', c, .21, 202, 40, 10, potencia=.95), 'Abeto rojo'+t, cl, 16); pon('Picea_Joven'+s, co(5.5, .15, 1.75, 'cor_pino', c, .075, 203, 20, 8, ancho_min=.3), 'Abeto rojo joven'+t, cl, 5.5)
for s, c, t in (('', 'abeto', ''), ('_Nevado', 'abeto_nieve', ', nevado')): pon('Abeto_Siberiano'+s, co(20, .4, 2.5, 'cor_haya', c, .22, 205, 48, 8, potencia=.8, caida=.38), 'Abeto siberiano'+t, [BO], 20, 'Estrecho, para que la nieve resbale.')
for s, c, cl, t in (('', 'alerce', [AL, BO], ''), ('_Otono', 'alerce_otono', [AL, BO], ' en otoño'), ('_Nevado', 'alerce_nieve', [AL, BO], ', nevado')): pon('Alerce'+s, co(18, 2.4, 3.7, 'cor_pino', c, .25, 207, 34, 8, caida=.02, alza=.5, w=.55, claros=.12), 'Alerce'+t, cl, 18, 'Es la conífera que pierde la hoja en invierno.')
def cipres(g):
    M = g.pieza('Tronco'); H, R = 13, 1.2
    if g.lv < 3: M.cil((0, 0, -.3), (0, 0, H*.8), .16, 'cor_roble', None, .03, 9, tapas=False)
    B = g.hojas('Hojas'); r = np.random.default_rng(3)
    for i in range((320, 120, 36, 0)[g.lv]): t = r.uniform(.015, .985); a = r.uniform(0, 6.28); q = R*(min(1, 6*t+.35)*(1-t**2.4)**.7); e = (1, 1.4, 2.3)[g.lv]; s = r.uniform(.8, 1.05); B.tarjeta((q*.45*cos(a), q*.45*sin(a), H*t-.35), (cos(a)*.28, sin(a)*.28, 1), (-sin(a), cos(a), 0), 1.0*e*(1-.45*t), 1.3*e*(1-.35*t), 'cipres', (0, 0, H*t-1.), (s, s, s), 0, .85)
pon('Cipres', cipres, 'Ciprés', [MD, ME], 13)
def palmera(H, sem, n=34):
    def f(g):
        """palmera datilera"""
        M = g.pieza('Tronco'); lv = g.lv; r = np.random.default_rng(sem); a = r.uniform(0, 6.28); q = lambda t: V((cos(a)*.55*t*t, sin(a)*.55*t*t, H*t))
        if lv < 3:
            k = (12, 6, 3)[lv]; m = (14, 9, 5)[lv]; M.piel([[q(i/k)+V((cos(2*pi*j/m), sin(2*pi*j/m), 0))*(.21+.10*(1-i/k)**4+(.05 if i == k else 0)) for j in range(m)] for i in range(k+1)], 'cor_palmera'); c = q(1); M.torno(c-Z*.35, (0, 0, 1), [(.24, 0), (.36, .25), (.30, .6), (.08, .85)], 'cor_palmera', None, 12)
        if lv == 3: return
        B = g.hojas('Hojas'); c = q(1)+Z*.25; m = (n, int(n*.75), int(n*.5))[lv]
        for i in range(m):
            t = i/(m-1); an = i*2.39996; el = 1.25-1.95*t+r.normal(0, .07); L = r.uniform(2.9, 3.5)*(1-.25*(t < .15)); s = (6, 4, 2)[lv]; w = .95*(1, 1, 1.25)[lv]; hz = V((cos(an), sin(an), 0)); lat = V((-sin(an), cos(an), 0)); p = [c+hz*.1]; e = el
            for j in range(s): e -= (1.35/s)*(.35+j/s); p.append(p[-1]+(hz*cos(e)+Z*sin(e))*L/s)
            b = r.uniform(.8, 1.05) if t < .85 else .8; col = (b, b, b) if t < .86 else (b, .80*b, .52*b)
            for j in range(s):
                y0, y1 = j/s, (j+1)/s; up = Z*.16*w
                for sd in ((-1, 1) if lv < 2 else (0,)):
                    if sd: k = [p[j]+lat*sd*w/2+up, p[j], p[j+1], p[j+1]+lat*sd*w/2+up]; ab = [((sd+1)/2, y0), (.5, y0), (.5, y1), ((sd+1)/2, y1)]
                    else: k = [p[j]-lat*w/2, p[j]+lat*w/2, p[j+1]+lat*w/2, p[j+1]-lat*w/2]; ab = [(0, y0), (1, y0), (1, y1), (0, y1)]
                    B.cara(k, 'palmera', [((v-c).normalized()*.5+Z*.7) for v in k], col, ab)
        if lv < 2:                                                # datiles
            for i in range(5): an = i*1.3; e = c+V((cos(an)*.55, sin(an)*.55, -.75)); M.tubo([c, c+V((cos(an)*.5, sin(an)*.5, .05)), e], .02, 'cor_palmera', 'ocre', 5); M.torno(e, (0, 0, -1), [(.05, -.1), (.14, .1), (.10, .4), (.02, .5)], 'cor_palmera', 'naranja', 8)
    return f
pon('Palmera_A', palmera(8.5, 1), 'Palmera datilera', [DE, MD], 10); pon('Palmera_B', palmera(5.2, 2, 30), 'Palmera datilera', [DE, MD], 7)
def tronco_caido(nieve):
    def f(g):
        M = g.pieza('Tronco'); r = np.random.default_rng(4); L, R = 6.5, .27; k = (12, 6, 3)[g.lv]; n = (12, 8, 5)[g.lv]; q = [[(x*cos(.0)+.0, y, z) for x, y, z in [(-L/2+L*i/k, R*(1-.45*i/k)*cos(2*pi*j/n)+.12*sin(4*i/k), .02+R*(1-.45*i/k)*(1+sin(2*pi*j/n))) for j in range(n)]] for i in range(k+1)]; M.piel(q, 'cor_seca')
        [M.piel([[V((x, 0, .27))+d*l*t+V((.06*(1-t)*cos(a), .06*(1-t)*sin(a), 0)) for a in (0, 2.1, 4.2)] for t in (0, .5, 1)], 'cor_seca') for x, d, l in ((-.6, V((.4, .7, .6)), 1.), (.9, V((.5, -.6, .7)), 1.3), (1.9, V((.6, .3, .9)), .9), (2.4, V((.5, -.5, .2)), .7))]
        if nieve: M.piel([[(-L/2+L*i/k, y*R*(1-.45*i/k)+.12*sin(4*i/k), .02+R*(1-.45*i/k)*(1+math.sqrt(1-min(1, y*y)))+h) for y, h in ((-.85, 0), (-.5, .07), (0, .11), (.5, .07), (.85, 0), (0, .01))] for i in range(k+1)], 'n_nieve')
        else: M.piel([[(-L/2+L*.75*i/k, y*R*(1-.3*i/k)+.12*sin(3*i/k), .02+R*(1-.36*i/k)*(1+math.sqrt(1-y*y))+h) for y, h in ((-.6, 0), (-.3, .025), (0, .03), (.4, .02), (.6, 0), (0, .0))] for i in range(k+1)], 's_musgo')
    return f
def tocon(g): M = g.pieza('Tronco'); pie(M, .34, 'cor_roble', 3, .62, 1.9, 22); n = max(5, round(22*(1, .6, .4)[g.lv])); M.n += 1; M._cara([(.34*cos(2*pi*i/n), .34*sin(2*pi*i/n), .62) for i in range(n)], [uv_rot('tronco', .5+.45*cos(2*pi*i/n), .5+.45*sin(2*pi*i/n)) for i in range(n)], 'rot', None)
for n, f, t, c in (('Tronco_Caido', tronco_caido(False), 'Tronco caído con musgo', [AT, AL, BO]), ('Tronco_Caido_Nevado', tronco_caido(True), 'Tronco caído, nevado', [AL, BO]), ('Tocon', tocon, 'Tocón', [AT, AL, ME, BO])): MODELOS[n] = (f, {'nombre': t, 'tipo': 'madera', 'climas': c, 'niveles': 3, 'notas': ''})
# ---- otono, primavera, Mediterraneo y norte de Europa ----
NO = 'nordico'
pon('Roble_Otono', fr(14, 3.1, 6.0, 'redonda', 'cor_roble', ['haya_otono'], 1.55, 560, .40, 3, 540, color=(.92, .82, .62), var=.16), 'Roble en otoño', [AT, NO], 14); pon('Castano_Otono', fr(15, 2.9, 6.3, 'redonda', 'cor_roble', ['abedul_otono', 'haya_otono'], 1.7, 540, .52, 23, 500, color=(1, .86, .62), pie_=2.1), 'Castaño en otoño', [AT], 15); pon('Chopo_Otono', fr(20, 2.2, 1.9, 'columna', 'cor_roble', ['abedul_otono'], 1.2, 560, .28, 73, 440, huecos=.12), 'Chopo en otoño', [ME, AT], 20, 'En hileras, junto a ríos y acequias.')
pon('Arce_Otono', fr(12, 2.4, 4.6, 'redonda', 'cor_haya', ['haya_otono'], 1.4, 560, .28, 25, 460, color=(1, .52, .42), var=.14), 'Arce en otoño', [AT, AL], 12, 'El más rojo de todos.'); pon('Haya_Dorada', fr(18, 5., 4.8, 'huevo', 'cor_haya', ['abedul_otono', 'haya_otono', 'haya_otono'], 1.5, 560, .33, 14, 480, huecos=.18, color=(1, .92, .75)), 'Haya dorada', [AT, AL], 18)
pon('Cerezo_Flor', fr(6.5, 1.6, 3.4, 'redonda', 'cor_haya', ['almendro'], .95, 480, .18, 82, 380, huecos=.2, color=(1, .97, .97), var=.05), 'Cerezo en flor', [AT, AL, ME], 6.5, 'Va bien en filas: un campo de cerezos.'); pon('Ciruelo_Flor', fr(5, 1.4, 2.4, 'redonda', 'cor_olivo', ['almendro'], .85, 400, .14, 83, 330, huecos=.2, color=(1, .74, .82), var=.06), 'Ciruelo en flor', [AT, ME, MD], 5, 'También de adorno en calles y parques.'); pon('Manzano', fr(4.8, 1.3, 2.7, 'ancha', 'cor_olivo', ['acebo'], .85, 420, .17, 84, 340, huecos=.2, color=(1, 1, .86), tronco_dobla=.3), 'Manzano', [AT, AL], 4.8, 'Con fruta. Va en filas: una pomarada.')
pon('Jacaranda', fr(8.5, 2.4, 4.4, 'ancha', 'cor_haya', ['almendro'], 1.1, 500, .24, 86, 420, huecos=.22, color=(.72, .60, 1), var=.07), 'Jacarandá en flor', [MD], 8.5, 'Para paseos y plazas del sur.'); pon('Platano_Sombra', fr(13, 3.6, 5.2, 'redonda', 'cor_eucalipto', ['castano', 'haya'], 1.55, 580, .36, 87, 500, huecos=.16), 'Plátano de sombra', [MD, ME, AT, AL], 13, 'El árbol de paseo de media Europa.'); pon('Naranjo', fr(3.8, 1.2, 1.9, 'redonda', 'cor_olivo', ['acebo'], .75, 420, .12, 88, 320, huecos=.10, color=(1, .92, .62)), 'Naranjo', [MD], 3.8, 'En hileras o en la plaza.')
pon('Serbal', fr(8, 1.8, 2.7, 'huevo', 'cor_haya', ['acebo', 'abedul'], 1.0, 420, .15, 89, 340, huecos=.25, color=(1, 1, .8)), 'Serbal', [NO, AT, AL], 8, 'Con sus racimos rojos.'); pon('Abedul_Nordico', fr(7, 1.4, 2.3, 'abierta', 'cor_abedul', ['abedul'], .95, 330, .13, 35, 320, huecos=.35, colgante=.3, tronco_dobla=.6, inclina=.6), 'Abedul bajo y torcido', [NO, BO], 7, 'Como crecen donde hace mucho viento.')
[MODELOS[n][1]['climas'].append(NO) for n in ('Abedul_A', 'Abedul_B', 'Pino_Silvestre_A', 'Pino_Silvestre_B', 'Picea_A', 'Picea_B', 'Picea_Joven')]
if __name__ == '__main__': lanzar('arboles', MODELOS)
