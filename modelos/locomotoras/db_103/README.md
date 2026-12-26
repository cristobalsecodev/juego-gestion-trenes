# DB serie 103.1 de caja corta (103 113-7)

La locomotora de los TEE y los Intercity alemanes: 145 de serie entre 1970 y 1974, seis ejes, 7440 kW y 200 km/h. Es la 103 113-7, de las de **caja corta**, en crema y rojo, tal como circula hoy. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

![Bogie](renders/bogie.jpg)

![Frente](renders/morro.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `DB_103_LOD0.glb` | 119 698 | Primeros planos. Trae las animaciones |
| `DB_103_LOD1.glb` | 39 848 | Uso general |
| `DB_103_LOD2.glb` | 6 700 | Vista lejana |
| `DB_103_Cabina.glb` | 16 001 | [Cabina por dentro](../../cabinas/README.md) |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`. Bogies de tres ejes. Los pantógrafos son de un solo brazo y pliegan con el codo hacia la cabina. Las animaciones, en LOD0, son `Ruedas_avance` y `Pantografo_1_subir` y `Pantografo_2_subir`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 19,50 m | Publicada |
| Anchura | 3,09 m | Publicada |
| Altura de la caja | 3,862 m | Publicada |
| Entre pivotes | 9,60 m | Publicado |
| Entre ejes de un bogie | 2,25 + 2,25 m | Publicado |
| Diámetro de rueda | 1250 mm | Publicado |
| Puertas, rejillas, juntas, franjas, silueta del frente y techo | — | Medidos en una foto de costado, casi sin perspectiva, de la propia 103 113-7 |

Fuentes: [Wikipedia](https://de.wikipedia.org/wiki/DB-Baureihe_103) y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:DB_Class_103). Las fotos se han usado solo para medir y no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python`, `Pillow` y `shapely` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python modelo.py                       # textura, ficha, modelos y verificación
python modelo.py render tres_cuartos
```

Los modelos salen en `fuente/salida/`, que no se guarda en el repositorio. La mayor parte del código está en el [molde común de locomotoras](../comun/README.md).

## Lo que es aproximado

- La curva del frente vista desde arriba está ajustada a ojo con fotos de tres cuartos.
- El equipo del techo está simplificado.
- El precio y el mantenimiento de la ficha son provisionales.
- Las ruedas van en el ancho ibérico, como todo el material del juego, y no en el suyo.
- No se ha probado en Unity.
