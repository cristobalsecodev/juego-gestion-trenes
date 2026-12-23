# Portabobinas con toldo JJ5 (Shimms)

Vagón para bobinas de acero que no se pueden mojar. Debajo del toldo es una [MMB](../renfe_mmb/README.md): Renfe hizo los primeros con esas plataformas, entre 1997 y 2001. El toldo se recoge en un extremo, como un acordeón. Está hecho con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Con el toldo a medias](renders/a_medias.jpg)

![Abierto, con dos bobinas de 28 t](renders/con_bobinas.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_JJ5_LOD0.glb` | 43 672 | Primeros planos. Trae las animaciones |
| `Renfe_JJ5_LOD1.glb` | 17 896 | Uso general |
| `Renfe_JJ5_LOD2.glb` | 4 808 | Vista lejana |
| `fuente/Renfe_JJ5.blend` | — | Los tres niveles, con las texturas dentro |

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md): `Caja`, `Detalles`, `Toldo`, `Bogie_1`, `Bogie_2`, `Eje_1` a `Eje_4` y `Carga`.

- `Toldo` tiene la clave de forma `Recogido`: 0 es cerrado y 1, recogido en el extremo 1. Deja libres 10 m.
- `Carga` es un nodo vacío a 1,20 m. Las [bobinas](../../cargas/acero/README.md) se colocan igual que en la MMB; las posiciones están en `cunas`, en la [ficha](../../../datos/vagones/renfe_jj5.json).
- Animaciones de LOD0: `Ruedas_avance` (una vuelta, en bucle) y `Toldo_abrir`, que mueve `Recogido`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 12,04 m | Ficha de Renfe |
| Entre pivotes | 7,00 m | Ficha de Renfe |
| Altura | 4,26 m | Ficha de Renfe |
| Tara / carga máxima | 23,4 t / 56,6 t | Ficha de Renfe, de los que vienen de la MMB |
| Velocidad máxima | 100 km/h | Ficha de Renfe |
| Largo interior y abertura del toldo | 10,8 m y 10,0 m | Ficha de Renfe |
| Peso máximo por cuna | 28,5, 15, 45, 15 y 28,3 t | Ficha de Renfe |
| Bastidor y cunas | — | Los de la MMB |
| Anchura | 3,13 m, con las placas | Supuesta. La ficha da 2,67 m sin decir de qué parte, y el bastidor de la MMB mide 3,02 m |
| Curva del toldo, testeros y cierres | — | Aproximados con la foto: la ficha no trae plano |
| Empate de bogie y radio de rueda | 2,00 m y 0,46 m | Supuestos, como en la TT4 |

Fuente: catálogo de vagones cerrados de Renfe Mercancías, página 5 ([copia en SlideShare](https://es.slideshare.net/slideshow/vagones-cerrados-renfe/14783592)).

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral foto@medio arriba@Bobina_28:1,Bobina_28:5
```

## Pendiente

- El toldo real se puede recoger en cualquiera de los dos extremos. Aquí, solo en uno.
- El número está dentro de la serie real, con su dígito de control. Los rótulos pequeños son de relleno.
- No se ha probado en Unity.
