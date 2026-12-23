# Señales

Señales luminosas, semáforos de brazo para la época del vapor, carteles y piquetes.

![Señales luminosas](renders/luminosas.jpg)

![Semáforos de brazo](renders/mecanicas.jpg)

![Carteles](renders/carteles.jpg)

![En la vía](renders/en_la_via.jpg)

## Modelos

Los números son triángulos.

| Modelo | Qué es | LOD0 | LOD1 | LOD2 |
|---|---|---|---|---|
| `Cartel_Anuncio_60` | Anuncio de velocidad máxima | 136 | 68 | 44 |
| `Cartel_Bajar_Pantografo` | Bajar pantógrafos | 64 | 28 | 24 |
| `Cartel_Fin_Via` | Ubicación de final de vía | 64 | 28 | 24 |
| `Cartel_Limite_Maniobra` | Punto límite de maniobra | 64 | 28 | 24 |
| `Cartel_Silbar` | Silbar | 64 | 28 | 24 |
| `Cartel_Velocidad_100` | Velocidad máxima, 100 km/h | 66 | 30 | 24 |
| `Cartel_Velocidad_30` | Velocidad máxima, 30 km/h | 66 | 30 | 24 |
| `Cartel_Velocidad_60` | Velocidad máxima, 60 km/h | 66 | 30 | 24 |
| `Disco_Maniobras` | Señal mecánica baja de maniobras | 366 | 168 | 124 |
| `Hito_Hectometrico` | Hito hectométrico | 62 | 14 | 14 |
| `Hito_Kilometrico` | Hito kilométrico de piedra | 38 | 30 | 22 |
| `Pantalla_Proximidad_1` | Pantalla de proximidad, una banda | 70 | 34 | 24 |
| `Pantalla_Proximidad_2` | Pantalla de proximidad, dos bandas | 70 | 34 | 24 |
| `Pantalla_Proximidad_3` | Pantalla de proximidad, tres bandas | 70 | 34 | 24 |
| `Piquete` | Piquete de entrevías | 30 | 30 | 30 |
| `Punto_Kilometrico` | Punto kilométrico | 64 | 28 | 24 |
| `Semaforo_Avanzada` | Semáforo de avanzada | 1 514 | 1 107 | 434 |
| `Semaforo_Doble` | Semáforo de dos brazos | 2 242 | 1 564 | 658 |
| `Semaforo` | Semáforo de un brazo | 1 584 | 1 153 | 444 |
| `Senal_Alta_3` | Señal alta de tres focos | 1 366 | 755 | 203 |
| `Senal_Alta_4` | Señal alta de cuatro focos | 1 590 | 888 | 224 |
| `Senal_Alta_5` | Señal alta de cinco focos | 1 810 | 1 009 | 245 |
| `Senal_Avanzada` | Señal avanzada | 1 122 | 610 | 158 |
| `Senal_Baja_2` | Señal baja de maniobras de dos focos | 600 | 298 | 90 |
| `Senal_Baja_4` | Señal baja de cuatro focos | 1 116 | 560 | 156 |

## Colocación

El origen está en el eje de la vía a la que mandan. El tren llega por detrás de la señal, avanzando hacia +Z, y la ve a su derecha. Las altas y los carteles tienen el poste a 2,832 m del eje; las bajas, a 2,25 m, para que quepan entre dos vías a 4,50 m. El dato está en `poste_m`.

## Cómo se encienden

Cada foco es una pieza suelta (`Foco_rojo`, `Foco_verde`…) y viene apagado. Se enciende cambiando su material por el mismo color con emisión.

| Indicación | Focos encendidos |
|---|---|
| Vía libre | verde |
| Anuncio de precaución | verde y amarillo |
| Anuncio de parada | amarillo |
| Parada | rojo |
| Rebase autorizado | rojo y blanco |
| Parada selectiva | rojo y azul |
| Movimiento autorizado (maniobras) | blanco |

En los semáforos, `Brazo_abrir` inclina el brazo 45°. Las lentes van con él y la lámpara está fija detrás: con el brazo horizontal queda delante la roja (o la amarilla) y, abierto, la verde. De noche basta con encender `Lampara` y la lente que tenga delante.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Diámetro de los focos | 160 mm | [Catálogo Oficial de Señales de Circulación Ferroviaria, BOE-A-2017-556](https://www.boe.es/buscar/act.php?id=BOE-A-2017-556) |
| Distancia entre focos | 255 mm | El mismo |
| Altura del foco de abajo, señal alta | 2,50 m sobre el carril | El mismo |
| Altura del foco de abajo, señal baja | 0,381 m | El mismo |
| Orden de los focos: verde, rojo, blanco, azul, amarillo | — | El mismo |
| Poste al eje de la vía | 2,832 m | El mismo |
| Discos y rombos de velocidad | 900 mm | El mismo |
| Letreros, silbar, límite de maniobra, pantallas, piquete | — | Forma y colores, del catálogo; tamaño, aproximado |
| Poste de las señales bajas | 2,25 m | Elegida, para que quepan entre dos vías |
| Semáforos de brazo y señal mecánica de maniobras | — | Supuestas |

Los números y los nombres (`E'1`, `S1/2`, `M3`, `247/3`) son de ejemplo.

## Pendiente

- No se ha encontrado un plano de los semáforos de brazo españoles. El lado hacia el que apunta el brazo también es supuesto.
- Los números de los carteles están en la textura: para poner otros, el juego tendría que dibujarlos encima.
- No se ha probado en Unity.
