"""Lo que comparten las plataformas y los vagones de dos ejes de Renfe (MMC3, MM2, MMB, M1, X7, X8): atlas de textura, topes, enganche, freno, montaje y exportacion.
La pintura y la exportacion vienen de la MM1; el bogie Y-21 y las ruedas, de la TT4."""
import bpy, os, sys, math, time, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../renfe_mm1/fuente'))
import comun as co; from mathutils import Vector as V, Matrix; from PIL import Image, ImageDraw, ImageFont
P3, geo = co.P3, co.geo; sin, cos, pi = math.sin, math.cos, math.pi; ROT = Matrix.Rotation(pi, 4, 'Z'); EMPATE, RR = 2.0, co.tt4.RR; FT = '/usr/share/fonts/truetype/liberation/LiberationSans-'
PAL = {'negro':('#141312',.7,0),'acero':('#85827d',.38,.9),'pulido':('#c3c4c4',.2,1),'rueda':('#3a2c25',.75,.25),'muelle':('#3d2b24',.62,.2),'goma':('#121212',.85,0),'hierro':('#4c443d',.6,.5),'naranja':('#7e4329',.7,.1),
 'blanco':('#d9d6cc',.5,0),'tope':('#2b2a29',.42,.5),'grasa':('#1a1714',.35,.1),'amarillo':('#d9a514',.5,0),'polvo':('#33291f',.85,0),'zapata':('#4a3a30',.8,.3),'rojo':('#a3271f',.5,0),'azul':('#2c5f9c',.5,0),'cristal':('#1c2629',.08,0)}

def digito(n):                                                     # digito de control UIC
    t = 0
    for i, c in enumerate(n): d = int(c)*(2 if i % 2 == 0 else 1); t += d//10+d % 10
    return str(-t % 10)

