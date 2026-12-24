"""Fotos de todos los modelos de agua, en filas, para los README. Uso: python muestrario.py rios|costa|obras|barcos"""
import os, subprocess, sys, tempfile; AQ = os.path.dirname(os.path.abspath(__file__)); AGU = os.path.abspath(os.path.join(AQ, '..')); sys.path.insert(0, os.path.join(AGU, '..', 'escenario', 'comun'))
# lamina: filas de (altura de la vista en grados, separacion en metros, giro de todos, modelos). Con altura 90, vista desde arriba
HOJAS = {
    'rios': {'tramos': [(32, 30, 90, 'Rio Rio_Rapidos Canal'), (32, 22, 90, 'Arroyo Paso_Arroyo_Rio Orilla_Lago')], 'cascada': [(22, 30, 205, 'Cascada')]},
    'costa': {'tramos': [(24, 60, 90, 'Playa Playa_Dunas'), (18, 40, 90, 'Acantilado_Caliza Acantilado_Esquisto')], 'objetos': [(14, 24, 30, 'Faro Islote Escollera Embarcadero')]},
    'obras': {'puentes': [(12, 42, 75, 'Puente_Piedra Puente_Carretera')], 'presa': [(20, 60, 200, 'Presa')], 'otras': [(20, 26, 140, 'Molino_Agua Azud'), (24, 40, 65, 'Esclusa')]},
    'barcos': {'pequenos': [(16, 11, -50, 'Barca_Remos Lancha Velero Pesquero')], 'mercantes': [(16, 70, -60, 'Gabarra Granelero'), (14, 95, -60, 'Carguero_Contenedores Transbordador')]}}
SUELO = {'rios': -3, 'costa': -20, 'obras': -1.3, 'barcos': 0}
def una(sal, al, sep, giro, *ns):
    from vista import Vista, V, GIRO, bpy; import numpy as np, math
    al, sep, giro = float(al), float(sep), float(giro); v = Vista(suelo=SUELO[GR], color=(.12, .13, .07) if al == 90 else (.15, .15, .14)); lo, hi = np.full(3, 9e9), np.full(3, -9e9)
    for i, n in enumerate(ns):
        for o in (v.pon(f'modelos/agua/{GR}/{n}_LOD0', i*sep, 0, giro),): bpy.context.view_layer.update(); q = np.array([GIRO @ (p.matrix_world @ V(c)) for p in v.piezas.values() if p.type == 'MESH' for c in p.bound_box]); lo, hi = np.minimum(lo, q.min(0)), np.maximum(hi, q.max(0))
    v.luz(3.6, 50, -35); c = V((lo+hi)/2); w, p, h = hi-lo; a = math.radians(al)
    if al == 90: k = (p+3)/(w+3); return v.foto(sal, (c.x, c.y-.01, w*2), (c.x, c.y, 0), 38, (1500, int(1500*k)), 16, orto=w+3)
    H = h*math.cos(a)+p*math.sin(a); k = min(.62, max(.24, H/w*1.22)); d = max(w*1.05, H*1.12/k)/36*38+p/2; v.foto(sal, (c.x, c.y-d*math.cos(a), c.z+d*math.sin(a)), c, 38, (1500, int(1500*k)), 16)
if __name__ == '__main__':
    GR = sys.argv[1]
    if len(sys.argv) > 2: una(*sys.argv[2:]); sys.exit()
    from PIL import Image; T = tempfile.mkdtemp(); tareas = [(f'{T}/{h}_{i}.jpg', *map(str, q[:3]), *q[3].split()) for h, F in HOJAS[GR].items() for i, q in enumerate(F)]; os.makedirs(f'{AGU}/{GR}/renders', exist_ok=True)
    for i in range(0, len(tareas), 2): ps = [subprocess.Popen([sys.executable, __file__, GR, *t], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for t in tareas[i:i+2]]; assert not any([p.wait() for p in ps])
    for h, F in HOJAS[GR].items(): I = [Image.open(f'{T}/{h}_{i}.jpg') for i in range(len(F))]; o = Image.new('RGB', (1500, sum(i.height for i in I))); [o.paste(im, (0, sum(q.height for q in I[:k]))) for k, im in enumerate(I)]; o.save(f'{AGU}/{GR}/renders/{h}.jpg', quality=84); print(h, o.size)
