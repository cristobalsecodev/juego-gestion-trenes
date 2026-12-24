# Calles y carreteras

Tramos que se repiten y se doblan, cruces que encajan con ellos y lo que va al lado: semáforos, señales y quitamiedos.

![Tramos](renders/tramos.jpg)

![Cruces](renders/cruces.jpg)

![Señales](renders/senales.jpg)

- **Encajan como las vías.** Cada pieza dice en `conexiones` dónde acaba, hacia dónde mira y qué `seccion` tiene. Solo se unen dos bocas de la misma sección.
- Los tramos miden 12 m, avanzan hacia +Z y se doblan a lo largo de cualquier curva, también cuesta arriba. Los cruces tienen el origen en el centro.
- La calzada queda a 0,06 m del suelo y la acera a 0,20 m.
- La pintura está recortada en el asfalto, a su misma altura: así no parpadea de lejos.
- Se circula por la derecha.
- Las señales y los semáforos miran a quien llega avanzando hacia +Z. Las luces del semáforo (`Rojo`, `Amarillo`, `Verde`, `Peaton_Rojo`, `Peaton_Verde`) se encienden cambiando el material.

| `seccion` | Calzada | Ancho total | Piezas |
|---|---|---|---|
| `calle` | 7 m | 13 m | `Calle`, `Calle_Paso_Cebra`, cruces, esquina, rotonda y final con vuelta |
| `calle_aparcamiento` | 11,4 m | 17,4 m | `Calle_Aparcamiento` |
| `avenida` | 17,2 m, con mediana | 28,4 m | `Avenida`, `Avenida_Cruce`, `Avenida_Calle` |
| `pueblo` | 5,5 m, adoquín | 8 m | `Calle_Pueblo` |
| `carretera` | 9 m, con arcenes | 10,8 m | `Carretera`, cruces y rotonda |
| `autovia` | 24,8 m, con barrera | 26,8 m | `Autovia` |
| `camino` | 3,4 m | 4,6 m | `Camino_Tierra` |

`Paso_Calle_Carretera`, `Paso_Calle_Aparcamiento` y `Paso_Autovia_Carretera` unen dos secciones distintas.

## Modelos

Los números son triángulos.

