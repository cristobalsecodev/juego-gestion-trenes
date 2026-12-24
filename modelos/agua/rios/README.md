# Ríos y lagos

Cauces por tramos, que se repiten y se doblan, y el agua de un lago.

![Tramos](renders/tramos.jpg)

![Cascada](renders/cascada.jpg)

- Cada tramo trae **las orillas y el agua**. El terreno del juego se abre a los lados: en el borde de la pieza está a la altura 0.
- El agua queda a −1,1 m (a −2,0 m en `Canal`) y corre hacia +Z.
- Encajan por `conexiones`, como las vías y las calles: `seccion` es `rio` (26 m de ancho), `arroyo` (8 m) o `canal` (12,4 m).
- El agua es una pieza aparte (`Agua`), y la espuma otra (`Espuma`, `Cascada`). Para que corra, el juego desplaza la textura a lo largo de Z.
- `Lamina_Lago` rellena un lago o un embalse por dentro.

## Modelos

Los números son triángulos.

| Modelo | Qué es | Planta | Alto | LOD0 | LOD1 | LOD2 |
|---|---|---|---|---|---|---|
| `Arroyo` | Arroyo | 12 × 8,0 m | 0,0 m | 848 | 298 | 220 |
| `Canal` | Río encauzado por la ciudad | 12 × 12,4 m | 1,1 m | 746 | 386 | 122 |
| `Cascada` | Cascada de 14 m | — | 14,0 m | 3 366 | 1 106 | 644 |
| `Lamina_Lago` | Agua de lago o embalse, 48 × 48 m | — | -1,1 m | 72 | 18 | 2 |
| `Orilla_Lago` | Orilla de lago | — | 0,0 m | 474 | 164 | 122 |
| `Paso_Arroyo_Rio` | De arroyo a río | — | 0,0 m | 288 | 158 | 80 |
| `Rio` | Río | 12 × 26,0 m | 0,0 m | 848 | 298 | 220 |
| `Rio_Rapidos` | Río con rápidos | 12 × 26,0 m | 0,0 m | 1 764 | 576 | 364 |

## Qué es supuesto

Los anchos y las profundidades son puestos a ojo. El agua es opaca: no se ve el fondo.

## Pendiente

- Unir dos ríos, y la desembocadura en el mar.
