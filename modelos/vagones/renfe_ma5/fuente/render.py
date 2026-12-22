"""Renders de comprobacion, con las dos mitades. Uso: python render.py vista vista...   (vista@noventa, vista@actuales o vista@mezcla llena los dos pisos de turismos)"""
import json, os, sys, bpy; from math import pi; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); RAIZ = AQUI+'/../../../../'
VISTAS = {'tres_cuartos': ((8.6, -19.5, 3.6), (.1, -6.4, 1.9), 36), 'foto': ((6.2, -17.5, 1.5), (-.4, -9.5, 2.3), 32), 'lateral': ((60, 0, 1.9), (0, 0, 1.9), 74), 'arriba': ((11, -17, 9.5), (0, -4, 1.5), 34), 'centro': ((8.2, -5.5, 2.4), (0, .4, 1.8), 32), 'bajos': ((5.0, -13.6, .9), (.9, -11.0, .9), 36)}
U, B, C, T = 'utilitario_90', 'berlina_90', 'compacto_actual', 'todocamino_actual'
CARGAS = {'noventa': [(B, U, B), (B, B, B), (U, B, U), (B, U, B)], 'actuales': [(C, C, C), (T, C, T), (C, C, C), (T, T, C)], 'mezcla': [(U, B, C), (T, B, U), (C, U, B), (B, T, C)]}          # piso de abajo y de arriba de cada mitad
COLORES = ('#a3191c', '#e4e4df', '#1f3f7a', '#8d949a', '#0f5a45', '#d8d8d2', '#b8862a', '#2b2e31')
def colocar(piso, fichas, hueco):
    """centros de los coches a lo largo de un piso, repartidos; None si no caben"""
    L = [f['longitud_m'] for f in fichas]; sobra = piso['hasta_m']-piso['desde_m']-sum(L)
    if sobra < hueco*(len(L)-1)-1e-6 or any(f['altura_m'] > piso.get('alto_libre_m', 99) for f in fichas): return None
    g = min(sobra/len(L), .35); y = piso['desde_m']+(sobra-g*(len(L)-1))/2; r = []
    for l in L: r.append(round(y+l/2, 3)); y += l+g
    return r
def ficha(p): return json.load(open(f'{RAIZ}datos/{p}.json'))
def trae(ruta, padre=None, pos=(0, 0, 0)):
    a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=ruta); n = [o for o in bpy.data.objects if o not in a]; o = next(o for o in n if o.parent is None and not o.name.startswith('Ico')); o.parent = padre; o.location = pos; return o, n
def vagon(carga, nivel=0, sal=AQUI+'/salida/Renfe_MA5'):
    """monta el vagon con sus dos mitades y la carga, con todos los coches mirando al mismo lado; devuelve los objetos"""
    f = ficha('vagones/renfe_ma5'); k = 0; todo = []
    for j, h in enumerate(f['mitades']):
        r, n = trae(f'{sal}_LOD{nivel}.glb', None, (0, h['centro_m'], 0)); r.rotation_mode = 'XYZ'; r.rotation_euler = (0, 0, pi*h['girado']); ca = next(o for o in n if o.name.startswith('Carga')); todo += n
        for p, L in zip(f['pisos'], CARGAS[carga][2*j:2*j+2] if carga else ()):
            F = [ficha('cargas/'+c) for c in L]
            for c, y in zip(F, colocar(p, F, f['separacion_coches_m'])):
                u, q = trae(f'{RAIZ}{c["modelo"]}_LOD{nivel}.glb', ca, (0, y, p['altura_m'])); u.rotation_mode = 'XYZ'; u.rotation_euler = (0, 0, pi*h['girado']); todo += q; k += 1; h_ = COLORES[(k*3+k//4) % 8]; rgb = [((v/255+.055)/1.055)**2.4 for v in (int(h_[i:i+2], 16) for i in (1, 3, 5))]
                for s in {s.material for o in q for s in o.material_slots if s.material.name.startswith('M_Pintura')}: pintar(s, rgb)
    return todo
def pintar(m, rgb):
    N = m.node_tree.nodes; L = [i for n in N if n.type == 'MIX' for i in n.inputs if i.type == 'RGBA' and not i.is_linked]; (L or [N['Principled BSDF'].inputs['Base Color']])[0].default_value = (*rgb, 1)
if __name__ == '__main__':
    import modelo as m; r = m.co.cargar('r252', m.co.RAIZ+'/locomotoras/renfe_252/fuente/render.py')
    for a in sys.argv[1:] or list(VISTAS):
        k, _, n = a.partition('@'); bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_MA5.blend', use_scripts=False, load_ui=False); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; vagon(n); r.DEST = AQUI+'/salida'; r.V = {k: VISTAS[k]}; r.shoot('ma5'+('_'+n if n else ''), list(r.V))
