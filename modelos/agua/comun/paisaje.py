"""Escenas de muestra del agua, montadas solo con los modelos ya exportados.   Uso: python paisaje.py rio|costa|embalse [ancho_px muestras]   -> ../renders/"""
import importlib.util, json, os, sys; AQ = os.path.dirname(os.path.abspath(__file__)); AGU = os.path.abspath(os.path.join(AQ, '..')); NC = os.path.join(AGU, '..', 'naturaleza', 'comun')
_e = importlib.util.spec_from_file_location('paisaje_nat', os.path.join(NC, 'paisaje.py')); pn = importlib.util.module_from_spec(_e); _e.loader.exec_module(pn); from vista import *; import numpy as np; from montes import suave; GX, GY, T0, ruido, SOL = pn.GX, pn.GY, pn.T0, pn.ruido, pn.SOL
GR = {f.split('_LOD')[0]: g for g in os.listdir(AGU) if os.path.isdir(f'{AGU}/{g}') for f in os.listdir(f'{AGU}/{g}') if f.endswith('.glb')}
class Agua(pn.Paisaje):
    def a(s, n, x, y, giro=0, z=None, lv=None, esc=None):
        """un modelo de agua; z: altura de su origen"""
        d = math.hypot(x-s.cam[0], y-s.cam[1]); lv = (0 if d < 110 else 1 if d < 260 else 2) if lv is None else lv; o = s.pon(f'modelos/agua/{GR[n]}/{n}_LOD{lv}', x, y, giro, T0 if z is None else z); esc and setattr(o, 'scale', esc); return o
    def otro(s, r, x, y, giro=0, z=None, lv=0): return s.pon(f'modelos/{r}_LOD{lv}', x, y, giro, T0 if z is None else z)
    def sobre(s, n, linea, L=12., curva=None, dz=0.):
        """repite un tramo a lo largo de una linea de puntos, doblandolo como hara el juego"""
        P = np.array(linea, float); D = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); N = int(round(D[-1]/L)); k = D[-1]/(N*L); en = lambda d: np.array([np.interp(d, D, P[:, 0]), np.interp(d, D, P[:, 1])])
        for i in range(N):
            m = en((i+.5)*L*k); lv = 0 if np.hypot(*(m-s.cam[:2])) < 130 else 1 if np.hypot(*(m-s.cam[:2])) < 300 else 2; s.pon(f'modelos/agua/{GR[n]}/{n}_LOD{lv}', 0, 0, 0, 0)
            for o in s.piezas.values():
                if o.type != 'MESH': continue
                o.data = o.data.copy(); M = o.matrix_world.copy() if 0 else o.matrix_basis.copy(); v = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); x, y = -v[:, 0], -v[:, 1]; d = i*L*k+y*k; c = np.stack([np.interp(d, D, P[:, 0]), np.interp(d, D, P[:, 1])], 1); e = .5; t = np.stack([np.interp(d+e, D, P[:, 0])-np.interp(d-e, D, P[:, 0]), np.interp(d+e, D, P[:, 1])-np.interp(d-e, D, P[:, 1])], 1); t /= np.linalg.norm(t, axis=1, keepdims=True)+1e-9; q = c+np.stack([t[:, 1], -t[:, 0]], 1)*x[:, None]
                v[:, 0], v[:, 1], v[:, 2] = -q[:, 0], -q[:, 1], v[:, 2]+T0+dz; o.data.vertices.foreach_set('co', v.ravel()); o.data.update()
    def via(s, y0, y1): s.recta((0, y0, 0), 150-y0); s.recta((0, 150, 0), y1-150, lv=2)
    def acaba(s, nombre):
        a = sys.argv[2:]; w = int(a[0]) if a else 1600; m = int(a[1]) if len(a) > 1 else 22; s.brota(); s.ambiente(); s.sc.view_settings.exposure = .3; s.foto(f'{AGU}/renders/{nombre}.jpg' if not a else f'{os.environ.get("TMPDIR", "/tmp")}/{nombre}.jpg', tuple(s.cam), s.mira, s.lente, (w, round(w*.5625)), m)
