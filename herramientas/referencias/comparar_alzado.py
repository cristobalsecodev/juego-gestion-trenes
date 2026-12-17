"""Superpone un modelo .glb sobre un alzado (imagen) para ver en qué se aparta del plano.

Renderiza el modelo en proyección ortográfica exactamente a la escala del dibujo y lo pinta
en rojo translúcido debajo de las líneas del plano. Donde el rojo asoma fuera de las líneas,
el modelo sobra; donde una línea del plano queda fuera del rojo, al modelo le falta.

Uso (Blender 4.2, sin interfaz; renderiza con Cycles en CPU, no necesita tarjeta gráfica):
  blender -b --python comparar_alzado.py -- MODELO.glb PLANO.png SALIDA.png \
      --vista lateral|frontal|planta --escala M_POR_PX --origen PX,PY [--espejo] [--zoom 3]

  --escala  metros por píxel del plano (p. ej. 20,38 m entre topes / píxeles entre topes).
  --origen  píxel del plano donde cae el origen del modelo:
            lateral: X = 0 (centro del vehículo) y Z = 0 (cabeza de carril);
            frontal: Y = 0 (eje de la vía) y Z = 0; planta: X = 0 e Y = 0.
  --espejo  da la vuelta al modelo (si en el plano la cabina A queda al otro lado).
  --zoom    aumenta la imagen de salida (por defecto 3) para ver mejor los detalles.
  --recorte x0,y0,x1,y1  guarda solo esa zona del plano (en píxeles del plano original).
"""
import argparse
import math
import os
import sys

import bpy
import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('modelo')
ap.add_argument('plano')
ap.add_argument('salida')
ap.add_argument('--vista', choices=('lateral', 'frontal', 'planta'), default='lateral')
ap.add_argument('--escala', type=float, required=True)
ap.add_argument('--origen', required=True)
ap.add_argument('--espejo', action='store_true')
ap.add_argument('--zoom', type=int, default=3)
ap.add_argument('--recorte')
a = ap.parse_args(argv)
ox, oy = (float(v) for v in a.origen.split(','))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=os.path.abspath(a.modelo))
if a.espejo:
    for o in scene.objects:
        if o.parent is None:
            o.scale.x *= -1

plano = bpy.data.images.load(os.path.abspath(a.plano))
W, H = plano.size
k = a.zoom
s = a.escala

# Cámara ortográfica que cubre todo el plano: el píxel (px, py) del plano corresponde a
# (px - ox) * s en el eje horizontal de la vista y (oy - py) * s en el vertical.
cam_data = bpy.data.cameras.new('Camara')
cam_data.type = 'ORTHO'
cam_data.ortho_scale = max(W, H) * s
cam_data.sensor_fit = 'HORIZONTAL' if W >= H else 'VERTICAL'
cam_data.clip_start = 0.1
cam_data.clip_end = 1000
cam = bpy.data.objects.new('Camara', cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
h = (W / 2 - ox) * s       # centro de la imagen en el eje horizontal de la vista
v = (oy - H / 2) * s       # centro de la imagen en el eje vertical de la vista
D = 100
if a.vista == 'lateral':     # mirando hacia +Y: +X queda a la derecha
    cam.location = (h, -D, v)
    cam.rotation_euler = (math.pi / 2, 0, 0)
elif a.vista == 'frontal':   # mirando desde +X hacia -X: +Y queda a la derecha
    cam.location = (D, h, v)
    cam.rotation_euler = (math.pi / 2, 0, math.pi / 2)
else:                        # desde arriba: +X a la derecha, +Y hacia arriba
    cam.location = (h, v, D)
    cam.rotation_euler = (0, 0, 0)

# Cycles en CPU (funciona sin tarjeta gráfica): solo interesa la silueta, que sale en el alfa.
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 4
scene.cycles.use_denoising = False
plano_mat = bpy.data.materials.new('Silueta')
plano_mat.use_nodes = True
bsdf = plano_mat.node_tree.nodes['Principled BSDF']
bsdf.inputs['Emission Color'].default_value = (1, 1, 1, 1)
bsdf.inputs['Emission Strength'].default_value = 1.0
scene.view_layers[0].material_override = plano_mat
scene.render.film_transparent = True
scene.view_settings.view_transform = 'Standard'
scene.render.resolution_x = W * k
scene.render.resolution_y = H * k
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
tmp = os.path.abspath(a.salida) + '.mascara.png'
scene.render.filepath = tmp
bpy.ops.render.render(write_still=True)

masc = bpy.data.images.load(tmp)
m = np.array(masc.pixels[:], dtype=np.float32).reshape(H * k, W * k, 4)[:, :, 3]
p = np.array(plano.pixels[:], dtype=np.float32).reshape(H, W, 4)[:, :, :3]
p = np.repeat(np.repeat(p, k, axis=0), k, axis=1)
lum = p.mean(axis=2, keepdims=True)              # 1 = papel, 0 = línea del plano
mm = m[..., None]
modelo = np.array([1.0, 0.55, 0.55])             # silueta del modelo en rojo claro
color = np.clip(lum * ((1 - mm) + mm * modelo), 0, 1)
out = np.concatenate([color, np.ones((H * k, W * k, 1), dtype=np.float32)], axis=2)
if a.recorte:
    x0, y0, x1, y1 = (int(v) for v in a.recorte.split(','))
    # las filas de Blender van de abajo arriba
    out = out[(H - y1) * k:(H - y0) * k, x0 * k:x1 * k]
res = bpy.data.images.new('Comparacion', out.shape[1], out.shape[0])
res.pixels[:] = out.ravel()
res.filepath_raw = os.path.abspath(a.salida)
res.file_format = 'PNG'
res.save()
os.remove(tmp)
print('COMPARACION', a.salida, flush=True)
