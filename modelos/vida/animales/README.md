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
| `Aguila` | Águila | — | 0,5 m | 588 | 396 | 148 |
| `Aguila_Volando` | Águila, volando | `Volar` | 0,4 m | 420 | 284 | 140 |
| `Burro` | Burro | `Andar`, `Pastar` | 1,6 m | 1 142 | 652 | 274 |
| `Caballo` | Caballo castaño | `Andar`, `Pastar` | 2,0 m | 1 144 | 656 | 274 |
| `Caballo_Silla` | Caballo ensillado | `Andar`, `Pastar` | 2,0 m | 1 230 | 724 | 330 |
| `Caballo_Tordo` | Caballo gris | `Andar`, `Pastar` | 2,0 m | 1 144 | 656 | 274 |
| `Cabra_Blanca` | Cabra blanca | `Andar`, `Pastar` | 1,2 m | 1 106 | 634 | 314 |
| `Cabra` | Cabra | `Andar`, `Pastar` | 1,2 m | 1 130 | 650 | 314 |
| `Cabra_Montes` | Cabra montés | `Andar`, `Pastar` | 1,5 m | 1 154 | 666 | 314 |
| `Cerdo_Iberico` | Cerdo ibérico | `Andar`, `Pastar` | 0,8 m | 1 010 | 574 | 246 |
| `Cerdo` | Cerdo | `Andar`, `Pastar` | 0,8 m | 1 024 | 582 | 246 |
| `Cierva` | Cierva | `Andar`, `Pastar` | 1,7 m | 1 046 | 594 | 254 |
| `Ciervo` | Ciervo | `Andar`, `Pastar` | 2,3 m | 1 390 | 810 | 374 |
| `Ciguena` | Cigüeña | — | 1,2 m | 620 | 416 | 156 |
| `Ciguena_Volando` | Cigüeña, volando | `Volar` | 0,7 m | 452 | 304 | 148 |
| `Cordero` | Cordero | `Andar`, `Pastar` | 0,6 m | 1 010 | 574 | 254 |
| `Corzo` | Corzo | `Andar`, `Pastar` | 1,2 m | 1 176 | 674 | 334 |
| `Cuervo` | Cuervo | — | 0,3 m | 588 | 396 | 148 |
| `Cuervo_Volando` | Cuervo, volando | `Volar` | 0,2 m | 420 | 284 | 140 |
| `Gallina` | Gallina | — | 0,4 m | 648 | 442 | 192 |
| `Gallo` | Gallo | — | 0,6 m | 780 | 526 | 252 |
| `Gato` | Gato | `Andar` | 0,5 m | 992 | 562 | 246 |
| `Gaviota` | Gaviota | — | 0,4 m | 588 | 396 | 148 |
| `Gaviota_Volando` | Gaviota, volando | `Volar` | 0,2 m | 420 | 284 | 140 |
| `Jabali` | Jabalí | `Andar`, `Pastar` | 0,8 m | 1 094 | 634 | 306 |
| `Oveja_Cara_Negra` | Oveja de cara negra | `Andar`, `Pastar` | 0,9 m | 1 010 | 574 | 254 |
| `Oveja` | Oveja | `Andar`, `Pastar` | 0,9 m | 1 010 | 574 | 254 |
| `Paloma` | Paloma | — | 0,2 m | 588 | 396 | 148 |
| `Paloma_Volando` | Paloma, volando | `Volar` | 0,2 m | 420 | 284 | 140 |
| `Pato` | Pato azulón | — | 0,4 m | 604 | 406 | 156 |
| `Pato_Volando` | Pato azulón, volando | `Volar` | 0,3 m | 436 | 294 | 148 |
| `Perro` | Perro pastor | `Andar` | 0,8 m | 1 040 | 588 | 266 |
| `Perro_Labrador` | Perro claro | `Andar` | 0,7 m | 1 002 | 568 | 246 |
| `Reno` | Reno | `Andar`, `Pastar` | 2,4 m | 1 434 | 836 | 394 |
| `Ternero` | Ternero | `Andar`, `Pastar` | 1,0 m | 1 090 | 620 | 254 |
| `Toro` | Toro | `Andar`, `Pastar` | 1,7 m | 1 192 | 684 | 294 |
| `Vaca_Asturiana` | Vaca castaña de montaña | `Andar`, `Pastar` | 1,7 m | 1 388 | 740 | 314 |
| `Vaca_Frisona` | Vaca frisona | `Andar`, `Pastar` | 1,7 m | 1 388 | 740 | 314 |
| `Vaca_Parda` | Vaca parda alpina | `Andar`, `Pastar` | 1,7 m | 1 444 | 772 | 334 |

## Qué es supuesto

Tamaños y colores habituales de cada especie, puestos a ojo.

## Pendiente

- Correr, tumbarse y nadar.
