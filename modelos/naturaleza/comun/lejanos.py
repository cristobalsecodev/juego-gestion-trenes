"""Fotografia cada arbol (LOD0) sin luces, de frente, y junta las fotos en un atlas: es la textura del ultimo nivel de detalle.
Uso: python lejanos.py   -> ../texturas/Lejanos_Color.png y Lejanos.json. Despues hay que volver a generar los arboles, para que salga su LOD3"""
import glob, json, os, subprocess, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(AQUI, '..', 'texturas'); TMP = os.path.join(TEX, '_lejos'); L = 512
def una(n):
    import bpy, numpy as np; from mathutils import Vector as V
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{AQUI}/../arboles/{n}_LOD0.glb'); sc = bpy.context.scene; bpy.context.view_layer.update(); ob = [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith('Ico')]; p = np.vstack([[o.matrix_world @ v.co for v in o.data.vertices] for o in ob]); al = float(p[:, 2].max())*1.01; an = float(np.abs(p[:, 0]).max())*2.02
    for m in {s.material for o in ob for s in o.material_slots}:
        N, K = m.node_tree.nodes, m.node_tree.links; b = next(x for x in N if x.type == 'BSDF_PRINCIPLED'); sal = next(x for x in N if x.type == 'OUTPUT_MATERIAL'); e = N.new('ShaderNodeEmission'); K.new(b.inputs['Base Color'].links[0].from_socket, e.inputs[0]); s = e
        if b.inputs['Alpha'].links: t = N.new('ShaderNodeBsdfTransparent'); s = N.new('ShaderNodeMixShader'); K.new(b.inputs['Alpha'].links[0].from_socket, s.inputs[0]); K.new(t.outputs[0], s.inputs[1]); K.new(e.outputs[0], s.inputs[2])
        K.new(s.outputs[0], sal.inputs[0])
    lado = max(al, an); c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); c.type = 'ORTHO'; c.ortho_scale = lado; o.location = (0, 80, al/2); o.rotation_euler = (V((0, -1, 0))).to_track_quat('-Z', 'Y').to_euler(); c.clip_end = 300; sc.camera = o; r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 12; sc.cycles.use_denoising = False; sc.cycles.transparent_max_bounces = 64; r.film_transparent = True; sc.view_settings.view_transform = 'Standard'; r.threads_mode = 'FIXED'; r.threads = 1; r.resolution_x = max(64, int(L*an/lado)); r.resolution_y = max(64, int(L*al/lado)); r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.filepath = f'{TMP}/{n}.png'; bpy.ops.render.render(write_still=True); json.dump([an, al], open(f'{TMP}/{n}.json', 'w'))
def main():
    a = sys.argv[1:]
    if a: return [una(n) for n in a]
    import cv2, numpy as np; from PIL import Image; os.makedirs(TMP, exist_ok=True); D = f'{AQUI}/../../../datos/naturaleza'; ns = sorted(n for n in (os.path.basename(f)[:-9] for f in glob.glob(f'{AQUI}/../arboles/*_LOD0.glb')) if json.load(open(f'{D}/{n.lower()}.json')).get('niveles') == 4); ps = [subprocess.Popen([sys.executable, __file__, *ns[i::4]], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for i in range(4)]; assert not any([p.wait() for p in ps]); A = np.zeros((4096, 4096, 4), np.uint8); M = {}; assert len(ns) <= 64
    for i, n in enumerate(ns):
        q = np.asarray(Image.open(f'{TMP}/{n}.png')).astype(np.float32); h, w = q.shape[:2]; x, y = i % 8*L+(L-w)//2, i//8*L+(L-h)//2; an, al = json.load(open(f'{TMP}/{n}.json')); M[n] = [x, y, w, h, round(an, 3), round(al, 3)]; C = np.zeros((L, L, 3), np.float32); al_ = np.zeros((L, L), np.float32); s = (slice((L-h)//2, (L-h)//2+h), slice((L-w)//2, (L-w)//2+w)); C[s] = q[..., :3]; al_[s] = q[..., 3]; ok = al_ > 90; acc, wac = C*ok[..., None], ok.astype(np.float32)
        for k in (1.5, 5, 20, 80): b, bw = cv2.GaussianBlur(acc, (0, 0), k), cv2.GaussianBlur(wac, (0, 0), k); f = (bw > 1e-3) & ~ok; C[f] = (b/np.maximum(bw, 1e-6)[..., None])[f]; ok |= f
        al_[[0, -1]] = 0; al_[:, [0, -1]] = 0; A[i//8*L:i//8*L+L, i % 8*L:i % 8*L+L] = np.dstack([C, np.clip(al_*1.15, 0, 255)]).clip(0, 255)
    Image.fromarray(A).quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(f'{TEX}/Lejanos_Color.png', optimize=True); json.dump(M, open(f'{TEX}/Lejanos.json', 'w'), indent=0)
    for f in glob.glob(TMP+'/*'): os.remove(f)
    os.rmdir(TMP); print(len(ns), 'arboles', os.path.getsize(f'{TEX}/Lejanos_Color.png')//1000, 'kB')
if __name__ == '__main__': main()
