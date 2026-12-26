"""Renders de los cargaderos con sus vagones, y de la playa completa. Uso: python render.py [vista]...   Van a ../renders"""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from vista import *
SAL = AQUI+'/../renders/'; V_ = 'vagones/renfe_'
def via(p, x=0, y=-30, L=60): p.recta((x, y, 0), L)
def carbon(): p = Playa(); via(p, 0, -36, 72); p.pon('mercancias/Cargadero_Carbon', 0, 0, pose={'Compuerta': (1.15, 0, 0)}); p.tren(0, 27, [V_+'t3', V_+'tt4', V_+'tt4', V_+'tt4']); p.pon('mercancias/Monton_Carbon', 34, 3); p.foto(SAL+'carbon.jpg', (-17, -27, 9), (5, 2, 4), 32)
def arrabio(): p = Playa(); via(p, 0, -45, 90); p.pon('mercancias/Cargadero_Arrabio', 0, 0, pose={'Canal': ('y', -9)}); p.tren(0, 45, ['vagones/torpedo']*3); p.foto(SAL+'arrabio.jpg', (-22, -31, 11), (4, 0, 6.6), 34)
def arrabio_cerca(): p = Playa(); via(p, 0, -45, 90); p.pon('mercancias/Cargadero_Arrabio', 0, 0, pose={'Canal': ('y', -9)}); p.tren(0, 45, ['vagones/torpedo']*3); p.foto(SAL+'arrabio_cerca.jpg', (-7, -10, 9.6), (3.4, 0, 6.6), 38)
def mineral(): p = Playa(); via(p, 0, -36, 72); p.pon('mercancias/Cargadero_Carbon', 0, 0, pose={'Compuerta': (1.15, 0, 0)}); p.tren(0, 27, ['vagones/obb_fansx']*5); p.pon('mercancias/Monton_Mineral', 34, 3); p.foto(SAL+'mineral.jpg', (-17, -27, 9), (5, 2, 4), 32)
def grano(): p = Playa(); via(p, 0, -36, 72); p.pon('mercancias/Silo_Grano', 0, 0, pose={'Tubo': ('y', 35.85)}); p.tren(0, 22, [V_+'tt5', V_+'tt5', V_+'tt8']); p.foto(SAL+'grano.jpg', (-20, -25, 9), (4, 2, 7), 30)
def cemento(): p = Playa(); via(p, 0, -36, 72); p.pon('mercancias/Silo_Cemento', 0, 0, pose={'Manga': (0, 0, -.97)}); p.tren(0, 5.12+14.24, [V_+'ttc9']*3); p.foto(SAL+'cemento.jpg', (-20, -22, 7), (2, 1, 7.5), 30)
def cisternas(): p = Playa(); via(p, 0, -36, 72); p.pon('mercancias/Cargadero_Cisternas', 0, 0, pose={'Brazo': ('z', 90), 'Pasarela': ('y', -84)}); p.tren(0, 8.05+16.74, [V_+'rr92']*3); p.pon('mercancias/Deposito_Combustible', 16, 4); p.foto(SAL+'cisternas.jpg', (-12, -13, 8), (2.5, 1, 2.2), 32)
def contenedores():
    p = Playa(); via(p, 0, -36, 72); p.recta((4.5, -36, 0), 72); [p.pon('mercancias/Grua_Via', x, -36+6*i) for x in (-3.6, 16.4) for i in range(12)]; C = 'contenedores/Contenedor_'; p.pon('mercancias/Grua_Portico', 0, 0, pose={'Agarre': (0, 0, -4.2), 'Cables': (0, 0, 0)}); c = p.piezas['Cables']; c.scale = (1, 1, (13.6-5.35)/(13.6-9.55))
    p.tren(0, 29.85, [(V_+'mmc3', ((C+'40_Azul', -3.05, 0), (C+'20_Rojo', 6.1, 0))), (V_+'mmc3', ((C+'20_Gris', -6.1, 0), (C+'20_Renfe', 6.1, 0))), (V_+'mmc3', ((C+'40_Verde', 3.05, 0),))]); p.pon('modelos/cargas/'+C+'20_Renfe', 0, 0, 0, 2.2)
    for x, y, z, n in ((9.5, -9, 0, '40_Verde'), (9.5, -9, 1, '40_Azul'), (12.3, -9, 0, '40_Azul'), (9.5, 5, 0, '20_Rojo'), (9.5, 11.5, 0, '20_Gris'), (12.3, 5, 0, '20_Renfe'), (12.3, 5, 1, '20_Rojo')): p.pon('modelos/cargas/'+C+n, x, y, 0, TIERRA+2.591*z)
    p.foto(SAL+'contenedores.jpg', (-17, -27, 9), (5, 0, 4.5), 30)
