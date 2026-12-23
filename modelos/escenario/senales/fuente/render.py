"""Renders de las senales. Uso: python render.py [vista]...   Van a ../renders"""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from vista import *
SAL = AQUI+'/../renders/'
def fila(v, ns, paso, y=0, enc={}, pose={}):
    x0 = .78 if y else 0
    for i, n in enumerate(ns): v.pon('senales/'+n, x0+i*paso-2.832, y, pose=pose.get(n)); enc.get(n) and enciende(v, *enc[n])
def luminosas():
    v = Vista(); fila(v, ('Senal_Avanzada', 'Senal_Alta_3', 'Senal_Alta_4', 'Senal_Alta_5'), 1.9, enc={'Senal_Avanzada': ['Foco_verde', 'Foco_amarillo'], 'Senal_Alta_3': ['Foco_verde'], 'Senal_Alta_4': ['Foco_rojo', 'Foco_blanco'], 'Senal_Alta_5': ['Foco_rojo', 'Foco_azul']}); [(v.pon('senales/'+n, x-2.25, -1.5), enciende(v, *e)) for n, x, e in (('Senal_Baja_2', .9, ['Foco_blanco']), ('Senal_Baja_4', 4.6, ['Foco_rojo']))]; v.foto(SAL+'luminosas.jpg', (1.4, -8.5, 1.7), (2.8, 0, 1.55), 38)
def mecanicas(): v = Vista(); fila(v, ('Semaforo', 'Semaforo', 'Semaforo_Avanzada', 'Semaforo_Doble'), 3.2); v.pon('senales/Semaforo', 13-2.832, 0, pose={'Brazo': ('y', 45)}); v.pon('senales/Disco_Maniobras', 4.9-2.25, -2.5); v.foto(SAL+'mecanicas.jpg', (4.5, -17, 3.2), (6.6, 0, 3.7), 34)
def carteles(): v = Vista(); fila(v, ('Cartel_Anuncio_60', 'Cartel_Velocidad_30', 'Cartel_Velocidad_60', 'Cartel_Velocidad_100', 'Cartel_Silbar', 'Cartel_Bajar_Pantografo', 'Cartel_Fin_Via'), 1.55); fila(v, ('Punto_Kilometrico', 'Pantalla_Proximidad_3', 'Pantalla_Proximidad_2', 'Pantalla_Proximidad_1', 'Hito_Kilometrico', 'Hito_Hectometrico'), 1.55, -1.8); v.pon('senales/Cartel_Limite_Maniobra', 9.9-2.25, -1.8); v.foto(SAL+'carteles.jpg', (3.2, -12.5, 1.9), (4.7, 0, 1.2), 34)
def playa():
    v = Playa(); al = math.degrees(math.atan(1/9)); d = v.pieza('Desvio_Hormigon_D', (0, 0, 0)); v.recta((0, -24, 0), 24); v.recta(d['B'], 48); q = v.recta(d['C'], 40.747-20.374-10.523); c = v.pieza('Curva_Hormigon_R190_I', q); v.recta(c['B'], 24)
    v.pon('senales/Senal_Baja_2', 0, -2); enciende(v, 'Foco_blanco'); v.pon('senales/Piquete', 1.95, 48.5, 0); v.pon('senales/Senal_Alta_4', 4.5, 58, 180); v.pon('senales/Senal_Baja_4', 0, 62, 0); enciende(v, 'Foco_rojo'); v.pon('senales/Cartel_Velocidad_30', 0, 6); v.pon('via/Motor_Aguja', -2.35, 14.25-190*math.tan(math.radians(al)/2)+.45, 0, -.17); v.tren(4.5, 84, ['locomotoras/renfe_303']); v.foto(SAL+'en_la_via.jpg', (-3.2, -9, 3.2), (1.6, 14, .4), 30)
if __name__ == '__main__': [globals()[n]() for n in sys.argv[1:] or ('luminosas', 'mecanicas', 'carteles', 'playa')]
