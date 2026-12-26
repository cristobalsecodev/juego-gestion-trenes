# Vagón cerrado J-300.000

Vagón de tablas y dos ejes, el cerrado corriente de Renfe desde 1948: se hicieron unos 1 780 hasta 1965, y muchos trabajaron hasta los años ochenta. Es la versión con plataforma baja para el freno de mano, en gris con el bastidor negro. Está hecho con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Con la puerta abierta y palés](renders/cargado.jpg)

![Vista lateral](renders/lateral.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_J300000_LOD0.glb` | 30 940 | Primeros planos. Trae las animaciones |
| `Renfe_J300000_LOD1.glb` | 10 368 | Uso general |
| `Renfe_J300000_LOD2.glb` | 2 180 | Vista lejana |
| `fuente/Renfe_J300000.blend` | — | Los tres niveles, con las texturas dentro |

Lleno de palés suma como mucho 37 532, 11 616 y 2 724.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md): `Caja`, `Detalles`, `Eje_1`, `Eje_2` y `Carga`. No tiene bogies. Además:

- `Puertas_izq_1` y `Puertas_der_1` son las dos puertas, una por costado. Corren 1,82 m por fuera, hacia la derecha de quien las mira, y pueden estar abiertas las dos a la vez. En LOD2 van fijas dentro de `Caja`.
- `Carga` es un nodo vacío a la altura del piso. Los [palés](../../cargas/palets/README.md) y los [bultos](../../cargas/bultos/README.md) se cuelgan de él en las dos posiciones de `huecos_carga_m`, en la [ficha](../../../datos/vagones/renfe_j300000.json). No están centradas porque la plataforma ocupa el extremo 1. El interior está modelado.
- En cada costado hay una ventana abierta, con la trampilla bajada, y otra cerrada. No se mueven.
- Animaciones de LOD0: `Ruedas_avance` (una vuelta, en bucle), `Puertas_izq_1_abrir` y `Puertas_der_1_abrir`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 9,95 m | Plano |
| Entre ejes | 6,00 m | Plano |
| Bastidor | 8,75 m | Plano |
| Altura total | 3,706 m | Plano |
| Interior | 8,05 × 2,804 m | Plano |
| Montantes, puerta, ventanas, tirantes y estribos | — | Medidos en el plano |
| Hueco de la puerta | 1,61 × 2,07 m | Medido en el modelo |
| Barandilla, freno de mano, testeros y colores | — | Estimados en las fotos |
| Altura del piso y radio de rueda | 1,22 m y 0,50 m | Supuestos; el piso es el del X6, hecho con estos vagones |
| Tara, carga máxima y velocidad | 11 t, 20 t y 80 km/h | **Supuestas**: no se ha encontrado su ficha |

Con la tara y la carga supuestas no pasa de 16 t por eje, que es lo que admite el X6. El rodaje es el de la [M1](../renfe_m1/README.md), con cajas de rodillos y placas de tope rectangulares. El número J 303.417 está dentro de la serie, pero no corresponde a un vagón concreto.

Fuentes: plano y vistas en [Tren 3D](http://tren3d.blogspot.com/2014/01/j-300000-con-balconcillo-el-prmero.html), historia y fotos del J-300.676 en [5ª Zona](http://5azona.cat/?page_id=1235).

## Volver a generarlo

Hace falta lo mismo que para la [MMC3](../renfe_mmc3/README.md), de la que usa el módulo común.

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos puerta@cargado
```

`verificar.py` abre las dos puertas, mide el hueco que dejan y comprueba que los palés caben.

## Pendiente

- Falta la decoración rojo óxido de los últimos años.
- No se ha probado en Unity.
