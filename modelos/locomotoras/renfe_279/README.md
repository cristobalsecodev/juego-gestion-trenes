# Renfe serie 279 (279-009)

Locomotora eléctrica bitensión, de 1500 y 3000 voltios. Fue la primera de la familia japonesa de Renfe: 16 máquinas de 1967 y 1968, nacidas como serie 7900, de las que salieron la 289 y la 269. Está como la 279-009, la última que siguió en servicio: **verde con línea amarilla**, las rejillas claras y el escudo de alas con su número antiguo, 7909. Está hecha con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

![Faros y escudo](renders/faros.jpg)

![Techo](renders/techo.jpg)

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_279_LOD0.glb` | 95 448 | Primeros planos. Trae las animaciones |
| `Renfe_279_LOD1.glb` | 35 408 | Uso general |
| `Renfe_279_LOD2.glb` | 8 324 | Vista lejana |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Las mismas que la [269](../renfe_269/README.md), con las mismas animaciones: `Ruedas_avance`, `Pantografo_1_subir` y `Pantografo_2_subir`. Sigue el [contrato de modelos](../../../docs/contrato_modelos.md).

Lo que la distingue de la [289](../renfe_289/README.md) son los faros: tres pequeños abajo y tres en el techo, con uno grande en el centro.

## Medidas

Publicadas: 17,27 m entre topes, 3,126 m de ancho, 3,68 m de alto, ruedas de 1250 mm, 80 t y 2700 kW. La caja tiene las medidas de la 269, así que la geometría se toma de ella. La distancia entre pivotes y el empate no están publicados para la 279 y son también los de la 269. Los faros, el escudo y la pintura siguen fotos de la 279-009, la 279-011 y la 279-016.

Fuentes: [Wefer](https://wefer.com/es/renfe-locomotora-electrica-serie-279/) y [Wikipedia](https://es.wikipedia.org/wiki/Serie_279_de_Renfe). Ninguna foto se incluye aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral techo faros
```

El código es el de la 269 con los cambios de la 289 y los suyos. Si se toca una de las dos y algún cambio deja de encajar, avisa con un error.

## Lo que es aproximado

- Los equipos del techo y de debajo son los de la 269.
- El esfuerzo de arranque es supuesto.
- No se ha probado en Unity.
