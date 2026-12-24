"""La 289 comparte caja, bogies y equipos con la 269: aqui se lee su codigo y se le cambian las lineas que las distinguen."""
import os
AQUI = os.path.dirname(os.path.abspath(__file__)); B269 = os.path.join(AQUI, '../../renfe_269/fuente')
def derivar(fichero, cambios, ns):
    """ejecuta en ns el fichero de la 269 con los cambios [(antes, despues, veces)]; falla si alguno ya no encaja"""
    t = open(os.path.join(B269, fichero), encoding='utf-8').read()
    for a, b, n in cambios:
        assert t.count(a) == n, f'{fichero}: {t.count(a)} veces en vez de {n}: {a[:70]}'; t = t.replace(a, b)
    exec(compile(t, os.path.join(AQUI, fichero), 'exec'), ns)
