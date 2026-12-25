"""Lo que hay dentro de una cabina: pupitres, mandos, asientos y aparatos, por familias.
El maquinista mira hacia -Y: su izquierda es +X y su derecha, -X."""
import math
from mathutils import Vector as V, Matrix
from shapely.geometry import Polygon, LineString, box as rect
from shapely.ops import unary_union
from piezas import Pieza, Taller, anima, vacio, roundpoly, offpoly, geo, X, Y, Z, sin, cos, pi
import instrumentos as ins
def base(o, x, y, z):
    m = Matrix((V(x).normalized(), V(y).normalized(), V(z).normalized())).transposed().to_4x4(); m.translation = V(o); return m

class Plano:
    """trozo plano de tablero, tumbado hacia delante 'tumba' grados. u va de izquierda a derecha segun lo ve el maquinista, v hacia arriba y h hacia el"""
    def __init__(s, a, b, alto, tumba=25):
        a, b = V(a), V(b); s.o = (a+b)/2; s.ancho = (b-a).length; s.u = (b-a).normalized(); w = -Y if tumba >= 90 else Z-Y*math.tan(math.radians(tumba)); w = w-s.u*w.dot(s.u); s.alto = alto*w.length; s.v = w.normalized(); s.n = s.u.cross(s.v)
    def __call__(s, u, v, h=0.): return s.o+s.u*u+s.v*v+s.n*h
    def M(s, u, v, h=0.): return base(s(u, v, h), s.u, s.n.cross(s.u), s.n)

