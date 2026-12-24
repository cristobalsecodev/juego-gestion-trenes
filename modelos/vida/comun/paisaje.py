"""Escenas de muestra con personas y animales, montadas solo con los modelos ya exportados.   Uso: python paisaje.py anden|prado   -> ../renders/"""
import os, sys; AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQ, '../../escenario/comun')); from vista import *; import numpy as np
E, P, A, C, N = 'modelos/escenario/estacion/', 'modelos/vida/personas/', 'modelos/vida/animales/', 'modelos/ciudad/', 'modelos/naturaleza/'
PASO = {'Muslo_D': ('x', -22), 'Muslo_I': ('x', 20), 'Pierna_I': ('x', 24), 'Brazo_D': ('x', 18), 'Brazo_I': ('x', -18)}
class Escena(Playa):
    def _alza(s, n):
        """deja cada pieza en su postura de reposo: Blender abre los modelos en el primer paso de la animacion"""
        import struct
        for o in n:
            if o.animation_data: o.animation_data_clear(); o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0, 0); x, y, z = s.nodos.get(o.name.split('.')[0], (o.location.x, o.location.z, -o.location.y)); o.location = (x, -z, y)
    def pon(s, ruta, *a, **k):
        import struct
        if ruta.startswith('modelos/vida'): b = open(f"{RAIZ}/{ruta+('' if '_LOD' in ruta else '_LOD0')}.glb", 'rb').read(); s.nodos = {q['name']: q.get('translation', (0, 0, 0)) for q in json.loads(b[20:20+struct.unpack('<I', b[12:16])[0]])['nodes']}
        else: s.nodos = {}
        return super().pon(ruta, *a, **k)
def anden():
    """viajeros en el anden mientras llega el tren"""
    p = Escena(color=(.12, .13, .07)); p.recta((0, -40, 0), 90); [p.pon(E+'Anden_6', 0, -24+6*i) for i in range(12)]; [p.pon(E+'Marquesina_6', 0, -12+6*i) for i in range(6)]; p.pon(E+'Edificio_Viajeros', 0, 8); Z = .68
    for n, x, y, g in (('Jefe_Estacion', 2.5, -2.5, 200), ('Viajera_Maleta', 3.6, -6.2, 250), ('Viajero_Traje', 2.9, -8.0, 262), ('Viajero_Mochila', 4.3, -8.6, 230), ('Viajera_Joven', 3.5, -9.7, 280), ('Viajero_Joven', 4.6, -4.6, 240), ('Nino', 3.0, -10.6, 330), ('Viajera_Vestido', 3.5, -11.3, 290), ('Nina', 3.1, -11.9, 280), ('Viajero_Mayor', 5.0, -10.4, 255), ('Revisora', 2.6, 1.5, 180), ('Viajera_Mayor', 4.6, -1.6, 270), ('Viajera_Invierno', 3.3, 1.2, 250), ('Viajero_Invierno', 4.0, 3.6, 265)): p.pon(P+n, x, y, g-180, Z, pose=PASO if n in ('Viajera_Maleta', 'Nino', 'Viajero_Mochila', 'Viajera_Mayor') else None)
    p.pon(A+'Perro_Labrador', 4.3, -11.5, 120, Z); p.pon(A+'Paloma', 2.6, -12.6, 40, Z); p.pon(A+'Paloma', 3.0, -13.1, 170, Z); p.tren(0, 7, ['locomotoras/renfe_333_3', 'coches/renfe_aa8000', 'coches/renfe_bb8500'][::1]) if 0 else p.tren(0, 40, ['coches/renfe_bb8500', 'coches/renfe_aa8000']); p.luz(3.6, 44, -30); p.sc.view_settings.exposure = 1.0; p.foto(AQ+'/../renders/anden.jpg', (1.9, -17.0, 2.7), (3.9, -4, 1.5), 34, (1600, 900), 24)
def prado():
    """vacas pastando junto a la via"""
    p = Escena(color=(.10, .17, .045)); p.recta((0, -30, 0), 120); r = np.random.default_rng(3); T = TIERRA
    for n, x, y, g, pas in (('Vaca_Frisona', 8, -3, 60, 1), ('Vaca_Asturiana', 11, 2, 250, 0), ('Ternero', 9.4, -.4, 30, 0), ('Vaca_Asturiana', 15, -2, 120, 1), ('Vaca_Frisona', 13.5, 8, 300, 1), ('Vaca_Parda', 18, 5, 200, 0), ('Caballo', 21, 11, 240, 1), ('Oveja', 7.2, 6.5, 80, 1), ('Oveja', 8.4, 8.2, 140, 0), ('Cordero', 7.6, 7.4, 200, 0), ('Oveja_Cara_Negra', 9.6, 6.9, 300, 1)): p.pon(A+n, x, y, g, T, pose={'Cuello': ('x', 74 if 'Vaca' in n or 'Cab' in n else 64)} if pas else None)
    p.pon(P+'Agricultor', 6.6, -5.2, 330, T); p.pon(A+'Perro', 7.3, -6.1, 170, T); [p.pon(N+'rural/Cerca_Madera', 5.4, -14+3*i, 0, T) for i in range(16)]; p.pon(N+'rural/Horreo', 26, 22, 220, T); [p.pon(N+f'arboles/{k}', x, y, x*31, T) for k, x, y in (('Roble_A', 20, 20), ('Castano', 34, 14), ('Abedul_A', 14, 26), ('Roble_B', 30, 34), ('Haya_A', 8, 38))]
    for i in range(1500): x, y = r.uniform(5.8, 26), r.uniform(-9, 26); p.pon(N+'plantas/'+('Hierba', 'Hierba', 'Hierba_Alta', 'Margaritas')[int(r.integers(4))]+'_LOD1', x, y, r.uniform(0, 360), T-.03)
    p.tren(0, 60, ['locomotoras/renfe_319']+['vagones/renfe_tt5']*3); p.luz(3.6, 46, -50); p.sc.view_settings.exposure = .5; p.foto(AQ+'/../renders/prado.jpg', (2.8, -14.5, 2.6), (11, 4, .2), 30, (1600, 900), 24)
if __name__ == '__main__': globals()[sys.argv[1]]()
