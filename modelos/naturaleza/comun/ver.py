"""Pone modelos en fila y los fotografia, para revisarlos. Uso: python ver.py salida.jpg grupo separacion Nombre[_LODn]...   (-vNN antes del grupo: altura de la vista en grados; -f: foto apaisada y ajustada)"""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../escenario/comun')); from vista import *; import numpy as np
a = sys.argv[1:]; al = 8; monte = any(q.startswith(('Montana', 'Sierra', 'Colina')) for q in a)
if a[1].startswith('-v'): al = float(a.pop(1)[2:])
fila = '-f' in a; fila and a.remove('-f'); sal, grupo, sep = a[0], a[1], float(a[2]); v = Vista(suelo=None if monte else 0, color=(.12, .13, .07)); lo, hi = np.full(3, 9e9), np.full(3, -9e9)
for i, n in enumerate(a[3:]):
    n = n if '_LOD' in n else n+'_LOD0'; v.pon(f'modelos/naturaleza/{grupo}/{n}', i*sep, 0); bpy.context.view_layer.update(); q = np.array([GIRO @ (o.matrix_world @ V(c)) for o in v.piezas.values() if o.type == 'MESH' for c in o.bound_box]); lo, hi = np.minimum(lo, q.min(0)), np.maximum(hi, q.max(0))
v.luz(3.6, 52, 148); c = V((lo+hi)/2); w, h = hi[0]-lo[0], hi[2]-lo[2]; tam = (1500, 850)
if fila: k = min(.62, max(.26, (h*math.cos(math.radians(al))+(hi[1]-lo[1])*math.sin(math.radians(al)))/w*1.22)); tam = (1500, int(1500*k)); d = max(w/.94*1.04, h/k*1.18/.94)+(hi[1]-lo[1])/2
else: d = max(w/1.05, h*1.72)*1.32
r = math.radians(al); v.foto(sal, (c.x, c.y-d*math.cos(r), c.z*.9+d*math.sin(r)), c, 38, tam, 20 if fila else 14)