class Puesto:
    def __init__(s, cas, taller, raiz, f):
        s.c, s.t, s.raiz, s.f = cas, taller, raiz, f; s.P = Pieza(); s.L = Pieza(); s.xd, s.ye, s.ze, s.z0 = f['x'], f['ojo_y'], f['ojo_z'], cas.zs; s.nodos = []; s.agujas = 0
    # ---------- piezas sueltas ----------
    def estampa(s, pl, n, u, v, w, h, luz=False, sale=.002):
        (s.L if luz else s.P).cara([pl(u-w/2, v-h/2, sale), pl(u+w/2, v-h/2, sale), pl(u+w/2, v+h/2, sale), pl(u-w/2, v+h/2, sale)], '#luz' if luz else '#uv', pl.n, [ins.uv(n, *q) for q in ((0, 0), (1, 0), (1, 1), (0, 1))])
    def caja(s, pl, u, v, w, h, g, col, bis=.006, hondo=.0):
        s.P.box(V((-w/2, -h/2, -hondo)), V((w/2, h/2, g)), col, bis); k = len(s.P.v); m = pl.M(u, v)
        n = 24 if bis > 0 else 8; s.P.aplica(m, k-n)
    def esfera(s, pl, n, u, v, r, reposo=0., nodo=None, aro='negro'):
        """instrumento redondo con su aguja; reposo = a que parte de la escala apunta parado"""
        o, d = pl(u, v), pl.n; s.P.lathe(o-d*.01, d, [(r*1.1, 0), (r*1.1, .020), (r*1.04, .026), (r*.985, .020), (r*.985, .0125)], 28, aro, False); a = [2*pi*k/28 for k in range(28)]
        s.P.cara([pl(u+r*cos(t), v+r*sin(t), .0035) for t in a], '#uv', d, [ins.uv(n, .5+.5*cos(t), .5+.5*sin(t)) for t in a]); col = 'marca' if s.f.get('esferas', 'negras') == 'negras' else 'negro'
        Q = Pieza(); w = r*.035; Q.prism([(-w*1.3, -r*.2), (w*1.3, -r*.2), (w*.5, r*.74), (-w*.5, r*.74)], 'z', .0, .002, 'aguja' if nodo else col); Q.cyl((0, 0, -.001), (0, 0, .004), r*.1, 10, 'negro')
        if nodo: q = s.t.objeto(Q, nodo, s.raiz, pl.M(u, v, .007)); anima(q, nodo+'_mover', (0, 0, 1), 135, -135); s.nodos.append(nodo)
        else:
            Q.aplica(pl.M(u, v, .007) @ Matrix.Rotation(math.radians(135-270*reposo), 4, 'Z'), 0); b = len(s.P.v); s.P.v += Q.v
            for i, f in enumerate(Q.f): s.P.f.append([b+k for k in f]); s.P.c.append(Q.c[i]); s.P.pr.append(s.P.npr+Q.pr[i])
            s.P.npr += Q.npr
    def palanca(s, nodo, M, largo, g0, g1, puno='negro', forma='bola', eje=(1, 0, 0), vara='acero', fuelle=False):
        """mando que gira: nodo con el origen en su eje. Local: Z = hacia fuera del tablero, giro positivo = hacia el maquinista"""
        Q = Pieza(); Q.cyl((0, 0, -.02), (0, 0, largo), .007, 8, vara)
        if fuelle: Q.lathe((0, 0, -.005), Z, [(.034, 0), (.030, .012), (.032, .016), (.024, .028), (.026, .032), (.017, .046), (.010, .056)], 14, 'goma', False)
        if forma == 'bola': Q.lathe((0, 0, largo-.012), Z, [(.008, 0), (.017, .006), (.023, .020), (.021, .034), (.010, .043), (0, .045)], 14, puno)
        elif forma == 'pera': Q.lathe((0, 0, largo-.05), Z, [(.009, 0), (.013, .012), (.018, .040), (.021, .066), (.017, .084), (0, .090)], 14, puno)
        elif forma == 'te': Q.cyl((-.045, 0, largo), (.045, 0, largo), .013, 12, puno, bev=.004)
        elif forma == 'pala': Q.blando((0, 0, largo+.01), (.034, .018, .075), .008, puno)
        o = s.t.objeto(Q, nodo, s.raiz, M); anima(o, nodo+'_mover', eje, g0, g1); s.nodos.append(nodo); return o
    def giratorio(s, nodo, M, R, g0, g1, col='negro', radios=3, manivela=False, r=.013):
        """volante: gira alrededor de su Z local"""
        Q = Pieza(); Q.rueda((0, 0, 0), Z, R, r, col, radios); Q.cyl((0, 0, -.08), (0, 0, 0), .018, 10, 'hierro')
        if manivela: Q.cyl((0, R*.86, 0), (0, R*.86, .07), .013, 10, col, bev=.004)
        o = s.t.objeto(Q, nodo, s.raiz, M); anima(o, nodo+'_mover', (0, 0, 1), g0, g1); s.nodos.append(nodo); return o
    def ranura(s, pl, u, v, w, h): s.caja(pl, u, v, w, h, .004, 'negro', .001); s.caja(pl, u, v, w*.28, h*.84, .0048, 'goma', 0)
    def seta(s, pl, u, v, r=.024, col='rojo'): s.P.lathe(pl(u, v), pl.n, [(r*.45, 0), (r*.45, .022), (r, .026), (r*1.02, .034), (r*.7, .046), (0, .050)], 18, col)
    def boton(s, pl, u, v, col, r=.010): s.P.lathe(pl(u, v), pl.n, [(r*1.3, 0), (r*1.3, .004), (r, .005), (r, .013), (r*.7, .016), (0, .017)], 12, col)
    def llave(s, pl, u, v, sg=1): s.P.lathe(pl(u, v), pl.n, [(.009, 0), (.009, .006), (.005, .008), (0, .009)], 10, 'acero'); s.P.cyl(pl(u, v, .004), pl(u, v+.014*sg, .026), .0036, 6, 'acero')
    def volantito(s, p, d, r=.035, col='rojo'): s.P.rueda(V(p)+V(d)*.05, d, r, r*.16, col, 4, 'laton', 14); s.P.cyl(p, V(p)+V(d)*.05, r*.22, 8, 'laton')
    def asiento(s, x, y, zs, tipo='clasico', piso=None):
        P, z0 = s.P, s.z0 if piso is None else piso; R = Matrix.Rotation(math.radians(-10), 3, 'X')
        if tipo == 'madera':
            P.box((x-.19, y-.17, zs-.03), (x+.19, y+.17, zs), 'madera', .006); P.box((x-.19, y+.15, zs+.14), (x+.19, y+.175, zs+.40), 'madera', .006)
            for a in (-.16, .16): P.box((x+a-.014, y+.15, z0), (x+a+.014, y+.178, zs+.42), 'hierro', .003); P.box((x+a-.014, y-.16, z0), (x+a+.014, y-.132, zs-.03), 'hierro', .003)
            return
        a = .25 if tipo != 'banqueta' else .19; P.blando((x, y, zs-.05), (2*a, .48 if a > .2 else .36, .12), .05, 'asiento')
        if tipo != 'banqueta':
            h = .62 if tipo == 'moderno' else .42; P.blando(V((x, y+.25, zs+.06+h/2)), (2*a-.03, .11, h), .045, 'asiento', R)
            if tipo == 'moderno': P.blando(V((x, y+.36, zs+h+.18)), (.27, .09, .17), .04, 'asiento', R); [P.cyl((x+t, y+.30, zs+h-.02), (x+t, y+.355, zs+h+.14), .008, 8, 'acero') for t in (-.07, .07)]
            for sg in (1, -1): P.blando((x+sg*(a+.045), y+.02, zs+.19), (.06, .34, .045), .018, 'goma'); P.tube([(x+sg*(a+.045), y+.17, zs+.17), (x+sg*(a+.045), y+.24, zs+.10), (x+sg*(a-.03), y+.24, zs+.02)], .011, 7, 'hierro', bend=.03)
        P.box((x-a*.8, y-.18, zs-.13), (x+a*.8, y+.18, zs-.105), 'hierro', .004)
        if zs-z0 > .30: P.cyl((x, y, z0+.02), (x, y, zs-.12), .045, 14, 'hierro'); P.cyl((x, y, z0), (x, y, z0+.025), .20, 20, 'hierro', bev=.006); P.lathe((x, y, z0+.10), Z, [(.075, 0), (.066, .05), (.078, .10), (.066, .15), (.074, .20)], 14, 'goma', False) if zs-z0 > .5 else None
        else: P.box((x-.2, y-.2, z0), (x+.2, y+.2, zs-.13), 'hierro', .01)
    # ---------- envoltura ----------
    def marcos(s):
        """junquillos de las ventanas, por dentro"""
        for w in s.c.ven:
            n = w.n; u = Z.cross(n).normalized() if abs(n.z) < .95 else X.copy(); v = n.cross(u); o = w.c; q = [((p-o).dot(u), (p-o).dot(v), (p-o).dot(n)) for p in w.lazo]
            if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1])) < 0: q = q[::-1]
            f = [k for i, k in enumerate(q) if (V(k[:2])-V(q[i-1][:2])).length > .006]; q = f if len(f) > 3 else q; pl = [k[:2] for k in q]; h = [k[2] for k in q]; m = len(q); L = []
            for d, e in ((-.014, -.022), (-.014, -.062), (.026, -.062), (.026, -.040)): L.append([o+u*a+v*b+n*(c+e) for (a, b), c in zip(offpoly(pl, d), h)])
            s.P.ab.add(s.P.npr); vs = [p for r in L for p in r]; fs = [(i*m+j, (i+1)*m+j, (i+1)*m+(j+1) % m, i*m+(j+1) % m) for i in range(3) for j in range(m)]; g = (vs[fs[m][1]]-vs[fs[m][0]]).cross(vs[fs[m][2]]-vs[fs[m][1]]); fs = [f[::-1] for f in fs] if g.dot(n) > 0 else fs; s.P.add(vs, fs, s.f.get('marco', 'goma'))
    def techo(s):
        c, P = s.c, s.P; y = c.cy; z = c.zt+s.f.get('comba', .05)
        if s.f['familia'] in ('vapor', 'caseta'): P.lathe((0, y, z-.10), Z, [(.0, 0), (.05, .01), (.065, .05), (.05, .09), (.05, .12)], 14, 'marca', False); return
        for x in ((-.45, .45) if c.xw > 1.1 else (0,)):
            P.box((x-.30, y+.05, z-.035), (x+.30, y+.19, z+.03), 'blanco', .006); s.L.cara([(x-.28, y+.06, z-.036), (x+.28, y+.06, z-.036), (x+.28, y+.18, z-.036), (x-.28, y+.18, z-.036)], '#luz', -Z, [ins.uv('hoja', a, b) for a, b in ((.4, .985), (.42, .985), (.42, .99), (.4, .99))])
        P.box((-.10, y+.30, z-.025), (.10, y+.5, z+.03), 'negro', .004)
        for k in range(5): P.box((-.09, y+.325+.035*k, z-.029), (.09, y+.337+.035*k, z-.02), 'hierro', 0)
    def fondo(s):
        """pared de atras: puerta, armario, extintor y percha"""
        c, P, f = s.c, s.P, s.f; y = c.yb; A = [abs(x) for x, yy in c.contorno(c.zs+1).exterior.coords if yy > y-.03]; w = max(A)-.03 if A else c.xw; zt = min(c.zs+1.92, c.zt-.06); xp = f.get('puerta', w-.42)
        P.box((xp-.36, y-.022, c.zs), (xp+.36, y+.01, zt+.04), 'zocalo', .004); P.box((xp-.31, y-.034, c.zs+.03), (xp+.31, y-.012, zt), 'pared', .006); P.box((xp-.20, y-.040, zt-.52), (xp+.20, y-.03, zt-.12), 'goma', .003); P.cara([(xp-.18, y-.0405, zt-.50), (xp+.18, y-.0405, zt-.50), (xp+.18, y-.0405, zt-.14), (xp-.18, y-.0405, zt-.14)], 'hierro', -Y)
        P.tube([(xp-.25, y-.03, c.zs+.98), (xp-.25, y-.075, c.zs+.98), (xp-.16, y-.075, c.zs+.98)], .009, 8, 'acero', bend=.02)
        x1 = xp-.40; x0 = -w
        if x1-x0 > .75:                                                                    # armario electrico con rejilla y rotulos
            a, b = x0+.05, x1-.08; g = .10 if y-s.ye > .75 else .03; P.box((a, y-g, c.zs+.08), (b, y+.01, zt), 'pared', .010); m = (a+b)/2
            for q0, q1 in ((a+.02, m-.01), (m+.01, b-.02)): P.box((q0, y-g-.008, c.zs+.72), (q1, y-g+.004, zt-.03), 'pared', .004); P.box((q0, y-g-.008, c.zs+.12), (q1, y-g+.004, c.zs+.70), 'pared', .004); P.cyl((q1-.04, y-g-.02, c.zs+1.1), (q1-.04, y-g, c.zs+1.1), .012, 10, 'acero')
            for k in range(7): P.box((a+.07, y-g-.013, c.zs+.22+.05*k), (m-.06, y-g-.002, c.zs+.245+.05*k), 'negro', 0)
            for n_, zz, ww, hh in (('alta', min(c.zs+1.34, zt-.29), .13, .13), ('placa', zt-.15, .24, .06)): e = (a+m)/2; P.cara([(e-ww/2, y-g-.0095, zz-hh/2), (e+ww/2, y-g-.0095, zz-hh/2), (e+ww/2, y-g-.0095, zz+hh/2), (e-ww/2, y-g-.0095, zz+hh/2)], '#uv', -Y, [ins.uv(n_, *q) for q in ((0, 0), (1, 0), (1, 1), (0, 1))])
        xe = xp-.46 if x1-x0 <= .75 else xp-.44; P.cyl((xe, y-.17 if x1-x0 > .75 else y-.08, c.zs+.02), (xe, y-.17 if x1-x0 > .75 else y-.08, c.zs+.44), .065, 16, 'rojo', bev=.02); P.cyl((xe, y-.17 if x1-x0 > .75 else y-.08, c.zs+.44), (xe, y-.17 if x1-x0 > .75 else y-.08, c.zs+.52), .022, 10, 'negro')
    def puertas_lado(s):
        """puerta de acceso en cada costado, si hay sitio entre la ultima ventanilla y el fondo"""
        for sg in (1, -1):
            ys = [w.hi.y for w in s.c.ven if w.n.x*sg > .6 and w.hi.y < s.c.yb-.3]; y0 = max(ys, default=s.ye-.1)+.07; y1 = min(s.c.yb-.05, y0+.62)
            if y1-y0 < .42 or s.f['familia'] in ('vapor',): continue
            zt = min(s.c.zs+1.9, s.c.zt-.08); W = lambda y, z, o: s.c.lado(y, z, sg, o)
            for (ya, za), (yb, zb) in (((y0, s.c.zs), (y0, zt)), ((y1, s.c.zs), (y1, zt)), ((y0, zt), (y1, zt))): s.P.tube([W(ya+(yb-ya)*k/6, za+(zb-za)*k/6, .008) for k in range(7)], .016, 6, 'zocalo')
            s.P.tube([W(y0+.09, s.c.zs+.95, .0), W(y0+.09, s.c.zs+.95, .05), W(y0+.20, s.c.zs+.95, .05)], .009, 8, 'acero', bend=.02)
            for y in (y0-.045, y1+.03):
                if y < s.c.yb-.03: s.P.tube([W(y, s.c.zs+.75, .0), W(y, s.c.zs+.75, .055), W(y, s.c.zs+1.45, .055), W(y, s.c.zs+1.45, .0)], .011, 8, 'acero', bend=.03)
    def cristales(s, limpia=True):
        """lunas; las de delante aparte, para la lluvia, con el dibujo en metros. Un limpiaparabrisas por luna"""
        for nombre, col, sel in (('Parabrisas', '$parabrisas', lambda w: w.n.y < -.35), ('Cristales', '$cristal', lambda w: w.n.y >= -.35)):
            Q = Pieza()
            for w in filter(sel, s.c.ven):
                u = Z.cross(w.n).normalized(); v = w.n.cross(u)
                for t in w.tris:
                    p = [w.vs[i]-w.n*.018 for i in t]; k = [((q-w.c).dot(u), (q-w.c).dot(v)) for q in p]; Q.cara(p, col, -w.n, k)
            if Q.f: s.t.objeto(Q, nombre, s.raiz)
        k = 0
        for w in sorted((w for w in s.c.ven if w.n.y < -.35 and w.hi.x-w.lo.x > .28 and limpia), key=lambda w: -w.c.x):
            u = Z.cross(w.n).normalized(); u = -u if u.x > 0 else u; v = w.n.cross(u); v = -v if v.z < 0 else v; pro = [((p-w.c).dot(u), (p-w.c).dot(v), (p-w.c).dot(w.n)) for p in w.lazo]; a = max(q[0] for q in pro)-min(q[0] for q in pro); h = max(q[1] for q in pro)-min(q[1] for q in pro); u0 = (max(q[0] for q in pro)+min(q[0] for q in pro))/2; v0 = min(q[1] for q in pro); hh = max(q[2] for q in pro); arcos = [u0] if a < 1.35 else [u0-a*.25, u0+a*.25]; a = a/len(arcos)
            for u1 in arcos:
                k += 1; Q = Pieza(); lar = min(h*.86, .85); ang = math.degrees(math.atan2(a*.42, lar)); hs = hh+.03; Q.cyl((0, 0, -.05), (0, 0, .012), .014, 10, 'negro'); Q.box((-.007, 0, -.002), (.007, lar*.72, .007), 'negro', .002); Q.box((-.005, lar*.34, -.016), (.005, lar, -.004), 'goma', .001)
                o = s.t.objeto(Q, f'Limpia_{k}', s.raiz, base(w.c+u*u1+v*(v0-.015)+w.n*hs, w.n.cross(v)*-1 if (w.n.cross(v)*-1).cross(v).dot(w.n) > 0 else w.n.cross(v), v, w.n)); anima(o, 'Limpia_barrer', (0, 0, 1), ang, -ang, 1.6, True); s.nodos.append(o.name)
    def mesa(s, borde, consola, zd, zc, tumba=22, prof_visera=.05, ayudante=None):
        """pupitre a la medida de la cabina. borde y consola: puntos (dx, y) de izquierda a derecha del maquinista, en x relativa a el. Devuelve los planos del tablero"""
        c, P = s.c, s.P; sx = lambda L: [(s.xd+3.2, L[0][1])]+[(s.xd-dx, y) for dx, y in L]+[(s.xd-3.2, L[-1][1])]
        E, K = sx(borde), sx(consola); d = (zc-zd)*math.tan(math.radians(tumba)); frente = lambda L, z, k=0.: c.contorno(z).buffer(-.004).intersection(Polygon([(x, y+k) for x, y in L]+[(L[-1][0], c.yf-9), (L[0][0], c.yf-9)]).buffer(0)); arriba = [(x, y-d) for x, y in K]
        P.losa(frente(E, zd), zd-.045, zd, 'mesa'); P.losa(frente(arriba, zc), zc-.012, zc, 'consola', bajo=False); planos = []
        hueco = rect(s.xd-.37, c.yf-9, s.xd+.37, 99)
        if ayudante is not None: hueco = unary_union([hueco, rect(ayudante-.33, c.yf-9, ayudante+.33, 99)])
        P.losa(frente(E, zd-.3, -.07).difference(hueco), s.z0, zd-.04, 'mueble')
        for g in getattr(frente(E, zd-.3, -.07).difference(hueco), 'geoms', []):                   # puertas de los armarios de abajo
            x0, _, x1, y1 = g.bounds
            if x1-x0 > .30: m = (x0+x1)/2; w = min(.34, x1-x0-.10); pr = LineString([(m, -99), (m, 99)]).intersection(g); y = pr.bounds[3]; P.box((m-w/2, y-.01, s.z0+.10), (m+w/2, y+.008, zd-.16), 'mueble', .004); P.box((m+w/2-.05, y, zd-.36), (m+w/2-.035, y+.028, zd-.24), 'negro', .003)
        for (x0, y0), (x1, y1) in zip(K, K[1:]):                                             # cada tramo recto del tablero, recortado por las paredes
            l = LineString([(x0, y0), (x1, y1)]).intersection(c.contorno((zd+zc)/2))
            if l.is_empty or l.length < .05: continue
            q = sorted(l.coords, key=lambda p: -p[0]); pl = Plano((*q[0], zd), (*q[-1], zd), zc-zd, tumba); planos.append(pl)
            d_ = V((0, -d, zc-zd)); ancho = LineString([(x0, y0), (x1, y1)]).intersection(unary_union([c.contorno(zd), c.contorno(zc)]).buffer(.015)); e = sorted((max(ancho.geoms, key=lambda g: g.length) if hasattr(ancho, 'geoms') else ancho).coords, key=lambda p: -p[0]); q0, q1 = V((*e[0], zd)), V((*e[-1], zd)); P.cara([q0, q1, q1+d_, q0+d_], 'consola', pl.n)
        L = [(x, y) for x, y in arriba]; ln = LineString(L).intersection(c.contorno(zc).buffer(-.01)); ln = max(ln.geoms, key=lambda g: g.length) if hasattr(ln, 'geoms') else ln
        P.losa(ln.buffer(prof_visera, cap_style='flat', join_style='mitre').intersection(c.contorno(zc).buffer(-.004)), zc-.004, zc+.022, 'consola')
        P.box((s.xd-.24, c.yf+.02 if s.ye-c.yf < 1.5 else s.ye-1.25, s.z0), (s.xd+.24, max(c.yf+.12, s.ye-1.02), s.z0+.05), 'suelo', .01); y = max(c.yf+.10, s.ye-1.0)       # reposapies con los pedales
        for a in (-.12, .12): P.viga((s.xd+a, y+.12, s.z0+.03), (s.xd+a, y-.06, s.z0+.16), .12, .02, (0, .6, .8), 'hierro', .004)
        s.zd, s.E = zd, E; return planos
    def tablero(s, x, y): return Plano((x+.2, y, s.zd), (x-.2, y, s.zd), .1, 90)                          # plano horizontal: v hacia delante
    def comun(s, izq=1):
        """lo que casi todas llevan: horario, radiotelefono, parasol y bocina"""
        P, f = s.P, s.f; pl = s.tablero(s.xd+.36*izq, s.ye-.50); s.estampa(pl, 'hoja', 0, 0, .15, .21, sale=.004); s.caja(pl, 0, 0, .165, .225, .003, 'hierro', .001)
        for w in s.c.ven:                                                                            # parasol enrollado sobre cada parabrisas
            if w.n.y < -.55 and w.hi.x-w.lo.x > .5 and w.n.z < .62:
                y = max(p.y for p in w.lazo if p.z > w.hi.z-.04)+.075; z = min(w.hi.z+.015, s.c.zt-.03); P.cyl((w.lo.x+.05, y, z), (w.hi.x-.05, y, z), .022, 10, 'zocalo'); P.box((w.lo.x+.08, y-.003, z-.09), (w.hi.x-.08, y+.001, z), 'parasol', 0)
    def telefono(s, pl, u, v): s.caja(pl, u, v, .075, .19, .02, 'negro', .005); s.P.blando(pl(u, v, .045), (.05, .19, .035), .014, 'goma', pl.M(0, 0).to_3x3()); s.P.tube([pl(u, v-.09, .03), pl(u+.03, v-.16, .03), pl(u+.06, v-.10, .012)], .005, 6, 'goma', bend=.04)
    def pantalla(s, pl, n, u, v, w, h): s.caja(pl, u, v, w+.05, h+.05, .022, 'negro', .006); s.estampa(pl, n, u, v, w, h, True, .0235); [s.caja(pl, u-w/2+w*(k+.5)/8, v-h/2-.0135, w/10, .012, .026, 'hierro', .001) for k in range(8)]

