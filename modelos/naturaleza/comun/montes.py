"""Alturas de montana: crestas, valles y carcavas, y su color segun la pendiente y la altura. Lo usan las montanas de fondo, las carcavas y los paisajes de muestra."""
import numpy as np
def suave(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def _ruido(n, s, sem, per=False):
    k = np.random.default_rng(sem).normal(size=(n, n)).astype(np.float32); f = np.fft.rfft2(k); y = np.fft.fftfreq(n)[:, None]; x = np.fft.rfftfreq(n)[None]; a = np.fft.irfft2(f*np.exp(-2*np.pi**2*(x*x+y*y)*s*s), (n, n)).astype(np.float32); return (a-a.mean())/a.std()
def crestas(n, sem, s0=.16, octavas=6, g=.5, filo=1.):
    """ruido multifractal con crestas: donde ya es alto se marca mas el detalle"""
    h = np.zeros((n, n), np.float32); w = np.ones_like(h); a = 1.; tot = 0
    for o in range(octavas): r = 1-np.minimum(1, np.abs(_ruido(n, max(.8, n*s0/2**o), sem+o))*.75); r = r**(1+filo)*w; h += a*r; w = np.clip(r*1.6, 0, 1); tot += a; a *= g
    return h/tot
def ondas(n, sem, s0=.2, octavas=5, g=.45):
    h = 0; a = 1.
    for o in range(octavas): h = h+a*_ruido(n, max(.8, n*s0/2**o), sem+o); a *= g
    return h
def talud(h, celda, maximo=.9, vueltas=40):
    """erosion por desplome: lo que supera la pendiente maxima cae a los lados"""
    for _ in range(vueltas):
        for ax in (0, 1):
            for d in (1, -1): dif = h-np.roll(h, d, ax); e = np.clip(dif-maximo*celda, 0, None)*.25; h = h-e; h = h+np.roll(e, -d, ax)
    return h
def rio(h, celda, gotas=60000, sem=1, fuerza=.3):
    """erosion por agua: gotas que bajan, arrancan y dejan. Rapida y aproximada: todas las gotas van a la vez"""
    n = h.shape[0]; r = np.random.default_rng(sem); lote = 4000; h0 = h.copy(); T = float(h.max())
    for _ in range(gotas//lote):
        p = r.uniform(2, n-3, (lote, 2)); d = np.zeros((lote, 2)); s = np.zeros(lote); v = np.ones(lote)
        for _ in range(44):
            i = p.astype(int); y, x = np.clip(i[:, 0], 1, n-3), np.clip(i[:, 1], 1, n-3); g = np.stack([h[y+1, x]-h[y-1, x], h[y, x+1]-h[y, x-1]], 1)/2; d = d*.35-g*.65/celda; L = np.linalg.norm(d, axis=1, keepdims=True)+1e-6; u = d/L; q = np.clip(p+u, 1, n-3); j = q.astype(int); dh = h[j[:, 0], j[:, 1]]-h[y, x]; cap = np.maximum(-dh, .002)*v*2.2; m = np.where((s > cap) | (dh > 0), np.where(dh > 0, -np.minimum(s, dh), -(s-cap)*.3), np.minimum((cap-s)*fuerza, -dh*.5)); np.add.at(h, (y, x), -m*.5); np.add.at(h, (np.minimum(y+1, n-1), x), -m*.17); np.add.at(h, (y, np.minimum(x+1, n-1)), -m*.17); np.add.at(h, (y-1, x), -m*.08); np.add.at(h, (y, x-1), -m*.08); s = np.maximum(0, s+m); v = np.clip(v-dh/celda*.3, .2, 4)*.96; p = q
        h = np.clip(h, h0*.72-.01*T, h0+.03*T)                  # sin este tope, un hoyo se ahonda solo y acaba en crater
    return h
def pendiente(h, celda): gy, gx = np.gradient(h, celda); return np.hypot(gx, gy), gx, gy
def isla(n, forma=1.5, sem=1, irregular=.22):
    """mascara que baja a cero en el borde, con contorno irregular"""
    y, x = np.mgrid[0:n, 0:n]/(n-1)*2-1; a = np.arctan2(y, x); r = np.hypot(x, y); q = np.random.default_rng(sem).uniform(0, 6.28, 4); b = 1-irregular*(.5+.5*np.sin(2*a+q[0]))*.6-irregular*(.5+.5*np.sin(3*a+q[1]))*.5-irregular*(.5+.5*np.sin(5*a+q[2]))*.3; m = np.clip(1-(r/np.maximum(.35, b*.98)), 0, 1); return (m*suave(0, .22, m))**forma
MONTES = {'Montana_Alpina_A': dict(sem=3, lado=3600, alto=1350, tipo='alpina'), 'Montana_Alpina_B': dict(sem=19, lado=3000, alto=1050, tipo='alpina'), 'Montana_Caliza': dict(sem=31, lado=2600, alto=900, tipo='caliza'), 'Montana_Atlantica': dict(sem=44, lado=2600, alto=430, tipo='atlantica'), 'Sierra_Seca': dict(sem=57, lado=3200, alto=420, tipo='sierra'), 'Sierra_Tabernas': dict(sem=61, lado=2200, alto=330, tipo='tabernas'), 'Montana_Nevada': dict(sem=64, lado=3200, alto=900, tipo='nevada'), 'Colina_Boreal': dict(sem=88, lado=2600, alto=240, tipo='boreal')}
def roquedo(h, c, alto, sem, k=1.):
    """rompe los surcos demasiado rectos del agua y marca en lo empinado aristas, repisas y grietas"""
    from scipy.ndimage import map_coordinates; n = h.shape[0]; R = lambda s, j: _ruido(n, s, sem+300+j); y, x = np.mgrid[0:n, 0:n].astype(np.float32); h = map_coordinates(h, [y+5*R(18, 1)+1.6*R(6, 2)+.7*R(2.5, 3), x+5*R(18, 4)+1.6*R(6, 5)+.7*R(2.5, 6)], order=1, mode='nearest').astype(np.float32)
    w = suave(.40, 1.0, _suaviza(pendiente(h, c)[0], 3))*k; h = h+w*alto*.055*(crestas(n, sem+11, .05, 5, .60, .8)-.35); e = alto/22; t = h/e+.9*R(22, 7)+.25*R(4, 8); f = t-np.floor(t); return h+w*e*.22*(suave(.30, .70, f)-f)
def monte(sem, lado, alto, tipo, n=512):
    """devuelve alturas (m) y color (0-255) de una montana de fondo"""
    c = lado/n; R = lambda s, k: _ruido(n, s, sem+50+k)
    if tipo in ('alpina', 'caliza', 'nevada'): m = isla(n, 1.05, sem); h = m*(.32+.95*crestas(n, sem, .15, 7, .52, .9 if tipo != 'caliza' else .6)); h = h/h.max()*alto; h = rio(h/c, 1., 90000, sem, .28)*c; h = talud(h, c, 1.5 if tipo != 'caliza' else 2.2, 12)
    elif tipo == 'tabernas': m = isla(n, .75, sem); h = m*(.35+.75*crestas(n, sem, .10, 7, .58, .5)); h = h/h.max()*alto; h = rio(h/c, 1., 160000, sem, .42)*c
    else: m = isla(n, 1.15, sem, .3); h = m*(1+.32*ondas(n, sem, .13, 5, .5)); h = np.maximum(h, 0)/h.max()*alto; h = rio(h/c, 1., 60000, sem, .22)*c
    if tipo in ('alpina', 'caliza', 'nevada', 'tabernas'): h = roquedo(h, c, alto, sem, .3 if tipo == 'tabernas' else 1.)
    h = np.maximum(h, 0)*np.minimum(1, m*30); p, gx, gy = pendiente(h, c); z = h/max(1, h.max()); r = R(9, 1)*.5+R(3, 2)*.35+R(1.2, 3)*.3; rgb = lambda q: np.array([int(q[i:i+2], 16) for i in (1, 3, 5)], np.float32); C = np.zeros((n, n, 3), np.float32); mix = lambda C, q, k: C*(1-np.clip(k, 0, 1)[..., None])+rgb(q)*np.clip(k, 0, 1)[..., None]; hueco = h-_suaviza(h, 6); norte = np.clip(gy/np.maximum(p, 1e-3), -1, 1)
    if tipo in ('alpina', 'caliza'):
        roca, roca2 = ('#8a867f', '#6b675f') if tipo == 'alpina' else ('#bdb8ab', '#969082'); C = mix(C+rgb('#66753f'), '#7f8450', suave(-1, 1, R(14, 4))); C = mix(C, '#8a8a5c', suave(.30, .50, z+.05*r)); C = mix(C, roca, suave(.62, .95, p+.12*r+.75*suave(.35, .75, z))); C = mix(C, roca2, suave(0, 1.4, R(2.2, 5))*.55*suave(.6, .9, p+.6*z)); b = suave(.02, -.10, z-.34+.05*r)*suave(1.05, .75, p+.1*r)*suave(-.9, .1, R(11, 6)+.4*r); C = mix(C, '#2f4529', b*.94); s0 = .58 if tipo == 'alpina' else .74; s = suave(-.04, .05, z-s0+.05*r-.05*norte)*suave(2.5, 1.5, p+.2*r); s = np.maximum(s, suave(.3, 1.6, -hueco/c*2)*suave(-.10, .02, z-s0+.10)*.9); C = mix(C, '#eef3f9', s)
    elif tipo == 'nevada': C = C+rgb('#e6edf5'); C = mix(C, '#cfdbe9', suave(0, 1.5, R(7, 4))*.5); C = mix(C, '#6d6a68', suave(1.05, 1.5, p+.25*r)*.9); b = suave(.02, -.10, z-.36+.05*r)*suave(1.1, .8, p)*suave(-.7, .3, R(10, 6)+.4*r); C = mix(C, '#4a5a55', b*.8)
    elif tipo == 'atlantica': C = C+rgb('#6f8340'); C = mix(C, '#84944c', suave(-.5, 1, R(16, 4))); C = mix(C, '#8a7f4c', suave(.62, .85, z+.08*r)*.8); C = mix(C, '#3a5229', suave(-.2, .5, R(13, 6)+.35*r+.5*(p-.35))*suave(.86, .66, z)*.93); C = mix(C, '#8c887c', suave(.75, 1.05, p+.15*r))
    elif tipo == 'sierra': C = C+rgb('#b09a63'); C = mix(C, '#9c8a5a', suave(-.5, 1, R(16, 4))); C = mix(C, '#8f7f66', suave(.45, .75, p+.12*r)); q = suave(.45, .8, R(1.6, 7)+.45*R(12, 8)); C = mix(C, '#56603a', q*suave(.9, .6, p)*.92)
    elif tipo == 'tabernas': yy = np.sin(h/9.+.5*R(20, 4)); C = C+rgb('#c9ae86'); C = mix(C, '#b28f62', suave(-.2, 1, yy)*.55); C = mix(C, '#a58a68', suave(0, 1.6, R(5, 5))*.5); C = mix(C, '#8f7352', suave(.2, 1.4, -hueco/c*2.5)*.7); C = mix(C, '#8a8a58', suave(.9, 1.4, R(1.4, 7))*suave(.6, .3, p)*.6)
    else: C = C+rgb('#5f6b45'); C = mix(C, '#36492f', suave(-.9, 0, R(9, 6)+.4*r)*.95); C = mix(C, '#8a8456', suave(1.1, 1.6, R(18, 4))*.8)
    w = suave(.45, 1.0, p); C *= (1+(.05+.10*w)*r+.13*w*R(1.0, 9))[..., None]; fino = h-_suaviza(h, 2.); C *= (1-.26*w*suave(.05, .8, -fino/c)+.16*w*suave(.05, .8, fino/c))[..., None]; C *= (1-.30*suave(.0, 1.6, -hueco/c*1.6)+.10*suave(0, 1.6, hueco/c*1.6))[..., None]; return h, np.clip(C, 0, 255)
def _suaviza(h, s): n = h.shape[0]; f = np.fft.rfft2(h); y = np.fft.fftfreq(n)[:, None]; x = np.fft.rfftfreq(n)[None]; return np.fft.irfft2(f*np.exp(-2*np.pi**2*(x*x+y*y)*s*s), (n, n)).astype(np.float32)
def main():
    """pinta el atlas de las montanas: color y normales, una celda de 1024 px por montana, y guarda sus alturas"""
    import cv2, os, sys, subprocess; AQUI = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(AQUI, '..', 'texturas'); a = sys.argv[1:]
    if a:
        for k in a: h, C = monte(**MONTES[k]); np.savez_compressed(f'{TEX}/_{k}.npz', h=h, C=C.astype(np.uint8))
        return
    ns = list(MONTES); ps = [subprocess.Popen([sys.executable, __file__, *ns[i::4]]) for i in range(4)]; assert not any([p.wait() for p in ps]); A = np.zeros((2048, 4096, 3), np.uint8); N = np.zeros((2048, 4096, 3), np.uint8)+128; H = {}
    for i, k in enumerate(ns):
        q = np.load(f'{TEX}/_{k}.npz'); h, C = q['h'], q['C']; L = 1024; s = (slice(i//4*L, i//4*L+L), slice(i % 4*L, i % 4*L+L)); A[s] = cv2.resize(C, (L, L), interpolation=cv2.INTER_CUBIC); H[k] = h.astype(np.float16); g = cv2.resize(h, (L, L), interpolation=cv2.INTER_CUBIC); base = cv2.GaussianBlur(g, (0, 0), 9); e = g-base; c = MONTES[k]['lado']/L; gx = np.gradient(e, c, axis=1); gy = np.gradient(e, c, axis=0); v = np.dstack([-gx, gy, np.ones_like(gx)]); N[s] = np.uint8(np.round((v/np.linalg.norm(v, axis=2, keepdims=True)*.5+.5)*255)); os.remove(f'{TEX}/_{k}.npz')
    J = [cv2.IMWRITE_JPEG_QUALITY, 86]; cv2.imwrite(f'{TEX}/Montes_Color.jpg', A[..., ::-1], J); cv2.imwrite(f'{TEX}/Montes_Normal.jpg', cv2.resize(N, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)[..., ::-1], J); cv2.imwrite(f'{TEX}/Montes_ORM.jpg', np.zeros((128, 256, 3), np.uint8)+np.uint8([0, 240, 255]), J); np.savez_compressed(f'{AQUI}/montes_alturas.npz', **H); print('montes', os.path.getsize(f'{AQUI}/montes_alturas.npz')//1000, 'kB')
if __name__ == '__main__': main()
