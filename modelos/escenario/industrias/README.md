# Industrias

De dónde sale y a dónde va cada mercancía. Con estas 19 industrias y un puerto, todos los vagones de mercancías tienen un origen y un destino. Cada una es un solo modelo que se pone a la derecha de su vía.

![Central térmica](renders/central_termica.jpg)

| | |
|---|---|
| ![Mina](renders/mina_carbon.jpg) Mina de carbón | ![Alto horno](renders/alto_horno.jpg) Alto horno |
| ![Acería](renders/aceria.jpg) Acería: el tren entra en la nave | ![Chatarrería](renders/chatarreria.jpg) Chatarrería |
| ![Mina de hierro](renders/mina_hierro.jpg) Mina de hierro | |
| ![Cantera](renders/cantera.jpg) Cantera | ![Cementera](renders/cementera.jpg) Cementera |
| ![Parque de madera](renders/parque_madera.jpg) Parque de madera | ![Aserradero](renders/aserradero.jpg) Aserradero |
| ![Refinería](renders/refineria.jpg) Refinería | ![Parque de combustible](renders/parque_combustible.jpg) Parque de combustible |
| ![Cooperativa](renders/cooperativa.jpg) Cooperativa | ![Harinera](renders/harinera.jpg) Harinera |
| ![Abono](renders/fabrica_abono.jpg) Fábrica de abono | ![Automóviles](renders/fabrica_automoviles.jpg) Fábrica de automóviles |
| ![Centro logístico](renders/centro_logistico.jpg) Centro logístico | ![Obra](renders/obra.jpg) Edificio en obras |
| ![Cuartel](renders/cuartel.jpg) Cuartel | ![Puerto](renders/puerto.jpg) Puerto |

## Qué va de un sitio a otro

| Mercancía | Sale de | Llega a |
|---|---|---|
| Carbón | Mina de carbón | Acería y laminación, Alto horno, Fábrica de cemento, Central térmica de carbón |
| Mineral de hierro | Mina de hierro a cielo abierto | Alto horno |
| Arrabio | Alto horno | Acería y laminación |
| Fruta | Cooperativa agrícola | Centro logístico |
| Grano | Cooperativa agrícola | Fábrica de harinas |
| Abono | Fábrica de abono | Cooperativa agrícola |
| Madera | Parque de madera | Aserradero |
| Chatarra | Chatarrería y desguace | Acería y laminación |
| Balasto | Cantera y planta de áridos | Alto horno, Edificio en obras |
| Cemento | Fábrica de cemento | Grúa de contenedores de puerto, Edificio en obras |
| Ceniza | Central térmica de carbón | Fábrica de cemento |
| Combustible | Refinería | Parque de combustible |
| Paquetería | Centro logístico | Centro logístico |
| Acero | Acería y laminación | Fábrica de automóviles, Grúa de contenedores de puerto, Edificio en obras |
| Bobinas de acero | Acería y laminación | Fábrica de automóviles, Grúa de contenedores de puerto |
| Mercancía en palés | Aserradero, Grúa de contenedores de puerto, Fábrica de harinas | Centro logístico, Fábrica de automóviles, Edificio en obras |
| Automóviles | Fábrica de automóviles, Grúa de contenedores de puerto | Grúa de contenedores de puerto |
| Contenedores | Grúa de contenedores de puerto | Centro logístico, Grúa de contenedores de puerto |
| Vehículos militares | Cuartel | Cuartel |

La paquetería va de un centro logístico a otro; los vehículos militares, de un cuartel a otro. El puerto recibe lo que se exporta y entrega lo que llega en barco.

## Cómo se usan

- El origen está en el eje de la vía, como en los cargaderos. `huella_m` dice el suelo que ocupa cada una.
- `puntos`, en la ficha, dice qué se carga o descarga en cada sitio. Cada punto es un nodo vacío del modelo (`Carga`, `Carga_2`…).
- El arrabio del alto horno y la fruta de la cooperativa se cargan en un edificio aparte, `Cargadero_Arrabio` y `Nave_Mercancias`, que se pone en la misma vía, a continuación.
- Las minas, la cantera, la cementera, la cooperativa, la central, la refinería y la fábrica de abono cargan solas, desde una boca sobre la vía. Las demás llevan un muelle o necesitan la grúa que dice su ficha.
- Las bocas están entre 5,05 y 5,5 m de altura: **no valen en vías con catenaria**.
- `Humo`, `Vapor` y `Llama` son nodos para el humo de las chimeneas, la nube de las torres y la antorcha.
- `Torre_Refrigeracion` va suelta, junto a la central. `Muelle_Puerto` se repite cada 24 m y encima va `Grua_Puerto`.

## Modelos

Los números son triángulos.

| Modelo | Qué es | LOD0 | LOD1 | LOD2 |
|---|---|---|---|---|
| `Aceria` | Acería y laminación | 23 814 | 14 055 | 4 195 |
| `Alto_Horno` | Alto horno | 27 262 | 13 047 | 3 826 |
| `Aserradero` | Aserradero | 17 854 | 6 629 | 1 764 |
| `Cantera` | Cantera y planta de áridos | 11 969 | 7 697 | 3 668 |
| `Cementera` | Fábrica de cemento | 27 680 | 14 121 | 4 565 |
| `Central_Termica` | Central térmica de carbón | 28 651 | 17 449 | 5 225 |
| `Centro_Logistico` | Centro logístico | 7 716 | 6 521 | 2 282 |
| `Chatarreria` | Chatarrería y desguace | 9 539 | 3 455 | 1 647 |
| `Cooperativa` | Cooperativa agrícola | 17 546 | 9 126 | 2 954 |
| `Cuartel` | Cuartel | 8 604 | 7 002 | 1 548 |
| `Fabrica_Abono` | Fábrica de abono | 31 946 | 12 112 | 3 450 |
| `Fabrica_Automoviles` | Fábrica de automóviles | 15 742 | 10 910 | 3 210 |
| `Grua_Puerto` | Grúa de contenedores de puerto | 6 654 | 3 446 | 2 212 |
| `Harinera` | Fábrica de harinas | 25 490 | 16 486 | 4 980 |
| `Mina_Carbon` | Mina de carbón | 17 064 | 12 587 | 3 832 |
| `Mina_Hierro` | Mina de hierro a cielo abierto: la planta de la cantera, con otros colores | 11 969 | 7 697 | 3 668 |
| `Muelle_Puerto` | Muelle de puerto, 24 m | 978 | 650 | 380 |
| `Obra` | Edificio en obras | 15 377 | 8 807 | 4 330 |
| `Parque_Combustible` | Parque de combustible | 13 356 | 5 512 | 1 162 |
| `Parque_Madera` | Parque de madera | 16 866 | 4 021 | 572 |
| `Refineria` | Refinería | 69 842 | 21 810 | 5 572 |
| `Torre_Refrigeracion` | Torre de refrigeración | 12 126 | 5 010 | 1 460 |

## Qué es supuesto

Son tipos de fábrica, no instalaciones concretas: formas y medidas habituales, puestas a ojo y algo más compactas que las de verdad para que quepan en el juego. Los nombres de las cadenas (qué necesita cada industria) están simplificados.

## Pendiente

- Probarlas en Unity.
- `datos/construcciones.json` (los edificios que ofrece el prototipo) todavía no las incluye.
