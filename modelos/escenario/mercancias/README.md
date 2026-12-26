# Playa de maniobras y mercancías

Cargaderos para todo lo que transportan los vagones, muelles, grúas, báscula, gálibo, calces y alumbrado.

![Playa de vías con un tren formado](renders/conjunto.jpg)

La playa de la imagen está montada solo con piezas de este repositorio: tres desvíos y una curva que cierran sin ajustes, el silo, el cargadero de carbón y un tren de nueve vagones con la 333.3.

![Contenedores](renders/contenedores.jpg)

![Nave de colada de arrabio](renders/arrabio.jpg)

![Silo de cereal](renders/grano.jpg)

![Muelle cubierto](renders/nave.jpg)

Más vistas en [`renders/`](renders).

## Modelos

Los números son triángulos.

| Modelo | Qué es | LOD0 | LOD1 | LOD2 |
|---|---|---|---|---|
| `Bascula` | Báscula de vagones | 1 068 | 921 | 552 |
| `Calce_Mano` | Calce de mano | 156 | 100 | 84 |
| `Cargadero_Arrabio` | Nave de colada de arrabio | 7 613 | 5 194 | 2 158 |
| `Cargadero_Carbon` | Cargadero de carbón, balasto y mineral | 5 880 | 3 694 | 1 614 |
| `Cargadero_Cisternas` | Cargadero de cisternas | 3 108 | 1 974 | 920 |
| `Caseta_Maniobras` | Caseta de maniobras | 1 100 | 947 | 392 |
| `Deposito_Combustible` | Depósito de combustible | 4 536 | 3 020 | 848 |
| `Descarrilador` | Calce descarrilador | 208 | 160 | 136 |
| `Farola_Playa` | Farola de playa de vías | 592 | 346 | 200 |
| `Foso_Descarga` | Foso de descarga | 112 | 112 | 88 |
| `Galibo_Carga` | Gálibo de carga | 1 204 | 648 | 244 |
| `Grua_Pinza` | Grúa de pinza | 1 524 | 978 | 638 |
| `Grua_Portico` | Grúa pórtico de contenedores | 4 424 | 2 814 | 1 312 |
| `Grua_Via` | Camino de rodadura de la grúa pórtico, 6 m | 122 | 62 | 30 |
| `Monton_Balasto` | Montón de balasto | 1 066 | 706 | 470 |
| `Monton_Carbon` | Montón de carbón | 1 232 | 803 | 568 |
| `Monton_Mineral` | Montón de mineral de hierro | 1 144 | 762 | 523 |
| `Muelle_6` | Muelle de carga, 6 m | 226 | 82 | 42 |
| `Muelle_Rampa` | Rampa de acceso al muelle | 138 | 102 | 38 |
| `Nave_Mercancias` | Muelle cubierto de mercancías | 3 556 | 3 044 | 1 812 |
| `Pila_Chatarra` | Montón de chatarra | 2 942 | 1 162 | 240 |
| `Pila_Troncos` | Pila de troncos | 2 648 | 1 724 | 996 |
| `Puente_Grua` | Nave abierta con puente grúa | 7 218 | 4 096 | 2 328 |
| `Rampa_Automoviles` | Rampa de automóviles de dos alturas | 1 768 | 1 120 | 412 |
| `Rampa_Testera` | Rampa de testero para vehículos | 480 | 340 | 244 |
| `Silo_Cemento` | Silos de cemento y cenizas | 10 316 | 6 296 | 1 900 |
| `Silo_Grano` | Silo de cereal y abono | 11 576 | 7 620 | 2 384 |
| `Torre_Alumbrado` | Torre de alumbrado | 4 006 | 2 534 | 712 |

## Qué carga cada uno

