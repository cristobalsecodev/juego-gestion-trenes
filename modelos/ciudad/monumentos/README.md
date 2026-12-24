# Monumentos

Los edificios históricos que hacen reconocible a una ciudad europea: catedral, castillo, murallas, acueducto, plaza de toros, iglesias de distintos países y lo que hay en las plazas.

![Catedral y castillo](renders/grandes.jpg)

![Plaza de toros, iglesias y torre](renders/iglesias.jpg)

![Plazas](renders/plaza.jpg)

![Murallas y acueducto](renders/muralla.jpg)

- La fachada mira a +Z y el suelo está en la altura 0. `huella_m` dice lo que ocupa cada uno.
- `Muralla`, `Muralla_Torre` y `Muralla_Puerta` miden 12 m y encajan entre sí en cualquier orden. `Acueducto` se repite cada 10 m. Todos avanzan hacia el fondo.
- Por `Muralla_Puerta` cabe una calle: 6 m de ancho y 6,2 de alto. Por el arco central de `Arco_Triunfo`, 5,8 m.
- `Rastrillo_bajar` (castillo) baja la reja de la puerta y la vuelve a subir.
- Son edificios inventados, del estilo de cada lugar; ninguno copia uno real.

| Dónde encaja | Modelos |
|---|---|
| España y Portugal | `Catedral`, `Castillo`, murallas, `Acueducto`, `Plaza_Toros` |
| Francia, Alemania, Bélgica | `Catedral`, `Castillo`, `Arco_Triunfo`, `Templete_Musica` |
| Italia, Austria | `Iglesia_Cupula`, `Arco_Triunfo`, `Obelisco`, `Acueducto` |
| Inglaterra | `Torre_Reloj`, `Templete_Musica` |
| Este de Europa, Siberia | `Iglesia_Ortodoxa` |

## Modelos

Los números son triángulos.

| Modelo | Qué es | Planta | Alto | LOD0 | LOD1 | LOD2 |
|---|---|---|---|---|---|---|
| `Acueducto` | Acueducto romano, 10 m | 3,2 × 10 m | 22,0 m | 3 106 | 938 | 710 |
| `Arco_Triunfo` | Arco de triunfo | 19,2 × 10 m | 22,8 m | 11 504 | 3 358 | 1 922 |
| `Castillo` | Castillo con torre del homenaje | 51,2 × 46,6 m | 29,6 m | 51 156 | 9 774 | 3 082 |
| `Catedral` | Catedral gótica | 37 × 71,2 m | 66,7 m | 74 890 | 19 760 | 8 775 |
| `Estatua_Ecuestre` | Estatua ecuestre | 4 × 5,8 m | 7,2 m | 3 108 | 1 168 | 644 |
| `Iglesia_Cupula` | Iglesia barroca con cúpula | 26 × 37,8 m | 34,2 m | 37 225 | 5 826 | 2 346 |
| `Iglesia_Ortodoxa` | Iglesia ortodoxa | 14,6 × 31 m | 26,2 m | 18 787 | 8 599 | 2 095 |
| `Muralla` | Muralla, 12 m | 2,5 × 12 m | 9,3 m | 556 | 136 | 86 |
| `Muralla_Puerta` | Puerta de la muralla, 12 m | 5,5 × 14,4 m | 12,8 m | 5 654 | 1 006 | 500 |
| `Muralla_Torre` | Muralla con torre, 12 m | 7,5 × 12 m | 12,8 m | 3 454 | 510 | 210 |
| `Obelisco` | Obelisco | 6,4 × 6,4 m | 19,4 m | 410 | 170 | 92 |
| `Plaza_Toros` | Plaza de toros | 63,2 × 63,2 m | 13,0 m | 28 644 | 8 544 | 1 556 |
| `Templete_Musica` | Templete de música | 8,8 × 9,8 m | 8,8 m | 5 216 | 1 528 | 1 044 |
| `Torre_Reloj` | Torre del reloj | 10,4 × 10,4 m | 67,0 m | 14 561 | 8 537 | 1 987 |

## Pendiente

- Los interiores están vacíos: puertas y ventanas no dejan ver dentro.
- Esquina de muralla: hoy se tapa con una torre.
