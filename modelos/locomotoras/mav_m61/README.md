# MÁV serie M61 (M61.006)

Diésel-eléctrica húngara construida por NOHAB en Suecia entre 1963 y 1964, la «Nohab» más querida de los MÁV. Es la M61.006 que conserva MÁV Nosztalgia: **roja** con **banda crema** que baja por el morro, estrella alada y faldón gris. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

![Bogie](renders/bogie.jpg)

![Frente](renders/morro.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `MAV_M61_LOD0.glb` | 86 055 | Primeros planos. Trae la animación de las ruedas |
| `MAV_M61_LOD1.glb` | 33 201 | Uso general |
| `MAV_M61_LOD2.glb` | 5 294 | Vista lejana |
| `MAV_M61_Cabina.glb` | 13 498 | [Cabina por dentro](../../cabinas/README.md) |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`. La máquina es igual girada media vuelta: la puerta del centro y los ojos de buey de un costado son los del otro vistos desde la cabina contraria. La única animación es `Ruedas_avance`, en LOD0. La caja, el morro y los bogies los comparte con la [serie 54 belga](../sncb_54/README.md).

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 18,90 m | Publicada |
| Entre pivotes | 10,30 m | Publicado |
| Empate de bogie | 2,00 + 2,00 m | Publicado |
| Diámetro de rueda | 1040 mm | Publicado |
| Anchura de la caja | 2,94 m | Medida; los 3,09 m publicados cuentan los pasamanos |
| Altura del techo | 4,24 m | La de la serie belga; para la M61 se publican 4,30 m con el equipo |
| Morro, lunas, puertas, rejillas, nervios y ojos de buey | — | Medidos en una foto de costado, calculando la posición de la cámara con las cotas publicadas; error de unos 5 cm |
| Banda, emblema y faros | — | Medidos en fotos de la 006, la 017 y la 020 |

Fuentes: [Wikipedia](https://hu.wikipedia.org/wiki/M%C3%81V_M61_sorozat) y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:M%C3%81V_M61). Las fotos se han usado solo para medir y no se incluyen aquí.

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
