# DB serie 140 (E 40 128)

Locomotora eléctrica alemana de mercancías, la E 40 de la familia «unificada» de la DB: 879 unidades entre 1957 y 1973. Es la E 40 128 en su **verde botella** de origen, con el bastidor negro y el filete blanco, y el rótulo de antes de 1968, cuando pasó a llamarse serie 140. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

![Bogie](renders/bogie.jpg)

![Frente](renders/morro.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `DB_140_LOD0.glb` | 93 308 | Primeros planos. Trae las animaciones |
| `DB_140_LOD1.glb` | 31 870 | Uso general |
| `DB_140_LOD2.glb` | 5 892 | Vista lejana |
| `DB_140_Cabina.glb` | 14 870 | [Cabina por dentro](../../cabinas/README.md) |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`. Los dos pantógrafos son de rombo, pintados de rojo. Las animaciones, en LOD0, son `Ruedas_avance` y `Pantografo_1_subir` y `Pantografo_2_subir`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 16,49 m | Publicada |
| Entre pivotes | 7,90 m | Publicado |
| Empate de bogie | 3,40 m | Publicado |
| Diámetro de rueda | 1250 mm | Publicado |
| Altura de franja, ventanas, rejillas y frente | — | Medidos en fotos de costado y de frente de la E 40 128 |
| Equipo del techo | — | Situado a ojo sobre fotos de tres cuartos |

Fuentes: [Wikipedia](https://de.wikipedia.org/wiki/DB-Baureihe_E_40) y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:DB_Class_E_40). Las fotos se han usado solo para medir y no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python`, `Pillow` y `shapely` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python modelo.py                       # textura, ficha, modelos y verificación
python modelo.py render tres_cuartos
```

Los modelos salen en `fuente/salida/`, que no se guarda en el repositorio. La mayor parte del código está en el [molde común de locomotoras](../comun/README.md).

## Lo que es aproximado

- El equipo del techo y lo que hay entre los bogies están simplificados.
- Las rejillas de los dos costados se suponen iguales.
- El precio y el mantenimiento de la ficha son provisionales.
- Las ruedas van en el ancho ibérico, como todo el material del juego, y no en el suyo.
- No se ha probado en Unity.
