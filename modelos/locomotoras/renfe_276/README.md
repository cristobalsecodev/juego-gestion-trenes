# Renfe serie 276 (7621, después 276-021)

Locomotora eléctrica para todo tipo de trenes, derivada de la CC 7100 francesa de Alsthom. Se construyeron 136 entre 1956 y 1965, la mayor parte en España. Se numeraron como series 7600 y 8600. Tiene dos bogies de tres ejes, 120 t y 2200 kW. El modelo es la 7621 recién salida de la fábrica de General Eléctrica Española, en verde turquesa con la franja oscura. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Costado](renders/lateral.jpg)

![Testero](renders/morro.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_276_LOD0.glb` | 119 634 | Primeros planos. Trae las animaciones |
| `Renfe_276_LOD1.glb` | 39 926 | Uso general |
| `Renfe_276_LOD2.glb` | 8 886 | Vista lejana |
| `fuente/Renfe_276.blend` | — | Los tres niveles, en colecciones, con las texturas dentro |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`, como la 252.

- Dos bogies de tres ejes: `Eje_1` a `Eje_3` en `Bogie_1` y `Eje_4` a `Eje_6` en `Bogie_2`.
- **Pantógrafos de rombo**, los primeros del juego. Cada uno tiene cuatro brazos: `inferior_a` → `superior_a` → `mesilla` por un lado, e `inferior_b` → `superior_b` por el otro. Las dos mitades no están unidas entre sí, así que hay que moverlas a la vez; la animación ya lo hace. El 1 viene plegado y el 2 levantado, con el frotador a 5,65 m del carril.
- Animaciones de LOD0: `Ruedas_avance` (una vuelta, en bucle), `Pantografo_1_subir` y `Pantografo_2_subir`.
- Los dos extremos son iguales y los dos costados también.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 18,932 m | Publicada |
| Entre pivotes de bogie | 9,47 m | Publicada |
| Diámetro de rueda | 1250 mm | Publicado |
| Anchura, sobre las barras horizontales | 3,055 m | Publicada. La chapa mide 2,95 m |
| Entre ejes seguidos de un bogie | 2,30 m | Medido en fotos |
| Frente en V, ventanas, ojos de buey, molduras, faldones y bogie | — | Medidos en fotos |
| Techo sobre la cumbre de la cabina | 3,60 m | Medido en fotos |

No se ha encontrado ningún plano acotado. Las medidas salen de cinco fotos, cuatro de ellas de la propia 7621 en la fábrica: con las cotas publicadas se calcula desde dónde se hizo cada una, y cada punto se sitúa cruzando dos o más. El margen es de 1 a 5 cm.

Fuentes: Wikipedia ([español](https://es.wikipedia.org/wiki/Serie_276_de_Renfe) e [inglés](https://en.wikipedia.org/wiki/Renfe_Class_276)), [Maquetas Diego](https://wwwmaquetasdiego.blogspot.com/2020/01/serie-276-locomotora-electrica-renfe.html), [trainspo](https://trainspo.com/model/3101/) y la [CC 7100](https://fr.wikipedia.org/wiki/CC_7100). Fotos de referencia (solo enlaces): las de fábrica de la 7621, en el [blog de Fran Erandio](https://franerandio.wordpress.com/2013/12/03/locomotoras-serie-7600-renfe-276-las-francesas/), y las conservadas, en [Commons](https://commons.wikimedia.org/wiki/Category:Renfe_Class_276).

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral techo morro bogie frente panto
```

Todo sale en `fuente/salida/`. Las herramientas de mallas, los ejes, los aisladores y la exportación son los del `modelo.py` de la [269](../renfe_269/README.md).

Los colores están en la tabla `PAL` de `texturas.py`.

## Pendiente

- Las fotos de la 7621 son en blanco y negro: el tono del verde sale de una locomotora de la serie conservada.
- El equipo del techo está aproximado: en las fotos solo se ve de perfil.
- El texto de la placa del constructor es supuesto; no se lee en las fotos.
- El interior de cabina que se ve desde fuera es sencillo. La vista del maquinista usa [su propia cabina](../../cabinas/README.md).
- No se ha probado en Unity.
