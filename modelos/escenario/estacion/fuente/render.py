"""Renders de la estacion y de los puentes y tuneles. Uso: python render.py [vista]...   Van a ../renders"""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from vista import *
SAL = AQUI+'/../renders/'; H = .68
def monta():
    """estacion de dos vias con andenes laterales. La via 1 es la de la derecha (x = 0); la 2 esta a su izquierda"""
    v = Playa(); v.panto = 1; [v.recta((x, -72, 0), 150) for x in (0, -4.5)]
    for i in range(-7, 8): v.pon('estacion/Anden_6', 0, i*6); v.pon('estacion/Anden_6', -4.5, (i+1)*6, 180)
    for g, x, y in ((0, 0, -42), (180, -4.5, 48)): v.pon('estacion/Anden_Rampa', x, y, g)
    v.pon('estacion/Anden_Rampa_Fin', 0, 48); v.pon('estacion/Anden_Rampa_Fin', -4.5, -42, 180); v.pon('estacion/Edificio_Viajeros', 0, 0, pose={'Aguja_horas': ('x', -300), 'Aguja_minutos': ('x', -60)}); [v.pon('estacion/Marquesina_6', 0, y) for y in (-36, -30, -24, 18, 24)]; [v.pon('estacion/Marquesina_6', -4.5, y, 180) for y in (0, 6, 12)]; v.pon('estacion/Paso_Superior', -4.5, 30); v.pon('estacion/Paso_Vias', 0, -18); v.pon('estacion/Paso_Vias', -4.5, -18)
    for y in (-33, -27, -21, 21): v.pon('estacion/Banco', 5.3, y, 90, H); v.pon('estacion/Papelera', 5.4, y+1.6, 90, H)
    v.pon('estacion/Reloj', 4.4, -14.8, 0, H); v.pon('estacion/Cartel_Estacion', 5.2, -38, 90, H); v.pon('estacion/Cartel_Estacion', -9.7, -14, -90, H); v.pon('estacion/Cartel_Anden_1', 3.2, -18.6, 0, H); v.pon('estacion/Panel_Horarios', 5.5, 15.6, 90, H); [v.pon('estacion/Farola_Anden', -8.6, y, 90, H) for y in (-34, -22, -10)]; [v.pon('estacion/Banco', -9.6, y, -90, H) for y in (-30, -18, 3)]
    return v
def estacion(): v = monta(); v.tren(0, 14, ['locomotoras/renfe_269', 'coches/renfe_aa8000', 'coches/renfe_bb8500']); v.foto(SAL+'estacion.jpg', (-17, -52, 11), (1.5, -8, 2.8), 32)
def anden(): v = monta(); v.foto(SAL+'anden.jpg', (3.2, -43, 2.6), (3.4, -20, 2.2), 28)
def edificio(): v = monta(); v.foto(SAL+'edificio.jpg', (-14, -14, 4.2), (8, 0, 4.6), 26)
def enclavamiento(): v = Playa(); v.recta((0, -24, 0), 60); v.pon('estacion/Cabina_Enclavamiento', 0, 6); v.pon('senales/Semaforo_Doble', 0, 0); v.foto(SAL+'enclavamiento.jpg', (-9, -13, 4), (3.6, 5, 3.4), 30)
def subestacion(): v = Vista(); v.pon('estacion/Subestacion'); v.foto(SAL+'subestacion.jpg', (12, -23, 9), (1, 0, 1.5), 32)
def puente():
    v = Playa(suelo=-8.5, color=(.10, .13, .07)); v.recta((0, -30, 0), 96); v.pon('estacion/Estribo_1', 0, 0); v.pon('estacion/Puente_Celosia_1', 0, 0); v.pon('estacion/Estribo_1', 0, 36, 180); terraplen(v, (-60, -4), (40, 100)); v.tren(0, 40, ['locomotoras/renfe_333']+['vagones/renfe_tt5']*2+['vagones/renfe_j300000']); v.foto(SAL+'puente.jpg', (-27, -12, 1.5), (0, 18, -.6), 32)
def terraplen(v, *tramos, semi=4.3, alto=-8.5):
    """relleno de tierra bajo la via, solo para la foto"""
    for a, b in tramos:
        k = (TIERRA-alto)*1.5; P = [(-semi-k, alto), (semi+k, alto), (semi, TIERRA-.01), (-semi, TIERRA-.01)]; me = bpy.data.meshes.new('t'); c = [(-x, -y, z) for y in (a, b) for x, z in P]; me.from_pydata(c, [], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 3, 2, 1), (4, 5, 6, 7)]); me.materials.append(bpy.data.materials['suelo']); v.sc.collection.objects.link(bpy.data.objects.new('t', me))
def viaducto(): v = Playa(suelo=-12.4, color=(.10, .13, .07)); v.recta((0, -36, 0), 96); [v.pon('estacion/Viaducto_1', 0, 12*i) for i in range(-3, 5)]; v.tren(0, 34, ['locomotoras/renfe_276']+['coches/renfe_bb8500']*2); v.foto(SAL+'viaducto.jpg', (-34, -20, -5), (0, 10, -4), 32)
def tunel():
    v = Playa(); [v.recta((x, -30, 0), 78) for x in (0, 4.5, 24)]; v.pon('estacion/Tunel_Boca_2', 0, 0); v.pon('estacion/Tunel_Boca_1', 24, 0); [v.pon('estacion/Tunel_Tramo_2', 0, 1.2+6*i) for i in range(7)]; [v.pon('estacion/Tunel_Tramo_1', 24, 1.2+6*i) for i in range(7)]; v.tren(4.5, 6, ['locomotoras/renfe_310']); v.foto(SAL+'tunel.jpg', (4, -24, 5.5), (12, 0, 3.8), 26)
if __name__ == '__main__': [globals()[n]() for n in sys.argv[1:] or ('estacion', 'anden', 'edificio', 'enclavamiento', 'subestacion', 'puente', 'viaducto', 'tunel')]
