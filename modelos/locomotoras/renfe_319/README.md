# Renfe serie 319 (1920, después 319-020-4)

Locomotora diésel eléctrica para todo tipo de trenes, con mecánica de General Motors. Se hicieron 103 entre 1965 y 1972. Diez llegaron de Estados Unidos con una sola cabina; el resto las construyó Macosa en Valencia, con dos. Se numeraron como serie 1900 y pasaron a ser la 319 en los años setenta. No se conserva ninguna en este estado: unas se desguazaron y otras se aprovecharon para las 319.2, 319.3 y 319.4.

El modelo es la 319-020-4, de las primeras de Macosa, tal como estaba en Madrid-Chamartín en 1983: verde con dos franjas amarillas, el número antiguo en chapa y el foco con alas. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Costado izquierdo](renders/lateral.jpg)

![Morro](renders/morro.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_319_LOD0.glb` | 90 568 | Primeros planos. Trae la animación |
| `Renfe_319_LOD1.glb` | 34 244 | Uso general |
| `Renfe_319_LOD2.glb` | 7 138 | Vista lejana |
| `fuente/Renfe_319.blend` | — | Los tres niveles, en colecciones, con las texturas dentro |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`, como la 252.

- Dos bogies de tres ejes: `Eje_1` a `Eje_3` en `Bogie_1` y `Eje_4` a `Eje_6` en `Bogie_2`. Los ejes de cada bogie **no están a la misma distancia** ni repartidos por igual alrededor del pivote; así era el bogie de General Motors.
- Animación de LOD0: `Ruedas_avance` (una vuelta, en bucle).
- Los dos costados son distintos: la rejilla grande del radiador solo está en el izquierdo. El extremo hacia −Y es el de las lumbreras. No se ha encontrado cuál de las dos cabinas era la número 1 en la real.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 19,550 m | Publicada |
| Entre pivotes de bogie | 11,552 m | Publicada |
| Anchura de la caja | 2,80 m | Publicada. Con los retrovisores, 3,33 m |
| Altura | 4,233 m | Publicada |
| Diámetro de rueda | 1016 mm | El habitual de los bogies de General Motors. En las fotos encaja, con un margen del 5 % |
| Entre ejes de un bogie | 1,83 y 2,16 m | Medido en fotos |
| Puertas, ventanas, lumbreras, nervios y franjas | — | Medidos en fotos |

No se ha encontrado ningún plano. Las posiciones a lo largo salen de dos fotos de perfil, una por cada costado. El morro y las alturas salen de tres fotos en color: con el largo y el ancho publicados se calcula desde dónde se hizo cada una y se cruzan los puntos. El error medio es de unos 2 píxeles, entre 1 y 4 cm.

Fuentes: [Wikipedia en inglés](https://en.wikipedia.org/wiki/Renfe_Class_319_(early_versions)), [Trenes y tiempos](http://trenesytiempos.blogspot.com/2018/09/las-tracciones-termica-y-electrica-en_51.html) y [wefer](https://wefer.com/es/renfe-locomotora-diesel-serie-319/). Fotos de referencia (solo enlaces): las de [Trenes y tiempos](http://trenesytiempos.blogspot.com/2018/09/las-tracciones-termica-y-electrica-en_51.html), donde están las dos de la 319-020-4, y las de [Commons](https://commons.wikimedia.org/wiki/Category:Renfe_class_319_(original)).

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral lateral_derecho techo radiador morro bogie frente cab
```

Todo sale en `fuente/salida/`. Las herramientas de mallas y la exportación son las del `modelo.py` de la [269](../renfe_269/README.md).

Los colores están en la tabla `PAL` de `texturas.py`. La matrícula y el número están escritos en `texturas.py` y en la función `cabina` de `modelo.py`.

## Pendiente

- El techo está aproximado: en las fotos solo se ve de perfil. La tapa bombeada, los escapes y las bocinas están en su sitio; los dos ventiladores del radiador son supuestos.
- Los textos pequeños (la tablilla roja, los recuadros amarillos y la placa del constructor) son supuestos; no se leen en las fotos.
- Las letras son de una tipografía parecida, no la original.
- El interior de cabina que se ve desde fuera es sencillo. La vista del maquinista usa [su propia cabina](../../cabinas/README.md).
- No se ha probado en Unity.
