"""Piezas de construccion que se repiten: naves, ventanas, puertas, tejados, celosias, escaleras, pasarelas y luces."""
from kit import *

def celosia(M, a, b, w, h, paso=1.5, t='metal', c='gris', arriba=(0, 0, 1), e=.09, caras=4):
    """viga de celosia de seccion w x h entre dos puntos: cuatro cordones y diagonales. Con caras=2 solo van las de los lados"""
    a, b = V(a), V(b); L = (b-a).length; d = (b-a)/L; x = d.cross(V(arriba)); x = (x if x.length > 1e-3 else d.cross(V((0, 1, 0)))).normalized(); y = x.cross(d); q = [x*w/2+y*h/2, -x*w/2+y*h/2, -x*w/2-y*h/2, x*w/2-y*h/2]; n = max(1, round(L/paso)); lv = M.lv
    for p in q: M.perfil(a+p, b+p, e, e, t, c, arriba, 'L', .012) if lv == 0 else M.viga(a+p, b+p, e, e, t, c, arriba)
    if lv == 2: n = max(1, n//2)
    for k, (i, j) in enumerate(((0, 1), (1, 2), (2, 3), (3, 0))[:4]):
        if caras == 2 and k % 2 == 0: continue
        nor = (q[i]+q[j]).normalized()
        for m in range(n):
            p0, p1 = a+d*L*m/n, a+d*L*(m+1)/n; u, v = (q[i], q[j]) if m % 2 else (q[j], q[i]); M.viga(p0+u, p1+v, e*.6, .012 if lv == 0 else e*.5, t, c, nor)
            if lv == 0: M.viga(p0+u, p0+v, e*.6, .012, t, c, nor)
    if lv == 0:
        for z in (a, b): [M.viga(z+q[i], z+q[(i+1) % 4], e*.7, e*.5, t, c, d) for i in range(4)]
def pata(M, x, y, z0, z1, w=.24, h=.24, t='metal', c='gris', dado=.6, e=.014):
    """pilar metalico con su placa y su dado de hormigon"""
    M.perfil((x, y, z0+.05), (x, y, z1), h, w, t, c, (0, 1, 0), 'I', e); M.caja((x-dado/2, y-dado/2, z0-.4), (x+dado/2, y+dado/2, z0+.05), 'hormigon')
    if M.lv == 0: M.caja((x-w*.8, y-h*.8, z0+.05), (x+w*.8, y+h*.8, z0+.075), t, c, caras='xXyYZ'); [M.tornillo((x+i*w*.65, y+j*h*.65, z0+.075), (0, 0, 1), .02, .03, 'metal', 'griso') for i in (-1, 1) for j in (-1, 1)]
def peldanos(M, a, b, w, t='metal', c='gris', piso='rejilla', baranda='amarillo', lados=(1, -1)):
    """escalera recta de a (abajo) a b (arriba), con zancas y barandilla"""
    a, b = V(a), V(b); d = V((b.x-a.x, b.y-a.y, 0)); L = d.length; d.normalize(); x = V((d.y, -d.x, 0)); n = max(2, round((b.z-a.z)/.19))
    for s in (1, -1): M.viga(a+x*s*w/2, b+x*s*w/2, .05, .24, t, c)
    if M.lv < 2:
        for i in range(1, n+1): p = a+(b-a)*(i/n)-d*(L/n/2); p = V((p.x, p.y, a.z+(b.z-a.z)*i/n)); q = [p-d*.13-x*w/2, p+d*.13-x*w/2, p+d*.13+x*w/2, p-d*.13+x*w/2]; q = q if (q[1]-q[0]).cross(q[2]-q[1]).z > 0 else q[::-1]; M.cara(q, piso, eje=x); M.cara([r-Z*.03 for r in q[::-1]], t, c); M.cara([p-d*.13-x*w/2-Z*.03, p-d*.13+x*w/2-Z*.03, p-d*.13+x*w/2, p-d*.13-x*w/2], t, c); M.cara([p+d*.13+x*w/2-Z*.03, p+d*.13-x*w/2-Z*.03, p+d*.13-x*w/2, p+d*.13+x*w/2], t, c)
    else: q = [a-x*w/2, a+x*w/2, b+x*w/2, b-x*w/2]; M.cara(q if (q[1]-q[0]).cross(q[2]-q[1]).z > 0 else q[::-1], piso); M.cara([r-Z*.05 for r in (q[::-1] if (q[1]-q[0]).cross(q[2]-q[1]).z > 0 else q)], t, c)
    for s in lados: M.barandilla([a+x*s*w/2+Z*.1, b+x*s*w/2+Z*.1], 1.0, t, baranda)
def pasarela(M, x0, x1, y0, y1, z, t='metal', c='gris', baranda='xXyY', cb='amarillo', e=.14, piso='rejilla'):
    """piso de rejilla con largueros y barandilla en los lados que se digan"""
    M.cara([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], piso); M.cara([(x0, y1, z-.03), (x1, y1, z-.03), (x1, y0, z-.03), (x0, y0, z-.03)], piso)
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))): M.viga((*a, z-e/2), (*b, z-e/2), .05, e, t, c)
    for k in baranda: p = {'x': ((x0, y0), (x0, y1)), 'X': ((x1, y0), (x1, y1)), 'y': ((x0, y0), (x1, y0)), 'Y': ((x0, y1), (x1, y1))}[k]; M.barandilla([(*p[0], z), (*p[1], z)], 1.0, t, cb); M.lv < 2 and M.viga((*p[0], z+.07), (*p[1], z+.07), .008, .14, t, cb)