| Modelo | Qué es | Planta | Alto | LOD0 | LOD1 | LOD2 |
|---|---|---|---|---|---|---|
| `Autovia` | Autovía de cuatro carriles con barrera central | 26,8 m | 0,9 m | 544 | 306 | 190 |
| `Avenida_Calle` | Cruce de avenida y calle | 48 m | 0,2 m | 714 | 606 | 570 |
| `Avenida_Cruce` | Cruce de avenidas | 48 m | 0,2 m | 886 | 778 | 742 |
| `Avenida` | Avenida de cuatro carriles, mediana y carril bici | 28,4 m | 0,2 m | 536 | 310 | 202 |
| `Barrera_Hormigon` | Barrera de hormigón | — | 0,8 m | 60 | 44 | 28 |
| `Calle_Aparcamiento` | Calle con aparcamiento a los dos lados | 17,4 m | 0,2 m | 286 | 188 | 144 |
| `Calle_Cruce` | Cruce de calles | 30 m | 0,2 m | 566 | 458 | 422 |
| `Calle_Cruce_T` | Cruce de calles en T | 30 m | 0,2 m | 324 | 270 | 252 |
| `Calle_Esquina` | Esquina de calle a 90° | 24 m | 0,2 m | 397 | 317 | 292 |
| `Calle_Fondo` | Final de calle con vuelta | — | 0,2 m | 958 | 492 | 338 |
| `Calle` | Calle de dos sentidos con aceras | 13 m | 0,2 m | 244 | 142 | 98 |
| `Calle_Paso_Cebra` | Paso de peatones | 13 m | 0,2 m | 206 | 206 | 206 |
| `Calle_Pueblo` | Calle de adoquín | 8 m | 0,1 m | 200 | 110 | 74 |
| `Calle_Rotonda` | Rotonda urbana | 54 m | 1,1 m | 1 702 | 1 022 | 810 |
| `Camino_Tierra` | Camino de tierra | 4,6 m | 0,1 m | 240 | 130 | 86 |
| `Carretera_Cruce` | Cruce de carreteras | 42 m | 0,1 m | 650 | 502 | 458 |
| `Carretera_Cruce_T` | Cruce de carreteras en T | 42 m | 0,1 m | 338 | 264 | 242 |
| `Carretera` | Carretera de dos carriles | 10,8 m | 0,1 m | 280 | 162 | 118 |
| `Carretera_Rotonda` | Rotonda de carretera | 72 m | 1,7 m | 2 114 | 1 262 | 1 012 |
| `Cartel_Pueblo` | Cartel de entrada al pueblo | — | 2,3 m | 84 | 84 | 36 |
| `Cono` | Cono de obra | — | 0,7 m | 260 | 116 | 80 |
| `Hito_Arista` | Hito de borde de carretera | — | 1,1 m | 48 | 48 | 48 |
| `Panel_Direccion` | Panel de direcciones | — | 3,4 m | 90 | 90 | 36 |
| `Paso_Autovia_Carretera` | Final de autovía: de cuatro carriles a dos | — | 0,2 m | 286 | 198 | 154 |
| `Paso_Calle_Aparcamiento` | De calle a calle con aparcamiento | — | 0,2 m | 208 | 136 | 100 |
| `Paso_Calle_Carretera` | Entrada al pueblo: de calle a carretera | — | 0,2 m | 282 | 204 | 156 |
| `Portico_Autovia` | Pórtico de señales de autovía | — | 8,3 m | 1 584 | 792 | 520 |
| `Quitamiedos_Final` | Final de quitamiedos | — | 0,8 m | 212 | 124 | 44 |
| `Quitamiedos` | Quitamiedos | — | 0,8 m | 212 | 124 | 44 |
| `Semaforo_Baculo` | Semáforo de báculo, sobre la calzada | — | 6,4 m | 1 450 | 772 | 320 |
| `Semaforo_Calle` | Semáforo de calle | — | 3,3 m | 803 | 411 | 198 |
| `Trafico_Aparcamiento` | Señal de tráfico: aparcamiento | — | 2,7 m | 48 | 48 | 24 |
| `Trafico_Ceda` | Señal de tráfico: ceda el paso | — | 2,8 m | 48 | 48 | 24 |
| `Trafico_Curva_Derecha` | Señal de tráfico: curva a la derecha | — | 2,8 m | 52 | 52 | 24 |
| `Trafico_Curva_Izquierda` | Señal de tráfico: curva a la izquierda | — | 2,8 m | 52 | 52 | 24 |
| `Trafico_Estacion` | Señal de tráfico: estación de tren | — | 2,7 m | 48 | 48 | 24 |
| `Trafico_Limite_120` | Señal de tráfico: límite de 120 | — | 2,8 m | 152 | 80 | 40 |
| `Trafico_Limite_30` | Señal de tráfico: límite de 30 | — | 2,7 m | 152 | 80 | 40 |
| `Trafico_Limite_50` | Señal de tráfico: límite de 50 | — | 2,7 m | 152 | 80 | 40 |
| `Trafico_Limite_70` | Señal de tráfico: límite de 70 | — | 2,7 m | 152 | 80 | 40 |
| `Trafico_Limite_90` | Señal de tráfico: límite de 90 | — | 2,8 m | 152 | 80 | 40 |
| `Trafico_Ninos` | Señal de tráfico: peligro: niños | — | 2,8 m | 48 | 48 | 24 |
| `Trafico_No_Aparcar` | Señal de tráfico: prohibido aparcar | — | 2,6 m | 152 | 80 | 40 |
| `Trafico_Obras` | Señal de tráfico: obras | — | 2,8 m | 52 | 52 | 24 |
| `Trafico_Paso_Tren` | Señal de tráfico: peligro: paso a nivel | — | 2,8 m | 52 | 52 | 24 |
| `Trafico_Peatones` | Señal de tráfico: paso de peatones | — | 2,7 m | 48 | 48 | 24 |
| `Trafico_Peligro` | Señal de tráfico: peligro | — | 2,8 m | 52 | 52 | 24 |
| `Trafico_Prioridad` | Señal de tráfico: calzada con prioridad | — | 2,7 m | 48 | 48 | 24 |
| `Trafico_Prohibido` | Señal de tráfico: dirección prohibida | — | 2,7 m | 152 | 80 | 40 |
| `Trafico_Rotonda` | Señal de tráfico: rotonda | — | 2,7 m | 152 | 80 | 40 |
| `Trafico_Stop` | Señal de tráfico: stop | — | 2,7 m | 64 | 64 | 40 |
| `Valla_Obra` | Valla de obra con luz | — | 1,2 m | 264 | 220 | 216 |

## Qué es supuesto

- Los anchos son los habituales en España, no los de una norma concreta.
- El pueblo y los destinos de los carteles son inventados.

## Pendiente

- Entradas y salidas de autovía.
- Cruces para la calle de adoquín, el camino y la calle con aparcamiento.
