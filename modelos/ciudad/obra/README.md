# Obra y maquinaria

Máquinas de obra, grúas, material de vía apilado y todo lo que rodea a una obra. Sirve para enseñar que se está construyendo una línea, una estación o un barrio.

![Máquinas](renders/maquinas.jpg)

![Grúa torre, edificio en obras y apiladora](renders/grandes.jpg)

![Material](renders/material.jpg)

![Alrededor de la obra](renders/alrededor.jpg)

- El frente mira a +Z y el suelo está en la altura 0. Las ruedas son piezas aparte con su eje.
- Las máquinas usan `M_Pintura`: con `"pintura": true`, el juego les pone el color de cada empresa.
- **Animaciones:** `Excavar`, `Cargar`, `Volcar`, `Subir` y `Girar`. La ficha dice cuánto duran. En la grúa torre, mientras gira la pluma se mueve también el carro.
- **Articulaciones:** `Torreta` → `Pluma` → `Balancin` → `Cazo` en la excavadora; `Brazos` → `Cazo` en la pala. El juego también las puede mover por su cuenta.
- `Carga` (dumper) y `Contenedor` (apiladora) se pueden ocultar.
- La grúa torre necesita 36 m libres alrededor, por encima de 14 m de altura.
- Las vallas se repiten hacia el fondo: 3,5 m la de malla y 2 m las barreras de plástico.

## Modelos

Los números son triángulos.

| Modelo | Qué es | Planta | Alto | LOD0 | LOD1 | LOD2 |
|---|---|---|---|---|---|---|
| `Acopio_Carriles` | Carriles apilados | 18,15 × 2,0 m | 0,6 m | 1 240 | 336 | 228 |
| `Acopio_Traviesas_Hormigon` | Traviesas de hormigón apiladas | 2,7 × 2,66 m | 1,4 m | 2 196 | 660 | 340 |
| `Acopio_Traviesas_Madera` | Traviesas de madera apiladas | 2,7 × 2,66 m | 1,3 m | 3 120 | 912 | 472 |
| `Andamio` | Andamio de tres pisos | 0,98 × 5,05 m | 7,0 m | 1 632 | 276 | 84 |
| `Apiladora_Contenedores` | Apiladora de contenedores | 11,95 × 6,24 m | 7,6 m | 13 448 | 3 302 | 1 606 |
| `Aseo_Obra` | Aseo portátil | 1,16 × 1,16 m | 2,6 m | 352 | 124 | 90 |
| `Barrera_Plastico` | Barreras de plástico, 2 m | 2,0 × 0,48 m | 0,8 m | 236 | 120 | 120 |
| `Bobinas_Cable` | Bobinas de cable | 3,7 × 2,3 m | 1,9 m | 6 626 | 1 248 | 588 |
| `Bulldozer` | Bulldozer | 5,2 × 3,48 m | 3,2 m | 4 506 | 1 240 | 690 |
| `Carretilla_Elevadora` | Carretilla elevadora | 3,5 × 1,16 m | 2,3 m | 11 928 | 2 738 | 1 270 |
| `Cartel_Obra` | Cartel de promoción | 1,3 × 4,0 m | 3,8 m | 134 | 134 | 62 |
| `Caseta_Obra` | Caseta de obra | 3,2 × 6,1 m | 2,8 m | 2 548 | 766 | 592 |
| `Conos` | Conos | 0,63 × 2,58 m | 0,7 m | 996 | 420 | 276 |
| `Contenedor_Escombros` | Contenedor de escombros | 3,55 × 2,12 m | 1,4 m | 2 566 | 402 | 162 |
| `Dumper` | Dumper articulado | 9,6 × 2,96 m | 3,6 m | 17 198 | 3 780 | 1 824 |
| `Edificio_En_Obras` | Edificio en construcción | 12,3 × 15,2 m | 13,9 m | 8 408 | 3 156 | 1 404 |
| `Excavadora` | Excavadora de cadenas | 9,7 × 2,9 m | 4,5 m | 5 566 | 1 702 | 1 004 |
| `Generador` | Grupo electrógeno | 2,2 × 1,1 m | 1,6 m | 1 184 | 248 | 126 |
| `Grua_Movil` | Grúa móvil | 10,6 × 2,76 m | 3,3 m | 17 300 | 3 728 | 1 998 |
| `Grua_Torre` | Grúa torre | 47,8 × 4,8 m | 39,2 m | 9 344 | 3 226 | 1 508 |
| `Hormigonera_Pequena` | Hormigonera de obra | 1,05 × 1,0 m | 1,3 m | 1 950 | 800 | 436 |
| `Pala_Cargadora` | Pala cargadora | 7,35 × 2,84 m | 3,4 m | 12 412 | 2 818 | 1 514 |
| `Palet_Ladrillos` | Palé de ladrillos | 0,8 × 1,2 m | 1,0 m | 7 404 | 152 | 72 |
| `Palet_Sacos` | Palé de sacos de cemento | 0,82 × 1,2 m | 0,9 m | 2 628 | 1 304 | 60 |
| `Retroexcavadora` | Retroexcavadora mixta | 7,1 × 2,35 m | 3,2 m | 12 176 | 2 858 | 1 634 |
| `Rodillo` | Rodillo compactador | 5,2 × 2,36 m | 3,1 m | 7 418 | 1 786 | 998 |
| `Torre_Luz` | Torre de iluminación | 3,0 × 2,5 m | 7,6 m | 1 552 | 612 | 496 |
| `Tubos_Hormigon` | Tubos de hormigón | 6,2 × 3,3 m | 2,3 m | 7 944 | 1 368 | 504 |
| `Valla_Malla_Obra` | Valla de obra, 3,5 m | 3,74 × 0,7 m | 2,0 m | 792 | 252 | 80 |

## Qué es supuesto

- Pesos y medidas son los típicos de cada clase de máquina, no los de un modelo concreto.
- Los pistones se mueven con el brazo, pero no se alargan ni se acortan.

## Pendiente

- Sin interior de cerca en la cabina de la grúa móvil.
- Las cadenas no giran.
