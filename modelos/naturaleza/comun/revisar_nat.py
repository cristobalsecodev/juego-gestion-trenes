"""Comprobaciones de los modelos de naturaleza: reabre cada GLB y lo compara con su ficha y con el contrato. Lo usan los verificar.py de cada grupo."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.abspath(os.path.join(AQUI, '..')); sys.path[:0] = [AQUI, os.path.join(BASE, '..', 'escenario', 'comun')]
import revisar; from revisar import *; import struct
NDATOS = os.path.join(BASE, '..', '..', 'datos', 'naturaleza'); CLIMAS = {'atlantico', 'alpino', 'meseta', 'mediterraneo', 'desierto', 'boreal', 'nordico'}
# triangulos maximos de cada nivel (contrato)
TOPE = {'arbol': (8000, 2500, 600, 12), 'planta': (6000, 2500, 1100), 'roca': (6000, 1600, 400), 'relieve': (18000, 4500, 800), 'casa': (45000, 4500, 2000), 'otro': (7000, 1600, 900)}
CLASE = {'fondo': 'relieve', 'relieve': 'relieve', 'cortado': 'roca', 'roca': 'roca', 'nieve': 'roca', 'casa': 'casa', 'monumento': 'casa', 'energia': 'casa'}
PERMITIDO = ('M_Letreros', 'M_Vida', 'M_Lampara', 'M_Cristal', 'M_Pintura', 'M_Plastico', 'M_Faro', 'M_Piloto', 'M_Foco_', 'M_Hojas', 'M_Lejanos', 'M_Naturaleza', 'M_Montes', 'M_Suelo_', 'M_Escenario', 'M_Rotulos', 'M_Ventana', 'M_Agua', 'M_Via')
TOPE.update(edificio=(80000, 14000, 6000), mueble=(8000, 1500, 700), vehiculo=(32000, 5500, 2400), via=(4000, 1500, 600), cruce=(4500, 3000, 1500), cauce=(7000, 2600, 900), obra=(45000, 9000, 4000), barco=(40000, 7000, 3200), persona=(15000, 1500, 600), gran_obra=(80000, 22000, 9000)); PREFIJO = 'modelos/naturaleza'      # los modelos de ciudad cambian BASE, NDATOS y PREFIJO
CLASES = {}
def cabecera(r):
    with open(r, 'rb') as f: f.read(12); n = struct.unpack('<I', f.read(4))[0]; f.read(4); return json.loads(f.read(n))
def uno(grupo, n, extra=None):
    """triangulos, niveles que miden lo mismo, base en el suelo, altura de la ficha, texturas enlazadas, materiales y animaciones"""
    def f():
        F = json.load(open(f'{NDATOS}/{n.lower()}.json')); clase = F.get('clase_') or CLASES.get(grupo) or {'arboles': 'arbol', 'plantas': 'planta'}.get(grupo) or CLASE.get(F['tipo'], 'otro'); T = []; kb = []; caja = None; revisar.ESC = BASE
        'climas' in F and pide(set(F['climas']) <= CLIMAS and F['climas'], n, 'climas', F['climas']); pide(F['modelo'] == f'{PREFIJO}/{grupo}/{n}', n, 'la ficha apunta a otro modelo'); hay = [k for k in range(5) if os.path.exists(f'{BASE}/{grupo}/{n}_LOD{k}.glb')]; pide(hay == list(range(F['niveles'])), n, 'niveles', hay, 'y la ficha dice', F['niveles'])
        for lv in hay:
            a = Abierto(grupo, n, lv); J = cabecera(a.ruta); T.append(a.tri); kb.append(round(os.path.getsize(a.ruta)/1e3)); pide(a.tri <= TOPE[clase][lv], n, 'LOD', lv, a.tri, 'triangulos, tope', TOPE[clase][lv]); pide(a.malos <= max(2, a.tri*.002), n, lv, a.malos, 'triangulos sin area'); pide(sum(o.parent is None for o in a.o.values()) == 1 and n in a.o, n, lv, 'la raiz')
            p = a.pts(); lo, hi = p.min(0), p.max(0); t = max(hi-lo); p_ = np.isfinite(p).all(); pide(p_, n, lv, 'puntos imposibles')
            if lv == 0: caja = (lo, hi); pide(abs(hi[2]-F['altura_m']) < max(.25, .13*F['altura_m']) or n == 'Carambanos', n, 'mide', round(float(hi[2]), 2), 'de alto y la ficha dice', F['altura_m']); pide(-max(2.6, .04*t, F.get('hunde_m', 0)+.1) < lo[2] < .08 or n in ('Carambanos', 'Cables_Electricos') or F.get('en_anden'), n, 'no se apoya en el suelo', lo[2])
            else: tol = max(.25, (0, .10, .17, .20)[lv]*t); pide(np.abs(lo-caja[0]).max() < tol and np.abs(hi-caja[1]).max() < tol, n, 'LOD', lv, 'no mide como LOD0:', lo.round(2), hi.round(2), caja[0].round(2), caja[1].round(2))
            pide(a.pistas == (set(F.get('animaciones', ())) if lv == 0 else set()) or (lv and a.pistas == set(F.get('animaciones', ()))), n, lv, 'animaciones', a.pistas)
            for i in J.get('images', ()): q = os.path.normpath(os.path.join(os.path.dirname(a.ruta), i.get('uri', '-'))); pide('uri' in i and os.path.exists(q) and ('/texturas/' in q or '/suelos/' in q), n, lv, 'textura sin enlazar', i)
            for m in J['materials']:
                pide(m['name'].startswith(PERMITIDO), n, lv, 'material fuera del contrato', m['name']); h = m['name'] in ('M_Hojas', 'M_Lejanos'); pide(bool(m.get('doubleSided')) == h and (m.get('alphaMode', 'OPAQUE') != 'OPAQUE') == (h or m['name'] == 'M_Cristal'), n, lv, 'doble cara o recorte en', m['name'], m.get('doubleSided'), m.get('alphaMode'))
            pide(all('NORMAL' in q['attributes'] and (J['materials'][q['material']]['name'] in ('M_Ventana', 'M_Agua', 'M_Lampara', 'M_Cristal', 'M_Pintura', 'M_Plastico', 'M_Faro', 'M_Piloto') or 'M_Foco_' in J['materials'][q['material']]['name'] or 'TEXCOORD_0' in q['attributes']) for m in J['meshes'] for q in m['primitives']), n, lv, 'faltan normales o coordenadas de textura')
            extra and extra(a, F)
        pide(all(x >= y for x, y in zip(T, T[1:])), n, 'los niveles no van a menos', T); print(f'{n}: {T} triangulos, {(caja[1]-caja[0]).round(2)} m, {kb} kB', flush=True)
    return f
def grupo(g, modelos, extra=None): repartir({n: uno(g, n, extra) for n in modelos})
