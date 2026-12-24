# Granja, riego y energía del campo

Lo que se ve al lado de la vía en el campo: establos, silos, invernaderos, bodega, aperos, riego y placas solares.

![Edificios y silos](renders/edificios.jpg)

![Cultivo y riego](renders/cultivo.jpg)

![Energía](renders/energia.jpg)

![Aperos](renders/aperos.jpg)

- El frente mira a +Z y el suelo está en la altura 0.
- **Animaciones** (LOD0): `Regar` (pivote y aspersor), `Girar` (molino de bombear agua), `Volcar` (remolque) y `Seguir` (seguidor solar).
- **Pivote de riego:** mide 60 m y da una vuelta en 120 s. Riega un círculo que tiene que quedar libre; dentro se plantan los cultivos de [`naturaleza/plantas`](../../naturaleza/plantas/README.md).
- **Aperos:** el enganche queda delante (+Z). `Arado` y `Sembradora` van colgados del `Tractor`; los demás se arrastran.
- **Animales y personas** no van incluidos: se ponen los de [`modelos/vida`](../../vida/README.md).
- `Silos_Grano`, `Bodega` y `Planta_Biogas` pueden ser origen o destino de carga, como las industrias.

## Modelos

Los números son triángulos.

| Modelo | Qué es | Planta | Alto | LOD0 | LOD1 | LOD2 |
|---|---|---|---|---|---|---|
| `Abrevadero` | Abrevadero de piedra | 3,7 × 1 m | 1,1 m | 162 | 72 | 66 |
| `Aerobomba` | Molino de bombear agua | 6 × 4,7 m | 10,7 m | 3 106 | 1 818 | 502 |
| `Arado` | Arado de vertedera | 2,8 × 3,6 m | 1,5 m | 616 | 424 | 376 |
| `Aspersor` | Aspersor | 2,15 × 1,1 m | 1,4 m | 352 | 138 | 108 |
| `Balsa_Riego` | Balsa de riego | 43,6 × 35,6 m | 3,5 m | 1 862 | 878 | 486 |
| `Barricas` | Barricas apiladas | 4,4 × 1,2 m | 1,9 m | 20 910 | 3 804 | 1 374 |
| `Bodega` | Bodega | 28 × 20,6 m | 12,5 m | 29 280 | 4 684 | 1 476 |
| `Bolas_Silo` | Bolas de forraje plastificadas | 4,2 × 2,7 m | 2,4 m | 7 508 | 1 552 | 968 |
| `Cobertizo_Aperos` | Nave de aperos | 21 × 11,4 m | 6,2 m | 5 040 | 1 372 | 768 |
| `Colmenas` | Colmenas | 5,6 × 0,8 m | 1,2 m | 1 296 | 360 | 360 |
| `Cuadra` | Cuadra de caballos | 19,2 × 8,2 m | 5,1 m | 10 720 | 952 | 646 |
| `Cuba_Purin` | Cuba de abono | 2,6 × 7,3 m | 2,6 m | 6 826 | 1 678 | 858 |
| `Empacadora` | Empacadora de pacas redondas | 2,8 × 4,7 m | 2,4 m | 6 696 | 1 630 | 728 |
| `Espantapajaros` | Espantapájaros | 1,9 × 0,7 m | 1,9 m | 1 410 | 814 | 282 |
| `Establo` | Establo de vacas | 24,8 × 36 m | 8,0 m | 21 958 | 5 430 | 1 598 |
| `Gallinero` | Gallinero con corral | 6,2 × 7,4 m | 3,0 m | 4 190 | 1 416 | 560 |
| `Huerta` | Huerta | 10 × 16 m | 2,1 m | 12 580 | 4 132 | 1 070 |
| `Invernadero_Cristal` | Vivero de cristal | 13,2 × 18,5 m | 4,8 m | 23 270 | 5 918 | 1 262 |
| `Invernadero_Tunel` | Invernadero de túnel | 8,2 × 24 m | 3,4 m | 12 925 | 2 833 | 702 |
| `Pivote_Riego` | Riego de pivote, 60 m | 5,2 × 62,2 m | 4,3 m | 10 312 | 3 000 | 1 476 |
| `Placas_Solares` | Placas solares, 10 m | 10,2 × 3,3 m | 2,4 m | 3 880 | 520 | 172 |
| `Planta_Biogas` | Planta de biogás | 32,6 × 19,6 m | 8,5 m | 6 096 | 1 128 | 314 |
| `Remolque_Agricola` | Remolque de grano | 2,6 × 7,6 m | 2,4 m | 10 326 | 2 128 | 912 |
| `Seguidor_Solar` | Seguidor solar | 9,2 × 9,2 m | 6,0 m | 4 402 | 702 | 232 |
| `Sembradora` | Sembradora | 3,6 × 1,75 m | 1,7 m | 3 000 | 756 | 378 |
| `Silo_Pienso` | Silo de pienso | 3,2 × 4,2 m | 7,3 m | 3 562 | 479 | 136 |
| `Silo_Torre` | Silo de forraje | 6,4 × 7,05 m | 18,4 m | 7 936 | 837 | 160 |
| `Silos_Grano` | Silos de grano con elevador | 25,8 × 8,7 m | 15,8 m | 19 540 | 2 419 | 608 |
| `Subestacion` | Subestación eléctrica | 26,4 × 20,4 m | 9,5 m | 38 160 | 9 524 | 2 614 |

## Qué es supuesto

- Medidas típicas de cada tipo de instalación, sin marcas.
- Las ruedas del pivote no giran: a la velocidad real casi no se notaría.

## Pendiente

- Agua que sale del pivote y del aspersor: es un efecto del juego, no del modelo.
