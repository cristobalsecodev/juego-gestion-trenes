# Vagón abierto de dos ejes X7 (Ekklos)

Vagón corto de bordes máximos para madera en rollo. Renfe lo hizo recreciendo con chapa los costados de vagones X1, en 1987-88 y 1999-2000: por eso lleva una faja a media altura y las puertas son bajas. Lleva la mitad que un [XX](../renfe_xx/README.md). Está hecho con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_X7_LOD0.glb` | 44 866 | Primeros planos. Trae la animación |
| `Renfe_X7_LOD1.glb` | 14 046 | Uso general |
| `Renfe_X7_LOD2.glb` | 3 902 | Vista lejana |
| `fuente/Renfe_X7.blend` | — | Los tres niveles, con las texturas dentro |

Los triángulos incluyen los troncos.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md): `Caja`, `Detalles`, `Eje_1`, `Eje_2` y `Carga`.

- **No tiene bogies:** los dos ejes cuelgan de la raíz. La ficha trae `distancia_ejes_m` en lugar de `distancia_pivotes_m`.
- `Carga` son los troncos y funciona como en el XX: con la deformación `Vaciado` a 1 queda una sola capa, y **para dejarlo vacío del todo se oculta la pieza**. El interior está modelado.
- Animación de LOD0: `Ruedas_avance` (una vuelta, en bucle).

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 9,95 m | Ficha de Renfe |
| Entre ejes | 6,00 m | Ficha de Renfe |
| Altura del borde y del piso | 3,23 m y 1,23 m | Ficha de Renfe |
| Interior | 8,75 × 2,94 × 2,00 m | Ficha de Renfe |
| Tara, carga máxima y volumen | 11,8 t, 28,2 t y 51 m³ | Ficha de Renfe |
| Velocidad máxima | 100 km/h | Ficha de Renfe |
| Montantes y puertas | — | Medidos en el plano de la ficha, que es el del vagón con plataforma de freno; adaptados al largo del que no la lleva |
| Faja, cierres, asideros y rótulos | — | Estimados en la foto de la ficha |
| Anchura total | 3,22 m | Supuesta: la interior más el grueso de los montantes y del borde |
| Radio de rueda, ballestas y placas de guarda | 0,50 m | Supuestos, los mismos que en la [M1](../renfe_m1/README.md) |

El piso es de chapa, como en 80 de estos vagones; el resto lo tiene de madera. El X.380.523 (41 71 558 3107-2) está dentro de la serie y su dígito de control es correcto, pero la pareja de números es inventada.

Fuente: catálogo de vagones abiertos de Renfe Mercancías, página 51 ([copia en SlideShare](https://www.slideshare.net/slideshow/vagones-abiertos-renfe/14784159)).

## Volver a generarlo

Hace falta lo mismo que para el [XX](../renfe_xx/README.md). `fuente/abierto.py` tiene lo que comparte con el [X8](../renfe_x8/README.md). El rodaje es el de la [M1](../renfe_m1/README.md) y los troncos, los del [XX](../renfe_xx/README.md).

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py foto lateral arriba@vacio
```

## Pendiente

- Las puertas no se abren.
- Los rótulos pequeños son de relleno.
- No se ha probado en Unity.
