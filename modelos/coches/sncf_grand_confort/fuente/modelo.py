"""Coches Grand Confort de la SNCF, los de los TEE: A8u de departamentos, A8tu de salon y Vru restaurante.
Uso: python modelo.py   (ver comun/hacer.py)"""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI+'/../../comun')
import coche as k, interiores as i, hacer; from coche import pl
GRIS, ROJO, NARANJA, PIZARRA = '#c3c3bb', '#86202a', '#e0662a', '#5b6063'; ORO = (196, 152, 72); GO = (70, 76, 80)
pl.PAL.update({'asiento_gc': ('#8c4a22', .85, 0), 'mantel': ('#e4dccb', .7, 0), 'pantalla': ('#d9a35c', .5, 0), 'techo_x': ('#4b5053', .55, 0), 'gris_p': ('#8f9290', .45, .2), 'gris_x': (GRIS, .42, 0)})
# ---- publicado: el largo. Lo demas sale de fotos (ver README)
TOPES, PIVOTES, V0, V1 = 25.50, 18.00, 1.86, 2.82
SECCION = [(.62, 1.405), (1.12, 1.412), (1.80, 1.408), (2.98, 1.325), (3.46, 1.165)]; BANDAS = [(0, ROJO), (1.10, GRIS), (1.755, NARANJA), (1.83, ROJO), (2.935, NARANJA), (2.995, GRIS)]
def rotulos(uic, clase='1', letra='TRANS EUROP EXPRESS'):
    def f(c, T, R):
        for a, b in ((-4.40, -.0001), (.0001, 4.88)): R(a, b, 2.90, 3.08, k.rgb(ROJO), 1, k.rgb(ROJO)); R(a, b, 2.935, 2.95, k.rgb(NARANJA), 1, k.rgb(NARANJA))          # por mitades: en el centro se parte la textura
        k.letrero(T, -4.11, 4.59, 3.062, letra, .10, ORO, 1.6)
        R(-2.75, -2.05, 1.50, 1.68, GO, 3); T(-2.69, 1.655, 'SNCF', .125, GO, est=1.1); u = uic; T(-3.10, 1.36, f'{u[:2]} {u[2:4]} {u[4:6]}-{u[6:8]} {u[8:]}-{pl.digito(u)}', .062, GO)
        for e in (1, -1):
            if clase: T(e*c.PC-.05, 1.72, clase, .13, GO)
            for t, z in (('200 km/h', .90), ('25,5 m', .82)): T(e*5.2, z, t, .045, (214, 208, 200))
    return f
def fila(n, paso, ancho, c0=0.): return [(c0+(j-(n-1)/2)*paso, ancho, V0, V1, 'c') for j in range(n)]
OTRAS = [(e*11.66, .84, z0, z1, 'w') for e in (1, -1) for z0, z1 in ((1.96, 2.30), (2.42, 2.76))]
def respiradero(P):
    """rejillas del techo encima de cada puerta"""
    c = k.C
    if P.lv > 1: return
    for s in (1, -1):
        for y in (-10.75, -10.20, 10.20, 10.75):
            f = lambda x, o: (s*x, c.zt(x, y)+o); x0, x1 = c.WA-.06, c.WA-.34
            for j in range(4): a, b = x0+(x1-x0)*j/4, x0+(x1-x0)*(j+.7)/4; P.loft([[(X, d, Z) for X, Z in (f(a, -.02), f(b, -.02), f(b, .018), f(a, .018))] for d in (y-.20, y+.20)], 'negro')
comun = dict(puerta=dict(r=(10.02, 10.92), z=(.62, 2.94), v=(.48, 1.92, 2.76), tipo='corre'), bandas=BANDAS, bogie='gran_confort', techo=PIZARRA, bajo=[(0, 6.9, .66), (6.9, 10.02, .90), (10.02, 99, .62)], zb=.95, hombro=.30, caida=(.35, .06, 'recta'), marco=dict(col='goma', g=.028, r=.11, o=.006, d=.010), fondo='#8d8d86', nervios=(-.72, -.48, -.24, 0, .24, .48, .72), cielo=3.50, armarios=((-6.2, -4.2, .42, 2, 'cofre'), (-3.9, -1.2, .38, 3, 'cofre'), (1.0, 3.2, .40, 2, 'cofre'), (3.6, 6.0, .42, 2, 'cofre')), mugre=.035, cubierta=respiradero)
def fines(P): [k.mampara(P, e*11.12) for e in (1, -1)]
def dep(P): fines(P); i.departamentos(P, -8.6, 8, 2.15, 3, 'asiento_gc')
def sal(P): fines(P); i.salon(P, -8.6, 8.6, 16, 'asiento_gc', modo='frente')
def res(P): fines(P); i.comedor(P, -9.7, 3.22, 6, 'asiento_gc'); k.mampara(P, 3.3); i.cocina(P, 3.4, 9.7)
def vent_res(s): return [(-9.7+12.92/6*(j+.5), 1.50, V0, V1, 'c') for j in range(6)]+([(y, .84, 2.42, 2.76, 'w') for y in (4.4, 6.5, 8.6)] if s > 0 else fila(3, 2.15, 1.50, 6.45))+OTRAS
C = lambda n, v, uic, interior, *a: k.Coche(n, 'SNCF_'+n, TOPES, PIVOTES, SECCION, 4.05, ventanas=v, rotulos=rotulos(uic, *a), interior=interior, **comun)
COCHES = {'A8u': C('A8u', lambda s: fila(8, 2.15, 1.50)+OTRAS, '61871899037', dep), 'A8tu': C('A8tu', lambda s: fila(8, 2.15, 1.50)+OTRAS, '61871899054', sal), 'Vru': C('Vru', vent_res, '61878899005', res, '')}
if __name__ == '__main__': hacer.main(COCHES, AQUI, {q: 'sncf_'+q.lower() for q in COCHES}, escenas={'tren': ((9.5, -21.5, 2.8), (0, -2.5, 2.1), 34, (1600, 900), hacer.tren('sncf_bb15000', 'sncf_a8u', 'sncf_vru'))})
