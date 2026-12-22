# Tolva de carbón Renfe TT4 (Faoos)

Vagón de cuatro ejes, abierto por arriba y con descarga central, «especializado en transporte de carbón» según la ficha de Renfe. Se construyó entre 1980 y 1983. Está hecho desde cero con scripts de Blender, a escala real y en metros, con la [252](../../locomotoras/renfe_252/README.md) como referencia de detalle.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Enganchada a la 252](renders/composicion_252.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_TT4_LOD0.glb` | 68 604 | Primeros planos. Trae la animación de las ruedas |
| `Renfe_TT4_LOD1.glb` | 21 324 | Uso general |
| `Renfe_TT4_LOD2.glb` | 5 904 | Vista lejana |
| `fuente/Renfe_TT4.blend` | — | Los tres niveles, en colecciones, con las texturas dentro |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md): `Caja`, `Detalles`, `Bogie_1` y `Bogie_2`, y `Eje_1` a `Eje_4`.

- **`Carga`** es el carbón, con su propio material. Si se oculta, el vagón queda vacío, con el interior modelado.
- `Carga` tiene la deformación **`Vaciado`** (0 = llena, 1 = vacía), pensada para ver bajar el carbón al descargar.
- La animación `Ruedas_avance` da una vuelta y se repite en bucle.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 18,00 m | Ficha de Renfe |
| Entre pivotes de bogie | 12,96 m | Ficha de Renfe |
| Altura máxima | 4,00 m | Ficha de Renfe |
| Boca de carga | 11,56 × 1,75 m | Ficha de Renfe |
| Bocas de descarga | 4, de 1,70 × 2,30 m | Ficha de Renfe |
| Tara, carga máxima y volumen | 27,0 t, 53,0 t y 70 m³ | Ficha de Renfe |
| Anchura | 3,00 m | Medida en el plano de la ficha, aproximada |
| Celosía, tejadillo, depósitos y soportes | — | Medidos en el plano y la foto de la ficha |
| Empate de bogie | 2,00 m | Medido en el plano, aproximado |
| Diámetro de rueda | 920 mm | Supuesto |
| Separación entre topes | 1,95 m | Supuesta |

Fuente: ficha «Tolva abierta, transporte de carbón, automática, tipo TT4» del catálogo de Renfe Mercancías, [publicado en Slideshare](https://www.slideshare.net/BernabMalo/vagones-tolvas-renfe) (página 38). Solo se enlaza; no se incluye ninguna imagen suya.

El número 32 71 662 5 214-5 está dentro de la serie real y su dígito de control es correcto, pero no copia un vagón concreto.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral arriba bogie extremo interior_vacia
```

Todo sale en `fuente/salida/`. El constructor de mallas (`geometria.py`) y las luces de los renders se comparten con la 252.

## Pendiente

- El equipo de freno y de descarga sobre los extremos está aproximado a partir de una sola foto.
- El bogie Y-21 está interpretado a partir de la foto y el plano, sin un plano propio.
- Las compuertas inferiores no se abren.
- No se ha probado en Unity.
