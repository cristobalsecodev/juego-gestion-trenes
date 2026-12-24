# AVE serie 103 (unidad 017)

El Velaro E de Siemens: 26 trenes para la línea de Madrid a Barcelona. No lleva cabezas motrices: los motores están repartidos bajo cuatro de sus ocho coches, y tras la cabina hay un salón con ventanas. Lleva la decoración blanca, morada y gris de Renfe. Está hecho desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![El morro](renders/morro.jpg)

![Costado del coche extremo](renders/extremo.jpg)

![El tren completo](renders/tren.jpg)

Más vistas en [`renders/`](renders).

## Cinco modelos para un tren de ocho

| Coche | Qué es | Motor | Masa | Plazas |
|---|---|---|---|---|
| `E` | Extremo, con cabina y salón | sí | 56 t | 50 |
| `R` | Remolque con pantógrafo | no | 52 t | 48 |
| `S` | Intermedio motor | sí | 54 t | 53 |
| `C` | Cafetería | no | 50 t | — |
| `T` | Remolque, Turista | no | 51 t | 72 |

El tren es **E + R + S + C + T + S + R + E**, de 200 m. Los tres últimos van girados 180°. Se pueden acoplar dos. Está en [`datos/unidades/renfe_103.json`](../../../datos/unidades/renfe_103.json).

## Archivos

| Nivel | E | R | S | C | T | Para qué |
|---|---|---|---|---|---|---|
| LOD0 | 67 801 | 41 514 | 37 748 | 31 586 | 40 612 | Primeros planos. Trae las animaciones |
| LOD1 | 18 361 | 14 638 | 12 432 | 11 546 | 13 008 | Uso general |
| LOD2 | 3 845 | 3 572 | 3 014 | 3 074 | 3 110 | Vista lejana |

Las cifras son triángulos. Los cinco comparten texturas: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`.

- **Puertas**: una por costado en `E` y dos en los demás. La hoja sale y corre por fuera hacia el centro del coche. En LOD2 van dibujadas.
- **Pantógrafo**: uno en cada `R`, plegado en reposo.
- **Animaciones de LOD0**: `Ruedas_avance`, `Puertas_izq_abrir`, `Puertas_der_abrir` y, en `R`, `Pantografo_1_subir`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud de cada coche | 25,675 (`E`) y 24,775 m | Publicada |
| Anchura y altura | 2,950 y 3,890 m | Publicadas |
| Entre pivotes, empate y radio de rueda | 17,375 m, 2,50 m y 460 mm | Publicados |
| Largo del morro, ventanas, puerta y logotipo del `E` | — | Medidos en una foto lateral lejana, casi sin perspectiva |
| Franjas, faldón y luna | — | Medidos en dos fotos de cerca |
| Morro en planta y reparto de los coches intermedios | — | Estimados |
| Suelo | 1,26 m | Publicado para la familia Velaro, sin decir la variante |

Fuentes: Wikipedia ([en inglés](https://en.wikipedia.org/wiki/Renfe_Class_103), [en español](https://es.wikipedia.org/wiki/Serie_103_de_Renfe) y [en alemán](https://de.wikipedia.org/wiki/RENFE-Baureihe_103)) y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Renfe_Class_103), que no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python tren.py                       # textura, ficha, modelos y verificación
python tren.py modelo E LOD0         # solo un coche y un nivel
python tren.py render tres_cuartos
```

La mayor parte del código está en el [molde común](../comun/README.md). No se guarda un `.blend`, para no engordar el repositorio.

## Lo que es aproximado

- El tren real tiene 404 plazas. Aquí suman 374, porque los dos coches extremos y los repetidos son el mismo modelo. El reparto de masas también es supuesto.
- No he encontrado en qué coches van los pantógrafos: están en el segundo y el séptimo por suposición.
- El pantógrafo es el de la 269. El real es de un brazo más ligero.
- Las tomas de aire del techo y los bajos son supuestos. El interior es sencillo.
- No se ha probado en Unity.
