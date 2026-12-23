"""Comprueba los GLB del X7 contra su ficha: medidas, interior, piezas y troncos."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import modelo as m
m.ab.verificar('Renfe_X7', 'renfe_x7', AQUI+'/salida', (70000, 22000, 6000), 3.22, 3.23, m.XI, m.YI, m.PISO); print('CORRECTO')
