"""Comprueba los GLB de la M1 contra su ficha. Que el acero cabe entre los costados lo comprueba verificar.py de cargas/acero."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import dos_ejes as de
de.pl.verificar('Renfe_M1', 'renfe_m1', AQUI+'/salida', (56000, 18500, 4900), 3.11, 3.24); print('CORRECTO')
