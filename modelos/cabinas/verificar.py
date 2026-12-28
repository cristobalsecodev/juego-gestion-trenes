"""Comprueba las cabinas exportadas. Uso: python verificar.py [Renfe_269 ...]     Sin nombres, todas. Sale con error si alguna falla.
Lo importante se mide desde los ojos del maquinista: que no haya agujeros, que ninguna cara este del reves, que lo de fuera no asome dentro y que se vea la via y el velocimetro."""
import bpy, os, sys, math, json, struct
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(os.path.join(AQUI, '../..')); sys.path.insert(0, AQUI)
from mathutils import Vector as V
from fichas import CABINAS
FIJOS = {'Cabina', 'Puesto', 'Parabrisas', 'Ojo_Maquinista', 'Ojo_Ayudante'}
MANDOS = {'clasica': {'Mando_Traccion', 'Mando_Freno', 'Inversor', 'Bocina', 'Aguja_Velocidad', 'Aguja_Freno'}, 'caseta': {'Mando_Traccion', 'Mando_Freno', 'Inversor', 'Aguja_Velocidad', 'Aguja_Freno'}, 'alta': {'Mando_Traccion', 'Mando_Freno', 'Inversor', 'Aguja_Velocidad', 'Aguja_Freno'}, 'vapor': {'Regulador', 'Mando_Freno', 'Inversor', 'Puerta_Hogar', 'Aguja_Velocidad', 'Aguja_Freno', 'Aguja_Caldera'}}
MANDOS['moderna'] = MANDOS['clasica']; MANDOS['americana'] = MANDOS['clasica'] | {'Freno_Loco', 'Freno_Dinamico'}
LUNA = ('Parabrisas', 'Cristales')
def revisa(n):
    f = CABINAS[n]; ruta = f'{RAIZ}/{f["de"]}_Cabina.glb'; mal = []; di = lambda ok, m: ok or mal.append(m)
    b = open(ruta, 'rb').read(); j = json.loads(b[20:20+struct.unpack('<I', b[12:16])[0]]); nodos = {k['name'] for k in j['nodes']}; clips = {a['name']: {j['nodes'][c['target']['node']]['name'] for c in a['channels']} for a in j.get('animations', [])}
    di(len(b) < 1.5e6, f'pesa {len(b)/1e6:.1f} MB'); di(all('bufferView' in i for i in j.get('images', [])), 'imagenes fuera del fichero'); raiz = [j['nodes'][i] for i in j['scenes'][0]['nodes']]
    di(len(raiz) == 1 and raiz[0]['name'] == n+'_Cabina' and not raiz[0].get('translation'), 'la raiz no es unica, no se llama <modelo>_Cabina o esta movida')
    falta = (FIJOS | MANDOS[f['familia']])-nodos; di(not falta, f'faltan nodos {sorted(falta)}'); sin = {m for m in MANDOS[f['familia']] if clips.get(m+'_mover') != {m}}; di(not sin, f'sin animacion {sorted(sin)}'); limpia = {k for k in nodos if k.startswith('Limpia_')}; di(f['familia'] == 'vapor' or limpia and clips.get('Limpia_barrer') == limpia, 'limpiaparabrisas sin animar')
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=ruta); bpy.context.view_layer.update(); sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); tr = sum(len(p.vertices)-2 for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith('Ico') for p in o.data.polygons); di(tr <= 30000, f'{tr} triangulos')
    ojo = bpy.data.objects['Ojo_Maquinista'].matrix_world.translation; abierta = f['familia'] == 'vapor' and not f.get('cerrada')
    def mira(d, o=ojo):
        """(primer nodo que se dibuja de cara, paso por un cristal, espaldas cruzadas a menos de 3 m)"""
        o = o.copy(); luna = False; esp = 0; org = o.copy()
        for _ in range(40):
            h = sc.ray_cast(dg, o, d)
            if not h[0]: return None, luna, esp
            k = h[4].name.split('.')[0]; o = h[1]+d*1e-4
            if k in LUNA: luna = True; continue
            if h[2].dot(d) < 0: return k, luna, esp
            esp += k == 'Cabina' and not luna
        return None, luna, esp
    def asoma_en(d):
        """lo de fuera se ve antes que el cristal y tapa algo de la cabina a mas de 1 cm. Mas cerca es la chapa de una ventana contra su jamba, y no se nota"""
        o = ojo.copy(); fuera = None
        for _ in range(40):
            h = sc.ray_cast(dg, o, d)
            if not h[0]: return False
            k = h[4].name.split('.')[0]; o = h[1]+d*1e-4
            if k in LUNA: return False
            if h[2].dot(d) >= 0: continue
            if k != 'Exterior': return fuera is not None and (h[1]-fuera).length > .01
            fuera = fuera or h[1].copy()
        return False
    N = 40000; fuga = esp = asoma = 0                                                      # esfera entera alrededor de los ojos: una mirada por grado cuadrado, que lo que asoma son lineas finas
    for i in range(N):
        z = 1-2*(i+.5)/N; a = i*2.399963; r = math.sqrt(1-z*z); d = V((r*math.cos(a), r*math.sin(a), z)); k, luna, e = mira(d)
        if abierta and d.y > .05: continue
        fuga += k is None and not luna; esp += e > 0 and not luna and k in (None, 'Exterior'); asoma += k == 'Exterior' and not luna and asoma_en(d)
    di(fuga <= N*.002, f'{fuga} de {N} miradas se escapan por un agujero'); di(esp <= N*.002, f'{esp} de {N} miradas ven la espalda de la pared'); di(not asoma, f'lo de fuera asoma dentro de la cabina en {asoma} de {N} miradas')
    via = [mira(V((math.tan(math.radians(a)), -1, math.tan(math.radians(e)))).normalized()) for a in range(-12, 13, 2) for e in range(-5, 3)] ; libre = sum(l for _, l, _ in via)/len(via)
    if f['familia'] == 'vapor': libre = max(sum(mira(V((math.tan(math.radians(c+a)), -1, math.tan(math.radians(e)))).normalized())[1] for a in range(-5, 6, 2) for e in range(-5, 3))/48 for c in range(-14, 15, 2))          # por la ventanilla de delante, no por la del costado
    # la 100 lleva el maquinista en el centro y el montante de sus dos lunas delante
    di(libre > (.45 if n == 'Renfe_100_M' else .6), f'solo se ve por delante el {libre:.0%}')
    ag = bpy.data.objects['Aguja_Velocidad'].matrix_world.translation; h = sc.ray_cast(dg, ojo, (ag-ojo).normalized()); di(h[0] and (h[1]-ag).length < .05, f'el velocimetro no se ve: lo tapa {h[4].name if h[0] else "nada"}'); baja = math.degrees(math.atan2(ojo.z-ag.z, math.hypot(ojo.x-ag.x, ojo.y-ag.y)))
    print(f'{"MAL " if mal else "bien"} {n}: {tr} triangulos, via {libre:.0%}, velocimetro {baja:.0f} grados abajo, fugas {fuga}, espaldas {esp}, asoma {asoma}'+''.join('\n       - '+m for m in mal), flush=True); return not mal
