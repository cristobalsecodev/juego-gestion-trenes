# OSE serie A 411-430 (A 420)

Diésel-hidráulica griega de dos motores: son las V 200.1 alemanas (serie 221 de la DB), que los ferrocarriles griegos compraron de segunda mano en 1989. Es la A 420, con la decoración **crema y azul océano** que traía de Alemania y la rueda alada de los OSE. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

![Bogie](renders/bogie.jpg)

![Frente](renders/morro.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `OSE_A411_LOD0.glb` | 73 458 | Primeros planos. Trae la animación de las ruedas |
| `OSE_A411_LOD1.glb` | 26 666 | Uso general |
| `OSE_A411_LOD2.glb` | 4 044 | Vista lejana |
| `OSE_A411_Cabina.glb` | 16 324 | [Cabina por dentro](../../cabinas/README.md) |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`. La única animación es `Ruedas_avance`, en LOD0. El bogie es de bastidor interior: por fuera se ven las ruedas enteras y la barra baja que las protege.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 18,44 m | Publicada |
| Entre pivotes | 11,50 m | Publicado |
| Empate de bogie | 3,20 m | Publicado |
| Diámetro de rueda | 950 mm | Publicado |
| Anchura de la caja | 3,08 m | Publicada |
| Altura del techo | 4,10 m | Medida; los 4,27 m publicados cuentan el equipo |
| Ventanas, rejillas, puertas, faldón y silueta del morro | — | Medidos en una foto de costado de la 221 134, calculando la posición de la cámara con las cotas publicadas; error de unos 5 cm |
| Lunas, faros, tapa del morro y peldaños | — | Medidos igual en una foto de frente de la 221 147 |
| Decoración | — | De fotos de la A 420, la A 422 y la A 426 en Grecia |

Fuentes: [Wikipedia](https://de.wikipedia.org/wiki/DB-Baureihe_V_200.1) y fotos de Wikimedia Commons ([V 200.1](https://commons.wikimedia.org/wiki/Category:DB_Class_V_200.1), [A 411](https://commons.wikimedia.org/wiki/Category:OSE_class_A-411)). Las fotos se han usado solo para medir y no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python`, `Pillow` y `shapely` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python modelo.py                       # textura, ficha, modelos y verificación
python modelo.py render tres_cuartos
```

Los modelos salen en `fuente/salida/`, que no se guarda en el repositorio. La mayor parte del código está en el [molde común de locomotoras](../comun/README.md).

## Lo que es aproximado

- El equipo del techo y el interior de los bogies están simplificados.
- El texto pequeño del bastidor y la placa de fábrica son inventados.
- El precio y el mantenimiento de la ficha son provisionales.
- Las ruedas van en el ancho ibérico, como todo el material del juego, y no en el suyo.
- No se ha probado en Unity.
