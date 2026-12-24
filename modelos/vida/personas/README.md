# Personas

Viajeros, personal del ferrocarril, obreros y vecinos. Van de pie y andan, o van sentados.

![Viajeros](renders/viajeros.jpg)

![Trabajo y sentados](renders/trabajo.jpg)

- La cara mira a +Z y los pies tocan la altura 0. Sin animación, están quietos y de pie.
- `Andar` es un ciclo de paso que se repite sin salto (1,08 s). En ese tiempo la persona tiene que avanzar `paso_m`; así los pies no patinan.
- Los `Sentado_` tienen el asiento a 0,42 m: valen para un banco, un tren o un autobús.
- La ropa se tiñe con el color de vértice.

## Modelos

Los números son triángulos.

| Modelo | Qué es | Se mueve | Alto | LOD0 | LOD1 | LOD2 |
|---|---|---|---|---|---|---|
| `Agricultor` | Agricultor | `Andar` | 1,8 m | 1 852 | 988 | 388 |
| `Jefe_Estacion` | Jefe de estación | `Andar` | 1,8 m | 2 100 | 1 166 | 478 |
| `Maquinista` | Maquinista | `Andar` | 1,8 m | 1 860 | 996 | 420 |
| `Maquinista_Vapor` | Maquinista de vapor | `Andar` | 1,8 m | 1 928 | 1 038 | 432 |
| `Nina` | Niña | `Andar` | 1,2 m | 1 844 | 1 000 | 390 |
| `Nino` | Niño | `Andar` | 1,2 m | 1 888 | 1 016 | 420 |
| `Obrera_Via` | Obrera de vía | `Andar` | 1,7 m | 2 200 | 1 192 | 470 |
| `Obrero_Via` | Obrero de vía con pala | `Andar` | 1,8 m | 2 180 | 1 188 | 490 |
| `Operario` | Operario de almacén | `Andar` | 1,8 m | 1 972 | 1 048 | 390 |
| `Revisora` | Revisora | `Andar` | 1,7 m | 2 036 | 1 110 | 402 |
| `Sentada_Mayor` | Señora mayor sentada | — | 1,2 m | 1 820 | 956 | 364 |
| `Sentada_Mujer` | Mujer sentada | — | 1,3 m | 1 780 | 944 | 364 |
| `Sentado_Hombre` | Hombre sentado | — | 1,4 m | 1 744 | 920 | 364 |
| `Sentado_Joven` | Chico sentado | — | 1,4 m | 1 744 | 920 | 364 |
| `Viajera_Invierno` | Viajera abrigada | `Andar` | 1,7 m | 2 318 | 1 300 | 578 |
| `Viajera_Joven` | Chica con vaqueros | `Andar` | 1,7 m | 1 868 | 988 | 376 |
| `Viajera_Maleta` | Viajera con maleta | `Andar` | 1,7 m | 2 088 | 1 168 | 490 |
| `Viajera_Mayor` | Señora mayor | `Andar` | 1,6 m | 2 012 | 1 096 | 402 |
| `Viajera_Vestido` | Viajera con vestido | `Andar` | 1,7 m | 1 892 | 1 032 | 402 |
| `Viajero_Invierno` | Viajero abrigado | `Andar` | 1,9 m | 2 118 | 1 160 | 478 |
| `Viajero_Joven` | Chico mirando el móvil | `Andar` | 1,8 m | 1 836 | 988 | 432 |
| `Viajero_Mayor` | Señor mayor con bastón | `Andar` | 1,7 m | 1 828 | 978 | 408 |
| `Viajero_Mochila` | Viajero con mochila | `Andar` | 1,8 m | 1 824 | 976 | 420 |
| `Viajero_Traje` | Viajero con traje y maletín | `Andar` | 1,8 m | 1 972 | 1 080 | 422 |

## Qué es supuesto

Son personas inventadas y los uniformes no copian los de ninguna empresa.

## Pendiente

- Se ven bien a la distancia normal del juego. Muy de cerca se nota que brazos y piernas son piezas rígidas.
- Más animaciones: subir al tren, sentarse, saludar.
