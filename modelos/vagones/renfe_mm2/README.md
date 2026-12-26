# Plataforma polivalente MM2 (Rs)

Plataforma larga de bogies con ocho teleros por lado, para carriles, vigas, tubos y otras cargas largas. También lleva [bultos](../../cargas/bultos/README.md): bidones, cajones, palés con lona… El modelo es de los construidos en 1988-89. Está hecho con scripts de Blender, a escala real y en metros.

![Cargada de carriles](renders/con_carriles.jpg)

![Vista lateral](renders/lateral.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_MM2_LOD0.glb` | 49 296 | Primeros planos. Trae la animación |
| `Renfe_MM2_LOD1.glb` | 17 900 | Uso general |
| `Renfe_MM2_LOD2.glb` | 4 324 | Vista lejana |
| `fuente/Renfe_MM2.blend` | — | Los tres niveles, con las texturas dentro |

Con la [carga de acero](../../cargas/acero/README.md) más pesada en triángulos suma 52 896, 20 604 y 5 380. Con [bultos](../../cargas/bultos/README.md), como mucho 68 784, 21 452 y 5 908.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md): `Caja`, `Detalles`, `Bogie_1`, `Bogie_2`, `Eje_1` a `Eje_4` y `Carga`.

- `Carga` es un nodo vacío a la altura del piso, 1,28 m.
- Animación de LOD0: `Ruedas_avance` (una vuelta, en bucle).

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 19,90 m | Ficha de Renfe |
| Entre pivotes | 14,86 m | Ficha de Renfe |
| Piso | 18,50 × 2,74 m, a 1,28 m | Ficha de Renfe |
| Alto de los teleros | 1,19 m sobre el piso | Ficha de Renfe |
| Tara / carga máxima | 24,5 t / 55,5 t | Ficha de Renfe |
| Velocidad máxima | 120 km/h | Ficha de Renfe |
| Viga lateral, teleros y rejillas del piso | — | Medidas en el plano de la ficha |
| Testeros, volante, ganchos y argollas | — | Estimados en la foto de la ficha |
| Empate de bogie y radio de rueda | 2,00 m y 0,46 m | Supuestos, como en la TT4 |

Fuente: catálogo de plataformas de Renfe Mercancías, página 10 ([copia en SlideShare](https://es.slideshare.net/slideshow/vagones-plataformas-renfe/14783865)).

## Volver a generarlo

Hace falta lo mismo que para la [MMC3](../renfe_mmc3/README.md), con la que comparte el código de las plataformas de bogies.

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py lateral tres_cuartos@Carriles_18
```

## Pendiente

- Los teleros y los testeros no se abaten.
- El color está tomado de una sola foto: es aproximado.
- Los rótulos pequeños son de relleno. El número está dentro de la serie real, con su dígito de control.
- No se ha probado en Unity.
