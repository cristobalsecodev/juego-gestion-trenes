"""Piezas de los vehiculos antiguos: ruedas de radios, aletas, radiadores, faros de lampara, capotas y cajas de madera.
El morro mira a -y y el suelo esta en z = 0."""
import importlib.util, os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); VEH = os.path.join(AQUI, '../../vehiculos/fuente'); sys.path[:0] = [os.path.join(AQUI, '../../comun')]; sys.path.append(VEH)
from coche import *; from coche import _P
_e = importlib.util.spec_from_file_location('vehiculos_hoy', os.path.join(VEH, 'modelo.py')); hoy = importlib.util.module_from_spec(_e); _e.loader.exec_module(hoy)
LATON, MAD, OSC, CUE, LONA = '#c2a04a', '#9a764e', '#5d4632', '#4a2c1e', '#2c2a27'
def pinta(c): LISOS['M_Pintura'] = (tuple(lin(c)), .25, 1)
def rueda(g, n, x, y, r, w=.10, ne=12, c='#b23a24', aro=None, blando=0., hondo=.04, cubo=.09, gorda=.05):
    """rueda de radios de madera. aro: color de la llanta de hierro o de la goma; blando: grosor del neumatico"""
    M = g.pieza(n, (x, y, r)); s = 1 if x > 0 else -1; d = V((s, 0, 0)); o = V((x-s*w/2, y, r)); h = blando or .018; k = (44, 26, 20)[g.lv]; R = r-h; P = lambda a, q, t: o+d*t+V((0, q*cos(a), q*sin(a)))
    if blando: M.torno(o, d, [(R, 0), (r-h*.3, .0), (r, w*.28), (r, w*.72), (r-h*.3, w), (R, w)], 'metal', aro or GOM, k, tapas=False)
    else: M.torno(o, d, [(R, 0), (r, 0), (r, w), (R, w)], 'metal', aro or '#55524e', k, tapas=False)
    if g.lv and r < .25: M.torno(o, d, [(R, w*.9), (R*.6, w*.8), (0, w*.9)], 'madera', c, k, tapas=False); M.torno(o, d, [(0, .01), (R, .01)], 'madera', c, k, tapas=False); return M
    f = gorda+.02; M.torno(o, d, [(R-f, w*.12), (R+.004, w*.12), (R+.004, w*.88), (R-f, w*.88), (R-f, w*.12)], 'madera', c, k, tapas=False)
    m = (ne, round(ne*.7), 5)[g.lv]
    for i in range(m): a = 2*pi*(i+.5)/m; M.viga(P(a, cubo*.8, w*.5+hondo*.4), P(a, R-f+.01, w*.5), gorda*(.8 if g.lv < 2 else 1.3), gorda*.7, 'madera', c, (s, 0, 0), bis=.008)
    M.torno(o, d, [(cubo, w*.5-cubo*.8), (cubo*1.15, w*.5), (cubo*.95, w*.5+cubo*.7), (cubo*.6, w*.5+cubo*1.15), (cubo*.6, w*.5+cubo*1.35), (0, w*.5+cubo*1.4)], 'metal', c if not blando else LATON, 14); return M
def disco(g, n, x, y, r, w=.15, c='#d8c9a0', tapa=CRO):
    """rueda de disco de chapa con tapacubos, de los anos 30 a los 50"""
    M = g.pieza(n, (x, y, r)); s = 1 if x > 0 else -1; o = V((x-s*w/2, y, r)); d = (s, 0, 0); k = 40 if g.lv == 0 else 26
    M.torno(o, d, [(r*.62, 0), (r*.93, 0), (r, w*.22), (r, w*.78), (r*.93, w), (r*.70, w), (r*.68, w-.012)], 'metal', GOM, k, tapas=False); M.torno(o, d, [(r*.68, w-.012), (r*.64, w-.035), (r*.50, w-.055), (r*.34, w-.02), (r*.30, w-.018)], 'metal', c, k, tapas=False); M.torno(o, d, [(r*.30, w-.02), (r*.28, w), (r*.16, w+.022), (0, w+.028)], 'metal', tapa, 22, tapas=False); M.torno(o, d, [(0, .001), (r*.64, 0)], 'M_Plastico', None, k, tapas=False)
    if g.lv == 0: [M.cil(o+V((s*(w-.045), r*.44*cos(a), r*.44*sin(a))), o+V((s*(w-.025), r*.44*cos(a), r*.44*sin(a))), .010, 'metal', '#77797a', n=6) for a in np.linspace(0, 2*pi, 6)[:5]]