def ventana(M, W, a, d, u0, u1, z0, z1, e, marco='blanco', px=2, pz=2, fondo=.12, alfeizar='hormigon', t='metal'):
    """carpinteria en el hueco de un muro. a: origen del muro (x, y); d: direccion unitaria; W: malla de los cristales"""
    a, d = V((*a, 0)), V((*d, 0)); n = V((d.y, -d.x, 0)); P = lambda u, z, k: a+d*u+Z*z-n*k; W.cara([P(u0, z0, fondo+.03), P(u1, z0, fondo+.03), P(u1, z1, fondo+.03), P(u0, z1, fondo+.03)], 'M_Ventana')
    if M.lv == 2: return
    def barra(p, q, w): M.viga(p, q, w, .05, t, marco, n)
    for z in (z0+.03, z1-.03): barra(P(u0, z, fondo), P(u1, z, fondo), .06)
    for u in (u0+.03, u1-.03): barra(P(u, z0, fondo), P(u, z1, fondo), .06)
    if M.lv == 0 or px*pz <= 4:
        for i in range(1, px): u = u0+(u1-u0)*i/px; barra(P(u, z0, fondo), P(u, z1, fondo), .035)
        for i in range(1, pz): z = z0+(z1-z0)*i/pz; barra(P(u0, z, fondo), P(u1, z, fondo), .035)
    if alfeizar and M.lv < 2: p, q = P(u0-.08, z0-.04, -.05), P(u1+.08, z0-.04, -.05); r = n*-.25; M.piel([[p, p+r, p+r+Z*.06, p+Z*.06], [q, q+r, q+r+Z*.06, q+Z*.06]], alfeizar)
def hoja(M, a, d, u0, u1, z0, z1, k=0, e=.06, t='chapa', c='verde', marco='verde', cruz=True):
    """hoja de porton de chapa con bastidor y aspa. k: metros hacia dentro desde la cara del muro (negativo, por fuera)"""
    a, d = V((*a, 0)), V((*d, 0)); n = V((d.y, -d.x, 0)); P = lambda u, z, q: a+d*u+Z*z-n*(k+q); M.cara([P(u0, z0, 0), P(u1, z0, 0), P(u1, z1, 0), P(u0, z1, 0)], t, c); M.cara([P(u1, z0, e), P(u0, z0, e), P(u0, z1, e), P(u1, z1, e)], t, c)
    if M.lv < 2:
        for p, q in ((P(u0+.06, z0, e/2), P(u0+.06, z1, e/2)), (P(u1-.06, z0, e/2), P(u1-.06, z1, e/2)), (P(u0, z0+.06, e/2), P(u1, z0+.06, e/2)), (P(u0, z1-.06, e/2), P(u1, z1-.06, e/2)))+(((P(u0+.06, z0+.06, e/2), P(u1-.06, z1-.06, e/2)),) if cruz else ()): M.viga(p, q, .12, e+.05, 'metal', marco, n)
    else: M.viga(P(u0, z0+.05, e/2), P(u1, z0+.05, e/2), .1, e, 'metal', marco, n)
def dos_aguas(M, x0, x1, y0, y1, z, alto, vuelo=.5, e=.12, t='teja', c=None, canto='metal', cc='gris', hastial=None, ch=None, eh=.3):
    """tejado a dos aguas con la cumbrera a lo largo de y. z: altura de apoyo en los muros x0 y x1. hastial: tira de los triangulos de los extremos"""
    m = (x0+x1)/2; k = alto/(m-x0); a = (x0-vuelo, z-vuelo*k); b = (x1+vuelo, z-vuelo*k); s = math.sqrt(1+k*k)*e; y0_, y1_ = y0-vuelo, y1+vuelo
    M.cara([(a[0], y1_, a[1]+s), (a[0], y0_, a[1]+s), (m, y0_, z+alto+s), (m, y1_, z+alto+s)], t, c, eje=(0, 1, 0)); M.cara([(b[0], y0_, b[1]+s), (b[0], y1_, b[1]+s), (m, y1_, z+alto+s), (m, y0_, z+alto+s)], t, c, eje=(0, 1, 0))
    M.cara([(a[0], y0_, a[1]), (a[0], y1_, a[1]), (m, y1_, z+alto), (m, y0_, z+alto)], canto, cc, eje=(0, 1, 0)); M.cara([(b[0], y1_, b[1]), (b[0], y0_, b[1]), (m, y0_, z+alto), (m, y1_, z+alto)], canto, cc, eje=(0, 1, 0))
    for p, sg in ((a, -1), (b, 1)): q = [(p[0], y0_, p[1]), (p[0], y1_, p[1]), (p[0], y1_, p[1]+s), (p[0], y0_, p[1]+s)]; M.cara(q if sg > 0 else q[::-1], canto, cc); M.lv < 2 and M.tubo([(p[0]+sg*.05, y0_, p[1]+.02), (p[0]+sg*.05, y1_, p[1]+.02)], .07, 'metal', cc, 6)
    for y, sg in ((y0_, -1), (y1_, 1)):
        for p in (a, b): q = [(p[0], y, p[1]), (m, y, z+alto), (m, y, z+alto+s), (p[0], y, p[1]+s)]; n = (V(q[1])-V(q[0])).cross(V(q[3])-V(q[0])); M.cara(q if n.y*sg > 0 else q[::-1], canto, cc)
    if hastial:
        for y, sg in ((y0, -1), (y1, 1)): q = [(x0, y, z), (x1, y, z), (m, y, z+alto)]; M.cara(q if sg < 0 else [(x1, y, z), (x0, y, z), (m, y, z+alto)], hastial, ch, mundo=True); y_ = y-sg*eh; q = [(x0, y_, z), (x1, y_, z), (m, y_, z+alto)]; M.cara(q[::-1] if sg < 0 else [q[0], q[1], q[2]], hastial, ch, mundo=True)
