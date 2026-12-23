# Renfe serie 592, «Camello» (592-022)

Automotor diésel de media distancia, construido por Macosa y Ateinsa con motores MAN entre 1981 y 1984. El mote le viene de los climatizadores, que forman dos jorobas en el techo de cada coche. Lleva la decoración azul y amarilla de origen. Está hecho desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Una puerta abierta, bajo la joroba](renders/puertas.jpg)

![El tren completo](renders/unidad.jpg)

Más vistas en [`renders/`](renders).

## Dos modelos para un tren de tres coches

| Coche | Qué es | Masa | Plazas |
|---|---|---|---|
| `Mc` | Motor con cabina y furgón. Lleva dos motores bajo el piso | 46 t | 72 |
| `R` | Remolque intermedio, con el grupo que da la electricidad | 39 t | 84 |

El tren es **Mc + R + Mc**: 70,21 m, 131 t y 228 plazas. El segundo `Mc` es el mismo modelo girado 180°. Se pueden acoplar hasta tres trenes. No necesita catenaria, así que sirve para cualquier línea. Todo está en [`datos/unidades/renfe_592.json`](../../../datos/unidades/renfe_592.json).

## Archivos

| Archivo | Mc | R | Para qué |
|---|---|---|---|
| `Renfe_592_<coche>_LOD0.glb` | 64 041 | 57 110 | Primeros planos. Trae las animaciones |
| `Renfe_592_<coche>_LOD1.glb` | 23 911 | 20 344 | Uso general |
| `Renfe_592_<coche>_LOD2.glb` | 4 575 | 3 752 | Vista lejana |

Las cifras son triángulos. `fuente/Renfe_592.blend` tiene el tren formado, en todos los niveles.

Los dos coches comparten las mismas texturas: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`.

- **Puertas**: cada hoja sale unos centímetros y corre por fuera hacia el centro del coche. Detrás están los escalones, el vestíbulo y los asientos. En LOD2 van dibujadas y no se abren.
- **Enganches**: `Enganche_1` y `Enganche_2` marcan dónde se une cada coche con el siguiente.
- **Animaciones de LOD0**: `Ruedas_avance` (una vuelta, en bucle), `Puertas_izq_abrir` y `Puertas_der_abrir`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud del tren | 70,214 m | Ficha |
| Caja del `Mc` y del `R` | 23,000 y 22,620 m | Ficha |
| Entre pivotes de bogie, `Mc` y `R` | 16,750 y 16,520 m | Ficha |
| Anchura de la caja | 2,860 m | Ficha |
| Altura del techo, y con los climatizadores | 3,800 y 3,965 m | Ficha |
| Altura del piso | 1,207 m | Ficha |
| Empate del bogie y diámetro de rueda | 2,30 m y 910 mm | Ficha |
| Marco de las ventanas y ancho de paso de las puertas | 1400 × 950 y 1080 mm | Ficha |
| Longitud de cada coche entre planos de enganche | 23,542 y 23,130 m | Suma de las cotas. El hueco de 0,51 m entre coches se reparte a medias |
| Posición de ventanas, puertas, jorobas y equipos | — | Medida sobre el plano acotado de la ficha |
| Quiebro del frente | A 1,47 m, donde empieza el amarillo | Medido sobre el plano y las fotos |
| Eje del enganche | 1,05 m | Supuesto igual al de la 440 |

La ficha es la del *Álbum de Material Motor* de Renfe (1984), con plano acotado y fotos en color, compartida en [ForoTrenes](https://www.forotrenes.com/foro/viewtopic.php?t=8254). El número 592-022 y el reparto de colores salen de una de esas fotos.

## Lo que es aproximado

- El símbolo de las flechas y el rótulo «RENFE» están dibujados a mano, parecidos a los de la época.
- La placa del frente dice «MACOSA»: en la foto no se lee. El destino de los letreros laterales, la fecha de revisión y el número del remolque (7-592-022-9) también son supuestos.
- La parte alta de los climatizadores y los pequeños ventiladores del techo no salen en ninguna foto de la ficha.
- De los equipos de debajo se respetan el sitio y el tamaño del plano, no cada pieza.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos unidad morro techo
```

Todo sale en `fuente/salida/`. El constructor de mallas, las ruedas y las luces de los renders se comparten con la 440, la 269 y la 252.
