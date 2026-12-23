"""Portabobinas con toldo deslizante Renfe JJ5 (Shimms): el bastidor y las cunas de la MMB, de la que procede, con testeros y un toldo que se recoge en un extremo: geometria en tres niveles de detalle.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, extremo 1 hacia -Y, Z = 0 en la cabeza del carril."""
import os, sys, bpy, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_mmc3/fuente'))
import plataforma as pl; from plataforma import V, sin, cos, pi; co = pl.co; tx = co.cargar('texturas_jj5', AQUI+'/texturas.py'); tex = tx.tex; LO, PL, VE = (tex.Z[k] for k in ('lona', 'placas', 'verde'))
mmb = co.cargar('modelo_mmb', co.RAIZ+'/vagones/renfe_mmb/fuente/modelo.py'); mmb.tex = tex
# ---- medidas de la ficha de Renfe
TOPES, PIVOTES, ALTO, INTERIOR, ABRE = 12.04, 7.00, 4.26, 10.8, 10.0
# ---- medidas supuestas (ver README)
YT = mmb.YT; SEC = [(1.525, 1.24), (1.525, 1.40), (1.50, 2.25), (1.475, 3.12), (1.435, 3.52), (1.31, 3.88), (1.03, 4.11), (.55, 4.215), (0, ALTO-.02)]          # media seccion del toldo, de abajo arriba
Y0, Y1 = -INTERIOR/2+.18, INTERIOR/2-.18; PW = .66; REC = (Y1-Y0)-ABRE-.08               # toldo cerrado, ancho de las placas y largo que ocupa recogido
LS = np.concatenate([[0], np.cumsum([np.hypot(a[0]-b[0], a[1]-b[1]) for a, b in zip(SEC, SEC[1:])])]); LS = LS/LS[-1]
def seccion(lv): return SEC if lv < 2 else [SEC[i] for i in (0, 3, 5, 8)]
def vuelta(lv, d=0.):
    """seccion entera, de +X a -X, metida d hacia dentro: (x, z, v)"""
    q = [(x-d*(x > .01), z-d*(z > 3.6), float(np.interp(z, [s[1] for s in SEC], LS))) for x, z in seccion(lv)]; return q+[(-x, z, v) for x, z, v in q[-2::-1]]
def zona(P, n, Z, k=1.):
    """pinta con una zona lisa las caras puestas desde n"""
    for i in range(n, len(P.f)): q = [P.v[j] for j in P.f[i]]; m = (q[1]-q[0]).cross(q[2]-q[0]); e = max(range(3), key=lambda a: abs(m[a])); r = [a for a in (1, 0, 2) if a != e]; P.uvq[i] = [tex.uv_zona(Z, v[r[0]]*k+3, v[r[1]]*k) for v in q]; P.c[i] = '#uv'
def placa(P, s, y, x, cual):
    """placa verde de un costado, con sus rotulos; y = centro, cual = 0 la izquierda y 1 la derecha segun se mira"""
    w, h = PW, tx.PZ[1]; z0 = 1.50; n = len(P.f); P.box((s*(x-.012), y-w/2, z0), (s*x, y+w/2, z0+h), '@rojo', 0); zona(P, n, VE); k = (PL[1]-6)/h/tex.K; u0 = cual*tx.PZ[0]*k
    q = [(-w/2, z0), (w/2, z0), (w/2, z0+h), (-w/2, z0+h)]; P.uvq[len(P.f)] = [tex.uv_zona(PL, u0+(a/w+.5)*tx.PZ[0]*k, (z0+h-b)*k) for a, b in q]; P.ab.add(P.npr); P.add([(s*(x+.001), y+s*a, b) for a, b in q], [(0, 1, 2, 3)], '#uv')
def cierre(P, s, y, z, e):
    """cierre naranja; e = hacia donde esta el testero"""
    P.prism([(y+a*e, z+b) for a, b in ((-.16, -.03), (.05, -.05), (.10, .02), (.08, .16), (.03, .17), (.02, .05), (-.16, .04))], 'x', s*1.535, s*1.562, 'amarillo', .004 if P.lv == 0 else 0)
def arco(P, y0, y1, g, n0=None):
    """aro verde de chapa que sobresale g del toldo"""
    n = len(P.f); P.loft([[(x+g*np.sign(x)*(abs(x) > .01), y, z+g*(z > 3.6)), (x+g*np.sign(x)*(abs(x) > .01), y_, z+g*(z > 3.6)), (x-.05*np.sign(x), y_, z-.05*(z > 3.6)), (x-.05*np.sign(x), y, z-.05*(z > 3.6))] for x, z, _ in vuelta(P.lv) for y, y_ in ((y0, y1),)], '@rojo'); zona(P, n, VE)
