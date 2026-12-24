"""Personas: viajeros, personal del ferrocarril, obreros y vecinos, de pie (andan) o sentados. Uso: python modelo.py [nombre | Prefijo*]..."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from vid import *
MODELOS = {}; P1, P2, P3, P4 = '#e8b898', '#d9a07c', '#a8714d', '#6b442e'      # tonos de piel
AND = [(0, 1), (.27, 0), (.54, -1), (.81, 0), (1.08, 1)]          # un ciclo de paso: 1,08 s
def bajo_ropa(falda, abrigo):
    """hasta donde llega la falda o el abrigo, y los grados que se abren las piernas al andar para que no se salgan"""
    z = (falda[2] if len(falda) > 2 else .50) if falda else abrigo[2] if abrigo else 9; return z, 24 if z > .65 else 16 if z > .3 else 12
def persona(H=1.75, sexo='h', piel=P1, cara=None, pelo=('corto', '#3b2a1e'), torso=('tela', '#5b6f86'), piernas=('vaquero', '#3e5470'), zapato='#2a2624', abrigo=None, falda=None, manga=True, ancho=1., tripa=0., corto=False, gorro=None, chaleco=None, sentado=False, extra=None, cuello=None, brazos=None):
    """medidas de un cuerpo de 1,75 m, escaladas a la altura H. brazos: angulo de cada brazo hacia delante (derecho, izquierdo) y del codo"""
    nino = H < 1.45; cara = cara or ('nino' if nino else 'mujer' if sexo == 'm' else 'hombre')
    def f(g):
        lv = g.lv; e = H/1.75; w = ancho*(1.0 if sexo == 'h' else .90)*(1.06 if nino else 1); T = Matrix.Scale(e, 4); bajo = -.40 if sentado else 0; hz = .92
        def pz(n, o=(0, 0, 0), padre=None): M = g.pieza(n, V(o)*e+V((0, 0, bajo*e if n != 'x' else 0)), padre); M.T = Matrix.Translation((0, 0, bajo*e)) @ T; return M
        M = pz('Cuerpo'); tt, tc = torso; sh = .188*w; ca = .165 if sexo == 'h' else .178
        # torso
        s = [(.83, .135, .095, .0), (.90, ca, .112, .005), (.98, ca*.97, .108+tripa*.5, -tripa*.3), (1.07, (.150 if sexo == 'h' else .130), .100+tripa, -tripa*.6), (1.18, .158*(1 if sexo == 'h' else .92), .106+tripa*.6+(.018 if sexo == 'm' and not nino else 0), -tripa*.3-(.014 if sexo == 'm' and not nino else 0)), (1.30, .176, .112+(.010 if sexo == 'm' and not nino else 0), .0), (1.385, .184, .094, .008), (1.432, .142, .076, .012), (1.465, .066, .06, .012)]
        corte = .97; q = lambda a, b: [x for x in s if a-1e-6 <= x[0] <= b+1e-6]
        carne(M, [(0, y, z) for z, x, r, y in q(.8, .98)], [(x*w, r) for z, x, r, y in q(.8, .98)], *(piernas if not falda else falda[:2]), n=12); carne(M, [(0, y, z) for z, x, r, y in q(.98, 1.5)], [(x*w*1.02, r*1.03) for z, x, r, y in q(.98, 1.5)], tt, tc, n=12)
        if lv == 0 and not falda and not abrigo: carne(M, [(0, .002, .965), (0, .002, 1.0)], [(ca*w*1.02, .117+tripa*.5)]*2, 'piel', '#2e2620', n=12)
        carne(M, [(0, .014, 1.44), (0, .006, 1.48), (0, -.002, 1.54)], [.060, .052, .052], 'piel', piel, n=9)
        if cuello and lv < 2: carne(M, [(0, .010, 1.43), (0, .006, 1.480)], [.090, .063], tt, cuello, n=10)
        if abrigo: carne(M, [(0, .0, z) for z in (abrigo[2], .80, .95, 1.07, 1.18, 1.29, 1.39, 1.445)], [(a*w, b) for a, b in ((.215 if abrigo[2] > .7 else .235, .150 if abrigo[2] > .7 else .235), (.196, .150), (.186, .132+tripa*.6), (.172, .124+tripa), (.182, .152+tripa*.7), (.194, .144+tripa*.3), (.194, .114), (.105, .080))], abrigo[0], abrigo[1], n=12)
        if lv == 0:                                              # botones, solapas y bolsillos
            fy = lambda z, k=0.: -float(np.interp(z, [x[0] for x in s], [x[2]*1.03-x[3] for x in s]))-k-tripa*0
            if abrigo:
                fa = lambda z: -float(np.interp(z, (abrigo[2], .80, .95, 1.07, 1.18, 1.29, 1.39, 1.445), (.150 if abrigo[2] > .7 else .235, .150, .132+tripa*.6, .124+tripa, .152+tripa*.7, .144+tripa*.3, .114, .080)))
                [M.torno((.022, fa(z)-.001, z), (0, -1, 0), [(.0095, 0), (.0095, .005), (.006, .007)], 'piel', '#1a1816', 8) for z in (.96, 1.05, 1.14, 1.23)]; [M.piel([[(sg_*.012, fa(1.24)-.004, 1.24), (sg_*.055, fa(1.33)-.004, 1.34), (sg_*.060, fa(1.40)-.004, 1.41), (sg_*.028, fa(1.42)-.006, 1.42)], [(sg_*.012, fa(1.24)+.004, 1.24), (sg_*.055, fa(1.33)+.004, 1.34), (sg_*.060, fa(1.40)+.004, 1.41), (sg_*.028, fa(1.42)+.002, 1.42)]], abrigo[0], tuple(v*.82 for v in lin(abrigo[1]))) for sg_ in (-1, 1)]; [M.caja((sg_*.062-.045, fa(.99)+.006, .985), (sg_*.062+.045, fa(.99)-.004+.020*abs(1), 1.005), abrigo[0], tuple(v*.8 for v in lin(abrigo[1]))) for sg_ in (-1, 1)]
            elif sexo == 'h' and not chaleco and not falda: [M.torno((0, fy(z)-.001, z), (0, -1, 0), [(.006, 0), (.006, .004)], 'piel', '#e9e6de', 7) for z in (1.06, 1.14, 1.22, 1.30, 1.37)]
            if not falda and not abrigo: M.caja((-.018, fy(.985)-.010, .966), (.018, fy(.985)+.010, 1.0), 'metal', 'aluminio')
        if chaleco: carne(M, [(0, .0, z) for z in (.93, 1.05, 1.20, 1.31, 1.39, 1.44)], [(a*w, b) for a, b in ((.182, .128+tripa*.5), (.172, .122+tripa), (.176, .126+tripa*.6), (.188, .126), (.186, .108), (.118, .083))], 'tela', chaleco, n=12); lv < 2 and [carne(M, [(0, 0, z), (0, 0, z+.045)], [(a*w, b+tripa*k)]*2, 'piel', '#e9ecec', n=12, tapas=True) for z, a, b, k in ((1.02, .180, .129, 1.), (1.16, .180, .131, .7))]
        if falda: z1 = falda[2] if len(falda) > 2 else .50; largo = z1 < .3; carne(M, [(0, .02*largo, z) for z in (z1, .70, .92, 1.0)], [((.300 if largo else .240)*w, .285 if largo else .225), (.212*w, .165), (.178*w, .120), (.150*w, .106)], *falda[:2], n=12)
        # cabeza: anillos; las caras de delante llevan la cara pintada
        hd = 1.17 if nino else 1.07; h0 = 1.500; an = []; k = M.lados(14) if lv < 2 else 6; hs = [(0, .020, .030, -.022), (.018, .046, .056, -.016), (.055, .062, .076, -.008), (.10, .071, .088, .0), (.15, .075, .095, .004), (.195, .070, .090, .006), (.225, .050, .066, .008), (.240, .018, .024, .008)]; hs = hs if lv == 0 else hs[::2]+hs[-1:] if lv == 1 else [hs[0], hs[3], hs[5], hs[7]]
        for z, a, b, y in hs: an.append([V((a*hd*sin(2*pi*(i+.5)/k), y-b*hd*cos(2*pi*(i+.5)/k)-.012, h0+z*hd)) for i in range(k)])
        if lv == 0:                                              # de cerca, la cara tiene relieve
            Zs = np.linspace(0, .240, 30); T_ = np.array(hs); f_ = [PchipInterpolator(T_[:, 0], T_[:, q]) for q in (1, 2, 3)]; k = 34; ga = lambda x, z, x0, z0, sx, sz: math.exp(-((x-x0)/sx)**2-((z-z0)/sz)**2); fem = .7 if sexo == 'm' or nino else 1.; an = []
            for z in Zs:
                fila = []
                for i in range(k):
                    w_ = 2*pi*(i+.5)/k; s_ = sin(w_); w_ = w_+.30*sin(w_)*-1 if cos(w_) > 0 else w_; x, y = float(f_[0](z))*sin(w_), float(f_[2](z))-float(f_[1](z))*cos(w_); fr = max(0, cos(w_))**.6 if cos(w_) > 0 else 0; ax = abs(x)
                    y -= fr*(.021*ga(x, z, 0, .083, .0095, .013)+.012*ga(x, z, 0, .105, .007, .022)+.0045*ga(x, z, 0, .054, .022, .010)+.006*fem*ga(x, z, 0, .017, .020, .013)+.0035*fem*ga(ax, z, .030, .143, .022, .007)+.003*ga(ax, z, .043, .085, .016, .018)-.0075*ga(ax, z, .031, .122, .013, .0085)-.0035*ga(x, z, 0, .064, .010, .005)); fila.append(V((x*hd, y*hd-.012, h0+z*hd)))
                an.append(fila)
        M.n += 1
        for A_, B_ in zip(an, an[1:]):
            for i in range(k):
                j = (i+1) % k; p = [A_[i], A_[j], B_[j], B_[i]]; cy = 2*pi*(i+1)/k; frente = cos(cy) > .30 and lv < 2
                u = [telas.uv(cara, min(1, max(0, .5+v.x/(.172*hd))), min(1, max(0, (v.z-h0)/(.245*hd)))) for v in p] if frente else [uv('piel', v.x+v.y, min(.6, .2+v.z-h0)) for v in p]; M._cara(p, u, 'piel', piel)
        M.poli(an[-1], 'piel', piel); M.poli(an[0][::-1], 'piel', piel)
        if lv == 0:
            for sx in (-1, 1): carne(M, [(sx*.0735*hd, .000, h0+.090*hd), (sx*.079*hd, .004, h0+.100*hd), (sx*.083*hd, .008, h0+.118*hd), (sx*.082*hd, .010, h0+.134*hd), (sx*.076*hd, .006, h0+.142*hd)], [(.004, .006), (.005, .010), (.006, .016), (.005, .013), (.003, .006)], 'piel', piel, 7)
        k = M.lados(14) if lv < 2 else 6; k = k if lv else 26
        # pelo
        tp, cp = pelo; q = lambda z, a, b, y, r0=1.09: [V((a*hd*r0*sin(2*pi*(i+.5)/k), y-b*hd*r0*cos(2*pi*(i+.5)/k)-.008, h0+z*hd)) for i in range(k)]
        if lv == 0 and tp:                                       # una sola pieza que sigue el craneo, con su linea de nacimiento y mechones
            baja = {'corto': .025, 'calvo': .03, 'melena': -.115, 'mono': .05, 'coleta': .05, 'largo': -.215}[tp]; lar = tp in ('melena', 'largo'); k = 44; r_ = np.random.default_rng(int(H*100)); me = r_.normal(0, .011, k); m2 = r_.normal(0, .008, k); fr_ = .186 if tp != 'calvo' else .30
            borde = PchipInterpolator(np.radians((0, 28, 50, 72, 90, 108, 130, 180)), (fr_, fr_-.004, .160, .128 if not lar else .085, .108 if not lar else baja*.55, .075 if not lar else baja*.9, .045 if not lar else baja, baja)); T_ = np.array(hs); fa_ = PchipInterpolator(T_[:, 0], T_[:, 1]); fb_ = PchipInterpolator(T_[:, 0], T_[:, 2]); gu = .0085 if tp in ('corto', 'calvo') else .014; an = []
            tope = .240 if tp != 'calvo' else .150
            for q_ in (-.02, 0, .10, .22, .36, .5, .64, .77, .88, .96, 1.0):
                fila = []
                for i in range(k):
                    w_ = 2*pi*(i+.5)/k; ab_ = min(w_, 2*pi-w_); e_ = float(borde(ab_))+me[i]*.8*(1 if lar or ab_ > 1 else .5); e_ = min(e_, tope-.004) if tp == 'calvo' else e_; qq = max(0, q_); z = e_+(tope-e_)*qq; zc = min(.2399, max(z, .058 if lar else .0)); a, b = float(fa_(zc)), float(fb_(zc)); g__ = (gu*(1-.35*qq)+(m2[i]*.35+me[i]*.25)*(1-qq*.8)+(.012*(1-z/.06) if lar and z < .06 else 0)) if q_ >= 0 else -.004; z -= .012*(q_ < 0)
                    if q_ == 1.0: a, b, g__ = a*.25, b*.25, 0; z += .012
                    fila.append(V(((a+g__)*hd*sin(w_), (.006-(b+g__)*cos(w_))*hd-.012, h0+z*hd+(.006*hd if .3 < qq < 1 else 0))))
                an.append(fila)
            M.piel(an, 'pelo', cp, tapas=tp != 'calvo')
            if tp == 'mono': bola(M, (0, .112*hd, h0+.165*hd), (.038, .034, .038), 'pelo', cp, 9, 6)
            if tp == 'coleta': carne(M, [(0, .098, h0+.165), (0, .135, h0+.14), (0, .150, h0+.06), (0, .138, h0-.05)], [.016, .024, .021, .005], 'pelo', cp, n=7, pliegue=.08)
        elif tp != 'calvo': M.piel([[v+Z*(.030*hd*max(0, -(v.y-.0)/.1)) for v in q(.160, .075, .094, .006, 1.02)], [v+Z*(.022*hd*max(0, -(v.y-.0)/.1)) for v in q(.182, .075, .096, .008)], q(.222, .062, .080, .012, 1.14), q(.248, .030, .040, .012, 1.2)], 'pelo', cp)
        if tp and lv == 1:                                        # nuca y lados: media luna cerrada
            z1 = {'corto': .06, 'calvo': .07, 'melena': -.10, 'mono': .05, 'coleta': .05, 'largo': -.20}[tp]; m = M.lados(9); L = [2*pi*(.25+.5*i/(m-1)) for i in range(m)] if tp not in ('melena', 'largo') else [2*pi*(.18+.64*i/(m-1)) for i in range(m)]; r = []
            for z in ((z1, .02, .10, .19) if z1 < 0 else (z1, .12, .19)): a, b = np.interp(z, [0, .055, .15, .195, .225], [.062, .064, .075, .070, .05]), np.interp(z, [0, .055, .15, .195, .225], [.074, .080, .095, .090, .066]); o = 1.10+(.10 if tp in ('melena', 'largo') else 0)*(z < .1); fu = [V((a*hd*o*sin(t), .006-b*hd*o*cos(t)-.004, h0+z*hd)) for t in L]; de = [V((a*hd*.93*sin(t), .004-b*hd*.93*cos(t)-.004, h0+z*hd)) for t in L]; r.append(fu+de[::-1])
            M.piel(r, 'pelo', cp)
            if tp == 'mono': bola(M, (0, .108*hd, h0+.17*hd), (.036, .034, .036), 'pelo', cp, 8, 4)
            if tp == 'coleta': carne(M, [(0, .095, h0+.17), (0, .135, h0+.13), (0, .145, h0+.02), (0, .13, h0-.06)], [.016, .026, .022, .006], 'pelo', cp, n=7)
        if gorro: gorro(M, h0, hd, k)
        # piernas
        rod = 1.0 if not corto else 0; pt, pc = piernas[:2]
        for sg, n in ((1, 'D'), (-1, 'I')):
            x = sg*.088*w; Mu = pz('Muslo_'+n, (x, 0, hz), 'Cuerpo'); Pi = pz('Pierna_'+n, (x, 0, .50), 'Muslo_'+n); desn = falda or corto; g0 = .0 if desn else .010; hem, abre = bajo_ropa(falda, abrigo); ropa = falda[:2] if falda else abrigo[:2] if hem < .65 else None; mt = ropa or (pt, pc)
            if sentado: Mu.T = Mu.T @ Matrix.Translation((x, 0, hz-.02)) @ Matrix.Rotation(math.radians(-86), 4, 'X') @ Matrix.Translation((-x, 0, -hz+.02))
            carne(Mu, [(x*.97, .0, .93), (x, .0, .86), (x*1.02, -.004, .72), (x, -.004, .56), (x, -.002, .48)], [(.088*w, .098), (.090*w, .098), (.078+g0, .082+g0), (.058+g0, .062+g0), (.052+g0, .056+g0)], *mt, n=10)
            if corto and lv < 2: carne(Mu, [(x, -.002, .55), (x, -.002, .46)], [.056, .052], 'piel', piel, n=9)
            if sentado: Pi.T = Pi.T @ Matrix.Translation((0, -.42, hz-.50-.02+.0))
            z0 = .10; mt = ropa if hem < .3 else ('piel', piel) if desn else (pt, pc); carne(Pi, [(x, 0, .52), (x, .004, .40), (x, .008, .24), (x, .008, z0)], [.055+g0, (.052+g0, .058+g0), (.042+g0*1.6, .046+g0*1.6), (.034+g0*2.6, .040+g0*2.6)], *mt, n=9)
            carne(Pi, [(x+sg*.006, .062, .045), (x+sg*.006, .03, .055), (x+sg*.008, -.05, .045), (x+sg*.012, -.13, .034), (x+sg*.012, -.175, .028)], [(.032, .048, .045), (.038, .058, .055), (.044, .040, .045), (.043, .026, .034), (.022, .012, .028)], 'piel', zapato, n=9)
            lv == 0 and M.lv == 0 and Pi.piel([[(x+sg*.008+px*(.036 if py > -.1 else .040), py, z) for px, py in ((-1, .062), (-.75, .085), (.75, .085), (1, .062), (1, -.06), (1.05, -.13), (.55, -.182), (-.55, -.182), (-1.05, -.13), (-1, -.06))] for z in (.0, .016)], 'piel', '#1d1a18')
            if not sentado: g.gira('Muslo_'+n, 'Andar', 'x', [(t, -v*sg*abre) for t, v in AND]); g.gira('Pierna_'+n, 'Andar', 'x', [(t, 2+a*abre/24) for t, a in zip((0, .27, .54, .81, 1.08), ((4, 6, 22, 48, 4) if sg > 0 else (22, 48, 4, 6, 22)))])
        # brazos
        ab = brazos or ((4, 4, 12, 12) if not sentado else (24, 24, 62, 62))
        for i, (sg, n) in enumerate(((1, 'D'), (-1, 'I'))):
            x = sg*sh; Br = pz('Brazo_'+n, (x, .008, 1.395), 'Cuerpo'); An = pz('Antebrazo_'+n, (x+sg*.028, .008, 1.12), 'Brazo_'+n); c = (abrigo[:2] if abrigo else torso); R1 = Matrix.Translation((x, .008, 1.395)) @ Matrix.Rotation(math.radians(-ab[i]), 4, 'X') @ Matrix.Translation((-x, -.008, -1.395)); R2 = Matrix.Translation((x, .008, 1.12)) @ Matrix.Rotation(math.radians(-ab[2+i]), 4, 'X') @ Matrix.Translation((-x, -.008, -1.12)); gr = .008 if abrigo else 0
            Br.T = Br.T @ R1; An.T = An.T @ R1 @ R2; carne(Br, [(x-sg*.066, .008, 1.402), (x-sg*.026, .008, 1.392), (x+sg*.004, .008, 1.34), (x+sg*.022, .008, 1.22), (x+sg*.028, .008, 1.10)], [.020, (.040+gr, .050+gr), (.047+gr, .054+gr), (.043+gr, .046+gr), (.039+gr, .042+gr)], *c, n=9)
            mm = c if manga else ('piel', piel); carne(An, [(x+sg*.028, .008, 1.13), (x+sg*.030, .008, 1.05), (x+sg*.030, .006, .90)], [.041+gr, .040+gr, .030+gr] if manga else [.034, .037, .028], *mm, n=8)
            if lv == 0:
                X0 = x+sg*.030; carne(An, [(X0, .006, .905), (X0, .004, .880), (X0, .000, .845), (X0-sg*.001, -.004, .815)], [(.021, .026), (.018, .030), (.015, .040), (.012, .037)], 'piel', piel, 8)
                for d_, (y_, l_) in enumerate(((-.030, .062), (-.012, .072), (.006, .067), (.022, .050))): carne(An, [(X0-sg*.001, y_, .822), (X0-sg*.004, y_-.003, .822-l_*.5), (X0-sg*.014, y_-.004, .822-l_*.92), (X0-sg*.018, y_-.004, .822-l_)], [.0092, .0088, .0072, .003], 'piel', piel, 5)
                carne(An, [(X0-sg*.004, -.026, .872), (X0-sg*.012, -.048, .845), (X0-sg*.016, -.054, .815), (X0-sg*.016, -.054, .806)], [.011, .0105, .0085, .003], 'piel', piel, 5)
            elif lv < 2: carne(An, [(x+sg*.030, .006, .905), (x+sg*.030, .002, .86), (x+sg*.028, -.006, .80), (x+sg*.024, -.010, .755)], [(.022, .028), (.022, .042), (.018, .040), (.009, .020)], 'piel', piel, n=7)
            if not sentado: k_ = 0 if (extra and brazos) else 1; g.gira('Brazo_'+n, 'Andar', 'x', [(t, v*sg*20*k_) for t, v in AND])
        if not sentado: g.mueve('Cuerpo', 'Andar', [(t, (0, 0, -.022*e*(v % 2))) for t, v in zip((0, .27, .54, .81, 1.08), (1, 0, 1, 0, 1))])
        extra and extra(g, pz, w, lv)
    return f
def pon(n, nombre, notas='', papel='viajero', **k):
    s = k.get('sentado'); H = k.get('H', 1.75); MODELOS[n] = (persona(**k), {'nombre': nombre, 'tipo': 'persona', 'papel': papel, 'niveles': 3, 'postura': 'sentado' if s else 'de pie', **({} if s else {'animaciones': {'Andar': 1.08}, 'paso_m': round(1.42*H/1.75*math.sin(math.radians(bajo_ropa(k.get('falda'), k.get('abrigo'))[1]))/math.sin(math.radians(24)), 2)}), **({'en_suelo': False} if 0 else {}), 'notas': notas})
# ---- tocados ----
def aro(h0, hd, k, r=1.12): return lambda z, f=1., y=0.: [V((.075*hd*r*f*sin(2*pi*(i+.5)/k), .002+y-.095*hd*r*f*cos(2*pi*(i+.5)/k)-.008, h0+z*hd)) for i in range(k)]
def casco(c):
    def f(M, h0, hd, k): a = aro(h0, hd, k, 1.2); M.piel([a(.158, 1.12), a(.166, 1.14), a(.170, 1.0), a(.215, .96), a(.255, .70), a(.275, .25)], 'piel', c); M.piel([[(x, -.118*hd*1.05, h0+.16*hd+z) for x, z in ((-.06, 0), (.06, 0), (.05, .012), (-.05, .012))], [(x, -.165*hd, h0+.150*hd+z) for x, z in ((-.045, 0), (.045, 0), (.035, .008), (-.035, .008))]], 'piel', c)
    return f
def gorra(c, visera='#1b1c20', plato=True):
    def f(M, h0, hd, k): a = aro(h0, hd, k, 1.14); M.piel([a(.165), a(.200, 1.0), a(.215, 1.28 if plato else .98), a(.235, 1.24 if plato else .8), a(.250, .6)], 'tela', c); M.piel([[(x, -.100*hd, h0+.166*hd+z) for x, z in ((-.066, 0), (.066, 0), (.066, .010), (-.066, .010))], [(x, -.165*hd, h0+.148*hd+z) for x, z in ((-.040, 0), (.040, 0), (.040, .006), (-.040, .006))]], 'piel', visera)
    return f
def sombrero(c, ala=1.75):
    def f(M, h0, hd, k): a = aro(h0, hd, k, 1.13); M.piel([a(.168, ala), a(.176, ala), a(.182, 1.02), a(.250, .93), a(.268, .72), a(.262, .3)], 'tela', c); M.lv < 2 and M.piel([a(.186, 1.045), a(.208, 1.035)], 'tela', '#3a2c22')
    return f
def lana(c):
    def f(M, h0, hd, k): a = aro(h0, hd, k, 1.13); M.piel([a(.130, 1.0), a(.165, 1.04), a(.170, 1.0), a(.230, .86), a(.262, .45), a(.270, .12)], 'punto', c); bola(M, (0, .0, h0+.285*hd), .024, 'lana', c, 7, 4)
    return f
# ---- cosas ----
def mochila(c): return lambda g, pz, w, lv: (lambda M: (M.piel([[(x*k, y, z) for x, y in ((-.13, .10), (.13, .10), (.115, .22), (-.115, .22))] for z, k in ((1.0, .9), (1.03, 1), (1.34, 1), (1.40, .75))], 'tela', c), M.piel([[(x*k, y, z) for x, y in ((-.09, .21), (.09, .21), (.08, .265), (-.08, .265))] for z, k in ((1.03, .9), (1.05, 1), (1.18, 1), (1.20, .85))], 'tela', c), lv == 0 and [M.piel([[(s*(.098-.018), y-.004*abs(z-1.43)*20, z), (s*(.098+.018), y-.004*abs(z-1.43)*20, z), (s*(.098+.018), y+.008, z+.008*(z > 1.39)), (s*(.098-.018), y+.008, z+.008*(z > 1.39))] for y, z in ((-.100, 1.03), (-.112, 1.12), (-.120, 1.22), (-.114, 1.31), (-.084, 1.385), (-.03, 1.437), (.05, 1.437), (.115, 1.37))], 'tela', c) for s in (-1, 1)]))(pz('Cuerpo'))
def bolso(c, sg=1): return lambda g, pz, w, lv: (lambda M: (M.piel([[(sg*(.215+x), y, z) for x, y in ((-.035, -.13), (.035, -.13), (.035, .11), (-.035, .11))] for z in (.80, 1.0)], 'piel', c), lv < 2 and M.tubo([(sg*.215, -.10, 1.0), (sg*.17, -.06, 1.44), (sg*.17, .05, 1.44), (sg*.215, .08, 1.0)], .008, 'piel', c, 5)))(pz('Cuerpo'))
def maletin(c): return lambda g, pz, w, lv: (lambda M: (M.piel([[(.218*w+x, y, z) for x, y in ((-.045, -.22), (.045, -.22), (.045, .20), (-.045, .20))] for z in (.44, .74)], 'piel', c), M.tubo([(.218*w, -.07, .74), (.218*w, -.06, .775), (.218*w, .04, .775), (.218*w, .05, .74)], .009, 'piel', '#1c1a18', 5)))(pz('Antebrazo_D'))
def maleta(c):
    def f(g, pz, w, lv):
        """maleta de ruedas, a la izquierda y un poco detras"""
        M = pz('Maleta', (-.34, .22, 0), 'Cuerpo'); b = [(-.45, .12), (-.23, .12), (-.23, .36), (-.45, .36)]; M.piel([[((x+.34)*k-.34, (y-.24)*k+.24, z) for x, y in b] for z, k in ((.06, .94), (.09, 1), (.62, 1), (.65, .94))], 'piel', c); [M.cil((x, y, .035), (x+.03, y, .035), .035, 'piel', '#1c1c1e', n=8) for x in (-.44, -.27) for y in (.15, .33)]; [M.viga((x, .33, .64), (x*.5-.14, .06, .80), .016, .016, 'piel', '#8c9094') for x in (-.40, -.28)]
    return f
def baston(g, pz, w, lv): M = pz('Antebrazo_D'); M.tubo([(.25, -.24, .02), (.24, -.20, .84), (.24, -.16, .89), (.24, -.11, .86)], .011, 'madera', '#6b4a30', 6)
def pala(g, pz, w, lv): M = pz('Antebrazo_D'); M.cil((.24, -.30, .30), (.24, -.12, 1.36), .017, 'madera', '#b08d5c', n=6); M.piel([[(.24+x, -.30+y, z) for x, y in ((-.10, 0), (.10, 0), (.10, .02), (-.10, .02))] for z in (.36,)]+[[(.24+x, -.345+y, z) for x, y in ((-.09, 0), (.09, 0), (.09, .012), (-.09, .012))] for z in (.06,)], 'metal', 'gris')
def banderin(g, pz, w, lv): M = pz('Antebrazo_D'); M.cil((.22, -.30, .92), (.22, -.62, 1.10), .010, 'madera', '#b08d5c', n=5); M.piel([[(.22+x, -.36, z) for x, z in ((-.004, .97), (.004, .97), (.004, 1.27), (-.004, 1.27))], [(.22+x, -.62, z) for x, z in ((-.004, 1.11), (.004, 1.11), (.004, 1.40), (-.004, 1.40))]], 'tela', '#c02a1e')
def movil(g, pz, w, lv): M = pz('Antebrazo_D'); M.caja((.17, -.33, 1.10), (.245, -.32, 1.25), 'piel', '#141518')
def junta(*fs): return lambda *a: [f(*a) for f in fs]
def bombin(c):
    def f(M, h0, hd, k): a = aro(h0, hd, k, 1.13); M.piel([a(.168, 1.36), a(.178, 1.42), a(.184, 1.34), a(.184, 1.02), a(.225, 1.0), a(.262, .82), a(.285, .48), a(.292, .15)], 'tela', c); M.lv < 2 and M.piel([a(.186, 1.045), a(.204, 1.035)], 'tela', '#0e0e10')
    return f
def canotier(c='#d9c48c', cinta='#7a1f1c'):
    def f(M, h0, hd, k): a = aro(h0, hd, k, 1.13); M.piel([a(.172, 1.62), a(.182, 1.62), a(.184, 1.03), a(.252, 1.0), a(.256, .9)], 'tela', c); M.piel([a(.186, 1.055), a(.216, 1.045)], 'tela', cinta)
    return f
def pamela(c, cinta, flores=True):
    def f(M, h0, hd, k):
        a = aro(h0, hd, k, 1.15); M.piel([a(.205, 2.05), a(.216, 2.10), a(.224, 1.9), a(.222, 1.1), a(.270, 1.0), a(.288, .7), a(.292, .2)], 'tela', c); M.piel([a(.226, 1.14), a(.246, 1.09)], 'tela', cinta)
        if flores and M.lv < 2: [bola(M, (.085*cos(q), -.085*sin(q)*.9-.01, h0+.245*hd), .024, 'lana', x, 7, 4) for q, x in ((.3, '#b3394f'), (.8, '#e0c0a0'), (1.3, '#7a2f5a'))]
    return f
def campana(c, cinta):
    def f(M, h0, hd, k): a = aro(h0, hd, k, 1.16); M.piel([a(.138, 1.24), a(.148, 1.22), a(.160, 1.08), a(.190, 1.03), a(.240, .90), a(.272, .55), a(.282, .15)], 'tela', c); M.piel([a(.163, 1.10), a(.186, 1.075)], 'tela', cinta)
    return f
def panuelo(c):
    def f(M, h0, hd, k): a = aro(h0, hd, k, 1.16); M.piel([a(.150, 1.02), a(.200, 1.05), a(.245, .92), a(.272, .52), a(.280, .12)], 'tela', c); M.piel([[V((p.x*q, max(p.y, -.02 if j else -.045)+.012*j, p.z-dz)) for p in a(.17, 1.0)] for j, (q, dz) in enumerate(((1, -.004), (1.02, .05), (.95, .13), (.80, .20)))], 'tela', c); M.lv < 2 and M.piel([[(x, y, h0+z*hd) for x, y in ((-.055, .06), (.055, .06), (.04, .105), (-.04, .105))] for z in (.02, .20)], 'tela', c)
    return f
def cesta(g, pz, w, lv): M = pz('Antebrazo_D'); M.piel([[(.24+rx*cos(q), -.04+ry*sin(q), z) for q in np.linspace(0, 2*pi, (14, 8, 5)[lv], endpoint=False)] for z, rx, ry in ((.56, .09, .13), (.72, .125, .175))], 'lana', '#a07a44'); lv < 2 and (M.tubo([(.24, -.20, .72), (.24, -.12, .86), (.24, .04, .86), (.24, .12, .72)], .010, 'lana', '#8a6436', 6), [bola(M, (.24+x, -.04+y, .735), .038, 'piel', c, 8, 5) for x, y, c in ((-.05, -.06, '#b8321f'), (.04, -.02, '#c9a02c'), (-.03, .05, '#b8321f'), (.05, .08, '#6f8f34'))])
def periodicos(g, pz, w, lv): M = pz('Antebrazo_D'); M.caja((.13, -.36, 1.14), (.30, -.345, 1.38), 'tela', '#e6e2d6'); lv < 2 and [M.caja((.145, -.3625, z), (.285, -.36, z+.008), 'tela', '#4a4a4c') for z in (1.18, 1.21, 1.24, 1.27)]; lv < 2 and M.caja((.145, -.3625, 1.31), (.285, -.36, 1.36), 'tela', '#2a2a2c'); B = pz('Cuerpo'); B.piel([[(x, y, z) for x, y in ((-.27, -.13), (-.19, -.13), (-.19, .15), (-.27, .15))] for z in (.72, .98)], 'tela', '#7a6a4a'); lv < 2 and B.tubo([(-.21, -.11, .98), (-.02, -.150, 1.22), (.12, -.05, 1.44), (.02, .14, 1.3), (-.20, .13, .98)], .010, 'tela', '#5a4c34', 5)
def valija(c): return lambda g, pz, w, lv: (lambda M: (M.piel([[(.225*w+x, y, z) for x, y in ((-.085, -.30), (.085, -.30), (.085, .24), (-.085, .24))] for z in (.30, .70)], 'piel', c), M.tubo([(.225*w, -.09, .70), (.225*w, -.08, .745), (.225*w, .03, .745), (.225*w, .04, .70)], .011, 'piel', '#2a1a12', 6), lv < 2 and [M.piel([[(.225*w+x, y0+y, z) for x, y in ((-.088, -.018), (.088, -.018), (.088, .018), (-.088, .018))] for z in (.298, .703)], 'piel', '#2a1a12') for y0 in (-.18, .12)]))(pz('Antebrazo_D'))
def sombrilla(g, pz, w, lv): M = pz('Antebrazo_D'); M.tubo([(.235, -.22, .04), (.235, -.13, .80), (.235, -.12, .87), (.235, -.09, .88)], .010, 'madera', '#4a3020', 6); M.torno((.235, -.212, .10), (0, .118, 1), [(.012, 0), (.034, .30), (.030, .52), (.012, .55)], 'tela', '#e6dcc8', 9)
# ---- viajeros ----
pon('Viajero_Mochila', 'Viajero con mochila', extra=mochila('#2f5a4a'), torso=('tela', '#b8432f')); pon('Viajera_Maleta', 'Viajera con maleta', H=1.67, sexo='m', piel=P2, pelo=('melena', '#4a2f1e'), abrigo=('tela', '#b59a72', .55), torso=('punto', '#e8e2d4'), piernas=('tela', '#2b2d33'), extra=maleta('#8e2f3a')); pon('Viajero_Traje', 'Viajero con traje y maletín', H=1.80, piel=P1, pelo=('corto', '#2a2320'), torso=('tela', '#2b3444'), piernas=('tela', '#2b3444'), abrigo=('tela', '#2b3444', .78), zapato='#1a1614', extra=maletin('#4a2f1e'), cuello='#eef0f2'); pon('Viajera_Vestido', 'Viajera con vestido', H=1.65, sexo='m', piel=P1, pelo=('coleta', '#8a5a2c'), torso=('tela', '#2f7a86'), falda=('tela', '#2f7a86'), manga=False, zapato='#c9b08a', extra=bolso('#7a4a2c'))
pon('Viajero_Joven', 'Chico mirando el móvil', H=1.77, piel=P3, pelo=('corto', '#15110f'), torso=('punto', '#7d8790'), piernas=('vaquero', '#5d7a9c'), zapato='#e6e4de', brazos=(24, 4, 78, 12), extra=junta(movil, mochila('#22252b'))); pon('Viajera_Joven', 'Chica con vaqueros', H=1.68, sexo='m', piel=P4, pelo=('mono', '#120d0b'), torso=('tela', '#e2a83a'), piernas=('vaquero', '#33486a'), zapato='#efeeea', extra=bolso('#22252b', -1)); pon('Viajero_Mayor', 'Señor mayor con bastón', H=1.68, piel=P1, cara='mayor', pelo=('calvo', '#c9c6c0'), torso=('punto', '#6d5a44'), piernas=('tela', '#6f6a60'), tripa=.045, gorro=gorra('#6b6355', '#6b6355', False), brazos=(22, 4, 30, 12), extra=baston); pon('Viajera_Mayor', 'Señora mayor', H=1.58, sexo='m', piel=P1, cara='mayor', ancho=1.12, tripa=.03, pelo=('mono', '#d2cfca'), abrigo=('tela', '#5a3f58', .45), torso=('tela', '#5a3f58'), piernas=('tela', '#3c3638'), extra=bolso('#2a2020'))
pon('Nino', 'Niño', H=1.22, piel=P1, pelo=('corto', '#7a4e28'), torso=('tela', '#3f8f4a'), piernas=('vaquero', '#46608a'), corto=True, manga=False, zapato='#c23a2a', extra=mochila('#d9a91c')); pon('Nina', 'Niña', H=1.18, sexo='m', piel=P2, pelo=('coleta', '#2f1e14'), torso=('tela', '#d0607a'), falda=('tela', '#d0607a'), zapato='#efeeea'); pon('Viajero_Invierno', 'Viajero abrigado', H=1.78, piel=P2, abrigo=('tela', '#27384a', .77), torso=('tela', '#27384a'), piernas=('tela', '#4a4640'), gorro=lana('#a5321f'), pelo=('corto', '#2a2320'), ancho=1.08, zapato='#4a3524'); pon('Viajera_Invierno', 'Viajera abrigada', H=1.66, sexo='m', piel=P1, abrigo=('tela', '#c9c2b4', .50), torso=('tela', '#c9c2b4'), piernas=('tela', '#2b2d33'), gorro=lana('#e6e0d2'), pelo=('largo', '#c49a5a'), ancho=1.05, zapato='#4a3524', extra=maleta('#2f6f86'))
# ---- ferrocarril y trabajo ----
AZ = '#23304a'; pon('Jefe_Estacion', 'Jefe de estación', 'Levanta el banderín para dar la salida.', 'ferrocarril', H=1.76, torso=('tela', AZ), piernas=('tela', AZ), abrigo=('tela', AZ, .76), cuello='#eef0f2', gorro=gorra('#b3261c'), pelo=('corto', '#4a4440'), cara='mayor', brazos=(62, 4, 40, 12), extra=banderin, zapato='#17140f'); pon('Maquinista', 'Maquinista', '', 'ferrocarril', H=1.78, piel=P2, torso=('tela', '#4d6a8a'), piernas=('tela', '#2f3a48'), zapato='#17140f', tripa=.02, cuello='#4d6a8a', extra=mochila('#22252b')); pon('Maquinista_Vapor', 'Maquinista de vapor', '', 'ferrocarril', H=1.74, piel=P2, torso=('vaquero', '#39506e'), piernas=('vaquero', '#39506e'), gorro=gorra('#22252b', '#17140f', False), pelo=('corto', '#2a2320'), cuello='#b3261c', zapato='#17140f'); pon('Revisora', 'Revisora', '', 'ferrocarril', H=1.69, sexo='m', piel=P3, pelo=('mono', '#1f1512'), torso=('tela', AZ), piernas=('tela', AZ), abrigo=('tela', AZ, .77), cuello='#eef0f2', zapato='#17140f', extra=bolso('#17140f'))
pon('Obrero_Via', 'Obrero de vía con pala', '', 'trabajo', H=1.77, piel=P3, torso=('tela', '#33506e'), piernas=('tela', '#33506e'), chaleco='#e8641c', gorro=casco('#f0efe8'), zapato='#4a3524', brazos=(16, 4, 40, 12), extra=pala); pon('Obrera_Via', 'Obrera de vía', '', 'trabajo', H=1.68, sexo='m', piel=P1, torso=('tela', '#3c4148'), piernas=('tela', '#3c4148'), chaleco='#d8d021', gorro=casco('#e8b21c'), pelo=('coleta', '#6b3f20'), zapato='#4a3524'); pon('Operario', 'Operario de almacén', '', 'trabajo', H=1.74, piel=P4, torso=('tela', '#5a6068'), piernas=('tela', '#2f3a48'), chaleco='#d8d021', pelo=('corto', '#100c0a'), tripa=.03, zapato='#2a2320'); pon('Agricultor', 'Agricultor', '', 'trabajo', H=1.72, piel=P2, cara='mayor', torso=('tela', '#c4b48f'), piernas=('vaquero', '#5a5348'), gorro=sombrero('#c9ac6c'), pelo=('calvo', '#8d8780'), tripa=.05, zapato='#4a3524')
# ---- de epoca: 1900 a 1960 ----
EP = dict(papel='epoca')
pon('Epoca_Caballero', 'Caballero con bombín', '1900-1925', H=1.75, piel=P1, cara='mayor', pelo=('corto', '#5a5048'), torso=('tela', '#26262b'), piernas=('tela', '#4a4a50'), abrigo=('tela', '#1f1f24', .60), cuello='#efece4', gorro=bombin('#17171b'), zapato='#14100e', tripa=.03, extra=baston, brazos=(22, 4, 30, 12), **EP)
pon('Epoca_Dama', 'Dama con pamela', '1900-1915', H=1.64, sexo='m', piel=P1, pelo=('mono', '#6b4426'), torso=('tela', '#e6dcc8'), falda=('tela', '#6f7f8f', .05), gorro=pamela('#e6dcc8', '#6f7f8f'), zapato='#2a1c16', extra=sombrilla, **EP)
pon('Epoca_Mujer_1928', 'Mujer con sombrero campana', '1922-1935', H=1.63, sexo='m', piel=P2, pelo=('corto', '#2a1a12'), abrigo=('tela', '#7a2f3a', .46), torso=('tela', '#7a2f3a'), piernas=('piel', '#c9a98a'), gorro=campana('#3a2230', '#c9a24a'), zapato='#1c1512', extra=bolso('#2a1a12'), **EP)
pon('Epoca_Viajero', 'Viajero con gabardina y sombrero', '1930-1960', H=1.77, piel=P2, pelo=('corto', '#2a2320'), abrigo=('tela', '#a8946c', .48), torso=('tela', '#a8946c'), piernas=('tela', '#3a3a3c'), cuello='#efece4', gorro=sombrero('#5a4a38', 1.45), zapato='#1c1512', extra=valija('#7a4a28'), **EP)
pon('Epoca_Obrero', 'Obrero con gorra', '1900-1960', H=1.72, piel=P3, pelo=('corto', '#1f1712'), torso=('tela', '#4f4a42'), piernas=('tela', '#4a4036'), gorro=gorra('#5f5648', '#4a4238', False), zapato='#2a1c14', abrigo=('tela', '#4f4a42', .77), cuello='#d8d0bc', **EP)
pon('Epoca_Campesina', 'Campesina con pañuelo y cesta', '1900-1960', H=1.58, sexo='m', piel=P2, cara='mayor', pelo=('corto', '#6f6860'), torso=('tela', '#4a4650'), falda=('tela', '#2f2c34', .12), gorro=panuelo('#8a2f2a'), zapato='#1f1712', ancho=1.08, brazos=(14, 4, 26, 12), extra=cesta, **EP)
pon('Epoca_Mozo', 'Mozo de equipajes', '1900-1960', H=1.74, piel=P3, pelo=('corto', '#241a14'), torso=('tela', '#2f4a6b'), piernas=('tela', '#2f3a48'), gorro=gorra('#2f4a6b', '#17140f'), zapato='#17140f', extra=valija('#5a3a24'), **EP)
pon('Epoca_Nino_Prensa', 'Chico que vende periódicos', '1900-1940', H=1.42, piel=P1, pelo=('corto', '#7a4e28'), torso=('tela', '#cfc6b2'), piernas=('tela', '#5a4c3a'), gorro=gorra('#6b5a44', '#5a4a36', False), zapato='#2a1c14', brazos=(38, 4, 62, 12), extra=periodicos, **EP)
pon('Epoca_Verano', 'Hombre con canotier', '1900-1935', H=1.76, piel=P1, pelo=('corto', '#4a3424'), torso=('tela', '#e9e2d0'), piernas=('tela', '#d9d0ba'), abrigo=('tela', '#d9d0ba', .78), cuello='#f4f1ea', gorro=canotier(), zapato='#6b4a30', **EP)
pon('Epoca_Mujer_1955', 'Mujer con vestido de vuelo', '1948-1962', H=1.65, sexo='m', piel=P1, pelo=('melena', '#5a3420'), torso=('tela', '#2f5f8a'), falda=('tela', '#2f5f8a', .40), manga=False, zapato='#e6e0d4', extra=bolso('#e6e0d4', -1), **EP)
# ---- sentados ----
for n, t, k in (('Sentado_Hombre', 'Hombre sentado', dict(H=1.77, torso=('tela', '#4a6a52'), piernas=('tela', '#5b5345'), pelo=('corto', '#5a4028'))), ('Sentada_Mujer', 'Mujer sentada', dict(H=1.66, sexo='m', piel=P2, torso=('punto', '#a5485a'), piernas=('vaquero', '#33486a'), pelo=('melena', '#2a1a12'))), ('Sentado_Joven', 'Chico sentado', dict(H=1.75, piel=P4, torso=('tela', '#d8d3c6'), piernas=('vaquero', '#46608a'), pelo=('corto', '#100c0a'), zapato='#efeeea')), ('Sentada_Mayor', 'Señora mayor sentada', dict(H=1.58, sexo='m', cara='mayor', ancho=1.1, tripa=.03, torso=('punto', '#6f7f95'), piernas=('tela', '#4a4448'), pelo=('mono', '#d2cfca')))): pon(n, t, 'Para bancos, trenes y autobuses: el asiento queda a 0,42 m del suelo.', 'viajero', sentado=True, **k)
if __name__ == '__main__': lanzar('personas', MODELOS)
