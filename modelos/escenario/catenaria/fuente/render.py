"""Renders de la catenaria. Uso: python render.py [vista]...   Van a ../renders"""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from vista import *; from trazado import Linea
SAL = AQUI+'/../renders/'
def tiende(p, a, b, alto=HILO):
    """tiende un vano entre dos puntos (x, y) de hilo"""
    L = math.dist(a, b); n, l = ('Vano_30', 30) if L < 40 else ('Vano_50', 50); o = p.pon('catenaria/'+n, a[0], a[1], math.degrees(math.atan2(b[0]-a[0], b[1]-a[1])), alto); o.scale = (1, L/l, 1)
def recta():
    p = Playa(); p.panto = 1; p.recta((0, -60, 0), 170); h = []
    for i in range(4): t = i % 2; p.pon(f'catenaria/Poste_Catenaria_{("Tira", "Empuja")[t]}', 0, -52+50*i); h.append(((.2, -.2)[t], -52+50*i))
    [tiende(p, a, b) for a, b in zip(h, h[1:])]; [p.pon('catenaria/Cable_50', 3.1, -52+50*i, 0, 8.22) for i in range(3)]; p.tren(0, 14, ['locomotoras/renfe_252', 'coches/renfe_aa8000']); p.foto(SAL+'recta.jpg', (-7.5, -15, 3.8), (1.2, 7, 4.0), 30); p.foto(SAL+'pantografo.jpg', (-3.4, 2.2, 6.9), (0, 9.2, 5.6), 40)
def curva():
    p = Playa(); L = Linea([('recta', 20), ('curva', 300, 40)]); n = int(L.L/6)
    for i in range(n): x, y, r = L.en(i*6); p.pon('via/Via_Hormigon_6', x, y, math.degrees(L.en(i*6+3)[2]))
    h = []
    for i in range(7): s = 5+30*i; x, y, r = L.en(s); g = math.degrees(r); p.pon('catenaria/Poste_Catenaria_Empuja', x, y, g); h.append(L.lado(s, -.2))
    [tiende(p, a, b) for a, b in zip(h, h[1:])]; p.foto(SAL+'curva.jpg', (-9, -14, 9), (12, 55, 1), 30)
def portico():
    p = Playa(); p.panto = 2; [p.recta((4.5*i, -60, 0), 130) for i in range(4)]
    for y in (-45, 0, 45):
        p.pon('catenaria/Portico_4', 0, y); [p.pon(f'catenaria/Soporte_Portico_{"Tira" if (y == 0) == (i % 2 == 0) else "Empuja"}', 4.5*i, y) for i in range(4)]
    for i in range(4): h = [(4.5*i+(.2 if (y == 0) == (i % 2 == 0) else -.2), y) for y in (-45, 0, 45)]; [tiende(p, a, b) for a, b in zip(h, h[1:])]
    p.tren(4.5, 22, ['locomotoras/renfe_269', 'vagones/renfe_jj2']); p.tren(13.5, 30, ['locomotoras/renfe_276']); p.foto(SAL+'portico.jpg', (-9, -24, 7), (7, 8, 4.4), 30)
def anclaje(): p = Playa(); p.recta((0, -40, 0), 52); p.pon('catenaria/Poste_Anclaje', 0, 0); p.pon('catenaria/Poste_Catenaria_Tira', 0, -31.25); tiende(p, (.2, -31.25), (2.68, -1.25)); p.foto(SAL+'anclaje.jpg', (-6, -13, 4), (2.6, 0, 3.7), 32)
if __name__ == '__main__': [globals()[n]() for n in sys.argv[1:] or ('recta', 'curva', 'portico', 'anclaje')]
