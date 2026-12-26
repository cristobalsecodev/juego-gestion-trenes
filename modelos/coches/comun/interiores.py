"""Piezas del interior de los coches: departamentos, salones, comedores, cocinas, literas y camas. Se ven por las ventanas, asi que llevan lo que asoma por ellas. y0, y1: tramo del coche; C: el coche que se esta haciendo."""
import numpy as np
C = None
def dentro(z=1.7): return C.x(0, z)-.075
def asiento(P, x0, x1, y, e, col, ancho_pl=0, alto=1.22, cabezal='cabezal', fondo=.56):
    """banco o butaca: respaldo en y, mirando hacia e. ancho_pl: ancho de cada plaza, para los brazos y los cabezales"""
    z = C.piso; f = lambda a, b: sorted((y+e*a, y+e*b)); d1 = P.lv == 0; q, r = f(0, fondo); P.box((x0, q, z+.26), (x1, r, z+.44), col, .03 if d1 else 0); q, r = f(0, .13); P.box((x0, q, z+.44), (x1, r, z+alto), col, .03 if d1 else 0)
    if ancho_pl and d1:
        n = round((x1-x0)/ancho_pl); a = (x1-x0)/n
        for k in range(n+1): x = min(max(x0+a*k, x0+.02), x1-.02); q, r = f(.12, fondo-.08); P.box((x-.02, q, z+.58), (x+.02, r, z+.635), 'negro', 0)
        for k in range(n): x = x0+a*(k+.5); q, r = f(.125, .15); P.box((x-a*.36, q, z+alto-.27), (x+a*.36, r, z+alto-.04), cabezal, 0)
def mesa(P, x0, x1, y0, y1, col='madera', pie=None, alto=.72):
    z = C.piso; P.box((x0, y0, z+alto-.03), (x1, y1, z+alto), col, 0); pie is not None and P.box((pie-.03, (y0+y1)/2-.03, z), (pie+.03, (y0+y1)/2+.03, z+alto-.03), 'negro', 0)
def pasillo(P, y0, n, paso, lado, ancho=.80, col='madera'):
    """mampara del pasillo, con la puerta de cada departamento abierta. lado: signo de x de los departamentos. Devuelve la x de la mampara"""
    c = C; xp = -lado*(dentro()-ancho)
    for i in range(n):
        a = y0+i*paso; m = a+paso/2
        for p, q in ((a, m-.34), (m+.34, a+paso)): P.box((xp-.015, p, c.piso), (xp+.015, q, c.cielo), col, 0)
        P.box((xp-.015, m-.34, c.piso+1.95), (xp+.015, m+.34, c.cielo), col, 0)
    return xp
def tabiques(P, y0, n, paso, lado, xp, col='madera'):
    import coche as k; c = C; zs = [z for z in k.tiras(c, c.piso) if z >= c.piso]
    for i in range(n+1):
        y = y0+i*paso
        P.prism([(xp, c.piso), *((lado*(c.x(y, z)-.071), z) for z in zs), (lado*(c.WA-.10), c.cielo), (xp, c.cielo)], 'y', y-.018, y+.018, col)
def departamentos(P, y0, n, paso, plazas, col, lado=-1, tab='madera', mesita=True):
    """n departamentos de 'plazas' por banco, con pasillo al otro lado"""
    c = C; xp = pasillo(P, y0, n, paso, lado, col=tab); tabiques(P, y0, n, paso, lado, xp, tab); xv = lado*(dentro()-.03); a, b = sorted((xv, xp+lado*.10))
    for i in range(n):
        for y, e in ((y0+i*paso+.02, 1), (y0+(i+1)*paso-.02, -1)):
            asiento(P, a, b, y, e, col, (b-a)/plazas)
            if P.lv == 0: q, r = sorted((y, y+e*.40)); P.box((a, q, c.piso+1.72), (b, r, c.piso+1.745), 'aluminio', 0)
        if P.lv == 0 and mesita: m = y0+(i+.5)*paso; q, r = sorted((xv, xv-lado*.26)); P.box((q, m-.17, c.piso+.62), (r, m+.17, c.piso+.645), 'madera', 0)
    if P.lv == 0: x = -lado*(dentro(2.1)-.03); P.tube([(x, y0, 2.12), (x, y0+n*paso, 2.12)], .012, 5, 'aluminio')