# ================= FAMILIAS =================
def _reparte(planos, x):
    """tramo del tablero que queda delante de x"""
    return min(planos, key=lambda p: abs(p.o.x-x)-(p.ancho/2 if abs(p.o.x-x) < p.ancho/2 else 0))
def moderna(s):
    """pupitre envolvente con pantallas. Referencia: foto de la 252"""
    f = s.f; e0 = s.ye-.40; pr = .40; zc, zd = f['zc'], f['zd']; w = f.get('ala', .95); esq = f.get('esferas_n', 2)
    pl = s.mesa([(-w-.10, e0+.24), (-.44, e0), (.44, e0), (w+.10, e0+.24)], [(-w, e0-.02), (-.40, e0-pr), (.40, e0-pr), (w, e0-.02)], zd, zc, 20, ayudante=f.get('ayudante')); C = _reparte(pl, s.xd); lados = sorted((p for p in pl if p is not C), key=lambda p: abs(p.o.x-s.xd)); I = next((p for p in lados if p.o.x > s.xd and p.ancho > .3), None); D = next((p for p in lados if p.o.x < s.xd and p.ancho > .3), None); h = C.alto; r = min(.066, h*.31); c0 = s.xd-C.o.x; m = lambda u: u-c0
    if f.get('digital'): s.pantalla(C, 'pan1', m(-.19), h*.53, min(.27, h*1.0), min(.20, h*.72)); s.esfera(C, 'vel', m(.10), h*.56, r*1.12, nodo='Aguja_Velocidad'); s.esfera(C, 'm0', m(.27), h*.60, r*.72, nodo='Aguja_Freno'); s.estampa(C, 'luces', m(.27), h*.16, .16, .03)
    else: s.esfera(C, 'vel', m(-.09), h*.58, r*1.1, nodo='Aguja_Velocidad'); s.esfera(C, 'vel2', m(.10), h*.58, r*1.1); s.esfera(C, 'm0', m(.28), h*.62, r*.72, nodo='Aguja_Freno'); s.estampa(C, 'luces', m(-.27), h*.62, .16, .045); s.estampa(C, 'bot', m(-.02), h*.13, .34, .042)
    if I:
        if I.ancho > .42: s.pantalla(I, 'pan2' if f.get('digital') else 'pan1', I.ancho*.16, h*.53, min(.26, h*1.05), min(.19, h*.72)); s.estampa(I, 'tecl', -I.ancho*.28, h*.42, min(.15, h*.6), min(.15, h*.6)); s.estampa(I, 'cinta', -I.ancho*.28, h*.84, .16, .035)
        else: s.estampa(I, 'tecl', 0, h*.5, .15, .15)
    if D:
        n = 3 if D.ancho > .42 else 2
        for k in range(n): s.esfera(D, f'm{2+k}', -D.ancho*.30+k*.135, h*.62, r*.78, .3 if k == 0 else .5 if k > 1 else 0)
        s.estampa(D, 'asfa', D.ancho*.34 if D.ancho > .55 else 0, h*.55 if D.ancho > .55 else h*.2, .12 if D.ancho > .55 else .07, .12 if D.ancho > .55 else .07)
    t = s.tablero(s.xd, e0-.17); s.ranura(t, -.24, 0, .075, .19); s.ranura(t, -.10, 0, .06, .19); s.palanca('Mando_Traccion', t.M(-.24, 0), .10, 32, -32, forma='pera'); s.palanca('Inversor', t.M(-.10, 0), .065, -25, 25, 'negro', 'te'); s.ranura(t, .27, 0, .075, .19); s.palanca('Mando_Freno', t.M(.27, 0), .11, -34, 30, forma='pera', fuelle=True); s.seta(t, .40, .06)
    for k in range(6): s.llave(t, -.05+.045*k, .135, 1 if k % 3 else -1)
    s.palanca('Bocina', t.M(.13, .05), .045, -20, 20, 'negro', 'bola'); q = s.tablero(s.xd+.62, e0-.05); [s.boton(q, -.09+.045*k, .06, c) for k, c in enumerate(('verde', 'amarillo', 'negro', 'rojo'))]; [s.llave(q, -.09+.045*k, 0) for k in range(5)]; s.telefono(s.tablero(s.xd-.66, e0+.02), 0, .02); s.comun()
    s.asiento(s.xd, s.ye+.02, s.ze-.78, 'moderno')
    if f.get('ayudante') is not None: s.asiento(f['ayudante'], s.ye+.05, s.ze-.80, 'moderno')
