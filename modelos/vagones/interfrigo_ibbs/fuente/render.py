"""Renders de comprobacion. Uso: python render.py vista vista...   (vista@abierta corre la puerta de ese lado; vista@cargado, ademas, pone los pales de fruta)"""
import json, modelo as m; pl = m.pl; NOMBRE = 'Interfrigo_Ibbs'
VISTAS = {'tres_cuartos': ((7.6, -12.4, 3.1), (.1, -1.6, 1.9), 40), 'lateral': ((40, 0, 2.1), (0, 0, 2.1), 0), 'arriba': ((6.6, -11.5, 8.0), (0, -1.2, 1.8), 40), 'extremo': ((4.6, -11.4, 2.7), (.2, -6.2, 2.1), 40), 'puerta': ((6.4, -3.4, 2.7), (0, .9, 2.0), 32), 'bajos': ((5.0, -6.6, .9), (.8, -3.4, .95), 38)}
def preparar(n, O):
    O['Puertas_izq_1'].location = (m.FUERA, m.CORRE, 0)
    if n == 'cargado':
        for y, c in zip(json.load(open(pl.co.RAIZ+'/../datos/vagones/interfrigo_ibbs.json'))['huecos_carga_m'], ('platanos', 'naranjas', 'platanos')): b = set(O); pl.bpy.ops.import_scene.gltf(filepath=f'{pl.co.RAIZ}/cargas/fruta/Palets_{c}_LOD0.glb'); o = next(o for o in O if o not in b and o.parent is None and not o.name.startswith('Ico')); o.parent = O['Carga']; o.location = (0, y, 0)
if __name__ == '__main__': pl.renderizar(NOMBRE, 'ibbs', m.SAL, VISTAS, preparar)
