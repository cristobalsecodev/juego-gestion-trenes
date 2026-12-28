# Cabinas por dentro

El puesto de conducción de todos los trenes que llevan uno, para la vista del maquinista: 54 cabinas para 57 locomotoras y coches. Están hechas con scripts de Blender, a escala real y en metros, y cada una se ajusta sola a la caja y a las ventanas de su tren.

![La 252](renders/Renfe_252_ojo.jpg)

| | |
|---|---|
| ![Puesto de la 252](renders/Renfe_252_puesto.jpg) | ![Puesto de la 269](renders/Renfe_269_puesto.jpg) |
| ![Mikado, desde el sitio del maquinista](renders/Renfe_141F_ojo.jpg) | ![Mikado, la cabina](renders/Renfe_141F_puesto.jpg) |
| ![AVE 100, con volante](renders/Renfe_100_M_puesto.jpg) | ![Avlo 106](renders/Renfe_106_M_puesto.jpg) |
| ![Panchorga, con su morro delante](renders/Renfe_278_ojo.jpg) | ![303 de maniobras](renders/Renfe_303_puesto.jpg) |

Las 35 de los trenes españoles, tal como las ve el maquinista:

![Las de los trenes españoles](renders/todas.jpg)

Y las 19 de las locomotoras del resto de Europa, en el orden de la tabla:

![Las de las locomotoras europeas](renders/todas_europeas.jpg)

## Archivos