def alta(s):
    """alta velocidad con el maquinista en el centro. Referencia de la 100: pupitre del simulador del Museo del Ferrocarril"""
    f = s.f; e0 = s.ye-.40; zc, zd = f['zc'], f['zd']; pl = s.mesa([(-1.02, e0+.34), (-.42, e0), (.42, e0), (1.02, e0+.34)], [(-.92, e0+.10), (-.62, e0-.22), (-.30, e0-.40), (.30, e0-.40), (.62, e0-.22), (.92, e0+.10)], zd, zc, 18, .06); pl.sort(key=lambda p: -p.o.x); i = min(range(len(pl)), key=lambda k: abs(pl[k].o.x-s.xd)); C = pl[i]; h = C.alto; r = min(.072, h*.33); m = s.xd-C.o.x
    G = lambda k: pl[i+k] if 0 <= i+k < len(pl) and pl[i+k].ancho > .18 else None; A, B, D, E = G(-1), G(-2), G(1), G(2)
    if f.get('volante'): s.esfera(C, 'vel', .02, h*.56, r*1.12, nodo='Aguja_Velocidad'); s.caja(C, -.13, h*.55, .05, h*.7, .012, 'negro', .003); s.estampa(C, 'nivel', -.13, h*.55, .028, h*.56, sale=.0135); s.estampa(C, 'luces', .02, h*.09, .22, .024); s.esfera(C, 'm3', .20, h*.62, r*.62)
    else: s.pantalla(C, 'pan1', -.13, h*.55, min(.23, h*.98), min(.172, h*.70)); s.pantalla(C, 'pan2', .15, h*.55, min(.23, h*.98), min(.172, h*.70))
    if A: s.estampa(A, 'bot', 0, h*.70, A.ancho*.72, .055); s.estampa(A, 'cinta', 0, h*.36, A.ancho*.72, .045)
    if B: s.esfera(B, 'm0', -B.ancho*.2, h*.62, r*.72, nodo='Aguja_Freno'); s.esfera(B, 'm1', B.ancho*.2, h*.62, r*.72, .7); s.esfera(B, 'm2', 0, h*.22, r*.55)
    if D and f.get('volante'): [s.esfera(D, f'm{4+k}', -D.ancho*.22+k*D.ancho*.44, h*.62, r*.62, .4) for k in range(2)]; s.estampa(D, 'luces', 0, h*.2, D.ancho*.7, .035)
    elif D: s.esfera(D, 'vel', 0, h*.56, r*.95, nodo='Aguja_Velocidad')
    if E: s.pantalla(E, 'pan3', 0, h*.55, min(.21, E.ancho*.62), min(.158, h*.66))
    t = s.tablero(s.xd, e0-.17); s.estampa(t, 'cinta', 0, .16, .26, .035)
    if f.get('volante'):
        s.P.box((s.xd-.19, e0-.32, zd), (s.xd+.19, e0-.03, zd+.035), 'mesa', .012); s.giratorio('Mando_Traccion', base((s.xd, e0-.16, zd+.075), -X, V((0, -.97, .22)), V((0, .22, .97))), .185, 0, -300, radios=2, r=.014); s.estampa(s.tablero(s.xd, e0-.16), 'hoja', 0, .0, .12, .10, sale=.09)
    else: s.ranura(t, -.29, 0, .075, .20); s.palanca('Mando_Traccion', t.M(-.29, 0), .10, 34, -34, forma='pera', fuelle=True)
    s.ranura(t, .31, 0, .075, .20); s.palanca('Mando_Freno', t.M(.31, 0), .11, -34, 30, forma='pera', fuelle=True); s.palanca('Inversor', t.M(-.38, .10), .055, -25, 25, 'negro', 'te'); s.seta(t, .42, .05); s.seta(t, -.47, .04, .018)
    q = s.tablero(s.xd-.64, e0+.03); [s.llave(q, -.08+.04*k, .05) for k in range(5)]; s.telefono(q, .10, -.02); s.estampa(s.tablero(s.xd+.62, e0+.03), 'tecl', 0, .02, .14, .14, sale=.004); s.comun(1); s.asiento(s.xd, s.ye+.02, s.ze-.78, 'moderno')
    if s.c.yb-s.ye > 1.25: s.asiento(s.xd-.75 if s.xd > -.3 else s.xd+.8, s.ye+.72, s.z0+.48, 'clasico')
