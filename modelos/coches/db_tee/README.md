# Coches TEE e Intercity de la DB, con el mirador del Rheingold

Los coches de los TEE alemanes de los años sesenta y setenta, en beis y rojo como la 103 que los llevaba. El más conocido es el coche mirador del *Rheingold*, con una cúpula de cristal de lado a lado sobre dos pisos. Están hechos desde cero con scripts de Blender, a escala real y en metros.

![El Rheingold con la 103](renders/tren.jpg)

![El mirador](renders/AD4um62_mirador.jpg)

![Coche mirador](renders/AD4um62_tres_cuartos.jpg)

![Pantógrafo del restaurante](renders/WRmz135_techo.jpg)

Más vistas en [`renders/`](renders).

## Los cuatro modelos

| Modelo | Qué es | Plazas | Ficha |
|---|---|---|---|
| `DB_Avmz111` | Nueve departamentos de seis | 54 | [`db_avmz111`](../../../datos/coches/db_avmz111.json) |
| `DB_Apmz121` | Salón, con butacas de dos y una | 48 | [`db_apmz121`](../../../datos/coches/db_apmz121.json) |
| `DB_WRmz135` | Restaurante, con un pantógrafo que alimenta la cocina en las paradas | 42 | [`db_wrmz135`](../../../datos/coches/db_wrmz135.json) |
| `DB_AD4um62` | Mirador con 22 butacas arriba, bar de 15 y dos departamentos | 49 | [`db_ad4um62`](../../../datos/coches/db_ad4um62.json) |

Todos son de primera y van sueltos: el jugador los combina detrás de una locomotora. El restaurante cuenta como coche con cafetería.

## Archivos

| Nivel | Avmz 111 | Apmz 121 | WRmz 135 | AD4üm-62 | Para qué |
|---|---|---|---|---|---|
| LOD0 | 47 958 | 50 610 | 50 646 | 51 818 | Primeros planos. Trae las animaciones |
| LOD1 | 19 094 | 20 470 | 20 356 | 21 762 | Uso general |
| LOD2 | 3 332 | 3 360 | 3 554 | 3 720 | Vista lejana |

Las cifras son triángulos. Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`.

- **Puertas**: cuatro hojas, `Puertas_izq_1`, `Puertas_izq_2`, `Puertas_der_1` y `Puertas_der_2`. Giran hacia dentro, al vestíbulo. En LOD2 van dibujadas.
- **Animaciones de LOD0**: `Ruedas_avance`, `Puertas_izq_abrir` y `Puertas_der_abrir`. Las dos puertas de cada costado se abren a la vez.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes, ancho y alto | 26,400, 2,825 y 4,050 m | Publicados. Los del WRmz 135 se toman de los demás |
| Distancia entre pivotes | 19,00 m | Publicada en el Avmz 111 y el Apmz 121; en los otros dos, supuesta |
| Tara | 44, 43 y 50 t | Publicada. La del WRmz 135, 53 t, es supuesta |
| Plazas | 54, 48 y 49 | Publicadas. Las 42 del WRmz 135 son las mesas del modelo |
| Cúpula del mirador | 8,412 m de largo y 4,45 m de alto | Publicados. El alto es el de origen |
| Ventanas | 1,40 m en el Avmz 111 y 0,80 m en el Apmz 121 | Publicadas |
| Sitio de las ventanas, puertas y franjas | — | Medido en fotos del Avmz 111, del WRmz 135 y del mirador |
| Empate y radio de rueda | 2,50 y 0,46 m | Los de los bogies Minden-Deutz de los coches 8000 |

Fuentes: Wikipedia ([AD4üm-62](https://de.wikipedia.org/wiki/AD4%C3%BCm-62), [Avmz 111](https://de.wikipedia.org/wiki/Avmz_111), [coches Apmz](https://de.wikipedia.org/wiki/Apmz-Wagen_der_Deutschen_Bundesbahn)) y fotos de Wikimedia Commons ([Avmz](https://commons.wikimedia.org/wiki/File:6_AKE_Avmz_56_80_19-94_011-9_D-AKE_Domodossola_140417.jpg), [WRmz](https://commons.wikimedia.org/wiki/File:20091217.TEE-Rheingold.-014.jpg), [mirador](https://commons.wikimedia.org/wiki/File:260_109-4_Rheingold-Aussichtswagen.jpg), [su cúpula](https://commons.wikimedia.org/wiki/File:Rheingold_-_German_charter_train,_panoramic_dome_car.jpg)), que no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python modelo.py                                # texturas, modelos y comprobación
python modelo.py render AD4um62 tres_cuartos lateral
```

Los GLB salen en `fuente/salida`. Se pueden dar nombres de coche para no rehacerlos todos. Aquí solo están los datos de cada coche: la caja, las puertas, los interiores y la comprobación son comunes a varias familias y están en [`modelos/coches/comun/`](../comun). No se guarda un `.blend`, para no engordar el repositorio.

## Lo que es aproximado

- Las puertas de verdad se pliegan; aquí cada una es una hoja que gira.
- El WRmz 135 de la foto solo tiene puertas en un extremo. El modelo las lleva en los dos, como los demás coches.
- El otro costado del restaurante y el del mirador no se ven en las fotos: sus ventanas son supuestas.
- La puerta de equipajes, bajo el mirador, va dibujada y no se abre. Las butacas de arriba no giran.
- El mirador de la foto lleva el azul y beis de 1962. Aquí va en los colores TEE que tuvo desde 1965.
- El pantógrafo del restaurante va siempre plegado. Sus formas, los bajos y los interiores son supuestos.
- Los números no están comprobados y los rótulos pequeños son de relleno.
- No se ha probado en Unity.
