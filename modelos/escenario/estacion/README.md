# Estación e infraestructura

Andenes por módulos, marquesinas, edificio de viajeros, mobiliario, cabina de enclavamiento, subestación eléctrica, puentes y túneles.

![Estación](renders/estacion.jpg)

![Edificio de viajeros](renders/edificio.jpg)

![Puente de celosía](renders/puente.jpg)

![Viaducto](renders/viaducto.jpg)

Más vistas: [andén](renders/anden.jpg), [enclavamiento](renders/enclavamiento.jpg), [subestación](renders/subestacion.jpg) y [túneles](renders/tunel.jpg).

## Modelos

Los números son triángulos.

| Modelo | Qué es | LOD0 | LOD1 | LOD2 |
|---|---|---|---|---|
| `Anden_6` | Andén lateral, 6 m | 44 | 44 | 40 |
| `Anden_Central_6` | Andén central, 6 m | 60 | 60 | 54 |
| `Anden_Central_Rampa` | Final de andén central, en rampa | 60 | 60 | 54 |
| `Anden_Rampa_Fin` | Final de andén lateral, en rampa, al otro extremo | 140 | 108 | 58 |
| `Anden_Rampa` | Final de andén lateral, en rampa | 140 | 108 | 58 |
| `Banco` | Banco | 356 | 228 | 104 |
| `Cabina_Enclavamiento` | Cabina de enclavamiento | 4 456 | 4 186 | 1 788 |
| `Cartel_Anden_1` | Cartel de vía 1 | 44 | 32 | 28 |
| `Cartel_Anden_2` | Cartel de vía 2 | 44 | 32 | 28 |
| `Cartel_Estacion` | Cartel con el nombre de la estación | 72 | 48 | 40 |
| `Edificio_Viajeros` | Edificio de viajeros | 9 060 | 7 738 | 3 646 |
| `Estribo_1` | Estribo de puente, vía única | 264 | 264 | 256 |
| `Estribo_2` | Estribo de puente, vía doble | 264 | 264 | 256 |
| `Farola_Anden` | Farola de andén | 770 | 480 | 274 |
| `Marquesina_6` | Marquesina de andén lateral, 6 m | 1 495 | 891 | 448 |
| `Marquesina_Central_6` | Marquesina de andén central, 6 m | 1 870 | 1 136 | 600 |
| `Panel_Horarios` | Panel de horarios y plano | 128 | 56 | 40 |
| `Papelera` | Papelera | 160 | 100 | 64 |
| `Paso_Superior` | Paso superior entre andenes | 4 522 | 3 091 | 1 324 |
| `Paso_Vias` | Paso de tablones entre andenes | 60 | 60 | 36 |
| `Pila_1` | Pila de puente, vía única | 68 | 68 | 60 |
| `Pila_2` | Pila de puente, vía doble | 68 | 68 | 60 |
| `Puente_Celosia_1` | Puente metálico de celosía, vía única | 7 128 | 2 984 | 884 |
| `Puente_Celosia_2` | Puente metálico de celosía, vía doble | 7 140 | 2 996 | 896 |
| `Reloj` | Reloj de andén | 352 | 236 | 170 |
| `Subestacion` | Subestación eléctrica | 14 468 | 6 887 | 2 742 |
| `Tunel_Boca_1` | Boca de túnel, vía única | 780 | 660 | 536 |
| `Tunel_Boca_2` | Boca de túnel, vía doble | 880 | 728 | 604 |
| `Tunel_Tramo_1` | Interior de túnel, vía única, 6 m | 454 | 254 | 110 |
| `Tunel_Tramo_2` | Interior de túnel, vía doble, 6 m | 426 | 234 | 110 |
| `Viaducto_1` | Arco de viaducto de piedra, vía única | 990 | 806 | 662 |
| `Viaducto_2` | Arco de viaducto de piedra, vía doble | 984 | 800 | 656 |

## Cómo se montan

- **Andenes**: módulos de 6 m que se repiten a lo largo de la vía, con un final en rampa a cada lado. Hay andén lateral (4,25 m de ancho) y central, para dos vías a 9 m. La marquesina se repite igual.
- **Edificio de viajeros**: su fachada queda justo detrás del andén lateral. Las agujas del reloj son piezas sueltas, para que marquen la hora del juego.
- **Mobiliario** (bancos, reloj, carteles, farolas): origen en su centro y a la altura del suelo. En un andén se ponen a +0,68 m.
- **Puentes y viaducto**: tienen un tablero a la altura del terreno (−0,70 m), así que **los módulos de vía siguen por encima sin cambiar nada**. El puente de celosía va sobre dos estribos, y con pilas entre medias se pueden encadenar varios. El viaducto son arcos de 12 m que se repiten, solo en recta.
- **Túneles**: dos bocas y, entre ellas, módulos interiores de 6 m que se repiten y se doblan como la vía.
- El terreno (el terraplén, la ladera del túnel) lo pone el juego.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Altura del andén | 0,68 m | Una de las alturas de norma en España (0,55, 0,68 y 0,76 m) |
| Borde del andén al eje de la vía | 1,75 m | [Instrucción de gálibos, BOE-A-2015-8765](https://www.boe.es/buscar/doc.php?id=BOE-A-2015-8765), cuadro 3.15: 1,745 m en recta |
| Piso del paso superior | 6,75 m | Supuesto, para que quepa la catenaria |
| Altura libre de puentes y túneles sobre el eje | más de 6,35 m | Supuesta, por lo mismo |
| Edificios, puentes, viaducto y subestación | — | Supuestos, con proporciones habituales y sin copiar ninguno real |

«Valderrío» es un nombre inventado.

## Qué comprueba `verificar.py`

La altura y el borde de los andenes, el gálibo en todas las vías de cada pieza, que el pantógrafo y el hilo caben en puentes y túneles, y que el tablero de los puentes queda a la cota del terreno.

## Pendiente

- Las puertas del edificio no se abren y por dentro está vacío.
- El paso superior no tiene ascensor.
- Los andenes en curva necesitan doblar el módulo como la vía; el borde es recto y entre cortes hay 6 m, así que en curvas cerradas se nota.
- No se ha probado en Unity.
