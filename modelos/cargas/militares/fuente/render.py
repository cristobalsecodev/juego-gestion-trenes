"""Renders de comprobacion de cada vehiculo suelto. Uso: python render.py Pegaso_3046_Lona Jeep ...   (nombre+':atras' lo mira por detras)"""
import os, sys, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py'); r.DEST = AQUI+'/salida'
def main():
    for a in sys.argv[1:] or ['Pegaso_3046_Lona', 'Pegaso_3046_Aljibe', 'Pegaso_3046_Grua', 'Jeep']:
        n, _, atras = a.partition(':'); e = -1 if atras else 1; k = .56 if n == 'Jeep' else 1; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{AQUI}/salida/{n}_LOD0.glb')
        r.V = {'v': ((-6.6*k*e, -9.0*k*e, 3.6*k), (0, -.1*e, 1.35*k), 45)}; r.shoot(n+('_atras' if atras else ''), ['v'])
if __name__ == '__main__': main()
