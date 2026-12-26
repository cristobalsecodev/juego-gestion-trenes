# VL80S (ВЛ80С) de los ferrocarriles rusos (la 206)

Eléctrica de mercancías para corriente alterna de 25 kV, hecha en Novocherkask entre 1979 y 1995: más de 2 700 locomotoras de **dos secciones iguales**, la más numerosa de la familia VL80. Es la 206, verde con las franjas rojas y la estrella en el frente. **El modelo es una sección**; la locomotora la forman dos, la segunda girada, como dice `secciones` en la ficha. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

![Bogie](renders/bogie.jpg)

![Frente](renders/morro.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `RZD_VL80_LOD0.glb` | 75 380 | Primeros planos. Trae la animación del pantógrafo y la de las ruedas |
| `RZD_VL80_LOD1.glb` | 22 170 | Uso general |
| `RZD_VL80_LOD2.glb` | 4 442 | Vista lejana |
| `RZD_VL80_Cabina.glb` | 14 085 | [Cabina por dentro](../../cabinas/README.md) |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`. Cada sección tiene su cabina y un pantógrafo de rombo, el 1, que va levantado. El extremo 1 es el de la cabina, con enganche automático SA-3 y sin topes; por el extremo 2 se une a la otra sección, con un fuelle de paso entre las dos.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre enganches | 32,84 m (16,42 por sección) | Publicada |
| Entre pivotes | 7,50 m | Publicada; las fotos dan 7,55 |
| Empate de bogie | 3,00 m | Publicado; las fotos dan 2,95 |
| Diámetro de rueda | 1 250 mm | Publicado |
| Anchura de la caja | 3,10 m | Fotos; la publicada, con lo que sobresale, es de 3,16 |
| Altura | 4,34 m al techo; el hilo, a 5,30 | Fotos |
| Frente, ventanas, persianas, nervios, puertas y techo | — | Medidos en tres fotos de la misma locomotora, calculando a la vez la posición de las cámaras: 2,4 px de error medio, unos 2 cm |
| Bogies, enganche y bajos | — | De fotos de cerca |

Fuentes: [Wikipedia](https://ru.wikipedia.org/wiki/ВЛ80С) y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:VL80S). Las fotos se han usado solo para medir y no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python`, `Pillow` y `shapely` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python modelo.py                       # textura, ficha, modelos y verificación
python modelo.py render tres_cuartos
```

Los modelos salen en `fuente/salida/`, que no se guarda en el repositorio. La mayor parte del código está en el [molde común de locomotoras](../comun/README.md).

## Lo que es aproximado

- El techo está simplificado: los aparatos de alta tensión solo se ven desde un lado en las fotos.
- La cabina es la de las diésel rusas de la época, no una copia de la suya: no hay fotos libres del interior.
- El esfuerzo de arranque de la ficha es el que se usa para calcular trenes en Rusia; no lo he podido comprobar en una fuente publicada.
- Las ruedas van al ancho del juego, no a los 1 520 mm rusos.
- El precio y el mantenimiento de la ficha son provisionales.
- Las ruedas van en el ancho ibérico, como todo el material del juego, y no en el suyo.
- No se ha probado en Unity.
