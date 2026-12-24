# Renfe serie 321 (321-046)

Locomotora diésel de Alco, modelo DL-500S, con motor de 2180 caballos. Renfe tuvo 80, numeradas primero del 2101 al 2180: ocho hechas en Estados Unidos y 72 por Euskalduna, entre 1965 y 1971. Lleva el **verde con franjas amarillas** que se juntan en V en el frente. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

![Bogie](renders/bogie.jpg)

![Frente](renders/morro.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_321_LOD0.glb` | 97 814 | Primeros planos. Trae la animación |
| `Renfe_321_LOD1.glb` | 24 056 | Uso general |
| `Renfe_321_LOD2.glb` | 5 818 | Vista lejana |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`. Los bogies son de tres ejes, con los dos de fuera más juntos. La única animación, en LOD0, es `Ruedas_avance`. El radiador y su ventilador caen en el extremo 2.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 18,567 m | Publicada |
| Anchura y altura | 2,988 y 4,216 m | Publicadas |
| Diámetro de rueda | 1016 mm | Publicado |
| Empate de bogie | 4,19 m | El publicado para la DL-500 de exportación |
| Entre pivotes | 9,71 m | Medida en una foto, con un error de unos 25 cm. La ficha de la DL-500 da 44 pies y 2 pulgadas, que no cabe en esta máquina |
| Puertas, ventanas, rejillas, franjas y depósito | — | Medidos en una foto de tres cuartos de la 321-046 |

Fuentes: [Wikipedia](https://en.wikipedia.org/wiki/Renfe_Class_321), [The Diesel Shop](https://www.thedieselshop.us/DataDL500.HTML) y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Renfe_Class_321), que no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python modelo.py                       # textura, ficha, modelos y verificación
python modelo.py render tres_cuartos
```

La mayor parte del código está en el [molde común](../../unidades/comun/README.md), en su modo locomotora.

## Lo que es aproximado

- Solo había fotos de un costado: el otro se supone igual.
- El techo está hecho a partir de lo que asoma en la foto.
- El esfuerzo de arranque es el de la DL-500 de exportación.
- No se ha probado en Unity.