def eje(M, y, r, t, c='#26282a'): M.cil((-t, y, r), (t, y, r), .035, 'metal', c, n=10); [M.lv < 2 and [M.viga((s*(t-.18), y-.42*k, r+.13-.05*i), (s*(t-.18), y+.42*k, r+.13-.05*i), .055, .022, 'metal', c) for i, k in enumerate((1, .75, .5))[:3 if M.lv == 0 else 1]] if False else None for s in (1, -1)]
def ballesta(M, x, y, z, L=.9, c='#26282a'):
    if M.lv == 0: [M.tubo([(x, y-L/2*k, z+.09*(1-0)-.03*i), (x, y, z-.03-.022*i), (x, y+L/2*k, z+.09-.03*i)], .018, 'metal', c, 5) for i, k in enumerate((1, .72, .45)[:3 if M.lv == 0 else 1])]
def aleta(B, x0, x1, P, e=.018, comba=.05, mat='M_Pintura', c=None):
    """guardabarros: una chapa combada que sigue los puntos P (y, z)"""
    P = [V((0, *p)) for p in P]; r = []; us = (0, .15, .5, .85, 1) if B.lv == 0 else (0, .5, 1) if B.lv == 1 else (0, 1)
    for i, p in enumerate(P): t = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized(); n = V((0, -t.z, t.y)); n = n if n.z >= 0 or abs(t.y) < .3 else -n; r.append([p+V((x0+(x1-x0)*u, 0, 0))+n*(comba*(1-(2*u-1)**2)) for u in us]+[p+V((x0+(x1-x0)*u, 0, 0))+n*(comba*(1-(2*u-1)**2)-e) for u in us[::-1]])
    B.piel(r, mat, c)
