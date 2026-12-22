"""Render de comprobacion. Uso: python render.py [piezas] [bobinas] [tren]"""
import json, os, sys, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py'); VISTAS = {'piezas': ((3.0, -17.5, 5.4), (-1.0, -2.5, .2), 40), 'bobinas': ((7.6, -5.4, 2.3), (3.7, 0, .95), 34), 'tren': ((16.5, -28, 6.8), (1.6, -.5, 1.8), 42)}
def trae(ruta, padre=None, y=0, z=0):
    a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=ruta); o = next(o for o in bpy.data.objects if o not in a and o.parent is None and not o.name.startswith('Ico')); o.parent = padre; o.location = (0, y, z); return o
def tren():
    """la 310 con dos MMB y dos MM2 cargadas"""
    F = lambda n: json.load(open(f'{co.RAIZ}/../datos/{n}.json')); L = F('locomotoras/renfe_310'); trae(co.RAIZ+'/../'+L['modelo']+'_LOD0.glb', y=-7); y = -7+L['longitud_m']/2
    for v, c in (('mmb', (('Bobina_28', 3), ('Bobina_15', 2), ('Bobina_15', 4))), ('mmb', (('Bobina_28', 1), ('Bobina_28', 5))), ('mm2', 'Tubos_12'), ('mm2', 'Carriles_18')):
        f = F('vagones/renfe_'+v); w = trae(co.RAIZ+'/../'+f['modelo']+'_LOD0.glb', y=y+f['longitud_m']/2); y += f['longitud_m']; n = next(o for o in w.children if o.name.startswith('Carga'))
        if v == 'mm2': trae(f'{AQUI}/../{c}_LOD0.glb', n)
        else: [trae(f'{AQUI}/../{b}_LOD0.glb', n, f['cunas'][k-1]['posicion_m'], f['cunas'][k-1]['altura_m'][b.lower()]) for b, k in c]
def main():
    for v in sys.argv[1:] or list(VISTAS):
        bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Acero.blend', use_scripts=False, load_ui=False)
        if v == 'tren': [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; tren()
        r.DEST = AQUI+'/salida'; r.V = {v: VISTAS[v]}; r.shoot('acero', [v])
if __name__ == '__main__': main()
