# Ge 6/6 I del Ferrocarril Rético, el «cocodrilo rético» (414)

Eléctrica de vía métrica con **dos grupos motores que giran enteros**, cada uno con su capó, su quitanieves y sus bielas; la caja, en medio, se apoya en los dos. Se hicieron quince entre 1921 y 1929 para las rampas del Albula y el Engadina. Es la 414, que sigue tirando de trenes históricos: marrón, con el bastidor negro y los pasamanos amarillos. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

![Bogie](renders/bogie.jpg)

![Frente](renders/morro.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `RHB_GE66_LOD0.glb` | 113 844 | Primeros planos. Trae la animación de los dos pantógrafos y la de las ruedas, que mueve también los falsos ejes y las bielas |
| `RHB_GE66_LOD1.glb` | 37 468 | Uso general |
| `RHB_GE66_LOD2.glb` | 8 004 | Vista lejana |
| `RHB_GE66_Cabina.glb` | 9 470 | [Cabina por dentro](../../cabinas/README.md) |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`. Cada `Bogie_i` es un grupo motor completo y lleva como hijos su `Capo_i`, sus tres ejes, su falso eje (`Falso_eje_i`) y las bielas de cada costado (`Acople_izq_i`, `Acople_der_i`), como en las [Garratt](../../../docs/contrato_modelos.md#garratt). Lleva dos pantógrafos, el de delante levantado, y una cabina en cada extremo. Los dos extremos son iguales, girados media vuelta: por eso en cada costado hay un capó con lamas y otro con malla.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 13,30 m | Wikipedia |
| Anchura de la caja | 2,69 m; se publican 2,65 y 2,70 | Fotos |
| Diámetro de rueda | 1 070 mm | Fotos |
| Empate de cada grupo | 3,275 m (2,000 + 1,275) | Fotos |
| Altura | 3,31 m al techo; el hilo, a 5,30 | Fotos |
| Caja, capós, puertas, ventanas, rejillas, barandillas, plataforma y falso eje | — | Medidos en cinco fotos de las 414 y 415 calculando a la vez la posición de las cámaras: 3,5 px de error medio, unos 2 cm |
| Pala quitanieves, escalas, bajos y equipo de techo | — | De las mismas fotos |

Fuentes: [Wikipedia en inglés](https://en.wikipedia.org/wiki/Rhaetian_Railway_Ge_6/6_I) y [en alemán](https://de.wikipedia.org/wiki/RhB_Ge_6/6_I), la [ficha del Museo Suizo del Transporte](https://sammlung.verkehrshaus.ch/en/collection/item/115387) y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:RhB_Ge_6/6_I). Las fotos se han usado solo para medir y no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python`, `Pillow` y `shapely` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python modelo.py                       # textura, ficha, modelos y verificación
python modelo.py render tres_cuartos
```

Los modelos salen en `fuente/salida/`, que no se guarda en el repositorio. La mayor parte del código está en el [molde común de locomotoras](../comun/README.md).

## Lo que es aproximado

- La de verdad es de vía métrica. Aquí rueda por la vía del juego, así que las ruedas, el bastidor y las bielas van más separados, y los puntos de enganche están a la altura de los demás trenes, no a la de su tope central.
- La posición de los pivotes no se ha encontrado: se han puesto a 6,60 m, donde los capós giran sin tocar la cabina.
- Todas las fotos buenas son del mismo costado. El otro es igual girado media vuelta, como se ve en las fotos de frente.
- Los números de fábrica y el año de la placa de constructores no se leen en las fotos y van como rayas.
- La cabina toma de una foto el gris de las paredes y el volante; el resto es el de una eléctrica de su época.
- El precio y el mantenimiento de la ficha son provisionales.
- Las ruedas van en el ancho ibérico, como todo el material del juego, y no en el suyo.
- No se ha probado en Unity.
