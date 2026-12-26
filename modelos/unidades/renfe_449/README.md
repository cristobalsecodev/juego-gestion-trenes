# Unidad eléctrica serie 449

El tren eléctrico de Media Distancia de CAF, en servicio desde 2009 por toda la red de vía ancha. Tiene cinco coches que **comparten bogies**, así que va sobre seis en vez de diez. Llega a 160 km/h y el coche del centro tiene el piso bajo. Lleva su decoración de origen, blanca con franjas naranja y morada que bajan hacia el morro. Está hecho desde cero con scripts de Blender, a escala real y en metros.

![Serie 449](renders/tres_cuartos.jpg)

![Morro](renders/morro.jpg)

![Coche extremo, de lado](renders/extremo.jpg)

![Coche de piso bajo](renders/a3.jpg)

![Puertas abiertas](renders/puertas.jpg)

Más vistas en [`renders/`](renders).

## Tres modelos

| Coche | Qué es | Bogies que trae | Masa | Plazas |
|---|---|---|---|---|
| `A1` | Extremo, con cabina. El otro extremo, el A2, es el mismo girado | 2 | 38 t | 60 |
| `A4` | Motor intermedio, con el pantógrafo | 1, el de atrás | 32 t | 56 |
| `A3` | Remolque central, de piso bajo | ninguno | 32 t | 28 |

La unidad es **A1 + A4 + A3 + A4 + A1**, con los dos últimos girados 180°. Mide 98,97 m, pesa 172 t y tiene 260 plazas, más una de silla de ruedas. Se pueden acoplar hasta tres. Está en [`datos/unidades/renfe_449.json`](../../../datos/unidades/renfe_449.json).

Un coche suelto queda con un extremo en el aire: el bogie que le falta lo trae el de al lado. En la ficha, `bogies` dice cuáles lleva cada uno.

## Archivos

| Nivel | A1 | A4 | A3 | Para qué |
|---|---|---|---|---|
| LOD0 | 63 365 | 31 144 | 12 880 | Primeros planos. Trae las animaciones |
| LOD1 | 18 127 | 11 264 | 5 504 | Uso general |
| LOD2 | 4 091 | 2 424 | 846 | Vista lejana |

Las cifras son triángulos. Los tres comparten texturas: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`.

- **Puertas**: una por costado y coche, de una hoja de 1,32 m. Sale y corre por fuera hacia atrás. En LOD2 va dibujada.
- **Pantógrafo**: en el `A4`, plegado en un hueco del carenado del techo.
- **Animaciones de LOD0**: `Puertas_izq_abrir` y `Puertas_der_abrir` en todos, `Ruedas_avance` en los que traen bogies y `Pantografo_1_subir` en el `A4`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud de la unidad | 98,97 m | Publicada por Renfe |
| Coches intermedios | 17,75 m, y lo mismo entre pivotes | Publicada |
| Coche extremo | 22,86 m | Lo que falta hasta el total. La ficha de Renfe da 22,70 entre enganches, que no suma 98,97 |
| Entre pivotes del extremo | 17,40 m | Publicada |
| Empate del bogie extremo y del compartido | 2,50 y 2,70 m | Publicadas |
| Radio de rueda | 445 mm, nueva | Publicada |
| Anchura y altura | 2,94 y 4,265 m | Publicadas. Renfe da 4,30 de alto |
| Piso | 1,27 m, y 0,79 en el `A3` | Publicadas |
| Perfil del morro, ventanas, franjas y retrovisor | — | Medidos en una foto lateral de *Vía Libre* |
| Faros, rejilla y luna, vistos de frente | — | Medidos en las fotos de *Vía Libre* en las que la 449 y la 599 posan juntas |
| Sitio de las puertas y de las bandas de ventanas | — | Calculado por perspectiva en una foto del tren entero |

Fuentes: [ficha de Renfe](https://grupo.renfe.com/es/es/conoce-renfe/nuestros-trenes/r449), [Vía Libre, noviembre de 2008](https://vialibre-ffe.com/pdf/11642_pdf_05.pdf), [Wikipedia](https://es.wikipedia.org/wiki/Serie_449_de_Renfe) y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Renfe_Class_449). Ninguna foto se incluye aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python tren.py                       # textura, ficha, modelos y verificación
python tren.py modelo A4 LOD0        # solo un coche y un nivel
python tren.py render tres_cuartos
```

La mayor parte del código está en el [molde común](../comun/README.md). No se guarda un `.blend`, para no engordar el repositorio.

## Lo que es aproximado

- El `A3` tiene el piso bajo de punta a punta, con un escalón alto en los extremos; en el real se sube por escaleras hacia los lados.
- El reparto de masas entre coches es supuesto y los números de los coches intermedios no están comprobados.
- El techo y los bajos son sencillos: no había fotos desde arriba. El enganche va siempre tapado.
- No se ha probado en Unity.