class Atlas:
    """4096 px: cada costado en dos tiras (mitad izquierda y mitad derecha, segun se mira), pintura principal, bajos, piso y paleta.
    entero: el costado cabe en una sola tira de 9,6 m. relieve(r, z): estampado de la chapa, para las normales. frente: (semiancho, z0, z1, rotulos) del testero, en su propia zona (uv_frente).
    largo: metros de cada tira. iguales: los dos costados comparten textura. lado: [(z, tonos)], pintura del costado por encima de cada altura. zonas: {nombre: (alto, tonos o funcion como piso)}, otras pinturas (uv_zona(tex.Z[nombre], ...))"""
    N = 4096; LM = 9.6; K = N/LM; PC = 60; relieve_frente = None                 # relieve_frente: como relieve, para el testero
    def __init__(s, z0, z1, piso=420, entero=False, relieve=None, frente=None, largo=9.6, iguales=False, lado=None, zonas=None, altos=(420, 360)):
        s.LM, s.K, s.ig, s.lado = largo, s.N/largo, iguales, lado; s.Z0, s.Z1 = z0, z1; s.HS = int((z1-z0)*s.K); s.ent, s.relieve, s.frente = entero, relieve, frente; y = (2 if entero else 4)//(2 if iguales else 1)*(s.HS+8); a, b = altos; s.ROJO = (y, a); s.SUCIO = (y+a+8, b); s.INT = (y+a+b+16, piso); y += a+b+24+piso; s.Z = {}; s.zonas = zonas or {}
        for k, (h, _) in s.zonas.items(): s.Z[k] = (y, h); y += h+8
        s.PY = y; s.names = list(PAL); s.H = 2048 if s.PY+s.PC <= 2048 else 4096; assert s.PY+s.PC <= s.H, 'el atlas se sale'
        if frente: y = s.PY+s.PC+8; h = int(min((frente[2]-frente[1])*s.K, s.H-y-4)); s.FR = (4, y, int(2*frente[0]*h/(frente[2]-frente[1])), h); assert h > 500, 'no queda sitio para el testero'
    def sw(s, n): return ((s.names.index(n)*s.PC+s.PC/2)/s.N, 1-(s.PY+s.PC/2)/s.H)
    def uv_frente(s, x, z, e): A, z0, z1, _ = s.frente; X, Y, w, h = s.FR; return ((X+2+(-e*x+A)/(2*A)*(w-4))/s.N, 1-(Y+2+(z1-z)/(z1-z0)*(h-4))/s.H)
    def fila(s, sd, der): sd = 1 if s.ig else sd; return (0 if sd > 0 else 1)*(s.HS+8) if s.ent else ((0 if sd > 0 else 2)+der)*(s.HS+8)
    def uv_lado(s, y, z, sd, der=None):
        r = sd*y; der = r > 0 if der is None else der
        if s.ent: return (np.clip((r+s.LM/2)*s.K, 1, s.N-1)/s.N, 1-(s.fila(sd, 0)+np.clip((s.Z1-z)*s.K, 1, s.HS-1))/s.H)
        return (np.clip((r+(0 if der else s.LM))*s.K, 1, s.N-1)/s.N, 1-(s.fila(sd, der)+np.clip((s.Z1-z)*s.K, 1, s.HS-1))/s.H)
    def uv_zona(s, Z, u, v):                                       # metros, con repeticion en espejo
        def esp(t, L): t = abs(t) % (2*L); return min(t, 2*L-t)
        return (np.clip(esp(u, s.LM)*s.K, 2, s.N-2)/s.N, 1-(Z[0]+2+np.clip(esp(v, (Z[1]-6)/s.K)*s.K, 0, Z[1]-6))/s.H)
    def pintar(s, sal, nombre, tonos, bajos, oxido, rotulos, piso, fondo='#262019', dano=.8, mugre=.12):
        """rotulos(T, R): escribe en metros, r = distancia al centro hacia la derecha de quien mira. piso(h) devuelve color, rugosidad y relieve"""
        ruido, mix, sm, rgb = co.ruido, co.mix, co.sm, co.rgb; N, H, K = s.N, s.H, s.K; col = np.zeros((H, N, 3), np.float32)+rgb(tonos[0]); rough = np.full((H, N), .6, np.float32); metal = np.zeros((H, N), np.float32); hgt = np.zeros((H, N), np.float32)
        TO, BA = [rgb(h) for h in tonos], [rgb(h) for h in bajos]; OX, OX2, CB = rgb(oxido), rgb('#7a4327'), rgb(fondo)
        def zona(h, t, seed, mu, k):
            c, r, R, st, m = co.pintura(h, N, t, OX, seed, k); n = ruido(h, N, 30, 30, seed+9); c = mix(c, CB, np.clip(mu+.10*n+.06*st, 0, .7)); g = sm(1.7, 2.05, ruido(h, N, 6, 9, seed+11)*.8+ruido(h, N, 90, 50, seed+12)*.6)*k; return mix(c, OX2, g*.85), r+.15*g, R-.6*g, n, st
        for sd in (1,) if s.ig else (1, -1):
            for der in (0,) if s.ent else (0, 1):
                h = s.HS+8; o = s.fila(sd, der); c, r, R, n, st = zona(h, TO, 100+40*(sd > 0)+13*der, mugre, dano)
                for i, (z_, t) in enumerate(s.lado or ()): k = s.HS-int((z_-s.Z0)*K) if i else h; c_ = zona(h, [rgb(x) for x in t], 100+40*(sd > 0)+13*der+7*i, mugre*(.6 if i else 1), dano*(.4 if i else 1)); c[:k], r[:k], R[:k] = c_[0][:k], c_[1][:k], c_[2][:k]
                z = (s.Z1-(np.arange(h)+.5)/K)[:, None]; c = mix(c, CB, np.clip(.25*sm(.8, .5, z)*(1+.4*n), 0, .5))
                im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); d = ImageDraw.Draw(im); X = lambda q: (q+(s.LM/2 if s.ent else 0 if der else s.LM))*K; Q = lambda q: (s.Z1-q)*K
                def T(x, zz, t, alto, f=(212, 210, 200), tp='Bold', est=1.):
                    if not s.ent and (x > 0) != bool(der): return
                    F = ImageFont.truetype(FT+tp+'.ttf', max(6, int(alto*K*1.38))); w = int(F.getlength(t))+6; m = Image.new('L', (w, int(F.size*1.35))); ImageDraw.Draw(m).text((1, -F.getbbox('H')[1]), t, font=F, fill=255); d.bitmap((int(X(x)), int(Q(zz))), m.resize((max(1, int(w*est)), m.size[1]), Image.LANCZOS), fill=f)
                def Rc(a, b, z0, z1, f=(212, 210, 200), g=3, lleno=None):
                    if s.ent or (a > 0) == bool(der): d.rectangle((X(a), Q(z1), X(b), Q(z0)), outline=f, width=g, fill=lleno)
                Rc.poli = lambda pts, f: d.polygon([(X(a), Q(b)) for a, b in pts], fill=f)
                if s.relieve: R = R+s.relieve(((np.arange(N)+.5)/K-(s.LM/2 if s.ent else 0 if der else s.LM))[None], z)
                rotulos(T, Rc, sd); t = np.asarray(im, np.float32); ch = np.abs(t-np.clip(c, 0, 255)).sum(2) > 10; c = mix(c, t, np.clip(.86-.10*n-.08*st, .45, 1)*ch); q = slice(o, o+h); col[q], rough[q], hgt[q] = c, r, R
        for (y, h), t, seed, mu, k in ((s.ROJO, TO, 200, mugre+.03, dano), (s.SUCIO, BA, 300, .42, .8)):
            c, r, R, n, st = zona(h, t, seed, mu, k); q = slice(y, y+h); col[q], rough[q], hgt[q] = c, r+(.1 if seed > 250 else 0), R+(.12*ruido(h, N, 2.2, 2.2, seed+20) if seed > 250 else 0)
        y, h = s.INT; q = slice(y, y+h); col[q], rough[q], hgt[q] = piso(h) if piso else zona(h, TO, 500, .3, 1.)[:3]
        for i, (k, (_, t)) in enumerate(s.zonas.items()): y, h = s.Z[k]; q = slice(y, y+h); col[q], rough[q], hgt[q] = t(h) if callable(t) else zona(h, [rgb(x) for x in t], 700+40*i, mugre+.03, dano)[:3]
        for i, k in enumerate(s.names): hx, r_, m_ = PAL[k]; q = (slice(s.PY, s.PY+s.PC), slice(i*s.PC, (i+1)*s.PC)); col[q] = rgb(hx); rough[q] = r_; metal[q] = m_
        if s.frente:                                                   # testero con sus rotulos: f(T), con x hacia la derecha de quien mira
            A, z0, z1, f = s.frente; x0, y0, w, h = s.FR; c, r, R, st, m = co.pintura(h, w, TO, OX, 620, .5); n = ruido(h, w, 30, 30, 630); c = mix(c, CB, np.clip(mugre+.03+.10*n+.06*st, 0, .6)); g = sm(1.7, 2.05, ruido(h, w, 6, 9, 640)*.8+ruido(h, w, 90, 50, 641)*.6)*dano; c = mix(c, OX2, g*.85); im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); d = ImageDraw.Draw(im); k = h/(z1-z0)
            def T(x, zz, t, alto, fl=(212, 210, 200), tp='Bold'): d.text(((x+A)/(2*A)*w, (z1-zz)*k), t, font=ImageFont.truetype(FT+tp+'.ttf', int(alto*k*1.38)), fill=fl)
            if s.relieve_frente: R = R+s.relieve_frente(((np.arange(w)+.5)/w*2*A-A)[None], (z1-(np.arange(h)+.5)/k)[:, None])*k/K
            f(T); q = (slice(y0, y0+h), slice(x0, x0+w)); col[q], rough[q], hgt[q] = np.asarray(im, np.float32), r+.15*g, R-.6*g
        os.makedirs(sal, exist_ok=True); co.guardar(sal, nombre, col, rough, metal, hgt)