def clasica(s):
    """pupitre recto de los anos 50 a 80 con relojes. Con 'volante', combinador de rueda"""
    f = s.f; e0 = s.ye-.42; pr = .30; zc, zd = f['zc'], f['zd']; ay = f.get('ayudante'); pl = s.mesa([(-.5, e0), (.5, e0)], [(-.5, e0-pr), (.5, e0-pr)], zd, zc, 24, ayudante=ay); C = _reparte(pl, s.xd); h = C.alto; r = min(.062, h*.32); m = lambda u: u+(C.o.x-s.xd); aro = f.get('aro', 'negro')
    s.esfera(C, 'vel', m(.0), h*.55, r*1.22, nodo='Aguja_Velocidad', aro=aro)
    for u, n, q, nd in ((-.17, 'm3', 0, None), (-.32, 'm5', .62, None), (.17, 'm0', .4, 'Aguja_Freno'), (.32, 'm1', .7, None)):
        if abs(m(u)) < C.ancho/2-.07: s.esfera(C, n, m(u), h*.57, r*.95, q, nd, aro)
    izq = -C.ancho/2; [s.esfera(C, n, u, h*.57, r*.95, .5, aro=aro) for u, n in ((m(-.47), 'm6'), (m(-.62), 'm4')) if u-r > izq+.02]
    if m(-1.0) > izq: s.estampa(C, 'luces', m(-.88), h*.62, .30, .075); s.estampa(C, 'placa', m(-.88), h*.22, .20, .05)
    s.estampa(C, 'luces', m(.0), h*.10, .26, .028); t = s.tablero(s.xd, e0-.15); der = -(C.o.x-C.ancho/2-s.xd)
    if f.get('volante'):
        s.P.lathe((s.xd+.24, e0-.16, zd), Z, [(.10, 0), (.10, .03), (.055, .05), (.045, .12)], 20, 'hierro'); s.giratorio('Mando_Traccion', base((s.xd+.24, e0-.16, zd+.15), -X, -Y, Z), .17, 0, -300, 'negro' if f['volante'] != 'laton' else 'laton', 4, True)
        s.palanca('Inversor', t.M(-.02, .02), .10, -30, 30, 'negro', 'bola')
    else:
        s.P.box((s.xd+.10, e0-.25, zd), (s.xd+.36, e0-.04, zd+.05), 'consola', .012); q = Plano((s.xd+.36, e0-.145, zd+.05), (s.xd+.10, e0-.145, zd+.05), .1, 90); s.ranura(q, -.045, 0, .07, .17); s.ranura(q, .06, 0, .05, .14); s.palanca('Mando_Traccion', q.M(-.045, 0), .14, 38, -38, 'negro', 'bola'); s.palanca('Inversor', q.M(.06, 0), .09, -28, 28, 'rojo', 'bola')
    # valvula de freno: columna con maneta horizontal, a la derecha
    x = s.xd-min(.30, der-.12); y = e0-.13; s.P.lathe((x, y, zd), Z, [(.055, 0), (.055, .02), (.038, .03), (.038, .09), (.046, .10), (.046, .125), (0, .13)], 18, 'laton' if f.get('volante') else 'hierro'); Q = Pieza(); Q.cyl((0, 0, -.01), (0, 0, .025), .018, 12, 'acero'); Q.tube([(0, 0, .015), (0, -.0, .018), (.0, .16, .03)], .009, 8, 'acero'); Q.lathe((0, .13, .026), V((0, 1, .06)), [(.010, 0), (.016, .02), (.017, .06), (.010, .085), (0, .088)], 12, 'madera' if f.get('volante') else 'negro')
    o = s.t.objeto(Q, 'Mando_Freno', s.raiz, base((x, y, zd+.13), X, Y, Z)); anima(o, 'Mando_Freno_mover', (0, 0, 1), 60, -60); s.nodos.append('Mando_Freno'); s.P.tube([(x, y, zd-.04), (x, y, zd-.25), (x-.02, y-.20, zd-.30)], .014, 8, 'cobre', bend=.05) if f.get('volante') else None
    s.palanca('Bocina', t.M(.14, .06), .06, -20, 20, 'rojo'); s.seta(t, .12, -.05, .02)
    for k in range(7 if ay is not None else 5): s.llave(t, -.46-.05*k, .05, 1 if k % 2 else -1)
    for k, c in enumerate(('verde', 'negro', 'rojo', 'blanco')): s.boton(t, -.46-.05*k, -.02, c)
    s.caja(t, -.38, .0, .11, .11, .04, 'negro', .006); s.estampa(t, 'asfa', -.38, .0, .095, .095, sale=.0415); s.comun(2.6 if ay is not None and s.xd < 0 else 1.9)
    s.asiento(s.xd, s.ye+.02, s.ze-.78, 'clasico')
    if ay is not None: s.asiento(ay, s.ye+.05, s.ze-.80, 'clasico'); s.telefono(s.tablero(ay, e0-.12), .22, 0)
