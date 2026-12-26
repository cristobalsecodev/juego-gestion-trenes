"""Renders de comprobacion. Uso: python render.py vista vista...   (vista@volcado gira el recipiente; vista@vacio quita el arrabio)"""
import modelo as m; pl = m.pl; NOMBRE = 'Torpedo'
VISTAS = {'tres_cuartos': ((14.5, -25.5, 6.2), (0, -3.2, 1.5), 40), 'extremo_2': ((9.5, 20.5, 4.2), (0, 9.8, 1.9), 42), 'lateral': ((120, 0, 2.3), (0, 0, 2.3), 134), 'arriba': ((7.5, -6.5, 10.5), (0, -.4, 2.4), 40), 'boca': ((2.6, -2.7, 6.6), (0, 0, 4.0), 40), 'vuelco': ((11.5, -8.5, 3.6), (0, -1.0, 2.3), 38), 'bogie': ((6.6, -14.4, 1.7), (.4, -11.4, 1.2), 42), 'caseta': ((7.0, -17.0, 3.6), (0, -11.0, 2.0), 42)}
def preparar(n, O):
    if n == 'vacio': O['Carga'].hide_render = True; return
    M = pl.Matrix.Rotation(m.VUELCO, 3, 'Y'); O['Caja'].rotation_euler = O['Carga'].rotation_euler = (0, m.VUELCO, 0); O['Carga'].location = m.EJE-M @ m.EJE
if __name__ == '__main__': pl.renderizar(NOMBRE, 'torpedo', m.SAL, VISTAS, preparar)
