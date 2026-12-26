# Coche camas Renfe serie 7100

El WL26x-7100, un coche camas para los trenes de noche. Renfe lo sacó reformando coches de la [serie 8000](../renfe_8000/README.md). Va en blanco con dos franjas moradas. Está hecho desde cero con scripts de Blender, a escala real y en metros.

![Coche camas](renders/WL7100_tres_cuartos.jpg)

![Puerta abierta](renders/WL7100_puerta.jpg)

![Costado](renders/WL7100_lateral.jpg)

Más vistas en [`renders/`](renders). Su ficha es [`renfe_wl7100`](../../../datos/coches/renfe_wl7100.json): 24 plazas, en doce departamentos de dos camas. El de literas va con la [serie 10000](../renfe_10000/README.md).

## Archivos

| Nivel | Triángulos | Para qué |
|---|---|---|
| LOD0 | 49 162 | Primeros planos. Trae las animaciones |
| LOD1 | 20 758 | Uso general |
| LOD2 | 3 280 | Vista lejana |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`.

- **Puertas**: cuatro hojas, `Puertas_izq_1`, `Puertas_izq_2`, `Puertas_der_1` y `Puertas_der_2`. Giran hacia dentro, al vestíbulo. En LOD2 van dibujadas.
- **Animaciones de LOD0**: `Ruedas_avance`, `Puertas_izq_abrir` y `Puertas_der_abrir`. Las dos puertas de cada costado se abren a la vez.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud, ancho, alto y distancia entre pivotes | 26,400, 2,825, 4,050 y 19,00 m | Los de la serie 8000, de la que sale |
| Doce ventanas grandes por costado, puertas y franjas | — | Contadas y medidas en una foto |
| Departamentos y plazas | 12 y 24 | Supuestos: uno por ventana, con dos camas |
| Tara y velocidad | 44 t y 160 km/h | Supuestas |

Fuentes: una foto de [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Renfe_WL26x-7100.jpg), que no se incluye aquí, y un artículo de [Vía Libre](https://vialibre-ffe.com/images/files/Estrella%20VL.pdf) sobre los Estrella.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python modelo.py                                # texturas, modelos y comprobación
python modelo.py render WL7100 tres_cuartos lateral
```

Los GLB salen en `fuente/salida`. Se pueden dar nombres de coche para no rehacerlos todos. Aquí solo están los datos de cada coche: la caja, las puertas, los interiores y la comprobación son comunes a varias familias y están en [`modelos/coches/comun/`](../comun). No se guarda un `.blend`, para no engordar el repositorio.

## Lo que es aproximado

- Las plazas no están publicadas en ninguna fuente que se haya podido leer.
- Las dos caras llevan las mismas ventanas, así que el lado del pasillo es igual que el de los departamentos.
- Los bogies son los Minden-Deutz de los coches 8000. Los bajos y el interior son supuestos.
- El número es de la serie, pero no está comprobado, y los rótulos pequeños son de relleno.
- No se ha probado en Unity.