def testeros(P):
    d1, d2 = P.lv == 0, P.lv < 2; q = vuelta(P.lv)
    for e in (-1, 1):
        ya, yb = e*(INTERIOR/2), e*(INTERIOR/2+.05); n = len(P.f); P.prism([(x, max(z, 1.30)) for x, z, _ in q], 'y', min(ya, yb), max(ya, yb), '@rojo'); arco(P, *sorted((e*(INTERIOR/2-.10), e*(INTERIOR/2+.06))), .02)
        for x in (-.95, -.32, .32, .95) if d2 else (): P.box((x-.05, min(yb, yb+e*.05), 1.30), (x+.05, max(yb, yb+e*.05), float(np.interp(-abs(x), [-t[0] for t in SEC], [t[1] for t in SEC]))-.05), '@rojo', .004 if d1 else 0)
        for z in (1.36, 2.6) if d2 else (): P.box((-1.44, min(yb, yb+e*.03), z), (1.44, max(yb, yb+e*.03), z+.08), '@rojo', 0)
        zona(P, n, VE)
        if d2:
            for s in (1, -1): P.box((s*1.18-.05, min(yb, yb+e*.09), 1.56), (s*1.18+.05, max(yb, yb+e*.09), 1.72), 'rojo', .004)
    P_ = [(s, y) for s in (1, -1) for y in (Y0+PW/2,)]
    for s, y in P_: placa(P, s, y, 1.566, int(s*y > 0))
def toldo(P):
    d1, d2 = P.lv == 0, P.lv < 2; m = (3, 2, 1)[P.lv]; N = 12*m; Y = [Y0+(Y1-Y0)*i/N for i in range(N+1)]
    for d, sg in ((0, 1), (.012, -1)):                                          # lona por fuera y por dentro
        q = vuelta(P.lv, d); w = len(q); vs = [(x, y, z) for y in Y for x, z, _ in q]; fs = [(j*w+i, (j+1)*w+i, (j+1)*w+i+1, j*w+i+1)[::sg] for j in range(N) for i in range(w-1)]; P.ab.add(P.npr)
        def uv(k): j, i = divmod(k, w); s = 1 if i < w//2 else -1; return j, i
        for f in fs:
            s = 1 if min(uv(k)[1] for k in f) < w//2 else -1; P.uvq[len(P.f)+fs.index(f)] = [tex.uv_zona(LO, s*Y[uv(k)[0]]+tx.L2, q[uv(k)[1]][2]*(tx.HL-6)/tex.K) for k in f]
        P.add(vs, fs, '#uv')
    arco(P, Y1-.10, Y1+.03, .014)                                               # portico que corre con la lona
    for s in (1, -1):
        placa(P, s, Y1-PW/2, 1.542, int(s > 0))
        for z in (1.62, 3.0) if d2 else (): cierre(P, s, Y1-.02, z, 1)
    def forma(o):
        """clave Recogido: la lona se pliega en acordeon contra el testero 1 y el portico la sigue"""
        o.shape_key_add(name='Basis'); c = o.shape_key_add(name='Recogido'); n = len(o.data.vertices); p = np.empty(3*n, np.float32); o.data.vertices.foreach_get('co', p); p = p.reshape(-1, 3); r = p.copy(); D = Y1-Y0-REC
        lona = np.zeros(n, bool)
        for f in o.data.polygons:
            if f.index < k_caras: lona[list(f.vertices)] = True
        j = np.round((p[:, 1]-Y0)/(Y1-Y0)*N); t = .12*(j % 2)*(j < N) if m > 1 else .06*(j % 2)*(j < N); t = t*np.clip((p[:, 2]-1.42)/.6, 0, 1); L = lona; ry = Y0+(p[:, 1]-Y0)*REC/(Y1-Y0)
        r[L, 1] = ry[L]; r[L, 0] -= np.sign(p[L, 0])*t[L]*(np.abs(p[L, 0]) > .01); r[L, 2] -= (t*np.clip((p[:, 2]-3.0)/1.0, 0, 1))[L]; r[~L, 1] -= D
        c.data.foreach_set('co', r.ravel()); c.value = 0
    k_caras = 2*N*(len(vuelta(P.lv))-1); return forma
def caja(P): mmb.bastidor(P); testeros(P)
def animar(O):
    """Toldo_abrir: la clave Recogido, de 0 a 1"""
    k = O['Toldo'].data.shape_keys; act = bpy.data.actions.new('Toldo_abrir|Toldo'); k.animation_data_create(); k.animation_data.action = act; c = k.key_blocks['Recogido']
    for f in range(1, 92, 10): v = (f-1)/90; c.value = v*v*(3-2*v); c.keyframe_insert('value', frame=f)
    slot = k.animation_data.action_slot; k.animation_data.action = None; tr = k.animation_data.nla_tracks.new(); tr.name = 'Toldo_abrir'; st = tr.strips.new('Toldo_abrir', 1, act); st.action_slot = slot; tr.mute = True; c.value = 0
if __name__ == '__main__': pl.generar('Renfe_JJ5', 'JJ5', SAL, tex, PIVOTES, {'Caja': caja, 'Detalles': mmb.detalles, 'Toldo': toldo}, mmb.APOYO, pistas=animar)
