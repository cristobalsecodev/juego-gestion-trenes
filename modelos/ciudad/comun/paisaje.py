"""Escenas de muestra de la ciudad, montadas solo con los modelos ya exportados.   Uso: python paisaje.py pueblo|ciudad [ancho_px muestras]   -> ../renders/"""
import importlib.util, json, os, sys; AQ = os.path.dirname(os.path.abspath(__file__)); CIU = os.path.abspath(os.path.join(AQ, '..')); NC = os.path.join(CIU, '..', 'naturaleza', 'comun')
_e = importlib.util.spec_from_file_location('paisaje_nat', os.path.join(NC, 'paisaje.py')); pn = importlib.util.module_from_spec(_e); _e.loader.exec_module(pn); from vista import *; import numpy as np; from montes import suave; GX, GY, T0, ruido, SOL = pn.GX, pn.GY, pn.T0, pn.ruido, pn.SOL
GR = {f.split('_LOD')[0]: g for g in os.listdir(CIU) if os.path.isdir(f'{CIU}/{g}') for f in os.listdir(f'{CIU}/{g}') if f.endswith('.glb')}
class Ciudad(pn.Paisaje):
    def f(s, n): return json.load(open(f'{RAIZ}/datos/ciudad/{n.lower()}.json'))
    def cosa(s, n, x, y, giro=0, dz=0., lv=None, hueco=None):
        """un modelo de ciudad sobre el terreno plano"""
        d = math.hypot(x-s.cam[0], y-s.cam[1]); lv = (0 if d < 90 else 1 if d < 200 else 2) if lv is None else lv; s.pon(f'modelos/ciudad/{GR[n]}/{n}_LOD{lv}', x, y, giro, T0+dz); h = s.f(n).get('huella_m')
        if h: r = math.radians(giro); [s.libre.append((x+a*math.cos(r)+b*math.sin(r), y-a*math.sin(r)+b*math.cos(r), 4)) for a in np.arange(h[0][0], h[0][2]+1, 4) for b in np.arange(h[0][1], h[0][3]+1, 4)]
        elif hueco: s.libre.append((x, y, hueco))
    def hilera(s, ns, x, y, rumbo, lado, retiro=0., sep=0.):
        """casas pegadas a lo largo de una calle: desde (x, y) hacia el rumbo, con la fachada en la linea. lado: 1, a la derecha; -1, a la izquierda"""
        r = math.radians(rumbo); u = np.array((math.sin(r), math.cos(r))); q = np.array((u[1], -u[0]))*lado; p = np.array((x, y), float); g = rumbo+90*lado
        for n in ns:
            if isinstance(n, (int, float)): p = p+u*n; continue
            a, b, c, _ = s.f(n)['huella_m'][0]; m = p+u*(-a if lado < 0 else c)-q*b+q*retiro; s.cosa(n, *m, g); p = p+u*(c-a+sep)
        return p
    def calle(s, n, x, y, rumbo, veces):
        L = s.f(n)['conexiones'][1]['posicion_m'][2]; r = math.radians(rumbo)
        for i in range(veces): s.cosa(n, x+math.sin(r)*L*i, y+math.cos(r)*L*i, rumbo, hueco=8)
        return x+math.sin(r)*L*veces, y+math.cos(r)*L*veces
    def via(s, y0, y1): s.recta((0, y0, 0), 150-y0); s.recta((0, 150, 0), y1-150, lv=2)
    def acaba(s, nombre):
        a = sys.argv[2:]; w = int(a[0]) if a else 1600; m = int(a[1]) if len(a) > 1 else 22; s.brota(); s.ambiente(); s.sc.view_settings.exposure = .3; s.foto(f'{CIU}/renders/{nombre}.jpg' if not a else f'{os.environ.get("TMPDIR", "/tmp")}/{nombre}.jpg', tuple(s.cam), s.mira, s.lente, (w, round(w*.5625)), m)
