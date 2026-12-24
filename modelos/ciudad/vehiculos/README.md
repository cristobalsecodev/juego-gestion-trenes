# Vehículos

Los coches, camiones, autobuses y máquinas que se ven hoy por la calle. Son diseños propios: se reconoce el **tipo** (un compacto, un todocamino, una berlina), pero no llevan marca, nombre ni logotipo, y no copian un modelo concreto.

![Turismos](renders/turismos.jpg)

![Grandes](renders/grandes.jpg)

- El morro mira a +Z y las ruedas tocan la altura 0. Sobre la calzada hay que subirlos 0,06 m.
- Las ruedas son piezas aparte, con el giro en su eje: `Rueda_DD` y `Rueda_DI` (delante, derecha e izquierda), `Rueda_TD` y `Rueda_TI` (detrás).
- La carrocería usa `M_Pintura`. Con `"pintura": true` en la ficha, el juego puede ponerle el color que quiera, y así la calle no parece repetida.
- De cerca (LOD0), los turismos y las furgonetas tienen interior y los cristales son transparentes.
- `Camion_Volquete` levanta la caja (`Caja_subir`) y la cosechadora gira el molinete (`Molinete_girar`).
- Las ruedas no tienen animación: las gira el juego según la velocidad.

## Modelos

Los números son triángulos.

| Modelo | Qué es | Planta | Alto | LOD0 | LOD1 | LOD2 |
|---|---|---|---|---|---|---|
| `Ambulancia` | Ambulancia | 5,9 × 2,02 m | 2,7 m | 17 906 | 3 072 | 1 310 |
| `Autobus` | Autobús urbano | 12,0 × 2,54 m | 3,3 m | 7 418 | 2 522 | 1 146 |
| `Autocar` | Autocar | 13,0 × 2,54 m | 3,8 m | 7 362 | 2 466 | 1 142 |
| `Berlina` | Berlina | 4,76 × 1,84 m | 1,4 m | 18 400 | 3 006 | 1 246 |
| `Camion_Bomberos` | Camión de bomberos | 8,2 × 2,5 m | 3,4 m | 8 210 | 2 760 | 1 144 |
| `Camion_Reparto` | Camión de reparto | 8,4 × 2,5 m | 3,5 m | 7 320 | 2 364 | 1 092 |
| `Camion_Trailer` | Tráiler | 16,5 × 2,55 m | 4,0 m | 17 402 | 5 168 | 2 266 |
| `Camion_Volquete` | Camión volquete | 8,9 × 2,52 m | 3,0 m | 10 854 | 3 480 | 1 570 |
| `Camioneta` | Camioneta de caja abierta | 5,33 × 1,9 m | 1,8 m | 18 972 | 3 154 | 1 322 |
| `Clasico` | Utilitario de los sesenta | 3,3 × 1,38 m | 1,4 m | 12 426 | 2 146 | 1 142 |
| `Comercial` | Comercial ligero | 4,4 × 1,85 m | 1,9 m | 18 010 | 2 896 | 1 288 |
| `Compacto` | Compacto | 4,29 × 1,79 m | 1,5 m | 18 084 | 2 988 | 1 268 |
| `Cosechadora` | Cosechadora | 9,4 × 6,1 m | 4,0 m | 7 252 | 2 440 | 1 228 |
| `Deportivo` | Deportivo | 4,52 × 1,86 m | 1,3 m | 18 100 | 2 862 | 1 212 |
| `Electrico` | Berlina eléctrica | 4,7 × 1,85 m | 1,4 m | 18 006 | 2 844 | 1 236 |
| `Familiar` | Familiar | 4,69 × 1,83 m | 1,5 m | 18 088 | 2 910 | 1 310 |
| `Furgoneta` | Furgoneta de reparto | 5,9 × 2,02 m | 2,6 m | 17 398 | 2 872 | 1 198 |
| `Hormigonera` | Hormigonera | 9,6 × 2,5 m | 3,5 m | 11 474 | 3 869 | 1 716 |
| `Moto` | Moto | 2,05 × 0,8 m | 1,1 m | 1 454 | 993 | 518 |
| `Policia` | Coche de policía | 4,86 × 1,94 m | 1,9 m | 19 336 | 3 368 | 1 418 |
| `Taxi` | Taxi | 4,69 × 1,83 m | 1,6 m | 18 224 | 2 950 | 1 338 |
| `Todocamino_Grande` | Todocamino grande | 4,86 × 1,94 m | 1,8 m | 18 976 | 3 248 | 1 370 |
| `Todocamino` | Todocamino compacto | 4,46 × 1,84 m | 1,7 m | 18 718 | 3 102 | 1 350 |
| `Todoterreno` | Todoterreno | 4,86 × 1,95 m | 2,0 m | 18 806 | 3 138 | 1 405 |
| `Tractor` | Tractor | 4,2 × 2,4 m | 2,8 m | 3 536 | 1 292 | 876 |
| `Urbano` | Coche pequeño de ciudad | 3,57 × 1,63 m | 1,5 m | 17 278 | 2 716 | 1 216 |
| `Utilitario` | Utilitario | 4,06 × 1,75 m | 1,5 m | 17 584 | 2 832 | 1 268 |

## Qué es supuesto

- Largo, ancho, masa y plazas son los habituales de cada tipo, no los de un vehículo real.
- Las matrículas son inventadas.

## Pendiente

- La cuba de la hormigonera no gira.
- Los vehículos grandes no tienen interior: sus cristales son oscuros.
