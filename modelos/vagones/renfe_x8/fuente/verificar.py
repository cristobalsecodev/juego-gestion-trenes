"""Comprueba los GLB del X8 contra su ficha: medidas, interior, piezas y troncos."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import modelo as m
m.ab.verificar('Renfe_X8', 'renfe_x8', AQUI+'/salida', (70000, 22000, 6000), 3.03, 3.235, m.XI, m.YI, m.PISO); print('CORRECTO')
