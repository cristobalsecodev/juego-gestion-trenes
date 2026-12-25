# SBB Ae 6/6 (11411 «Zug»)

La eléctrica suiza del San Gotardo: 120 unidades entre 1952 y 1966. Es la 11411 «Zug», una de las 25 primeras, las de cantón, con el **bigote y el filete cromados**, el escudo suizo en el frente y el del cantón en los costados. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

![Bogie](renders/bogie.jpg)

![Frente](renders/morro.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `SBB_Ae66_LOD0.glb` | 98 877 | Primeros planos. Trae las animaciones |
| `SBB_Ae66_LOD1.glb` | 35 379 | Uso general |
| `SBB_Ae66_LOD2.glb` | 6 820 | Vista lejana |
| `SBB_Ae66_Cabina.glb` | 15 437 | [Cabina por dentro](../../cabinas/README.md) |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`. Bogies de tres ejes con ruedas de radios. La puerta de cada cabina está solo en un costado, como en la de verdad: en el derecho junto a la cabina 1 y en el izquierdo junto a la 2. El quitanieves gris va con la caja. Las animaciones, en LOD0, son `Ruedas_avance` y `Pantografo_1_subir` y `Pantografo_2_subir`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 18,40 m | Publicada |
| Anchura | 2,97 m | Publicada |
| Altura del techo | 3,76 m | Plano |
| Entre pivotes | 8,70 m | Publicado y en el plano |
| Entre ejes de un bogie | 2,15 + 2,15 m | Plano |
| Diámetro de rueda | 1260 mm | Publicado |
| Ventanas, rejillas, puertas, filete, letras y frente | — | Medidos sobre el plano de los SBB de las 11403-11425 |

Fuentes: el [plano de los SBB](https://commons.wikimedia.org/wiki/File:SBB_Historic_-_Ae-6-6-11403-11425_SBB_-_Typenskizze.jpeg), [Wikipedia](https://de.wikipedia.org/wiki/SBB_Ae_6/6) y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:SBB_Ae_6/6). Las fotos se han usado solo para medir y no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python`, `Pillow` y `shapely` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python modelo.py                       # textura, ficha, modelos y verificación
python modelo.py render tres_cuartos
```

Los modelos salen en `fuente/salida/`, que no se guarda en el repositorio. La mayor parte del código está en el [molde común de locomotoras](../comun/README.md).

## Lo que es aproximado

- El escudo de Zug está simplificado y las letras cromadas son planas.
- Los pantógrafos y el resto del equipo del techo siguen el plano, pero están simplificados.
- El precio y el mantenimiento de la ficha son provisionales.
- Las ruedas van en el ancho ibérico, como todo el material del juego, y no en el suyo.
- No se ha probado en Unity.
