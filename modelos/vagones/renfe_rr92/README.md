# Cisterna de combustibles RR92 (Zans)

Cisterna de bogies para gasóleo y otros combustibles, construida entre 2001 y 2002. El depósito baja un poco hacia el centro para vaciarse del todo por la boca de abajo. Está hecha con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_RR92_LOD0.glb` | 46 004 | Primeros planos. Trae las animaciones |
| `Renfe_RR92_LOD1.glb` | 18 132 | Uso general |
| `Renfe_RR92_LOD2.glb` | 4 232 | Vista lejana |
| `fuente/Renfe_RR92.blend` | — | Los tres niveles, con las texturas dentro |

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md): `Caja`, `Detalles`, `Bogie_1`, `Bogie_2`, `Eje_1` a `Eje_4`, `Tapa` y `Carga`.

- `Tapa` es la de la boca de carga, arriba en el centro.
- `Carga` es un nodo vacío en el fondo del depósito. El líquido no se ve, así que no hay nada que colgar de él.
- Animaciones de LOD0: `Ruedas_avance` (una vuelta, en bucle) y `Tapa_abrir`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 16,74 m | Ficha de Renfe |
| Entre pivotes | 11,70 m | Ficha de Renfe |
| Altura | 4,265 m | Ficha de Renfe |
| Tara / carga máxima | 24,5 t / 65,5 t | Ficha de Renfe |
| Capacidad | 85 000 l | Ficha de Renfe; el depósito del modelo tiene 87,0 m³ |
| Velocidad máxima | 120 km/h | Ficha de Renfe |
| Bocas | Una de carga, de 498 mm, y dos de descarga, de 104 mm | Ficha de Renfe |
| Depósito | 2,80 m de diámetro y 14,5 m de largo | Medido en el plano de la ficha |
| Escalera, pasarela, cunas y placa | — | Medidas en el plano y la foto de la ficha |
| Empate de bogie y radio de rueda | 2,00 m y 0,46 m | Supuestos, como en la TT4 |

Fuente: catálogo de cisternas de Renfe Mercancías, página 50 ([copia en SlideShare](https://es.slideshare.net/slideshow/vagones-cisternas-renfe/14784119)).

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral boca@abierta
```

`cisterna.py` hace el depósito y lo comparte con la tolva [TT8](../renfe_tt8/README.md). Lo demás viene de la MMC3.

## Pendiente

- El número, 32 71 783 6014-2, es el de la foto de la ficha. La placa de peligro (30/1202, gasóleo) y los rótulos pequeños son supuestos.
- No se ha probado en Unity.