def curva(f, a, b, n=200): return [f(t) for t in np.linspace(a, b, n)]
def dist(P): from scipy.spatial import cKDTree; return cKDTree(np.array(P)).query(np.stack([GX.ravel(), GY.ravel()], 1))[0].reshape(GX.shape)
def rio():
    """el tren cruza un rio por un puente de celosia; al lado, el puente viejo, el molino y una barca"""
    f = lambda t: (t, 62+16*math.sin(t/75)-.0*t); P = curva(f, -420, 420, 500); d = dist(P); pl = suave(26, 90, d); H = T0+0*GX+pl*ruido(70, 2, 3)+suave(150, 520, np.abs(GX))*40*(1+ruido(90, 1, .6))+suave(260, 760, GY)*55; H = pn.llano(H); H = H-suave(14.5, 9., d)*3.4; bos = suave(-.05, .3, ruido(60, 4)+suave(60, 230, np.abs(GX))*.9-.45)*suave(20, 34, d)
    v = Agua('atlantico', H, [('hierba', H*0), ('musgo', suave(.2, .8, ruido(20, 5))*.5), ('hojarasca', bos), ('tierra', suave(.6, .9, ruido(9, 6))*.4)], (-44, 14, 13), (12, 66, -2), 27, 7000, ((.66, .76, .86), (.20, .42, .74), .6), (40, 235, 3.6, SOL), (4, 130)); yr = f(0)[1]
    v.recta((0, -60, 0), 640); v.sobre('Rio', P); v.otro('escenario/estacion/Puente_Celosia_1', 0, yr-18, 0, 0); v.otro('escenario/estacion/Estribo_1', 0, yr-18, 0, 0); v.otro('escenario/estacion/Estribo_1', 0, yr+18, 180, 0); v.convoy(yr-24, ['locomotoras/renfe_276']+[pn.COCHE1]+[pn.COCHE]*4)
    xp = 58.; g = math.degrees(math.atan2(-(f(xp+1)[1]-f(xp-1)[1])/2, 1)); r = math.radians(g); v.a('Puente_Piedra', xp-18*math.sin(r)*1, f(xp)[1]-18*math.cos(r), g); xm = 27.; v.a('Molino_Agua', xm, f(xm)[1]-9.5, -90+180-180, None, 0); v.a('Barca_Remos', -22, f(-22)[1]-3, 70, T0-1.1); v.a('Barca_Remos', -17, f(-17)[1]+2.5, 110, T0-1.1)
    for x, k in ((-30, 'Chopo_A'), (-24, 'Abedul_A'), (-14, 'Chopo_B'), (14, 'Chopo_A'), (20, 'Abedul_B'), (40, 'Chopo_B'), (76, 'Chopo_A'), (84, 'Chopo_B')): v.otro(f'naturaleza/arboles/{k}', x, f(x)[1]+15.5, x*40)
    B = lambda x, y: v.en(bos, x, y); D_ = lambda x, y: v.en(d, x, y); c = pn.BIO['atlantico']; v.siembra(c['arboles']['pesos'], 110000, B, minimo=5.4, radio=900); v.siembra({'Castano': 1, 'Roble_A': 1}, 400, lambda x, y: .12*(D_(x, y) > 24), radio=300); v.siembra({'Junco': 3, 'Canaveral': 1}, 9000, lambda x, y: .5*(np.abs(D_(x, y)-10.6) < .9), radio=200, cerca=(40, 100, 999), alto=False, niveles=3, minimo=.8)
    v.siembra({'Hierba': 9, 'Hierba_Alta': 3, 'Margaritas': 1}, 40000, lambda x, y: .6*(D_(x, y) > 11.5), radio=62, cerca=(22, 40, 400), alto=False, niveles=3); v.lejania(((.10, .16, .05), (.16, .20, .07)), T0-6); v.fondo('Montana_Atlantica', 14, 2300, 40); v.fondo('Montana_Atlantica', 48, 2500, 160); v.fondo('Montana_Caliza', 30, 4200, 20, esc=1.2); v.acaba('rio')
def costa():
    """la via junto al mar: playa, acantilado, faro y barcos"""
    lin = suave(-6, -4, GX); H = T0+0*GX+suave(25, 300, GX)*60*(1+ruido(80, 1, .6))+suave(12, 40, GX)*ruido(26, 2, 2); H = pn.llano(H)*suave(-12, -10, GX)+(1-suave(-12, -10, GX))*T0; H = np.where(GX < -11.5, T0-9, H)
    v = Agua('mediterraneo', H, [('hierba_seca', H*0), ('hierba', suave(.2, .8, ruido(20, 5))*.6), ('tierra', suave(.6, .9, ruido(9, 6))*.5), ('caliza', suave(1.2, 2., ruido(14, 8)))], (-62, -30, 19), (-46, 66, -3), 25, 9000, ((.70, .79, .87), (.18, .42, .76), .5), (46, 222, 3.7, SOL), (4, 130))
    v.recta((0, -80, 0), 640); v.convoy(16, ['locomotoras/renfe_333_3']+[pn.COCHE1]+[pn.COCHE]*5); [v.a('Playa', -10, 24*(i+1), 180) for i in range(-6, 5)]
    for i in range(5, 16): v.a('Acantilado_Caliza', -10, 24*(i+1), 180, T0) if 0 else v.a('Playa', -10, 24*(i+1), 180)
    for i in range(24):
        for j in range(-4, 40): v.a('Lamina_Mar', -122-48*i, -60+48*j, 0, None, 0 if j < 3 and i < 3 else 1 if j < 8 and i < 8 else 2)
    v.a('Escollera', -14, 128, -90) if 0 else [v.a('Escollera', -34-12*i, 104, -90) for i in range(6)]; v.a('Islote', -122, 160, 30); v.a('Islote', -110, 104, 15, T0-.4, 0, (2.1, 1.7, .42)); v.a('Faro', -106, 104, 150, T0+.2); v.a('Velero', -78, 34, 200, T0-2.5); v.a('Pesquero', -62, 74, 150, T0-2.5); v.a('Carguero_Contenedores', -150, 330, 75, T0-2.5, 0); v.a('Transbordador', -250, 480, 240, T0-2.5, 0); v.a('Lancha', -66, 20, 170, T0-2.5)
    v.siembra({'Palmera_A': 1, 'Palmera_B': 1}, 260, lambda x, y: 1.*(np.abs(x-9) < 2), radio=300, minimo=9); v.siembra({'Pino_Carrasco_A': 3, 'Pino_Carrasco_B': 3, 'Pino_Pinonero': 3, 'Olivo_A': 1}, 9000, lambda x, y: .5*(x > 16), radio=700, minimo=7); v.siembra(pn.BIO['mediterraneo']['plantas']['pesos'], 12000, lambda x, y: .4*(x > 6), radio=200, cerca=(35, 80, 400), alto=False, niveles=3); v.lejania(((.30, .42, .48), (.32, .44, .50)), T0-2.7); v.fondo('Sierra_Seca', 32, 4200, 60, esc=1.1); v.fondo('Montana_Caliza', 14, 6200, 20, esc=1.2); v.acaba('costa')
if __name__ == '__main__': globals()[sys.argv[1]]()
