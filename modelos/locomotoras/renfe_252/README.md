# Renfe serie 252 (252-064)

Modelo hecho desde cero en Blender mediante scripts, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Testero](renders/testero.jpg)

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_252_LOD0.glb` | 116 322 | Primeros planos. Trae las animaciones |
| `Renfe_252_LOD1.glb` | 37 641 | Uso general |
| `Renfe_252_LOD2.glb` | 8 906 | Vista lejana. `Detalles` y los bogies están hechos aparte, con formas simples |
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

## Decoración

- El logotipo de Renfe va grande en los dos costados (4,2 m de largo) y pequeño entre los faros. Está **dibujado letra a letra** en `texturas.py` y es parecido al original, no el oficial. Su tamaño y su sitio se midieron sobre la foto de la 252-064, corrigiendo la perspectiva.
- Los rótulos técnicos de la franja baja (velocidad, longitud, distancia entre pivotes, empate) llevan los datos del modelo. Los textos más pequeños no se leen en las fotos y son aproximados.
- La suciedad sigue las fotos: polvo de freno en el techo, regueros en la joroba de cabina, mosquitos en el testero y marcas de lavado en los costados.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python finalizar.py && python verificar.py
python render.py v064 lado techo bogie morro
```

Para rehacer solo la vista lejana (el GLB y su colección del `.blend`), sin tocar LOD0 ni LOD1:

```bash
python lod2.py
```

`verificar.py` falla si no cuadran las medidas, los pivotes, los ejes, los triángulos o las animaciones, o si los rótulos del costado se deforman al simplificar.

La cadena completa lo deja todo en `fuente/salida/`. `capas_solidas.py` y `ensamblaje_3dbuilds.py` preparan además la versión por piezas para 3D Builds (necesitan `manifold3d`).

## Pendiente

- El interior de cabina que se ve desde fuera es sencillo. La vista del maquinista usa [su propia cabina](../../cabinas/README.md). Parte del equipo de techo y de los bogies está aproximada a partir de fotos.
- No se ha probado en un motor de juego.
