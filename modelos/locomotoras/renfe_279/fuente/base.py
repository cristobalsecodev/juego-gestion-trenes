"""La 279 es la primera de la familia: aqui se lee el codigo de la 269, con los cambios de la 289, y se le cambian las lineas que las distinguen."""
import os
AQUI = os.path.dirname(os.path.abspath(__file__)); B269 = os.path.join(AQUI, '../../renfe_269/fuente')
B289 = os.path.join(AQUI, "../../renfe_289/fuente")
def derivar(fichero, cambios, ns):
    """ejecuta en ns el fichero de la 269 con los cambios [(antes, despues, veces)]; falla si alguno ya no encaja"""
    t = open(os.path.join(B269, fichero), encoding='utf-8').read()
    for a, b, n in cambios:
        assert t.count(a) == n, f'{fichero}: {t.count(a)} veces en vez de {n}: {a[:70]}'; t = t.replace(a, b)
    exec(compile(t, os.path.join(AQUI, fichero), 'exec'), ns)
def de_la_289(fichero, corte, ns):
    """carga las definiciones de un fichero de la 289 hasta la linea que empieza por corte, sin ejecutarlo"""
    t = open(os.path.join(B289, fichero), encoding='utf-8').read(); exec(compile(t[:t.index('\n'+corte)+1], os.path.join(AQUI, fichero), 'exec'), ns)
def cambia(lista, cambios):
    """retoca el texto nuevo de una lista de cambios: [(antes, despues)]"""
    for a, b in cambios:
        assert sum(q[1].count(a) for q in lista) > 0, f'289: ya no esta {a[:70]}'; lista[:] = [(q[0], q[1].replace(a, b), q[2]) for q in lista]
