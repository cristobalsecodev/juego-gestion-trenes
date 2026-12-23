# Modo «Formar trenes»

Cómo se juega al primer modo. Las reglas están programadas y probadas en [`logica/`](../logica/README.md); se puede jugar en el [prototipo de navegador](../prototipo/README.md), y el aspecto definitivo llegará con Unity.

Estado de cada cosa: **decidido** (lo ha elegido el responsable del proyecto), **propuesto** (ya funciona así, pero falta su visto bueno) y **abierto**.

## La idea

Llegan trenes de mercancías con vagones al azar. El jugador decide en qué vía deja cada uno y, con los vagones que han traído, le hacen un pedido: «3 vagones de carbón, 2 de grano y 5 de madera, para Sevilla». Conduce la locomotora de maniobras, cambia agujas, engancha, empuja y suelta hasta formar el tren. Luego le pone una locomotora de línea, da la salida, y llega el siguiente pedido. Si las vías se le quedan cortas, construye otras.

**Decidido:**

- Maniobras de verdad, no elegir los vagones de una lista.
- Los trenes llegan con vagones al azar y el pedido sale de los vagones que hay. Pueden llegar varios, y el jugador elige dónde dejarlos.
- El jugador construye sus propias vías de maniobra, y es gratis.
- Un vagón parado cerca de un desvío no cierra la vía de al lado. Lo único que no se puede es mover una aguja con un vehículo encima.

## Una vuelta completa

1. Hay un pedido y uno o más trenes esperando fuera. De cada uno se ve qué vagones trae y cuáles sirven.
2. Se da entrada a un tren. Aparece en la línea y se conduce su locomotora hasta la vía que se quiera.
3. Su locomotora se suelta y se aparta, para llevarse luego el pedido. Si no hace falta, se puede ir sola.
4. Con la locomotora de maniobras se junta el pedido **en la vía que se quiera**.
5. Se engancha una locomotora de línea por el lado de la salida, se ponen las agujas hacia la línea y se da la salida. Si algo está mal, el tren no sale y el juego dice qué falla. Se corrige y se vuelve a intentar.
6. Aparece el siguiente pedido y, si hay sitio, llegan más trenes. Lo que no se usó sigue donde se dejó.

**Propuesto:**

- Los trenes esperan el tiempo que haga falta: no hay prisa. Esperan uno, dos o tres según el nivel, y se puede pedir que venga otro.
- El juego solo trae vagones hasta llenar un 30 % de las vías, para que quede sitio donde maniobrar. Con más vías construidas, llegan más. Pidiendo trenes se puede pasar de ahí.
- Vale cualquier locomotora de línea que pueda con el peso, o varias. Siempre hay una que puede, en la playa o esperando.

## La playa de vías

Así empieza:

```
topera ── mango ──D1─────────── vía 1 ───────────────────D5──D6── línea ──► salida
                    └D2──────── vía 2 ───────────────────┘    └── apartadero
                       └D3───── vía 3 ── topera
                          └D4── vía 4 ── topera
                             └─ vía 5 ── topera
```

El **mango** es la vía sin salida donde la locomotora retrocede con los vagones para pasar de una vía a otra. Está en [`datos/patios/patio_1.json`](../datos/patios/patio_1.json): otra playa es otro fichero, sin tocar código.

## Construir vías

Las vías van sobre una cuadrícula que sale de las [piezas de vía](contrato_modelos.md#vías), para que lo construido se pueda montar con ellas:

| Medida | Valor | De dónde sale |
|---|---|---|
| Entre dos vías | 4,50 m | Dos desvíos iguales unidos por la rama desviada |
| Celda, a lo largo | 13,50 m | Un tercio de lo que hace falta para cambiar de vía |
| Pasar a la vía de al lado | 40,50 m, tres celdas | Los mismos dos desvíos |

- **Tender:** se arrastra de un punto a otro. Donde toca otra vía se pone el desvío solo, y donde dos se cruzan, la travesía.
- **Quitar:** una vía entera, de desvío a desvío, o solo un trozo.
- **Catenaria:** se pone y se quita en cada vía.
- **No se puede:** meter desvíos más juntos de lo que miden, salirse del terreno, tocar la línea general, ni cambiar una vía que tiene un vehículo encima. El juego dice por qué.
- Las vías rectas de unos 70 m o más reciben un número.

### Edificios

También se ponen y se quitan edificios, con sus modelos: silos, cargaderos, grúas, muelles, puente giratorio, cocheras, surtidores, talleres, luces y montones. La lista está en [`datos/construcciones.json`](../datos/construcciones.json).

- Los que cargan vagones van al lado de una vía, y se elige a qué lado. La cochera, el puente giratorio y las rampas, donde acaba una vía.
- No pueden pisar una vía ni otro edificio, y donde hay uno no se puede tender vía.

**Decidido:** construir es gratis. Los edificios de carga, el puente giratorio y las cocheras se pueden poner.

**Propuesto:** se hace con todo parado y se puede deshacer.

## Reglas de las maniobras

Propuestas todas, salvo las de las agujas, que están decididas. La intención es que sea realista, pero tranquilo: **nada descarrila ni se rompe**.

| Situación | Qué pasa |
|---|---|
| Enganchar | Solo, al tocar otro vagón. Hasta 5 km/h es suave; más deprisa cuenta como golpe |
| Desenganchar | Entre dos vehículos cualesquiera, en parado |
| Topera | El tren se para. A más de 5 km/h cuenta como golpe |
| Aguja en contra | El tren se para solo al llegar al desvío |
| Aguja con vehículos encima | No se mueve |
| Vagón parado cerca de un desvío | No molesta a la vía de al lado. En 3D dos vagones podrían llegar a rozarse; se acepta |
| Locomotora eléctrica | No pasa de donde acaba la catenaria. Al principio solo la hay en el mango, las vías 1 y 2, el apartadero y la línea |
| Velocidad | 30 km/h como mucho dentro de la playa |
| Peso | Un tren pesado tarda más en arrancar y en frenar |

## Pedidos

Un pedido siempre se puede cumplir con los vagones que hay en la playa y los de los trenes que esperan. Hay tres exigencias de orden:

- **Libre:** da igual cómo vayan.
- **Por grupos:** los de cada mercancía, seguidos.
- **Exacto:** los grupos, además, en el orden del pedido, empezando por la locomotora de línea.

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

- **Ayuda para mover la locomotora:** tocar una vía y que vaya sola, parando sola donde toca. Ahora un botón por vía pone las agujas, pero conduce el jugador. Sería opcional.
- **Que los edificios sirvan para algo:** ahora son de adorno. Los vagones podrían llegar vacíos y haber que ponerlos bajo la tolva o la grúa; el puente giratorio, dar la vuelta a una locomotora; la cochera, guardarla.
- **Dinero:** las fichas de las locomotoras tienen precio de compra y alquiler, que este modo aún no usa. Construir vías seguiría siendo gratis.
- **Viajeros:** de momento, solo mercancías.
