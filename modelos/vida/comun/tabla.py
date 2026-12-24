"""Tabla de Markdown con los modelos de un grupo, leida de los GLB y las fichas. Con --pon, la cambia en su README.   Uso: python tabla.py grupo [--pon]"""
import glob, json, os, re, struct, sys; AQ = os.path.dirname(os.path.abspath(__file__)); g = sys.argv[1]; D = os.path.join(AQ, '..', g); DAT = os.path.join(AQ, '../../../datos/vida')
def tris(r): b = open(r, 'rb').read(); j = json.loads(b[20:20+struct.unpack('<I', b[12:16])[0]]); return f"{sum(j['accessors'][p['indices']]['count']//3 for n in j['nodes'] if 'mesh' in n for p in j['meshes'][n['mesh']]['primitives']):,}".replace(',', ' ')
def mide(f):
    return ', '.join(f'`{a}`' for a in f.get('animaciones', ())) or '—'
def _(f):
    if 'largo_m' in f and 'ancho_m' in f: return f"{f['largo_m']} × {f['ancho_m']} m"
    if 'huella_m' in f: h = f['huella_m']; return f"{max(q[2] for q in h)-min(q[0] for q in h):g} × {max(q[3] for q in h)-min(q[1] for q in h):g} m"
    return f"{f['ancho_m']:g} m" if 'ancho_m' in f else '—'
L = ['| Modelo | Qué es | Se mueve | Alto | LOD0 | LOD1 | LOD2 |', '|---|---|---|---|---|---|---|']
for r in sorted(glob.glob(D+'/*_LOD0.glb')): n = os.path.basename(r)[:-9]; f = json.load(open(f'{DAT}/{n.lower()}.json')); L.append((f"| `{n}` | {f['nombre']} | {mide(f)} | {f['altura_m']:.1f} m | ").replace('.', ',')+' | '.join(tris(r.replace('LOD0', f'LOD{k}')) for k in range(3))+' |')
if '--pon' in sys.argv: p = D+'/README.md'; t = open(p).read(); open(p, 'w').write(re.sub(r'\| Modelo \| Qué es .*?(?=\n\n|\Z)', lambda _: '\n'.join(L), t, flags=re.S))
else: print('\n'.join(L))