def tablones(h, N=4096, K=4096/9.6, ancho=.17):
    """piso de madera: tablones cruzados, a lo largo de la tira"""
    ruido, mix, sm, rgb = co.ruido, co.mix, co.sm, co.rgb; g = ruido(h, N, 3, 120, 520); f = ruido(h, N, 1.5, 30, 521); m = ruido(h, N, 50, 50, 522); k = (np.arange(N)/K/ancho).astype(int); t = np.random.default_rng(4).normal(size=k.max()+1)[k][None]; ju = np.abs((np.arange(N)/K) % ancho-ancho/2) > ancho/2-.006
    c = mix(np.broadcast_to(rgb('#6d5a45'), (h, N, 3)), rgb('#9a876b'), np.clip(.4+.18*t+.16*g+.08*f, 0, 1)); c = mix(c, rgb('#3b2e24'), np.clip(.18+.16*m+.12*f, 0, .6)); c[:, ju] *= .3; R = .5*f+.4*g; R[:, ju] -= 3; return c, np.full((h, N), .85, np.float32)+.05*f, R

# ================= PIEZAS =================
def anillo(p): m = (V(p[0])+V(p[-1]))/2; return [m]+list(p)+[m]
def volante(P, c, r, s, col='amarillo', eje=.3):
    n = (20, 12, 7)[P.lv]; c = V(c); P.tube(anillo([c+V((0, r*cos(2*pi*i/n), r*sin(2*pi*i/n))) for i in range(n)]), .014, 7, col); P.cyl(c-V((s*eje, 0, 0)), c+V((s*.015, 0, 0)), .02, 8, 'hierro')
    for i in range(5) if P.lv < 2 else (): a = 2*pi*i/5+.3; P.viga(c, c+V((0, r*cos(a), r*sin(a))), .022, .012, (s, 0, 0), col, .002)
def gancho(P, x, y, z, s):
    """gancho amarillo de arrastre, colgado del larguero"""
    g = [(-.055, .02), (.055, .02), (.04, -.08), (.085, -.15), (.03, -.19), (0, -.15), (-.03, -.19), (-.085, -.15), (-.04, -.08)]; P.prism([(y+a, z+b) for a, b in g], 'x', s*x, s*(x+.03), 'amarillo', .004 if P.lv == 0 else 0)
def topes(P, yt, yb, z=1.03, forma='rect', col='@rojo'):
    """topes hacia -Y: yt = cara de la traviesa, yb = plano de los platos"""
    d1, d2 = P.lv == 0, P.lv < 2
    for s in (1, -1):
        x = .975*s; P.box((x-.19, yt-.022, z-.155), (x+.19, yt+.004, z+.155), col, .006); P.lathe((x, yt-.02, z), (0, -1, 0), [(.155, 0), (.155, .02), (.125, .05), (.125, .33), (.115, .345)] if d2 else [(.14, 0), (.125, .34)], 20, col); P.cyl((x, yt-.32, z), (x, yb+.04, z), .10, 18, 'grasa')
        if forma == 'rect': q = geo.roundpoly([(x-.225, z-.17), (x+.225, z-.17), (x+.225, z+.17), (x-.225, z+.17)], .055 if d2 else 0, (4, 2, 1)[P.lv]); P.loft([[(x+(a-x)*k, y, z+(b-z)*k) for a, b in q] for y, k in ((yb+.05, .96), (yb+.042, 1), (yb+.012, 1), (yb, .95))], 'tope')
        else: P.lathe((x, yb+.07, z), (0, -1, 0), [(.12, -.03), (.225, 0), (.23, .025), (.215, .043), (.12, .058), (0.004, .07)], 24, 'tope')
        if d1: [P.bolt((x+a*.155, yt-.022, z+b*.12), (0, -1, 0), .018, 'hierro') for a in (-1, 1) for b in (-1, 1)]
        if d2: P.tube([(x-.24, yt+.02, .86), (x-.24, yt-.13, .72), (x+.24, yt-.13, .72), (x+.24, yt+.02, .86)], .013, 7, col, bend=.05)      # asidero del enganchador
