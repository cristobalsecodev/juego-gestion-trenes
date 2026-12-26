# Grandes obras

Lo más vistoso del ferrocarril: viaductos, puentes grandes, túneles en la montaña y la gran estación.

![Gran estación por dentro](renders/por_dentro.jpg)

| | |
|---|---|
| ![Gran estación](renders/gran_estacion.jpg) Cubierta de seis vías | ![Fachada](renders/fachada.jpg) Gran edificio de viajeros |
| ![Arco](renders/arco.jpg) Gran arco de hierro, 120 m | ![Viaducto](renders/viaducto_alto.jpg) Viaducto alto de piedra |
| ![Viaducto moderno](renders/viaducto_moderno.jpg) Viaducto de hormigón | ![Levadizo](renders/levadizo.jpg) Puente levadizo, subido |
| ![Túnel](renders/tunel.jpg) Túnel en la ladera | ![Galería](renders/galeria.jpg) Galería contra aludes |
| ![Pueblo](renders/pueblo.jpg) Estación de pueblo y refugio | |

## Cómo se montan

- **Puentes y viaductos**: el tablero queda a −0,70 m, así que los módulos de vía siguen por encima sin cambiar nada. Hay versión de vía única (`_1`) y doble (`_2`). Las pilas bajan unos 34 m y se hunden en el terreno lo que haga falta.
- **Gran arco**: es una sola pieza de 120 m, para un valle de 45 m de hondo.
- **Puente levadizo**: `Tablero_subir` lo sube 14 m. La vía de encima tiene que colgar de la pieza `Tablero`.
- **Gran estación**: `Cubierta_Estacion` se repite cada 12 m y se cierra con un `Testero_Estacion` en cada extremo. Cubre vías a 0, 9, 13,5, 22,5, 27 y 36 m, con `Anden_Central_6` entre las parejas a 9 m. `Estacion_Principal` va al lado derecho de la última.
- **Estación de pueblo**: se pone como el edificio de viajeros, detrás de un andén lateral. En un apeadero basta con `Refugio_Anden`.
- **Túnel**: `Tunel_Montana_*` es la boca de siempre con su trozo de monte; detrás siguen los `Tunel_Tramo_*` de la [estación](../estacion/README.md).

En todas cabe la catenaria.

## Modelos

Los números son triángulos.

| Modelo | Qué es | LOD0 | LOD1 | LOD2 |
|---|---|---|---|---|
| `Cubierta_Estacion` | Gran cubierta de estación, 12 m | 5 136 | 2 419 | 1 384 |
| `Estacion_Principal` | Gran edificio de viajeros | 13 224 | 11 524 | 7 662 |
| `Estacion_Pueblo` | Estación de pueblo | 3 138 | 2 992 | 1 200 |
| `Galeria_Aludes` | Galería contra aludes | 272 | 228 | 192 |
| `Puente_Arco_1` | Gran arco de hierro de 120 m, vía única | 13 596 | 9 172 | 3 308 |
| `Puente_Arco_2` | Gran arco de hierro de 120 m, vía doble | 13 616 | 9 192 | 3 336 |
| `Puente_Levadizo_1` | Puente levadizo, vía única | 6 614 | 5 358 | 2 754 |
| `Puente_Levadizo_2` | Puente levadizo, vía doble | 6 730 | 5 442 | 2 782 |
| `Refugio_Anden` | Refugio de andén | 150 | 150 | 142 |
| `Testero_Estacion` | Cierre de la gran cubierta | 1 662 | 1 042 | 576 |
| `Tunel_Montana_1` | Boca de túnel en la ladera, vía única | 2 875 | 1 307 | 873 |
| `Tunel_Montana_2` | Boca de túnel en la ladera, vía doble | 2 983 | 1 347 | 959 |
| `Viaducto_Alto_1` | Arco de viaducto alto de piedra, vía única | 1 058 | 858 | 502 |
| `Viaducto_Alto_2` | Arco de viaducto alto de piedra, vía doble | 1 066 | 866 | 510 |
| `Viaducto_Moderno_1` | Vano de viaducto de hormigón, vía única | 620 | 444 | 128 |
| `Viaducto_Moderno_2` | Vano de viaducto de hormigón, vía doble | 624 | 448 | 128 |

## Qué es supuesto

Las obras son inventadas: se inspiran en los tipos de cada época, sin copiar ninguna. Todas las medidas son supuestas.

## Pendiente

- Los viaductos, tal cual, solo valen en recta. El juego los dobla para las curvas.
- Estribo propio para el viaducto moderno: de momento termina en el terreno.
- La estación no tiene interior.