def caja_muros(M, x0, x1, y0, y1, z0, z1, e, t, c=None, huecos={}, **k):
    """cuatro muros. huecos: {'S': [...], 'E': ..., 'N': ..., 'O': ...}; S es el lado y0 y se recorre hacia +x, E el x1 hacia +y, N el y1 hacia -x y O el x0 hacia -y"""
    k = {'puntas': False, **k}
    M.muro((x0, y0), (x1, y0), z0, z1, e, t, c, huecos.get('S', ()), **k); M.muro((x1, y0), (x1, y1), z0, z1, e, t, c, huecos.get('E', ()), **k); M.muro((x1, y1), (x0, y1), z0, z1, e, t, c, huecos.get('N', ()), **k); M.muro((x0, y1), (x0, y0), z0, z1, e, t, c, huecos.get('O', ()), **k)
LADO = {'S': lambda b: ((b[0], b[2]), (1, 0)), 'E': lambda b: ((b[1], b[2]), (0, 1)), 'N': lambda b: ((b[1], b[3]), (-1, 0)), 'O': lambda b: ((b[0], b[3]), (0, -1))}      # b = (x0, x1, y0, y1): origen y direccion de cada muro
def foco(M, L, p, d, r=.16, c='gris'):
    """proyector: carcasa y cristal (en la malla de las lamparas)"""
    p, d = V(p), V(d).normalized(); M.torno(p-d*.22, d, [(r*.45, 0), (r*.8, .06), (r, .22)], 'metal', c, 12); L.torno(p-d*.01, d, [(r*.94, 0), (0, .025)], 'M_Lampara', n=12, tapas=False)
def pantalla(M, L, p, r=.22, c='griso', brazo=None):
    """farol colgado hacia abajo, con su brazo hasta la pared"""
    p = V(p); M.torno(p, (0, 0, -1), [(.03, -.12), (.05, 0), (r, .12), (r, .14)], 'metal', c, 14, tapas=False); M.cil(p-Z*.12, p-Z*.135, r*.97, 'metal', 'blanco', n=14); L.torno(p-Z*.13, (0, 0, -1), [(.07, 0), (.08, .03), (.05, .08), (0, .1)], 'M_Lampara', n=8, tapas=False)
    if brazo is not None: M.tubo([p+Z*.1, p+Z*.22, V(brazo)], .02, 'metal', c, 6, codo=.1)
def alero(M, a, b, c=None, canal=True):
    """borde de un tejado de cerca: la boca de las tejas curvas y el canalon. De a a b, con el tejado a la izquierda"""
    if M.lv: return
    a, b = V(a), V(b); L = (b-a).length; d = (b-a)/L; o = V((d.y, -d.x, 0)); n = max(1, round(L/.23)); w = L/n
    for i in range(n):
        q = a+d*w*(i+.5); A = [V(tuple(d*(cos(t)*w*.44)))+Z*(sin(t)*.062) for t in np.linspace(0, pi, 5)]; I = [V(tuple(d*(cos(t)*w*.34)))+Z*(sin(t)*.045) for t in np.linspace(pi, 0, 5)]; M.piel([[q+v+o*.05-Z*.01 for v in A+I], [q+v-o*.42+Z*.16*0+Z*.02 for v in A+I]], 'teja', c)
    if canal: r = .062; M.piel([[p+o*(.06+r+r*cos(t))+Z*(-.045+r*sin(t)) for t in np.linspace(pi, 2*pi, 7)]+[p+o*(.06+r+(r-.008)*cos(t))+Z*(-.045+(r-.008)*sin(t)) for t in np.linspace(2*pi, pi, 7)] for p in (a, b)], 'metal', 'grisc'); q = b-d*.35+o*(.06+r); M.tubo([q-Z*.10, q-Z*.22, q-Z*.42-o*.42, q-Z*.60-o*.42], .036, 'metal', 'grisc', 8)