def enganche(P, yt, z=1.0, col='@rojo'):
    d2 = P.lv < 2; P.box((-.20, yt-.035, z-.17), (.20, yt, z+.17), col, .012); P.box((-.05, yt-.22, z-.055), (.05, yt, z+.055), 'hierro', .012); P.tube([(0, yt-.18, z+.02), (0, yt-.32, z+.07), (0, yt-.40, z+.03), (0, yt-.40, z-.05), (0, yt-.32, z-.08)], .034, 8, 'hierro', bend=.04)
    if d2:
        for x in (-.075, .075): P.box((x-.012, yt-.26, z-.28), (x+.012, yt-.18, z+.01), 'hierro', .005)
        y = yt-.22; P.cyl((-.10, y, z-.27), (.10, y, z-.27), .025, 8, 'hierro'); P.cyl((0, y, z-.20), (0, y-.03, z-.56), .021, 8, 'hierro'); P.cyl((-.10, y-.02, z-.42), (.10, y-.02, z-.42), .02, 8, 'hierro'); P.tube([(-.06, y-.02, z-.48), (-.07, y-.03, z-.64), (0, y-.035, z-.69), (.07, y-.03, z-.64), (.06, y-.02, z-.48)], .02, 7, 'hierro', bend=.05, seg=3)
        for s in (1, -1):                                             # mangas de freno
            x = .38*s; P.cyl((x, yt+.02, .90), (x, yt-.12, .88), .028, 8, 'hierro'); P.tube([(x, yt-.10, .88), (x, yt-.24, .80), (x+.03, yt-.26, .55), (x+.10, yt-.16, .42), (x+.15, yt-.03, .52)], .024, 8, 'goma', bend=.12); P.box((x-.012, yt-.09, .92), (x+.012, yt-.01, 1.02), 'rojo', .003)
def estribo(P, x, y, z1, s, col='@rojo'):
    """estribo de esquina con piso de rejilla"""
    P.viga((s*(x-.02), y, z1), (s*(x-.10), y, .49), .06, .014, (0, 1, 0), col, .003); P.box((s*(x-.36), y-.10, .455), (s*x, y+.12, .485), col, .004)
    for i in range(5) if P.lv == 0 else (): P.box((s*(x-.35), y-.08+.042*i, .485), (s*(x-.01), y-.07+.042*i, .497), 'hierro', 0)
def freno(P, y, x=-.55, z=.86, s=1):
    """deposito, cilindro con su palanca, distribuidor y tuberia general"""
    d2 = P.lv < 2; P.lathe((x, y-.55*s, z), (0, s, 0), [(.004, 0), (.12, .02), (.19, .08), (.19, 1.02), (.12, 1.08), (.004, 1.10)] if d2 else [(.18, 0), (.18, 1.1)], 20, '@sucio'); P.cyl((-x, y-.35*s, z), (-x, y+.10*s, z), .16, 18, '@sucio', bev=.02 if P.lv == 0 else 0); P.cyl((-x, y+.10*s, z), (-x, y+.48*s, z), .025, 8, 'acero'); P.box((-x-.16, y-1.0*s-.15, z-.10), (-x+.12, y-1.0*s+.15, z+.16), '@sucio', .02)
    if d2: [P.box((x-.21, y+k-.025, z-.02), (x+.21, y+k+.025, z+.24), '@sucio', .004) for k in (-.3, .3)]; P.viga((-x-.15, y+.48*s, z), (x+.75, y+.48*s, z), .09, .025, (0, 0, 1), '@sucio', .004)

