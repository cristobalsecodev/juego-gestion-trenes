# FS E.636 (E.636.131)

Eléctrica italiana articulada de tres bogies, 469 unidades entre 1940 y 1962 y la más numerosa de las FS. Es la E.636.131 en la decoración clásica: **isabella** arriba y **castano** abajo, con la traviesa roja. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

![Bogie](renders/bogie.jpg)

![Frente](renders/morro.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `FS_E636_LOD0.glb` | 115 832 | Primeros planos. Trae las animaciones |
| `FS_E636_LOD1.glb` | 39 696 | Uso general |
| `FS_E636_LOD2.glb` | 7 032 | Vista lejana |
| `FS_E636_Cabina.glb` | 13 291 | [Cabina por dentro](../../cabinas/README.md) |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales` y un tercer bogie: `Bogie_2` es el central. La caja de la real son dos mitades unidas por un fuelle sobre ese bogie; aquí van fijas en una sola `Caja`, así que en curva no se dobla. Las puertas están solo en el lado derecho junto a la cabina 1 y en el izquierdo junto a la 2. Las animaciones, en LOD0, son `Ruedas_avance` y `Pantografo_1_subir` y `Pantografo_2_subir`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 18,25 m | Publicada |
| Entre pivotes | 5,20 + 5,20 m | Publicado |
| Empate de bogie | 3,15 m | Publicado |
| Diámetro de rueda | 1250 mm | Publicado |
| Anchura y altura de la caja | 3,00 y 3,83 m | La anchura, publicada; la altura, medida en fotos |
| Ventanas, ranuras, puertas, placas y sobretecho | — | Medidos en fotos de los dos costados, calculando la posición de la cámara con las cotas publicadas; error de unos 10 cm |
| Frente y cabina | — | Los de la E.424, que son los mismos |

Fuentes: [Wikipedia](https://it.wikipedia.org/wiki/Locomotiva_FS_E.636) y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:FS_E.636). Las fotos se han usado solo para medir y no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python`, `Pillow` y `shapely` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python modelo.py                       # textura, ficha, modelos y verificación
python modelo.py render tres_cuartos
```

Los modelos salen en `fuente/salida/`, que no se guarda en el repositorio. La mayor parte del código está en el [molde común de locomotoras](../comun/README.md).

## Lo que es aproximado

- La caja no se articula.
- Los bogies y el equipo del techo están simplificados.
- El texto pequeño de los costados, el depósito y la placa de fábrica son inventados.
- El esfuerzo de arranque, el precio y el mantenimiento de la ficha son provisionales.
- Las ruedas van en el ancho ibérico, como todo el material del juego, y no en el suyo.
- No se ha probado en Unity.
