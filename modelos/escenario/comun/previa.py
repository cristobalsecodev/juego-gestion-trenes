"""Vistas rapidas de modelos sueltos, para revisarlos: encuadra solo y pone un tramo de via si el objeto va junto a ella.
Uso: python previa.py carpeta_de_salida grupo Nombre[:acimut[:altura[:nivel]]]..."""
import sys; from vista import *; import numpy as np
sal, grupo = sys.argv[1:3]
for a in sys.argv[3:]:
    p = a.split(':'); n = p[0]; az = math.radians(float(p[1]) if len(p) > 1 else -35); al = math.radians(float(p[2]) if len(p) > 2 else 18); lv = p[3] if len(p) > 3 else '0'
    v = Vista(); v.pon(f'{grupo}/{n}_LOD{lv}'); bpy.context.view_layer.update(); q = np.array([GIRO @ (o.matrix_world @ V(c)) for o in v.piezas.values() if o.type == 'MESH' for c in o.bound_box]); lo, hi = q.min(0), q.max(0); c = V((lo+hi)/2); R = max(np.linalg.norm(hi-lo)/2, .3)
    if lo[0] < 2.3 and hi[0]-lo[0] > .3 and grupo != 'catenaria' or grupo == 'mercancias' and lo[0] < 4: [v.pon('via/Via_Hormigon_6', 0, y*6) for y in range(int(lo[1]//6)-1, int(hi[1]//6)+2)]
    d = V((math.sin(az)*math.cos(al), -math.cos(az)*math.cos(al), math.sin(al))); v.foto(f'{sal}/{n}{"" if lv == "0" else "_L"+lv}.jpg', c+d*R*3.1, c, 42, (760, 560), 8)
