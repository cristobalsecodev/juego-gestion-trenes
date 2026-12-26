# Euro 4000, serie 335 (335.001)

Locomotora diésel-eléctrica de mercancías de seis ejes, construida en Albuixech (Valencia) por Vossloh, hoy Stadler. Es la 335.001, con la decoración lima y blanca de Captrain España, que ya llevaba en 2020. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Euro_4000_LOD0.glb` | 119 696 | Primeros planos. Trae la animación |
| `Euro_4000_LOD1.glb` | 38 940 | Uso general |
| `Euro_4000_LOD2.glb` | 7 434 | Vista lejana |
| `fuente/Euro_4000.blend` | — | Los tres niveles, en colecciones, con las texturas dentro |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`, como la 252.

- Cada bogie tiene tres ejes: `Eje_1` a `Eje_3` en `Bogie_1` y `Eje_4` a `Eje_6` en `Bogie_2`.
- Al ser diésel, no lleva pantógrafos.
- Animación de LOD0: `Ruedas_avance` (una vuelta, en bucle).
- Los dos costados son distintos. Mirando hacia el extremo 1, los calderines de aire van a la izquierda y el panel de baterías, a la derecha.
- El rótulo del costado no está en el mismo sitio en los dos lados: siempre queda más cerca de la rejilla de aire que del otro extremo.
- Los nervios del costado son geometría en LOD0 y LOD1. En LOD2 el panel es liso.

## Decoración

| Zona | Color |
|---|---|
| Cabinas y esquinas del testero | Lima, `#afd01c` |
| Costados, centro del testero y triángulo de debajo de la ventanilla | Blanco, `#dfe2e2` |
| Banda baja de la caja y faldones | Negro, `#25282b` |
| Techo | Gris, `#5d6366`, más oscuro por el hollín en el centro |
| Viga de topes | Gris azulado, `#465257` |

Los límites entre colores y el sitio y tamaño de los rótulos se han medido en las fotos. Los tonos están ajustados a ojo sobre ellas: no se ha encontrado la carta de colores. El rótulo «CAPTRAIN» con su arco de óvalos está dibujado trazo a trazo a partir de las fotos, no es el archivo de la marca.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 23,02 m | Wikipedia |
| Anchura de la caja | 2,85 m, sin contar los nervios | Wikipedia en español. Otra fuente da 2,86 |
| Altura máxima | 4,264 m | Wikipedia en español |
| Entre pivotes de bogie | 14,00 m | Wikipedia en francés, comprobado sobre foto |
| Empate de bogie | 3,60 m | Wikipedia en francés |
| Diámetro de rueda y ancho de vía | 1067 y 1668 mm | Wikipedia |
| Forma de la cabina, ventanas, puertas, rejillas, nervios y persianas | — | Medidos sobre fotos |

No se ha encontrado un plano acotado. La forma se ha sacado de tres fotos, calculando desde dónde se hizo cada una y ajustándolas a la vez a las medidas publicadas. Las tres son de unidades de la misma familia: 335.001, 335.031 y la portuguesa 6001. Por eso lo medido sobre ellas es aproximado.

Fuentes: Wikipedia [en inglés](https://en.wikipedia.org/wiki/Stadler_Euro), [en español](https://es.wikipedia.org/wiki/Serie_335) y [en francés](https://fr.wikipedia.org/wiki/Euro_4000). Fotos de referencia (Wikimedia Commons, solo enlaces):
[335.001](https://commons.wikimedia.org/wiki/File:CR335_Photo33_30A.jpg),
[335.031](https://commons.wikimedia.org/wiki/File:335.031_Granollers-Centre.jpg),
[6001 de Takargo](https://commons.wikimedia.org/wiki/File:Locomotive_6001_Takargo_2.jpg),
[335-013](https://commons.wikimedia.org/wiki/File:335-013_ECR_en_Alsasua.jpg),
[Di 12 de CargoNet](https://commons.wikimedia.org/wiki/File:CargoNet_Di_12_Euro_4000_L%C3%B8nsdal_-_Bolna.jpg),
[E 4022 de VFLI](https://commons.wikimedia.org/wiki/File:E_4022_VFLI_%2B_fret_grumes_%C3%A0_Gallargues_par_Cramos.JPG),
335 en Captrain: [335.001 en 2024](https://commons.wikimedia.org/wiki/File:Captrain_335.001_%2B_335.037_(53938768056).jpg),
[335.001 en 2020](https://commons.wikimedia.org/wiki/File:Captrain_335.001_-_49935552738.jpg),
[335.003 de frente](https://commons.wikimedia.org/wiki/File:Captrain_335.003_(52659773530).jpg),
[335.003 desde arriba](https://commons.wikimedia.org/wiki/File:Captrain_335.003_%2B_Takargo_6005_(51703810317).jpg),
[versión de Israel](https://commons.wikimedia.org/wiki/File:Euro_4000_Israel_Railways.JPG).

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral techo morro bogie calderines cola
```

Todo sale en `fuente/salida/`. `python render.py rapido LOD1 morro` hace una prueba en pocos segundos de cualquier nivel. El constructor de mallas y las luces de los renders se comparten con la 252, la 269 y la TT4.

## Pendiente

- Va limpia, con poca suciedad. Las de verdad llevan el lima desconchado y restos de otras pinturas.
- De los textos pequeños de la banda negra solo están el número, la velocidad y el nombre de la empresa, en sitios aproximados.
- Los bogies, los bajos y el equipo del techo están aproximados a partir de fotos.
- El interior de cabina que se ve desde fuera es sencillo. La vista del maquinista usa [su propia cabina](../../cabinas/README.md).
- No se ha probado en Unity.