E_ = 'modelos/escenario/estacion/'; Z1 = .06
def pueblo():
    """la estacion, la calle que pasa por detras y la plaza del pueblo"""
    H = T0+0*GX+suave(110, 420, np.abs(GX-40))*40*(1+ruido(90, 1, .6))+suave(230, 700, GY)*45+suave(100, 160, np.abs(GX-40))*ruido(30, 2, 2); H = pn.llano(H); plaza = suave(37, 38, GX)*suave(76, 75, GX)*suave(27, 28, GY)*suave(67, 66, GY); bos = suave(-.05, .3, ruido(60, 4)+suave(90, 260, np.abs(GX-40))*.9-.5)
    v = Ciudad('atlantico', H, [('hierba', H*0), ('musgo', suave(.2, .8, ruido(20, 5))*.5), ('hojarasca', bos), ('tierra', suave(.6, .9, ruido(9, 6))*.5), ('adoquin', plaza)], (-24, -26, 21), (34, 52, 0), 27, 7000, ((.66, .76, .86), (.20, .42, .74), .6), (42, 232, 3.6, SOL), (4, 130)); v.via(-60, 560)
    v.convoy(24, ['unidades/renfe_592' if 0 else 'locomotoras/renfe_333_3']+[pn.COCHE1]+[pn.COCHE]*4)
    for i in range(20): v.pon(E_+'Anden_6', 0, -6+6*i)
    for i in range(2, 8): v.pon(E_+'Marquesina_6', 0, 12+6*i-6)
    v.pon(E_+'Edificio_Viajeros', 0, 46); X = 30
    for i in range(-4, 5): v.pon(E_+'Farola_Anden', 0, 44+i*13)
    v.cosa('Calle_Cruce_T', X, 82, 0, hueco=14); v.calle('Calle', X, 67, 180, 1); v.cosa('Calle_Paso_Cebra', X, 49, 0, hueco=5); v.calle('Calle_Aparcamiento', X, 1 , 0, 0); v.calle('Calle', X, 49, 180, 9); v.calle('Calle', X, 97, 0, 9); v.calle('Calle', X+15, 82, 90, 7)
    P = 'Casa_Pueblo_'; v.hilera([P+'Bar', P+'Blanca', P+'Ocre', P+'Azul', 'Casa_Soportales', P+'Piedra'], X+6.5, 27, 180, -1); v.hilera([P+'Rosa', P+'Ocre', P+'Blanca', P+'Piedra', P+'Azul', P+'Bar', P+'Blanca', P+'Ocre'], X+6.5, 101, 0, 1); v.hilera([P+'Piedra', P+'Azul', P+'Rosa', P+'Blanca', P+'Ocre', P+'Bar', P+'Azul'], X+20, 88.5, 90, -1)
    v.cosa('Ayuntamiento', 76+10.4, 47, 90); v.hilera(['Casa_Soportales', 'Casa_Soportales', P+'Ocre', 'Casa_Soportales'], 46, 27, 90, 1); v.cosa('Iglesia_Pueblo', 118, 66, 90); v.hilera(['Casa_Soportales', P+'Rosa', 'Casa_Soportales'], X+38, 75.4, 90, 1) if 0 else None
    v.cosa('Fuente_Plaza', 57, 47, hueco=4); [v.cosa('Terraza_Bar', 48+i*4, 31.5, i*40, hueco=2) for i in range(6)]; [v.pon(f'modelos/naturaleza/arboles/{k}_LOD0', x, y, x*50, T0).__setattr__('scale', (.6, .6, .6)) for x, y, k in ((19, 26, 'Abedul_A'), (17, 12, 'Roble_A'), (20, 0, 'Abedul_B'), (18, 70, 'Castano'), (16, 84, 'Abedul_A'), (18, 100, 'Roble_B'), (17, -16, 'Haya_A'))]; [v.cosa('Banco_Calle', 57+7*math.sin(a), 47+7*math.cos(a), math.degrees(a)+180, hueco=1) for a in (.8, 2.4, 3.9, 5.5)]; [v.cosa('Farola_Clasica', x, y, hueco=1) for x in (43, 71) for y in (33, 47, 62)]
    for x, y in ((43, 40), (43, 54), (71, 40), (71, 54), (50, 63), (64, 63)): v.pon('modelos/naturaleza/arboles/Castano_LOD0' if 0 else 'modelos/naturaleza/arboles/Roble_B_LOD0', x, y, x*31+y*17, T0).scale = (.55, .55, .55); v.cosa('Alcorque', x, y, hueco=2)
    v.cosa('Quiosco_Prensa', 41, 59, 300, hueco=2); v.cosa('Buzon', 25, 60, 90); v.cosa('Marquesina_Bus', 25, 26, -90); [v.cosa('Farola_Calle', X-6, y, 270-90+180, hueco=1) for y in (0, 20, 40, 66, 104, 128)]
    for n, x, y, g in (('Taxi', 28.2, 38, 0), ('Compacto', 31.8, 14, 180), ('Autobus', 28.2, 20, 0), ('Familiar', 31.8, 60, 180), ('Furgoneta', 56, 80.2, 270-180), ('Urbano', 28.2, 110, 0), ('Todocamino', 31.8, 126, 180), ('Clasico', 48, 83.8, 270), ('Berlina', 28.2, -8, 0), ('Camion_Reparto', 31.8, -14, 180)): v.cosa(n, x, y, g, Z1, hueco=3)
    v.cosa('Colegio', 84, 118, 90); v.cosa('Chale_A', 60, 128, 90); v.cosa('Chale_B', 60, 144, 90); v.cosa('Adosados', 52, 176, 90); v.cosa('Casa_Pueblo_Blanca', 14, 118, -90+180); v.cosa('Casa_Pueblo_Piedra', 14.5, 125, 90)
    B = lambda x, y: v.en(bos, x, y); c = pn.BIO['atlantico']; v.siembra(c['arboles']['pesos'], 90000, B, minimo=5.4, radio=900); v.siembra({'Castano': 1, 'Roble_A': 1, 'Abedul_A': 1}, 500, lambda x, y: .12*(1-B(x, y)), radio=300); v.siembra({'Hierba': 9, 'Hierba_Alta': 2, 'Margaritas': 1}, 26000, lambda x, y: .6*(v.en(plaza, x, y) < .1), radio=66, cerca=(22, 40, 400), alto=False, niveles=3, minimo=.5) if 0 else None
    v.lejania(((.10, .16, .05), (.16, .20, .07)), T0-6); v.fondo('Montana_Atlantica', 14, 2300, 40); v.fondo('Montana_Atlantica', 62, 2500, 160); v.fondo('Montana_Caliza', 38, 4200, 20, esc=1.2); v.acaba('pueblo')
