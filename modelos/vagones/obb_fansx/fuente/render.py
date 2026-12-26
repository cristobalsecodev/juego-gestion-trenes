"""Renders de comprobacion. Uso: python render.py vista vista...   (vista@vacio quita el mineral; vista@volcado levanta la cuba, ya vacia)"""
import modelo as m; pl = m.pl
NOMBRE = 'OBB_Fansx'; VISTAS = {'tres_cuartos': ((7.6, -11.6, 3.7), (.1, -1.0, 1.75), 42), 'lateral': ((60, 0, 2.1), (0, 0, 2.1), 0), 'arriba': ((5.0, -8.2, 8.2), (0, -.6, 2.2), 38), 'extremo': ((-4.2, -10.2, 2.6), (-.1, -5.0, 1.8), 42), 'vuelco': ((-8.4, -11.0, 3.4), (-.6, -.8, 2.1), 40), 'bogie': ((5.2, -5.4, 1.2), (.8, -3.1, .75), 42)}
def preparar(n, O):
    O['Carga'].hide_render = True
    if n == 'volcado': g, c, b = m.postura(1); O['Caja'].rotation_euler[1] = -g; O['Costado'].rotation_euler[1] = -c; O['Bielas'].rotation_euler[1] = -b
if __name__ == '__main__': pl.renderizar(NOMBRE, 'fansx', m.SAL, VISTAS, preparar)