def acero(): p = Playa(); via(p, 0, -36, 72); p.pon('mercancias/Puente_Grua', 0, 0); A = 'acero/'; p.tren(0, 25, [(V_+'mm2', ((A+'Vigas_12', 0, 0),)), (V_+'mmb', ((A+'Bobina_28', -4.185, .33), (A+'Bobina_28', 4.185, .33))), (V_+'mm2', ((A+'Tubos_12', 0, 0),))]); [p.pon('modelos/cargas/acero/Bobina_15', x, y, 90, TIERRA+.02) for y in (-10.2, -7.6) for x in (5., 7., 9.)]; p.pon('modelos/cargas/acero/Palanquilla_12', 7.8, 4.5, 90, TIERRA+.24); p.foto(SAL+'acero.jpg', (-17, -24, 7.5), (4, 0, 3.6), 32)
def madera(): p = Playa(); via(p, 0, -36, 72); p.pon('mercancias/Grua_Pinza', 0, 0, pose={'Torreta': ('z', 60)}); p.tren(0, 22, [V_+'x7', V_+'x8', V_+'x8', V_+'xx']); [p.pon('mercancias/Pila_Troncos', 7.5+6.2*i, -11, 0) for i in range(2)]; p.pon('mercancias/Pila_Troncos', 9, 9, 0); p.pon('mercancias/Pila_Chatarra', 15, 5); p.foto(SAL+'madera.jpg', (-9, -21, 8), (5, 0, 1.8), 32)
def nave(): p = Playa(); via(p, 0, -36, 72); p.pon('mercancias/Nave_Mercancias', 0, 0, pose={'Puerta_1': (0, 3.15, 0), 'Puerta_2': (0, 3.15, 0)}); [p.pon('mercancias/Muelle_6', 0, -19.2-6*i) for i in range(1)]; p.pon('mercancias/Muelle_Rampa', 0, -19.2); [p.pon('modelos/cargas/palets/Palets_'+n, 3.6, y, 0, 1.2) for n, y in (('cajas', -4.2), ('sacos', 4.0))]; p.tren(0, 24, [V_+'jj2', V_+'j300000', V_+'j300000']); p.foto(SAL+'nave.jpg', (-14, -27, 6.5), (4, -3, 1.6), 32)
def rampas():
    p = Playa(); via(p, 0, -40, 40); p.recta((8, -40, 0), 40); p.pon('mercancias/Rampa_Testera', 0, 0, pose={'Plancha_1': (0, -1.05, .04), 'Plancha_2': (0, -1.05, .04)}); p.pon('mercancias/Rampa_Automoviles', 8, 0); p.tren(0, 0, [V_+'pmm', (V_+'pmm', (('carros/AMX_30E', 0, 0),))]); a = [('turismos/'+n, y, z) for n, y, z in (('Berlina_90', -3.7, 1.59), ('Compacto_actual', .8, 1.59), ('Utilitario_90', 4.8, 1.59))]; p.tren(8, 0, [(V_+'ma5', a)]); p.foto(SAL+'rampas.jpg', (-9, -13, 7), (4.5, 2, .8), 32)
