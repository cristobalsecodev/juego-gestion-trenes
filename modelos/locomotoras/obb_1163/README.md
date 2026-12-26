# Serie 1163 de los ferrocarriles austriacos (1163 016-7)

Eléctrica de maniobras y trenes ligeros con **la cabina en el centro** y un capó a cada lado, hecha por SGP y ABB en 1994 y 1995: solo hubo veinte. Es la 1163 016-7 con los colores de sus primeros años, rojo, gris claro y gris humo, y el emblema de los ferrocarriles austriacos de entonces. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

![Bogie](renders/bogie.jpg)

![Frente](renders/morro.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `OBB_1163_LOD0.glb` | 63 740 | Primeros planos. Trae la animación del pantógrafo y la de las ruedas |
| `OBB_1163_LOD1.glb` | 23 598 | Uso general |
| `OBB_1163_LOD2.glb` | 4 844 | Vista lejana |
| `OBB_1163_Cabina.glb` | 13 974 | [Cabina por dentro](../../cabinas/README.md) |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`. El extremo 1 es el del capó corto, el de los radiadores. Hay un solo pantógrafo, de un brazo, que va levantado, y una sola cabina con un puesto para cada sentido.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 16,40 m | Hoja de datos de la ÖBB |
| Entre pivotes | 8,10 m | Hoja de datos |
| Empate de bogie | 2,80 m | Hoja de datos |
| Diámetro de rueda | 1 145 mm | Hoja de datos |
| Anchura de la cabina | 2,90 m | Fotos |
| Altura | 4,00 m al techo; el hilo, a 5,30 | Fotos |
| Capós, cabina inclinada, visera, ventanas, rejillas, franjas y barandillas | — | Medidos en cinco fotos de los cuatro lados, calculando a la vez la posición de las cámaras: 2 px de error medio, menos de 2 cm |
| Bogies, topera y bajos | — | De fotos de cerca |

Fuentes: [hoja de datos de la ÖBB](https://data.oebb.at/dam/jcr:739d6d5b-abb7-4e01-914f-0e38de782434/tfz1163.pdf), [Wikipedia](https://de.wikipedia.org/wiki/ÖBB_1163) y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:ÖBB_1163). Las fotos se han usado solo para medir y no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python`, `Pillow` y `shapely` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python modelo.py                       # textura, ficha, modelos y verificación
python modelo.py render tres_cuartos
```

Los modelos salen en `fuente/salida/`, que no se guarda en el repositorio. La mayor parte del código está en el [molde común de locomotoras](../comun/README.md).

## Lo que es aproximado

- La hoja de datos da 100 km/h de máxima, que es lo que lleva la ficha; Wikipedia da 120.
- La cabina que se conduce tiene un solo puesto, mirando al capó corto; no hay fotos libres del interior.
- El tamaño de los rótulos pequeños del bastidor está simplificado.
- Las ruedas van al ancho del juego, no a los 1 435 mm austriacos.
- El precio y el mantenimiento de la ficha son provisionales.
- Las ruedas van en el ancho ibérico, como todo el material del juego, y no en el suyo.
- No se ha probado en Unity.
