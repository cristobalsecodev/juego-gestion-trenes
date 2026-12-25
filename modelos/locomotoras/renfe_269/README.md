# Renfe serie 269 (269-038)

Locomotora eléctrica de mercancías y viajeros, construida por CAF y Macosa con licencia de Mitsubishi. Es una 269.0 con la decoración gris y amarilla conocida como «taxi». Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_269_LOD0.glb` | 94 714 | Primeros planos. Trae las animaciones |
| `Renfe_269_LOD1.glb` | 35 420 | Uso general |
| `Renfe_269_LOD2.glb` | 8 480 | Vista lejana |
| `fuente/Renfe_269.blend` | — | Los tres niveles, en colecciones, con las texturas dentro |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`, como la 252.

- Cada pantógrafo se articula: `brazo_inferior` → `brazo_superior` → `mesilla`. El 1 viene plegado y el 2 levantado, con el frotador a 5,38 m del carril.
- Animaciones de LOD0: `Ruedas_avance` (una vuelta, en bucle), `Pantografo_1_subir` y `Pantografo_2_subir`.
- La capota doble de ventilación del techo está del lado de la cabina 1.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 17,27 m | Ficha de Renfe |
| Longitud y anchura de la caja | 16,10 × 3,126 m | Ficha de Renfe |
| Altura del techo | 3,68 m | Ficha de Renfe |
| Altura sobre la capota del techo | 4,21 m | Ficha de Renfe |
| Eje de los topes | 1,06 m | Ficha de Renfe |
| Entre pivotes de bogie | 10,40 m | Ficha de Renfe |
| Empate de bogie | 2,28 m | Ficha de Renfe |
| Diámetro de rueda y ancho de vía | 1250 y 1668 mm | Ficha de Renfe |
| Ventanas, puertas, rejillas y borde inferior de la caja | — | Medidos sobre el dibujo de la ficha y contrastados con fotos |

La ficha es la de la serie 269 en el *Álbum de Material Motor* de Renfe, edición de 1984. Su dibujo no está del todo a escala: los bogies aparecen unos 15 cm desplazados respecto a sus propias cotas. Por eso mandan los números escritos y lo medido sobre el dibujo es aproximado.

El dibujo muestra la serie como salió de fábrica, con doble ventana de cabina y un solo faro. En esos detalles el modelo sigue las fotos de la 269-038, que tiene ventana única y faro doble.

Otras fuentes: [Wikipedia en inglés](https://en.wikipedia.org/wiki/Renfe_Class_269) y [en español](https://es.wikipedia.org/wiki/Serie_269_de_Renfe). Fotos de referencia (Wikimedia Commons, solo enlaces):
[269-038](https://commons.wikimedia.org/wiki/File:Renfe_269-038.jpg),
[269-805](https://commons.wikimedia.org/wiki/File:RN269-805.JPG),
[269-045](https://commons.wikimedia.org/wiki/File:269ComsaAlquiler.jpg),
[269-029](https://commons.wikimedia.org/wiki/File:13.11.93_Madrid_Chamart%C3%ADn_269.029_(346551304).jpg),
[269-307](https://commons.wikimedia.org/wiki/File:269-307_in_Barcelona.jpg),
[testero de la 269-352](https://commons.wikimedia.org/wiki/File:Testero269.jpg).

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral techo bogie morro
```

Todo sale en `fuente/salida/`. La [251](../renfe_251/README.md) usa el bogie, los ejes, los pantógrafos y la exportación de `modelo.py`: si se tocan, hay que regenerarla también. El constructor de mallas y las luces de los renders se comparten con la 252 y la TT4.

Los colores están en la tabla `PAL` de `texturas.py`. Para otra decoración hay que cambiar también los rótulos y el reparto de colores de ese archivo.

## Pendiente

- Sin logotipos: no lleva el de Renfe ni el de Mercancías Renfe que tiene la real en las cabinas.
- El equipo del techo entre pantógrafos y el bajo bastidor están aproximados a partir de fotos y del dibujo.
- El interior de cabina que se ve desde fuera es sencillo. La vista del maquinista usa [su propia cabina](../../cabinas/README.md).
- No se ha probado en Unity.
