# AVE serie 102 «Pato» (unidad 002)

El Talgo 350: 16 trenes que Talgo y Bombardier hicieron para la línea de Barcelona. El morro les dio el apodo. Lleva la decoración morada y gris de Renfe. Está hecho desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![El morro](renders/morro.jpg)

![El faro](renders/faro.jpg)

![La cabeza motriz](renders/motriz.jpg)

![El tren completo](renders/tren.jpg)

Más vistas en [`renders/`](renders).

## Ocho modelos para un tren de catorce

| Coche | Qué es | Rodales que trae | Masa | Plazas |
|---|---|---|---|---|
| `M` | Cabeza motriz, con un pantógrafo | bogies 1 y 2 | 68 t | — |
| `PE` | Remolque extremo, Club, con sala de reuniones | 1 y 2 | 17 t | 24 |
| `B` | Intermedio, Club | 2 | 15 t | 21 |
| `P` | Intermedio, Preferente | 2 | 15 t | 26 |
| `C` | Cafetería | ninguno | 14 t | — |
| `H` | Intermedio, Turista, con plazas para sillas de ruedas | 2 | 15 t | 21 |
| `T` | Intermedio, Turista | 2 | 15 t | 36 |
| `TE` | Remolque extremo, Turista | 1 y 2 | 16 t | 30 |

El tren es **M + PE + B + 3 P + C + H + 4 T + TE + M**, de 200 m. De la cafetería hacia atrás, los coches van girados 180°. Se pueden acoplar dos. Está en [`datos/unidades/renfe_102.json`](../../../datos/unidades/renfe_102.json). La serie 112 es casi igual por fuera.

Los remolques van sobre **rodales de un solo eje**, como los del [130](../renfe_130/README.md). Lo explica el [contrato de modelos](../../../docs/contrato_modelos.md#trenes-articulados).

## Archivos

| Nivel | M | PE | B | P | C | H | T | TE | Para qué |
|---|---|---|---|---|---|---|---|---|---|
| LOD0 | 69 779 | 18 733 | 13 762 | 14 998 | 7 218 | 13 602 | 16 006 | 18 389 | Primeros planos. Trae las animaciones |
| LOD1 | 18 267 | 8 055 | 6 186 | 6 542 | 4 126 | 6 042 | 6 542 | 7 323 | Uso general |
| LOD2 | 4 165 | 1 821 | 1 122 | 1 154 | 610 | 1 122 | 1 154 | 1 725 | Vista lejana |

Las cifras son triángulos. Los ocho comparten texturas: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`.

- **Puertas**: una por costado en todos los remolques menos `TE`. La hoja sale y corre por fuera hacia el centro. En LOD2 van dibujadas.
- **Pantógrafo**: uno en cada cabeza, plegado en reposo. En marcha solo sube el de atrás: las dos cabezas se unen por la línea del techo.
- **Animaciones de LOD0**: `Ruedas_avance`, `Puertas_izq_abrir`, `Puertas_der_abrir` y `Pantografo_1_subir`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud de los remolques | 13,140 y 13,890 m (extremos) | Publicada |
| Longitud de la motriz | 20,41 m | Lo que falta hasta los 200 m publicados. Coincide con los escaneos |
| Anchura | 2,960 (`M`) y 2,942 m | Publicada |
| Altura | 4,03 (`M`) y 3,365 m | Publicada la segunda; de la primera se publican 4,00 m |
| Entre pivotes de la motriz, empate | 11,00 y 2,65 m | Publicados |
| Suelo y radio de rueda | 0,756 m; 520 y 440 mm | Publicados, menos el radio del remolque, que es el del 130 |
| Perfil del morro, ventanas, puertas, franjas, rejillas y rótulos | — | Medidos en escaneos laterales sin perspectiva de un tren completo |
| Morro en planta, lunas, faros y pico | — | Ajustados a seis fotos a la vez, con los escaneos como plano del costado |

Fuentes: Wikipedia ([en inglés](https://en.wikipedia.org/wiki/Renfe_Class_102), [en español](https://es.wikipedia.org/wiki/Serie_102_de_Renfe) y [en alemán](https://de.wikipedia.org/wiki/RENFE-Baureihe_102)), los [escaneos de dllu en Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Renfe_Class_102) y fotos de Flickr. Ninguna imagen se incluye aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python tren.py                       # textura, ficha, modelos y verificación
python tren.py modelo M LOD0         # solo un coche y un nivel
python tren.py render tres_cuartos
```

La mayor parte del código está en el [molde común](../comun/README.md). No se guarda un `.blend`, para no engordar el repositorio.

## Lo que es aproximado

- La preferente con cocina se ha hecho igual que las otras dos.
- El reparto de masas entre coches es supuesto.
- El pantógrafo es el de la 269. El real es de un brazo más ligero.
- Los logotipos están dibujados a mano, parecidos a los reales.
- El interior es sencillo. No se ha probado en Unity.
