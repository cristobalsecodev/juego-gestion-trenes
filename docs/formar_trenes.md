# Modo «Formar trenes»

Cómo se juega al primer modo. Las reglas están programadas y probadas en [`logica/`](../logica/README.md); se puede jugar en el [prototipo de navegador](../prototipo/README.md), y el aspecto definitivo llegará con Unity.

Estado de cada cosa: **decidido** (lo ha elegido el responsable del proyecto), **propuesto** (ya funciona así, pero falta su visto bueno) y **abierto**.

## La idea

Llega un pedido: «3 vagones de carbón, 2 de grano, 5 de madera y 2 de carros de combate, para Sevilla». Los vagones están repartidos y mezclados por varias vías. El jugador conduce la locomotora de maniobras, cambia agujas, engancha, empuja y suelta hasta formar el tren en la vía de salida. Luego engancha la locomotora de línea, da la salida, y llega el siguiente pedido.

**Decidido:** maniobras de verdad, no elegir los vagones de una lista.

## Una vuelta completa

1. Hay un pedido, una locomotora de línea esperando en el apartadero y vagones cargados en las vías.
2. Se forma el tren en la **vía de salida** con la locomotora de maniobras.
3. Se suelta la de maniobras y se engancha la de línea por el lado de la salida.
4. Se da la salida. Si algo está mal, el tren no sale y el juego dice qué falla («Falta 1 de madera», «Los vagones de cada mercancía tienen que ir seguidos»). Se corrige y se vuelve a intentar.
5. El tren se va, llegan vagones nuevos y otra locomotora, y aparece el siguiente pedido. Lo que no se usó sigue donde se dejó.

## La playa de vías

```
topera ── mango ──D1─────────── vía 1, salida ───────────D5──D6── línea ──► salida
                    └D2──────── vía 2, llegada ──────────┘    └── apartadero
                       └D3───── vía 3 ── topera
                          └D4── vía 4 ── topera
                             └─ vía 5 ── topera
```

El **mango** es la vía sin salida donde la locomotora retrocede con los vagones para pasar de una vía a otra. Está en [`datos/patios/patio_1.json`](../datos/patios/patio_1.json): otra playa es otro fichero, sin tocar código.

Sus medidas salen de las [piezas de vía](contrato_modelos.md#vías), para que se pueda montar con ellas sin huecos:

| Medida | Valor | De dónde sale |
|---|---|---|
| Entre las puntas de D1, D2, D3 y D4 | unos 40,75 m | Haz en diagonal, con vías a 4,50 m |
| De la punta de un desvío a su piquete | 49 m | Donde los ejes de las dos vías llegan a 3,81 m |
| Vía 1 | 411 m | Dos desvíos y 57 módulos de 6 m |
| Vías 3, 4 y 5 | unos 251 m | Quedan unos 200 m para vagones |

Los desvíos están más juntos que el piquete, así que un vagón parado justo detrás de D2 todavía cierra el paso a la vía 1. En reposo, D1 lleva a la vía 1, que es la directa.

## Reglas de las maniobras

Propuestas todas. La intención es que sea realista, pero tranquilo: **nada descarrila ni se rompe**.

| Situación | Qué pasa |
|---|---|
| Enganchar | Solo, al tocar otro vagón. Hasta 5 km/h es suave; más deprisa cuenta como golpe |
| Desenganchar | Entre dos vehículos cualesquiera, en parado |
| Topera | El tren se para. A más de 5 km/h cuenta como golpe |
| Aguja en contra | El tren se para solo antes de llegar, en el piquete |
| Aguja con vehículos encima | No se mueve |
| Vagón demasiado cerca de un desvío | Cierra el paso a la vía de al lado hasta que se aparte |
| Locomotora eléctrica | No pasa de donde acaba la catenaria. En la playa 1, solo la hay en las vías 1 y 2 y en la salida |
| Velocidad | 30 km/h como mucho dentro de la playa |
| Peso | Un tren pesado tarda más en arrancar y en frenar |

## Pedidos

Un pedido siempre se puede cumplir con los vagones que hay, cabe en la vía de salida, y su locomotora puede con el peso en la rampa de la línea. Hay tres exigencias de orden:

- **Libre:** da igual cómo vayan.
- **Por grupos:** los de cada mercancía, seguidos.
- **Exacto:** los grupos, además, en el orden del pedido, empezando por la locomotora.

**Propuesto:** ocho niveles, con dos pedidos en cada uno. El último se repite sin fin.

| Nivel | Mercancías | Vagones | Orden |
|---|---|---|---|
| 1 | 1 | 2 o 3 | Libre |
| 2 | 2 | 3 o 4 | Libre |
| 3 | 3 | 5 o 6 | Libre |
| 4 | 2 | 4 a 6 | Por grupos |
| 5 | 3 | 6 a 8 | Por grupos |
| 6 | 2 | 4 a 6 | Exacto |
| 7 | 3 | 6 a 9 | Exacto |
| 8 | 4 | 8 a 12 | Exacto |

## Puntos

**Propuesto:** sin reloj y sin dinero. Cada tren da de una a tres estrellas: una por salir, otra si estaba bien a la primera y otra si no hubo golpes. No se puede perder.

## Abierto

- **Ayuda para mover la locomotora:** tocar una vía y que vaya sola, poniendo las agujas. Sería opcional.
- **Cargar los vagones:** ahora llegan ya cargados. Podrían llegar vacíos y haber que ponerlos bajo la tolva o la grúa.
- **Dinero:** las fichas de las locomotoras tienen precio de compra y alquiler, que este modo aún no usa.
- **Viajeros:** de momento, solo mercancías.
