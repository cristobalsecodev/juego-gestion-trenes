"""Comprueba los GLB de la MMC3 contra su ficha. Que los contenedores encajan en las clavijas lo comprueba verificar.py de cargas/contenedores."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import plataforma as pl
pl.verificar('Renfe_MMC3', 'renfe_mmc3', AQUI+'/salida', (56000, 18500, 5100), 2.60, 1.31, apoyo='altura_apoyo_m'); print('CORRECTO')
