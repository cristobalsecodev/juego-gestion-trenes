"""Comprueba los GLB de la MMB contra su ficha. Que las bobinas asientan en las cunas lo comprueba verificar.py de cargas/acero."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../renfe_mmc3/fuente')); import plataforma as pl
pl.verificar('Renfe_MMB', 'renfe_mmb', AQUI+'/salida', (60000, 18500, 5300), 3.02, 2.47, apoyo='altura_apoyo_m'); print('CORRECTO')
