# Vías

Vía recta y curva, aparatos de vía, finales de vía y paso a nivel. Ancho ibérico, 1668 mm. Cómo se unen y cómo se doblan está en el [contrato](../../../docs/contrato_modelos.md#vías).

![Vías de madera y de hormigón](renders/rectas.jpg)

![Desvío](renders/desvio.jpg)

![Escape entre dos vías, con dos desvíos](renders/escape.jpg)

Más vistas en [`renders/`](renders): [agujas](renders/agujas.jpg), [corazón](renders/corazon.jpg), [travesía](renders/travesia.jpg), [cruces](renders/cruces.jpg), [toperas](renders/toperas.jpg), [paso a nivel](renders/paso_a_nivel.jpg) y [los tres niveles](renders/niveles.jpg).

## Modelos

Triángulos en LOD0 / LOD1 / LOD2. Los de `Madera` y `Hormigon` son iguales salvo la traviesa; `D` e `I` son a la derecha y a la izquierda.

| Modelo | Triángulos | Qué es |
|---|---|---|
| `Via_Madera_6`, `Via_Hormigon_6` | 5 040 / 628 / 100 y 6 200 / 608 / 100 | Módulo de 6 m, que se repite y se dobla |
| `Via_Madera_1_2`, `Via_Hormigon_1_2` | 1 082 / 174 / 50 y 1 314 / 170 / 50 | Módulo de 1,2 m, para cuadrar |
| `Curva_<traviesa>_R190_<D, I>` | 21 760 / 2 088 / 320 | Curva que deshace el giro de un desvío |
| `Desvio_<traviesa>_<D, I>` | 38 000 / 4 600 / 600 | Desvío 1:9 con agujas móviles, de 34,5 m |
| `Travesia_<traviesa>_<D, I>` | 43 384 / 6 394 / 786 | Dos vías que se cruzan, de 40,5 m |
| `Cruce_<30, 45, 60, 80>` | 11 306 / 1 872 / 258 | Dos vías que se cruzan con ese ángulo, o uno parecido. De 4,6 a 9 m, con traviesas de madera |
| `Palanca_Marmita`, `Motor_Aguja` | 494 y 400 | Accionamiento a mano y eléctrico |
| `Topera_Carril`, `Topera_Hormigon`, `Final_Nave` | 982, 664 y 152 | Finales de vía: de carriles, de hormigón y calzos para dentro de una nave |
| `Paso_Nivel_Tablero`, `Paso_Nivel_Rampa`, `Barrera` | 164, 390 y 712 | Paso a nivel por piezas, para cualquier número de vías |

## Animaciones

| Modelo | Animación | Qué hace |
|---|---|---|
| Desvíos | `Agujas_cambiar`, 1,5 s | De la vía directa a la desviada |
| `Palanca_Marmita`, `Motor_Aguja` | `Cambiar`, 1 y 1,5 s | Acompaña al desvío |
| `Barrera` | `Barrera_subir`, 6 s | Levanta la pluma 84° |

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Ancho de vía | 1668 mm | Ancho ibérico |
| Pestaña de las ruedas | a entre 747 y 828 mm del eje | Medida en los 75 vehículos del repositorio |
| Carril | 159 mm de alto, cabeza de 70 y patín de 140 | Perfil UIC 54, simplificado. De memoria, sin plano delante |
| Traviesas | 2,60 m, cada 0,60 m | Habituales en ancho ibérico; no se ha podido consultar la norma |
| Desvío | radio 190 m y tangente 1:9 | Renfe usa radio 190 con tangente 0,11, según un pliego de Valenciaport que cita el tipo `DMMDL-B1-54-190-0,11`. Se ha tomado 1:9 (0,111) para que las piezas cierren |
| Largo del desvío | 34,5 m | Elegido para que todo cierre. El tramo del centro a la salida es más largo que en uno real |
| Separación entre vías | 4,50 m | Elegida. Mínimo de norma, 3,808 m: [instrucción de gálibos, BOE-A-2015-8765](https://www.boe.es/buscar/doc.php?id=BOE-A-2015-8765), cuadro 3.13 |
| Largo de los cruces | hasta donde el eje de una vía está a 2,25 m del de la otra | Elegido: es lo que ocupa el balasto, así que ahí empieza ya la vía normal |
| Balasto | 4,40 m arriba, pie a −0,70 m | Supuesto |
| Topes de las toperas | a 1,03 m de altura y 0,975 m del eje | Los de los vagones del repositorio |
| Palanca, motor, toperas y barrera | — | Supuestas, con proporciones habituales |

## Qué comprueba `verificar.py`

- El ancho de vía, medido con rayos entre los dos carriles.
- Que las conexiones están donde dice la ficha y que cada línea central lleva de una a otra.
- Que un escape, una vía paralela, un haz y un cruce cierran sin dejar hueco.
- Que las **pestañas de las ruedas** de los trenes pasan por todas las líneas sin tocar carriles, agujas ni contracarriles. En los desvíos, por la directa y, con las agujas cambiadas, por la desviada.
- Que un **cruce ajustado** a otros ángulos, de 24 a 90°, y a vías rectas y curvas deja pasar las ruedas, y que sus puntas casan con la vía que sigue.

## Pendiente

- La garganta de los cruzamientos mide 90 mm, el doble de la real, porque las ruedas de los modelos tienen las pestañas más metidas.
- Las agujas giran enteras desde su talón; las de verdad se flexionan. La diferencia no se nota.
- No hay travesía de unión (la que deja pasar de una vía a otra).
- No se ha probado en Unity.