Cada cabina es un fichero aparte, `<modelo>_Cabina.glb`, junto a los niveles de detalle de su tren. Pesa entre 0,6 y 1 MB y tiene entre 9 000 y 19 000 triángulos. Solo hace falta cargarla al entrar en la vista interior. Cómo se usa en el juego, con sus piezas y animaciones, está en el [contrato de modelos](../../docs/contrato_modelos.md#cabinas).

| Cabina | Tren | Puesto | Maquinista | Fondo de escala |
|---|---|---|---|---|
| `Renfe_269` | Renfe 269 | Clásica | Derecha | 160 km/h |
| `Renfe_279` | Renfe 279 | Clásica | Derecha | 140 km/h |
| `Renfe_289` | Renfe 289 | Clásica | Derecha | 140 km/h |
| `Renfe_251` | Renfe 251 | Clásica | Derecha | 180 km/h |
| `Renfe_276` | Renfe 276 | Clásica, con volante | Derecha | 120 km/h |
| `Renfe_278` | Renfe 278 | Americana | Derecha | 120 km/h |
| `Renfe_319` | Renfe 319 | Americana | Derecha | 140 km/h |
| `Renfe_321` | Renfe 321 | Americana | Derecha | 140 km/h |
| `Renfe_333` | Renfe 333 | Clásica | Derecha | 160 km/h |
| `Renfe_354` | Renfe 354 | Clásica, con volante | Derecha | 200 km/h |
| `Renfe_310` | Renfe 310 | Americana | Derecha | 120 km/h |
| `Renfe_303` | Renfe 303 | Caseta | Derecha | 60 km/h |
| `Renfe_252` | Renfe 252 | Moderna | Derecha | 250 km/h |
| `Renfe_253` | Renfe 253 | Moderna | Un poco a la derecha | 160 km/h |
| `Renfe_256` | Renfe 256 | Moderna | Un poco a la derecha | 140 km/h |
| `Euro_4000` | Euro 4000 | Moderna | Un poco a la derecha | 140 km/h |
| `Renfe_333_3` | Renfe 333.3 | Moderna | Un poco a la derecha | 140 km/h |
| `DB_140` | DB 140 | Clásica, con volante | Derecha | 150 km/h |
| `DB_103` | DB 103 | Clásica, con volante | Derecha | 250 km/h |
| `SBB_Ae66` | SBB Ae 6/6 | Clásica, con volante | Izquierda | 150 km/h |
| `FS_E424` | FS E.424 | Clásica, con volante | Izquierda | 150 km/h |
| `FS_E636` | FS E.636 | Clásica, con volante | Izquierda | 150 km/h |
| `SNCB_54` | SNCB 54 | Americana | Izquierda | 150 km/h |
| `MAV_M61` | MÁV M61 | Americana | Derecha | 150 km/h |
| `OSE_A411` | OSE A 411 | Clásica, con volante | Derecha | 160 km/h |
| `SNCF_BB15000` | SNCF BB 15000 | Clásica | Izquierda | 200 km/h |
| `OSE_A301` | OSE A 301 | Americana | Derecha | 140 km/h |
| `NS_1100` | NS 1100 | Clásica | Derecha | 150 km/h |
| `RZD_ChS7` | RZD ЧС7 | Clásica | Derecha | 200 km/h |
| `RZD_2TE116` | RZD 2ТЭ116 | Clásica | Derecha | 120 km/h |
| `RZD_VL80` | RZD ВЛ80С | Clásica | Izquierda | 150 km/h |
| `OBB_1163` | ÖBB 1163 | Moderna | Derecha | 120 km/h |
| `ZB_D10` | Zillertalbahn D 10 | Clásica | Derecha | 100 km/h |
| `SBB_DE66` | SBB De 6/6 | Clásica | Izquierda | 80 km/h |
| `RHB_GE66` | RhB Ge 6/6 I | Clásica | Izquierda | 80 km/h |
| `Renfe_141F` | Renfe 141F | Vapor | Derecha | 120 km/h |
| `Renfe_151F` | Renfe 151F | Vapor | Derecha | 100 km/h |
| `Renfe_242F` | Renfe 242F | Vapor | Derecha | 160 km/h |
| `Renfe_282F` | Renfe 282F | Vapor | Derecha | 100 km/h |
| `LNER_A4` | LNER A4 «Sir Nigel Gresley» | Vapor | Izquierda | 200 km/h |
| `Renfe_100_M` | Renfe 100 | Central, con volante | Centro | 300 km/h |
| `Renfe_102_M` | Renfe 102 | Central | Centro | 350 km/h |
| `Renfe_103_E` | Renfe 103 | Central | Centro | 400 km/h |
| `Renfe_106_M` | Renfe 106 | Central | Centro | 400 km/h |
| `Renfe_130_M` | Renfe 130 | Central | Centro | 300 km/h |
| `Renfe_440_M` | Renfe 440. Vale también para el coche `Rc` | Clásica | Derecha | 160 km/h |
| `Renfe_447_M` | Renfe 447 | Clásica | Derecha | 140 km/h |
| `Renfe_592_Mc` | Renfe 592 | Clásica | Derecha | 140 km/h |
| `Renfe_591_Mc` | Renfe 591. Vale también para el coche `Rc` | Clásica, con volante | Derecha | 120 km/h |
| `Renfe_449_A1` | Renfe 449 | Central | Centro | 200 km/h |
| `Renfe_599_M` | Renfe 599 | Central | Centro | 200 km/h |
| `Renfe_594_M` | Renfe 594, frente reformado | Moderna | Un poco a la derecha | 180 km/h |
| `Renfe_594_G` | Renfe 594, frente de goma | Moderna | Centro | 180 km/h |
| `Renfe_Civia_A1` | Renfe Civia. Vale también para el coche `A2` | Moderna | Un poco a la derecha | 160 km/h |

El fondo de escala es lo que marca el velocímetro con la aguja al final de su recorrido, y está también en la ficha del tren (`velocimetro_kmh`).

## Las seis familias

| Familia | Cómo es |
|---|---|
| Clásica | Pupitre recto con relojes, de los años cincuenta a los ochenta. Con palanca de tracción o con volante |
| Americana | Columna de mandos a un lado, con tres manivelas, y válvulas de freno encima. Diésel de origen americano y la 278 |
| Moderna | Pupitre envolvente, con palancas cortas, relojes y una o dos pantallas |
| Central | El maquinista va en medio, con el pupitre alrededor. Alta velocidad, 449 y 599 |
| Caseta | La de la 303: armario en el centro, con el tablero inclinado, y mandos junto a la ventana |
| Vapor | Trasera de la caldera, con el hogar, los niveles de agua, el regulador, el cambio de marcha y el freno |

## Qué es real y qué es aproximado

**Las ventanas, el hueco y lo que se ve por ellas son los del modelo de cada tren.** Lo de dentro se ha hecho por familias, no serie a serie:

- Con una foto o un dibujo del original delante: el pupitre de la [252](https://www.railpictures.net/photo/189703), el volante y el reparto de aparatos de la [100](https://www.museodelferrocarril.org/pdf/PiezasMuseo/2024_2_trim_simulador_Serie_100.pdf) (simulador del Museo del Ferrocarril) y el armario de la [303](https://www.derbysulzers.com/spain.html).
- Solo con algún detalle de una foto: el gris de las paredes y el volante de la RhB Ge 6/6 I, y el color de las paredes de la LNER A4.
- **Las demás no están comprobadas con fotos.** El tipo de puesto es el propio de su época, pero la posición de cada mando, los colores, el lado del maquinista y los fondos de escala son supuestos.
- La altura del piso sale de la de las ventanas, para que los ojos queden donde deben. En algún tren no coincide con la del modelo exterior, y no se nota porque nunca se ven a la vez.
- En la 100, el maquinista va en el centro y tiene delante el montante que separa las dos lunas del modelo.

Si aparece una foto buena de una serie, se cambia su entrada en `fichas.py` o, si el pupitre es muy distinto, se añade una familia en `comun/puestos.py`.

## Añadir un tren nuevo

1. Hacer el tren como siempre, con `Caja` y `Cristales` en su LOD0.
2. Añadir una entrada en [`fichas.py`](fichas.py): de qué modelo sale, familia, velocímetro, colores y sitio del maquinista. El piso, el fondo y la altura de los ojos se calculan solos y se pueden fijar a mano.
3. Generar, comprobar y mirar:

```bash
python generar.py Renfe_252
python verificar.py Renfe_252
python render.py renders Renfe_252:ojo,puesto,atras
```

4. Poner `modelo_cabina` y `velocimetro_kmh` en su ficha de `datos/`, y `cabinas` si es una locomotora.

Si la forma de la cabina no sale bien (una caseta en medio de la locomotora, una de vapor abierta por detrás), se le da la planta con `planta`, como en la 310 o la 141F.

Hace falta Python con `bpy`, `numpy`, `scipy`, `Pillow` y `shapely`.

## Comprobaciones

`verificar.py` mira 40 000 direcciones desde los ojos del maquinista y falla si se escapan por un agujero, si dan en la espalda de una pared o si la caldera o la caja del tren asoman por dentro de la cabina. También comprueba que se ve la vía y el velocímetro, que están los mandos con su animación, el tamaño, y que toda locomotora y todo coche con cabina de `datos/` tiene la suya. Pasan las 54.
