"""Constructor de turismos. La carroceria sale de unas pocas curvas por coche (perfil, cintura, planta y techo); las luces, la parrilla y las juntas se pegan encima siguiendo su forma.
t = metros desde el morro hacia atras; x = desde el eje; z = desde el suelo. En el modelo el morro mira a -y y el origen esta en el centro, entre los dos ejes, a ras de suelo."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from ciu import *
from mathutils.bvhtree import BVHTree
from scipy.interpolate import PchipInterpolator as _P
NEG, PLA, GOM, CRO, LUZ = '#0b0c0d', '#1d1f21', '#17181a', '#c9cdd0', '#dfe6ea'; ROJ, AMB = '#a3101a', '#d9801c'
LISOS['M_Pintura'] = ((.5, .5, .5), .22, 1); LISOS['M_Plastico'] = ((.012, .013, .014), .42, 1); LISOS['M_Faro'] = ((.80, .84, .88), .08, 1); LISOS['M_Piloto'] = ((.45, .008, .012), .10, 1)
def curva(p):
    """curva suave por puntos (t, valor), sin ondas de mas"""
    a = sorted(p); f = _P([q[0] for q in a], [q[1] for q in a]); lo, hi = a[0][0], a[-1][0]; return lambda t: float(f(min(hi, max(lo, t))))
class Coche:
    """C: L, W, H, eje1 (t del eje delantero), bat (batalla), rr (radio de rueda), bajo (altura del faldon), capo [(t, z)] del morro al parabrisas, cintura [(t, z)], cola [(t, z)] de la luneta a la zaga (vacia si no hay maletero),
    morro [(z, t)] y zaga [(z, t)] (perfil de los extremos), arco (cuanto se redondea la planta delante y detras), techo: lb0 y lb1 (parabrisas: t abajo y arriba), lt0 y lt1 (luneta: t arriba y abajo), wt (semiancho del techo / W), zt [(t, z)]"""
    def __init__(s, g, C):
        s.g, s.C = g, C; s.M = g.pieza('Vehiculo'); s.B = g.pieza('Pintura'); s.V = g.pieza('Cristales'); s.lv = g.lv; s.L, s.W, s.H = C['L'], C['W']/2, C['H']; s.y0 = C['eje1']+C['bat']/2; s.zc = curva(C['cintura']); s.zcapo = curva(C['capo']); s.mo = curva(C['morro']); s.za = curva(C['zaga']); s.a0, s.a1 = C.get('arco', (.30, .22)); s.R = C['rr']+C.get('hueco', .055); s.zz = C['bajo']; s.B.ang = C.get('ang', 32); s.V.ang = 50; s.ex = C.get('ex', 2.5)
        s.zm = lambda t: s.zz+(s.zc(t)-s.zz)*C.get('pliegue', .62)
    def he(s, u): u = min(1, abs(u)); return 1-(1-u**s.ex)**(1/s.ex)      # planta del morro: recta en el centro y curva hasta ponerse de lado
    def p(s, x, t, z): return V((x, t-s.y0, z))
    # semiancho de la carroceria a la altura z, en la estacion t
    def ancho(s, t, z):
        c, C = s.zc(t), s.C; k = (z-s.zz)/max(.05, c-s.zz); f = 1-.055*(1-min(1, k/.28))**2 if k < .28 else 1-.018*((k-.28)/.34 if k < .62 else 1) if k < .62 else .982-C.get('hombro', .045)*((k-.62)/.38)**1.6
        e = C.get('punta', (.93, .93)); u = t/s.L; q = 1-(1-e[0])*max(0, 1-u/.20)**1.8-(1-e[1])*max(0, (u-.80)/.20)**1.8; a = 0
        for tc in (C['eje1'], C['eje1']+C['bat']): d = abs(t-tc)/(s.R*1.55); a = max(a, C.get('aletas', .012)*max(0, 1-d*d)*(1-abs(k-.45)))
        return s.W*(f*q+a)
    def fondo(s, t):
        z = s.zz
        for tc in (s.C['eje1'], s.C['eje1']+s.C['bat']):
            if abs(t-tc) < s.R: z = max(z, s.C['rr']+math.sqrt(max(0, s.R**2-(t-tc)**2)))
        return z
    def delante(s, x, z): u = min(1, abs(x)/(s.ancho(s.a0, z))); return s.mo(z)+s.a0*s.he(u)        # t de la cara delantera
    def detras(s, x, z): u = min(1, abs(x)/(s.ancho(s.L-s.a1, z))); return s.L-s.za(z)-s.a1*s.he(u)
    def carroceria(s):
        C, B, lv = s.C, s.B, s.lv; ta, tb = s.a0, s.L-s.a1; e = (C['eje1'], C['eje1']+C['bat']); m = (9, 5, 4)[lv]; R = s.R; est = {ta+.0, tb}; [est.update(tc+R*cos(pi*i/m)*.9995 for i in range(m+1)) for tc in e]; est.update(tc+k*(R+.014) for tc in e for k in (-1, 1)); est.update((e[0]+e[1])/2+k*(C['bat']/2-R)*.5 for k in ((-1, 0, 1) if lv < 2 else (0,))); est.update(q for q in (C['lb0'], C['lt1']) if ta < q < tb); est = sorted(t for t in est if ta <= t <= tb); est = [t for i, t in enumerate(est) if i == 0 or t-est[i-1] > .012]
        ks = (0, .14, .30, .5, .62, .84, 1) if lv == 0 else (0, .28, .62, 1) if lv == 1 else (0, .62, 1)
        def col(t):
            f = s.fondo(t); c = s.zc(t); mm = s.zz+(c-s.zz)*.62; r = []
            for k in ks: z = s.zz+(c-s.zz)*k; z = z if f <= s.zz+1e-6 else (f+(max(mm, f+.03)-f)*k/.62 if k <= .62 and f < mm else max(z, f+.004*k)); r.append(z)
            return r
        S = [[(s.ancho(t, z), t, z) for z in col(t)] for t in est]; S[0] = [(x, s.mo(z)+s.a0, z) for x, _, z in S[0]]; S[-1] = [(x, s.L-s.za(z)-s.a1, z) for x, _, z in S[-1]]; B.n += 1; nk = len(ks)
        N = (14, 8, 4)[lv]; xs = [sin(pi/2*(-1+2*i/N)) if lv < 2 else (-1+2*i/N) for i in range(N+1)]; zd, zt_ = [q[2] for q in S[0]], [q[2] for q in S[-1]]
        D = [[s.p(x*s.ancho(ta, z), s.mo(z)+s.a0*s.he(x), z) for x in xs] for z in zd]; T = [[s.p(x*s.ancho(tb, z), s.L-s.za(z)-s.a1*s.he(x), z) for x in xs] for z in zt_]
        for a, b in zip(D, D[1:]): [B.cara(q, 'M_Pintura', nuevo=False) for i in range(N) for q in ([a[i], a[i+1], b[i+1]], [a[i], b[i+1], b[i]])]
        for a, b in zip(T, T[1:]): [B.cara(q, 'M_Pintura', nuevo=False) for i in range(N) for q in ([a[i+1], a[i], b[i]], [a[i+1], b[i], b[i+1]])]
        for a, b in zip(S, S[1:]):
            for i in range(nk-1):
                for sg in (1, -1): q = [s.p(sg*x, t, z) for x, t, z in (a[i], b[i], b[i+1], a[i+1])]; q = q if sg > 0 else q[::-1]; [B.cara(r, 'M_Pintura', nuevo=False) for r in ([q[0], q[1], q[2]], [q[0], q[2], q[3]]) if (r[1]-r[0]).cross(r[2]-r[0]).length > 1e-6]
        # capo y maletero: del borde de la aleta al centro, un poco abombados
        def tapa(ts, zf, d0, d1, sg):
            Q = []
            for i, t in enumerate(ts):
                k = d0(t); c = s.zc(t); w = s.ancho(min(max(t, ta), tb), c); fila = []
                for x in xs: a = abs(x); z = c+(zf(t)-c)*(1-a**2.4); tt = t-sg*k*(1-s.he(a)); fila.append(s.p(x*w, tt, z))
                Q.append(fila)
            return Q
        n = (6, 4, 2)[lv]; ts = [ta+(C['lb0']+.02-ta)*i/n for i in range(n+1)]; z0 = s.zc(ta)
        k0 = lambda t: (s.a0-(s.mo(z0)*0))*(1-(t-ta)/(C['lb0']-ta))**1.0+C.get('arco_luna', .10)*((t-ta)/(C['lb0']-ta)); Q = tapa(ts, lambda t: max(s.zcapo(t), s.zc(t)-.02), k0, None, 1); Q[0] = [s.p(x*s.ancho(ta, z0), s.mo(z0)+s.a0*s.he(x), z0) for x in xs]; B.n += 1; s.Q0 = Q
        for a, b in zip(Q, Q[1:]): [B.cara(q, 'M_Pintura', nuevo=False) for i in range(N) for q in ([a[i], a[i+1], b[i+1]], [a[i], b[i+1], b[i]])]
        zt = curva(C['cola']) if C.get('cola') else None
        if zt:
            n = (4, 2, 1)[lv]; ts = [C['lt1']-.02+(tb-C['lt1']+.02)*i/n for i in range(n+1)]; z1 = s.zc(tb); k1 = lambda t: s.a1*((t-C['lt1'])/(tb-C['lt1'])) if t > C['lt1'] else 0; Q = tapa(ts, zt, k1, None, -1); Q[-1] = [s.p(x*s.ancho(tb, z1), s.L-s.za(z1)-s.a1*s.he(x), z1) for x in xs]; B.n += 1
            for a, b in zip(Q, Q[1:]): [B.cara(q, 'M_Pintura', nuevo=False) for i in range(N) for q in ([a[i], a[i+1], b[i+1]], [a[i], b[i+1], b[i]])]
        # bajos y pasos de rueda
        M = s.M; q = [s.p(s.ancho(t, s.zz)*.985, t, s.zz+.004) for t in (ta, tb)]; M.cara([s.p(-s.W*.8, s.mo(s.zz)+.12, s.zz+.01), s.p(-s.W*.9, s.L-s.a1, s.zz+.01), s.p(s.W*.9, s.L-s.a1, s.zz+.01), s.p(s.W*.8, s.mo(s.zz)+.12, s.zz+.01)], 'M_Plastico'); M.cara([s.p(-s.W*.8, s.mo(s.zz)+.12, s.zz+.02), s.p(-s.W*.9, s.L-s.a1, s.zz+.02), s.p(s.W*.9, s.L-s.a1, s.zz+.02), s.p(s.W*.8, s.mo(s.zz)+.12, s.zz+.02)][::-1], 'M_Plastico')
        for tc in e:
            for sg in (1, -1):
                A = [pi*i/m for i in range(m+1)]; o = [s.p(sg*s.ancho(tc+R*cos(a), C['rr']+R*sin(a))*.997, tc+R*cos(a), C['rr']+R*sin(a)) for a in A]; i_ = [V((sg*(s.W-.34), v.y, v.z)) for v in o]; M.n += 1
                for j in range(m): r = [o[j], o[j+1], i_[j+1], i_[j]]; M.cara(r if sg > 0 else r[::-1], 'M_Plastico', None, nuevo=False)
                c_ = i_+[s.p(sg*(s.W-.34), tc-R, s.zz), s.p(sg*(s.W-.34), tc+R, s.zz)]; M.poli(c_ if sg > 0 else c_[::-1], 'M_Plastico', None)
    def cabina(s):
        """parabrisas, techo, luneta y costados con sus ventanillas"""
        C, B, G, M, lv = s.C, s.B, s.V, s.M, s.lv; b0, b1, t0, t1 = C['lb0'], C['lb1'], C['lt0'], C['lt1']; zt = curva(C['zt']); wt = C['wt']*s.W; r = C.get('canto', .055); W0 = lambda t: s.ancho(t, s.zc(t)); wT = lambda t: wt*(1-C.get('estrecha', .10)*max(0, (t-b1)/(t0-b1))**2-.03*max(0, 1-(t-b1)/.5)**2); N = (14, 8, 4)[lv]; xs = [sin(pi/2*(-1+2*i/N)) if N > 2 else -1+2*i/N for i in range(N+1)]; al = C.get('arco_luna', .10); at = C.get('arco_techo', .05); comba = C.get('comba', .05)
        zr = lambda t: zt(t)-r*1.1                                 # altura del canto del techo
        def fila(k, a, b, ab, at_, sg):                             # fila del parabrisas (k de 0 abajo a 1 arriba)
            q = []
            for x in xs: w0, w1 = W0(a)*.985, wT(b)*.97; z0 = s.zc(a)-.01+(max(s.zcapo(a), s.zc(a))-s.zc(a))*(1-abs(x)**2.4) if sg > 0 else s.zc(a)+(s.zlun-s.zc(a))*(1-abs(x)**2.4); z1 = zt(b)-(zt(b)-zr(b))*abs(x)**3; h_ = (1-abs(x)**2.2)*comba*sin(pi*k); q.append(s.p(x*(w0+(w1-w0)*k+C.get('curva_lado', .02)*sin(pi*k)), a+(b-a)*k-sg*(ab*(1-k)+at_*k)*(1-abs(x)**2.2)-sg*h_*.5, z0+(z1-z0)*k+h_*.35))
            return q
        s.zlun = curva(C['cola'])(t1) if C.get('cola') else s.zc(t1); n = (4, 2, 1)[lv]; F = [fila(i/n, b0, b1, al, at, 1) for i in range(n+1)]; at2 = C.get('arco_tras', .05); K = [fila(i/n, t1, t0, C.get('arco_lun', .08), at2, -1) for i in range(n+1)]; s.F, s.K = F, K; G.n += 1
        for a, b in zip(F, F[1:]): [G.cara(q, 'M_Ventana', nuevo=False) for i in range(N) for q in ([a[i], a[i+1], b[i+1]], [a[i], b[i+1], b[i]])]
        G.n += 1
        for a, b in zip(K, K[1:]): [G.cara(q, 'M_Ventana', nuevo=False) for i in range(N) for q in ([a[i+1], a[i], b[i]], [a[i+1], b[i], b[i+1]])]
        TB = B if not C.get('techo_negro') else M; tm = ('M_Pintura',) if TB is B else ('M_Plastico', None); n = (6, 4, 2)[lv]; T = []; TB.n += 1                     # techo
        for i in range(n+1):
            k = i/n; t = b1+(t0-b1)*k; T.append([s.p(x*wT(t)*.97, t-at*(1-abs(x)**2.2)*(1-k)+at2*(1-abs(x)**2.2)*k, zt(t)-(zt(t)-zr(t))*abs(x)**3) for x in xs])
        T[0], T[-1] = F[-1], K[-1]
        for a, b in zip(T, T[1:]): [TB.cara(q, *tm, nuevo=False) for i in range(N) for q in ([a[i], a[i+1], b[i+1]], [a[i], b[i+1], b[i]])]
        # costado: abajo la cintura, arriba el canto del techo
        vs = C['vent']; us = sorted({0, 1, *[u for v in vs for u in v[:2]]}); us = [x for a, b in zip(us, us[1:]) for x in ([a+(b-a)*j/max(1, round((b-a)*(10 if lv == 0 else 5))) for j in range(max(1, round((b-a)*(10 if lv == 0 else 5))))] if lv < 2 else [a])]+[1]
        lado = lambda u, v: (lambda ta, tb_: (lambda t, x, z: (x, t, z))(ta+(tb_-ta)*v, W0(min(max(ta, b0), t1))*.985+(wT(tb_)*.97-W0(min(max(ta, b0), t1))*.985)*v+C.get('curva_lado', .02)*sin(pi*v), s.zc(ta)-.01*(1-v)+(zr(tb_)-s.zc(ta)+.01*(1-v))*v))(b0+(t1-b0)*u, b1+(t0-b1)*u)
        v0, v1 = C.get('marco', (.05, .91)); vv = [0, v0, (v0+v1)/2, v1, 1] if lv == 0 else [0, v0, v1, 1]; pil = {}
        for sg in (1, -1):
            for mm in (B, G, M): mm.n += 1
            for u0, u1 in zip(us, us[1:]):
                um = (u0+u1)/2; w = next((v for v in vs if v[0] < um < v[1]), None)
                for j in range(len(vv)-1):
                    a, b = vv[j], vv[j+1]; dentro = w is not None and v0-1e-6 <= a and b <= v1+1e-6; mat = (G, 'M_Ventana', None) if dentro else (M, 'M_Plastico', None) if (C.get('pilar_negro') and min(v[0] for v in vs) < um < C['pilar_negro'] and v0-1e-6 <= a and b <= v1+1e-6) else (TB, *tm, None)[:3] if a >= v1-1e-6 or (C.get('techo_negro') and um > .8) else (B, 'M_Pintura', None); mat = (mat[0], mat[1], mat[2] if len(mat) > 2 else None)
                    q = [s.p(sg*x, t, z) for x, t, z in (lado(u0, a), lado(u1, a), lado(u1, b), lado(u0, b))]; q = q if sg > 0 else q[::-1]; q = [c for i, c in enumerate(q) if (c-q[i-1]).length > 1e-4]
                    if len(q) > 2: [mat[0].cara(r, mat[1], mat[2], nuevo=False) for r in ([q[0], q[1], q[2]], [q[0], q[2], q[3]])[:len(q)-2]]
            if lv == 0 and C.get('junquillo', NEG):                  # moldura alrededor de las ventanillas
                P = lambda u, v: (lambda c: s.p(sg*(c[0]+.004), c[1], c[2]))(lado(u, v)); u0, u1 = min(v[0] for v in vs), max(v[1] for v in vs); [M.viga(P(a, vq), P(b, vq), .018, .012, 'metal', C.get('junquillo', NEG), (sg, 0, .3)) for vq in (v0, v1) for a, b in zip(us, us[1:]) if u0-1e-6 <= a and b <= u1+1e-6]
        s.lado = lado
    # ---- cosas pegadas ----
    def zona(s, donde, pts, mat, c=None, o=.006, esp=True):
        if mat == 'metal' and c in (NEG, PLA): mat, c = 'M_Plastico', None
        """poligono pegado a la cara de delante ('d'), a la de detras ('t') o al costado ('l'). pts: (x, z), o (t, z) en el costado"""
        M = s.M; pts = list(pts); fino = ((.09, .08), (.18, .3), (9, 9))[s.lv]; eje = V((1, 0, 0)) if donde == 'l' else V((0, -1 if donde == 'd' else 1, 0)); mejor = o+(.003, .010, .02)[s.lv]
        if not hasattr(s, 'arbol'): s.arbol = BVHTree.FromPolygons(s.B.v+s.V.v, s.B.f+[tuple(i+len(s.B.v) for i in f) for f in s.V.f])
        def pega(a, z, sg):
            """el punto de la chapa que hay detras, y un poco hacia fuera"""
            if donde == 'l': q = V((sg*3, a-s.y0, z)); d = V((-sg, 0, 0)); u = s.p(sg*s.ancho(a, z), a, z)
            else: q = V((sg*a, -9 if donde == 'd' else 9, z)); d = -eje; u = s.p(sg*a, s.delante(a, z) if donde == 'd' else s.detras(a, z), z)
            h = s.arbol.ray_cast(q, d)[0]; h = h if h is not None and (h-u).length < .14 else u; return h-d*mejor
        P = [w for v in s.parte(pts, fino[0]) for w in s.parte([(z, x) for x, z in v], fino[1])] if s.lv < 2 else [[(z, x) for x, z in pts]]
        for sg in ((1, -1) if esp else (1,)):
            M.n += 1; f = V((sg, 0, 0)) if donde == 'l' else eje
            for w in P:
                q = [pega(x, z, sg) for z, x in w]; n = sum((q[i-1].cross(q[i]) for i in range(len(q))), V((0, 0, 0))); q = q if n.dot(f) > 0 else q[::-1]
                for i in range(1, len(q)-1): (q[i]-q[0]).cross(q[i+1]-q[0]).length > 1e-8 and M.cara([q[0], q[i], q[i+1]], mat, c, nuevo=False)
    def parte(s, p, paso=.16):
        """corta el poligono en tiras verticales para que siga la curva del frente"""
        x0, x1 = min(q[0] for q in p), max(q[0] for q in p); n = max(1, math.ceil((x1-x0)/paso)); r = []
        for i in range(n):
            a, b = x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n; q = p
            for lim, sg in ((a, 1), (b, -1)):
                o = []
                for j in range(len(q)):
                    u, v = q[j-1], q[j]; du, dv = sg*(u[0]-lim), sg*(v[0]-lim)
                    if (du >= 0) != (dv >= 0): k = du/(du-dv); o.append((u[0]+(v[0]-u[0])*k, u[1]+(v[1]-u[1])*k))
                    if dv >= 0: o.append(v)
                q = [c for j, c in enumerate(o) if math.dist(c, o[j-1]) > 1e-4]
                if len(q) < 3: break
            if len(q) > 2: r.append(q)
        return r
    def linea(s, donde, pts, e=.007, c=NEG, o=.003):
        if s.lv == 2: return
        for (a0, z0), (a1, z1) in zip(pts, pts[1:]):
            n = max(1, round(math.dist((a0, z0), (a1, z1))/(.18 if s.lv == 0 else .5)))
            for i in range(n):
                p, q = (a0+(a1-a0)*i/n, z0+(z1-z0)*i/n), (a0+(a1-a0)*(i+1)/n, z0+(z1-z0)*(i+1)/n); L = math.dist(p, q) or 1; nx, nz = -(q[1]-p[1])/L*e/2, (q[0]-p[0])/L*e/2; s.zona(donde, [(p[0]-nx, p[1]-nz), (q[0]-nx, q[1]-nz), (q[0]+nx, q[1]+nz), (p[0]+nx, p[1]+nz)], 'metal', c, o)
    def rueda(s, n, x, t, giro):
        C = s.C; r = C['rr']; w = C.get('ancho_rueda', .215); g = s.g; M = g.pieza(n, tuple(s.p(x, t, r))); c = s.p(x, t, r); sg = 1 if x > 0 else -1; k = 26; rl = r*C.get('llanta', .70); d = (sg, 0, 0); o = c-V((sg*w/2, 0, 0)); M.ang = 40
        M.torno(o, d, [(rl*.9, .0), (r*.95, .0), (r, .025), (r, w-.025), (r*.95, w), (rl*1.03, w+.002), (rl, w-.012)], 'metal', GOM, k, tapas=False); M.torno(o, d, [(rl, w-.012), (rl*.96, w-.03), (rl*.93, w*.42), (0, w*.42)], 'metal', C.get('color_fondo', '#3a3d40'), k, tapas=False); M.torno(o, d, [(rl*.9, .001), (0, .0012)][::-1], 'M_Plastico', None, k, tapas=False)
        co, ne = C.get('color_llanta', '#b9bec2'), C.get('radios', 5); P = lambda a, q, h: c+V((sg*(h-w/2), q*cos(a), q*sin(a)))
        if s.lv == 2: M.torno(o+V((sg*(w-.03), 0, 0)), d, [(rl*.9, 0), (0, .012)], 'metal', co, k, tapas=False); return
        m = C.get('doble', False)
        for i in range(ne):
            for da in ((-.16, .16) if m else (0,)):
                a = 2*pi*i/ne+pi/2; e0, e1 = (.10, .075) if not m else (.10, .055); a0, a1 = a+da*.45, a+da*1.0; A = [P(a0-e0*1.8, rl*.2, w-.045), P(a0+e0*1.8, rl*.2, w-.045), P(a1+e1, rl*.97, w-.018), P(a1-e1, rl*.97, w-.018)]; Bq = [v-V((sg*.03, 0, 0)) for v in A]; q = A if (A[1]-A[0]).cross(A[2]-A[0]).x*sg > 0 else A[::-1]; M.cara(q, 'metal', co); [M.cara(z if ((z[1]-z[0]).cross(z[2]-z[0])).dot((z[0]+z[1])/2-(A[0]+A[1]+A[2]+A[3])/4) > 0 else z[::-1], 'metal', co) for z in ([A[1], A[2], Bq[2], Bq[1]], [A[3], A[0], Bq[0], Bq[3]])] if s.lv == 0 else None
        M.torno(o+V((sg*(w-.055), 0, 0)), d, [(rl*.24, 0), (rl*.22, .018), (rl*.1, .024), (0, .024)], 'metal', co, 14, tapas=False); M.torno(o+V((sg*(w-.02), 0, 0)), d, [(rl*1.0, -.004), (rl*1.0, .0), (rl*.93, -.004), (rl*.93, -.02)], 'metal', co, k, tapas=False)
    def ruedas(s): C = s.C; x = s.W-C.get('ancho_rueda', .215)/2-C.get('meter', .012); [s.rueda(n, sg*x, t, 0) for n, sg, t in (('Rueda_DD', 1, C['eje1']), ('Rueda_DI', -1, C['eje1']), ('Rueda_TD', 1, C['eje1']+C['bat']), ('Rueda_TI', -1, C['eje1']+C['bat']))]
    def espejos(s, u=.13, dz=.02, c=True):
        x, t, z = s.lado(u, 0); B, M = (s.B if c else s.M), s.M; mc = ('M_Pintura', None) if c else ('M_Plastico', None)
        for sg in (1, -1): P = lambda dx, dt, dz_: s.p(sg*(x+dx), t+dt, z+dz+dz_); A = [[P(dx, dt*k, h*k2+.075) for dt, h in ((-.055, -.055), (.05, -.06), (.055, .055), (-.02, .065))] for dx, k, k2 in ((.055, .8, .8), (.13, 1, 1), (.20, .75, .85))]; B.piel(A, *mc); M.piel([[P(dx, dt, h) for dt, h in ((-.03, -.01), (.03, -.01), (.03, .02), (-.03, .02))] for dx in (-.03, .10)], 'M_Plastico', None); s.lv < 2 and [M.cara(q if (q[1]-q[0]).cross(q[2]-q[0]).y > 0 else q[::-1], 'M_Ventana') for q in [[P(.07, .072, .03), P(.19, .066, .035), P(.185, .066, .12), P(.07, .072, .125)]]]
    def matricula(s, i, zd, zt, w=.52, h=.11):
        for don, z, sg in (('d', zd, -1), ('t', zt, 1)):
            if not z: continue
            t = s.delante(0, z)-.022 if don == 'd' else s.detras(0, z)+.022; q = [s.p(-sg*-w/2*1, t, z-h/2), s.p(-sg*w/2, t, z-h/2), s.p(-sg*w/2, t, z+h/2), s.p(sg*w/2, t, z+h/2)]; q = q if (q[1]-q[0]).cross(q[2]-q[0]).y*sg > 0 else [q[1], q[0], q[3], q[2]]; letra(s.M, q, f'mat{i}'); s.M.piel([[v+V((0, -sg*.004, 0)) for v in q], [v+V((0, -sg*.03, 0)) for v in q]], 'M_Plastico', None)
    def juntas(s, puertas, z0=None, capo=True):
        """rayas de las puertas (lista de t, con su inclinacion), tiradores y capo"""
        z0 = z0 or s.zz+.10
        for t, dt in puertas: s.linea('l', [(t, z0), (t, s.zz+(s.zc(t)-s.zz)*.55), (t+dt, s.zc(t+dt)-.012)])
        a, b = puertas[0][0], puertas[-1][0]; s.linea('l', [(a, z0), (b, z0)])
    def tirador(s, t, z, w=.20, c=None): s.lv < 2 and (s.zona('l', [(t-w/2-.01, z-.022), (t+w/2+.01, z-.022), (t+w/2+.01, z+.022), (t-w/2-.01, z+.022)], 'M_Plastico', None, .002), [(s.B if c is None else s.M).piel([[s.p(sg*(s.ancho(tt, z)+o), tt, z+dz) for o, dz in ((.004, -.014), (.026, -.012), (.026, .012), (.004, .014))] for tt in (t-w/2, t+w/2)], 'M_Pintura' if c is None else 'metal', c) for sg in (1, -1)])
    def faro(s, p, ceja=None, lentes=(), fondo=NEG):
        """faro delantero: carcasa oscura, lentes y firma de luz diurna"""
        s.zona('d', p, 'metal', fondo, .005); c = (sum(q[0] for q in p)/len(p), sum(q[1] for q in p)/len(p)); [s.zona('d', [(x+r*cos(a), z+r*.8*sin(a)) for a in np.linspace(0, 2*pi, (12, 7, 4)[s.lv], endpoint=False)], 'M_Faro', None, .011) for x, z, r in lentes]
        if ceja: s.raya('d', ceja, 'M_Faro', .016)
    def raya(s, donde, pts, mat, e=.016, o=.012, c=None):
        """tira de luz"""
        for a, b in zip(pts, pts[1:]):
            L = math.dist(a, b); nx, nz = -(b[1]-a[1])/L*e/2, (b[0]-a[0])/L*e/2; s.zona(donde, [(a[0]-nx, a[1]-nz), (b[0]-nx, b[1]-nz), (b[0]+nx, b[1]+nz), (a[0]+nx, a[1]+nz)], mat, c, o)
    def rejilla(s, p, c=NEG, filas=5, borde=None, fc='#3a3d40', o=.004):
        s.zona('d', p, 'metal', c, o, False); z0, z1 = min(q[1] for q in p), max(q[1] for q in p)
        if s.lv == 0:
            for i in range(1, filas):
                z = z0+(z1-z0)*i/filas; X = [a[0]+(b[0]-a[0])*(z-a[1])/(b[1]-a[1]) for a, b in zip(p, p[1:]+p[:1]) if (a[1] < z) != (b[1] < z)]
                if len(X) == 2: s.zona('d', [(min(X)+.01, z-.005), (max(X)-.01, z-.005), (max(X)-.01, z+.005), (min(X)+.01, z+.005)], 'metal', fc, o+.005, False)
        if borde and s.lv < 2: s.raya('d', p+p[:1], 'metal', .018, o+.007, borde) if 0 else [s.zona('d', [(a[0]-nx, a[1]-nz), (b[0]-nx, b[1]-nz), (b[0]+nx, b[1]+nz), (a[0]+nx, a[1]+nz)], 'metal', borde, o+.007, False) for a, b in zip(p, p[1:]+p[:1]) for L in [math.dist(a, b)] for nx, nz in [(-(b[1]-a[1])/L*.009, (b[0]-a[0])/L*.009)]]
    def plastico(s, z=.16, arcos=.05):
        """bajos y aletines de plastico negro, como en los todocaminos"""
        C = s.C; zz = s.zz; n = (12, 6, 3)[s.lv]; e = (C['eje1'], C['eje1']+C['bat'])
        s.zona('l', [(e[0]+s.R+.01, zz+.003), (e[1]-s.R-.01, zz+.003), (e[1]-s.R-.03, zz+z), (e[0]+s.R+.03, zz+z)], 'M_Plastico', None, .010)
        for tc in e:
            for i in range(n): a0, a1 = pi*i/n, pi*(i+1)/n; R0, R1 = s.R*1.0, s.R+arcos; s.zona('l', [(tc+R*cos(a), max(zz, C['rr']+R*sin(a)-(.0 if sin(a) > .02 else C['rr']-zz)*0)) for R, a in ((R0, a0), (R1, a0), (R1, a1), (R0, a1))], 'M_Plastico', None, .012)
        for don, f in (('d', s.delante), ('t', s.detras)): w = s.W*.90; s.zona(don, [(-w, zz+.003), (w, zz+.003), (w*1.0, zz+z*.95), (-w*1.0, zz+z*.95)], 'M_Plastico', None, .008, False)
    def barras(s, c=CRO):
        x = lambda t: s.C['wt']*s.W*.90; zt = curva(s.C['zt']); b, a = s.C['lb1']+.15, s.C['lt0']-.12; [s.M.tubo([s.p(sg*x(t), t, zt(t)+h) for t, h in ((b, .0), (b+.10, .045), ((a+b)/2, .055), (a-.1, .045), (a, .0))], .016, 'metal', c, 5) for sg in (1, -1)]
    def aleron(s, z=0, f=.16):
        q = [(x, k) for x in (-1, 1) for k in (0, 1)]; t = s.C['lt0']; zt = curva(s.C['zt'])(t); w = s.C['wt']*s.W*.86; P = lambda x, a, h: s.p(x*w, t+s.C.get('arco_tras', .05)*(1-abs(x)**2)+a, zt+h-.05*abs(x)**3); X = (-1, -.5, 0, .5, 1); s.B.piel([[P(x, -.04, .006), P(x, f, -.028+z), P(x, f, -.05+z), P(x, .02, -.05)] for x in X], 'M_Pintura')
def base(g, C): c = lin(C['color']); LISOS['M_Pintura'] = (tuple(c), .22, 1); return Coche(g, C)