# ================= MONTAJE =================
def mover(o, nombre, claves):
    """como animar, pero desplaza: claves = [(fotograma, (x, y, z))]"""
    act = bpy.data.actions.new(f'{nombre}|{o.name}'); o.animation_data_create(); o.animation_data.action = act
    for t, p in claves: o.location = p; o.keyframe_insert('location', frame=t)
    for fc in [fc for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    slot = o.animation_data.action_slot; o.animation_data.action = None; tr = o.animation_data.nla_tracks.new(); tr.name = nombre; st = tr.strips.new(nombre, 1, act); st.action_slot = slot; tr.mute = True; o.location = (0, 0, 0)
animar = co.cargar('modelo_tt5', os.path.join(co.RAIZ, 'vagones/renfe_tt5/fuente/modelo.py')).animar
def bogie(P):
    """Y-21 Cse con el larguero calado: alas, alma abierta con nervios, cajas de grasa, muelles dobles, zapatas y timoneria"""
    d2 = P.lv < 2; d1 = P.lv == 0; B = '@sucio'; T = [(0, .365), (.40, .365), (.76, .66), (1.68, .68)]; S = [(0, .845), (.46, .845), (.80, .80), (1.68, .795)]
    for s in (1, -1):
        X = (s, 0, 0)
        for e in (1, -1):
            P.prism([(e*a, b) for a, b in ((.60, .56), (.76, .675), (1.66, .69), (1.66, .79), (.80, .795), (.60, .82))], 'x', s*1.105, s*1.13, B)       # alma, a los lados del hueco
            P.prism([(e*a, b) for a, b in ((0, .37), (.41, .37), (.60, .53), (.60, .60), (.36, .45), (0, .45))], 'x', s*1.105, s*1.13, B); P.prism([(e*a, b) for a, b in ((0, .765), (.44, .765), (.60, .70), (.60, .825), (.46, .84), (0, .84))], 'x', s*1.105, s*1.13, B)
            for L in (T, S):
                for a, b in zip(L, L[1:]): P.viga((s*1.12, e*a[0], a[1]), (s*1.12, e*b[0], b[1]), .19, .022, (0, -(b[1]-a[1])*e, b[0]-a[0]), B, .004 if d1 else 0)
            if d2: P.box((s*1.05, e*.20-.008, .38), (s*1.19, e*.20+.008, .84), B, 0); P.box((s*1.05, e*.09-.008, .38), (s*1.17, e*.09+.008, .84), B, 0)
        P.chapa(*[(s*1.06, y, z) for y, z in ((-.62, .40), (.62, .40), (.62, .82), (-.62, .82))], 1, 1, 'negro', X)                                          # sombra del interior
        P.box((s*.72, -.16, .82), (s*1.0, .16, .955), B, .015)                                                                                     # apoyo lateral
        for y in (-EMPATE/2, EMPATE/2):
            P.box((s*1.03, y-.125, RR-.13), (s*1.25, y+.125, RR+.20), B, .02); P.lathe((s*1.24, y, RR), X, [(.12, 0), (.12, .035), (.10, .05), (.05, .055), (.004, .06)] if d2 else [(.12, 0), (.004, .06)], 16, B)
            P.prism([(y-.36, RR-.14), (y+.36, RR-.14), (y+.30, RR-.17), (y-.30, RR-.17)], 'x', s*1.05, s*1.25, B)
            if d1:
                for k in range(3): a = 2*pi*k/3+pi/2; P.bolt((s*1.28, y+.085*cos(a), RR+.085*sin(a)), X, .015, 'hierro')
                P.box((s*1.21, y-.035, RR+.16), (s*1.255, y+.035, RR+.42), B, .006); P.box((s*1.10, y-.07, RR+.34), (s*1.24, y+.07, RR+.385), B, .006)              # guia y tope de caja
            for k in (1, -1):
                yy = y+k*.225
                if d1: P.coil((s*1.15, yy, RR-.13), (s*1.15, yy, .675), .080, .0165, 5, 'muelle', seg=9, n=5); P.cyl((s*1.15, yy, RR-.13), (s*1.15, yy, .66), .045, 8, 'negro')
                else: P.cyl((s*1.15, yy, RR-.13), (s*1.15, yy, .675), .082, 10, 'muelle')
                y_ = y+k*(RR+.03)
                if d2: P.box((s*.79, min(y_, y_+k*.05), RR-.16), (s*.88, max(y_, y_+k*.05), RR+.16), 'zapata', .006); P.viga((s*.835, y_+k*.05, RR), (s*.835, y_+k*.10, .80), .05, .03, X, B, .003)
        if d2:
            for y in (-1.66, 1.66): P.tube([(s*1.12, y, .68), (s*1.18, y, .58), (s*1.10, y, .52)], .012, 5, B, bend=.03)
    P.box((-1.10, -.27, .50), (1.10, .27, .80), B, .02); P.cyl((0, 0, .78), (0, 0, .86), .25, 18, B)
    for e in (1, -1):
        P.box((-1.11, e*1.66-.035, .69), (1.11, e*1.66+.035, .79), B, .006)
        if d2: [P.cyl((-.80, e*k, RR-.02), (.80, e*k, RR-.02), .028, 8, B) for k in (.47, 1.53)]; P.viga((0, e*.30, .50), (0, e*1.50, .50), .05, .03, (0, 0, 1), B, .003)
def malla(P, n, mat, tex, angulo=32):
    for i, c in enumerate(P.c):
        if c == '@lado' and i not in P.uvq: q = [P.v[j] for j in P.f[i]]; m = sum((V(v) for v in q), V())/len(q); sd = 1 if m.x > 0 else -1; P.uvq[i] = [tex.uv_lado(v[1], v[2], sd, int(sd*m.y > 0)) for v in q]
    co.tt4.tex = tex; return co.tt4.objeto(P, n, {'tt4': mat}, angulo)
def vidrio():
    """cristal transparente, el mismo de las unidades de tren"""
    m = bpy.data.materials.get('M_Cristal')
    if not m: m = bpy.data.materials.new('M_Cristal'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.02, .028, .032, 1); b.inputs['Roughness'].default_value = .05; b.inputs['Alpha'].default_value = .50; m.surface_render_method = 'BLENDED'
    return m
def montar(nombre, lv, mat, tex, pivotes, partes, carga, radio=None, pistas=None, giros=None, puntos=None, rodaje=None):
    """rodaje: (funcion que dibuja el bogie, o una para cada extremo; posiciones de sus ejes, contadas desde el pivote hacia dentro del vagon; y, si hace falta uno propio, la que dibuja el eje); sin el, el Y-21. puntos: {nodo vacio: (x, y, z)}, por ejemplo los enganches de media tolva. partes: {pieza: funcion(P)}; si devuelve otra funcion, se llama con el objeto ya hecho, y si esta le pone la propiedad 'liso' (v0, v1, v0, v1...), lo que en la textura quede entre esas v no lleva sombra de contacto. giros: {pieza: (x, y, z)}, el origen de las piezas que giran, en su bisagra; se dibujan como las demas, en su sitio. La pieza Cristales lleva su propio material, transparente. carga: altura del nodo vacio Carga, None si no lo hay, o funcion(lv) que devuelve su malla. pistas: funcion({pieza: objeto}) que anade animaciones a LOD0. Con radio, el vagon es de dos ejes: pivotes es la distancia entre ellos y no hay bogies"""
    sc = bpy.context.scene; antes = set(bpy.data.objects); root = co.nodo(nombre); root.empty_display_size = 2; YB = pivotes/2
    for n, p in (puntos or {}).items(): co.nodo(n, root, p).empty_display_size = .5
    for n, f in partes.items():
        P = P3(lv); fin = f(P)
        if P.f:
            o = malla(P, n, mat, tex); o.parent = root
            if n == 'Cristales': o.data.materials[0] = vidrio()
            if n in (giros or {}): o.data.transform(Matrix.Translation(-V(giros[n]))); o.location = giros[n]
            if fin: fin(o)
    ca = carga(lv) if callable(carga) else None
    if ca: ca.parent = root; A = P3(2); partes['Caja'](A); ca = (ca, lambda: malla(A, 'aux', mat, tex))
    elif carga is not None: co.nodo('Carga', root, (0, 0, carga)).empty_display_size = .5
    if radio:
        P = P3(lv); P.M = Matrix.Diagonal((1, radio/RR, radio/RR, 1)); co.tt4.eje(P); ejes = [malla(P, 'Eje_1', mat, tex)]; ejes.append(bpy.data.objects.new('Eje_2', ejes[0].data)); sc.collection.objects.link(ejes[1])
        for e, y in zip(ejes, (-YB, YB)): e.parent = root; e.location = (0, y, radio)
        return acabar(lv, antes, ejes, ca, pistas)
    fb, ys, *ej = rodaje or (bogie, (-EMPATE/2, EMPATE/2)); fb = fb if isinstance(fb, tuple) else (fb,); P = P3(lv); P.M = Matrix.Translation((0, 0, -RR)); fb[0](P); b1 = malla(P, 'Bogie_1', mat, tex)
    if len(fb) > 1: P = P3(lv); P.M = Matrix.Translation((0, 0, -RR)); fb[1](P); b2 = malla(P, 'Bogie_2', mat, tex)
    else: b2 = bpy.data.objects.new('Bogie_2', b1.data); sc.collection.objects.link(b2)
    b1.location = (0, -YB, RR); b2.location = (0, YB, RR); b2.rotation_euler = (0, 0, pi)
    P = P3(lv); (ej[0] if ej else co.tt4.eje)(P); e0 = malla(P, 'Eje_1', mat, tex); ejes = [e0]
    for i in range(2, 2*len(ys)+1): e = bpy.data.objects.new(f'Eje_{i}', e0.data); sc.collection.objects.link(e); ejes.append(e)
    for b in (b1, b2): b.parent = root
    for e, b, y in zip(ejes, [b1]*len(ys)+[b2]*len(ys), [*ys, *ys[::-1]]): e.parent = b; e.location = (0, y, 0)
    return acabar(lv, antes, ejes, ca, pistas)
def acabar(lv, antes, ejes, ca=None, pistas=None):
    sc = bpy.context.scene; objs = [o for o in bpy.data.objects if o not in antes]; co.tt4.oclusion([o for o in objs if not o.name.startswith('Cristales')], ca and ca[0])          # el vagon, como si fuera vacio
    for o in objs:                                                             # chapa pintada con huecos: sin sombra de contacto, que se notaria a parches
        if 'liso' in o: u = np.empty(len(o.data.loops)*2, np.float32); o.data.uv_layers[0].data.foreach_get('uv', u); c = o.data.color_attributes['AO'].data; [setattr(c[i], 'color', (1, 1, 1, 1)) for i in np.nonzero(sum((u[1::2] > a) & (u[1::2] < b) for a, b in np.reshape(o['liso'], (-1, 2))))[0]]; del o['liso']
    if ca: aux = ca[1](); co.tt4.oclusion([aux, ca[0]], None); bpy.data.objects.remove(aux)          # y la carga, dentro de una caja sencilla
    if lv == 0:
        sc.render.fps = 30; sc.frame_end = 31
        for e in ejes: animar(e, 'Ruedas_avance', [(t, (-1 if e.parent.rotation_euler.z > 3 else 1)*2*pi*(t-1)/30) for t in range(1, 32, 5)], 0)
        if pistas: pistas({o.name: o for o in objs})
    return co.nivel(objs, f'LOD{lv}', lv)
def generar(nombre, sigla, sal, tex, pivotes, partes, carga, radio=None, pistas=None, giros=None, puntos=None, rodaje=None):
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); mat = co.material(sal, sigla)
    for lv in (0, 1, 2): c = montar(nombre, lv, mat, tex, pivotes, partes, carga, radio, pistas, giros, puntos, rodaje); co.mitad() if lv else None; q = [(o, o.location.copy(), o.rotation_euler.copy()) for o in c.objects]; co.exportar(c, f'{sal}/{nombre}_LOD{lv}.glb', lv == 0); [(setattr(o, 'location', l), setattr(o, 'rotation_euler', r)) for o, l, r in q]          # el exportador descoloca las piezas animadas que cuelgan de otra
    for k in bpy.data.shape_keys:                                              # el exportador deja las claves donde acabo su animacion
        for b in k.key_blocks[1:]: b.value = 0
    co.guardar_blend(f'{sal}/{nombre}.blend', ('LOD1', 'LOD2')); print('s', round(time.time()-t0, 1))

