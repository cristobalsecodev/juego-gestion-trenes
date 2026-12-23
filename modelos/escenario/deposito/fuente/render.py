"""Renders del deposito. Uso: python render.py [vista]...   Van a ../renders"""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from vista import *
SAL = AQUI+'/../renders/'
def vapor(v, x, y, giro=0, loco='242F', padre=None):
    """una locomotora de vapor con su tender, con el centro de la maquina en (x, y)"""
    b = f'modelos/locomotoras/renfe_{loco.lower()}/Renfe_{loco}_'; v.pon(b+'Maquina_LOD0', x, y, giro); e2 = v.piezas['Enganche_2'].location.copy(); v.pon(b+'Tender_LOD0', 0, 0, giro); e1 = v.piezas['Enganche_1'].location; r = math.radians(giro); d = e2.y-e1.y; o = next(k for k in v.piezas.values() if k.parent is None); o.location = (-(x-d*math.sin(r)), -(y-d*math.cos(r)), 0)
def cochera(): v = Playa(); [v.recta((x, -42, 0), 72) for x in (0, 4.5)]; v.pon('deposito/Cochera', 0, 0, pose={f'Puerta_{i+1}': ('z', a) for i, a in enumerate((-90, 90, -86, 86))}); v.tren(0, 4, ['locomotoras/renfe_319']); v.tren(4.5, 24, ['locomotoras/renfe_333']); v.foto(SAL+'cochera.jpg', (-13, -22, 6), (2.5, 3, 3.2), 32)
def puente():
    v = Playa(hueco=(0, 0, 14.3)); [v.recta((13.92*math.sin(a), 13.92*math.cos(a), math.degrees(a)), 24) for a in [math.radians(k) for k in (180, -24, 0, 24, 48)]]; v.pon('deposito/Puente_Giratorio', 0, 0, pose={'Puente': ('z', -24)}); vapor(v, 4.6*math.sin(math.radians(24)), 4.6*math.cos(math.radians(24)), 24); v.foto(SAL+'puente_giratorio.jpg', (-21, -17, 12), (1, 1, 0), 34)
def servicio_vapor(): v = Playa(); v.recta((0, -42, 0), 84); v.recta((-9, -42, 0), 84); v.pon('deposito/Aguada', 0, -6.2, pose={'Brazo': ('z', 90)}); v.pon('deposito/Toma_Fuel', 0, 9); v.pon('deposito/Deposito_Agua', 11, -9); v.pon('deposito/Carbonera', 0, 27); v.pon('deposito/Arenero', -9, 4, 180); vapor(v, 0, 5, 0, '141F'); v.foto(SAL+'vapor.jpg', (-11, -22, 6.5), (2.5, 2, 2.6), 30)
def diesel(): v = Playa(); v.recta((0, -36, 0), 72); v.recta((-4.5, -36, 0), 72); v.pon('deposito/Surtidor_Gasoleo', 0, 0); v.pon('deposito/Foso_Inspeccion', -4.5, -12); v.tren(0, 13, ['locomotoras/renfe_310']); v.tren(-4.5, 28, ['locomotoras/renfe_303']); v.foto(SAL+'diesel.jpg', (-11, -16, 6), (.5, 0, 1.6), 32)
if __name__ == '__main__': [globals()[n]() for n in sys.argv[1:] or ('cochera', 'puente', 'servicio_vapor', 'diesel')]
