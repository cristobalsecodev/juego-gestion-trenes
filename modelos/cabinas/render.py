"""Renders de las cabinas ya exportadas, tal como las ve el juego (una sola cara).
Uso: python render.py CARPETA Renfe_269[:vista[:pixeles]] ...     vistas: ojo, abajo, atras, ayudante, puesto"""
import bpy, os, sys, math
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(os.path.join(AQUI, '../..')); sys.path.insert(0, AQUI)
from mathutils import Vector as V
from fichas import CABINAS
def escena(n, muestras=24):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{RAIZ}/{CABINAS[n]["de"]}_Cabina.glb'); sc = bpy.context.scene; bpy.context.view_layer.update()
    for m in bpy.data.materials:                                                              # las espaldas de las caras no se dibujan
        if not m.node_tree or 'Cristal' in m.name or 'Parabrisas' in m.name: continue
        N, L = m.node_tree.nodes, m.node_tree.links; sal = next(k for k in N if k.type == 'OUTPUT_MATERIAL'); de = sal.inputs[0].links[0].from_socket; g = N.new('ShaderNodeNewGeometry'); t = N.new('ShaderNodeBsdfTransparent'); x = N.new('ShaderNodeMixShader'); L.new(g.outputs['Backfacing'], x.inputs[0]); L.new(de, x.inputs[1]); L.new(t.outputs[0], x.inputs[2]); L.new(x.outputs[0], sal.inputs[0])
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); r = N.new('ShaderNodeValToRGB'); L.new(tc.outputs['Generated'], sp.inputs[0]); mp = N.new('ShaderNodeMapRange'); mp.inputs[1].default_value = -1; L.new(sp.outputs[2], mp.inputs[0]); L.new(mp.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].position = .499; e[0].color = (.17, .16, .11, 1); e[1].position = .502; e[1].color = (.66, .76, .88, 1); k = e.new(1.); k.color = (.22, .40, .72, 1); L.new(r.outputs[0], next(q for q in N if q.type == 'BACKGROUND').inputs[0]); next(q for q in N if q.type == 'BACKGROUND').inputs[1].default_value = 1.1
    s = bpy.data.lights.new('sol', 'SUN'); s.energy = 2.6; s.angle = .02; o = bpy.data.objects.new('sol', s); o.rotation_euler = (math.radians(48), 0, math.radians(155)); sc.collection.objects.link(o); y = sum((bpy.data.objects[a].matrix_world.translation for a in ('Ojo_Maquinista', 'Ojo_Ayudante')), V())/2
    a = bpy.data.lights.new('techo', 'AREA'); a.energy = 22; a.size = 1.2; o = bpy.data.objects.new('techo', a); o.location = y+V((0, .15, .22)); sc.collection.objects.link(o); sc.render.engine = 'CYCLES'; sc.cycles.samples = muestras; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.cycles.transparent_max_bounces = 24; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .55; return sc
def foto(sc, vista, ruta, w=1280, h=720, fondo=99):
    oj = bpy.data.objects['Ojo_Maquinista'].matrix_world.translation; ay = bpy.data.objects['Ojo_Ayudante'].matrix_world.translation; lado = 1 if ay.x > oj.x else -1
    P, d, len_ = {'ojo': (oj, V((0, -1, -.21)), 16), 'abajo': (oj, V((0, -1, -.75)), 17), 'atras': (V((oj.x*.7, oj.y-.45, oj.z+.05)), V((-oj.x*.3, 1, -.35)), 14), 'ayudante': (ay+V((0, .1, .05)), V((-lado*.8, -1, -.35)), 15), 'puesto': (V((ay.x*.85, min(oj.y+.62, fondo-.10), oj.z+.22)), V((oj.x-ay.x*.85, -1.25, -.62)), 15)}[vista]
    c = bpy.data.cameras.new('c'); c.lens = len_; c.clip_start = .02; o = bpy.data.objects.new('c', c); o.location = P; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); sc.camera = o; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90; sc.render.filepath = ruta; bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    for a in sys.argv[2:]:
        n, v, px, *m = (a.split(':')+['', '', ''])[:4]; px = int(px or 1280); sc = escena(n, int(m[0]) if m and m[0] else 24)
        for k in (v or 'ojo,puesto').split(','): foto(sc, k, os.path.join(os.path.abspath(sys.argv[1]), f'{n}_{k}.jpg'), px, px*9//16, CABINAS[n].get('fondo', 99))
