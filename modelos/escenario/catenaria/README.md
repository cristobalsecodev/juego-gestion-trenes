# Catenaria

Postes con ménsula, pórticos rígidos para varias vías, anclaje con pesas y vanos de cable. El hilo está a 5,30 m. Cómo se tiende está en el [contrato](../../../docs/contrato_modelos.md#catenaria).

![En recta, con la 252](renders/recta.jpg)

![Pórtico para cuatro vías](renders/portico.jpg)

Más vistas: [pantógrafo tocando el hilo](renders/pantografo.jpg), [curva](renders/curva.jpg) y [anclaje](renders/anclaje.jpg).

## Modelos

Los números son triángulos.

| Modelo | Qué es | LOD0 | LOD1 | LOD2 |
|---|---|---|---|---|
| `Cable_50` | Cable de tierra de 50 m | 84 | 38 | 20 |
| `Portico_2` | Pórtico rígido para 2 vías | 2 212 | 1 412 | 528 |
| `Portico_3` | Pórtico rígido para 3 vías | 2 692 | 1 652 | 624 |
| `Portico_4` | Pórtico rígido para 4 vías | 3 076 | 1 844 | 720 |
| `Portico_6` | Pórtico rígido para 6 vías | 4 036 | 2 324 | 960 |
| `Poste_Anclaje` | Poste de anclaje con pesas | 2 808 | 1 328 | 276 |
| `Poste_Catenaria_Empuja` | Poste de catenaria, hilo hacia fuera | 2 478 | 1 154 | 212 |
| `Poste_Catenaria_Tira` | Poste de catenaria, hilo hacia el poste | 2 478 | 1 154 | 212 |
| `Soporte_Portico_Empuja` | Soporte colgado de pórtico, hilo a la izquierda | 1 648 | 616 | 128 |
| `Soporte_Portico_Tira` | Soporte colgado de pórtico, hilo a la derecha | 1 648 | 616 | 128 |
| `Vano_30` | Cables de un vano de 30 m | 244 | 116 | 32 |
| `Vano_50` | Cables de un vano de 50 m | 316 | 152 | 32 |

## Cómo se tiende

1. Se ponen postes a lo largo de la vía, a la distancia que permita el radio (tabla del contrato).
2. En recta se alternan `Poste_Catenaria_Tira` y `Poste_Catenaria_Empuja`, para que el hilo haga zigzag. En curva se usa siempre el que lleva el hilo hacia **fuera**: con los postes a la derecha, `Empuja` en las curvas a la derecha y `Tira` en las de la izquierda.
3. Del nodo `Hilo` de un poste al del siguiente se coloca un `Vano_50` o un `Vano_30`, girado hacia él y estirado a lo largo.
4. En una playa se pone un pórtico y, en cada nodo `Soporte_1`, `Soporte_2`…, un `Soporte_Portico_Tira` o `Soporte_Portico_Empuja`. Hay pórticos de 2, 3, 4 y 6 vías a 4,50 m.
5. Cada tramo empieza y acaba en un `Poste_Anclaje`.

`Cable_50` une los nodos `Cable_Tierra` de lo alto de los postes.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Altura del hilo de contacto | 5,30 m | Altura habitual en vía general; también es la que toma como referencia la [instrucción de gálibos](https://www.boe.es/buscar/doc.php?id=BOE-A-2015-8765) |
| Altura de la catenaria (del hilo al sustentador) | 1,40 m | Valor de Adif para líneas convencionales, visto en un resumen de búsqueda; no se ha podido leer la norma |
| Vano máximo | 60 m | Habitual |
| Descentramiento | 20 cm | Supuesto |
| Eje del poste a eje de la vía | 3,10 m | Supuesto |
| Postes, ménsulas y pórticos | — | Forma supuesta, con las proporciones de los postes de celosía de Renfe |

Los cables son algo más gruesos que los de verdad, sobre todo en LOD1 y LOD2, para que no desaparezcan de lejos.

## Qué comprueba `verificar.py`

Las alturas y los nodos, que nada estorba al pantógrafo, el vano máximo de cada radio y los pantógrafos de **los trece trenes eléctricos**: plegados quedan por debajo del hilo y levantados lo alcanzan todos.

## Pendiente

- No hay agujas aéreas (el cruce de hilos sobre un desvío): los dos hilos pasan juntos sin más.
- No se ha probado en Unity.