def americana(s):
    """diesel de origen americano: columna de mandos a la izquierda del maquinista, con tres manivelas, y tablero de relojes delante"""
    f = s.f; e0 = s.ye-.52; zc, zd = f['zc'], f['zd']; ay = f.get('ayudante'); pl = s.mesa([(-.5, e0), (.5, e0)], [(-.5, e0-.16), (.5, e0-.16)], zd, zc, 24, ayudante=ay); C = _reparte(pl, s.xd); h = C.alto; r = min(.060, h*.33); m = lambda u: u+(C.o.x-s.xd); s.estampa(C, 'luces', m(.0), h*.10, .26, .028)
    s.esfera(C, 'vel', m(.02), h*.56, r*1.2, nodo='Aguja_Velocidad', aro='acero'); [s.esfera(C, n, m(u), h*.57, r*.95, q, nd, 'acero') for u, n, q, nd in ((.18, 'm0', .4, 'Aguja_Freno'), (.31, 'm1', .7, None), (-.15, 'm3', 0, None)) if abs(m(u)) < C.ancho/2-.07]
    zt = max(zd+.16, s.ze-.42); x0, x1 = s.xd+.38, s.xd+.70; y0, y1 = s.ye-.50, s.ye+.02; sg = 1; s.P.prism([(y0, s.z0), (y1, s.z0), (y1, zt-.10), (y0+.10, zt), (y0, zt)], 'x', x0, x1, 'mueble', .008); cara = Plano((x0, y0+.02, zt-.42), (x0, y1-.02, zt-.42), .4, 0); cara.u, cara.v, cara.n = Y.copy(), Z.copy(), -X
    for k, (nd, zz, lg, a, b, col) in enumerate((('Inversor', .30, .13, -35, 35, 'hierro'), ('Mando_Traccion', .20, .21, -40, 40, 'negro'), ('Freno_Dinamico', .10, .17, -40, 40, 'amarillo'))):          # las tres manivelas salen hacia el maquinista y barren en horizontal
        p = V((x0+.03, (y0+y1)/2-.03, zt-.42+zz)); s.P.box((x0-.006, p.y-.17, p.z-.016), (x0+.01, p.y+.17, p.z+.016), 'negro', .002); Q = Pieza(); Q.box((-.008, 0, -.006), (.008, lg-.02, .006), 'acero', .002); Q.lathe((0, lg-.03, 0), Y, [(.008, 0), (.018, .01), (.022, .03), (.016, .05), (0, .055)], 12, col); o = s.t.objeto(Q, nd, s.raiz, base(p, Y, -X, Z)); anima(o, nd+'_mover', (0, 0, 1), a, b); s.nodos.append(nd)
    tp = Plano((x0, 0, 0), (x1, 0, 0), .1, 90); a, b = V((0, y1, zt-.10)), V((0, y0+.10, zt)); tp.u = -X; tp.v = (b-a).normalized(); tp.n = tp.u.cross(tp.v); tp.n = -tp.n if tp.n.z < 0 else tp.n; tp.o = V(((x0+x1)/2, (a.y+b.y)/2, (a.z+b.z)/2)); s.estampa(tp, 'cinta', 0, .06, .26, .06); [s.llave(tp, -.12+.04*k, -.01) for k in range(7)]; [s.boton(tp, -.12+.05*k, -.08, c) for k, c in enumerate(('verde', 'rojo', 'negro', 'amarillo', 'negro'))]
    for nd, x, z, lg, col in (('Mando_Freno', x0+.10, zt+.0, .20, 'laton'), ('Freno_Loco', x0+.22, zt-.0, .15, 'laton')):          # valvulas de freno del tren y de la maquina
        y = y0+.06; s.P.lathe((x, y, z), Z, [(.042, 0), (.042, .02), (.03, .03), (.03, .07), (.036, .08), (0, .09)], 16, 'hierro'); Q = Pieza(); Q.cyl((0, 0, -.01), (0, 0, .02), .015, 10, 'acero'); Q.tube([(0, 0, .012), (0, lg, .02)], .008, 8, col); Q.lathe((0, lg-.03, .019), Y, [(.008, 0), (.014, .01), (.015, .05), (0, .06)], 10, 'negro'); o = s.t.objeto(Q, nd, s.raiz, base((x, y, z+.09), X, Y, Z)); anima(o, nd+'_mover', (0, 0, 1), 50, -60); s.nodos.append(nd)
    t = s.tablero(s.xd, e0-.08); s.palanca('Bocina', t.M(.20, 0), .05, -20, 20, 'rojo'); s.seta(t, .30, .0); s.caja(t, -.18, .0, .10, .10, .04, 'negro', .006); s.estampa(t, 'asfa', -.18, 0, .088, .088, sale=.0415); s.comun(-.5 if ay is None else 2.8)
    s.asiento(s.xd, s.ye+.02, s.ze-.78, 'clasico')
    if ay is not None: s.asiento(ay, s.ye+.05, s.ze-.80, 'clasico')