def servicio(): p = Playa(); via(p, 0, -12, 60); p.pon('mercancias/Bascula', 0, 0); p.pon('mercancias/Galibo_Carga', 0, 24); p.pon('mercancias/Caseta_Maniobras', 0, 24); p.pon('mercancias/Descarrilador', 0, -4); p.pon('mercancias/Torre_Alumbrado', 9, 16); p.pon('mercancias/Farola_Playa', -4.5, 14); p.tren(0, 17, [V_+'xx']); p.foto(SAL+'servicio.jpg', (-9, -12, 5.5), (1.5, 12, 2.2), 28)
def monta():
    """playa: una via de paso, un haz de tres vias en diagonal y cargaderos en la ultima"""
    p = Playa(); al = math.degrees(math.atan(1/9)); paso = 4.5/math.sin(math.radians(al)); T = 'Hormigon'
    a = p.recta((0, -60, 0), 60); d = p.pieza('Desvio_Hormigon_D', a); p.recta(d['B'], 186); q = d['C']; k = paso-20.25/math.cos(math.radians(al)); fin = []
    for i, n in enumerate((1, 1)): q = p.recta(q, (k if i == 0 else 2*paso-paso-20.25)-14.25); e = p.pieza('Desvio_Hormigon_I', q); fin.append(p.recta(e['C'], (150, 108)[i])); q = e['B']
    q = p.recta(q, 2*paso-20.25-190*math.tan(math.radians(al/2))); c = p.pieza('Curva_Hormigon_R190_I', q); y0 = c['B'][1]; fin.append(p.recta(c['B'], 96))
    Y = 14.25-190*math.tan(math.radians(al)/2)+.45; p.pon('via/Palanca_Marmita', -2.35, Y, 0, -.17)
    for x, y, _ in fin: p.pon('via/Topera_Carril', x, y-2.6)
    return p, y0, fin
def playa():
    p, y0, fin = monta(); x3 = fin[2][0]; print('ultima via', x3, y0, fin)
    p.pon('mercancias/Silo_Grano', x3, y0+20, pose={'Tubo': ('y', 35.85)}); p.pon('mercancias/Cargadero_Carbon', x3, y0+56); p.pon('mercancias/Monton_Carbon', x3+34, y0+58); p.pon('mercancias/Caseta_Maniobras', 0, 8, 180); p.pon('mercancias/Bascula', 0, -30); p.pon('mercancias/Torre_Alumbrado', 13.6, y0+42); p.pon('mercancias/Farola_Playa', -4.6, 20)
    p.tren(x3, y0+41.5, [V_+'tt5', V_+'tt5', V_+'tt5']); p.tren(x3, y0+83, [V_+'tt4', V_+'tt4'])
    p.tren(0, 172, ['locomotoras/renfe_333_3', V_+'tt4', V_+'tt4', V_+'tt5', V_+'tt5', V_+'x8', V_+'x8', V_+'xx', (V_+'pmm', (('carros/AMX_30E', 0, 0),)), (V_+'pmm', (('carros/AMX_30E', 0, 0),))]); p.tren(4.5, 175, [V_+'rr92', V_+'rr92', V_+'jj2']); p.tren(4.5, 112, ['locomotoras/renfe_310']); p.tren(9, fin[1][1]-3, [(V_+'mmc3', (('contenedores/Contenedor_40_Azul', -3.05, 0), ('contenedores/Contenedor_20_Rojo', 6.1, 0))), V_+'j300000', V_+'j300000'])
    return p, y0, x3
def conjunto(): p, y0, x3 = playa(); p.foto(SAL+'conjunto.jpg', (30, -12, 24), (4, 84, 0), 30)
def conjunto_cerca(): p, y0, x3 = playa(); p.foto(SAL+'conjunto_cerca.jpg', (30, 108, 13), (7, 150, 2), 30)
def conjunto_agujas(): p, y0, x3 = playa(); p.foto(SAL+'conjunto_agujas.jpg', (-6, -7, 8), (4.5, 40, 0), 32)
if __name__ == '__main__': [globals()[n]() for n in sys.argv[1:] or ('carbon', 'arrabio', 'arrabio_cerca', 'mineral', 'grano', 'cemento', 'cisternas', 'contenedores', 'acero', 'madera', 'nave', 'rampas', 'servicio', 'conjunto', 'conjunto_cerca', 'conjunto_agujas')]
