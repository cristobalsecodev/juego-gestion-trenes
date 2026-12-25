# Renfe serie 333 (333-074)

Locomotora diésel-eléctrica de seis ejes, construida en Valencia por Macosa entre 1974 y 1976 con la mecánica de la MZ danesa y motor de General Motors. Es la 333-074-3 en su estado original, con la decoración verde y amarilla de origen. Está hecha desde cero con scripts de Blender, a escala real y en metros.

No es la 333.3 ni la 333.4, que Alstom reconstruyó con otra caja y otras medidas.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_333_LOD0.glb` | 103 768 | Primeros planos. Trae la animación |
| `Renfe_333_LOD1.glb` | 39 486 | Uso general |
| `Renfe_333_LOD2.glb` | 8 758 | Vista lejana |
| `fuente/Renfe_333.blend` | — | Los tres niveles, en colecciones, con las texturas dentro |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`, como la 252.

- Cada bogie tiene tres ejes: `Eje_1` a `Eje_3` en `Bogie_1` y `Eje_4` a `Eje_6` en `Bogie_2`.
- Al ser diésel, no lleva pantógrafos.
- Animación de LOD0: `Ruedas_avance` (una vuelta, en bucle).
- Los dos costados son iguales. Los extremos se distinguen por el techo: en el 1 va el ventilador del freno eléctrico y en el 2, los tres de los radiadores. La placa roja está solo junto a la cabina 1.
- Los nervios del costado son geometría en LOD0 y LOD1. En LOD2 el panel es liso.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 20,70 m | Wikipedia en español |
| Anchura | 3,06 m | Wikipedia en español |
| Altura máxima | 4,28 m | Wikipedia en español |
| Entre pivotes de bogie | 12,40 m | Wikipedia en alemán, para la MZ danesa. Trensim da lo mismo para la 333 |
| Empate de bogie | 2,00 + 2,00 m | Wikipedia en alemán, para la MZ danesa. Las ruedas de las fotos caen donde toca |
| Diámetro de rueda | 1016 mm | Wikipedia en alemán, para la MZ danesa |
| Ancho de vía | 1668 mm | Wikipedia en español |
| Forma de la caja, ventanas, puertas, rejillas, faros y techo | — | Medidos sobre fotos |

No se ha encontrado un plano acotado. La forma se ha sacado de cinco fotos de cinco unidades distintas (333-015, 031, 055, 074 y 077), calculando desde dónde se hizo cada una y ajustándolas a la vez a las medidas publicadas. El modelo terminado se ha renderizado desde el mismo punto que las de la 031, la 074 y la 077 para compararlo con ellas.

Fuentes: Wikipedia [en inglés](https://en.wikipedia.org/wiki/Renfe_Class_333), [en español](https://es.wikipedia.org/wiki/Serie_333_de_Renfe) y, para la MZ, [en alemán](https://de.wikipedia.org/wiki/DSB_MZ); [Trensim](https://www.trensim.com/trensimpedia/index.php?title=MSTS%3ARenfe_333-020-6_UN_Mercanc%C3%ADas). Fotos de referencia (Wikimedia Commons, solo enlaces):
[333-074](https://commons.wikimedia.org/wiki/File:04_564a_Bf_Madrid_Chamart%C3%ADn,_333_074.jpg),
[333-024](https://commons.wikimedia.org/wiki/File:RN333-024.JPG),
[333-015](https://commons.wikimedia.org/wiki/File:07_195_Bf_Moncada_Bifurcaci%C3%B3n,_333_015,_321_046.jpg),
[333-077](https://commons.wikimedia.org/wiki/File:Bf_Sevilla_S.J.,_333_077.jpg),
[333-031](https://commons.wikimedia.org/wiki/File:RENFE_333-031_TCR_Villaverde.jpg),
[333-055, desde arriba (el título del archivo dice 052)](https://commons.wikimedia.org/wiki/File:04_578a_Bw_Sevilla,_333_052,_316_010.jpg),
[333-107](https://commons.wikimedia.org/wiki/File:333pantone.jpg).

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation y DejaVu en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral techo morro bogie cola
```

Todo sale en `fuente/salida/`. `python render.py rapido LOD1 morro` hace una prueba en pocos segundos de cualquier nivel. El constructor de mallas y las luces de los renders se comparten con la Euro 4000, la 252, la 269 y la TT4.

## Pendiente

- El emblema y las letras de RENFE están redibujados a partir de las fotos. El texto de la placa roja y las marcas del bastidor son de relleno: en las fotos no se leen.
- Los bogies, los bajos y el equipo del techo están aproximados a partir de fotos.
- El interior de cabina que se ve desde fuera es sencillo. La vista del maquinista usa [su propia cabina](../../cabinas/README.md).
- No se ha probado en Unity.
