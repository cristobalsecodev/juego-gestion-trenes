# SNCB serie 54 (5404)

Diésel-eléctrica belga con licencia NOHAB-GM, de la familia de «morros redondos» de las series 52, 53 y 54, que son casi iguales entre sí. Es la 5404, en el **verde** de origen con **bandas amarillas** y la rueda alada en el morro. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

![Bogie](renders/bogie.jpg)

![Frente](renders/morro.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `SNCB_54_LOD0.glb` | 86 106 | Primeros planos. Trae la animación de las ruedas |
| `SNCB_54_LOD1.glb` | 32 476 | Uso general |
| `SNCB_54_LOD2.glb` | 5 490 | Vista lejana |
| `SNCB_54_Cabina.glb` | 13 501 | [Cabina por dentro](../../cabinas/README.md) |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`. La máquina es igual girada media vuelta: la puerta del centro y los ojos de buey de un costado son los del otro vistos desde la cabina contraria. La única animación es `Ruedas_avance`, en LOD0. La caja, el morro y los bogies los comparte con la [M61 húngara](../mav_m61/README.md).

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 18,85 m | Publicada |
| Entre pivotes | 10,30 m | Publicado |
| Empate de bogie | 2,00 + 2,00 m | Publicado para la familia |
| Diámetro de rueda | 1010 mm | Publicado |
| Anchura y altura de la caja | 2,94 y 4,24 m | Publicadas |
| Morro, lunas, puertas, rejillas, nervios y ojos de buey | — | Medidos en una foto de costado de una M61, que tiene la misma caja, y en una de tres cuartos de la 5404, calculando la posición de la cámara con las cotas publicadas; error de unos 5 cm |
| Bandas, emblema y faros | — | Medidos en la foto de la 5404 |

Fuentes: [Wikipedia](https://fr.wikipedia.org/wiki/S%C3%A9rie_52_(SNCB)) y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:SNCB_Class_52). Las fotos se han usado solo para medir y no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python`, `Pillow` y `shapely` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python modelo.py                       # textura, ficha, modelos y verificación
python modelo.py render tres_cuartos
```

Los modelos salen en `fuente/salida/`, que no se guarda en el repositorio. La mayor parte del código está en el [molde común de locomotoras](../comun/README.md).

## Lo que es aproximado

- El equipo del techo y la timonería de los bogies están simplificados.
- La celosía detrás de la rejilla larga está pintada, no modelada.
- El texto pequeño de los costados y la placa de fábrica son inventados.
- El precio y el mantenimiento de la ficha son provisionales.
- Las ruedas van en el ancho ibérico, como todo el material del juego, y no en el suyo.
- No se ha probado en Unity.
