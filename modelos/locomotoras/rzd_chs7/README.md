# ČS7 (ЧС7) de los ferrocarriles rusos (la 014)

Eléctrica de corriente continua para trenes de viajeros, hecha por Škoda en Pilsen de 1983 a 2000: 321 locomotoras de **dos secciones iguales**. Es la 014 con los dos azules, la franja blanca y la «V» roja en el frente. **El modelo es una sección**; la locomotora la forman dos, la segunda girada, como dice `secciones` en la ficha. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

![Bogie](renders/bogie.jpg)

![Frente](renders/morro.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `RZD_ChS7_LOD0.glb` | 77 875 | Primeros planos. Trae las animaciones de las ruedas y del pantógrafo |
| `RZD_ChS7_LOD1.glb` | 23 447 | Uso general |
| `RZD_ChS7_LOD2.glb` | 4 137 | Vista lejana |
| `RZD_ChS7_Cabina.glb` | 14 144 | [Cabina por dentro](../../cabinas/README.md) |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`. Las animaciones son `Ruedas_avance` y `Pantografo_1_subir`, en LOD0. Cada sección tiene su cabina y su pantógrafo. El extremo 1 es el de la cabina, con enganche automático SA-3 y sin topes; por el extremo 2 se une a la otra sección.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre enganches | 34,04 m (17,02 por sección) | Plano acotado |
| Entre pivotes | 7,90 m | Plano acotado |
| Empate de bogie | 3,20 m | Plano acotado |
| Diámetro de rueda | 1 250 mm | Plano acotado |
| Anchura de la caja | 2,98 m; 3,00 con los nervios | Plano acotado |
| Altura del techo | 4,45 m | Plano acotado |
| Frente, ventanas, puertas, franjas y techo | — | Medidos en tres fotos de la 014, de los dos costados y de tres cuartos, calculando a la vez la posición de las cámaras y ajustados después al plano; error de unos 2 cm |
| Bogie y enganche | — | De fotos de cerca |

Fuentes: [Wikipedia](https://ru.wikipedia.org/wiki/ЧС7), un plano acotado y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:ČS7). Las fotos se han usado solo para medir y no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python`, `Pillow` y `shapely` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python modelo.py                       # textura, ficha, modelos y verificación
python modelo.py render tres_cuartos
```

Los modelos salen en `fuente/salida/`, que no se guarda en el repositorio. La mayor parte del código está en el [molde común de locomotoras](../comun/README.md).

## Lo que es aproximado

- El equipo del techo está simplificado.
- Las ruedas van al ancho del juego, no a los 1 520 mm rusos.
- El texto pequeño de los costados es aproximado.
- El precio y el mantenimiento de la ficha son provisionales.
- Las ruedas van en el ancho ibérico, como todo el material del juego, y no en el suyo.
- No se ha probado en Unity.
