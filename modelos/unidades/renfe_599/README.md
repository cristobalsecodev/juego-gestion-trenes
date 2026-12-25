# Automotor diésel serie 599

El tren diésel de Media Distancia de CAF, en servicio desde 2009 en las líneas sin electrificar. Es el hermano de la [449](../renfe_449/README.md) y lleva su mismo morro. Tiene tres coches: dos motores con cabina y un remolque **con el centro de piso bajo**, donde van el aseo adaptado y las bicicletas. Está hecho con scripts de Blender, a escala real y en metros.

![Serie 599](renders/tres_cuartos.jpg)

![Coche motor, de lado](renders/motor.jpg)

![Remolque](renders/remolque.jpg)

![Puertas abiertas](renders/puertas.jpg)

Más vistas en [`renders/`](renders).

## Dos modelos

| Coche | Qué es | Bogies | Masa | Plazas |
|---|---|---|---|---|
| `M` | Coche motor con cabina, dos motores diésel | 2 | 54,6 t | 66 |
| `R` | Remolque intermedio, con el centro de piso bajo | 2 | 47,7 t | 52 |

La unidad es **M + R + M**, con el último girado 180°. Mide 75,93 m, pesa 156,9 t y tiene 184 plazas, más una de silla de ruedas. Se pueden acoplar hasta tres. Está en [`datos/unidades/renfe_599.json`](../../../datos/unidades/renfe_599.json).

## Archivos

| Nivel | M | R | Para qué |
|---|---|---|---|
| LOD0 | 66 449 | 40 734 | Primeros planos. Trae las animaciones |
| LOD1 | 19 299 | 14 626 | Uso general |
| LOD2 | 4 331 | 3 666 | Vista lejana |

Las cifras son triángulos. Los dos comparten texturas: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`.

- **Puertas**: una por costado y coche, de una hoja de 1,32 m. En el `R` está más baja, a la altura del piso bajo.
- **Animaciones de LOD0**: `Puertas_izq_abrir`, `Puertas_der_abrir` y `Ruedas_avance`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud de la unidad | 75,93 m | Manual de conducción. *Vía Libre* da 75,98 |
| Entre pivotes, `M` y `R` | 17,734 y 18,00 m | Manual de conducción |
| Anchura y altura | 2,94 y 4,168 m | Manual de conducción |
| Radio de rueda | 425 mm, nueva | Manual de conducción |
| Masas, plazas y esfuerzo de arranque | — | Manual de conducción |
| Longitud de cada coche | 25,85 y 24,23 m | Medida en el plano del manual. La caja del `M` lleva escrito 25,65 m, que cuadra |
| Puertas, ventanas, bogie delantero y equipos del techo | — | Medidos en ese mismo plano |
| Faros, rejilla y luna, vistos de frente | — | Medidos en las fotos de *Vía Libre* en las que la 449 y la 599 posan juntas |
| Banda oscura en escalón, franjas y remates | — | Fotos |
| Empate | 2,50 m | Medido en el plano |

Fuentes: [manual de conducción de la serie, 2008](http://users.fini.net/~bersano/espagnol-spanish/S599_Manual_Conduccion_Nov08.pdf), [Vía Libre, septiembre de 2009](https://vialibre-ffe.com/pdf/7520_599_449.pdf), [Wikipedia](https://es.wikipedia.org/wiki/Serie_599_de_Renfe) y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Renfe_Class_599). Ninguna foto se incluye aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python tren.py                       # textura, ficha, modelos y verificación
python tren.py modelo R LOD0         # solo un coche y un nivel
python tren.py render tres_cuartos
```

El morro y la textura salen del código de la 449, con unas pocas líneas cambiadas; si se toca la 449 y algún cambio deja de encajar, avisa con un error. El resto está en el [molde común](../comun/README.md). No se guarda un `.blend`.

## Lo que es aproximado

- En el tren real los dos coches motores difieren un poco: uno lleva aseo y tiene 64 plazas, y el otro 68. Aquí son el mismo, con la media.
- El reparto de rejillas del techo y las tapas de los bajos son sencillos. El enganche va siempre tapado.
- No se ha probado en Unity.
