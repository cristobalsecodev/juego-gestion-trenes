# Renfe serie 289 (289-020)

Locomotora eléctrica bitensión, de 1500 y 3000 voltios, construida entre 1969 y 1972 con licencia de Mitsubishi. Nació como serie 8900 y de ella salió la 269, con la que comparte la caja. Está como la 289-020 conservada: **verde con línea amarilla**, el escudo de alas con su número antiguo, 8920, y las rejillas plateadas. Está hecha con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

![Escudo](renders/escudo.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_289_LOD0.glb` | 93 872 | Primeros planos. Trae las animaciones |
| `Renfe_289_LOD1.glb` | 34 752 | Uso general |
| `Renfe_289_LOD2.glb` | 8 480 | Vista lejana |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Las mismas que la [269](../renfe_269/README.md), con las mismas animaciones: `Ruedas_avance`, `Pantografo_1_subir` y `Pantografo_2_subir`. Sigue el [contrato de modelos](../../../docs/contrato_modelos.md).

## Medidas

Publicadas: 17,27 m entre topes, 3,126 m de ancho, 3,68 m de alto, ruedas de 1250 mm, 84 t y 3100 kW. Son las de la 269 salvo el peso, así que la geometría se toma de ella. La distancia entre pivotes y el empate no están publicados para la 289 y son también los de la 269. La pintura, el escudo, las placas y los cuatro faros blancos siguen una foto de la 289-020.

Fuentes: [Wefer](https://wefer.com/es/renfe-locomotora-electrica-serie-289/), [ASAFAL](https://asafal.es/locomotoras-electricas-renfe-269-289/), [Wikipedia](https://es.wikipedia.org/wiki/Serie_269_de_Renfe) y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Renfe_Class_289), que no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral techo escudo
```

El código es el de la 269: `base.py` lo lee y le cambia las líneas que distinguen a la 289. Si se toca la 269 y algún cambio deja de encajar, avisa con un error.

## Lo que es aproximado

- Los equipos del techo y de debajo son los de la 269.
- El esfuerzo de arranque es supuesto.
- No se ha probado en Unity.
