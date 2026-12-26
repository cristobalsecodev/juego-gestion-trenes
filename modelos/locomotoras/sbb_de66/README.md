# De 6/6 de los ferrocarriles suizos, el «cocodrilo del Seetal» (15301)

Eléctrica de mercancías de 1926 con **dos grupos motores que giran enteros**, cada uno con su capó, sus topes y sus bielas; la caja, en medio, se apoya en los dos. Solo se hicieron tres, para la línea del Seetal, de Lucerna a Lenzburg. Es la 15301 como se conserva en Hochdorf: roja, con el bastidor negro y los pasamanos amarillos. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

![Bogie](renders/bogie.jpg)

![Frente](renders/morro.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `SBB_DE66_LOD0.glb` | 114 348 | Primeros planos. Trae la animación del pantógrafo y la de las ruedas, que mueve también los falsos ejes y las bielas |
| `SBB_DE66_LOD1.glb` | 39 676 | Uso general |
| `SBB_DE66_LOD2.glb` | 6 752 | Vista lejana |
| `SBB_DE66_Cabina.glb` | 11 589 | [Cabina por dentro](../../cabinas/README.md) |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`. Cada `Bogie_i` es un grupo motor completo y lleva como hijos su `Capo_i`, sus tres ejes, su falso eje (`Falso_eje_i`) y las bielas de cada costado (`Acople_izq_i`, `Acople_der_i`), como en las [Garratt](../../../docs/contrato_modelos.md#garratt). Hay un solo pantógrafo, en el centro y levantado, y una cabina en cada extremo. Los dos extremos son iguales, girados media vuelta.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 14,06 m | Wikipedia, con los topes de ahora |
| Entre pivotes | 4,15 m | Wikipedia |
| Empate de cada grupo | 4,05 m | Wikipedia |
| Entre el primer y el último eje | 10,79 m; Wikipedia da 10,80 | Fotos |
| Diámetro de rueda | 1 040 mm | Publicado |
| Anchura de la caja | 2,72 m | Fotos |
| Altura | 3,74 m al techo; el hilo, a 5,30 | Fotos |
| Caja, capós, puertas, ventanas, rejillas, viseras, barandillas y falso eje | — | Medidos en tres fotos, dos del costado derecho y una del izquierdo, calculando a la vez la posición de las cámaras: 4,5 px de error medio, unos 2 cm |
| Bajos, areneros, tuberías y equipo de techo | — | De las mismas fotos |

Fuentes: [Wikipedia](https://de.wikipedia.org/wiki/SBB_De_6/6) y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:SBB_De_6/6_15301-15303). Las fotos se han usado solo para medir y no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python`, `Pillow` y `shapely` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python modelo.py                       # textura, ficha, modelos y verificación
python modelo.py render tres_cuartos
```

Los modelos salen en `fuente/salida/`, que no se guarda en el repositorio. La mayor parte del código está en el [molde común de locomotoras](../comun/README.md).

## Lo que es aproximado

- El esfuerzo de arranque no se ha encontrado: la ficha lleva 170 kN, lo que da su masa con una adherencia del 24 %.
- El rótulo de la chapita amarilla del frente no se lee en las fotos y está simulado.
- El costado izquierdo solo se ve bien en fotos de los años noventa; lleva las mismas placas y letreros que el derecho.
- Las bielas van más separadas que las de verdad, porque las ruedas están al ancho del juego.
- No hay fotos libres del interior: la cabina es la de una eléctrica suiza de su época.
- El precio y el mantenimiento de la ficha son provisionales.
- Las ruedas van en el ancho ibérico, como todo el material del juego, y no en el suyo.
- No se ha probado en Unity.
