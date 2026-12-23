# Renfe serie 447 (unidad 019)

Unidad eléctrica de cercanías de los años noventa: 183 trenes fabricados entre 1992 y 2001, los más vistos en las cercanías españolas antes de la Civia. Lleva la decoración actual de Cercanías, roja, blanca y morada. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![El frente](renders/morro.jpg)

![Las puertas abiertas](renders/puertas.jpg)

![La unidad completa](renders/unidad.jpg)

Más vistas en [`renders/`](renders).

## Dos modelos para un tren de tres coches

| Coche | Qué es | Masa | Plazas sentadas |
|---|---|---|---|
| `M` | Motor con cabina. Lleva las resistencias en el techo, bajo un carenado largo | 58 t | 76 |
| `R` | Remolque intermedio, con los dos pantógrafos | 41 t | 82 |

La unidad es **M + R + M**: 75,99 m, 157 t y 234 plazas sentadas. El segundo `M` es el mismo modelo girado 180°. Se pueden acoplar dos unidades. Necesita catenaria de 3 kV. Todo está en [`datos/unidades/renfe_447.json`](../../../datos/unidades/renfe_447.json).

## Archivos

| Archivo | M | R | Para qué |
|---|---|---|---|
| `Renfe_447_<coche>_LOD0.glb` | 58 207 | 67 732 | Primeros planos. Trae las animaciones |
| `Renfe_447_<coche>_LOD1.glb` | 17 633 | 21 104 | Uso general |
| `Renfe_447_<coche>_LOD2.glb` | 3 959 | 4 462 | Vista lejana |

Las cifras son triángulos. `fuente/Renfe_447.blend` tiene la unidad formada, en todos los niveles.

Los dos coches comparten las mismas texturas: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`.

- **Puertas**: tres por costado. Cada hoja sale unos centímetros y corre por fuera. Detrás están el peldaño, el vestíbulo y los asientos. En LOD2 van dibujadas y no se abren.
- **Pantógrafos**: están en el remolque. En reposo va subido el 2 y plegado el 1.
- **Enganches**: `Enganche_1` y `Enganche_2` marcan dónde se une cada coche con el siguiente.
- **Animaciones de LOD0**: `Ruedas_avance` (una vuelta, en bucle), `Puertas_izq_abrir`, `Puertas_der_abrir` y, en el remolque, `Pantografo_1_subir` y `Pantografo_2_subir`.

## Medidas

No he encontrado un plano acotado. Las medidas que faltan salen de cinco fotografías: se calcula desde dónde se hizo cada una y se mide sobre ella, tomando como patrón la longitud publicada.

| Medida | Valor | Origen |
|---|---|---|
| Longitud de la unidad | 75,993 m | Publicada |
| Anchura y altura | 2,900 y 4,185 m | Publicadas |
| Longitud de cada coche entre planos de enganche | 25,409 (`M`) y 25,175 m (`R`) | Medida. Suman la longitud publicada |
| Entre pivotes de bogie | 17,40 m | Medida |
| Empate del bogie | 2,50 m | Medida |
| Techo, sin equipos | 3,74 m | Medida |
| Puertas, ventanas, franjas y carenado del techo | — | Medidas |
| Radio de rueda | 445 mm | Supuesto |
| Eje del enganche | 1,02 m | Medido |

Los datos publicados son los de [Wikipedia](https://en.wikipedia.org/wiki/Renfe_Class_447). Las fotografías son de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Renfe_Class_447) y no se incluyen aquí.

## Lo que es aproximado

- El reparto de las 157 t y de las 234 plazas entre los coches, y el esfuerzo de arranque de 170 kN.
- Los dos motores salen con el número 037M, porque son el mismo modelo. En la unidad 019 real, el segundo sería el 038M.
- Las puertas del remolque están colocadas de forma simétrica. En las fotos parecen desviadas unos 20 cm.
- Algunas unidades llevan una caja de aire acondicionado en el techo del remolque. Esta no.
- El logotipo de Renfe y el símbolo de Cercanías están dibujados a mano, parecidos a los reales.
- De los equipos de debajo se respetan el sitio y el tamaño, no cada pieza. El interior es sencillo: asientos, barras y mamparas.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos unidad morro techo
```

Todo sale en `fuente/salida/`. El constructor de mallas, los pantógrafos, las ruedas y las luces de los renders se comparten con la 440, la 269 y la 252.
