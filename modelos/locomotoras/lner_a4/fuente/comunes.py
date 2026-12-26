"""Lo que comparten la maquina y el tender de la A4: cotas, colores y utiles de chapa. Metros, Z arriba, frente hacia -Y; distancias d desde el plano de topes delantero."""
import os, sys, math, json, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI+'/../../comun')
import maquina as m, hoja as h, piezas as p, bogies as b, vapor as v; from maquina import NS, V; from hoja import letrero, lineas, rgb
from mathutils import Matrix
sin, cos, pi = math.sin, math.cos, math.pi
LARGO = 21.650; EJES = (1.540, 3.445, 5.121, 7.331, 9.541, 12.437); EJES_T = (15.222, 16.822, 18.498, 20.098)          # ejes de la maquina (dos libres, tres acoplados y uno libre) y del tender
OM, OT, BAR = 7.331, 17.660, 13.950                                      # origen de cada modelo y punto de enganche entre los dos
RM, RB, RC, RT = 1.016, .4825, .559, .635                                # radios: motrices, bogie, eje trasero y tender
ZE = 1.05                                                                # altura de los topes y del enganche en el juego
AZUL, NEGRO, BLANCO, CREMA = '#17458a', '#101113', '#dfe0da', '#e9e2c0'
PAL = {'azul':(AZUL,.27,0), 'negro':(NEGRO,.30,.05), 'mate':('#17181a',.62,.05), 'techo':('#2b2d30',.55,.05), 'rueda':('#15161a',.34,.1), 'llanta':('#191a1c',.36,.15), 'pulido':('#c6c8c8',.20,1), 'biela':('#a9aaa5',.30,.85), 'biela_o':('#8a8b87',.36,.85), 'bastidor':('#141517',.5,.1), 'cofre':('#1a1b1d',.5,.1), 'hierro':('#2a2b2d',.5,.4),
       'laton':('#a78d5a',.24,.9), 'cobre':('#a0654a',.32,.9), 'crema':(CREMA,.45,0), 'marco':('#a8945c',.45,0), 'carbon_o':('#0c0c0e',.8,0), 'blanco':('#e6e5dc',.35,0), 'tira':('#3a3c40',.75,.1), 'carbon':('#17171a',.42,.15), 'madera':('#6e4a2c',.5,0), 'interior':('#1d1f22',.6,0), 'crema_i':('#cfc7a4',.6,0), 'rojo_p':('#a3241c',.4,0), 'naranja':('#c8521c',.45,0), 'optica':('#d8dcdc',.10,.9), 'fondo':('#060607',.9,0)}
def chapa(o, s, q, hue=(), x=None, uv=None, dorso=True, g=.012):
    """plancha vertical de costado: contorno q = [(d, z)], x(d) o numero. Con textura del costado y, si se ve por detras, su dorso"""
    f = x if callable(x) else (lambda d: x); C = o.C; i = 0 if s > 0 else 1; e = .01
    def pon(k, n, uvf):
        polys = [[V((*r, 0)) for r in t] for t in [q]+list(hue)]; pts = [r for t in [q]+list(hue) for r in t]
        for t in m.tessellate_polygon(polys):
            C.cara([(s*(f(pts[j][0])-k), o.Y(pts[j][0]), pts[j][1]) for j in t], [V((s*n, -s*n*s*(f(pts[j][0]+e)-f(pts[j][0]-e))/(2*e), 0)).normalized() for j in t], [uvf(*pts[j]) for j in t])
    tex = m.tex; pon(0, 1, uv or (lambda d, z: tex.uv_lado(d, z, i)))
    if dorso and o.d2: w = tex.sw('mate'); pon(g, -1, lambda d, z: w)
def ovalo(P, k, c, der, arr, out, a, b_, g=.010, col='laton'):
    """placa ovalada en relieve con su rotulo: a, b_, semiejes"""
    c, d, u_, n = V(c), V(der).normalized(), V(arr).normalized(), V(out).normalized(); N = (28, 14, 8)[P.lv]; T = [2*pi*i/N for i in range(N)]; tex = m.tex; R = tex.rect(k); w, h_ = tex.ancho(k), tex.alto(k)
    if P.lv < 2: P.loft([[c+n*e+d*(a*q*cos(t))+u_*(b_*q*sin(t)) for t in T] for e, q in ((-.004, 1), (g*.7, 1), (g, .95))], col)
    m.lamina(P, [c+n*(g+.0012)+d*(a*.95*cos(t))+u_*(b_*.95*sin(t)) for t in T], '#uv', n, [tex.uv_rect(R, .5+a*.95*cos(t)/w, .5+b_*.95*sin(t)/h_) for t in T])
def pega(L, i, fn, a, z, w, h_, fondo, e=4):
    """pinta en el costado lo que se dibujaria en un rotulo de w x h_ m con centro en (a, z). En el derecho va en espejo, para que se lea bien"""
    from PIL import Image, ImageDraw, ImageOps
    x, y = np.round(L.px([(a-w/2, z+h_/2)])[0]).astype(int); n = (int(w*L.K), int(h_*L.K)); im = Image.new('RGB', (n[0]*e, n[1]*e), fondo); fn(im, ImageDraw.Draw(im), L.K*e); im = ImageOps.mirror(im) if i else im; L.c[y:y+n[1], x:x+n[0]] = np.asarray(im.resize(n, Image.LANCZOS), np.float32)
