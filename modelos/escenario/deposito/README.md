# Depósito de locomotoras

Cochera, puente giratorio y todo lo que necesita una locomotora diésel o de vapor.

![Cochera](renders/cochera.jpg)

![Puente giratorio con la 242F](renders/puente_giratorio.jpg)

![Servicio de vapor](renders/vapor.jpg)

![Servicio de diésel](renders/diesel.jpg)

## Modelos

Los números son triángulos.

| Modelo | Qué es | LOD0 | LOD1 | LOD2 |
|---|---|---|---|---|
| `Aguada` | Aguada | 1 992 | 942 | 474 |
| `Arenero` | Torre de arena | 2 174 | 1 294 | 364 |
| `Carbonera` | Carbonera | 2 751 | 1 784 | 986 |
| `Cochera` | Cochera de locomotoras de dos vías | 9 378 | 7 404 | 4 636 |
| `Deposito_Agua` | Depósito de agua | 3 424 | 2 310 | 644 |
| `Foso_Inspeccion` | Foso de inspección | 258 | 258 | 258 |
| `Puente_Giratorio` | Puente giratorio de 27 m | 4 272 | 3 506 | 1 575 |
| `Surtidor_Gasoleo` | Surtidor de gasóleo | 2 226 | 1 316 | 422 |
| `Toma_Fuel` | Toma de fuel | 3 068 | 1 584 | 744 |

## Cómo se usan

- **Cochera**: dos vías a 4,50 m. Las vías siguen por dentro con los módulos normales; el suelo de la cochera las rodea. `Puertas_abrir` abre las cuatro hojas hacia fuera.
- **Puente giratorio**: la pieza `Puente` gira sobre su centro. La animación `Puente_girar` da media vuelta en 20 s; para pararse delante de una vía, el juego gira la pieza a ese ángulo. Las vías empiezan a 13,92 m del centro y pueden llegar desde cualquier dirección. **Hace falta un hueco redondo en el terreno**, de 14,3 m de radio y 1,3 m de hondo.
- **Aguada** y **toma de fuel**: `Brazo_girar` lleva la boca sobre el ténder. Las tres locomotoras de vapor del juego (141F, 242F y 282F) queman fuel, así que lo que necesitan es agua y fuel. La **carbonera** queda para cuando haya alguna de carbón.
- `suministra`, en la ficha, dice qué da cada instalación: `gasoleo`, `agua`, `fuel`, `carbon` o `arena`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Largo del puente giratorio | 27,70 m | La locomotora más larga del juego, la 242F, mide 26,83 m |
| Largo útil de la cochera | 27,80 m | La misma |
| Puertas de la cochera | 5,35 m de alto | Más que la locomotora más alta sin pantógrafo (la rusa 2ТЭ116, 5,09 m). No entra la catenaria |
| Boca de la aguada y de la toma de fuel | 4,32 m | Por encima del ténder más alto, 4,29 m |
| Lo demás | — | Supuesto, con proporciones habituales |

## Pendiente

- No hay cochera circular alrededor del puente giratorio.
- No se ha probado en Unity.
