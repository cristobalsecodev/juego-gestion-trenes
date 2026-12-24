# Talgo Pendular (serie 4)

La rama de coches que la 354 necesitaba detrás. El Talgo que se inclina en las curvas empezó a circular el 15 de julio de 1980 y siguió hasta 2021. Lleva la decoración azul y crema de origen, a juego con nuestra [354](../../locomotoras/renfe_354/README.md). Está hecho desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![El testero](renders/testero.jpg)

![El tren, con la 354](renders/tren.jpg)

Más vistas en [`renders/`](renders).

## Cinco coches para formar la rama

| Coche | Qué es | Rodales que trae | Plazas |
|---|---|---|---|
| `E` | Extremo de segunda, con testero, topes y gancho | 1 y 2 | 24 |
| `T` | Intermedio, segunda | 2 | 40 |
| `P` | Intermedio, primera | 2 | 27 |
| `C` | Cafetería | 2 | — |
| `G` | Extremo generador, con testero, topes y gancho | 1 | — |

El tren es **E + T… + C + P… + G**, con el `G` girado 180°. La ficha [`talgo_pendular.json`](../../../datos/coches/talgo_pendular.json) trae dos ramas hechas, de 7 y de 10 coches. Se puede poner la locomotora en cualquiera de los dos extremos.

No tiene motor y no se puede soltar coche a coche, así que es una **rama remolcada**: una sola ficha, como una unidad de tren, pero guardada con los coches. Lo explica el [contrato de modelos](../../../docs/contrato_modelos.md#ramas-remolcadas).

## Archivos

| Archivo | E | T | P | C | G | Para qué |
|---|---|---|---|---|---|---|
| `Talgo_Pendular_<coche>_LOD0.glb` | 27 740 | 20 168 | 18 140 | 13 016 | 19 032 | Primeros planos. Trae las animaciones |
| `Talgo_Pendular_<coche>_LOD1.glb` | 10 968 | 6 532 | 6 460 | 5 682 | 8 780 | Uso general |
| `Talgo_Pendular_<coche>_LOD2.glb` | 1 782 | 872 | 872 | 864 | 1 198 | Vista lejana |

Las cifras son triángulos. Los cinco comparten las mismas texturas: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`.

- **Puertas**: `Puertas_izq_1` y `Puertas_der_1`, una por costado. Giran hacia dentro sobre su canto. En LOD2 van dibujadas.
- **Rodales**: cada `Bogie_i` lleva un único `Eje_i`. Son los del Alvia 130.
- **Enganches**: en `E` y `G`, `Enganche_1` está en el plano de los topes. Los demás coinciden con el centro del rodal.
- **Animaciones de LOD0**: `Ruedas_avance`, `Puertas_izq_abrir` y `Puertas_der_abrir`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud de cada coche | 13,140 y 12,140 m (extremos) | Publicada para el Talgo 7, que la misma fuente da por similar a las generaciones anteriores |
| Anchura y altura | 2,942 y 3,365 m | Igual que la anterior |
| Velocidad máxima | 180 km/h | Publicada |
| Ventanas, puertas, franjas, rejillas, emblemas y rodal del extremo | — | Medidos en fotos, tomando la longitud publicada como escala |
| Lo que sobresalen los topes | 0,35 m | Supuesto |
| Suelo y radio de rueda | 0,76 m y 440 mm | Los del 130 |
| Masa y plazas de cada coche | — | Supuestas |

Fuentes: [Anuario del Ferrocarril 2008](https://vialibre-ffe.com/pdf/Material07.pdf) de Vía Libre, [Talgo](https://es.wikipedia.org/wiki/Talgo_(tren)) en Wikipedia y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Talgo_Pendular), sobre todo la del coche TB4z-10. Las fotos no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos tren
```

`modelo.py` admite coche y nivel: `python modelo.py E LOD0`. No se guarda un `.blend`, para no engordar el repositorio.

## Lo que es aproximado

- La matrícula `TB4z-10` es de una foto. Las otras cuatro siguen su forma, pero no están comprobadas.
- El lado de la cafetería que da a la cocina, las tomas del techo y los ventiladores del generador son supuestos.
- De la decoración de origen solo he encontrado buenas fotos del `E`. El `G` toma la forma de fotos posteriores y la pintura del `E`.
- La caja no se inclina en las curvas: la ficha lo marca con `pendular`, por si el juego quiere hacerlo.
- El interior es sencillo. No se ha probado en Unity.