def salon(P, y0, y1, filas, col, modo='fila', lado=1, dos=1.02, uno=.56):
    """butacas de dos y una, con pasillo; lado: signo de x del lado doble. modo: 'fila', todas miran hacia -Y; 'frente', enfrentadas de dos en dos con mesa"""
    c = C; p = (y1-y0)/filas; xv = dentro()-.03
    for i in range(filas):
        a = y0+i*p; e = -1 if modo == 'fila' else 1 if i % 2 == 0 else -1; y = a+.04 if e > 0 else a+p-.04
        for s, w, k in ((lado, dos, 2), (-lado, uno, 1)): q, r = sorted((s*xv, s*(xv-w))); asiento(P, q, r, y, e, col, w/k, fondo=.60)
        if modo != 'fila' and i % 2 == 0:
            for s, w in ((lado, dos), (-lado, uno)): q, r = sorted((s*(xv+.02), s*(xv-w+.05))); mesa(P, q, r, a+p-.24, a+p+.24)
    if P.lv == 0:
        for s in (1, -1): q, r = sorted((s*(dentro(2.9)-.02), s*(dentro(2.9)-.46))); P.box((q, y0, c.piso+1.72), (r, y1, c.piso+1.75), 'aluminio', 0)
def comedor(P, y0, y1, n, col, mantel='mantel', lado=1, dos=.98, uno=.56, lampara=True):
    """n filas de mesas de cuatro y de dos, con sus sillas y su lamparita"""
    c = C; p = (y1-y0)/n; xv = dentro()-.02
    for i in range(n):
        m = y0+(i+.5)*p
        for s, w, k in ((lado, dos, 2), (-lado, uno, 1)):
            q, r = sorted((s*xv, s*(xv-w))); mesa(P, q, r, m-.33, m+.33, mantel, pie=(q+r)/2)
            for e in (1, -1):
                for j in range(k): x = s*(xv-w*(j+.5)/k); asiento(P, x-.22, x+.22, m-e*(p/2-.05), e, col, 0, 1.02, fondo=.46)
            if lampara and P.lv == 0: x = s*(xv-.10); P.cyl((x, m, c.piso+.72), (x, m, c.piso+.90), .012, 6, 'laton'); P.cyl((x, m, c.piso+.88), (x, m, c.piso+1.0), .065, 10, 'pantalla', r2=.04)
def cocina(P, y0, y1, lado=1, ancho=1.75, col='inox'):
    """bloque de la cocina, con su pasillo al otro lado; se ve la chapa de los muebles y la campana"""
    c = C; xp = lado*(dentro()-ancho); P.box((xp-.015, y0, c.piso), (xp+.015, y1, c.cielo), 'madera', 0)
    for h0, h1, f in ((0, .92, .60), (1.45, 2.05, .36)): xv = lado*(min(dentro(), dentro(c.piso+h1))-.02); q, r = sorted((xv, xv-lado*f)); P.box((q, y0+.1, c.piso+h0), (r, y1-.1, c.piso+h1), col, 0)
    q, r = sorted((xp+lado*.02, xp+lado*.58)); P.box((q, y0+.1, c.piso), (r, y1-.1, c.piso+.92), col, 0)
def barra(P, y0, y1, lado=1, col='madera'):
    """mostrador de bar con la estanteria detras"""
    c = C; xv = lado*(dentro()-.05); q, r = sorted((xv, xv-lado*.32)); P.box((q, y0, c.piso), (r, y1, c.piso+1.55), 'inox', 0); q, r = sorted((xv-lado*1.0, xv-lado*1.42)); P.box((q, y0, c.piso), (r, y1, c.piso+1.05), col, .02 if P.lv == 0 else 0); q, r = sorted((xv-lado*.95, xv-lado*1.48)); P.box((q, y0-.03, c.piso+1.05), (r, y1+.03, c.piso+1.09), 'aluminio', 0)