def en_zonas(f, tex):
    """para usar las zonas propias del atlas como un color mas: @nombre es la zona de ese nombre, a escala real"""
    def g(P):
        fin = f(P)
        for i, c in enumerate(P.c):
            if c[0] != '@' or c[1:] not in tex.Z: continue
            q = [P.v[k] for k in P.f[i]]; n = (V(q[1])-V(q[0])).cross(V(q[2])-V(q[0])); k = max(range(3), key=lambda a: abs(n[a])); r = [a for a in (1, 0, 2) if a != k]; P.uvq[i] = [tex.uv_zona(tex.Z[c[1:]], v[r[0]]+tex.LM, v[r[1]]+1.6) for v in q]; P.c[i] = '#uv'
        return fin
    return g
def piedras(sal, nombre, tonos, hueco, metros=1.2, grano=.09, N=1024, seed=3):
    """textura de un granel de piedras, que se repite sin costura cada tantos metros: unas pocas grandes entre otras menudas, cada una con su tono y su bulto"""
    from scipy.spatial import cKDTree; g = np.random.default_rng(seed); xy = np.stack(np.meshgrid(*[(np.arange(N)+.5)/N]*2), -1).reshape(-1, 2)
    def celdas(gr):
        n = int((metros/gr)**2); p = g.uniform(0, 1, (n, 2)); d, k = cKDTree(np.vstack([p+(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)])).query(xy, 2); d = d.reshape(N, N, 2)*metros/gr; k = k[:, 0].reshape(N, N) % n; return np.clip((d[..., 1]-d[..., 0])*1.7, 0, 1)**.6, g.normal(size=n)[k], g.uniform(size=n)[k]
    f = np.fft.irfft2(np.fft.rfft2(g.normal(size=(N, N)))*np.exp(-(np.hypot(np.fft.fftfreq(N)[:, None], np.fft.rfftfreq(N)[None])*5)**2), (N, N)); f /= f.std(); b, t, _ = celdas(grano*.30)
    for gr, parte in ((grano*.55, .45), (grano, .30)): b1, t1, q = celdas(gr); m = (q < parte) & (b1 > .22); b, t = np.where(m, .35+.75*b1, b*np.where(q < parte, .5, 1)), np.where(m, t1, t)
    c = co.mix(np.broadcast_to(co.rgb(tonos[0]), (N, N, 3)), co.rgb(tonos[1]), np.clip(.5+.28*t+.10*f, 0, 1)); c = co.mix(c, co.rgb(hueco), np.clip(.85-1.35*b, 0, .8)); os.makedirs(sal, exist_ok=True); co.guardar(sal, nombre, c.astype(np.float32), np.full((N, N), .85, np.float32), np.zeros((N, N), np.float32), (8*b+.6*f+1.2*t*b).astype(np.float32))
