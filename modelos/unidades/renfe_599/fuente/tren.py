"""Serie 599 (CAF, Media Distancia): coche motor diesel con cabina M y remolque intermedio R, con el centro de piso bajo. El morro y la textura son los de la 449, hermana electrica: se lee su codigo y se cambian las lineas que las distinguen. Los coches y sus piezas son propios.
Uso: python tren.py [textura] [ficha] [modelo [coche...] [LODn...]] [verificar] [render [vista...]]   (con el modulo bpy)"""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); B449 = AQUI+'/../../renfe_449/fuente/tren.py'
t = open(B449, encoding='utf-8').read(); t = t[t.index("import os, sys, math"):t.index("# ================= COCHES")]
i = t.index("SEC_ = ["); j = t.index("def sec(lv)")
CAMBIOS = [(t[i:j], "aplasta = lambda P: [(a, b if b < 3.3 else 3.3+(b-3.3)*.9) for a, b in P]                                                            # techo mas bajo que el de la 449: 4,168 m\nSEC_ = aplasta("+t[i+7:j].strip()+")\n", 1),
 ("'Renfe_449'", "'Renfe_599'", 1), ("renfe_449", "renfe_599", 1), ("T_449", "T_599", 1), ("NA, MO, GR = '#e8692c', '#6b1c5c', '#5d6468'", "NA, MO, GR = '#e8553a', '#5f1a45', '#3f4446'", 1),
 ("(2.8, 4.11), (D, 4.265)]", "(2.8, 4.11), (D, 4.265)]; ALTO = aplasta(ALTO)", 1), ("np.minimum(Z-3.655, ", "np.minimum(Z-3.62, ", 1), ("def carena(P, Y, tramos, z=4.265)", "def carena(P, Y, tramos, z=4.168)", 1),
 ("'96  71  9  449  001 - 7'", "'96  71  9  599  026 - 2'", 1), ("'96  71  9  449  201 - 3'", "'|- 25.65 m -|'", 1), ("'96  71  7  449  101 - 7'", "'90  71  7  599  026 - 2'", 1), ("'m_A1'", "'m_M'", 1), ("'m_A4'", "'m_L'", 1), ("'m_A3'", "'m_R'", 1), ("an=1.35", "an=.95", 1), ("MÁLAGA", "GRANADA", 1), ("MALAGA  MD", "GRANADA  MD", 1),
 ("'#565c5e'", "'#3d4244'", 1), ("'#5f6467', .5, .05", "'#3c3f41', .5, .05", 1),
 # tapas del faldon, donde diga cada coche
 ("ex = c.t == 'A1'", "ex = c.t == 'M'", 1), ("a, b = (7.44 if ex else 1.98), L-1.98", "a, b = c.fal", 1), ("P.box(S(p[0]-.62, p[2]-.10, -.05)", "P.box(S(p[0]-.62, p[2]-.09, -.05)", 1), ("if c.t == 'A3' else None", "if c.t == 'R' else None", 1), ("R('panel', p[0]-a*1.12, 2.93)", "R('panel', p[0]-a*1.12, 2.68)", 1),
 ("for d, z in ((D, .27), (3.47, .27), (3.47, .55), (3.47, .985), (D, .985), (D, .55))]", "for d, z in ((D, .27), (c.piv[0]+c.E1-c.gap, .27), (c.piv[0]+c.E1-c.gap, .55), (c.piv[0]+c.E1-c.gap, .985), (D, .985), (D, .55))]", 1),
 ("for d, h, r in ((3.6, .12, .04), (4.2, .08, .055)): P.cyl((0, Y(d), 4.2), (0, Y(d), 4.265+h)", "for d, h, r in ((3.4, .12, .04), (3.9, .08, .055)): P.cyl((0, Y(d), 4.1), (0, Y(d), 4.168+h)", 1)]
