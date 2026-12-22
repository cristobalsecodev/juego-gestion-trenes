"""Rodaje de los vagones de dos ejes de Renfe: cajas de rodillos, ballestas con anillas, placas de guarda, zapatas y timoneria. Lo demas (topes, enganche, montaje) esta en renfe_mmc3/fuente/plataforma.py."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../renfe_mmc3/fuente'))
import plataforma as pl; from plataforma import V, sin, cos, pi
R2 = .5; B = '@sucio'; HOJA = .014
def ballesta(P, s, x, y, z, L=.60, n=9):
    """ballesta con las puntas algo levantadas: la hoja maestra arriba y las demas, cada vez mas cortas, hacia la caja. z = apoyo en la caja"""
    d1 = P.lv == 0; h = lambda t: .05*(t/L)**2; a = .055
    if d1:
        for k in range(n):
            l = L*(1-.86*(n-1-k)/(n-1)); z0 = z+k*HOJA; q = [-l, -l*.55, 0, l*.55, l]; P.prism([(y+t, z0+h(t)) for t in q]+[(y+t, z0+h(t)+HOJA-.002) for t in q[::-1]], 'x', x-a, x+a, 'muelle')
    else: H = n*HOJA; P.prism([(y-.10, z), (y+.10, z), (y+L, z+H-.02+.05), (y+L, z+H+.05), (y, z+H), (y-L, z+H+.05), (y-L, z+H-.02+.05)], 'x', x-a, x+a, 'muelle')
    if P.lv < 2: P.box((x-a-.015, y-.055, z-.01), (x+a+.015, y+.055, z+n*HOJA+.02), B, .005)          # brida
    return z+n*HOJA+.05                                                         # altura de las puntas
def suspension(P, y, zb, xb=1.0, col='@rojo', L=.60):
    """un eje en y: todo lo que no gira. zb = canto inferior del larguero, que esta en |x| = 1,04"""
    d1, d2 = P.lv == 0, P.lv < 2; R = R2
    for s in (1, -1):
        X = (s, 0, 0); xm = xb+.10
        P.box((s*xb, y-.135, R-.14), (s*(xb+.20), y+.135, R+.13), B, .025); P.lathe((s*(xb+.195), y, R), X, [(.135, 0), (.135, .03), (.115, .06), (.075, .085), (.03, .095), (.004, .095)] if d2 else [(.13, 0), (.004, .09)], 18, col)
        if d1: [P.bolt((s*(xb+.225), y+.113*cos(a), R+.113*sin(a)), X, .013, 'hierro') for a in (pi/4+pi/2*k for k in range(4))]
        zp = ballesta(P, s, s*xm, y, R+.13, L)
        for e in (1, -1):
            if d2: P.prism([(y+e*.15, R-.20), (y+e*.22, R-.20), (y+e*.30, R+.10), (y+e*.62, zb+.02), (y+e*.15, zb+.02)], 'x', s*(xb-.035), s*(xb-.018), B)          # placa de guarda, abierta en el centro
            P.prism([(y+e*(L+.06), zb+.03), (y+e*(L+.30), zb+.03), (y+e*(L+.17), zb-.10), (y+e*(L+.09), zb-.10)], 'x', s*(xm-.06), s*(xm+.06), B, .006 if d1 else 0)          # soporte
            if d1:                                                              # anillas dobles
                a, b = V((s*xm, y+e*(L+.125), zb-.065)), V((s*xm, y+e*(L-.015), zp-.012)); m = (a+b)/2
                for k in (-1, 1): d = V((s*k*.068, 0, 0)); P.viga(a+d, b+d, .045, .014, X, 'hierro', .003)
                for q in (a, b): P.cyl(q-V((.08, 0, 0)), q+V((.08, 0, 0)), .02, 8, 'hierro')
        if d2: P.box((s*(xb-.035), y-.23, R-.225), (s*(xb-.018), y+.23, R-.185), B, 0)
        for k in (1, -1):                                                       # zapatas y sus colgantes
            y_ = y+k*(R+.035)
            if d2: P.box((s*.79, min(y_, y_+k*.05), R-.18), (s*.88, max(y_, y_+k*.05), R+.14), 'zapata', .006); P.viga((s*.835, y_+k*.05, R), (s*.835, y_+k*.12, zb+.02), .05, .03, X, B, .003)
    for k in (1, -1) if d2 else ():
        P.cyl((-.92, y+k*(R+.10), R-.04), (.92, y+k*(R+.10), R-.04), .03, 8, B)
        if k*y < 0: P.viga((0, y+k*(R+.10), R-.04), (.45, .42*(1 if y > 0 else -1), zb-.12), .06, .03, (0, 0, 1), B, .003)          # tirante hasta el cilindro
def freno(P, y, zb, x=.45):
    """cilindro, deposito y tirante central, colgados entre los largueros"""
    d2 = P.lv < 2; z = zb-.16; P.lathe((-x, y-.45, z), (0, 1, 0), [(.004, 0), (.10, .015), (.15, .06), (.15, .84), (.10, .885), (.004, .90)] if d2 else [(.14, 0), (.14, .9)], 18, B); P.cyl((x, y-.30, z), (x, y+.12, z), .16, 18, B, bev=.02 if P.lv == 0 else 0); P.cyl((x, y+.12, z), (x, y+.42, z), .025, 8, 'acero')
    if d2:
        for k in (-.25, .25): P.box((-x-.16, y+k-.02, z-.02), (-x+.16, y+k+.02, zb+.02), B, 0); P.box((x-.17, y+k*.6-.02, z-.02), (x+.17, y+k*.6+.02, zb+.02), B, 0)
        P.viga((x+.05, y+.42, z), (-x*.7, y+.42, z), .08, .02, (0, 0, 1), B, .003)
def generar(nombre, sigla, sal, tex, empate, partes, carga): pl.generar(nombre, sigla, sal, tex, empate, partes, carga, R2)