def mat_granel(sal, nombre):
    m = bpy.data.materials.get('M_'+nombre)
    if m: return m
    m = bpy.data.materials.new('M_'+nombre); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .85
    def t(k, cs): n = N.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f'{sal}/T_{nombre}_{k}.png'); n.image.colorspace_settings.name = cs; return n.outputs[0]
    nm = N.new('ShaderNodeNormalMap'); L.new(t('Normal', 'Non-Color'), nm.inputs[1]); L.new(nm.outputs[0], b.inputs['Normal']); L.new(t('Color', 'sRGB'), b.inputs['Base Color']); return m
def malla_carga(vs, v0, fs, uv, mat, plano=()):
    """malla Carga con su clave Vaciado: vs, los vertices llenos; v0, vacios. plano: caras sin suavizar"""
    me = bpy.data.meshes.new('Carga'); me.from_pydata(vs, [], fs); me.materials.append(mat); U = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        p.use_smooth = p.index not in plano
        for li, vi in zip(p.loop_indices, p.vertices): U.data[li].uv = uv[vi]
    o = bpy.data.objects.new('Carga', me); bpy.context.scene.collection.objects.link(o); o.shape_key_add(name='Basis'); k = o.shape_key_add(name='Vaciado'); k.data.foreach_set('co', np.array(v0, np.float32).ravel()); k.value = 0; return o