def literas(P, y0, n, paso, col, lado=-1, niveles=3, tab='madera', manta='manta'):
    """departamentos de literas, hechas para la noche: tres a cada lado, con su manta y su almohada, y la escalerilla"""
    c = C; xp = pasillo(P, y0, n, paso, lado, col=tab); tabiques(P, y0, n, paso, lado, xp, tab); xv = lado*(dentro(2.9)-.03); a, b = sorted((xv, xp+lado*.05)); Z = {3: (.42, 1.05, 1.66), 2: (.45, 1.38)}[niveles]
    for i in range(n):
        for y, e in ((y0+i*paso+.02, 1), (y0+(i+1)*paso-.02, -1)):
            for h in Z:
                q, r = sorted((y, y+e*.62)); P.box((a, q, c.piso+h-.10), (b, r, c.piso+h), col, 0); q, r = sorted((y+e*.02, y+e*.64)); P.box((a+(.40 if lado < 0 else .02), q, c.piso+h), (b-(.02 if lado < 0 else .40), r, c.piso+h+.05), manta, 0)
                q, r = sorted((y+e*.08, y+e*.52)); x = xv-lado*.22; P.box((x-.15, q, c.piso+h), (x+.15, r, c.piso+h+.09), 'almohada', .02 if P.lv == 0 else 0)
        if P.lv == 0: m = y0+(i+.5)*paso; x = xp+lado*.42; [P.tube([(x, m+k, c.piso+.02), (x, m+k, c.piso+1.95)], .012, 5, 'inox') for k in (-.15, .15)]; [P.tube([(x, m-.15, c.piso+.3*j), (x, m+.15, c.piso+.3*j)], .010, 5, 'inox') for j in range(1, 7)]
    if P.lv == 0: x = -lado*(dentro(2.1)-.03); P.tube([(x, y0, 2.12), (x, y0+n*paso, 2.12)], .012, 5, 'aluminio')
def camas(P, y0, n, paso, lado=-1, tab='madera', niveles=2, manta='manta'):
    """departamentos de coche cama: las camas contra un tabique y, enfrente, el lavabo con su espejo"""
    c = C; xp = pasillo(P, y0, n, paso, lado, col=tab); tabiques(P, y0, n, paso, lado, xp, tab); xv = lado*(dentro(2.9)-.03); a, b = sorted((xv, xp+lado*.05)); Z = (.45, 1.42)[:niveles]
    for i in range(n):
        y = y0+i*paso+.02
        for h in Z:
            P.box((a, y, c.piso+h-.14), (b, y+.74, c.piso+h), 'madera', 0); P.box((a+(.42 if lado < 0 else .02), y+.02, c.piso+h), (b-(.02 if lado < 0 else .42), y+.75, c.piso+h+.07), manta, .02 if P.lv == 0 else 0); x = xv-lado*.24; P.box((x-.16, y+.10, c.piso+h), (x+.16, y+.62, c.piso+h+.12), 'almohada', .03 if P.lv == 0 else 0)
        w = y0+(i+1)*paso-.02; q, r = sorted((xv, xv-lado*.55)); P.box((q, w-.36, c.piso), (r, w, c.piso+.82), 'madera', 0); P.box((q, w-.38, c.piso+.82), (r, w, c.piso+.86), 'almohada', 0); P.box((q+.05, w-.02, c.piso+1.05), (r-.05, w, c.piso+1.75), 'espejo', 0)
    if P.lv == 0: x = -lado*(dentro(2.1)-.03); P.tube([(x, y0, 2.12), (x, y0+n*paso, 2.12)], .012, 5, 'aluminio')
