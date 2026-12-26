# NS serie 1100 (la 1110)

Eléctrica neerlandesa: sesenta unidades que Alsthom construyó en Belfort de 1950 a 1956, hermanas de las BB 8100 francesas. Es la 1110 en su último estado, **gris y amarilla y con el «morro de choque»** que se les añadió a finales de los setenta para proteger al maquinista. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

![Bogie](renders/bogie.jpg)

![Frente](renders/morro.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `NS_1100_LOD0.glb` | 92 308 | Primeros planos. Trae las animaciones de las ruedas y de los pantógrafos |
| `NS_1100_LOD1.glb` | 28 840 | Uso general |
| `NS_1100_LOD2.glb` | 6 200 | Vista lejana |
| `NS_1100_Cabina.glb` | 12 810 | [Cabina por dentro](../../cabinas/README.md) |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`. Las animaciones son `Ruedas_avance` y las de los dos pantógrafos, `Pantografo_1_subir` y `Pantografo_2_subir`, en LOD0.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 14,11 m | Publicada, con los morros |
| Entre pivotes | 6,00 m | Publicado para la BB 8100; el ajuste de las fotos da 6,04 |
| Empate de bogie | 2,95 m | Publicado para la BB 8100; el ajuste de las fotos da lo mismo |
| Diámetro de rueda | 1 250 mm | Publicado |
| Anchura de la caja | 2,78 m | Medida en foto |
| Altura del techo | 3,69 m | Medida en foto |
| Morro, ventanas, puertas, franjas y techo | — | Medidos en una foto de costado de la 1134, una de frente de la 1119 y otra de tres cuartos de la 1153, calculando a la vez la posición de las tres cámaras; error de unos 2 cm |
| Bogie | — | De una foto de cerca de la 1121 |

Fuentes: [Wikipedia](https://nl.wikipedia.org/wiki/NS_1100) y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:NS_Class_1100). Las fotos se han usado solo para medir y no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python`, `Pillow` y `shapely` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python modelo.py                       # textura, ficha, modelos y verificación
python modelo.py render tres_cuartos
```

Los modelos salen en `fuente/salida/`, que no se guarda en el repositorio. La mayor parte del código está en el [molde común de locomotoras](../comun/README.md).

## Lo que es aproximado

- El equipo del techo entre los dos pantógrafos está simplificado.
- El texto pequeño de los costados y la fecha de la placa de fábrica son aproximados.
- El precio y el mantenimiento de la ficha son provisionales.
- Las ruedas van en el ancho ibérico, como todo el material del juego, y no en el suyo.
- No se ha probado en Unity.
