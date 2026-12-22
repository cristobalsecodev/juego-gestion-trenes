# Renfe serie 252 (252-064)

Modelo hecho desde cero en Blender mediante scripts, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_252_LOD0.glb` | 117 206 | Primeros planos. Trae las animaciones |
| `Renfe_252_LOD1.glb` | 39 712 | Uso general |
| `Renfe_252_LOD2.glb` | 8 954 | Vista lejana. `Detalles` y los bogies están hechos aparte, con formas simples |
| `fuente/Renfe_252.blend` | — | Los tres niveles, en colecciones, con las texturas dentro |

Texturas: color y normales de 4096 px, y rugosidad/metal de 2048 px.

## Ejes y piezas

- En Blender, Z es la vertical, la cabina 1 mira hacia **-Y** y Z = 0 es la cabeza del carril. En el GLB, la vertical es Y y la cabina 1 mira hacia +Z.
- `Bogie_1` y `Bogie_2` pivotan en su centro. `Eje_1` a `Eje_4` son hijos de su bogie.
- Cada pantógrafo se articula: `brazo_inferior` → `brazo_superior` → `mesilla`.
- Animaciones de LOD0: `Ruedas_avance` (una vuelta, en bucle), `Pantografo_1_subir` y `Pantografo_2_subir`.

![Vista lejana, LOD2](renders/lod2.jpg)

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 20,38 m | Plano y ficha de Vía Libre |
| Anchura de caja | 3,00 m | Plano |
| Entre pivotes de bogie | 10,50 m | Plano |
| Empate de bogie | 3,00 m | Plano |
| Diámetro de rueda | 1250 mm | Ficha de Vía Libre |
| Ancho de vía | 1668 mm | — |

Fotos de referencia (Wikimedia Commons, solo enlaces):
[252-064](https://commons.wikimedia.org/wiki/File:J29_583_Bf_Valencia_Norte,_252_064.jpg),
[252-065](https://commons.wikimedia.org/wiki/File:J29_585_Bf_Valencia_Norte,_252_065.jpg),
[252-067](https://commons.wikimedia.org/wiki/File:J29_558_Bf_Valencia_Norte,_252_067.jpg),
[252-068](https://commons.wikimedia.org/wiki/File:S03_248_Bf_Linares-Baeza,_252_068.jpg),
[252-070](https://commons.wikimedia.org/wiki/File:Renfe_252-070_Altaria_Bcn.jpg),
[252-041](https://commons.wikimedia.org/wiki/File:Locomotora_serie_252.jpg).

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python finalizar.py && python verificar.py
python render.py v064 lado techo bogie
```

Para rehacer solo la vista lejana (el GLB y su colección del `.blend`), sin tocar LOD0 ni LOD1:

```bash
python lod2.py
```

La cadena completa lo deja todo en `fuente/salida/`. `capas_solidas.py` y `ensamblaje_3dbuilds.py` preparan además la versión por piezas para 3D Builds (necesitan `manifold3d`).

## Pendiente

- El lateral va liso: no incluye el logotipo de Renfe.
- El interior de cabina es sencillo. Parte del equipo de techo y de los bogies está aproximada a partir de fotos.
- No se ha probado en un motor de juego.
