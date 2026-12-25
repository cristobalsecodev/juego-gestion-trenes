# Renfe serie 251 (251-004-8)

Locomotora eléctrica para trenes pesados, diseñada por Mitsubishi y construida entre 1982 y 1984: las dos primeras en Japón y el resto en España, por CAF y Macosa. Hubo 30. Tiene tres bogies de dos ejes, 138 t y 4650 kW. Es la 251-004-8, que conservaba en 2018 la decoración de origen, azul con franjas amarillas. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Costado izquierdo, con ocho rejillas](renders/lateral.jpg)

![Costado derecho, con nueve](renders/lateral_b.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_251_LOD0.glb` | 112 982 | Primeros planos. Trae las animaciones |
| `Renfe_251_LOD1.glb` | 39 140 | Uso general |
| `Renfe_251_LOD2.glb` | 8 852 | Vista lejana |
| `fuente/Renfe_251.blend` | — | Los tres niveles, en colecciones, con las texturas dentro |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`, como la 252.

- **Tres bogies:** `Bogie_1` y `Bogie_3` en los extremos y `Bogie_2` en el centro del vehículo, con seis ejes. En una curva los de los extremos solo giran; el central tiene que girar y desplazarse hacia un lado para seguir la vía.
- Cada pantógrafo se articula: `brazo_inferior` → `brazo_superior` → `mesilla`. El 1 viene plegado y el 2 levantado, con el frotador a 5,40 m del carril.
- Animaciones de LOD0: `Ruedas_avance` (una vuelta, en bucle), `Pantografo_1_subir` y `Pantografo_2_subir`.
- Los dos costados son distintos: ocho rejillas en el izquierdo y nueve en el derecho, tres de ellas enteras y oscuras.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 20,70 m | Datos de Renfe |
| Entre pivotes de bogie seguidos | 6,25 m | Datos publicados |
| Empate de bogie y diámetro de rueda | 2,28 m y 1250 mm | Datos publicados. Son los de la 269: los bogies de las dos series son intercambiables |
| Anchura de la caja | 3,19 m | Datos publicados. El canto del techo sobresale 2 cm por lado |
| Altura sobre la capota del techo | 4,27 m | Datos publicados: 4,28 m |
| Rejillas, puertas, ventanas y rótulos | — | Medidos en fotos |
| Forma del morro y los faros | — | Medida en fotos |

No se ha encontrado ningún plano acotado. Las posiciones de las ruedas, que sí se conocen, permiten calcular desde dónde se hizo cada foto. El morro sale de cruzar dos fotos hechas desde lados opuestos. Las alturas de las rejillas y las puertas medidas en un costado y en el otro coinciden con unos 5 cm de margen.

Fuentes: [Renfe](https://renfeofamerica.com/es/es/renfe-world-wide/flota-de-trenes/mercancias-s251), [Wikipedia](https://es.wikipedia.org/wiki/Serie_251_de_Renfe), [Trenes de Renfe](https://trenesespanoles.blogspot.com/2008/07/locomotoras-de-la-serie-251.html), [Peponcito](http://peponcito.informaticacotidiana.com/2017/12/18/serie-251/) y [RMweb](https://www.rmweb.co.uk/blogs/entry/16003-ef66s-big-sister-renfe-mercanc%C3%ADas-series-251-electric-locomotive/), de donde sale el esfuerzo de arranque. Fotos de referencia (solo enlaces): la 251-004 [en Tudela](https://commons.wikimedia.org/wiki/File:251_004_en_Tudela_2018-04-21.jpg), [de noche](https://commons.wikimedia.org/wiki/File:Renfe_Serie_251-004-8.jpg) y [en una maqueta de jardín, con el techo a la vista](http://modelismoferroviariotripulado.blogspot.com/2020/08/locomotora-mitsubishi-serie-251.html).

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral lateral_b techo bogie morro
```

Todo sale en `fuente/salida/`. El bogie, los ejes, los pantógrafos y la exportación son los del `modelo.py` de la [269](../renfe_269/README.md).

Los colores están en la tabla `PAL` de `texturas.py`, y las rejillas de cada costado en la tabla `REJ`.

## Pendiente

- El equipo del techo y los aparatos entre bogies están aproximados: casi no se ven en las fotos.
- Los pantógrafos son los de la 269. Se parecen, pero no se ha comprobado que sean el mismo modelo.
- El contenido de los recuadros pequeños del bastidor no se lee en las fotos: lleva datos reales de la serie, pero la redacción es supuesta.
- El rótulo RENFE usa una letra parecida, no la original.
- El interior de cabina que se ve desde fuera es sencillo. La vista del maquinista usa [su propia cabina](../../cabinas/README.md).
- No se ha probado en Unity.
