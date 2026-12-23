# Renfe serie 310 (310-039)

Locomotora diésel-eléctrica de maniobras, de cuatro ejes y 78 t, construida en Valencia por Meinfesa y Macosa entre 1989 y 1991 con licencia de General Motors (modelo SW1001). Sirve para mover vagones por la estación y para trenes cortos. Es la 310-039-3 con la cabina roja, el capó gris y el emblema de Cargas Renfe. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_310_LOD0.glb` | 73 878 | Primeros planos. Trae la animación |
| `Renfe_310_LOD1.glb` | 31 610 | Uso general |
| `Renfe_310_LOD2.glb` | 5 732 | Vista lejana |
| `fuente/Renfe_310.blend` | — | Los tres niveles, en colecciones, con las texturas dentro |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`, como la 252.

- El extremo 1 es el de la cabina y el 2, el del capó.
- Cada bogie tiene dos ejes: `Eje_1` y `Eje_2` en `Bogie_1`, `Eje_3` y `Eje_4` en `Bogie_2`.
- Al ser diésel, no lleva pantógrafos.
- Animación de LOD0: `Ruedas_avance` (una vuelta, en bucle).
- Los costados no son iguales. A la derecha hay un arcón rojo detrás de la cabina y el pasamanos sube hacia ella; a la izquierda, un armario gris y el pasamanos sigue recto.
- Cada extremo tiene pasarela, escaleras y barandilla para el personal de maniobras.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre testeros | 12,55 m | Manual de Renfe. También va rotulada en el bastidor |
| Longitud entre topes | 13,77 m | Medida sobre el plano del manual |
| Anchura | 3,085 m | Wikipedia en inglés. El manual da 3,10 m con los pasamanos |
| Altura | 4,305 m | Manual de Renfe |
| Entre pivotes de bogie | 6,95 m | Manual de Renfe |
| Empate de bogie | 2,438 m | Manual de Renfe |
| Diámetro de rueda | 1067 mm | Manual de Renfe |
| Forma de la cabina, capó, puertas, rejillas y barandillas | — | Medidos sobre el plano y las fotos |

El ancho de la cabina no cuenta los retrovisores, que llegan a 3,37 m. Los 12,55 m que algunas fuentes dan como longitud son la distancia entre testeros, sin los topes.

La forma se ha sacado del plano del manual y de fotos de la 039 y la 040. Con las medidas del plano se ha calculado desde dónde se hizo la foto principal, para sacar de ella los anchos, y el modelo se ha renderizado desde ese mismo punto para compararlos.

Fuentes: [manual de Renfe de la 310, en Forotrenes](https://www.forotrenes.com/foro/viewtopic.php?f=9&t=13312) (plano, medidas, bogie y cabina); Wikipedia [en inglés](https://en.wikipedia.org/wiki/Renfe_Class_310) y [en español](https://es.wikipedia.org/wiki/Serie_310_de_Renfe). Fotos de referencia (solo enlace): [Meijo Ferroviario](https://meijoferroviario.blogspot.com/2020/01/las-locomotoras-diesel-310-mixtas-para.html).

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos derecha cola lateral cabina bogie
```

Todo sale en `fuente/salida/`. El constructor de mallas, la animación y las luces de los renders se comparten con la 252, la TT4, la TT5 y la MM1.

## Pendiente

- El emblema de Cargas Renfe, la doble flecha y los números están redibujados a partir de las fotos. Los rótulos pequeños del bastidor son aproximados.
- El esfuerzo de arranque de la ficha es una estimación: solo se ha encontrado publicado el continuo.
- Los bajos y el interior de la cabina son sencillos.
- No se ha probado en Unity.
