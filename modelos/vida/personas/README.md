# Personas

Viajeros, personal del ferrocarril, obreros y vecinos. Van de pie y andan, o van sentados.

![Viajeros](renders/viajeros.jpg)

![De 1900 a 1960](renders/epoca.jpg)

![Trabajo y sentados](renders/trabajo.jpg)

- La cara mira a +Z y los pies tocan la altura 0. Sin animación, están quietos y de pie.
- `Andar` es un ciclo de paso que se repite sin salto (1,08 s). En ese tiempo la persona tiene que avanzar `paso_m`; así los pies no patinan.
- Los `Sentado_` tienen el asiento a 0,42 m: valen para un banco, un tren o un autobús.
- Los `Epoca_` son para los años del vapor: su `papel` es `epoca` y las notas dicen de qué años son.
- Con falda larga o abrigo dan pasos más cortos, y su `paso_m` es menor.
- La ropa se tiñe con el color de vértice.

## Modelos

Los números son triángulos.

| Modelo | Qué es | Se mueve | Alto | LOD0 | LOD1 | LOD2 |
|---|---|---|---|---|---|---|
| `Agricultor` | Agricultor | `Andar` | 1,8 m | 13 198 | 988 | 388 |
| `Epoca_Caballero` | Caballero con bombín | `Andar` | 1,8 m | 13 836 | 1 248 | 502 |
| `Epoca_Campesina` | Campesina con pañuelo y cesta | `Andar` | 1,6 m | 14 910 | 1 374 | 506 |
| `Epoca_Dama` | Dama con pamela | `Andar` | 1,7 m | 14 918 | 1 318 | 538 |
| `Epoca_Mozo` | Mozo de equipajes | `Andar` | 1,8 m | 13 110 | 1 082 | 464 |
| `Epoca_Mujer_1928` | Mujer con sombrero campana | `Andar` | 1,7 m | 13 684 | 1 214 | 502 |
| `Epoca_Mujer_1955` | Mujer con vestido de vuelo | `Andar` | 1,7 m | 12 900 | 1 028 | 402 |
| `Epoca_Nino_Prensa` | Chico que vende periódicos | `Andar` | 1,5 m | 13 162 | 1 128 | 456 |
| `Epoca_Obrero` | Obrero con gorra | `Andar` | 1,7 m | 13 368 | 1 146 | 458 |
| `Epoca_Verano` | Hombre con canotier | `Andar` | 1,8 m | 13 528 | 1 166 | 466 |
| `Epoca_Viajero` | Viajero con gabardina y sombrero | `Andar` | 1,8 m | 13 696 | 1 248 | 490 |
| `Jefe_Estacion` | Jefe de estación | `Andar` | 1,8 m | 13 396 | 1 166 | 478 |
| `Maquinista` | Maquinista | `Andar` | 1,8 m | 12 826 | 996 | 420 |
| `Maquinista_Vapor` | Maquinista de vapor | `Andar` | 1,8 m | 13 098 | 1 038 | 432 |
| `Nina` | Niña | `Andar` | 1,2 m | 13 378 | 1 000 | 390 |
| `Nino` | Niño | `Andar` | 1,2 m | 13 200 | 1 016 | 420 |
| `Obrera_Via` | Obrera de vía | `Andar` | 1,7 m | 14 140 | 1 192 | 470 |
| `Obrero_Via` | Obrero de vía con pala | `Andar` | 1,8 m | 13 648 | 1 188 | 490 |
| `Operario` | Operario de almacén | `Andar` | 1,8 m | 13 080 | 1 048 | 390 |
| `Revisora` | Revisora | `Andar` | 1,7 m | 13 376 | 1 116 | 402 |
| `Sentada_Mayor` | Señora mayor sentada | — | 1,2 m | 12 870 | 956 | 364 |
| `Sentada_Mujer` | Mujer sentada | — | 1,3 m | 12 462 | 944 | 364 |
| `Sentado_Hombre` | Hombre sentado | — | 1,4 m | 12 582 | 920 | 364 |
| `Sentado_Joven` | Chico sentado | — | 1,4 m | 12 582 | 920 | 364 |
| `Viajera_Invierno` | Viajera abrigada | `Andar` | 1,7 m | 13 752 | 1 300 | 578 |
| `Viajera_Joven` | Chica con vaqueros | `Andar` | 1,7 m | 12 918 | 988 | 376 |
| `Viajera_Maleta` | Viajera con maleta | `Andar` | 1,7 m | 13 016 | 1 168 | 490 |
| `Viajera_Mayor` | Señora mayor | `Andar` | 1,6 m | 13 308 | 1 096 | 402 |
| `Viajera_Vestido` | Viajera con vestido | `Andar` | 1,7 m | 13 424 | 1 032 | 402 |
| `Viajero_Invierno` | Viajero abrigado | `Andar` | 1,9 m | 13 588 | 1 160 | 478 |
| `Viajero_Joven` | Chico mirando el móvil | `Andar` | 1,8 m | 12 770 | 988 | 432 |
| `Viajero_Mayor` | Señor mayor con bastón | `Andar` | 1,7 m | 12 994 | 978 | 408 |
| `Viajero_Mochila` | Viajero con mochila | `Andar` | 1,8 m | 12 758 | 976 | 420 |
| `Viajero_Traje` | Viajero con traje y maletín | `Andar` | 1,8 m | 12 968 | 1 080 | 422 |

## Qué es supuesto

Son personas inventadas y los uniformes no copian los de ninguna empresa.

## Pendiente

- Se ven bien a la distancia normal del juego. Muy de cerca se nota que brazos y piernas son piezas rígidas.
- Más animaciones: subir al tren, sentarse, saludar.
