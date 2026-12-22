"""Comprueba los GLB de la MM2 contra su ficha. Que el acero cabe entre los teleros lo comprueba verificar.py de cargas/acero."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../renfe_mmc3/fuente')); import plataforma as pl
pl.verificar('Renfe_MM2', 'renfe_mm2', AQUI+'/salida', (60000, 19000, 4900), 2.95, 2.47); print('CORRECTO')
