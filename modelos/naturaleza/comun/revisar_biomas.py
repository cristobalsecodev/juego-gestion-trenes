"""Comprueba biomas.json: que cada modelo y cada suelo que nombra existe, y que ningun modelo se queda sin clima. Uso: python revisar_biomas.py"""
import glob, json, os, sys; BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); D = os.path.join(BASE, '../../datos/naturaleza')
hay = {os.path.basename(f)[:-9] for f in glob.glob(f'{BASE}/*/*_LOD0.glb')}; suelos = {os.path.basename(f)[6:-10].lower() for f in glob.glob(f'{BASE}/suelos/*_Color.jpg')}; fichas = {json.load(open(f))['id']: json.load(open(f)) for f in glob.glob(f'{D}/*.json') if not f.endswith('biomas.json')}; mal = []
for c, b in json.load(open(f'{D}/biomas.json'))['climas'].items():
    n = [*b['arboles']['pesos'], *b['plantas']['pesos'], *b['hierba']]+[x for k, v in b.items() if isinstance(v, list) for x in v]; mal += [f'{c}: no existe {x}' for x in n if x not in hay]+[f'{c}: no existe el suelo {x}' for x in b['suelos'].values() if x not in suelos]
    mal += [f'{c}: {x} es de {fichas[x.lower()]["climas"]}' for x in n if x in hay and c.split('_')[0] not in fichas[x.lower()]['climas']]
mal += [f'sin ficha: {x}' for x in hay if x.lower() not in fichas]+[f'ficha sin modelo: {x}' for x in fichas if x not in {h.lower() for h in hay}]
print(len(hay), 'modelos,', len(suelos), 'suelos'); print('\n'.join(mal) or 'CORRECTO'); sys.exit(bool(mal))
