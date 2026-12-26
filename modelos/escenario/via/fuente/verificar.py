"""Comprueba las vias: ancho, conexiones, que las piezas cierran entre si y que las ruedas de los trenes pasan sin tocar nada."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from revisar import *; from math import radians, cos, sin, degrees, atan
from modelo import MODELOS, MEDIA
from trazado import Encaje
PEST = ((.747, .782), (.797, .828))                              # pestanas medidas en las ruedas de los 75 vehiculos: de la cara interior a la exterior
def ancho(a, L, n, hasta=5.5, desde=.4):
    """distancia entre caras activas, 14 mm por debajo de la cabeza"""
    T = a.arbol(); r = []
    for d in np.linspace(desde, min(L.L-desde, hasta), 7):
        c, u = V((*L.lado(d, 0), -.014)), V((cos(L.en(d)[2]), -sin(L.en(d)[2]), 0)); h = [T.ray_cast(c, u*s, 2) for s in (1, -1)]; r.append(sum(q[3] or 9 for q in h))
    pide(max(abs(x-1.668) for x in r) < .002, n, 'ancho de via', [round(x, 4) for x in r])
def rueda(a, L, n, que):
    """pasa las dos pestanas de cada tipo de rueda por la linea: no pueden tocar carriles, agujas ni contracarriles"""
    T = a if hasattr(a, 'ray_cast') else a.arbol(); mal = {}
    for s in (1, -1):
        for p in PEST:
            for o in np.linspace(*p, 3):
                for z in (-.008, -.026):
                    q = [V((*L.lado(d, s*o), z)) for d in np.arange(.02, L.L, .1)]
                    for u, v in zip(q, q[1:]):
                        h = T.ray_cast(u, (v-u).normalized(), (v-u).length)
                        if h[0] is not None: mal[(s, round(float(o), 3), round(h[0].y, 1))] = 1
    pide(not mal, n, que, 'la pestana toca en', sorted(mal)[:6], len(mal))
def encajes(n, gr):
    """el cruce, ajustado como lo hace el juego a los angulos en los que se usa y a vias rectas y curvas: las ruedas siguen pasando y las puntas quedan en su sitio y a escuadra"""
    a = Abierto('via', n); vs, fs, ant = [], [], {30: 23.6, 45: 37, 60: 52, 80: 70}[gr]
    for o in a.mallas.values(): b = len(vs); vs += [GIRO @ (o.matrix_world @ v.co) for v in o.data.vertices]; fs += [[b+i for i in p.vertices] for p in o.data.polygons]
    for g in (ant, {30: 37, 45: 52, 60: 70, 80: 90}[gr]):
        for ka, kb in ((0, 0), (0, 1), (1, -1), (-1, -1)):
            L = [Linea([('recta', 20)], 0, 0, 0) if not k else Linea([('curva', 190, k*20/190*180/math.pi)], 0, 0, 0) for k in (ka, kb)]; x, y, r = L[0].en(10); X, Y, q = L[1].en(10); q = r+radians(g)-q       # la otra, girada y llevada al mismo punto
            t = L[1].t[0]; O = Linea(L[1].def_ and [('recta', 20)] if not kb else [('curva', 190, kb*20/190*180/math.pi)], x-(X*cos(q)+Y*sin(q)), y-(-X*sin(q)+Y*cos(q)), q); E = Encaje(gr, MEDIA, L[0], 10, O, 10)
            T = BVHTree.FromPolygons([V((*E(v.x, v.y), v.z)) for v in vs], fs); que = f'a {g} grados, curvas {ka} y {kb}'
            for l, h in zip((L[0], O), E.punta):
                class Trozo: L = sum(h); lado = staticmethod(lambda d, o, l=l, h=h: l.lado(10-h[0]+d, o)); en = staticmethod(lambda d, l=l, h=h: l.en(10-h[0]+d))
                rueda(T, Trozo, n, que); H = MEDIA/sin(radians(gr))
                for j, s in ((0, -1), (1, 1)):
                    for o in (-.869, 0, .869):                 # las puntas de los carriles
                        p = E(o, s*H) if l is L[0] else E(s*H*sin(radians(gr))+o*cos(radians(gr)), s*H*cos(radians(gr))-o*sin(radians(gr))); pide(math.dist(p, l.lado(10+s*h[j], o)) < .004, n, que, 'la punta no queda en su sitio', round(math.dist(p, l.lado(10+s*h[j], o)), 4))
def linea(f, i): l = next(l for l in f['lineas'] if l['id'] == i); A = next(c for c in f['conexiones'] if c['id'] == l['de']); return Linea([('recta', t['largo_m']) if t['tipo'] == 'recta' else ('curva', t['radio_m'], t['giro_grados']) for t in l['tramos']], A['posicion_m'][0], A['posicion_m'][2], radians(A['giro_grados']+180))
def uno(n):
    def f():
        F = ficha(n); t = F['tipo']; normal('via', n, 'via' if t == 'via' else 'aparato' if F.get('lineas') else 'menor', ('Via', 'Aguja_izq', 'Aguja_der', 'Accionamiento') if t == 'desvio' else ())
        if t in ('via', 'curva'): a = Abierto('via', n); ancho(a, linea(F, 'via'), n); rueda(a, linea(F, 'via'), n, 'via')
        if t == 'travesia': a = Abierto('via', n); [rueda(a, linea(F, i), n, i) for i in ('recta', 'diagonal')]
        if t == 'cruce': a = Abierto('via', n); [(rueda(a, linea(F, i), n, i), ancho(a, linea(F, i), n, .15, .02)) for i in ('una', 'otra')]; encajes(n, F['angulo_grados'])
        if t == 'desvio':
            a = Abierto('via', n); ancho(a, linea(F, 'directa'), n, 3.4); rueda(a, linea(F, 'directa'), n, 'directa'); a.posar('Agujas_cambiar', 1.5); rueda(a, linea(F, 'desviada'), n, 'desviada')
        if t == 'topera': p = Abierto('via', n).pts(); pide(p[:, 1].min() > -.05, n, 'pasa del plano de topes')
    return f
def cierre():
    """encadena piezas con sus fichas y mira donde acaban"""
    E = 4.5; d = ficha('Desvio_Madera_D'); c = {k['id']: k for k in d['conexiones']}; cv = ficha('Curva_Madera_R190_I')
    def sigue(p, f, de, a):
        """coloca una pieza con su conexion 'de' en la posicion p = (x, y, rumbo) y devuelve donde queda 'a'"""
        q = {k['id']: k for k in f['conexiones']}; A, B = q[de], q[a]; g = p[2]-(A['giro_grados']+180); r = radians(g); dx, dy = B['posicion_m'][0]-A['posicion_m'][0], B['posicion_m'][2]-A['posicion_m'][2]; return p[0]+dx*cos(r)+dy*sin(r), p[1]-dx*sin(r)+dy*cos(r), (g+B['giro_grados']+180) % 360-180
    def recta(p, L): return p[0]+L*sin(radians(p[2])), p[1]+L*cos(radians(p[2])), p[2]
    def es(p, x, y, r, t): pide(math.dist(p[:2], (x, y)) < .003 and abs(p[2]-r) < .002, t, [round(q, 3) for q in p]); print(f'  {t}: x {p[0]:.3f}, y {p[1]:.3f}, rumbo {p[2]:.3f}')
    p = sigue(sigue((0, 0, 0), d, 'A', 'C'), d, 'C', 'A'); es(p, E, 69, 0, 'escape: dos desvios unidos por la rama')
    p = sigue((0, 0, 0), d, 'A', 'C'); g = p[2]; k = E/sin(radians(g)); al = k-20.25/cos(radians(g))-190*math.tan(radians(g/2)); p = sigue(recta(p, al), cv, 'A', 'B'); pide(abs(p[0]-E) < .003 and abs(p[2]) < .001, 'retorno', p); print(f'  via paralela con curva: recta intermedia de {al:.3f} m')
    p = sigue(sigue((0, 0, 0), d, 'A', 'C'), ficha('Travesia_Madera_D'), 'C', 'D'); es(sigue(p, d, 'C', 'A'), 2*E, 109.5, 0, 'escape que cruza una via intermedia')
    p = sigue((0, 0, 0), d, 'A', 'B'); es(recta(p, 6), 0, 40.5, 0, 'paso del haz: desvio y modulo de 6 m'); q = E/math.tan(atan(1/9)); pide(abs(q-40.5) < 1e-6, 'paso del haz')
T = {n: uno(n) for n in MODELOS}; T['cierre'] = cierre
if __name__ == '__main__': repartir(T)
