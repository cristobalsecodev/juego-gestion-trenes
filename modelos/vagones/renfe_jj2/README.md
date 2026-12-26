# Vagón cerrado JJ2 (Habiss)

Vagón largo de bogies para mercancía paletizada. Los costados son cuatro paredes que corren una sobre otra: al abrir una queda libre medio vagón, y la carretilla entra de lado. Está hecho con scripts de Blender, a escala real y en metros.

![Con una pared abierta](renders/cargado.jpg)

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_JJ2_LOD0.glb` | 49 970 | Primeros planos. Trae las animaciones |
| `Renfe_JJ2_LOD1.glb` | 17 634 | Uso general |
| `Renfe_JJ2_LOD2.glb` | 4 164 | Vista lejana |
| `fuente/Renfe_JJ2.blend` | — | Los tres niveles, con las texturas dentro |

Lleno de palés suma como mucho 69 746, 21 378 y 5 796.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md): `Caja`, `Detalles`, `Bogie_1` y `Bogie_2` con sus ejes, y `Carga`. Además:

- `Puertas_izq_1`, `Puertas_izq_2`, `Puertas_der_1` y `Puertas_der_2` son las paredes. La 1 es la del extremo 1. En LOD2 van fijas dentro de `Caja`.
- Cada una sale 16 cm y corre 9,86 m **hacia la otra mitad**, por delante de su vecina. **En cada costado solo puede haber una abierta**; si se abren las dos, se atraviesan.
- `Carga` es un nodo vacío a la altura del piso. Los [palés](../../cargas/palets/README.md) y los [bultos](../../cargas/bultos/README.md) se cuelgan de él en las seis posiciones de `huecos_carga_m`, en la [ficha](../../../datos/vagones/renfe_jj2.json). El interior está modelado.
- Animaciones de LOD0: `Ruedas_avance` (una vuelta, en bucle) y `<Pieza>_abrir` para cada pared.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 21,70 m | Ficha de Renfe |
| Entre pivotes | 16,66 m | Ficha de Renfe |
| Altura total y del piso | 4,10 m y 1,20 m | Ficha de Renfe |
| Interior | 19,76 × 2,60 m | Ficha de Renfe |
| Puertas | 9,67 × 2,20 m | Ficha de Renfe; en el modelo, el hueco medido es de 9,68 × 2,2 m |
| Tara, carga máxima y volumen | 30 t, 50 t y 137 m³ | Ficha de Renfe |
| Velocidad máxima | 120 km/h | Ficha de Renfe |
| Reparto de las paredes, larguero de panza y techo | — | Medidos en el plano de la ficha |
| Marcos, trinquetes, franja y rótulos | — | Estimados en la foto de la ficha |
| Testeros, mando de las paredes e interior | — | Supuestos: la ficha no los enseña |
| Anchura total y radio de rueda | 3,05 m y 0,46 m | Supuestos |

La pared de separación del centro es la que marca el plano. El bogie es el Y-21 de la [TT4](../renfe_tt4/README.md), que es el que lleva este vagón. El número 32 71 285 0218-1 está dentro de la serie y su dígito de control es correcto, pero no corresponde a un vagón concreto.

Fuente: catálogo de vagones cerrados de Renfe Mercancías, ficha del JJ2 ([copia en SlideShare](https://www.slideshare.net/slideshow/vagones-cerrados-renfe/14783592)).

## Volver a generarlo

Hace falta lo mismo que para la [MMC3](../renfe_mmc3/README.md), de la que usa el módulo común.

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos abierta@izq_1
```

`verificar.py` abre las cuatro paredes y mide el hueco que dejan.

## Pendiente

- Los rótulos pequeños son de relleno.
- No se ha probado en Unity.
