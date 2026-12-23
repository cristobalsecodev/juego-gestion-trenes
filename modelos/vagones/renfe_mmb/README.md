# Plataforma portabobinas MMB (Shhmms)

Vagón de bogies con cinco cunas para bobinas de chapa, construido en 1977-78. Está hecho con scripts de Blender, a escala real y en metros.

![Con tres bobinas](renders/con_tres_bobinas.jpg)

![Vista lateral](renders/lateral.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_MMB_LOD0.glb` | 40 004 | Primeros planos. Trae la animación |
| `Renfe_MMB_LOD1.glb` | 15 492 | Uso general |
| `Renfe_MMB_LOD2.glb` | 4 260 | Vista lejana |
| `fuente/Renfe_MMB.blend` | — | Los tres niveles, con las texturas dentro |

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md): `Caja`, `Detalles`, `Bogie_1`, `Bogie_2`, `Eje_1` a `Eje_4` y `Carga`.

- `Carga` es un nodo vacío a 1,20 m, el fondo de las cunas pequeñas.
- Animación de LOD0: `Ruedas_avance` (una vuelta, en bucle).

## Colocar las bobinas

Las [bobinas](../../cargas/acero/README.md) se hacen hijas de `Carga` y se desplazan estos metros a lo largo y hacia arriba. Los mismos números están en el campo `cunas` de la [ficha](../../../datos/vagones/renfe_mmb.json).

| Cuna | A lo largo | `Bobina_15` | `Bobina_28` | Peso máximo |
|---|---|---|---|---|
| 1 y 5 | ∓4,185 | +0,235 | +0,330 | 29 t |
| 2 y 4 | ∓2,330 | +0,306 | no cabe | 15 t |
| 3 | 0 | −0,214 | −0,113 | 45 t |

El vagón admite 58,2 t en total. Dos repartos que cumplen: una de 28 t en el centro y dos de 15 t en las cunas 2 y 4, o dos de 28 t en las cunas 1 y 5.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 12,04 m | Ficha de Renfe |
| Entre pivotes | 7,00 m | Ficha de Renfe |
| Altura, sin los brazos | 1,83 m | Ficha de Renfe |
| Ancho de las cunas | 2,40 m | Ficha de Renfe |
| Tara / carga máxima | 21,8 t / 58,2 t | Ficha de Renfe |
| Velocidad máxima | 100 km/h | Ficha de Renfe |
| Cunas, crestas y viga lateral | — | Medidas en el plano de la ficha |
| Anchura total | 3,02 m | Medida en el plano: puede variar unos centímetros |
| Brazos | — | Estimados en el plano y la foto. Van levantados, como en la foto |
| Empate de bogie y radio de rueda | 2,00 m y 0,46 m | Supuestos, como en la TT4 |

Fuente: catálogo de plataformas de Renfe Mercancías, página 18 ([copia en SlideShare](https://es.slideshare.net/slideshow/vagones-plataformas-renfe/14783865)).

## Volver a generarlo

Hace falta lo mismo que para la [MMC3](../renfe_mmc3/README.md), con la que comparte el código de las plataformas de bogies.

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py lateral tres_cuartos@Bobina_28:3,Bobina_15:2,Bobina_15:4
```

## Pendiente

- Los brazos no se mueven.
- Los rótulos pequeños son de relleno. El número está dentro de la serie real, con su dígito de control.
- No se ha probado en Unity.
