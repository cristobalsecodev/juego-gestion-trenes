# Renfe Civia, series 462 a 465 (465-206)

Unidad eléctrica de cercanías, construida por CAF, Siemens y Alstom desde 2002. Es modular: con los mismos coches se forman trenes de dos, tres, cuatro o cinco. Lleva la decoración de origen, blanca con el frente rojo y franjas roja y morada. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Perfil del frente](renders/perfil.jpg)

![La unidad completa](renders/unidad.jpg)

Más vistas en [`renders/`](renders).

## Cinco coches, cuatro trenes

| Coche | Número | Qué es | Asientos | Bogies que trae |
|---|---|---|---|---|
| `A1` | 206M | Extremo delantero, con cabina | 62 | `Bogie_1` y `Bogie_2` |
| `A2` | 706M | Extremo trasero, con cabina. Va girado 180° | 62 | `Bogie_1` |
| `A3` | 206R | Intermedio con medio coche de piso bajo, aseo y los dos pantógrafos | 45 | `Bogie_2` |
| `A4` | 806R | Intermedio normal | 54 | `Bogie_2` |
| `A5` | 906R | Intermedio normal, igual que el `A4` salvo los números | 54 | `Bogie_2` |

| Serie | Composición | Largo | Masa | Potencia | Viajeros |
|---|---|---|---|---|---|
| 462 | A1 + A2 | 44,80 m | 80 t | 1270 kW | 462 |
| 463 | A1 + A3 + A2 | 62,55 m | 105,8 t | 1400 kW | 607 |
| 464 | A1 + A4 + A3 + A2 | 80,30 m | 131,5 t | 2100 kW | 832 |
| 465 | A1 + A4 + A3 + A5 + A2 | 98,05 m | 157,3 t | 2200 kW | 997 |

Se pueden acoplar hasta tres unidades. Todo está en [`datos/unidades/renfe_civia.json`](../../../datos/unidades/renfe_civia.json).

## Es un tren articulado

Entre dos coches hay **un solo bogie**, y los dos se apoyan en él. En el modelo ese bogie pertenece al coche de delante, para que no salga repetido. Por eso el `A2` y los intermedios no están completos sueltos: se apoyan en el bogie del coche vecino, justo en su punto de enganche.

![La 465 en una curva de 150 m de radio](renders/curva.jpg)

Para colocarlo en la vía, cada coche une los dos pivotes en los que se apoya y cada bogie sigue la tangente. La función `curva` de `fuente/render.py` lo hace así y sirve de ejemplo. La regla general está en el [contrato de modelos](../../../docs/contrato_modelos.md#trenes-articulados).

## Archivos

| Archivo | A1 | A2 | A3 | A4 y A5 | Para qué |
|---|---|---|---|---|---|
| `Renfe_Civia_<coche>_LOD0.glb` | 47 864 | 35 952 | 32 834 | 28 900 | Primeros planos. Trae las animaciones |
| `Renfe_Civia_<coche>_LOD1.glb` | 16 816 | 12 328 | 12 142 | 9 256 | Uso general |
| `Renfe_Civia_<coche>_LOD2.glb` | 5 244 | 3 560 | 3 242 | 2 338 | Vista lejana |

Las cifras son triángulos. La 465 entera suma 174 450 en LOD0. `fuente/Renfe_Civia.blend` tiene los cinco coches formados en tren, en todos los niveles.

Los cinco coches comparten las mismas texturas. LOD1 usa la mitad de tamaño y LOD2 la cuarta parte.

## Piezas

Además de las piezas del contrato lleva `Cristales`.

- **Puertas**: salen 6,5 cm hacia fuera y luego corren por el exterior, como las de verdad. Detrás se ven la plataforma, los asientos y las barras. En LOD2 van dibujadas y no se abren.
- **Pantógrafos**: solo en el `A3`. Son los de la 269. El 1 viene plegado y el 2 levantado.
- **Animaciones de LOD0**: `Ruedas_avance` (una vuelta, en bucle), `Puertas_izq_abrir`, `Puertas_der_abrir` y, en el `A3`, `Pantografo_1_subir` y `Pantografo_2_subir`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud de la 462, 464 y 465 | 44,80, 80,30 y 98,05 m | Publicada |
| Longitud de los coches extremos e intermedios | 22,40 y 17,75 m | Deducida restando unas series de otras |
| Anchura y altura máxima | 2,940 y 4,265 m | Publicada |
| Diámetro de rueda | 890 mm | Publicado |
| Paso libre de las puertas | 1,30 m publicado; 1,59 m entre los bordes de la caja en el modelo | Publicado y medido |
| Masa y asientos de cada coche | Tabla de arriba y ficha | Deducidos restando unas series de otras |
| Empate de bogie | 2,40 m | Medido sobre el dibujo lateral |
| Del morro al pivote del primer bogie | 5,05 m | Medido sobre el dibujo lateral |
| Forma del morro, ventanas, puertas, faldón y techo | — | Medidos sobre el dibujo lateral y contrastados con fotos |
| Altura del piso, y del piso bajo | 1,19 y 0,80 m | Aproximada |

La longitud publicada de la 463 es 65,55 m. No encaja con las demás, porque un coche intermedio mide 17,75 m, así que se ha tomado como errata de 62,55 m.

Fuentes:

- [Civia en Wikipedia](https://en.wikipedia.org/wiki/Civia), y [en español](https://es.wikipedia.org/wiki/Civia), para las series y la composición. De Wikimedia Commons salen el dibujo lateral y las fotos de consulta.
- [Anuario del Ferrocarril 2010](https://www.vialibre-ffe.com/pdf/06Anuario2010_MR06.pdf), de *Vía Libre*, para las masas, las potencias y las plazas.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos unidad morro techo union
```

Todo sale en `fuente/salida/`. Se comparten el constructor de mallas y los pantógrafos de la 269, varias funciones de la 440 y las luces de los renders de la 252.

Los colores están en la tabla `PAL` de `texturas.py`.

## Pendiente

- El emblema y la palabra «renfe» son versiones simplificadas, con una letra parecida.
- Los bogies, los equipos del techo y bajo el piso, y el interior están aproximados a partir de fotos.
- Los números pequeños del costado son supuestos.
- Los 1270 kW publicados de la 462 parecen muchos para el único bogie motor que le queda con este reparto. No se ha podido confirmar.
- No se ha encontrado el esfuerzo de arranque, así que la ficha no lo trae.
- En curvas de menos de unos 90 m de radio, las cajas de dos coches seguidos llegan a tocarse por el lado interior.
- No se ha probado en Unity.
