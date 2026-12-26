# Modo «Ciudad»

**Es para más adelante y no hay nada programado.** Solo está **decidido** que las zonas que crecen van aquí, y no en las maniobras. El mapa con zonas, los trenes que van solos y los viajeros son del juego de maniobras, y están contados en [«Formar trenes»](formar_trenes.md).

## La idea

Una ciudad que crece y tiene necesidades ferroviarias, que se cubren construyendo infraestructura y líneas.

| | «Formar trenes» | «Ciudad» |
|---|---|---|
| A qué se juega | A formar los trenes que se piden, y a llevar a cada zona lo que le falta | A mover todo lo que necesita una ciudad |
| Las zonas | Las que se eligen al configurar la partida. No cambian | Crecen con lo que se les lleva |
| El pueblo | Una zona más, que da viajeros | Crece hasta ser ciudad |
| Dinero | No hay | Abierto |

## Una vuelta completa

**Propuesto:**

1. La ciudad pide algo: «hace falta carbón en la central», «200 personas quieren ir al norte cada día».
2. Se tiende la vía entre los dos sitios y se ponen los edificios de carga, los andenes y las señales.
3. Se crea una **línea**: de dónde a dónde, con qué tren y cada cuánto.
4. Los trenes van solos. Se les puede seguir con la cámara, subir a la cabina o coger los mandos.
5. Lo que llega hace crecer la ciudad: más casas, más gente, industrias nuevas y pedidos mayores.

## Lo que ya serviría

| Pieza | Qué se aprovecha |
|---|---|
| Reglas de las vías, los desvíos y la conducción | Tal cual, dentro de estaciones y playas |
| El mapa con zonas, y lo que da y pide cada una | Los alrededores de la ciudad |
| Trenes que van solos, se esperan y repiten sus viajes | La base de las líneas |
| Cargar y vaciar vagones, y los trenes de viajeros | Tal cual |
| Modelos | Hay estaciones, calles, edificios, servicios, vehículos y personas |

## Lo que ya se probó

Las zonas llegaron a crecer en el prototipo, antes de decidir que eso no era para las maniobras. Funcionaba, y se puede recuperar del [commit `adab5eb`](https://github.com/cristobalsecodev/juego-gestion-trenes/tree/adab5eb): está en `Clientes.cs` y en los `barrios` de `datos/mundo.json`.

- **A las industrias** les salía un edificio con cada pedido completo, de 7 a 10 por zona, lejos de la parte de las vías. Un solo tren de cuatro vagones llenaba una acería en unos 100 minutos.
- **Al pueblo** le salían casas, también con cada viajero: primero en los huecos de sus calles y luego en calles nuevas, hasta pasar de unos 200 habitantes a más de 1.000.

## Las decisiones

Todas abiertas. En cada una va primero lo que propongo.

### Quién lleva los trenes

- **Van solos, y se puede coger cualquiera.** Con muchos trenes no se puede llevar todo a mano, y así no se pierde lo de conducir. En «Formar trenes» ya es así.
- Los lleva siempre el jugador. Solo cabría un puñado de trenes.
- Van siempre solos. Más sencillo, pero se pierde la cabina.

### Quién hace la ciudad

- **Crece sola, con la gente que viaja y con lo que se le lleva.** El jugador se ocupa de los trenes.
- El jugador pone también calles y barrios. Son casi dos juegos.

### Dinero

- **Tampoco,** como en «Formar trenes».
- Construir y comprar trenes cuesta, y se cobra por lo que se lleva. Las fichas de las locomotoras ya tienen precio de compra y de alquiler, que no usa nadie.

### Época

- **Todo disponible desde el principio.** De la «Garrafeta» al AVE, sin mirar el año.
- Se empieza con vapor y los trenes aparecen con los años.

### Señales

- **Las pone el juego,** y los trenes se esperan unos a otros. Lo que no se quiere son atascos difíciles de entender. En «Formar trenes» ya es así, con las [señales a la vista](formar_trenes.md#señales): cada una dice por qué está cerrada.
- Las pone el jugador, como en otros juegos de trenes.
