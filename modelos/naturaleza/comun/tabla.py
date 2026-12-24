"""Tabla de Markdown con los modelos de un grupo: climas, altura y triangulos, leidos de los GLB y las fichas. Uso: python tabla.py grupo"""
import glob, json, os, struct, sys; AQ = os.path.dirname(os.path.abspath(__file__)); g = sys.argv[1]; D = os.path.join(AQ, '..', g); DAT = os.path.join(AQ, '../../../datos/naturaleza')
NOM = {'atlantico': 'norte', 'alpino': 'Alpes', 'meseta': 'meseta', 'mediterraneo': 'Mediterráneo', 'desierto': 'desierto', 'boreal': 'Siberia', 'nordico': 'Escocia y Noruega'}
def tris(r):
    if not os.path.exists(r): return '—'
    b = open(r, 'rb').read(); j = json.loads(b[20:20+struct.unpack('<I', b[12:16])[0]]); return f"{sum(j['accessors'][p['indices']]['count']//3 for n in j['nodes'] if 'mesh' in n for p in j['meshes'][n['mesh']]['primitives']):,}".replace(',', ' ')
N = 4 if g == 'arboles' else 3; print('| Modelo | Qué es | Climas | Alto | '+' | '.join(f'LOD{k}' for k in range(N))+' |\n|'+'---|'*(4+N))
for r in sorted(glob.glob(D+'/*_LOD0.glb')): n = os.path.basename(r)[:-9]; f = json.load(open(f'{DAT}/{n.lower()}.json')); print(f"| `{n}` | {f['nombre']} | {', '.join(NOM[c] for c in f['climas'])} | {f['altura_m']:.{0 if f['altura_m'] > 99 else 1}f} m | ".replace('.', ',')+' | '.join(tris(r.replace('LOD0', f'LOD{k}')) for k in range(N))+' |')
