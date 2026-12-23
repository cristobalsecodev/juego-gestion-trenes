# Alvia serie 130 «Patito» (motriz 17)

El Talgo 250: 45 unidades que circulan desde octubre de 2007 y cambian de ancho sin detenerse. El morro les dio el apodo. Lleva la decoración original, blanca con dos franjas moradas. Está hecho desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![El morro](renders/morro.jpg)

![Una articulación, con su rodal](renders/articulacion.jpg)

![El tren completo](renders/unidad.jpg)

Más vistas en [`renders/`](renders).

## Siete modelos para un tren de trece coches

| Coche | Qué es | Rodales que trae | Masa | Plazas |
|---|---|---|---|---|
| `M` | Cabeza motriz, con dos pantógrafos | bogies 1 y 2 | 72 t | — |
| `PE` | Remolque extremo, preferente | 1 y 2 | 18 t | 14 |
| `PP` | Intermedio, preferente, con plazas para sillas de ruedas | 2 | 16 t | 23 |
| `P` | Intermedio, preferente | 2 | 15 t | 26 |
| `C` | Cafetería | ninguno | 12 t | — |
| `T` | Intermedio, turista | 2 | 15 t | 36 |
| `TE` | Remolque extremo, turista | 1 y 2 | 17 t | 20 |

El tren es **M + PE + PP + P + C + 6 T + TE + M**: 184 m, 312 t y 299 plazas. De la cafetería hacia atrás, los coches van girados 180°. Se pueden acoplar dos trenes. Todo está en [`datos/unidades/renfe_130.json`](../../../datos/unidades/renfe_130.json).

Los remolques no llevan bogies, sino **rodales de un solo eje** colocados entre coche y coche. En el modelo, cada rodal es un `Bogie_i` con un único `Eje_i`. La cafetería no trae ninguno porque se apoya en los de sus dos vecinos. Lo explica el [contrato de modelos](../../../docs/contrato_modelos.md#trenes-articulados).

## Archivos

| Archivo | M | PE | PP | P | C | T | TE | Para qué |
|---|---|---|---|---|---|---|---|---|
| `Renfe_130_<coche>_LOD0.glb` | 59 431 | 17 266 | 14 336 | 14 224 | 6 368 | 15 712 | 18 346 | Primeros planos. Trae las animaciones |
| `Renfe_130_<coche>_LOD1.glb` | 20 595 | 7 254 | 5 992 | 5 848 | 3 380 | 6 072 | 7 530 | Uso general |
| `Renfe_130_<coche>_LOD2.glb` | 4 285 | 1 544 | 868 | 852 | 234 | 868 | 1 560 | Vista lejana |

Las cifras son triángulos. `fuente/Renfe_130.blend` tiene el tren formado, en todos los niveles.

Los siete coches comparten las mismas texturas: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`.

- **Puertas**: una por costado en los remolques intermedios. La hoja sale unos centímetros y corre por fuera hacia el centro del coche. Los dos remolques extremos no tienen. En LOD2 van dibujadas y no se abren.
- **Pantógrafos**: están en el foso del techo de la motriz. En reposo va subido el 2 y plegado el 1.
- **Enganches**: `Enganche_1` y `Enganche_2` marcan dónde se une cada coche con el siguiente. Entre remolques coinciden con el centro del rodal.
- **Animaciones de LOD0**: `Ruedas_avance` (una vuelta, en bucle), `Puertas_izq_abrir` y `Puertas_der_abrir` en los coches con puertas, y `Pantografo_1_subir` y `Pantografo_2_subir` en la motriz. La cafetería no tiene ruedas propias, así que no lleva la primera.

## Medidas

No he encontrado un plano acotado del morro. Sale de seis fotografías: se calcula desde dónde se hizo cada una y se miden sobre ellas las aristas. Después se dibujan los paños que hay entre arista y arista. Un mismo punto medido en fotos distintas cae a entre 2 y 5 cm. Los datos están en `fuente/morro.py`.

| Medida | Valor | Origen |
|---|---|---|
| Longitud de cada coche | 20,749 (`M`), 12,140 (`PE`, `TE`) y 13,140 m (los demás) | Publicada |
| Anchura | 2,960 (`M`) y 2,942 m (remolques) | Publicada |
| Altura | 4,030 (`M`) y 3,365 m (remolques) | Publicada |
| Suelo de los remolques | 0,760 m | Publicado |
| Radio de rueda | 505 (`M`) y 440 mm (remolques) | Publicado |
| Empate del bogie motor | 2,80 m | Medido |
| Entre pivotes de la motriz | 11,00 m | Medida |
| Puertas, ventanas, franjas, rejillas y logotipos | — | Medidos |
| Eje del enganche | 1,00 m | Supuesto |

La suma de los coches da 184,038 m. Las fuentes dan entre 184,16 y 184,18 m para el tren.

Los datos publicados son de Wikipedia ([serie 130 en inglés](https://en.wikipedia.org/wiki/Renfe_Class_130), [en español](https://es.wikipedia.org/wiki/Serie_130_de_Renfe) y [Talgo 250](https://es.wikipedia.org/wiki/Talgo_250)) y del Anuario del Ferrocarril 2008 de Vía Libre. Las fotografías son de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Renfe_Class_130) y no se incluyen aquí.

## Lo que es aproximado

- El reparto de las 168 t entre los once remolques.
- Los seis coches de turista son el mismo modelo, y las dos motrices llevan el mismo número.
- `PP` y `P` tienen dibujada una butaca más de las que cuenta la ficha.
- Los pantógrafos son los de la 269. Los reales son de otro tipo, de un brazo más ligero.
- El logotipo de Renfe está dibujado a mano, parecido al real.
- De los bogies, los rodales y los equipos de debajo se respetan el sitio y el tamaño, no cada pieza. El cambio de ancho no se anima: las ruedas están en ancho ibérico.
- El interior es sencillo.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos unidad morro techo
```

Todo sale en `fuente/salida/`. El constructor de mallas, los pantógrafos, las ruedas, el logotipo de Renfe y las luces de los renders se comparten con la 440, la 269 y la 252.
