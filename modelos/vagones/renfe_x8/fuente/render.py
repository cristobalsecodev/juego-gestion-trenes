"""Renders de comprobacion. Uso: python render.py vista vista...   (vista@Vaciado baja los troncos, vista@vacio los oculta)"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../renfe_x7/fuente')); import abierto as ab
VISTAS = {'tres_cuartos': ((7.6, -11.2, 3.2), (.1, -.5, 1.6), 38), 'foto': ((4.6, -7.6, 2.0), (.5, -2.4, 1.75), 34), 'lateral': ((60, 0, 1.9), (0, 0, 1.9), 0), 'arriba': ((5.5, -10.0, 7.5), (0, -.6, 1.4), 38), 'extremo': ((-3.2, -8.4, 2.2), (-.2, -4.2, 1.7), 40), 'puerta': ((4.4, -1.9, 1.9), (1.4, 0, 1.7), 38)}
if __name__ == '__main__': ab.render('Renfe_X8', 'x8', VISTAS)
