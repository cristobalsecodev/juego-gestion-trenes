# Costa

Playa, acantilados, puerto y mar.

![Tramos](renders/tramos.jpg)

![Objetos](renders/objetos.jpg)

- Los tramos avanzan hacia +Z con la tierra a la izquierda (x = 0) y el mar a la derecha.
- El mar queda a −2,5 m del terreno, igual que en el [muelle del puerto](../../escenario/industrias/README.md). En los acantilados, la altura 0 es el terreno de arriba y el mar está a −18 m.
- `Lamina_Mar` cubre el resto del mar.

## Modelos

Los números son triángulos.

| Modelo | Qué es | Planta | Alto | LOD0 | LOD1 | LOD2 |
|---|---|---|---|---|---|---|
| `Acantilado_Caliza` | Acantilado de caliza, 18 m | — | 0,1 m | 2 172 | 620 | 334 |
| `Acantilado_Esquisto` | Acantilado de pizarra oscura, 18 m | — | 0,1 m | 2 172 | 624 | 334 |
| `Embarcadero` | Embarcadero de madera | — | 0,8 m | 1 248 | 696 | 424 |
| `Escollera` | Escollera de puerto | — | 2,0 m | 652 | 652 | 372 |
| `Faro` | Faro | — | 23,9 m | 3 582 | 2 132 | 1 022 |
| `Islote` | Rocas en el mar | — | 5,2 m | 1 236 | 336 | 140 |
| `Lamina_Mar` | Mar, 48 × 48 m | — | -2,4 m | 288 | 72 | 2 |
| `Playa_Dunas` | Playa con dunas | — | 1,8 m | 576 | 288 | 108 |
| `Playa` | Playa de arena | — | 0,1 m | 576 | 288 | 108 |

## Qué es supuesto

Ningún sitio real: son tipos de costa. Las olas no se mueven; la espuma es una pieza aparte para que el juego la anime.

## Pendiente

- Tramo de unión entre playa y acantilado.
