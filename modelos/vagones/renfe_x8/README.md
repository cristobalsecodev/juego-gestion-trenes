# Vagón abierto de dos ejes X8 (Elos)

Vagón corto de bordes altos para madera en rollo, con una puerta doble en el centro de cada costado. Sale de los X4 de 1984, transformados en 2001-03. A diferencia del [X7](../renfe_x7/README.md), puede salir de España. Está hecho con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_X8_LOD0.glb` | 42 290 | Primeros planos. Trae la animación |
| `Renfe_X8_LOD1.glb` | 13 478 | Uso general |
| `Renfe_X8_LOD2.glb` | 3 670 | Vista lejana |
| `fuente/Renfe_X8.blend` | — | Los tres niveles, con las texturas dentro |

Los triángulos incluyen los troncos.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md): `Caja`, `Detalles`, `Eje_1`, `Eje_2` y `Carga`.

- **No tiene bogies:** los dos ejes cuelgan de la raíz. La ficha trae `distancia_ejes_m` en lugar de `distancia_pivotes_m`.
- `Carga` son los troncos y funciona como en el XX: con la deformación `Vaciado` a 1 queda una sola capa, y **para dejarlo vacío del todo se oculta la pieza**. El interior está modelado.
- Animación de LOD0: `Ruedas_avance` (una vuelta, en bucle).

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 10,00 m | Ficha de Renfe |
| Entre ejes | 6,00 m | Ficha de Renfe |
| Altura del borde y del piso | 3,235 m y 1,235 m | Ficha de Renfe |
| Interior | 8,76 × 2,76 × 2,00 m | Ficha de Renfe |
| Tara, carga máxima y volumen | 13,3 t, 26,7 t y 48 m³ | Ficha de Renfe |
| Velocidad máxima | 100 km/h | Ficha de Renfe |
| Montantes, puerta y faja | — | Medidos en el plano de la ficha |
| Refuerzos, cierres y rótulos | — | Estimados en la foto de la ficha |
| Anchura total | 3,03 m | Supuesta: la interior más el grueso de los montantes |
| Radio de rueda, ballestas y placas de guarda | 0,50 m | Supuestos, los mismos que en la [M1](../renfe_m1/README.md) |

En el plano, parte de la chapa de arriba está perforada; en la foto es lisa, y así se ha hecho. El 22 71 513 3121-1 está dentro de la serie y su dígito de control es correcto, pero no copia un vagón concreto.

Fuente: catálogo de vagones abiertos de Renfe Mercancías, página 52 ([copia en SlideShare](https://www.slideshare.net/slideshow/vagones-abiertos-renfe/14784159)).

## Volver a generarlo

Hace falta lo mismo que para el [XX](../renfe_xx/README.md). Lo que comparte con el [X7](../renfe_x7/README.md) está en `renfe_x7/fuente/abierto.py`.

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py foto lateral arriba@vacio
```

## Pendiente

- Las puertas no se abren.
- Los rótulos pequeños son de relleno.
- No se ha probado en Unity.
