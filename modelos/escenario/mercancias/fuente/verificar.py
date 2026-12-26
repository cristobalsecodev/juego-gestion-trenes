"""Comprueba la playa y los cargaderos: triangulos, galibo de la via, y que el punto de carga coincide con las bocas y los pisos de los vagones que ya existen."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from revisar import *
from modelo import MODELOS
GRANDE = {'Grua_Portico', 'Puente_Grua', 'Nave_Mercancias', 'Silo_Grano', 'Silo_Cemento', 'Cargadero_Carbon', 'Cargadero_Arrabio'}; LIBRE = {'Galibo_Carga', 'Calce_Mano', 'Descarrilador', 'Rampa_Testera', 'Rampa_Automoviles', 'Pila_Troncos', 'Pila_Chatarra', 'Monton_Carbon', 'Monton_Balasto', 'Monton_Mineral', 'Deposito_Combustible', 'Torre_Alumbrado', 'Farola_Playa', 'Grua_Via'}       # no tienen la via en x = 0, o van encima de ella
VAG = os.path.join(ESC, '..', 'vagones'); fv = lambda n: json.load(open(f'{DATOS}/../vagones/{n}.json'))
def vagon(n, *piezas):
    """caja de unas piezas de un vagon ya hecho, en (x, y, z)"""
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{VAG}/renfe_{n.lower()}/Renfe_{n}_LOD0.glb'); bpy.context.view_layer.update(); p = np.array([o.matrix_world @ v.co for o in bpy.data.objects if o.type == 'MESH' and o.name in piezas for v in o.data.vertices]); return p.min(0), p.max(0)
def uno(n):
    def f():
        normal('mercancias', n, 'grande' if n in GRANDE else 'mediano')
        F = ficha(n)
        if n not in LIBRE: galibo(Abierto('mercancias', n).pts(), n, techo=5.0)
        if 'punto_carga_m' in F: a = Abierto('mercancias', n); x, z, y = F['punto_carga_m']; p = a.pos('Carga'); pide((p-V((x, y, z))).length < .02, n, 'el nodo Carga no esta en punto_carga_m', p)
    return f
def punta(n, pieza, pista, t):
    """punto mas bajo de una pieza al final de su animacion, y el centro de esa boca"""
    a = Abierto('mercancias', n); a.posar(pista, t); p = a.pts(pieza); p = p[np.abs(p[:, 0]) < 1.2]; b = p[p[:, 2] < p[:, 2].min()+.03]; return b.mean(0), p
def cargas():
    print('  bocas de los vagones:')
    tt4 = vagon('TT4', 'Carga'); t3 = vagon('T3', 'Carga'); a = Abierto('mercancias', 'Cargadero_Carbon'); p = a.pts('Estructura'); b = p[(np.abs(p[:, 0]) < .8) & (np.abs(p[:, 1]) < 1) & (p[:, 2] < 5.8)]; pide(b[:, 2].min() > tt4[1][2]+.3, 'el cargadero de carbon choca con la carga'); [pide(np.abs(b[:, 0]).max() < v[1][0], 'la boca del carbon es mas ancha que', n) for n, v in (('TT4', tt4), ('T3', t3))]; print(f'   carbon: cae desde {b[:, 2].min():.2f} m en una TT4 cargada hasta {tt4[1][2]:.2f}')
    for n in ('TT5', 'TT8'): v = vagon(n, 'Tapa'); q, _ = punta('Silo_Grano', 'Tubo', 'Tubo_bajar', 4); pide(abs(q[0]) < .16 and v[0][0] < q[0] < v[1][0] and v[0][1] < q[1] < v[1][1] and .05 < q[2]-v[1][2] < .35, 'tubo del grano y', n, q, v); print(f'   grano: boca del tubo en x {q[0]:.2f}, z {q[2]:.2f}; tapa de la {n} a {v[1][2]:.2f}')
    v = vagon('TTC9', 'Tapa_1'); q, _ = punta('Silo_Cemento', 'Manga', 'Manga_bajar', 3); pide(abs(q[0]) < .05 and 0 < q[2]-v[1][2] < .12, 'manga del cemento', q, v); print(f'   cemento: manga a {q[2]:.2f}, tapa a {v[1][2]:.2f}')
    v = vagon('RR92', 'Tapa'); q, p = punta('Cargadero_Cisternas', 'Brazo', 'Brazo_girar', 4); pide(abs(q[0]) < .1 and 0 < q[2]-v[1][2] < .15, 'brazo de cisternas', q, v); print(f'   combustible: brazo en x {q[0]:.2f}, z {q[2]:.2f}; tapa a {v[1][2]:.2f}')
    c = json.load(open(f'{DATOS}/../cargas/contenedor_40_azul.json')); arriba = fv('renfe_mmc3')['altura_apoyo_m']+c['altura_m']; a = Abierto('mercancias', 'Grua_Portico'); a.posar('Agarre_bajar', 6); p = a.pts('Agarre'); pide(-.08 < p[:, 2].min()-arriba < 0, 'agarre de contenedores', p[:, 2].min(), arriba); print(f'   contenedores: los bulones entran {arriba-p[:, 2].min():.2f} m en un contenedor cuyo techo esta a {arriba:.2f}')
    a = Abierto('mercancias', 'Puente_Grua'); a.posar('Gancho_bajar', 4); p = a.pts('Gancho'); pide(1.2+.33+2.25 < p[:, 2].min() < 4.1, 'gancho del puente grua', p[:, 2].min()); print(f'   bobinas y acero: ganchos a {p[:, 2].min():.2f} m')
    for n in ('Muelle_6', 'Nave_Mercancias', 'Rampa_Testera'): z = ficha(n).get('altura_m', 1.2); [pide(abs(z-fv(w)['altura_piso_m']) <= .18, n, 'no queda a la altura del piso de', w) for w in ('renfe_j300000', 'renfe_jj2', 'renfe_dv', 'renfe_pmm', 'renfe_mm1', 'renfe_m1')]
    m = fv('renfe_ma5')
    for t, z in ((0, m['altura_piso_m']), (6, m['altura_piso_superior_m'])):
        a = Abierto('mercancias', 'Rampa_Automoviles'); a.posar('Tablero_subir', t); p = a.pts('Tablero'); e = p[p[:, 1] < p[:, 1].min()+.05]; q = a.arbol().ray_cast(V((.9, e[:, 1].min()+.1, 6)), V((0, 0, -1)))[0]; pide(q is not None and abs(q.z-z) < .06, 'el piso de la rampa no llega a', z, q); print(f'   automoviles: piso de la rampa a {q.z:.2f}, piso del MA5 a {z:.2f}')
T = {n: uno(n) for n in MODELOS}; T['cargas'] = cargas
if __name__ == '__main__': repartir(T)
