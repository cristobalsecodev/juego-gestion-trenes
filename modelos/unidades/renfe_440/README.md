# Renfe serie 440 (440-096)

Unidad eléctrica de cercanías y regionales, construida por CAF y Macosa entre 1974 y 1985. Lleva la decoración azul y amarilla de origen. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Perfil del frente](renders/perfil.jpg)

![La unidad completa](renders/unidad.jpg)

Más vistas en [`renders/`](renders).

## Tres coches, tres modelos

La 440 no tiene locomotora: el motor va repartido bajo uno de sus coches, que también lleva viajeros. Cada coche es un modelo suelto y la unidad se forma en el juego.

| Coche | Qué es | Masa | Plazas |
|---|---|---|---|
| `M` | Motor, con cabina, pantógrafos y resistencias en el techo | 60 t | 68 |
| `Ri` | Remolque intermedio, sin cabina | 40,4 t | 100 |
| `Rc` | Remolque con cabina | 50 t | 92 |

Circuló de dos formas: **M + Ri + Rc** (80,16 m) y **M + Rc** (53,49 m). En las dos, el `Rc` va girado 180° para que su cabina quede en la cola. Se pueden acoplar varias unidades, hasta 9 coches. Todo está en [`datos/unidades/renfe_440.json`](../../../datos/unidades/renfe_440.json).

## Archivos

| Archivo | M | Ri | Rc | Para qué |
|---|---|---|---|---|
| `Renfe_440_<coche>_LOD0.glb` | 67 450 | 50 234 | 55 826 | Primeros planos. Trae las animaciones |
| `Renfe_440_<coche>_LOD1.glb` | 24 662 | 16 850 | 19 426 | Uso general |
| `Renfe_440_<coche>_LOD2.glb` | 5 196 | 3 530 | 4 088 | Vista lejana |

Las cifras son triángulos. `fuente/Renfe_440.blend` tiene los tres coches formados en tren, en todos los niveles.

Los tres coches comparten las mismas texturas: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`, como las locomotoras.

- **Puertas**: se abren de verdad, escondiéndose dentro de la pared. Detrás se ven la plataforma y los asientos. En LOD2 van dibujadas y no se abren.
- **Enganches**: `Enganche_1` y `Enganche_2` marcan dónde se une cada coche con el siguiente.
- **Pantógrafos**: solo en el `M`. Son los de la 269. El 1 viene plegado y el 2 levantado.
- **Animaciones de LOD0**: `Ruedas_avance` (una vuelta, en bucle), `Puertas_izq_abrir`, `Puertas_der_abrir`, `Pantografo_1_subir` y `Pantografo_2_subir`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud de M, Ri y Rc | 26,747, 26,670 y 26,747 m | Ficha |
| Anchura | 2,90 m | Ficha |
| Altura del techo, y con las resistencias | 3,682 y 4,26 m | Ficha |
| Entre pivotes de bogie | 18,85 m | Ficha |
| Empate de bogie, motor y remolque | 2,60 y 2,50 m | Ficha |
| Diámetro de rueda, motor y remolque | 1000 y 940 mm | Ficha |
| Eje del enganche Scharfenberg | 1,05 m | Ficha |
| Marco de las ventanas y paso de las puertas | 1170 × 1008 y 1500 mm | Ficha |
| Voladizo de cada extremo | 3,99 m con cabina y 3,91 m sin ella | Deducido de las longitudes, suponiendo simétrico el Ri |
| Quiebro del frente | A 1,87 m, encima de las luces. Retrocede unos 5° hacia el techo y 11° hacia abajo | Medido sobre la foto de la 440-215, tomando las ventanas como escala |
| Posición de ventanas, puertas y equipos | — | Medida sobre el dibujo de la ficha y contrastada con fotos |

La ficha es [«Unidades eléctricas 440 y 470»](https://vialibre-ffe.com/pdf/6795_UNidades.pdf), de la revista *Vía Libre* (abril de 2005). El dibujo que trae es pequeño y no respeta la posición de los bogies, así que mandan los números escritos.

Otras fuentes: [loco-info](https://loco-info.com/view.aspx?id=11484), con la foto de la 440-096 que fija la decoración, y [Transportes de Euskadi](https://transportesdeuskadi.blogspot.com/2019/06/unidades-440-de-renfe.html), con fotos de los dos frontales, el techo y el interior.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos unidad motor techo morro perfil
```

Todo sale en `fuente/salida/`. El constructor de mallas, los pantógrafos y las luces de los renders se comparten con la 269, la TT4 y la 252.

Los colores están en la tabla `PAL` de `texturas.py`. Para la decoración blanca y roja de Cercanías hay que cambiar también el reparto de colores de ese archivo.

## Pendiente

- El número del `Ri` (7-440-096-6) es supuesto. La 440-096 conservada circula hoy con dos coches.
- Sin logotipo de Renfe: solo el nombre escrito.
- Los bogies, los equipos bajo el piso y el techo del `M` están aproximados a partir de fotos.
- En curvas de menos de unos 190 m de radio, los extremos de dos coches seguidos llegan a tocarse por el lado interior.
- No se ha probado en Unity.