def fichas():
    """todo tren con puesto de conduccion dice en datos/ cual es su cabina, y el fichero esta"""
    mal = []; n = 0; escala = {f['de']+'_Cabina': f['velocimetro'] for f in CABINAS.values()}
    for c in ('locomotoras', 'unidades'):
        for a in sorted(os.listdir(f'{RAIZ}/datos/{c}')):
            j = json.load(open(f'{RAIZ}/datos/{c}/{a}', encoding='utf-8'))
            for q, k in [(a, j)] if c == 'locomotoras' else [(f'{a} {q}', k) for q, k in j['coches'].items() if k.get('cabina')]:
                n += 1; m = k.get('modelo_cabina')
                if not m or not os.path.exists(f'{RAIZ}/{m}.glb'): mal.append(f'{q}: {"no lleva modelo_cabina" if not m else "no existe "+m}')
                elif k.get('velocimetro_kmh') != escala.get(m): mal.append(f'{q}: velocimetro_kmh no es el de la cabina')
                if c == 'locomotoras' and k.get('cabinas') not in (1, 2): mal.append(f'{q}: falta cabinas')
    print(f'{"MAL " if mal else "bien"} datos: {n} puestos de conduccion'+''.join('\n       - '+m for m in mal)); return not mal
if __name__ == '__main__': sys.exit(0 if all([revisa(n) for n in sys.argv[1:] or CABINAS]+[fichas()]) else 1)
