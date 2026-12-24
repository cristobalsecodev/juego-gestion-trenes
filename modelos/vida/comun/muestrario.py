"""Fotos de todos los modelos de personas y animales, en filas, para los README. Uso: python muestrario.py personas|animales"""
import os, subprocess, sys, tempfile; AQ = os.path.dirname(os.path.abspath(__file__)); VID = os.path.abspath(os.path.join(AQ, '..')); sys.path.insert(0, os.path.join(VID, '..', 'escenario', 'comun'))
# lamina: filas de (altura de la vista en grados, separacion en metros, giro de todos, modelos). Con altura 90, vista desde arriba
HOJAS = {
    'personas': {'viajeros': [(5, .85, 12, 'Viajero_Mochila Viajera_Maleta Viajero_Traje Viajera_Vestido Viajero_Joven Viajera_Joven'), (5, .85, -12, 'Viajero_Mayor Viajera_Mayor Nino Nina Viajero_Invierno Viajera_Invierno')], 'epoca': [(5, .85, 12, 'Epoca_Caballero Epoca_Dama Epoca_Mujer_1928 Epoca_Viajero Epoca_Verano'), (5, .85, -12, 'Epoca_Mozo Epoca_Obrero Epoca_Campesina Epoca_Nino_Prensa Epoca_Mujer_1955')], 'trabajo': [(5, .85, 12, 'Jefe_Estacion Maquinista Maquinista_Vapor Revisora Obrero_Via Obrera_Via Operario Agricultor'), (6, .85, 25, 'Sentado_Hombre Sentada_Mujer Sentado_Joven Sentada_Mayor')]},
    'animales': {'granja': [(8, 2.7, 60, 'Vaca_Frisona Vaca_Asturiana Vaca_Parda Toro Ternero'), (8, 2.5, 60, 'Caballo Caballo_Tordo Caballo_Silla Burro'), (8, 1.35, 60, 'Oveja Oveja_Cara_Negra Cordero Cabra Cabra_Blanca Cerdo Cerdo_Iberico')], 'monte_y_casa': [(8, 1.9, 60, 'Ciervo Cierva Corzo Reno Cabra_Montes Jabali'), (8, .9, 60, 'Perro Perro_Labrador Gato Gallina Gallo')], 'aves': [(8, .8, 50, 'Gaviota Ciguena Cuervo Paloma Pato Aguila'), (28, 1.7, 20, 'Gaviota_Volando Ciguena_Volando Cuervo_Volando Pato_Volando Aguila_Volando')]}}
def una(sal, al, sep, giro, *ns):
    from vista import Vista, V, GIRO, bpy; import numpy as np, math
    al, sep, giro = float(al), float(sep), float(giro); v = Vista(suelo=0, color=(.12, .13, .07) if al == 90 else (.15, .15, .14)); lo, hi = np.full(3, 9e9), np.full(3, -9e9)
    for i, n in enumerate(ns):
        for o in (v.pon(f'modelos/vida/{GR}/{n}_LOD0', i*sep, 0, giro),): bpy.context.view_layer.update(); q = np.array([GIRO @ (p.matrix_world @ V(c)) for p in v.piezas.values() if p.type == 'MESH' for c in p.bound_box]); lo, hi = np.minimum(lo, q.min(0)), np.maximum(hi, q.max(0))
    v.luz(3.6, 50, -35); c = V((lo+hi)/2); w, p, h = hi-lo; a = math.radians(al)
    if al == 90: k = (p+3)/(w+3); return v.foto(sal, (c.x, c.y-.01, w*2), (c.x, c.y, 0), 38, (1500, int(1500*k)), 16, orto=w+3)
    H = h*math.cos(a)+p*math.sin(a); k = min(.62, max(.24, H/w*1.22)); d = max(w*1.05, H*1.12/k)/36*38+p/2; v.foto(sal, (c.x, c.y-d*math.cos(a), c.z+d*math.sin(a)), c, 38, (1500, int(1500*k)), 16)
if __name__ == '__main__':
    GR = sys.argv[1]
    if len(sys.argv) > 2: una(*sys.argv[2:]); sys.exit()
    from PIL import Image; T = tempfile.mkdtemp(); tareas = [(f'{T}/{h}_{i}.jpg', *map(str, q[:3]), *q[3].split()) for h, F in HOJAS[GR].items() for i, q in enumerate(F)]; os.makedirs(f'{VID}/{GR}/renders', exist_ok=True)
    for i in range(0, len(tareas), 2): ps = [subprocess.Popen([sys.executable, __file__, GR, *t], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for t in tareas[i:i+2]]; assert not any([p.wait() for p in ps])
    for h, F in HOJAS[GR].items(): I = [Image.open(f'{T}/{h}_{i}.jpg') for i in range(len(F))]; o = Image.new('RGB', (1500, sum(i.height for i in I))); [o.paste(im, (0, sum(q.height for q in I[:k]))) for k, im in enumerate(I)]; o.save(f'{VID}/{GR}/renders/{h}.jpg', quality=84); print(h, o.size)
