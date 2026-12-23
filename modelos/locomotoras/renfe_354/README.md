# Renfe serie 354 (354-005-1 «Virgen del Pilar»)

Locomotora diésel hidráulica para los Talgo. Krauss-Maffei construyó ocho entre 1983 y 1984. Cuatro ejes, 80 t, 180 km/h y una caja muy baja, a la altura de los coches Talgo. Es la 354-005 recién entregada, con la decoración azul y crema original. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Costado](renders/lateral.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_354_LOD0.glb` | 81 424 | Primeros planos. Trae la animación |
| `Renfe_354_LOD1.glb` | 37 300 | Uso general |
| `Renfe_354_LOD2.glb` | 8 364 | Vista lejana |
| `fuente/Renfe_354.blend` | — | Los tres niveles, en colecciones, con las texturas dentro |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`, como la 252. LOD0 trae la animación `Ruedas_avance`: una vuelta, en bucle.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 19,92 m | Ficha de Renfe |
| Entre centros de bogie | 11,00 m | Ficha de Renfe |
| Empate de bogie y diámetro de rueda | 3,20 m y 1150 mm | Ficha de Renfe |
| Anchura y altura | 3,04 m y 3,45 m | Ficha de Renfe |
| Ventanas, rejillas, puertas, faldones, lomo del techo y bogie | — | Medidos en el plano de la ficha y en sus fotos |

En el frente, la franja azul del nombre es pintura sobre la chapa: solo sobresalen los cajetines de los faros. `verificar.py` lo comprueba en los tres niveles.

Donde el plano y las fotos no coinciden se han seguido las fotos: el plano dibuja topes redondos y ventanas algo más pequeñas.

Fuente: la ficha del *Álbum de material motor* de Renfe (1984), adjunta en [ForoTrenes](https://www.forotrenes.com/foro/viewtopic.php?t=8254).

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral techo morro bogie faro
```

Todo sale en `fuente/salida/`. Las herramientas de mallas y la exportación son las del `modelo.py` de la [269](../renfe_269/README.md). Los colores están en la tabla `PAL` de `texturas.py`.

## Aproximaciones

- El letrero «Talgo» y el símbolo de Renfe están dibujados a mano a partir de las fotos. No son los originales exactos.
- Los rótulos más pequeños del bastidor y los valores de peso y freno no se leen en las fotos: son aproximados.
- Falta el rótulo del fabricante junto al estribo.
- El techo solo se ve de lado en las fotos; la parte de arriba es una suposición.
