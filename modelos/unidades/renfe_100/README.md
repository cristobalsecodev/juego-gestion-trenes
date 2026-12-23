# AVE serie 100 (unidad 10)

El primer tren español de alta velocidad: 24 unidades construidas entre 1991 y 1995, a partir del TGV Atlantique, que estrenaron la línea Madrid-Sevilla en abril de 1992. Lleva la decoración actual, blanca con franjas gris y morada. Está hecho desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![El morro](renders/morro.jpg)

![Una articulación, con su bogie compartido](renders/articulacion.jpg)

![El tren completo](renders/unidad.jpg)

Más vistas en [`renders/`](renders).

## Seis modelos para un tren de diez coches

| Coche | Qué es | Bogies que trae | Masa | Plazas |
|---|---|---|---|---|
| `M` | Cabeza motriz, con dos pantógrafos | 1 y 2 | 68 t | — |
| `R1` | Remolque extremo, preferente y club | 1 y 2 | 40 t | 41 |
| `RP` | Intermedio, preferente | 2 | 31 t | 39 |
| `RT` | Intermedio, turista | 2 | 31 t | 56 |
| `RC` | Cafetería | ninguno | 21 t | — |
| `R8` | Remolque extremo, turista | 1 y 2 | 40 t | 45 |

El tren es **M + R1 + RP + RT + RC + 3 RT + R8 + M**: 200,15 m, 392 t y 347 plazas. De la cafetería hacia atrás, los coches van girados 180°. Se pueden acoplar dos trenes. Todo está en [`datos/unidades/renfe_100.json`](../../../datos/unidades/renfe_100.json).

Es un tren articulado: entre dos remolques hay un solo bogie. La cafetería no trae ninguno porque se apoya en los de sus dos vecinos. Lo explica el [contrato de modelos](../../../docs/contrato_modelos.md#trenes-articulados).

## Archivos

| Archivo | M | R1 | RP | RT | RC | R8 | Para qué |
|---|---|---|---|---|---|---|---|
| `Renfe_100_<coche>_LOD0.glb` | 55 995 | 38 705 | 23 428 | 25 332 | 7 008 | 37 725 | Primeros planos. Trae las animaciones |
| `Renfe_100_<coche>_LOD1.glb` | 17 615 | 14 191 | 8 400 | 8 448 | 4 036 | 13 131 | Uso general |
| `Renfe_100_<coche>_LOD2.glb` | 4 305 | 3 187 | 1 708 | 1 708 | 412 | 3 139 | Vista lejana |

Las cifras son triángulos. `fuente/Renfe_100.blend` tiene el tren formado, en todos los niveles.

Los seis coches comparten las mismas texturas: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`.

- **Puertas**: una por costado en cada remolque y dos en el `R8`. La hoja sale unos centímetros y corre por fuera. En LOD2 van dibujadas y no se abren.
- **Pantógrafos**: están en el foso del techo de la motriz. En reposo va subido el 2 y plegado el 1.
- **Enganches**: `Enganche_1` y `Enganche_2` marcan dónde se une cada coche con el siguiente. En las articulaciones coinciden con el centro del bogie.
- **Animaciones de LOD0**: `Ruedas_avance` (una vuelta, en bucle), `Puertas_izq_abrir` y `Puertas_der_abrir` en los remolques, y `Pantografo_1_subir` y `Pantografo_2_subir` en la motriz. La cafetería no tiene ruedas propias, así que no lleva la primera.

## Medidas

No he encontrado un plano acotado del morro. Sale de siete fotografías: se calcula desde dónde se hizo cada una, se miden sobre ellas puntos y siluetas y se ajusta una superficie que pasa a entre 1 y 4 cm de todos. Los datos están en `fuente/morro.py`.

| Medida | Valor | Origen |
|---|---|---|
| Longitud del tren | 200,150 m | Publicada |
| Longitud de cada coche | 22,130 (`M`), 21,845 (`R1`, `R8`) y 18,700 m (los demás) | Publicada |
| Anchura | 2,814 (`M`) y 2,904 m (remolques) | Publicada |
| Empate del bogie | 3,00 m | Publicado |
| Radio de rueda | 460 mm | Publicado, el del TGV Atlantique |
| Entre pivotes de la motriz | 14,00 m | Medida |
| Techo | 4,17 (`M`) y 3,50 m (remolques) | Medido |
| Puertas, ventanas, franjas, rejillas y logotipos | — | Medidos |
| Eje del enganche | 1,00 m | Supuesto |

Los datos publicados son de Wikipedia ([en inglés](https://en.wikipedia.org/wiki/Renfe_Class_100) y [en español](https://es.wikipedia.org/wiki/Serie_100_de_Renfe)) y de la página del [TGV Atlantique](https://en.wikipedia.org/wiki/SNCF_TGV_Atlantique). Las plazas de cada coche salen del [plano de asientos de Seat61](https://www.seat61.com/reference/trainseatplans/AVE%20S100%20international.pdf). Las fotografías son de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Renfe_Class_100) y no se incluyen aquí.

## Lo que es aproximado

- El reparto de las 392 t entre los coches.
- Los cuatro coches de turista son el mismo modelo, de 56 plazas. En el tren real, uno tiene 54.
- Los dos costados de cada coche son iguales. En la cafetería y en el club real hay diferencias entre uno y otro.
- Las dos motrices llevan el mismo número, porque son el mismo modelo.
- Los pantógrafos son los de la 269. Los reales son de otro tipo, de un brazo más ligero.
- Los logotipos de Renfe y del AVE están dibujados a mano, parecidos a los reales.
- De los bogies y equipos de debajo se respetan el sitio y el tamaño, no cada pieza. El interior es sencillo.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos unidad morro techo
```

Todo sale en `fuente/salida/`. El constructor de mallas, los pantógrafos, las ruedas, el logotipo de Renfe y las luces de los renders se comparten con la 440, la 269 y la 252.
