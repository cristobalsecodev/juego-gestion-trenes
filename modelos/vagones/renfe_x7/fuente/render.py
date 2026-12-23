"""Renders de comprobacion. Uso: python render.py vista vista...   (vista@Vaciado baja los troncos, vista@vacio los oculta)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import abierto as ab
VISTAS = {'tres_cuartos': ((7.6, -11.2, 3.2), (.1, -.5, 1.6), 38), 'foto': ((5.0, -8.4, 2.3), (.3, -2.2, 1.7), 34), 'lateral': ((60, 0, 1.9), (0, 0, 1.9), 0), 'arriba': ((5.5, -10.0, 7.5), (0, -.6, 1.4), 38), 'extremo': ((-3.2, -8.4, 2.2), (-.2, -4.2, 1.7), 40), 'puerta': ((4.4, -3.4, 1.7), (1.4, -1.7, 1.6), 40)}
if __name__ == '__main__': ab.render('Renfe_X7', 'x7', VISTAS)
