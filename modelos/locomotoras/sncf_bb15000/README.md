# SNCF BB 15000 (BB 15001)

Eléctrica francesa de la familia «nez cassé», la del **morro quebrado** que dibujó Paul Arzens: 65 unidades de 1971 a 1978 para los rápidos de París a Estrasburgo. Es la BB 15001 con los colores de los TEE: gris, rojo y filetes naranjas. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

![Bogie](renders/bogie.jpg)

![Frente](renders/morro.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `SNCF_BB15000_LOD0.glb` | 84 762 | Primeros planos. Trae las animaciones de las ruedas y del pantógrafo |
| `SNCF_BB15000_LOD1.glb` | 26 158 | Uso general |
| `SNCF_BB15000_LOD2.glb` | 5 536 | Vista lejana |
| `SNCF_BB15000_Cabina.glb` | 12 586 | [Cabina por dentro](../../cabinas/README.md) |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`. Las animaciones son `Ruedas_avance` y `Pantografo_1_subir`, en LOD0. Lleva **un solo pantógrafo**, como la real, así que no existe `Pantografo_2`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 17,48 m | Publicada |
| Entre pivotes | 9,69 m | Publicado |
| Empate de bogie | 2,80 m | Publicado |
| Diámetro de rueda | 1 250 mm | Publicado |
| Anchura de la caja | 2,95 m; 3,00 m en la cornisa | Medida en foto |
| Altura del techo | 3,70 m | Medida en foto |
| Perfil del morro, ventanas, rejillas, franjas y bogies | — | Medidos en dos fotos de costado de la 15002 y una de frente de la 15001, calculando a la vez la posición de las tres cámaras; error de unos 3 cm |

Fuentes: [Wikipedia](https://fr.wikipedia.org/wiki/BB_15000) y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:SNCF_Class_BB_15000). Las fotos se han usado solo para medir y no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python`, `Pillow` y `shapely` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python modelo.py                       # textura, ficha, modelos y verificación
python modelo.py render tres_cuartos
```

Los modelos salen en `fuente/salida/`, que no se guarda en el repositorio. La mayor parte del código está en el [molde común de locomotoras](../comun/README.md).

## Lo que es aproximado

- El equipo del techo y lo que va bajo la caja entre los bogies están simplificados.
- El texto pequeño de los costados es aproximado y el emblema redondo de la SNCF está dibujado a mano.
- El precio y el mantenimiento de la ficha son provisionales.
- Las ruedas van en el ancho ibérico, como todo el material del juego, y no en el suyo.
- No se ha probado en Unity.