for a, b, n in CAMBIOS: assert t.count(a) == n, f'449: {t.count(a)} veces en vez de {n}: {a[:70]}'; t = t.replace(a, b)
t = t[:t.index("def extraA4(o)")]; exec(compile(t, 'tren.py de la 449, para la 599', 'exec'), globals())
# ================= MEDIDAS: manual de conduccion de la serie; el sitio de cada pieza, del plano acotado que trae =================
LT, PM, PR, D1 = 75.93, 17.734, 18.0, 4.96; LM = 25.85; LR = LT-2*LM; E1 = D1+PM/2; VZ = (2.03, 2.78); ZB = (1.99, 2.82)
def persiana(P, Y, d0, d1):
    """rejillas largas en la pendiente del techo, a los dos lados"""
    K = [q for q in sec(0) if 3.6 < q[1] < 3.96]; a, b = V((K[0][0], 0, K[0][1])), V((K[-1][0], 0, K[-1][1])); n = V((b.z-a.z, 0, a.x-b.x)).normalized()
    for s in (1, -1):
        q = lambda d, t, k=0.: V((s*(a.x+(b.x-a.x)*t+n.x*k), Y(d), a.z+(b.z-a.z)*t+n.z*k)); N = (s*n.x, 0, n.z); m = max(1, round((d1-d0)/1.6)); w = (d1-d0)/m
        for i in range(m):
            e, f = d0+i*w+.05, d0+(i+1)*w-.05; lamina(P, [q(e, .1, .05), q(f, .1, .05), q(f, .92, .05), q(e, .92, .05)], 'negro', N)
            for j in range((26 if P.lv == 0 else 9) if P.lv < 2 else 0): g = e+(f-e)*(j+.2)/(26 if P.lv == 0 else 9); h = (f-e)*.35/(26 if P.lv == 0 else 9); lamina(P, [q(g, .12, .054), q(g+h, .12, .054), q(g+h, .9, .062), q(g, .9, .062)], 'visor', N)
            for z in (.1, .5, .92) if P.lv < 2 else (): P.viga(q(e, z, .05), q(f, z, .05), .03, .03, N, 'techo', 0)
def anillo(o, d0, d1):
    """extremo oscuro de la caja"""
    for s in (1, -1): K = sec(o.P.lv); [lamina(o.P, [(s*(a[0]+.003), o.Y(d), a[1]) for a, d in ((p, d0), (p, d1), (q, d1), (q, d0))], 'techo', (s, 0, 0)) for p, q in zip(K, K[1:]) if q[1] < 3.7]
def extraM(o): extraE(o); persiana(o.P, o.Y, 4.5, 12.4); persiana(o.P, o.Y, 21.2, 25.2); anillo(o, o.c.fin-.26, o.c.fin); P, Y = o.P, o.Y; [P.cyl((x, Y(d), 4.08), (x, Y(d), 4.158), .085, 12, 'oxido') for x, d in ((.55, 13.2), (-.55, 20.4))] if P.lv < 2 else None
def extraR(o):
    comunes(o); P, Y, c = o.P, o.Y, o.c; d1, d2 = P.lv == 0, P.lv < 2; e = .003 if d2 else .008; q0, q1 = c.pu[0][0]-.67, c.pu[0][0]+.67; anillo(o, c.ini, c.ini+.26); anillo(o, c.fin-.26, c.fin); persiana(P, Y, .6, 7.4); persiana(P, Y, 18.6, 23.6)
    for s in (1, -1):
        X = (s, 0, 0); S = lambda d, z, k=0.: V((s*(o.xz(z)+k), Y(d), z))
        for a, b, i, j in ((7.25, q0, 0, 1), (q1, 16.95, 1, 0)):                 # el blanco baja en el centro, con los extremos en chaflan
            for z0, z1, k0, k1 in ((.50, .55, .06, .10), (.55, .985, .10, .42)): lamina(P, [S(a-i*0+j*0+(k0 if i == 0 else 0), z0, e), S(b-(k0 if j == 0 else 0), z0, e), S(b-(k1 if j == 0 else 0), z1, e), S(a+(k1 if i == 0 else 0), z1, e)], 'blanco', X)
        lamina(P, [S(q0, .50, e), S(q1, .50, e), S(q1, .55, e), S(q1, .60, e), S(q0, .60, e), S(q0, .55, e)], 'blanco', X)
        for a, b, m in ((7.50, 8.0, 1), (16.05, 15.55, -1)): lamina(P, [S(a-m*.07, 1.99, .0016 if d2 else .005), S(b-m*.05, 1.99, .0016 if d2 else .005), S(b-m*.05, 1.49, .0016 if d2 else .005)], 'azul', X)          # chaflan de la banda
        for d in (8.35, 14.75): P.box(S(d-.16, 3.13, -.01), S(d+.16, 3.27, .004), 'visor', 0) if d2 else None
    P.box((-.95, Y(8.4), 3.95), (.95, Y(11.35), 4.164), 'cofre', .03 if d1 else 0); P.box((-.95, Y(12.25), 3.95), (.95, Y(15.2), 4.164), 'cofre', .03 if d1 else 0)          # los dos grupos electrogenos
    for a in (8.4, 12.25):
        for k in range(8 if d1 else 0): P.box((-.80, Y(a+.25+.14*k), 4.155), (.80, Y(a+.32+.14*k), 4.172), 'negro', 0)
        if d2: P.lathe((0, Y(a+2.2), 4.12), (0, 0, 1), [(.42, 0), (.42, .045), (.38, .048), (.36, .02), (0, .02)], 24, 'hierro'); P.cyl((.62, Y(a+1.6), 4.08), (.62, Y(a+1.6), 4.158), .06, 10, 'oxido')
