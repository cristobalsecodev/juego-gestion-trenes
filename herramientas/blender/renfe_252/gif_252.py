"""Junta los fotogramas del modo `gif` de build_252.py en un GIF animado.

Uso: python3 gif_252.py <carpeta_con_fotogramas> <salida.gif> [fps] [ancho]
Necesita Pillow. Usa una paleta común para todos los fotogramas, así no parpadean los colores.
No usa tramado (dithering): el ruido del tramado casi triplica el tamaño del GIF.
"""
import glob
import os
import sys

from PIL import Image

src, out = sys.argv[1], sys.argv[2]
fps = float(sys.argv[3]) if len(sys.argv) > 3 else 15
width = int(sys.argv[4]) if len(sys.argv) > 4 else 0
files = sorted(glob.glob(os.path.join(src, 'f_*.png')))
frames = [Image.open(f).convert('RGB') for f in files]
if width:
    frames = [im.resize((width, round(im.height * width / im.width)), Image.Resampling.LANCZOS) for im in frames]
# paleta común sacada de un mosaico de varios fotogramas
step = max(1, len(frames) // 6)
sample = frames[::step]
w, h = sample[0].size
mosaic = Image.new('RGB', (w, h * len(sample)))
for i, im in enumerate(sample):
    mosaic.paste(im, (0, i * h))
pal = mosaic.quantize(colors=255, method=Image.Quantize.MEDIANCUT)
q = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im in frames]
q[0].save(out, save_all=True, append_images=q[1:], duration=int(1000 / fps), loop=0, optimize=True)
print(out, len(q), 'fotogramas', os.path.getsize(out) // 1024, 'KB')
