"""Tabla de Markdown con los modelos de un grupo: triangulos y tamano, leidos de los GLB. Uso: python tabla.py grupo"""
import glob, json, os, struct, sys; AQ = os.path.dirname(os.path.abspath(__file__)); g = sys.argv[1]; D = os.path.join(AQ, '..', g); DAT = os.path.join(AQ, '../../../datos/escenario')
def tris(r):
    b = open(r, 'rb').read(); j = json.loads(b[20:20+struct.unpack('<I', b[12:16])[0]]); return sum(j['accessors'][p['indices']]['count']//3 for n in j['nodes'] if 'mesh' in n for p in j['meshes'][n['mesh']]['primitives'])
print('| Modelo | Qué es | LOD0 | LOD1 | LOD2 |\n|---|---|---|---|---|')
for r in sorted(glob.glob(D+'/*_LOD0.glb')): n = os.path.basename(r)[:-9]; print(f"| `{n}` | {json.load(open(f'{DAT}/{n.lower()}.json'))['nombre']} | "+' | '.join(f'{tris(r.replace("LOD0", f"LOD{k}")):,}'.replace(',', ' ') for k in (0, 1, 2))+' |')