# ================= COCHES =================
def puerta(d, z0=.80, z1=3.08, w=(1.92, 2.82)): return (d, .66, z0, z1, 1, (.20, *w), 'blanco')
W2, H2 = (-1.0, -.53, .53, 1.0), .222; F = lambda a, b, n, g=0: (a, b, n, W2, 'asiento', g, H2); motor = lambda P: u.bogie(P, 2.50, .425, True); libre = lambda P: u.bogie(P, 2.50, .425, False)
def coche(t, e1, L, p, ven, pu, **k):
    d = dict(E1=e1, E2=L-e1, sec=sec, za=1.10, zb=3.10, zt=3.60, ini=.18, fin=L-.18, radio=.425, emp=2.50, gap=1.90, zgap=.98, zs=1.27, zc=3.36, ze=1.04, int0=.32, r_ven=.09, r_pu=.08, marco='goma', onda=3, corre=1.36, pu=pu, rej=(), techo_=[], ven=(ven, ven)); d.update(k); return u.Coche(t, **d)
v = lambda a, n, w=1.27: [(a+1.9*i, a+1.9*i+w, *VZ) for i in range(n)]
COCHES = [coche('M', E1, LM, PM, v(4.75, 6)+[(16.15, 16.52, *VZ)]+v(21.65, 2), [puerta(19.39)], piv=(-PM/2, PM/2), ini=D, motor=True, cabina=True, int0=4.15, morro=M, vidrios=dict(luna='hueco', faro='hueco', alto='hueco', marca='nada'), mando=1.78, zcab=1.55, punta='blanco', bogie=motor, extra=extraM, banda=[(4.28, 18.55, *ZB), (20.22, 25.36, *ZB)], cortes=[8.26, 13.96, 18.5, 23.22], fal=(D1+1.95, D1+PM-1.95), rej=(1, 2, 4, 5), techo_=[('v', 14.4, 0), ('v', 15.6, 0), ('r', 16.6, 9)],
  letras=[('renfe', 4.75, 1.77), ('md', 4.95, 1.587), ('renfe', 20.45, 1.77), ('md', 20.6, 1.587), ('m_M', 4.75, 1.085), ('m_L', 7.6, 1.085), ('caf', 6.55, 1.08)], filas=[F(4.5, 16.9, 13), F(21.35, 25.25, 4)], mamparas=[(17.15, .40, 'mampara'), (18.55, .40, 'mampara'), (20.25, .40, 'mampara'), (21.25, .40, 'mampara')], muebles=[((.45, 17.2, 1.27), (1.38, 18.45, 3.0), 'mampara'), ((-1.38, 20.3, 1.27), (-.45, 21.2, 3.0), 'mampara')]),
 coche('R', LR/2, LR, PR, v(1.04, 2)+[(4.84, 6.6, *VZ), (12.38, 13.42, 1.56, 2.34), (15.1, 15.4, 1.56, 2.34), (8.3, 9.75, 1.56, 2.34)]+v(16.48, 4), [puerta(11.10, .68, 2.94, (1.52, 2.36))], piv=(-PR/2, PR/2), bogie=libre, extra=extraR, bajo=(7.75, 15.75, .79), fal=(LR/2-PR/2+1.95, LR/2+PR/2-1.95), rej=(0, 8), cortes=[4.55, 10.25, 14.4, 19.93],
  banda=[(.48, 7.43, *ZB), (7.43, 7.95, 1.99, 2.82), (7.95, 10.33, 1.49, 2.82), (11.87, 15.6, 1.49, 2.82), (15.6, 16.12, 1.99, 2.82), (16.12, 23.75, *ZB)], letras=[('renfe', 17.9, 1.77), ('md', 18.1, 1.587), ('m_R', 7.6, 1.085), ('caf', 18.6, 1.08)],
  filas=[F(.55, 4.35, 4), F(14.7, 15.6, 1), F(16.05, 23.75, 8)], mamparas=[(4.5, .40, 'mampara')], muebles=[((-1.38, 4.7, 1.27), (-.45, 6.9, 2.0), 'mampara'), ((-1.38, 8.3, .79), (.20, 10.2, 2.95), 'mampara'), ((-1.38, 12.0, .79), (-.70, 13.2, 2.4), 'gris'), ((.55, 12.1, .79), (1.36, 13.3, 1.75), 'mesa')])]