def arco(y, z, r, a0, a1, n): return [(y+r*cos(math.radians(a)), z+r*sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
def farol(M, p, r=.10, c=LATON, L=.16):
    """faro redondo que mira a -y"""
    p = V(p)
    if M.lv == 2: M.torno(p, (0, -1, 0), [(r*.4, -L*.8), (r, 0)], 'metal', c, 18, tapas=False); M.torno(p, (0, -1, 0), [(r, 0), (0, .02)], 'M_Faro', None, 18, tapas=False); return
    M.torno(p, (0, -1, 0), [(0, -L), (r*.55, -L*.85), (r*.95, -L*.25), (r*1.05, 0), (r*1.05, .015), (r*.92, .015)], 'metal', c, 22, tapas=False); M.torno(p, (0, -1, 0), [(r*.95, .008), (r*.5, .024), (0, .03)], 'M_Faro', None, 22, tapas=False)
def farolillo(M, p, c=LATON):
    """farol de aceite, en el costado"""
    p = V(p); M.caja(p-V((.05, .05, .08)), p+V((.05, .05, .08)), 'metal', c); M.torno(p+Z*.08, Z, [(.055, 0), (.03, .05), (.035, .07), (.012, .09)], 'metal', c, 10); M.torno(p-V((0, .05, 0)), (0, -1, 0), [(.036, 0), (.03, .012), (0, .014)], 'M_Faro', None, 12, tapas=False)
def seccion(w, z0, z1, h, n):
    """capo: recto abajo y redondo arriba"""
    return [(-w, z0), (w, z0)]+[(w*cos(a)**.6 if cos(a) > 0 else -w*(-cos(a))**.6 if cos(a) < -1e-9 else 0, z1-h+h*sin(a)) for a in np.linspace(0, pi, n)]
def capo(B, M, E, rejas=9, c=CRO, techo=True):
    """E: (y, w, z0, z1, h) del radiador al salpicadero"""
    n = (15, 7, 5)[B.lv]; B.piel([[(x, y, z) for x, z in seccion(w, z0, z1, h, n)] for y, w, z0, z1, h in E], 'M_Pintura')
    if B.lv: return
    a, b = E[0], E[-1]; F = lambda k: [a[i]+(b[i]-a[i])*k for i in range(5)]; M.viga((0, a[0], a[3]+.004), (0, b[0], b[3]+.004), .02, .012, 'metal', c)
    for s in (1, -1):
        M.viga((s*(a[1]+.004), a[0], a[3]-a[4]), (s*(b[1]+.004), b[0], b[3]-b[4]), .012, .016, 'metal', NEG, (0, 0, 1))
        for i in range(rejas): q = F(.22+.62*i/max(1, rejas-1)); M.viga((s*(q[1]+.006), q[0], q[2]+(q[3]-q[4]-q[2])*.22), (s*(q[1]+.006), q[0]+.02, q[2]+(q[3]-q[4]-q[2])*.82), .012, .035, 'metal', '#1b1c1e', (s, 0, 0))
def radiador(M, y, w, z0, z1, h=.10, c=LATON, barras=0, tapon=True):
    """marco de laton o cromo, panal oscuro y tapon"""
    n = (15, 7, 5)[M.lv]; q = seccion(w, z0, z1, h, n); i_ = seccion(w-.045, z0+.05, z1-.045, max(.03, h-.045), n); M.piel([[(x, y, z) for x, z in q], [(x, y-.07, z) for x, z in q], [(x*.985, y-.085, z) for x, z in q], [(x, y-.085, z) for x, z in i_], [(x, y-.06, z) for x, z in i_]], 'metal', c); M.poli([(x, y-.064, z) for x, z in i_], 'metal', '#17191a')
    if M.lv == 0:
        W = w-.045
        for k in range(1, barras or 12): x = -W+2*W*k/(barras or 12); M.viga((x, y-.07, z0+.05), (x, y-.07, z1-.05-(h*.5 if abs(x) > W*.75 else 0)), .010 if barras else .004, .014 if barras else .006, 'metal', c if barras else '#5a5c5e', (0, 1, 0))
        if not barras: [M.viga((-W, y-.071, z), (W, y-.071, z), .004, .006, 'metal', '#5a5c5e', (0, 1, 0)) for z in np.arange(z0+.08, z1-h, .045)]
    tapon and M.torno((0, y-.03, z1-.005), Z, [(.035, 0), (.035, .025), (.022, .03), (.012, .06), (0, .065)], 'metal', c, 12)
def planta(w, y0, y1, r0, r1, n, w0=None):
    """contorno de una cabina vista desde arriba. w0: semiancho delante"""
    w0 = w0 or w; P = []
    for cx, cy, a0, r in ((w-r1, y1-r1, 0, r1), (-w+r1, y1-r1, 90, r1), (-w0+r0, y0+r0, 180, r0), (w0-r0, y0+r0, 270, r0)): P += [(cx+r*cos(math.radians(a0+90*i/n)), cy+r*sin(math.radians(a0+90*i/n))) for i in range(n+1)]
    return P
def cuba(M, P, z0, z1, e=.05, mat='M_Pintura', c=None):
    """caja abierta por arriba, con sus paredes por dentro"""
    m = [(min(p[i] for p in P)+max(p[i] for p in P))/2 for i in (0, 1)]; w, d = (max(abs(p[i]-m[i]) for p in P) for i in (0, 1)); Q = [(m[0]+(p[0]-m[0])*(1-e/w), m[1]+(p[1]-m[1])*(1-e/d)) for p in P]
    M.piel([[(*p, z0) for p in P], [(*p, z1-.015) for p in P], [(p[0]*.6+q[0]*.4, p[1]*.6+q[1]*.4, z1) for p, q in zip(P, Q)], [(*q, z1-.01) for q in Q]], mat, c, tapas=False); return Q
def forro(M, Q, z0, z1, c=CUE, suelo=OSC):
    """las paredes por dentro y el suelo"""
    m = len(Q); M.n += 1; [M.cara([(*Q[(i+1) % m], z0), (*Q[i], z0), (*Q[i], z1-.01), (*Q[(i+1) % m], z1-.01)], 'metal', c, nuevo=False) for i in range(m)]; M.poli([(*q, z0) for q in Q], 'madera', suelo)
def asiento(M, w, y, z, c=CUE, h=.5, f=.46, rollo=True):
    """banco corrido de cuero, acolchado"""
    n = max(2, round(2*w/.13)) if M.lv == 0 else 1
    for i in range(n):
        a, b = -w+2*w*i/n, -w+2*w*(i+1)/n; k = .005 if M.lv == 0 else 0; S = lambda x, d: [(x, y-f, z+.02+d), (x, y-f-.01, z+.10+d), (x, y-f*.5, z+.15+d), (x, y-.02, z+.13+d), (x, y+.02, z+.16+d), (x, y+.10, z+h+d*.5), (x, y+.17, z+h), (x, y+.17, z)]
        M.piel([S(a, -k), S(a+(b-a)*.25, k), S(a+(b-a)*.75, k), S(b, -k)] if M.lv == 0 else [S(a, 0), S(b, 0)], 'metal', c)
    M.caja((-w+.02, y-f+.04, z-.28), (w-.02, y+.12, z+.03), 'madera', OSC)
def volante(M, x, y, z, r=.19, c=OSC):
    if M.lv == 2: return
    o = V((x, y, z)); u, v = V((1, 0, 0)), V((0, .42, .91)).normalized(); n = 20 if M.lv == 0 else 10; P = [o+u*r*cos(2*pi*i/n)+v*r*sin(2*pi*i/n) for i in range(n)]; M.tubo(P, .013, 'madera', c, 7, cierra=True); [M.viga(o, P[k], .018, .012, 'metal', LATON) for k in range(0, n, n//4)]; M.cil(o, o+V((0, -.42, -.28)), .02, 'metal', '#26282a', n=7)
def capota(M, w, y0, y1, z, zb, c=LONA, caida=.10, pos=None):
    """lona sobre arcos, con el fondo cerrado"""
    n = (9, 5, 3)[M.lv]; A = lambda y, k, zz: [(w*cos(a)*k, y, zz-.16+.16*sin(a)) for a in np.linspace(0, pi, n)]; ys = [(y0, 1, z-caida), (y0+(y1-y0)*.35, 1, z), (y0+(y1-y0)*.75, 1, z), (y1, .98, z-.05)]
    e = .02; M.piel([[(x, y, q) for x, y, q in A(y, k, zz)]+[(x*(1-e/w), y, q-e) for x, y, q in A(y, k, zz)[::-1]] for y, k, zz in ys], 'metal', c)
    M.cara([(-w*.98, y1+.14, zb), (w*.98, y1+.14, zb), (w*.98, y1, z-.21), (-w*.98, y1, z-.21)][::-1], 'metal', c); M.cara([(-w*.98, y1+.13, zb), (w*.98, y1+.13, zb), (w*.98, y1-.01, z-.21), (-w*.98, y1-.01, z-.21)], 'metal', c); M.cara([(-w*.98*cos(a), y1, z-.05-.16+.16*sin(a)) for a in np.linspace(0, pi, n)], 'metal', c); M.cara([(-w*.98*cos(a), y1-.012, z-.05-.16+.16*sin(a)) for a in np.linspace(0, pi, n)][::-1], 'metal', c)
    for s in (1, -1): [M.tubo([(s*w*.99, a, zb), (s*w*.985, b, z-.20-(caida if b < y0+.1 else 0))], .014, 'metal', '#1a1b1c', 6) for a, b in (pos or ((y0+.02, y0+.02), ((y0+y1)/2+.3, (y0+y1)/2-.1), ((y0+y1)/2+.3, y1-.05)))]
def panos(M, V_, P, z0, z1, k0, k1, huecos, c='M_Pintura', cc=None, zi=None):
    """banda de ventanillas de una cabina de caras planas. P: contorno (x, y); huecos: lista de (indice de lado, [(u0, u1)...]) en fracciones; el resto, montantes"""
    m = len(P); H = dict(huecos)
    for i in range(m):
        a, b = V((*P[i], 0)), V((*P[(i+1) % m], 0)); d = b-a; L = d.length
        if L < 1e-4: continue
        d /= L; n = V((d.y, -d.x, 0)); S = lambda u, z, o=0.: a*(1)+d*u+n*o+Z*z
        us = [0]
        for u0, u1 in H.get(i, []): us += [u0*L, u1*L]
        us.append(L)
        for j in range(0, len(us), 2):
            if us[j+1]-us[j] > 1e-3: M.cara([S(us[j], z0), S(us[j+1], z0), S(us[j+1], z1), S(us[j], z1)], c, cc)
        for u0, u1 in H.get(i, []):
            q0, q1, y0, y1 = u0*L, u1*L, z0+k0, z1-k1; f = -.025; M.cara([S(q0, z0), S(q1, z0), S(q1, y0), S(q0, y0)], c, cc); M.cara([S(q0, y1), S(q1, y1), S(q1, z1), S(q0, z1)], c, cc); V_.cara([S(q0, y0, f), S(q1, y0, f), S(q1, y1, f), S(q0, y1, f)], 'M_Ventana')
            if M.lv < 2:
                for r in ([S(q0, y0), S(q1, y0), S(q1, y0, f), S(q0, y0, f)], [S(q1, y0), S(q1, y1), S(q1, y1, f), S(q1, y0, f)], [S(q1, y1), S(q0, y1), S(q0, y1, f), S(q1, y1, f)], [S(q0, y1), S(q0, y0), S(q0, y0, f), S(q0, y1, f)]): M.cara(r, c, cc)
def matri(M, y, z, i, sg, x=0., w=.42, h=.10):
    """matricula de las de antes, con su placa"""
    q = [(x-w/2, y, z-h/2), (x+w/2, y, z-h/2), (x+w/2, y, z+h/2), (x-w/2, y, z+h/2)]; letra(M, q if sg < 0 else [q[1], q[0], q[3], q[2]], f'vmat{i}'); M.piel([[(a+(a-x)*.03, b-sg*k, c+(c-z)*.12) for a, b, c in q] for k in (.018, .004)], 'metal', NEG)
def cara_a(M, q, n, mat, c=None):
    """poligono orientado hacia n"""
    q = [V(p) for p in q]; s = sum((q[i-1].cross(q[i]) for i in range(len(q))), V((0, 0, 0))); M.poli(q if s.dot(V(n)) > 0 else q[::-1], mat, c)
