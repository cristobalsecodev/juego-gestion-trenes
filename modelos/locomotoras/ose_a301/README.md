# OSE serie A 301-310 (A 304)

Diésel-eléctrica griega: diez Alco DL500C, del tipo FPD7, que llegaron de Estados Unidos en 1962. Son hermanas de las series 316 y 318 de Renfe. Es la A 304, **roja con dos bandas blancas** que se juntan en uve en el morro, bajo la rueda alada de los OSE. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

![Bogie](renders/bogie.jpg)

![Frente](renders/morro.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `OSE_A301_LOD0.glb` | 88 868 | Primeros planos. Trae la animación de las ruedas |
| `OSE_A301_LOD1.glb` | 32 830 | Uso general |
| `OSE_A301_LOD2.glb` | 5 382 | Vista lejana |
| `OSE_A301_Cabina.glb` | 14 239 | [Cabina por dentro](../../cabinas/README.md) |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`. La única animación es `Ruedas_avance`, en LOD0. En un extremo tiene el morro y en el otro un testero plano con puerta de paso; se conduce desde el morro, y la cabina plana solo se ve por fuera.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 17,99 m | Publicada para la serie 318 de Renfe |
| Entre pivotes | 9,10 m | Medido en foto |
| Empate de bogie | 4,19 m | El del bogie de Alco, a 1,90 y 2,29 m del eje central |
| Diámetro de rueda | 1 016 mm | Publicado |
| Anchura de la caja | 2,84 m | Publicada para la serie 318 de Renfe |
| Altura del techo | 4,00 m | Publicada para la serie 318 de Renfe |
| Ventanas, persianas, puertas y perfil del morro | — | Medidos en una foto de costado de la 316-017 de Renfe; error de unos 5 cm |
| Decoración y frente | — | De una foto de la A 302, calculando la posición de la cámara |

Fuentes: [Wikipedia](https://es.wikipedia.org/wiki/Serie_318_de_Renfe) y fotos de Wikimedia Commons ([A 301](https://commons.wikimedia.org/wiki/Category:OSE_class_A-301), [Renfe 316](https://commons.wikimedia.org/wiki/Category:Renfe_class_316), [WDM-1](https://commons.wikimedia.org/wiki/Category:Indian_locomotive_class_WDM1)). Las fotos se han usado solo para medir y no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python`, `Pillow` y `shapely` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python modelo.py                       # textura, ficha, modelos y verificación
python modelo.py render tres_cuartos
```

Los modelos salen en `fuente/salida/`, que no se guarda en el repositorio. La mayor parte del código está en el [molde común de locomotoras](../comun/README.md).

## Lo que es aproximado

- No hay ficha publicada de la serie griega: la potencia y el esfuerzo son los de la DL500C india (WDM-1), y la masa y la velocidad son aproximadas.
- El testero trasero no sale en las fotos de las griegas: es el de las hermanas españolas, pintado de rojo.
- El equipo del techo, el texto pequeño y la placa de fábrica están simplificados o son inventados.
- El precio y el mantenimiento de la ficha son provisionales.
- Las ruedas van en el ancho ibérico, como todo el material del juego, y no en el suyo.
- No se ha probado en Unity.