INFO = {'M': ('Coche motor con cabina', 54.6, 66), 'R': ('Remolque intermedio con piso bajo, aseo adaptado y bicicletas', 47.7, 52)}
FORMA = [('M', 0), ('R', 0), ('M', 1)]
DATOS = dict(id='renfe_599', nombre='Serie 599', tipo='unidad_diesel', servicio=['media_distancia'], potencia_kw=1528, esfuerzo_arranque_kn=155, velocidad_max_kmh=160, ancho_variable=False, unidades_acoplables_max=3, notas='CAF, Media Distancia, hermana diésel de la 449. Del manual de conducción de Renfe: 75,93 m, 156,9 t, cuatro motores de 382 kW, 155 kN al arrancar, 160 km/h, 184 plazas y una de silla de ruedas, y 17,734 y 18 m entre pivotes. En el tren real los dos coches motores difieren un poco (68 y 64 plazas, porque uno lleva aseo); aquí son el mismo, con la media. El último coche va girado 180°.')
R9, R5 = (1500, 900), (1900, 420)
VISTAS = {'tres_cuartos': ((-8.2, -7.0, 2.2), (-.2, 4.6, 1.95), 36, R9, FORMA[:2], 0), 'morro': ((-4.6, -2.6, 2.0), (-.3, 2.6, 1.75), 40, R9, FORMA[:1], 0), 'frente': ((0, -30, 2.0), (0, 0, 2.05), 135, (1000, 950), FORMA[:1], 0), 'o_motor': ((-60, LM/2, 2.15), (0, LM/2, 2.15), 26.6, R5, FORMA[:1], 0), 'o_remolque': ((-60, LM+LR/2, 2.15), (0, LM+LR/2, 2.15), 25.4, R5, FORMA, 0), 'o_tren': ((-130, LT/2, 2.2), (0, LT/2, 2.2), 78, (1900, 160), FORMA, 0),
 'remolque': ((-13, LM-4, 2.9), (0, LM+8.5, 1.9), 34, R9, FORMA, 0), 'puertas': ((-6.2, LM+7.6, 2.3), (-1.0, LM+11.4, 1.6), 32, R9, FORMA[:2], 1), 'interior': ((-4.6, 8.0, 2.9), (-.2, 10.8, 2.1), 34, R9, FORMA[:1], 0), 'bogie': ((-5.2, 2.6, 1.1), (-1.0, 5.4, .8), 34, R9, FORMA[:1], 0), 'techo': ((-8, 22, 9.5), (0, 33.5, 3.4), 34, R9, FORMA, 0), 'tren': ((-24, -18, 7), (0, 18, .8), 34, (1900, 850), FORMA, 0)}
def main():
    a = sys.argv[1:]; todo = not a
    if todo or 'textura' in a: A.pintar()
    if todo or 'ficha' in a: u.ficha(U, COCHES, 'unidades/renfe_599', dict(DATOS), INFO, [('Unidad de tres coches', FORMA)])
    if todo or 'modelo' in a: u.generar(U, COCHES, a)
    if todo or 'verificar' in a: u.verificar(U, COCHES, 'unidades/renfe_599', 2.94, 4.168)
    if 'render' in a: u.vistas(U, COCHES, VISTAS, a)
if __name__ == '__main__': main()
