# Avlo serie 106 (Talgo Avril, rama 02)

El Avril de Talgo con la decoración de Avlo, el servicio de alta velocidad de bajo coste de Renfe: morado, con arcos naranjas, blancos y turquesas que recorren todo el tren. Circula desde mayo de 2024 y llega a 330 km/h. Está hecho desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![El morro](renders/morro.jpg)

![Dos remolques intermedios](renders/intermedio.jpg)

![El tren completo](renders/unidad.jpg)

Más vistas en [`renders/`](renders).

## Siete modelos para un tren de catorce coches

| Coche | Qué es | Rodales que trae | Masa | Plazas |
|---|---|---|---|---|
| `M` | Cabeza motriz, con dos pantógrafos | bogies 1 y 2 | 68 t | — |
| `E` | Remolque extremo, turista | 1 y 2 | 17,15 t | 55 |
| `TA`, `TB`, `TC` | Intermedio, turista | 2 | 15 t | 49 |
| `A` | Intermedio, turista, con plazas para sillas de ruedas y aseo accesible | 2 | 15 t | 30 |
| `C` | Intermedio, turista, con los equipos bajo el piso y las ventanas más altas | ninguno | 15 t | 49 |

El tren es **M + E + TA + TB + TC + A + C + TA + TB + TC + TA + TB + E + M**: 201,8 m, 320,3 t y 581 plazas. Después del `C`, los coches van girados 180°. Se pueden acoplar dos trenes. Todo está en [`datos/unidades/renfe_106.json`](../../../datos/unidades/renfe_106.json).

`TA`, `TB` y `TC` son el mismo coche. Solo cambia el dibujo de los arcos, que también es distinto en cada costado.

Los remolques no llevan bogies, sino **rodales de un solo eje** colocados entre coche y coche. En el modelo, cada rodal es un `Bogie_i` con un único `Eje_i`. El `C` no trae ninguno porque se apoya en los de sus dos vecinos. Lo explica el [contrato de modelos](../../../docs/contrato_modelos.md#trenes-articulados).

## Archivos

| Archivo | M | E | TA | TB | TC | A | C | Para qué |
|---|---|---|---|---|---|---|---|---|
| `Renfe_106_<coche>_LOD0.glb` | 74 086 | 29 183 | 23 256 | 23 288 | 23 278 | 20 530 | 17 170 | Primeros planos. Trae las animaciones |
| `Renfe_106_<coche>_LOD1.glb` | 25 504 | 11 099 | 9 042 | 9 090 | 9 076 | 8 514 | 6 656 | Uso general |
| `Renfe_106_<coche>_LOD2.glb` | 4 599 | 1 809 | 1 240 | 1 308 | 1 372 | 1 210 | 800 | Vista lejana |

Las cifras son triángulos. `fuente/Renfe_106.blend` tiene el tren formado, en todos los niveles.

Los siete coches comparten las mismas texturas: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte. En los remolques, los arcos no están en la textura: son caras de la propia chapa, y por eso tienen el borde limpio desde cualquier distancia.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`.

- **Puertas**: una por costado en los remolques intermedios. La hoja sale unos centímetros y corre por fuera hacia el centro del coche. Los extremos no tienen. En `A` y `C` son `Puertas_izq_1` y `Puertas_der_1`; en los demás, `_2`. En LOD2 van dibujadas y no se abren.
- **Pantógrafos**: están en el foso del techo de la motriz. En reposo va subido el 2 y plegado el 1.
- **Enganches**: `Enganche_1` y `Enganche_2` marcan dónde se une cada coche con el siguiente. Entre remolques coinciden con el centro del rodal.
- **Animaciones de LOD0**: `Ruedas_avance` (una vuelta, en bucle), `Puertas_izq_abrir` y `Puertas_der_abrir` en los coches con puertas, y `Pantografo_1_subir` y `Pantografo_2_subir` en la motriz. El `C` no tiene ruedas propias, así que no lleva la primera.

## Medidas

No he encontrado un plano acotado del morro. Sale de seis fotografías: se calcula desde dónde se hizo cada una y se ajusta una superficie a las siluetas, los tornillos y las juntas que se ven. Los tornillos medidos caen a unos 7 mm de ella, con un máximo de 4 cm. Los datos están en `fuente/morro.py` y los arcos en `fuente/librea.py`.

| Medida | Valor | Origen |
|---|---|---|
| Longitud del tren | 201,8 m | Rotulada en el propio tren |
| Longitud de cada coche | 19,38 (`M`) y 13,14 m (intermedios) | Publicada |
| Longitud del extremo | 15,82 m | Calculada: lo que falta hasta el total |
| Anchura | 2,960 (`M`) y 3,174 m (remolques) | Publicada |
| Altura | 3,780 (`M`) y 3,435 m (remolques) | Publicada |
| Suelo de los remolques | 0,760 m | Publicado |
| Radio de rueda | 520 (`M`) y 460 mm (remolques) | Publicado |
| Empate del bogie motor y distancia entre pivotes | 2,80 y 10,50 m | Publicados |
| Puertas, ventanas, arcos, rejillas y logotipos | — | Medidos |
| Eje del enganche | 1,00 m | Supuesto |

Los datos publicados son del [informe 613 de Vía Libre](https://vialibre-ffe.com/pdf/Informe613_NuevoTrenAV.pdf), de Listadotren (fichas [556](https://www.listadotren.es/carac/fichadatos.php?id=556), [558](https://www.listadotren.es/carac/fichadatos.php?id=558) y [559](https://www.listadotren.es/carac/fichadatos.php?id=559)), de Wikipedia ([serie 106](https://es.wikipedia.org/wiki/Serie_106_de_Renfe) y [Talgo Avril](https://en.wikipedia.org/wiki/Talgo_AVRIL)) y del [plano de asientos de Seat61](https://www.seat61.com/reference/trainseatplans/Renfe-AVE-S106-seat-plan.pdf). Las fotografías son de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Renfe_Class_106) y no se incluyen aquí.

## Lo que es aproximado

- El reparto de la masa y de las plazas entre los coches.
- El dibujo de los arcos se repite: `TA` y `TB` salen tres veces y `TC` dos. En el tren real cambia en cada coche.
- Todos los remolques llevan el mismo número, y las dos motrices también.
- El color está ajustado a ojo sobre las fotografías.
- Los pantógrafos son los de la 269. Los reales son de otro tipo, de un brazo más ligero.
- Los logotipos están dibujados a mano, parecidos a los reales.
- De los bogies, los rodales y los equipos de debajo se respetan el sitio y el tamaño, no cada pieza.
- El interior es sencillo.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos unidad morro techo
```

Todo sale en `fuente/salida/`. El constructor de mallas, los pantógrafos, las ruedas, el logotipo de Renfe y las luces de los renders se comparten con la 440, la 269 y la 252.
