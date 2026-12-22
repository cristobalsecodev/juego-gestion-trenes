"""Lo que comparten los vagones abiertos de dos ejes X7 y X8: chapas, bastidor, piso, interior oxidado y carga de troncos.
El rodaje viene de la M1; los topes, el atlas y el montaje, de la MMC3; los troncos, del XX."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../renfe_m1/fuente'))
import dos_ejes as de; from dos_ejes import pl, V, sin, cos, pi, B; co = pl.co; R = '@rojo'; ZB = .92
xx = co.cargar('modelo_xx', co.RAIZ+'/vagones/renfe_xx/fuente/modelo.py')
def interior(tono):
    """textura del interior: chapa oxidada y rascada, con algo de la pintura"""
    def f(h, N=4096):
        ruido, mix, sm, rgb = co.ruido, co.mix, co.sm, co.rgb; n = ruido(h, N, 34, 60, 510); st = ruido(h, N, 60, 3, 512); g = ruido(h, N, 2.5, 2.5, 511); c = mix(np.broadcast_to(rgb('#5a3f32'), (h, N, 3)), rgb('#86583c'), np.clip(.4+.2*n+.12*g, 0, 1))
        c = mix(c, rgb(tono), np.clip(sm(.9, 1.9, .8*ruido(h, N, 60, 45, 514)+.55*ruido(h, N, 9, 5, 515)+.35*g+.4*st)*.6, 0, .6)); return mix(c, rgb('#8f8578'), np.clip(.12+.16*st, 0, .5)), .7+.07*n, .15*g+.3*st
    return f
def paredes(P, tex, XI, YI, piso, zt, e=.012):
    """costados y testeros: chapa por fuera y por dentro, y piso ondulado"""
    lv = P.lv; nz = (7, 5, 2)[lv]; XE, YE = XI+e, YI+e; zt += .01
    for s in (1, -1):
        P.chapa((s*XE, -YE, piso-.06), (s*XE, YE, piso-.06), (s*XE, YE, zt), (s*XE, -YE, zt), (36, 18, 4)[lv], nz, '@lado', (s, 0, 0)); P.chapa((s*XI, -YI, piso), (s*XI, YI, piso), (s*XI, YI, zt), (s*XI, -YI, zt), (28, 14, 4)[lv], nz, '@int', (-s, 0, 0))
        q = [(-XE, .88), (XE, .88), (XE, zt), (-XE, zt)]; P.chapa(*[(x, s*YE, z) for x, z in q], (10, 6, 2)[lv], nz, '#uv', (0, s, 0), [(*tex.uv_frente(x, z, s), 0) for x, z in q]); P.chapa((-XI, s*YI, piso), (XI, s*YI, piso), (XI, s*YI, zt), (-XI, s*YI, zt), (10, 6, 2)[lv], nz, '@int', (0, -s, 0))
    n = (24, 12, 1)[lv]; a = 2*YI/n                                             # ondas de lado a lado, como en el plano
    for i in range(n):
        y = -YI+i*a
        if lv == 2: P.chapa((-XI, -YI, piso), (XI, -YI, piso), (XI, YI, piso), (-XI, YI, piso), 2, 4, '@int', (0, 0, 1)); continue
        pf = [(0, 0), (.55, 0), (.65, -.02), (.90, -.02), (1, 0)]
        for (u0, h0), (u1, h1) in zip(pf, pf[1:]): P.chapa((-XI, y+u0*a, piso+h0), (XI, y+u0*a, piso+h0), (XI, y+u1*a, piso+h1), (-XI, y+u1*a, piso+h1), 3, 1, '@int', (0, 0, 1))
    P.chapa((-XE, -YE, piso-.05), (XE, -YE, piso-.05), (XE, YE, piso-.05), (-XE, YE, piso-.05), (10, 5, 1)[lv], (4, 2, 1)[lv], B, (0, 0, -1))
def aro(P, a, b, za, zb, x, s, r=.016, col=R):
    """cordon redondo alrededor de una hoja de puerta"""
    if P.lv < 2: L = co.geo.roundpoly([(a, za), (b, za), (b, zb), (a, zb)], .06, (3, 1)[P.lv]); P.tube(pl.anillo([(s*x, u, v) for u, v in L]), r, (6, 4)[P.lv], col)
def argolla(P, c, s):
    if P.lv == 0: P.tube(pl.anillo([(c[0]+s[0]*.008, c[1]+s[1]*.008, c[2])]+[(c[0]+s[0]*.012+s[1]*.028*sin(t), c[1]+s[1]*.012+s[0]*.028*sin(t), c[2]-.03+.034*cos(t)) for t in (pi/3*k for k in range(1, 6))]), .007, 5, R)
def bastidor(P, XE, YT, ys, zp):
    """largueros en I con su tirante, traviesas en las y dadas, larguerillo exterior y traviesas de topes. zp: cara de abajo del piso"""
    lv = P.lv; d1, d2 = lv == 0, lv < 2; xl = 1.04
    for s in (1, -1):
        for z0, z1, a in ((ZB, ZB+.018, .055), (zp-.018, zp, .055), (ZB, zp, .008)): P.box((s*xl-a, -YT+.03, z0), (s*xl+a, YT-.03, z1), B, 0)
        for a, b in (((-2.05, ZB), (-.95, .60)), ((-.95, .60), (.95, .60)), ((.95, .60), (2.05, ZB))): P.viga((s*xl, *a), (s*xl, *b), .09, .07, (0, -(b[1]-a[1]), b[0]-a[0]), B, .004 if d1 else 0)
        for y in (-.90, .90): P.box((s*xl-.035, y-.05, .62), (s*xl+.035, y+.05, ZB+.01), B, .004 if d1 else 0)
        P.box((s*(XE-.07), -YT+.02, zp-.05), (s*(XE-.001), YT-.02, zp), R, 0)
        for y in ys if d2 else (): P.prism([(s*xl, .95), (s*(xl+.05), .95), (s*(XE-.03), zp-.06), (s*(XE-.03), zp), (s*xl, zp)], 'y', y-.012, y+.012, B)
    P.box((-.13, -YT+.04, .95), (.13, YT-.04, zp), B, 0)
    for y in ys if d2 else (-2., 2.): P.box((-1.03, y-.045, .97), (1.03, y+.045, zp), B, 0)
    for e in (1, -1): a, b = sorted((e*(YT-.014), e*(YT-.06))); P.box((-XE+.01, a, .88), (XE-.01, b, zp), B, 0)
    if d2: P.tube([(.42, -YT+.03, .90), (.42, -3.9, .90), (.30, -3.5, .90), (.30, 3.5, .90), (.42, 3.9, .90), (.42, YT-.03, .90)], .02, 7, B, bend=.12)
def bajos(P, YT, TOPES, col=R):
    """topes, enganche, rodaje y freno"""
    for M in (pl.Matrix(), pl.ROT): P.M = M; pl.topes(P, -YT, -TOPES/2, 1.03, 'rect', col); pl.enganche(P, -YT, 1.0)
    P.M = pl.Matrix(); de.freno(P, .1, ZB+.05); [de.suspension(P, y, ZB) for y in (-3., 3.)]
def estribo(P, x, y, z1, s, col=R):
    pl.estribo(P, x, y, z1, s, col)
def troncos(XI, YI, piso, fase=0.):
    """carga(lv) con los troncos del XX, apilados para esta caja"""
    xx.XI, xx.YI, xx.YM, xx.PISO = XI, YI, YI-.03, piso; xx.cima = lambda y: 3.43+.06*sin(1.3*y+fase)+.05*sin(3.1*y+2+fase)-.20*max(0, (abs(y)-YI+1.1)/1.1); T = xx.apilar(); print('troncos', len(T)); M = []
    def f(lv): M or M.append(xx.mat_madera()); return xx.carga(lv, M[0], T)
    return f
def generar(nombre, sigla, sal, tex, partes, XI, YI, piso, fase=0.): xx.SAL = sal; pl.generar(nombre, sigla, sal, tex, 6.0, partes, troncos(XI, YI, piso, fase), de.R2)
def verificar(nombre, ficha, sal, maximos, ancho, alto, XI, YI, piso):
    """ademas de lo comun: interior de la ficha, troncos dentro de la caja y que no se vea el piso entre ellos"""
    import bpy, json; f = json.load(open(f'{co.RAIZ}/../datos/vagones/{ficha}.json')); assert abs(2*XI-f['ancho_util_m']) < .001 and abs(2*YI-f['largo_util_m']) < .001 and abs(4*XI*YI*2-f['volumen_m3']) < 1, 'interior'
    pl.verificar(nombre, ficha, sal, maximos, ancho, alto, suelta=False)
    def rayo(o, d): h = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), o, d); return h[1], (h[4].name if h[0] else None)
    for k in (0, 1, 2):
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{sal}/{nombre}_LOD{k}.glb'); bpy.context.view_layer.update(); q = f'_LOD{k}' if k else ''; O = bpy.data.objects[f'Carga{q}']; kb = O.data.shape_keys.key_blocks; a, b = [np.array([p.co[:] for p in kb[m].data]) for m in (0, 'Vaciado')]
        assert np.abs(a[:, 0]).max() < XI and np.abs(a[:, 1]).max() < YI and np.abs(a[:, :2]-b[:, :2]).max() < 1e-4, 'los troncos se salen de la caja'; assert 3.35 < a[:, 2].max() < 3.62 and b[:, 2].max() < 1.8 and b[:, 2].min() > piso-.03, 'altura de la carga'
        for t in (0, .5): kb['Vaciado'].value = t; bpy.context.view_layer.update(); v = [rayo((x, y, 6), (0, 0, -1))[1] for x in (-.8, 0, .8) for y in np.linspace(-YI+.3, YI-.3, 50)]; assert sum(n != O.name for n in v)/len(v) < .015, 'se ve el piso'
        O.hide_set(True); O.hide_viewport = True; bpy.context.view_layer.update(); p, _ = rayo((.3, .2, 6), (0, 0, -1)); assert abs(p.z-piso) < .025, 'altura del piso'
        p, r = [rayo((0, .2, 2.1), (e, 0, 0))[0] for e in (1, -1)]; assert abs(p.x-r.x-2*XI) < .01, 'anchura interior'; p, r = [rayo((.2, 0, 2.1), (0, e, 0))[0] for e in (1, -1)]; assert abs(p.y-r.y-2*YI) < .01, 'largo interior'
def render(nombre, sigla, vistas, extra=()):
    """vista@Vaciado baja los troncos; vista@vacio los oculta"""
    import bpy; r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py'); sal = f'{co.RAIZ}/vagones/{nombre.lower()}/fuente/salida'
    for a in sys.argv[1:] or list(vistas):
        k, _, n = a.partition('@'); bpy.ops.wm.open_mainfile(filepath=f'{sal}/{nombre}.blend', use_scripts=False, load_ui=False); c = bpy.data.objects['Carga']
        if n == 'Vaciado': c.data.shape_keys.key_blocks['Vaciado'].value = 1
        elif n: c.hide_render = True
        r.DEST = sal; r.V = {k if k != 'lateral' else 'lado': vistas[k]}; r.shoot(sigla+('_'+n if n else ''), list(r.V))
