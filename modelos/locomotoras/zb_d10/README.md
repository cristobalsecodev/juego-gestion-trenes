# Locomotora D 10 del ferrocarril del Zillertal

Diésel hidráulica de vía estrecha con **la cabina entre dos capós desiguales**. La hizo Đuro Đaković en 1970 para las líneas de 760 mm de Yugoslavia, donde era la 740-007, y en 1980 pasó al ferrocarril del Zillertal, en el Tirol. Está como iba en 2007: roja, con la franja crema y las rayas de aviso en los testeros. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

![Bogie](renders/bogie.jpg)

![Frente](renders/morro.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `ZB_D10_LOD0.glb` | 54 002 | Primeros planos. Trae la animación de las ruedas |
| `ZB_D10_LOD1.glb` | 20 934 | Uso general |
| `ZB_D10_LOD2.glb` | 4 344 | Vista lejana |
| `ZB_D10_Cabina.glb` | 12 955 | [Cabina por dentro](../../cabinas/README.md) |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`. El extremo 1 es el del capó corto. No lleva topes: se engancha con un aro central, el `Enganche_1` y el `Enganche_2`. Hay una sola cabina, con un puesto para cada sentido.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre enganches | 12,00 m | Pintada en el costado de la máquina |
| Entre pivotes | 5,40 m | Pintada en el costado |
| Empate de bogie | 2,20 m | Wikipedia |
| Diámetro de rueda | 850 mm | Wikipedia |
| Anchura | 2,23 m la cabina y 2,36 m los testeros | Fotos; Wikipedia da 2,40 |
| Altura | 3,35 m | Wikipedia y fotos |
| Capós, cabina, visera, ventanas, puertas, franja, bastidor y testeros | — | Medidos en dos fotos, una de cada lado, calculando a la vez la posición de las cámaras: 3,5 px de error medio, unos 2 cm |
| Bogies, enganche, mangueras y depósitos | — | De las mismas fotos |

Fuentes: [Wikipedia](https://de.wikipedia.org/wiki/JŽ-Baureihe_740) y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:JŽ_740). Las fotos se han usado solo para medir y no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python`, `Pillow` y `shapely` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python modelo.py                       # textura, ficha, modelos y verificación
python modelo.py render tres_cuartos
```

Los modelos salen en `fuente/salida/`, que no se guarda en el repositorio. La mayor parte del código está en el [molde común de locomotoras](../comun/README.md).

## Lo que es aproximado

- Las ruedas van al ancho del juego, no a los 760 mm del Zillertal. Por eso los bogies son más anchos que los de verdad y las ruedas se ven más.
- El enganche es el suyo, un aro a 56 cm del carril. Para que el juego pueda unirla a los demás trenes, los puntos de enganche están a la altura de siempre.
- La toma eléctrica del telemando, las mangueras y los cables están simplificados.
- La cabina que se conduce tiene un solo puesto, mirando al capó corto; no hay fotos libres del interior.
- El precio y el mantenimiento de la ficha son provisionales.
- Las ruedas van en el ancho ibérico, como todo el material del juego, y no en el suyo.
- No se ha probado en Unity.