def ciudad():
    """una avenida con edificios altos y el tren al lado"""
    H = T0+0*GX+suave(330, 640, np.abs(GX-60))*70*(1+ruido(90, 1, .5))+suave(520, 900, GY)*60; urb = suave(29, 31, GX+3*(GY > 50)*0)*suave(330, 300, GX)*suave(430, 400, GY); X = 46
    v = Ciudad('atlantico', H, [('hierba', H*0), ('musgo', suave(.2, .8, ruido(20, 5))*.5), ('hojarasca', suave(330, 400, np.abs(GX-60))), ('acera', urb)], (30, -34, 17), (50, 70, 6), 25, 5200, ((.68, .77, .86), (.22, .44, .75), .5), (40, 215, 3.6, SOL), (4, 130)); v.via(-60, 560); v.convoy(14, ['unidades/renfe_447' if 0 else 'locomotoras/renfe_252']+[pn.COCHE1]*6)
    v.cosa('Avenida_Calle', X, 24, hueco=20); v.calle('Avenida', X, 0, 180, 4); v.calle('Avenida', X, 48, 0, 6); v.cosa('Avenida_Cruce', X, 144, hueco=20); v.calle('Avenida', X, 168, 0, 14); v.calle('Calle', X+24, 24, 90, 8); v.calle('Avenida', X+24, 144, 90, 8); v.calle('Calle', X-24, 24, 270, 1)
    F = X+14.2; O = X-14.2
    v.hilera(['Edificio_Ensanche', 'Edificio_Moderno', 'Edificio_Ensanche', 'Hotel', 'Edificio_Moderno'], F, 34, 0, 1, sep=.4); v.hilera(['Edificio_Paris', 'Bloque_Ladrillo'], F, 14, 180, -1, sep=.4); v.hilera(['Edificio_Ensanche', 'Bloque_Terrazas', 'Edificio_Moderno', 'Edificio_Ensanche', 'Bloque_Ladrillo', 'Edificio_Moderno'], F, 160, 0, 1, sep=.4)
    v.hilera(['Bloque_Ladrillo', 'Edificio_Ensanche', 'Edificio_Moderno', 'Edificio_Ensanche'], O, 60, 0, -1, sep=.4); v.hilera(['Bloque_Ladrillo', 'Edificio_Moderno', 'Edificio_Ensanche', 'Edificio_Moderno', 'Bloque_Terrazas'], O, 176, 0, -1, sep=.4)
    v.cosa('Torre_Oficinas', X+60, 214, 90); v.cosa('Torre_Pisos', X+50, 60, 90); v.cosa('Torre_Pisos', X+78, 100, 90); v.cosa('Torre_Oficinas', X+112, 270, 90); v.cosa('Bloque_Terrazas', X+48, 118, 0); v.cosa('Hospital', X+92, 172, 90); v.cosa('Teatro', X+44, 175, 0)
    for i in range(20):
        y = 52+i*12
        if 118 < y < 172: continue
        v.pon(f'modelos/naturaleza/arboles/{("Chopo_A", "Roble_B")[i % 2]}_LOD{0 if y < 90 else 1}', X, y+6, i*77, T0+.15).scale = (.5, .5, .5); i % 2 or v.cosa('Farola_Doble', X, y, 90, .15)
    for i in range(16):
        for k in (-1, 1): y = 50+i*15; (118 < y < 172) or (v.pon(f'modelos/naturaleza/arboles/Haya_B_LOD{0 if y < 80 else 1}', X+k*12.2, y, i*50+k*30, T0+.15).__setattr__('scale', (.42, .42, .42)), v.cosa('Alcorque', X+k*12.2, y, 0, .15))
    for x, y, k in ((17, 4, 'Roble_A'), (22, -8, 'Abedul_A'), (15, 44, 'Roble_B'), (24, 40, 'Abedul_B'), (14, 33, 'Abedul_A'), (24, 9, 'Haya_A'), (11, 60, 'Roble_A'), (12, 78, 'Haya_B'), (11, 98, 'Abedul_B')): v.pon(f'modelos/naturaleza/arboles/{k}_LOD0', x, y, x*40, T0).scale = (.6, .6, .6)
    for x, y, g in ((20, 38, 200), (17, 11, 20), (20, 0, 90)): v.cosa('Banco_Calle', x, y, g)
    v.cosa('Parque_Infantil', 20, 50, 90)
    v.cosa('Semaforo_Baculo', X+9.4, 2.6, 0, .15); v.cosa('Semaforo_Baculo', X-9.4, 45, 180, .15); v.cosa('Semaforo_Calle', X+20, 28.4, 90+180, .15); v.cosa('Marquesina_Bus', X+10.6, 74, 270+0, .15); v.cosa('Quiosco_Prensa', X+12, 40, 60, .15)
    for n, x, y, g in (('Autobus', 7, 66, 180), ('Compacto', 3.4, -4, 180), ('Berlina', 7, -10, 180), ('Taxi', 3.4, 60, 180), ('Todocamino', 7, 96, 180), ('Electrico', 3.4, 84, 180), ('Moto', 6.6, 0, 180), ('Utilitario', -3.4, 52, 0), ('Policia', -7, 60, 0), ('Camion_Reparto', -7, 82, 0), ('Deportivo', -3.4, 74, 0), ('Familiar', -3.4, 100, 0), ('Todocamino_Grande', -7, 108, 0), ('Furgoneta', 3.4, 112, 180), ('Urbano', -7, 4, 0), ('Comercial', -3.4, -6, 0), ('Compacto', 7, 178, 180), ('Autobus', -7, 190, 0), ('Taxi', -3.4, 176, 0)): v.cosa(n, X+x, y, g, Z1)
    v.cosa('Todoterreno', X+18, 25.8, 270, Z1); v.cosa('Ambulancia', X+4, 22.2, 90, Z1)
    v.siembra(pn.BIO['atlantico']['arboles']['pesos'], 60000, lambda x, y: .8*(np.abs(x-60) > 330), minimo=5.4, radio=900, lejos=60); v.siembra({'Abedul_A': 1, 'Roble_A': 1}, 400, lambda x, y: .5*(x < -8), radio=260); v.lejania(((.10, .16, .05), (.16, .20, .07)), T0-6); v.fondo('Montana_Atlantica', 4, 2600, 40); v.fondo('Montana_Caliza', 22, 4400, 20, esc=1.2); v.fondo('Montana_Atlantica', -28, 2400, 160); v.acaba('ciudad')
if __name__ == '__main__': globals()[sys.argv[1]]()
