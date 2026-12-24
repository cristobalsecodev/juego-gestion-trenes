"""Cortezas y materiales sueltos (una hoja de tiras) y suelos y rocas (una textura por cada uno, que se repite cada 4 m).
Los suelos sirven a la vez para las rocas y como capas del terreno de Unity.
Uso: python tierra.py [nombre]...   -> ../texturas/ y ../suelos/"""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(AQUI, '..', 'texturas'); SUE = os.path.join(AQUI, '..', 'suelos'); BORDE = 8
# tiras: (alto en px, px por metro); la hoja mide 2048 x 4096
NAT = {'cor_roble': (256, 512), 'cor_pino': (256, 512), 'cor_haya': (256, 512), 'cor_abedul': (256, 512), 'cor_eucalipto': (256, 512), 'cor_olivo': (256, 512), 'cor_palmera': (256, 512), 'cor_seca': (192, 512), 'paja': (320, 512), 'pizarra': (384, 512), 'tronco_pared': (256, 512), 'pita': (192, 512), 'chumbera': (256, 512), 'n_nieve': (256, 256)}
SUELOS = {'caliza': 4, 'granito': 4, 'arenisca': 4, 'esquisto': 4, 'arcilla': 4, 'hierba': 4, 'hierba_seca': 4, 'hojarasca': 4, 'acicula': 4, 'tierra': 4, 'labrado': 4, 'arena': 4, 'rambla': 4, 'barro_seco': 4, 'nieve': 4, 'hielo': 4, 'musgo': 4, 'calzada': 4, 'acera': 4, 'adoquin': 4, 'rio': 4, 'mar': 8, 'espuma': 4}      # metros que cubre
NS = 2048
def main():
    import cv2; from scipy.spatial import cKDTree; cv2.setNumThreads(2); os.makedirs(TEX, exist_ok=True); os.makedirs(SUE, exist_ok=True); rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)
    def mix(a, b, m): return a*(1-np.clip(m, 0, 1)[..., None])+b*np.clip(m, 0, 1)[..., None]
    def sm(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
    def ruido(h, w, sx, sy, s):
        f = np.fft.rfft2(np.random.default_rng(s).normal(size=(h, w)).astype(np.float32)); ky = np.fft.fftfreq(h)[:, None]; kx = np.fft.rfftfreq(w)[None]; a = np.fft.irfft2(f*np.exp(-2*np.pi**2*((kx*sx)**2+(ky*sy)**2)), (h, w)).astype(np.float32); return (a-a.mean())/a.std()
    def fbm(h, w, s0, oct_, s, g=.5): r = 0; [r := r+ruido(h, w, s0/2**o, s0/2**o, s+o)*g**o for o in range(oct_)]; return r/r.std()
    def celdas(h, w, n, s, est=1.):
        r = np.random.default_rng(s); p = r.random((n, 2))*(w, h*est); t = cKDTree(p, boxsize=(w, h*est)); yy, xx = np.mgrid[0:h, 0:w]; q = np.stack([xx+.5, (yy+.5)*est], -1).reshape(-1, 2); d, i = t.query(q, k=2, workers=2); e = q-p[i[:, 0]]; e[:, 0] -= w*np.round(e[:, 0]/w); e[:, 1] -= h*est*np.round(e[:, 1]/(h*est)); return (d[:, 1]-d[:, 0]).reshape(h, w).astype(np.float32), i[:, 0].reshape(h, w), e.reshape(h, w, 2).astype(np.float32)
    B = lambda h, w, c: np.zeros((h, w, 3), np.float32)+rgb(c); warp = lambda a, dx, dy: a[(np.mgrid[0:a.shape[0], 0:a.shape[1]][0]+dy).astype(int) % a.shape[0], (np.mgrid[0:a.shape[0], 0:a.shape[1]][1]+dx).astype(int) % a.shape[1]]
    # ---- cortezas: el tronco corre a lo largo (eje horizontal) ----
    def surcos(h, w, c, l, a, b, o, s, k=1., largo=60, ancho=6):
        g = ruido(h, w, largo, ancho, s)+.5*ruido(h, w, largo*.4, ancho*.5, s+1); f = ruido(h, w, 8, 1.6, s+2); m = ruido(h, w, 90, 40, s+3); d = sm(-1.1, .1, g+.25*f); r = mix(B(h, w, a), rgb(b), .4+.25*m+.12*f); return mix(r, rgb(o), (1-d)*k), .92+0*d, 4.5*d*k+.6*f
    def cor_roble(h, w): c, r, z = surcos(h, w, 0, 0, '#7d7263', '#5f564a', '#2b2620', 1); return mix(c, rgb('#7d8658'), .5*sm(.9, 2., ruido(h, w, 60, 40, 9))), r, z
    def cor_olivo(h, w): return surcos(h, w, 0, 0, '#8a7f6e', '#655b4d', '#342d25', 20, .8, 45, 9)
    def cor_pino(h, w): d, i, e = celdas(h, w, 420, 30, 2.4); t = np.random.default_rng(3).normal(size=420)[i]; f = ruido(h, w, 5, 2, 31); k = sm(1, 7, d+1.5*ruido(h, w, 3, 3, 32)); c = mix(B(h, w, '#8a5f45'), rgb('#6c5142'), .5+.3*t); c = mix(c, rgb('#a98063'), .25*(f > .8)); return mix(B(h, w, '#2e221c'), c, k), .92+0*k, 5*k+.8*f+.6*t*k
    def cor_haya(h, w): g = ruido(h, w, 60, 90, 40); f = ruido(h, w, 2, 6, 41); l = sm(1.9, 2.5, ruido(h, w, 1.5, 22, 42)); c = mix(B(h, w, '#9a978e'), rgb('#77756c'), .4+.25*g+.08*f); c = mix(c, rgb('#5a5a50'), l*.5); return mix(c, rgb('#8d9a72'), .35*sm(1., 2., ruido(h, w, 50, 30, 43))), .85+0*g, .5*f-1*l
    def cor_abedul(h, w): g = ruido(h, w, 80, 60, 50); l = sm(1.55, 1.9, ruido(h, w, 2.2, 26, 51)+.3*ruido(h, w, 1, 5, 52)); m = sm(1.9, 2.3, ruido(h, w, 14, 20, 53)); c = mix(B(h, w, '#e4dfd6'), rgb('#c2b9ac'), .35+.25*g); c = mix(c, rgb('#2f2926'), np.maximum(l*.85, m)); return c, .75+.15*m, -1.5*l-2.5*m+.2*g
    def cor_eucalipto(h, w): g = sm(-.3, .3, ruido(h, w, 170, 16, 60)); g2 = sm(.3, .6, ruido(h, w, 120, 11, 61)); f = ruido(h, w, 20, 1.6, 62); c = mix(B(h, w, '#b9ab97'), rgb('#8d8a7b'), g); c = mix(c, rgb('#9a6b4c'), g2*.8); return c*(1+.03*f)[..., None], .8+0*g, 1.5*g+1.5*g2+.3*f
    def cor_palmera(h, w):
        n = 32; p = w/n; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); y = yy/h*6; o = (np.floor(xx/p) % 2)*.5; u = (xx % p)/p; v = np.abs((y+o) % 1-.5)*2; e = u-.55*(1-v)-.05*ruido(h, w, 3, 3, 71); k = sm(0, .25, e % 1); f = ruido(h, w, 6, 1.5, 72); c = mix(B(h, w, '#8a735a'), rgb('#5e4c3b'), .4+.2*f+.4*(1-k)); return mix(c, rgb('#2f261e'), (1-k)*.7), .92+0*k, 6*k+.8*f
    def cor_seca(h, w): f = ruido(h, w, 60, 1.4, 80); g = ruido(h, w, 90, 10, 81); gr = sm(1.4, 2.2, ruido(h, w, 110, 2, 82)); c = mix(B(h, w, '#aaa296'), rgb('#837a6e'), .45+.2*g+.15*f); return mix(c, rgb('#4a433b'), gr*.8), .88+0*g, .8*f-3*gr
    def paja(h, w):
        c = B(h, w, '#8f7639'); z = np.zeros((h, w), np.float32); r = np.random.default_rng(90)
        for k in range(4200):
            x, y, a, l = r.uniform(0, w), r.uniform(0, h), r.normal(0, .28), r.uniform(40, 130); q = [(x-np.cos(a)*l/2, y-np.sin(a)*l/2), (x+np.cos(a)*l/2, y+np.sin(a)*l/2)]; t = (.6+.45*k/4200)*r.uniform(.85, 1.1); co = tuple(float(v) for v in np.clip(rgb(('#d9bf74', '#c8a95a', '#e6d08c')[r.integers(3)])*t, 0, 255))
            for ox in (-w, 0, w):
                for oy in (-h, 0, h):
                    if -140 < x+ox < w+140 and -140 < y+oy < h+140: p = [np.int32([[int((a_+ox)*16), int((b_+oy)*16)] for a_, b_ in q])]; cv2.polylines(c, p, False, co, 2, cv2.LINE_AA, 4); cv2.polylines(z, p, False, 4.*k/4200, 2, cv2.LINE_AA, 4)
        return c, .9+0*z, z
    def pizarra(h, w):
        n = 6; ph = h/n; nb = 16; pw = w/nb; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); fi = np.floor(yy/ph).astype(int) % n; x = (xx+(fi % 2)*pw/2) % w; co = np.floor(x/pw).astype(int) % nb; r = np.random.default_rng(100); t = r.normal(size=(n, nb))[fi, co]; dx = np.minimum(x % pw, pw-x % pw); fy = (yy % ph)/ph; e = r.uniform(-.06, .06, (n, nb))[fi, co]; f = ruido(h, w, 30, 4, 101); k = sm(1, 3, dx)*sm(0, .05, 1-fy+e*0); c = mix(B(h, w, '#565b62'), rgb('#3c4046'), .45+.3*t); c = mix(c, rgb('#7d8067'), .4*sm(1., 2.2, ruido(h, w, 40, 25, 102))); return mix(B(h, w, '#17181b'), c*(1+.05*f)[..., None]*(1-.25*(fy < .08))[..., None], k), .6+.05*t, 3*k+3*fy+.6*t+.4*f
    def tronco_pared(h, w): yy = np.mgrid[0:h, 0:w][0].astype(np.float32); n = 2; u = (yy/h*n) % 1; o = np.sin(np.pi*u); f = ruido(h, w, 120, 1.6, 110); g = ruido(h, w, 200, 20, 111); gr = sm(1.6, 2.4, ruido(h, w, 160, 2, 112)); c = mix(B(h, w, '#8a6a4a'), rgb('#5f4833'), .4+.2*g+.15*f); c = mix(c, rgb('#241a12'), np.maximum(gr*.8, 1-sm(.05, .45, o))); return c, .88+0*o, 14*np.sqrt(np.maximum(o, 0))+.8*f-2*gr
    def pita(h, w): f = ruido(h, w, 160, 3, 120); g = ruido(h, w, 100, 30, 121); c = mix(B(h, w, '#8fa595'), rgb('#6d8574'), .4+.2*g+.15*f); return c, .55+0*f, .4*f
    def chumb(h, w):
        c = mix(B(h, w, '#7d9a55'), rgb('#65814a'), .4+.25*ruido(h, w, 50, 50, 130)); z = .6*ruido(h, w, 30, 30, 131); n = 24; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); p = w/n/2; px = (xx+(np.floor(yy/p) % 2)*p/2) % p-p/2; py = yy % p-p/2; d = np.hypot(px, py); return mix(c, rgb('#e0d8b0'), sm(5, 2.5, d)), .7+0*d, z+2*sm(6, 2, d)
    def nieve_t(h, w): g = ruido(h, w, 60, 40, 140); f = ruido(h, w, 1.5, 1.5, 141); return mix(B(h, w, '#eef2f7'), rgb('#d5deea'), .3+.2*g)*(1+.012*f)[..., None], .6+0*g, .8*g+.25*f
    FT = dict(cor_roble=cor_roble, cor_pino=cor_pino, cor_haya=cor_haya, cor_abedul=cor_abedul, cor_eucalipto=cor_eucalipto, cor_olivo=cor_olivo, cor_palmera=cor_palmera, cor_seca=cor_seca, paja=paja, pizarra=pizarra, tronco_pared=tronco_pared, pita=pita, chumbera=chumb, n_nieve=nieve_t)
    # ---- suelos y rocas ----
    H = W = NS
    def roca(a, b, o, s, veta=0., grano=1., liquen=None, grieta=1., nb=130):
        """roca: bloques con grietas, bultos a varias escalas, manchas y, si se pide, vetas horizontales"""
        big = fbm(H, W, 150, 5, s); med = fbm(H, W, 40, 5, s+10); f = ruido(H, W, 1.4, 1.4, s+20); dx, dy = 13*ruido(H, W, 34, 34, s+21)+4*ruido(H, W, 7, 7, s+24), 13*ruido(H, W, 34, 34, s+22)+4*ruido(H, W, 7, 7, s+25); d, i, e = celdas(H, W, nb, s+23, 1.5); d, i = warp(d, dx, dy), warp(i, dx, dy); t = np.random.default_rng(s).normal(size=nb)[i]; g = (1-sm(0, 8, d+2*med))*sm(-.9, .8, ruido(H, W, 120, 120, s+26)); z = 9*med+14*big+5*t*(1-g)-16*g*grieta+f*1.2
        c = mix(B(H, W, a), rgb(b), .42+.18*big+.16*med+.10*t); c = c*(1+.05*f*grano)[..., None]
        if veta: yy = np.mgrid[0:H, 0:W][0]; v = np.sin(2*np.pi*(yy/H*veta)+1.6*ruido(H, W, 220, 30, s+30)); v2 = np.sin(2*np.pi*(yy/H*veta*3)+1.2*ruido(H, W, 160, 16, s+31)); c = mix(c, rgb(o), .22*sm(-.2, .9, v)+.14*sm(0, 1, v2)); z += 9*v+4*v2
        c = mix(c, rgb(o)*.5, g*.6*grieta); c = mix(c, rgb(o), .35*sm(.4, 2., -med)); c *= (1+.05*np.clip(med, -2, 2))[..., None]
        if liquen: l = sm(1.1, 1.7, ruido(H, W, 26, 26, s+40)+.5*ruido(H, W, 6, 6, s+41)); c = mix(c, rgb(liquen), l*.6)
        return c, .9+0*z, z*.55
    def cesped(cols, fondo, n, s, l=(10, 34), calvas=.0, tierra='#6b5842'):
        c = B(H, W, fondo); z = np.zeros((H, W), np.float32); r = np.random.default_rng(s); m = ruido(H, W, 160, 160, s+1); m2 = ruido(H, W, 50, 50, s+2)
        for k in range(n):
            x, y, a, L = r.uniform(0, W), r.uniform(0, H), r.uniform(0, 6.28), r.uniform(*l); u = m[int(y), int(x)]
            if calvas and m2[int(y), int(x)]+.5*u > calvas and r.random() < .9: continue
            t = (.55+.55*k/n)*r.uniform(.82, 1.15)*(1+.06*u); co = tuple(float(v) for v in np.clip(rgb(cols[r.integers(len(cols))])*t, 0, 255)); q = np.array([[x, y], [x+np.cos(a)*L*.55, y+np.sin(a)*L*.55], [x+np.cos(a+.35)*L, y+np.sin(a+.35)*L]])
            for ox in ((-W, 0) if x > W-50 else (0, W) if x < 50 else (0,)):
                for oy in ((-H, 0) if y > H-50 else (0, H) if y < 50 else (0,)): p = [np.int32(np.round((q+(ox, oy))*16))]; cv2.polylines(c, p, False, co, 2, cv2.LINE_AA, 4); cv2.polylines(z, p, False, 7.*k/n+1, 2, cv2.LINE_AA, 4)
        return c, .95+0*z, z*1.0+1.2*m2
    def tierra_(a, b, s, piedras=0, grano=1.): g = fbm(H, W, 120, 6, s); f = ruido(H, W, 1.5, 1.5, s+9); k = ruido(H, W, 7, 7, s+10); c = mix(B(H, W, a), rgb(b), .45+.18*g+.10*k)*(1+.06*f*grano)[..., None]; z = 5*g+2.2*k+1.*f; return (c, .95+0*z, z) if not piedras else guijas(c, z, piedras, s+20)
    def guijas(c, z, n, s, cols=('#a39a8b', '#857b6c', '#b8ab97'), tam=1.):
        d, i, e = celdas(H, W, n, s); r = np.random.default_rng(s); q = r.random(n)[i]; T = r.normal(size=n)[i]; hh = np.hypot(e[..., 0], e[..., 1]); R = np.sqrt(H*W/n)*.42*tam*(.45+.6*r.random(n)[i]); k = sm(1., .82, (hh+2.5*ruido(H, W, 9, 9, s+1))/R)*(q < .72); g = np.sqrt(np.maximum(0, 1-(hh/R)**2)); pal = np.array([rgb(x) for x in cols])[r.integers(0, len(cols), n)][i]*(1+.10*T)[..., None]*(1+.04*ruido(H, W, 2, 2, s+2))[..., None]*(.72+.35*g)[..., None]; return mix(c*(1-.35*sm(1.25, .95, hh/R)*(q < .72))[..., None], pal, k), .9+0*z, z*(1-k)+k*(14*g+2)
    def hojas(cols, s, n, l, w, fondo='#4a3a2a'):
        c, r_, z = tierra_(fondo, '#33281d', s); r = np.random.default_rng(s)
        for k in range(n):
            x, y, a, L = r.uniform(0, W), r.uniform(0, H), r.uniform(0, 6.28), r.uniform(*l); t = (.5+.6*k/n)*r.uniform(.8, 1.15); co = tuple(float(v) for v in np.clip(rgb(cols[r.integers(len(cols))])*t, 0, 255)); u, v = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)]); pr = [(0, 0), (.25, .5), (.55, .5), (1, 0), (.55, -.5), (.25, -.5)] if w > .1 else [(0, .5), (1, .5), (1, -.5), (0, -.5)]; q = np.array([np.array([x, y])+u*L*p_+v*L*w*q_ for p_, q_ in pr])
            for ox in ((-W, 0) if x > W-90 else (0, W) if x < 90 else (0,)):
                for oy in ((-H, 0) if y > H-90 else (0, H) if y < 90 else (0,)): p = [np.int32(np.round((q+(ox, oy))*16))]; cv2.fillPoly(c, p, co, cv2.LINE_AA, 4); cv2.fillPoly(z, p, float(8.*k/n+r.uniform(0, 2)), cv2.LINE_AA, 4)
        return c, .92+0*z, z
    def labrado(): yy = np.mgrid[0:H, 0:W][0]; c, r, z = tierra_('#8a6547', '#6d4d36', 300); v = np.sin(2*np.pi*yy/H*8+.25*ruido(H, W, 90, 60, 301)); t = fbm(H, W, 22, 4, 302); c = mix(c, rgb('#4d3626'), .5*sm(.2, -1, v))*(1+.05*t)[..., None]; return c, r, z*.8+16*v+6*t
    def arena(): yy = np.mgrid[0:H, 0:W][0]; v = np.sin(2*np.pi*yy/H*20+3.*ruido(H, W, 130, 50, 310)); f = ruido(H, W, 1.2, 1.2, 311); g = ruido(H, W, 200, 120, 312); c = mix(B(H, W, '#d3b98a'), rgb('#b89a6b'), .35+.15*g-.12*v)*(1+.035*f)[..., None]; return c, .95+0*v, 4*v+.5*f+3*g
    def barro(): d, i, e = celdas(H, W, 260, 320); t = np.random.default_rng(5).normal(size=260)[i]; g = 1-sm(2, 9, d+2.5*ruido(H, W, 6, 6, 321)); c, r, z = tierra_('#c2a582', '#a88a68', 322, 0, .5); c = mix(c*(1+.04*t)[..., None], rgb('#4d3b2b'), g*.85); return c, r, z*.5-16*g+5*sm(30, 5, d)*(1-g)
    def nieve(): g = fbm(H, W, 200, 4, 330); f = ruido(H, W, 1.3, 1.3, 331); k = ruido(H, W, 260, 40, 332); c = mix(B(H, W, '#eff3f8'), rgb('#d3deec'), .28+.14*g)*(1+.010*f)[..., None]; return c, .55+.05*f, 7*g+3*k+.7*f
    def hielo(): d, i, e = celdas(H, W, 34, 340); d = warp(d, 30*ruido(H, W, 50, 50, 341), 30*ruido(H, W, 50, 50, 342)); g = 1-sm(0, 5, d); m = fbm(H, W, 160, 5, 343); b = sm(1.9, 2.6, ruido(H, W, 5, 5, 344)); c = mix(B(H, W, '#9fc0d2'), rgb('#6f9bb5'), .45+.2*m); c = mix(c, rgb('#e6f0f6'), np.maximum(g*.8, b*.5)); return mix(c, rgb('#eef4f8'), .7*sm(.8, 1.6, m)), .12+.4*g+.4*sm(.8, 1.6, m), 1.5*m-2*g
    def musgo(): c, r, z = cesped(['#7f8f4a', '#69793c', '#929d58'], '#454d2c', 90000, 350, (4, 11)); m = ruido(H, W, 40, 40, 351); return c*(1+.08*m)[..., None], r, z+7*m
    def calzada():
        g = fbm(H, W, 220, 4, 400); f = ruido(H, W, 1.6, 1.6, 401); k = ruido(H, W, 4, 4, 402); d, i, e = celdas(H, W, 9, 403); d = warp(d, 30*ruido(H, W, 26, 26, 404)+8*ruido(H, W, 5, 5, 406), 30*ruido(H, W, 26, 26, 405)+8*ruido(H, W, 5, 5, 407)); gr = (1-sm(0, 3.2, d))*sm(.5, 1.2, ruido(H, W, 150, 150, 408)); c = mix(B(H, W, '#6a6a69'), rgb('#515152'), .45+.09*g)*(1+.10*f+.05*k)[..., None]; c = mix(c, rgb('#a9a7a2'), .5*sm(1.7, 2.6, f)); return mix(c, rgb('#2b2b2c'), gr*.8), .93+0*g, 1.1*f+.8*k-4*gr
    def acera():
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); n = 10; p = H/n; u, v = xx % p, yy % p; b = np.minimum(np.minimum(u, p-u), np.minimum(v, p-v)); r = np.random.default_rng(410).normal(size=(n, n))[(yy//p).astype(int) % n, (xx//p).astype(int) % n]; q = p/4; pt = np.hypot(u % q-q/2, v % q-q/2); bo = sm(17, 12, pt)*sm(8, 14, b); j = 1-sm(2, 5, b); f = ruido(H, W, 1.5, 1.5, 411); g = fbm(H, W, 150, 4, 412); c = mix(B(H, W, '#b3aea4'), rgb('#98938a'), .4+.18*g+.16*r)*(1+.04*f)[..., None]; c = mix(c, rgb('#5f5a52'), j*.75); return c*(1+.05*bo)[..., None], .88+0*g, 4*bo-7*j+.5*f+.8*r
    def adoquin():
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); n = 26; m = 18; ph, pw = H/n, W/m; y = yy+5*ruido(H, W, 60, 60, 420); fi = np.floor(y/ph).astype(int) % n; x = xx+(fi % 2)*pw/2+4*ruido(H, W, 40, 40, 421); co = np.floor(x/pw).astype(int) % m; u, v = x % pw, y % ph; b = np.minimum(np.minimum(u, pw-u), np.minimum(v, ph-v))+1.6*ruido(H, W, 7, 7, 422); r = np.random.default_rng(423).normal(size=(n, m))[fi, co]; k = sm(3, 11, b); dm = np.sqrt(np.clip(b/(ph/2), 0, 1)); f = ruido(H, W, 1.6, 1.6, 424); c = mix(B(H, W, '#8f8a83'), rgb('#6f6a66'), .45+.28*r)*(1+.06*f)[..., None]; return mix(rgb('#4a443b')+np.zeros((H, W, 3), np.float32), c, k), .85+0*k, 14*dm*k+.7*f+1.5*r
    # ---- agua. La corriente va a lo largo del eje horizontal de la imagen (la y de los tramos) ----
    def rio(): w = ruido(H, W, 46, 20, 500)+.6*ruido(H, W, 20, 9, 501)+.3*ruido(H, W, 9, 5, 502); g = fbm(H, W, 200, 3, 503); c = mix(B(H, W, '#3b564c'), rgb('#54705f'), .4+.12*g+.10*w); return c, .07+0*g, 9*w
    def mar(): w = ruido(H, W, 60, 26, 510)+.55*ruido(H, W, 24, 13, 511)+.3*ruido(H, W, 10, 7, 512); g = fbm(H, W, 220, 3, 513); c = mix(B(H, W, '#23505c'), rgb('#3a6f78'), .4+.10*g+.12*w); return mix(c, rgb('#d5e2e0'), .55*sm(2.6, 3.3, w)), .07+0*g, 10*w
    def espuma(): w = ruido(H, W, 70, 7, 520)+.7*ruido(H, W, 30, 4, 521)+.5*ruido(H, W, 8, 3, 522); m = sm(-.9, .9, w); c = mix(B(H, W, '#8fb0ac'), rgb('#f3f8f7'), m); return c, .35+.2*m, 5*w
    FS = {'caliza': lambda: roca('#b5b1a6', '#918d82', '#6b665b', 1, liquen='#8a8f70'), 'granito': lambda: roca('#a5a19a', '#86827c', '#5d5a55', 40, grano=2.2, grieta=.8, nb=60, liquen='#7f8a5e'), 'arenisca': lambda: roca('#c79c6b', '#a87c50', '#855a38', 80, veta=5, grieta=.6), 'esquisto': lambda: roca('#75706b', '#5a5652', '#3d3a38', 120, veta=9, liquen='#8f8a4e'), 'arcilla': lambda: roca('#cbb18d', '#b1946c', '#8d7350', 160, veta=4, grieta=.35, nb=40),
          'hierba': lambda: cesped(['#5f7d39', '#547031', '#6f8b43', '#7a8b4a', '#8c9054'], '#36421f', 105000, 200), 'hierba_seca': lambda: cesped(['#c2a766', '#ad9152', '#d2ba7c', '#96854a'], '#7d6844', 80000, 210, calvas=1.25), 'hojarasca': lambda: hojas(['#9a6a38', '#7d5530', '#b5854a', '#6b4a2c', '#8f7a45'], 220, 15000, (26, 58), .5), 'acicula': lambda: hojas(['#8a6240', '#a37a4e', '#6d4c33', '#7d6a45'], 230, 60000, (26, 60), .045), 'tierra': lambda: tierra_('#8d7456', '#6f5940', 240, 900), 'labrado': labrado, 'arena': arena, 'rambla': lambda: guijas(*[tierra_('#bda684', '#a08a6a', 250)[k] for k in (0, 2)], 2600, 251, ('#b5a58c', '#93836c', '#c9bba2', '#8a7a6d'), 1.15), 'barro_seco': barro, 'nieve': nieve, 'hielo': hielo, 'musgo': musgo, 'calzada': calzada, 'acera': acera, 'adoquin': adoquin, 'rio': rio, 'mar': mar, 'espuma': espuma}
    J = [cv2.IMWRITE_JPEG_QUALITY, 84]
    def normal(z, k): gx = (np.roll(z, -1, 1)-np.roll(z, 1, 1))/2; gy = (np.roll(z, -1, 0)-np.roll(z, 1, 0))/2; v = np.dstack([-gx*k, gy*k, np.ones_like(gx)]); return np.uint8(np.round((v/np.linalg.norm(v, axis=2, keepdims=True)*.5+.5)*255))
    def guarda(p, c, r, z, k=.45): cv2.imwrite(p+'_Color.jpg', np.uint8(np.clip(c, 0, 255))[..., ::-1], J); cv2.imwrite(p+'_Normal.jpg', cv2.resize(normal(z, k), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)[..., ::-1], J); cv2.imwrite(p+'_ORM.jpg', np.uint8(cv2.resize(np.dstack([np.ones_like(r), np.clip(r, .05, 1), np.zeros_like(r)]), None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)*255)[..., ::-1], J)
    a = sys.argv[1:]
    if not a:
        import subprocess; ns = ['tiras', *SUELOS]; ps = [subprocess.Popen([sys.executable, __file__, *ns[i::4]]) for i in range(4)]; sys.exit(any([p.wait() for p in ps]))
    for n in a:
        if n == 'tiras':
            C = np.zeros((4096, 2048, 3), np.float32)+128; R = np.ones((4096, 2048), np.float32)*.8; Zt = np.zeros((4096, 2048), np.float32); y = 0
            for t, (p, _) in NAT.items():
                q = [np.concatenate([x[-BORDE:], x, x[:BORDE]]) for x in map(np.asarray, FT[t](p, 2048))]; s = slice(y, y+p+2*BORDE); C[s], R[s], Zt[s] = q; y += p+2*BORDE
            guarda(f'{TEX}/Naturaleza', C, R, Zt, .9)
        else: c, r, z = FS[n](); guarda(f'{SUE}/Suelo_{n.capitalize()}', c, r, z)
if __name__ == '__main__': main()
