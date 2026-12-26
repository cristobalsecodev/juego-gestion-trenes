# 2TE116 (2ТЭ116) de los ferrocarriles rusos (la 1406)

Diésel de mercancías con transmisión eléctrica, hecha en Lugansk desde 1971: más de 1 500 locomotoras de **dos secciones iguales**. Es la 1406 en verde claro, con los rectángulos naranjas y la franja crema del frente. **El modelo es una sección**; la locomotora la forman dos, la segunda girada, como dice `secciones` en la ficha. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

![Bogie](renders/bogie.jpg)

![Frente](renders/morro.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `RZD_2TE116_LOD0.glb` | 79 639 | Primeros planos. Trae la animación de las ruedas |
| `RZD_2TE116_LOD1.glb` | 25 929 | Uso general |
| `RZD_2TE116_LOD2.glb` | 5 113 | Vista lejana |
| `RZD_2TE116_Cabina.glb` | 15 355 | [Cabina por dentro](../../cabinas/README.md) |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`. La animación es `Ruedas_avance`, en LOD0. Cada sección tiene su motor y su cabina. El extremo 1 es el de la cabina, con enganche automático SA-3 y sin topes; por el extremo 2 se une a la otra sección, con un paso cubierto entre las dos.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre enganches | 36,30 m (18,15 por sección) | Publicada |
| Entre pivotes | 10,10 m | Fotos; error de unos 5 cm |
| Empate de bogie | 3,70 m (1,85 + 1,85) | Publicado |
| Diámetro de rueda | 1 050 mm | Publicado |
| Anchura de la caja | 3,08 m | Publicada |
| Altura | 5,10 m | Publicada; el techo, a 4,76 |
| Frente, ventanas, rejillas, puertas, nervios y techo | — | Medidos en tres fotos, de los dos costados y de tres cuartos, calculando a la vez la posición de las cámaras: 2 px de error medio, unos 2 cm; las de la 1406 mandan en lo que cambia de una a otra |
| Bogie, depósito, baterías y enganche | — | De fotos de cerca |

Fuentes: [Wikipedia](https://ru.wikipedia.org/wiki/2ТЭ116) y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:2TE116). Las fotos se han usado solo para medir y no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python`, `Pillow` y `shapely` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python modelo.py                       # textura, ficha, modelos y verificación
python modelo.py render tres_cuartos
```

Los modelos salen en `fuente/salida/`, que no se guarda en el repositorio. La mayor parte del código está en el [molde común de locomotoras](../comun/README.md).

## Lo que es aproximado

- Lo que va encima del techo está simplificado: solo se ve desde un lado en las fotos.
- Las ruedas van al ancho del juego, no a los 1 520 mm rusos.
- El texto pequeño de los costados es aproximado.
- El precio y el mantenimiento de la ficha son provisionales.
- Las ruedas van en el ancho ibérico, como todo el material del juego, y no en el suyo.
- No se ha probado en Unity.
