# FS E.424 N «navetta» (E.424.243)

Eléctrica italiana de línea, 158 unidades desde 1943. En los años ochenta se reformaron para trenes lanzadera con coche piloto, y a esas se las llama E.424 N o «navetta». Es la E.424.243 en la decoración de la reforma: gris claro, **flechas rojas** y filete naranja. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

![Bogie](renders/bogie.jpg)

![Frente](renders/morro.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `FS_E424_LOD0.glb` | 99 150 | Primeros planos. Trae las animaciones |
| `FS_E424_LOD1.glb` | 32 056 | Uso general |
| `FS_E424_LOD2.glb` | 5 784 | Vista lejana |
| `FS_E424_Cabina.glb` | 13 306 | [Cabina por dentro](../../cabinas/README.md) |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`. Los dos costados son distintos: a la izquierda van las tomas de aire con sus tapas, y a la derecha las trampillas y las rejillas bajas. Las puertas están solo en el lado derecho junto a la cabina 1 y en el izquierdo junto a la 2. Las animaciones, en LOD0, son `Ruedas_avance` y `Pantografo_1_subir` y `Pantografo_2_subir`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 15,50 m | Publicada |
| Entre pivotes | 7,35 m | Publicado |
| Empate de bogie | 3,15 m | Publicado |
| Diámetro de rueda | 1250 mm | Publicado |
| Anchura y altura de la caja | 3,00 y 3,83 m | Medidas en fotos |
| Ventanas, puertas, rejillas, flechas, frente y techo | — | Medidos en fotos de los dos costados, calculando la posición de la cámara con las cotas publicadas; error de unos 5 cm |

Fuentes: [Wikipedia](https://it.wikipedia.org/wiki/Locomotiva_FS_E.424) y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:FS_E.424). Las fotos se han usado solo para medir y no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python`, `Pillow` y `shapely` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python modelo.py                       # textura, ficha, modelos y verificación
python modelo.py render tres_cuartos
```

Los modelos salen en `fuente/salida/`, que no se guarda en el repositorio. La mayor parte del código está en el [molde común de locomotoras](../comun/README.md).

## Lo que es aproximado

- El costado izquierdo es el de la E.424.243; el derecho sale de una foto de la 291, de la misma reforma.
- Los bogies y el equipo del techo están simplificados.
- El texto pequeño de los costados y la placa de fábrica son inventados.
- El esfuerzo de arranque, el precio y el mantenimiento de la ficha son provisionales.
- Las ruedas van en el ancho ibérico, como todo el material del juego, y no en el suyo.
- No se ha probado en Unity.
