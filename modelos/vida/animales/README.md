# Animales

De granja, de monte, de compañía y pájaros.

![Granja](renders/granja.jpg)

![Monte y casa](renders/monte_y_casa.jpg)

![Aves](renders/aves.jpg)

- La cabeza mira a +Z y las patas tocan la altura 0. Sin animación, están quietos.
- `Andar` se repite sin salto. `Pastar` baja la cabeza, come y la vuelve a subir (8 s). Conviene que cada animal empiece en un momento distinto.
- Los pájaros tienen dos modelos: posado y `_Volando`, que aletea con `Volar`.
- `climas`, en la ficha, dice dónde encaja cada uno, igual que en la [naturaleza](../../naturaleza/README.md).

## Modelos

Los números son triángulos.

| Modelo | Qué es | Se mueve | Alto | LOD0 | LOD1 | LOD2 |
|---|---|---|---|---|---|---|
| `Aguila` | Águila | — | 0,5 m | 2 376 | 396 | 148 |
| `Aguila_Volando` | Águila, volando | `Volar` | 0,4 m | 1 264 | 284 | 140 |
| `Burro` | Burro | `Andar`, `Pastar` | 1,6 m | 5 450 | 652 | 274 |
| `Caballo` | Caballo castaño | `Andar`, `Pastar` | 2,0 m | 5 390 | 656 | 274 |
| `Caballo_Silla` | Caballo ensillado | `Andar`, `Pastar` | 2,0 m | 5 646 | 724 | 330 |
| `Caballo_Tordo` | Caballo gris | `Andar`, `Pastar` | 2,0 m | 5 390 | 656 | 274 |
| `Cabra_Blanca` | Cabra blanca | `Andar`, `Pastar` | 1,2 m | 5 610 | 634 | 314 |
| `Cabra` | Cabra | `Andar`, `Pastar` | 1,2 m | 5 890 | 650 | 314 |
| `Cabra_Montes` | Cabra montés | `Andar`, `Pastar` | 1,5 m | 6 170 | 666 | 314 |
| `Cerdo_Iberico` | Cerdo ibérico | `Andar`, `Pastar` | 0,8 m | 3 362 | 574 | 246 |
| `Cerdo` | Cerdo | `Andar`, `Pastar` | 0,8 m | 3 530 | 582 | 246 |
| `Cierva` | Cierva | `Andar`, `Pastar` | 1,7 m | 5 454 | 594 | 254 |
| `Ciervo` | Ciervo | `Andar`, `Pastar` | 2,3 m | 8 614 | 810 | 374 |
| `Ciguena` | Cigüeña | — | 1,2 m | 2 900 | 416 | 156 |
| `Ciguena_Volando` | Cigüeña, volando | `Volar` | 0,7 m | 1 788 | 304 | 148 |
| `Cordero` | Cordero | `Andar`, `Pastar` | 0,6 m | 4 690 | 574 | 254 |
| `Corzo` | Corzo | `Andar`, `Pastar` | 1,2 m | 6 222 | 674 | 334 |
| `Cuervo` | Cuervo | — | 0,3 m | 2 456 | 396 | 148 |
| `Cuervo_Volando` | Cuervo, volando | `Volar` | 0,2 m | 1 344 | 284 | 140 |
| `Gallina` | Gallina | — | 0,4 m | 2 724 | 442 | 192 |
| `Gallo` | Gallo | — | 0,6 m | 4 088 | 526 | 252 |
| `Gato` | Gato | `Andar` | 0,5 m | 4 278 | 562 | 246 |
| `Gaviota` | Gaviota | — | 0,4 m | 2 456 | 396 | 148 |
| `Gaviota_Volando` | Gaviota, volando | `Volar` | 0,2 m | 1 344 | 284 | 140 |
| `Jabali` | Jabalí | `Andar`, `Pastar` | 0,8 m | 4 270 | 634 | 306 |
| `Oveja_Cara_Negra` | Oveja de cara negra | `Andar`, `Pastar` | 0,9 m | 4 382 | 574 | 254 |
| `Oveja` | Oveja | `Andar`, `Pastar` | 0,9 m | 4 382 | 574 | 254 |
| `Paloma` | Paloma | — | 0,2 m | 2 414 | 396 | 148 |
| `Paloma_Volando` | Paloma, volando | `Volar` | 0,2 m | 1 302 | 284 | 140 |
| `Pato` | Pato azulón | — | 0,4 m | 2 584 | 406 | 156 |
| `Pato_Volando` | Pato azulón, volando | `Volar` | 0,3 m | 1 472 | 294 | 148 |
| `Perro` | Perro pastor | `Andar` | 0,8 m | 4 662 | 588 | 266 |
| `Perro_Labrador` | Perro claro | `Andar` | 0,7 m | 4 450 | 568 | 246 |
| `Reno` | Reno | `Andar`, `Pastar` | 2,4 m | 8 838 | 836 | 394 |
| `Ternero` | Ternero | `Andar`, `Pastar` | 1,0 m | 4 562 | 620 | 254 |
| `Toro` | Toro | `Andar`, `Pastar` | 1,7 m | 5 210 | 684 | 294 |
| `Vaca_Asturiana` | Vaca castaña de montaña | `Andar`, `Pastar` | 1,7 m | 5 674 | 740 | 314 |
| `Vaca_Frisona` | Vaca frisona | `Andar`, `Pastar` | 1,7 m | 5 674 | 740 | 314 |
| `Vaca_Parda` | Vaca parda alpina | `Andar`, `Pastar` | 1,7 m | 5 730 | 772 | 334 |

## Qué es supuesto

Tamaños y colores habituales de cada especie, puestos a ojo.

## Pendiente

- Correr, tumbarse y nadar.
