# Automotor diésel serie 594, TRD

El Tren Regional Diésel de CAF, de 1997, hecho sobre el IC3 danés. Son dos coches motores que llegan a 160 km/h sin catenaria. Aquí está con sus dos caras: el **frente de goma** con el que nació, que permitía pasar de una unidad a otra, y el **frente reformado** de 2007 y 2008, que va a plomo por abajo y se inclina hacia atrás desde la luna, con un aire al del [592](../renfe_592/README.md). Los dos van de blanco, con la decoración que llevaba cada uno: franjas naranja y morada en el reformado, y banda de ventanas ribeteada en naranja con una sola franja morada en el de goma. Está hecho desde cero con scripts de Blender, a escala real y en metros.

![Reformado](renders/tres_cuartos.jpg)

![El frente reformado, de lado](renders/perfil.jpg)

![Con el frente de goma](renders/goma.jpg)

![Costado de un coche](renders/lateral.jpg)

![Puertas abiertas](renders/puertas.jpg)

Más vistas en [`renders/`](renders).

## Dos modelos

| Coche | Qué es | Masa | Plazas |
|---|---|---|---|
| `M` | Coche motor con el frente reformado | 48,5 t | 63 |
| `G` | Coche motor con el frente de goma | 48,5 t | 63 |

Cada unidad lleva dos coches iguales, con el segundo girado 180°: **M + M** o **G + G**. Mide 47,35 m, pesa 97 t y tiene 126 plazas. Se pueden acoplar hasta cinco. Está en [`datos/unidades/renfe_594.json`](../../../datos/unidades/renfe_594.json).

## Archivos

| Nivel | M | G | Para qué |
|---|---|---|---|
| LOD0 | 72 118 | 60 106 | Primeros planos. Trae las animaciones |
| LOD1 | 22 076 | 19 388 | Uso general |
| LOD2 | 4 417 | 4 567 | Vista lejana |

Las cifras son triángulos. Los dos comparten texturas: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`.

- **Puertas**: una por costado, de dos hojas. Cada una sale y corre por fuera hacia su lado: `_1` hacia la cabina y `_2` hacia la junta. En LOD2 van dibujadas.
- **Animaciones de LOD0**: `Ruedas_avance`, `Puertas_izq_abrir` y `Puertas_der_abrir`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud de la unidad | 47,348 m, la mitad por coche | Publicada |
| Anchura y altura | 2,937 y 3,888 m | Publicadas |
| Puertas, ventanas, franjas, bogies, rejillas y ventiladores | — | Medidos en una foto del tren entero: como los dos coches son simétricos, se puede calcular la perspectiva |
| Frente de goma | — | Medido en fotos de *Vía Libre* y en una de frente |
| Frente reformado | — | Medido en cuatro fotos de trenes distintos |
| Entre pivotes, empate y radio de rueda | 17,60 m, 2,65 m y 440 mm | Medida la primera y supuestos los otros |

Fuentes: [Wikipedia](https://es.wikipedia.org/wiki/Serie_594_de_Renfe), [Vía Libre, abril de 2008](https://vialibre-ffe.com/pdf/11626_pdf_10.pdf) y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Renfe_Class_594). Ninguna foto se incluye aquí.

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

- El de goma lleva la decoración de 2008, como en las fotos, y no la que tenía al estrenarse.
- Los números de los coches no están comprobados y el esfuerzo de arranque es supuesto.
- Los dos coches son iguales; en el real cambia la distribución de los asientos.
- Los bajos son sencillos. No se ha probado en Unity.
