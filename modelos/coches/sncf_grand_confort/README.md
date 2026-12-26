# Coches Grand Confort de la SNCF

Los coches de los TEE franceses de los años setenta, como el *Kléber* y el *Stanislas*, que llevaban las BB 15000. Son bajos de línea, con los costados inclinados hacia dentro, y todos de primera. Llevan los colores de la locomotora: gris claro, rojo y dos líneas naranjas. Están hechos desde cero con scripts de Blender, a escala real y en metros.

![Un TEE con la BB 15000](renders/tren.jpg)

![A8u](renders/A8u_tres_cuartos.jpg)

![Puerta abierta](renders/A8u_puerta.jpg)

![Restaurante](renders/Vru_lateral.jpg)

Más vistas en [`renders/`](renders).

## Los tres modelos

| Modelo | Qué es | Plazas | Ficha |
|---|---|---|---|
| `SNCF_A8u` | Ocho departamentos de seis | 48 | [`sncf_a8u`](../../../datos/coches/sncf_a8u.json) |
| `SNCF_A8tu` | Salón, con butacas de dos y una | 46 | [`sncf_a8tu`](../../../datos/coches/sncf_a8tu.json) |
| `SNCF_Vru` | Restaurante, con la cocina en un extremo | 36 | [`sncf_vru`](../../../datos/coches/sncf_vru.json) |

Son coches sueltos: el jugador los combina detrás de una locomotora. El restaurante cuenta como coche con cafetería.

## Archivos

| Nivel | A8u | A8tu | Vru | Para qué |
|---|---|---|---|---|
| LOD0 | 48 758 | 49 766 | 49 866 | Primeros planos. Trae las animaciones |
| LOD1 | 21 266 | 21 338 | 21 974 | Uso general |
| LOD2 | 3 612 | 3 612 | 3 616 | Vista lejana |

Las cifras son triángulos. Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`.

- **Puertas**: cuatro hojas, `Puertas_izq_1`, `Puertas_izq_2`, `Puertas_der_1` y `Puertas_der_2`. Salen unos centímetros y corren por fuera hacia el centro del coche, como en las fotos. En LOD2 van dibujadas.
- **Animaciones de LOD0**: `Ruedas_avance`, `Puertas_izq_abrir` y `Puertas_der_abrir`. Las dos puertas de cada costado se abren a la vez.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 25,500 m | Publicada |
| Velocidad | 200 km/h | Publicada |
| Plazas del A8u y del A8tu | 48 y 46 | Publicadas |
| Puertas, ventanas, franjas e inclinación de los costados | — | Medidas en una foto de costado del A8tu |
| Distancia entre pivotes, ancho y alto | 18,00, 2,82 y 4,05 m | Supuestos |
| Tara | 51 y 53 t | Supuesta |
| Empate y radio de rueda | 2,56 m y 0,46 m | Supuestos |

Fuentes: Wikipedia ([Voiture Grand Confort](https://fr.wikipedia.org/wiki/Voiture_Grand_Confort)) y fotos de Wikimedia Commons ([A8tu](https://commons.wikimedia.org/wiki/File:GC_A8tu.jpg), [Limoges, 1988](https://commons.wikimedia.org/wiki/File:Ex-TEE_cars_in_Rapide_Le_Capitole,_Limoges_(1988).jpg)), que no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python modelo.py                                # texturas, modelos y comprobación
python modelo.py render A8u tres_cuartos lateral
```

Los GLB salen en `fuente/salida`. Se pueden dar nombres de coche para no rehacerlos todos. Aquí solo están los datos de cada coche: la caja, las puertas, los interiores y la comprobación son comunes a varias familias y están en [`modelos/coches/comun/`](../comun). No se guarda un `.blend`, para no engordar el repositorio.

## Lo que es aproximado

- Los bogies son los Gran Confort de los coches 10000, parecidos a los Y28 de verdad pero no iguales.
- El faldón se recorta sobre los bogies, para que no lo atraviesen al girar en las curvas cerradas del juego. En el real baja seguido.
- No hay foto de un Vru: el reparto de sus ventanas, la cocina y las plazas son supuestos. Tampoco está comprobado su número.
- El A8u y el A8tu llevan las mismas ventanas. El salón del modelo tiene 48 butacas, dos más que las 46 publicadas.
- Los bajos y los interiores son supuestos, y los rótulos pequeños, de relleno.
- No se ha probado en Unity.
