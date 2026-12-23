# Coches de viajeros, serie 8000

Los coches de los expresos y rápidos de Renfe desde finales de los años sesenta, con departamentos y pasillo. Son dos modelos sueltos, para formar trenes detrás de cualquier locomotora: el **BB-8500**, de segunda, y el **AA-8000**, de primera. Están hechos con scripts de Blender, a escala real y en metros.

![Coche de segunda, vista de tres cuartos](renders/bb8500_tres_cuartos.jpg)

![Coche de segunda, vista lateral](renders/bb8500_lateral.jpg)

![Coche de primera, vista lateral](renders/aa8000_lateral.jpg)

![Los dos, enganchados](renders/enganchados.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_BB8500_LOD0.glb` y `Renfe_AA8000_LOD0.glb` | 50 510 y 48 830 | Primeros planos. Traen la animación |
| `Renfe_BB8500_LOD1.glb` y `Renfe_AA8000_LOD1.glb` | 19 748 y 18 980 | Uso general |
| `Renfe_BB8500_LOD2.glb` y `Renfe_AA8000_LOD2.glb` | 3 068 y 3 060 | Vista lejana. Cristales opacos |
| `fuente/Renfe_BB8500.blend` y `fuente/Renfe_AA8000.blend` | — | Los tres niveles, con las texturas dentro |

## Piezas

Siguen el [contrato de modelos](../../../docs/contrato_modelos.md): `Caja`, `Detalles`, `Cristales`, `Bogie_1`, `Bogie_2` y `Eje_1` a `Eje_4`.

- `Caja` lleva el interior: departamentos con sus asientos hacia la derecha del coche y pasillo hacia la izquierda.
- `Cristales` tiene su propio material, transparente. LOD2 no la trae.
- Se enganchan por los topes, como los vagones. En los extremos, los burletes de goma acaban en el mismo plano que los topes y se tocan.
- Animación de LOD0: `Ruedas_avance` (una vuelta, en bucle).

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 26,40 m | Publicada |
| Entre pivotes | 19,00 m | Publicada |
| Departamentos y plazas | 12 y 96 en segunda; 10 y 60 en primera | Publicados |
| Bogies | Minden-Deutz | Publicados |
| Velocidad máxima | 120 km/h | Publicada; al principio, 100 km/h |
| Tara | 38 t | Supuesta: lo publicado va de 36 a 44,5 t |
| Anchura y altura | 2,825 y 4,05 m, sin asideros ni respiraderos | Supuestas: las del coche europeo del mismo tipo |
| Ventanas, puertas, alero y cofres de los bajos | — | Medidos en fotos de modelos a escala |
| Interior | — | Aproximado |
| Empate de bogie y radio de rueda | 2,50 m y 0,46 m | Supuestos |

Fuentes: [Wikipedia](https://es.wikipedia.org/wiki/Serie_8000_de_Renfe), [Vía Libre](https://www.vialibre-ffe.com/noticias.asp?not=1412) y fotos de modelos a escala del BB-8578 y de la serie AA-8000. No se ha encontrado un plano acotado.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral tren
python render.py AA8000 lateral extremo
```

Los dos coches salen del mismo script; lo que cambia de uno a otro está en `COCHES`, en `texturas.py`. El montaje viene de la MMC3.

## Pendiente

- La numeración del BB-8578 es la de un modelo a escala. En el AA-8098, el número UIC está formado siguiendo la norma. Los rótulos pequeños son de relleno.
- Solo está el verde original, no las decoraciones posteriores.
- Las puertas no se abren y las dos caras llevan las mismas ventanas.
- No se ha probado en Unity.