def girar(o, nombre, claves):
    """como mover, con giro a la vez: claves = [(fotograma, (x, y, z), (rx, ry, rz))]. Al acabar, la pieza vuelve a su sitio"""
    q = o.location.copy(); act = bpy.data.actions.new(f'{nombre}|{o.name}'); o.animation_data_create(); o.animation_data.action = act
    for t, p, r in claves: o.location, o.rotation_euler = p, r; o.keyframe_insert('location', frame=t); o.keyframe_insert('rotation_euler', frame=t)
    for fc in [fc for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    slot = o.animation_data.action_slot; o.animation_data.action = None; tr = o.animation_data.nla_tracks.new(); tr.name = nombre; st = tr.strips.new(nombre, 1, act); st.action_slot = slot; tr.mute = True; o.location = q; o.rotation_euler = (0, 0, 0)
def renderizar(nombre, sigla, sal, vistas, preparar=None):
    """python render.py vista vista@variante...: preparar(variante, objetos) deja el vagon como se pida"""
    r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py')
    for a in sys.argv[1:] or list(vistas):
        k, _, n = a.partition('@'); bpy.ops.wm.open_mainfile(filepath=f'{sal}/{nombre}.blend', use_scripts=False, load_ui=False)
        if n: preparar(n, bpy.data.objects)
        r.DEST = sal; r.V = {'lado' if k.startswith('lateral') else k: vistas[k]}; r.shoot(sigla+('_'+n if n else ''), list(r.V))

# ================= COMPROBACION =================
def posar(o, pista, t):
    """coloca un objeto importado en el fotograma t de una de sus animaciones; con pista None, lo devuelve a su sitio. Asigna la accion: activar la pista de NLA a veces no recalcula la escena"""
    d = o.animation_data; tr = next(k for k in d.nla_tracks if k.name.startswith(pista)) if pista else None; d.action = tr and tr.strips[0].action
    if tr: d.action_slot = tr.strips[0].action_slot
    else: o.location = (0, 0, 0)
    o.update_tag(); bpy.context.scene.frame_set(t); bpy.context.view_layer.update()
def verificar(nombre, ficha, sal, maximos, ancho, alto, piezas=('Caja', 'Detalles'), apoyo='altura_piso_m', suelta=True, extra=set(), repite=False, por_bogie=2):
    """reimporta los GLB y los compara con la ficha de datos. ancho: uno, o una terna con el de cada nivel. suelta: Carga es un nodo vacio; si no, es una malla que no cuenta para las medidas. apoyo: dato de la ficha con su altura; None, si no hay Carga. ficha: dentro de datos/vagones (vale '../coches/...'). piezas puede ser funcion(nivel); extra: otras animaciones de LOD0; repite: la carga lleva una textura que se repite. por_bogie: ejes de cada bogie. Devuelve los triangulos de cada nivel"""
    import json; f = json.load(open(f'{co.RAIZ}/../datos/vagones/{ficha}.json')); T = []
    for k in (0, 1, 2):
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{sal}/{nombre}_LOD{k}.glb'); bpy.context.view_layer.update(); O = bpy.data.objects; q = f'_LOD{k}' if k else ''; n = malas = 0; ps = []
        for o in O:
            if o.type != 'MESH' or o.name.startswith('Ico'): continue
            o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); malas += sum(t.area < 1e-10 for t in o.data.loop_triangles); ps += [np.array([o.matrix_world @ v.co for v in o.data.vertices])] if o.name != 'Carga'+q else []; u = np.array([l.uv[:] for l in o.data.uv_layers[0].data]); assert (repite and o.name == 'Carga'+q) or u.min() > -.001 and u.max() < 1.001, 'UV fuera de la textura'
        p = np.vstack(ps); lo, hi = p.min(0), p.max(0); d = hi-lo; an = [d.animation_data for d in [*O, *bpy.data.shape_keys] if d.animation_data]; pistas = {t.name.split('.')[0] for d in an for t in d.nla_tracks}; T.append(n)
        print(f'LOD{k}: {n} triangulos ({malas} sin area), {d[0]:.2f} x {d[1]:.2f} x {hi[2]:.2f} m, pestana {lo[2]:.3f}, texturas {[tuple(i.size) for i in bpy.data.images if i.size[0]]}, pistas {pistas}, {os.path.getsize(f"{sal}/{nombre}_LOD{k}.glb")/1e6:.1f} MB')
        assert n <= maximos[k] and abs(d[1]-f['longitud_m']) < .01 and abs(lo[1]+hi[1]) < .01 and -.04 < lo[2] < 0, 'triangulos, largo o altura de rueda'
        an, al = [t[k] if isinstance(t, tuple) else t for t in (ancho, alto)]; assert abs(d[0]-an) < .03 and abs(hi[2]-al) < .03, f'ancho o alto: {d[0]:.3f} {hi[2]:.3f}'
        dos = 'distancia_pivotes_m' not in f; ne = 2 if dos else 2*por_bogie
        r = O[nombre+q]; assert r.parent is None and {o.name for o in O if o.parent == r} == {a+q for a in (*(piezas(k) if callable(piezas) else piezas), *(('Carga',) if apoyo else ()), *(('Eje_1', 'Eje_2') if dos else ('Bogie_1', 'Bogie_2')))} and (not apoyo or O['Carga'+q].type == ('EMPTY' if suelta else 'MESH') and (not suelta or abs(O['Carga'+q].matrix_world.translation.z-f[apoyo]) < .001)), 'piezas o nodo de la carga'
        v = [O[f'Bogie_{i}{q}'].matrix_world.translation for i in (1, 2)] if not dos else [O[f'Eje_{i}{q}'].matrix_world.translation for i in (1, 2)]; assert abs((v[1]-v[0]).length-f['distancia_ejes_m' if dos else 'distancia_pivotes_m']) < .001 and v[0].y < 0, 'pivotes'
        ej = [O[f'Eje_{i}{q}'] for i in range(1, ne+1)]; ys = [e.matrix_world.translation.y for e in ej]; assert (dos or [e.parent.name for e in ej] == [f'Bogie_{i}{q}' for i in (1, 2) for _ in range(por_bogie)]) and ys == sorted(ys) and all(abs(e.matrix_world.translation.z-f['radio_rueda_m']) < .001 for e in ej), 'ejes'
        assert pistas == ({'Ruedas_avance'} | extra if k == 0 else set()), 'animaciones'
        co.comprobar_abrir(f'{sal}/{nombre}_LOD{k}.glb')
    return T
