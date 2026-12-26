# LNER A4 60007 «Sir Nigel Gresley»

Locomotora de vapor británica, carenada, para los expresos de Londres a Edimburgo. Fueron 35, construidas en Doncaster entre 1935 y 1938; una de ellas, la *Mallard*, tiene el récord de velocidad del vapor, con 202 km/h. Esta es la que lleva el nombre de su diseñador, tal como circula hoy: el número y el emblema de British Railways, el azul de sus expresos con filetes blancos y negros, y el ténder con pasillo que permitía cambiar de maquinista sin parar. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Máquina y ténder](renders/tres_cuartos.jpg)

![Costado izquierdo](renders/lateral.jpg)

| | |
|---|---|
| ![Frente](renders/morro.jpg) | ![Desde arriba](renders/alto.jpg) |
| ![Mecanismo](renders/mecanismo.jpg) | ![Cabina](renders/cabina.jpg) |
| ![Ténder](renders/tender.jpg) | ![Trasera del ténder](renders/trasera.jpg) |
| ![Emblema](renders/emblema.jpg) | ![Ruedas y ballestas del ténder](renders/bajos_tender.jpg) |

Más vistas en [`renders/`](renders).

## Archivos

La máquina y el ténder son dos modelos, para que cada uno siga la vía en las curvas. Se unen por sus puntos de enganche: el 2 de la máquina con el 1 del ténder.

| Archivo | Triángulos | Para qué |
|---|---|---|
| `LNER_A4_Maquina_LOD0.glb` y `LNER_A4_Tender_LOD0.glb` | 81 616 y 35 804 | Primeros planos. Traen la animación de las ruedas; la de la máquina mueve también las bielas y la distribución |
| `LNER_A4_Maquina_LOD1.glb` y `LNER_A4_Tender_LOD1.glb` | 26 524 y 9 566 | Uso general |
| `LNER_A4_Maquina_LOD2.glb` y `LNER_A4_Tender_LOD2.glb` | 3 934 y 2 356 | Vista lejana. Solo lleva las bielas y las crucetas |
| `LNER_A4_Maquina_Cabina.glb` | 16 025 | [Cabina por dentro](../../cabinas/README.md) |

Cada modelo tiene sus texturas. En LOD0, color y normales de 4096 px, y rugosidad y metal de 2048 px; LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el contrato de las [locomotoras de vapor](../../../docs/contrato_modelos.md#locomotoras-de-vapor). Además lleva `Cristales`. Las manivelas de los dos lados van a un tercio de vuelta y no a un cuarto, porque tiene tres cilindros; el del medio no se ve y no está hecho.

El mecanismo está calculado con sus articulaciones: en cada cuadro de la vuelta las bielas coinciden, con una separación máxima de 14 mm, y la cruceta recorre los 660 mm de la carrera de verdad.

El ténder tiene los cuatro ejes en un bastidor rígido. Para que el juego lo guíe por la vía como un vagón, van repartidos en dos grupos, `Bogie_1` y `Bogie_2`, con sus cajas y ballestas; el bastidor es de la caja.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud con ténder | 21,65 m | Museo de la Ciencia de Londres |
| Ruedas motrices, del bogie, traseras y del ténder | 2 032, 965, 1 118 y 1 270 mm | Wikipedia |
| Cilindros | Tres, de 470 × 660 mm | Wikipedia |
| Anchura y altura | 2,74 y 3,99 m | Wikipedia |
| Masas | 104,6 t la máquina; 169,8 t con el ténder | Wikipedia |
| Posición de los ejes, envolvente, ventanas, bandas, registros, mecanismo y ténder | — | Medidos en seis fotos de la 60007 calculando a la vez la posición de las cámaras: 4,6 px de error medio, unos 2 o 3 cm |
| Letras, emblema, placas, faroles y bajos | — | De las mismas fotos y de otras de detalle |

Fuentes: Wikipedia, sobre [la clase A4](https://en.wikipedia.org/wiki/LNER_Class_A4) y [la 4498, hoy 60007](https://en.wikipedia.org/wiki/LNER_Class_A4_4498_Sir_Nigel_Gresley), la [ficha de la *Mallard* en el Museo de la Ciencia](https://collection.sciencemuseum.org.uk/objects/co205732) y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:LNER_Class_A4_4498_Sir_Nigel_Gresley). Las fotos se han usado solo para medir y no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python`, `Pillow` y `shapely` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python modelo.py                       # texturas, ficha, los dos modelos y verificación
python modelo.py render tres_cuartos
```

| Script | Qué hace |
|---|---|
| `comunes.py` | Cotas, colores y utilidades que comparten los dos modelos |
| `capota.py` | La envolvente, como una sola superficie |
| `modelo.py` | La máquina |
| `tender.py` | El ténder |
| `conjunto.py` | Ficha, verificación y vistas |

Los modelos salen en `fuente/salida/`, que no se guarda en el repositorio. La mayor parte del código está en el [molde común de locomotoras](../comun/README.md); las ruedas de radios, las bielas y la distribución, en su `vapor.py`.

## Lo que es aproximado

- Las letras del nombre y los números son de Liberation Sans, parecida a la Gill Sans de la de verdad.
- El vuelo delantero sale de repartir la longitud publicada; las fotos no dan bien la distancia de los topes al primer eje.
- Entre el testero del ténder y la cabina las fotos no coinciden: se ha seguido la que está tomada más de lado, que da unos 40 cm de hueco.
- Los textos pequeños de las placas ovaladas no se leen en las fotos y son una suposición.
- Los tubos y los bajos están simplificados.
- La cabina por dentro toma el color de una foto; los mandos son los de una locomotora de vapor de su época.
- La potencia de la ficha es una estimación. El precio y el mantenimiento son provisionales.
- Las ruedas van en el ancho ibérico, como todo el material del juego, y no en el suyo.
- No se ha probado en Unity.
