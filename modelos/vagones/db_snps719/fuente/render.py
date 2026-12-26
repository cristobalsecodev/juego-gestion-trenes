"""Renders de comprobacion. Uso: python render.py vista vista...   (vista@vacio quita los troncos)"""
import modelo as m; pl = m.pl; NOMBRE = 'DB_Snps719'
VISTAS = {'tres_cuartos': ((9.0, -16.0, 4.2), (.1, -3.0, 1.7), 40), 'lateral': ((60, 0, 2.1), (0, 0, 2.1), 0), 'arriba': ((6.5, -15.0, 8.5), (0, -3.0, 1.6), 38), 'extremo': ((3.8, -14.4, 3.0), (.2, -8.8, 1.8), 42), 'teleros': ((4.8, -6.2, 2.7), (1.1, -3.0, 1.6), 36), 'bogie': ((5.6, -10.0, 1.3), (.6, -7.8, .9), 44)}
def preparar(n, O): O['Carga'].hide_render = True
if __name__ == '__main__': pl.renderizar(NOMBRE, 'snps', m.SAL, VISTAS, preparar)
