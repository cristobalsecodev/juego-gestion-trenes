"""Renders de las vias. Uso: python render.py [vista]...   Van a ../renders"""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from vista import *
SAL = AQUI+'/../renders/'; Y = 14.25-190*math.tan(math.atan(1/9)/2)+.45
def rectas():
    v = Vista(); [v.pon(f'via/Via_{t}_6', x, i*6) for x, t in ((0, 'Madera'), (4.5, 'Hormigon')) for i in range(5)]; v.foto(SAL+'rectas.jpg', (7.6, -2.5, 2.3), (2.4, 6, -.3), 32)
def desvio():
    v = Vista(); v.pon('via/Desvio_Madera_D', 0, 0); v.pon('via/Palanca_Marmita', -2.35, Y, 0, -.172); v.pon('via/Via_Madera_6', 0, 34.5); v.pon('via/Via_Madera_6', 2.25, 34.5, 6.34); v.pon('via/Via_Madera_6', 0, -6); v.foto(SAL+'desvio.jpg', (-6.5, -3, 4.2), (1., 11, -.2), 32)
def corazon():
    v = Vista(); v.pon('via/Desvio_Hormigon_D', 0, 0); v.foto(SAL+'corazon.jpg', (2.6, 25.4, 2.3), (.9, 30.3, -.2), 34)
def agujas():
    v = Vista(); v.pon('via/Desvio_Hormigon_I', 0, 0); v.pon('via/Motor_Aguja', 2.35, Y, 180, -.17); v.foto(SAL+'agujas.jpg', (2.9, 1.3, 1.9), (.3, 5.6, -.2), 30)
def travesia():
    v = Vista(); v.pon('via/Travesia_Madera_D', 0, 0); v.foto(SAL+'travesia.jpg', (5.5, 9.5, 4.2), (-.2, 21.5, -.2), 34)
def toperas():
    v = Vista(); [v.pon(f'via/Via_{t}_6', x, i*6) for x, t in ((0, 'Madera'), (4.5, 'Hormigon'), (9, 'Hormigon')) for i in range(2)]; v.pon('via/Topera_Carril', 0, 9.3); v.pon('via/Topera_Hormigon', 4.5, 11.6); v.pon('via/Final_Nave', 9, 9.6); v.foto(SAL+'toperas.jpg', (11.5, .5, 3.6), (4., 10, .1), 32)
def paso():
    v = Vista(); [v.pon('via/Via_Hormigon_6', x, i*6) for x in (0, 4.5) for i in range(-1, 5)]; [v.pon('via/Paso_Nivel_Tablero', x, 6) for x in (0, 4.5)]; v.pon('via/Paso_Nivel_Rampa', 6.75, 9, 90); v.pon('via/Paso_Nivel_Rampa', -2.25, 9, -90); v.pon('via/Barrera', 8.1, 12.5, -90); v.pon('via/Barrera', -3.6, 5.5, 90); v.foto(SAL+'paso_a_nivel.jpg', (16, -3, 6), (2.2, 9.5, .5), 32)
def niveles():
    v = Vista()
    for k, s in enumerate(('', '_LOD1', '_LOD2')): [v.pon(f'via/Via_Hormigon_6{s or "_LOD0"}', k*6.5, i*6) for i in range(4)]
    v.foto(SAL+'niveles.jpg', (6.5, -7, 8), (6.5, 8, -.4), 30)
def escape():
    v = Vista(); v.pon('via/Desvio_Hormigon_D', 0, 0); v.pon('via/Desvio_Hormigon_D', 4.5, 69, 180); [v.pon('via/Via_Hormigon_6', 0, 34.5+6*i) for i in range(7)]; [v.pon('via/Via_Hormigon_6', 4.5, 28.5-6*i) for i in range(6)]; v.foto(SAL+'escape.jpg', (13, 8, 11), (1.6, 34, 0), 30)
def cruces():
    v = Vista()
    for x, gr in ((0, 45), (15, 80)):
        w = math.radians(gr); H = 2.25/math.sin(w); v.pon(f'via/Cruce_{gr}', x, 0)
        for t, u in (('Madera', 0), ('Hormigon', w)):
            for d in (H, H+6)[:1 if u else 2]: v.pon(f'via/Via_{t}_6', x+d*math.sin(u), d*math.cos(u), math.degrees(u)); v.pon(f'via/Via_{t}_6', x-d*math.sin(u), -d*math.cos(u), math.degrees(u)+180)
    v.foto(SAL+'cruces.jpg', (7.5, -17, 13), (7.5, -.6, 0), 34)
if __name__ == '__main__': [globals()[n]() for n in sys.argv[1:] or ('rectas', 'desvio', 'corazon', 'agujas', 'travesia', 'cruces', 'toperas', 'paso', 'niveles', 'escape')]
