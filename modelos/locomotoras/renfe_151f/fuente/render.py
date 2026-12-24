"""Renders de comprobacion de la maquina con su tender. Uso: python render.py [LODn] [@cuadro] vista vista...
Es el programa de la 242F con las cotas y las camaras de esta."""
import os
AQUI = os.path.dirname(os.path.abspath(__file__)); t = open(AQUI+'/../../renfe_242f/fuente/render.py', encoding='utf-8').read(); a, b = t.index('VISTAS = {'), t.index('def main():')
V_ = """VISTAS = {'tres_cuartos': ((8.6, -11.6, 2.5), (0, 5.6, 2.0), 38), 'derecha': ((-8.6, -11.6, 2.5), (0, 5.6, 2.0), 38), 'conjunto': ((16.5, -14.0, 5.0), (0, 9.8, 1.7), 42), 'lateral': ((60, 11.32, 2.6), (0, 11.32, 2.6), 0), 'lateral_dcho': ((-60, 11.32, 2.6), (0, 11.32, 2.6), 0), 'frente': ((-3.4, -7.8, 2.1), (0, -.3, 2.3), 40), 'mecanismo': ((-6.6, 4.4, 1.9), (-.9, 4.8, 1.15), 34),
          'techo': ((-7.6, -3.0, 9.5), (0, 6.0, 3.2), 38), 'cabina': ((-7.4, 14.6, 3.0), (-.9, 14.0, 2.4), 34), 'tender': ((9.4, 12.6, 3.8), (0, 19.8, 1.9), 34), 'trasera': ((-7.6, 31.0, 4.0), (0, 21.6, 1.9), 36)}
"""
t = t[:a]+V_+t[b:]
for x, y, n in (('242F', '151F', 2), ('242f', '151f', 2), ('OM, OT = 7.425, 19.97', 'OM, OT = 6.80, 19.09', 1), ("'ortho_scale', 27.6", "'ortho_scale', 26.6", 1)): assert t.count(x) == n, (x, t.count(x)); t = t.replace(x, y)
exec(compile(t, AQUI+'/render.py', 'exec'), globals())