def caseta(s):
    """locomotora de maniobras 303: armario central con el tablero inclinado y mandos junto a la ventana. Referencia: foto de fabrica publicada en Derby Sulzers"""
    c, P, f = s.c, s.P, s.f; y0 = c.yf+.01; z0 = s.z0; P.losa(Polygon([(-.62, y0), (.62, y0), (.62, y0+.42), (.42, y0+.58), (-.42, y0+.58), (-.62, y0+.42)]), z0, z0+1.12, 'mueble'); P.losa(Polygon([(-.65, y0), (.65, y0), (.65, y0+.44), (.43, y0+.61), (-.43, y0+.61), (-.65, y0+.44)]), z0+1.12, z0+1.15, 'mesa')
    zt = min(c.zt-.04, z0+2.15); P.loft([[V((a*w, y0+b*g, z)) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for w, g, z in ((.34, .34, z0+1.15), (.30, .26, z0+1.55), (.20, .22, zt-.15), (.36, .30, zt))], 'mueble')                 # conducto que sube al techo
    pl = Plano((.30, y0+.56, z0+1.16), (-.30, y0+.56, z0+1.16), .30, 42); P.loft([[pl(a, b, 0) for a, b in ((-.30, 0), (.30, 0), (.24, pl.alto), (-.24, pl.alto))], [V((x, y0+.12, z)) for x, z in ((.30, z0+1.15), (-.30, z0+1.15), (-.24, z0+1.47), (.24, z0+1.47))]], 'consola'); h = pl.alto
    s.esfera(pl, 'vel', 0, h*.30, .072, nodo='Aguja_Velocidad', aro='acero'); [s.esfera(pl, n, u, v*h, .045, q, aro='acero') for u, v, n, q in ((-.18, .22, 'm3', 0), (.18, .22, 'm4', 0), (-.17, .55, 'm6', .6), (.17, .55, 'm1', .7))]; [s.boton(pl, -.06+.04*k, h*(.62+.1*j), col) for k in range(4) for j, col in enumerate(('negro', 'verde', 'rojo'))]; s.esfera(pl, 'm7', 0, h*.93, .05, .3, aro='laton')
    x0 = -s.c.lado(y0+.3, z0+.8, 1).x+.01; P.box((x0, y0, z0), (-.66, y0+.40, z0+.88), 'mueble', .006); P.box((x0, y0, z0+.88), (-.64, y0+.43, z0+.905), 'mesa', .004); s.zd = z0+.905; t = s.tablero(-.92, y0+.24)
    for u, nd, a, b, lg in ((-.18, 'Mando_Traccion', -40, 40, .22), (-.06, 'Inversor', -30, 30, .17)): P.cyl(t(u-.03, 0, .035), t(u+.03, 0, .035), .05, 14, 'hierro'); s.palanca(nd, t.M(u, 0, .035), lg, a, b)
    P.lathe(t(.13, .0), Z, [(.05, 0), (.05, .02), (.035, .03), (.035, .10), (0, .11)], 16, 'laton'); s.palanca('Mando_Freno', base(t(.13, 0, .10), X, Z.cross(X), Z), .16, -55, 55, 'negro'); s.esfera(Plano((-1.06, y0+.02, z0+1.0), (-1.22, y0+.02, z0+1.0), .12, 0), 'm0', 0, .07, .05, nodo='Aguja_Freno', aro='laton')
    for x in (.42, -.42):
        for zz in (z0+.35, z0+.8): P.box((x-.05, y0+.585 if abs(x) < .4 else y0+.50, zz-.03), (x+.0, y0+.595 if abs(x) < .4 else y0+.60, zz+.03), 'hierro', .003)
    P.tube([(-.95, y0+.04, zt-.02), (.95, y0+.04, zt-.02)], .012, 8, 'cobre'); P.tube([(-.95, y0+.04, zt-.02), (-.95, y0+.10, zt-.10), (-.95, y0+.10, zt-.22)], .008, 8, 'hierro', bend=.03); s.asiento(s.xd, s.ye+.18, z0+.72, 'banqueta')
def vapor(s):
    """puesto de una locomotora de vapor de fueloil: trasera de la caldera con hogar, niveles, regulador, cambio de marcha y freno"""
    c, P, f = s.c, s.P, s.f; z0 = s.z0; yc = f['caldera_y']; g = f.get('caldera_g', .22); w = f.get('caldera_w', .74); za = min(c.zt+f.get('comba', .3)-.16, f['caldera_z']); sg = -1 if s.xd < 0 else 1
    perfil = lambda k: [(w*k, z0+.0)]+[(w*k*cos(t)**.8 if cos(t) > 0 else 0, za-w*1.02+w*1.02*k*sin(t)) for t in [pi/2*i/9 for i in range(10)]]; per = lambda k: perfil(k)+[(-x, z) for x, z in perfil(k)[::-1]]; rg = [[V((x, y, z)) for x, z in per(k)] for y, k in ((c.yf-.05, 1), (yc+g-.07, 1), (yc+g-.02, .972), (yc+g, .925))]; P.loft(rg, 'caldera'); y = yc+g
    for x in (-.52, -.26, 0, .26, .52):                                                           # virotillos
        for zz in (z0+.30, z0+.95, z0+1.18, z0+1.62): P.bolt((x, y, zz), Y, .014, 'hierro')
    # hogar: marco, puerta y quemador de fuel
    zh = z0+.62; P.lathe((0, y-.01, zh), Y, [(.27, 0), (.27, .03), (.235, .045), (.215, .045), (.215, .01)], 26, 'hierro', False); P.cara([(.215*cos(2*pi*k/26), y+.004, zh+.215*sin(2*pi*k/26)) for k in range(26)], 'fuego', Y); Q = Pieza(); Q.lathe((-.24, .0, 0), Y, [(.232, 0), (.232, .02), (.20, .032), (.06, .036), (0, .036)], 24, 'hierro'); Q.box((-.47, .03, -.02), (.02, .042, .02), 'hierro', .003); Q.cyl((0, .015, -.12), (0, .015, .12), .016, 10, 'hierro'); Q.lathe((-.24, .034, 0), Y, [(.045, 0), (.04, .01), (0, .012)], 14, 'laton'); Q.tube([(-.40, .04, .05), (-.40, .085, .05), (-.40, .085, -.05), (-.40, .04, -.05)], .008, 8, 'acero', bend=.02)
    o = s.t.objeto(Q, 'Puerta_Hogar', s.raiz, base((.25, y+.035, zh), X, Y, Z)); anima(o, 'Puerta_Hogar_mover', (0, 0, 1), 0, -105); s.nodos.append('Puerta_Hogar')
    # regulador: palanca larga por arriba, hacia el lado del maquinista
    zr = min(za-.30, z0+1.62); P.lathe((0, y-.01, zr), Y, [(.075, 0), (.075, .02), (.05, .03), (.05, .07), (.03, .08), (.03, .12), (0, .12)], 18, 'laton'); Q = Pieza(); L = .74; Q.cyl((0, -.01, 0), (0, .035, 0), .032, 14, 'acero'); Q.viga((0, .015, 0), (sg*L, .03, 0), .036, .014, Y, 'acero', .003); Q.lathe((sg*(L-.02), .03, 0), V((sg, 0, 0)), [(.010, 0), (.017, .02), (.018, .10), (.012, .13), (0, .135)], 12, 'madera'); o = s.t.objeto(Q, 'Regulador', s.raiz, base((0, y+.10, zr), X, Y, Z)); anima(o, 'Regulador_mover', (0, 1, 0), 28*sg, -22*sg); s.nodos.append('Regulador')
    # manometros en una repisa
    zm = min(za-.05, zr+.30); ph = Plano((.40, y+.06, zm-.07), (-.40, y+.06, zm-.07), .14, 0); ph.n = Y.copy(); ph.u = -X; ph.v = Z.copy(); P.box((-.42, y-.02, zm-.075), (.42, y+.05, zm+.075), 'caldera', .008)
    for u, n, q, nd, r in ((-.30, 'm2', 0, None, .055), (-.12, 'm0', .5, 'Aguja_Caldera', .072), (.08, 'm1', .5, 'Aguja_Freno', .062), (.26, 'm7', .3, None, .055)): s.esfera(ph, n, u, .07, r, q, nd, 'laton')
    for x in (.34, -.40):                                                                        # tubos de nivel del agua, con su grifo
        zz = z0+1.32; P.cyl((x, y+.06, zz-.15), (x, y+.06, zz+.15), .010, 8, 'blanco'); s.estampa(_fr(x-.045, y+.012, zz), 'nivel', 0, 0, .035, .26); [P.box((x-.02, y-.005, zz+q-.02), (x+.02, y+.085, zz+q+.02), 'laton', .005) for q in (-.17, .17)]; s.volantito((x, y+.07, zz-.17), Y, .022); s.volantito((x, y+.07, zz+.17), Y, .022)
    # valvulas y tuberias de cobre
    for x, zz, r in ((-.62, z0+1.42, .042), (.60, z0+1.46, .042), (.58, z0+1.18, .034), (-.60, z0+1.12, .034), (.16, zr+.13, .030), (-.18, zr+.13, .030), (.50, z0+.88, .038), (-.52, z0+.86, .038), (.36, z0+.98, .028)): s.volantito((x, y-.01, zz), Y, r, 'rojo' if r > .035 else 'laton')
    for x0, z1, x1, z2, r in ((-.62, z0+1.40, -.66, z0+.10, .016), (.60, z0+1.44, .66, z0+.10, .016), (.58, z0+1.16, .56, z0+.06, .012), (-.60, z0+1.10, -.57, z0+.06, .012), (-.30, zm-.07, -.68, z0+1.0, .007), (.26, zm-.07, .69, z0+1.1, .007), (.08, zm-.07, .50, z0+.9, .007), (.50, z0+.86, .40, z0+.05, .014), (-.52, z0+.84, -.44, z0+.05, .014)): P.tube([(x0, y+.03, z1), (x0, y+.045, z1-.08), (x1, y+.045, z1-.20), (x1, y+.045, z2+.08), (x1, y+.02, z2)], r, 8, 'cobre', bend=.05)
    P.tube([(-.66, y-.10, za-.02), (-.40, y+.02, za+.02), (.40, y+.02, za+.02), (.66, y-.10, za-.02)], .02, 8, 'cobre', bend=.08); P.tube([(.05*sg, y+.10, c.zt+.05), (s.xd*.72, y+.30, c.zt+.04), (s.xd*.72, y+.30, c.zt-.18)], .004, 6, 'laton', bend=.03); P.lathe((s.xd*.72, y+.30, c.zt-.24), Z, [(0, 0), (.016, .01), (.016, .05), (0, .06)], 10, 'madera')
    # cambio de marcha: columna con volante, delante del maquinista
    xi, yi = sg*(w+.20), y+.10; xi = max(-c.xw+.27, min(c.xw-.27, xi)); zi = z0+.98; P.loft([[V((xi+a*k, yi+b*k, z)) for a, b in ((-.10, -.12), (.10, -.12), (.10, .12), (-.10, .12))] for z, k in ((z0, 1.15), (z0+.05, 1), (zi-.18, .8), (zi+.05, .75))], 'caldera'); P.box((xi-.055, yi-.13, zi+.05), (xi+.055, yi+.10, zi+.085), 'laton', .006); s.giratorio('Inversor', base((xi, yi+.17, zi-.02), -X, Z, Y), .20, 0, -720, 'acero', 4, True, .012)
    # freno: columna con dos valvulas de maneta, y registrador de velocidad
    xf = sg*(c.xw-.17); yf = y+.52; P.cyl((xf, yf, z0), (xf, yf, z0+1.0), .024, 10, 'cobre'); P.cyl((xf-sg*.07, yf, z0), (xf-sg*.07, yf, z0+.9), .014, 8, 'cobre'); P.lathe((xf, yf, z0+.98), Z, [(.03, 0), (.055, .02), (.055, .07), (.04, .09), (.04, .13), (0, .14)], 16, 'laton'); Q = Pieza(); Q.cyl((0, 0, -.01), (0, 0, .025), .017, 12, 'acero'); Q.tube([(0, 0, .015), (0, .20, .03)], .009, 8, 'laton'); Q.lathe((0, .16, .027), Y, [(.009, 0), (.015, .015), (.016, .06), (0, .075)], 12, 'madera'); o = s.t.objeto(Q, 'Mando_Freno', s.raiz, base((xf, yf, z0+1.12), X, Y, Z)); anima(o, 'Mando_Freno_mover', (0, 0, 1), sg*10-50, sg*10+60); s.nodos.append('Mando_Freno')
    yv = min(w_.lo.y for w_ in c.ven if abs(w_.n.x) > .7)-.02; zv = z0+1.22; xv = sg*(c.xw-.13); rv = Plano((xv+.09, y+.20, zv-.10), (xv-.09, y+.20, zv-.10), .2, 0); rv.n = V((-sg*.35, .94, 0)).normalized(); rv.u = Z.cross(rv.n)*-1; rv.v = Z.copy(); rv.u = -rv.u if rv.u.cross(rv.v).dot(rv.n) < 0 else rv.u; s.caja(rv, 0, .11, .19, .21, .02, 'negro', .012, .09); s.caja(rv, 0, -.03, .10, .06, .01, 'laton', .004, .05); m = Plano((0, 0, 0), (-1, 0, 0), .1, 0); m.o, m.u, m.v, m.n = rv(0, .11, .021), rv.u, rv.v, rv.n; s.esfera(m, 'vel', 0, 0, .075, nodo='Aguja_Velocidad', aro='laton'); P.cyl(rv(0, -.05, -.02), (xv, y+.18, z0), .016, 8, 'hierro')
    # asientos
    ya = min(c.yb-.24, s.ye+.05); [s.asiento(x_, ya, s.ze-.80, 'madera') for x_ in (s.xd, -s.xd)]
    for t in (1, -1):                                                                         # reposabrazos en las ventanillas y barra de la entrada
        for v in c.ven:
            if v.n.x*t > .7 and v.hi.y > s.ye-.5: P.box((t*(c.xw-.10), max(v.lo.y+.02, y+.38), v.lo.z-.045), (t*(c.xw-.01), v.hi.y-.02, v.lo.z-.012), 'madera', .008)
        P.tube([(t*(c.xw-.04), c.yb-.05, z0+.25), (t*(c.xw-.07), c.yb-.05, z0+.32), (t*(c.xw-.07), c.yb-.05, z0+1.15), (t*(c.xw-.04), c.yb-.05, z0+1.22)], .014, 8, 'acero', bend=.03)
    P.box((-.45, y+.02, z0), (.45, y+.06, z0+.05), 'hierro', .004)
def _fr(x, y, z): p = Plano((x+.1, y, z), (x-.1, y, z), .1, 0); p.n = Y.copy(); p.u = -X; p.v = Z.copy(); return p
FAMILIAS = {'moderna': moderna, 'alta': alta, 'clasica': clasica, 'americana': americana, 'caseta': caseta, 'vapor': vapor}