| Mercancía | Dónde | Vagones |
|---|---|---|
| `carbon`, `balasto`, `mineral` | `Cargadero_Carbon` | TT4, T3, Fans-x |
| `arrabio` | `Cargadero_Arrabio` | Torpedo |
| `grano`, `abono` | `Silo_Grano` | TT5, TT8 |
| `cemento`, `ceniza` | `Silo_Cemento` | TTC9 |
| `combustible` | `Cargadero_Cisternas` | RR92 |
| `contenedores` | `Grua_Portico` | MMC3 |
| `bobinas`, `acero` | `Puente_Grua` | MMB, JJ5, MM2, M1 |
| `madera`, `chatarra` | `Grua_Pinza` | X7, X8, XX, Snps 719 |
| `paletizada`, `paqueteria`, `fruta` | `Nave_Mercancias`, `Muelle_6` | JJ2, J-300.000, DV, Ibbs |
| `vehiculos_militares` | `Rampa_Testera`, `Muelle_6` | PMM, MM1 |
| `automoviles` | `Rampa_Automoviles` | MA5 |
| Descarga de tolvas | `Foso_Descarga` | TT4, TT5, TT8, T3 |

## Piezas que se mueven

| Modelo | Animaciones |
|---|---|
| `Cargadero_Carbon` | `Compuerta_abrir` |
| `Cargadero_Arrabio` | `Canal_bascular`: el canal se inclina hacia la boca del torpedo. El material `M_Colada`, el del metal fundido, brilla siempre |
| `Silo_Grano` | `Tubo_bajar`, hasta 10 cm de la boca del vagón |
| `Silo_Cemento` | `Manga_bajar` |
| `Cargadero_Cisternas` | `Brazo_girar` y `Pasarela_bajar` |
| `Grua_Portico` | `Portico_mover`, `Carro_mover`, `Agarre_bajar` |
| `Puente_Grua` | `Puente_mover`, `Carro_mover`, `Gancho_bajar` |
| `Grua_Pinza` | `Grua_girar` |
| `Nave_Mercancias` | `Puertas_abrir` |
| `Rampa_Testera` | `Planchas_poner` |
| `Rampa_Automoviles` | `Tablero_subir`, del piso de abajo al de arriba |
| `Descarrilador` | `Quitar` |

En las grúas, las piezas cuelgan unas de otras (`Portico` → `Carro` → `Agarre`), así que el juego puede moverlas por su cuenta a cualquier punto. `Cables` se estira cambiando su escala vertical. El contenedor que se lleva se cuelga del nodo `Carga`.

## Colocación

- Todos van en el lado derecho de su vía salvo la rampa de testero y la de automóviles, que van al final.
- `Cargadero_Carbon`, `Cargadero_Arrabio`, `Silo_Cemento`, `Grua_Portico`, `Puente_Grua` y `Galibo_Carga` tienen pilares al otro lado, entre 2,75 y 3,60 m del eje. La vía de la izquierda tiene que quedar a 9 m, no a 4,50.
- Los que cargan por arriba no valen en una vía con catenaria. En la realidad pasa lo mismo.

## Medidas

Las alturas y las bocas salen de los vagones que ya existen. El resto (forma y tamaño de los edificios, las grúas y los silos) es **supuesto**, con proporciones habituales y sin copiar ninguno real.

| Medida | Valor | Origen |
|---|---|---|
| Altura del muelle | 1,20 m | Piso de los vagones: entre 1,20 y 1,375 m |
| Borde del muelle | 1,75 m del eje | Distancia de norma a un andén de 0,76 m: [instrucción de gálibos](https://www.boe.es/buscar/doc.php?id=BOE-A-2015-8765), cuadro 3.15 |
| Boca del silo, la manga y el brazo | a menos de 15 cm de la tapa del vagón | Medida en los `.glb` de TT5, TT8, TTC9 y RR92 |
| Agarre de contenedores | 3,80 m | Vagón MMC3 (1,21 m) más un contenedor (2,59 m) |
| Rampa de automóviles | 1,22 y 2,81 m | Pisos del MA5 |

`verificar.py` comprueba todo esto con los vagones de verdad, y que en reposo nada entra en el gálibo de la vía.

## Pendiente

- Al soltar la carga no se ve caer el grano o el carbón: es un efecto que se hace en Unity.
- La grúa de pinza solo gira; abrir la pinza y mover la pluma lo tendría que hacer el juego.
- No se ha probado en Unity.
