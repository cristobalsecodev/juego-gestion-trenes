# Mercancía en palés

Dos cargas para el vagón cerrado [JJ2](../../vagones/renfe_jj2/README.md). Como se mojan, no van en plataformas; para esas están los [bultos](../bultos/README.md). Están hechas con scripts de Blender, a escala real y en metros.

![Cajas y sacos](renders/piezas.jpg)

![Dentro del JJ2](renders/vagon.jpg)

## Archivos

Cada una tiene sus tres niveles: `<Carga>_LOD0.glb`, `_LOD1.glb` y `_LOD2.glb`.

| Carga | Qué es | LOD0 | LOD1 | LOD2 | Masa |
|---|---|---|---|---|---|
| `Palets_cajas` | Ocho palés de cajas de cartón | 1 632 | 480 | 96 | 6 t |
| `Palets_sacos` | Ocho palés de sacos de abono | 3 296 | 480 | 96 | 8 t |

Los números de cada nivel son triángulos. Las dos usan la misma textura. `fuente/Palets.blend` las trae todas.

## Piezas y colocación

Siguen el apartado «Cargas sueltas» del [contrato de modelos](../../../docs/contrato_modelos.md). `Mercancia` son las cajas o los sacos; `Palets`, la madera, que en LOD2 no se dibuja.

En el JJ2 caben seis grupos, tres a cada lado de la pared del centro. Las posiciones están en `huecos_carga_m`, en la [ficha del vagón](../../../datos/vagones/renfe_jj2.json).

## Medidas

El palé es el europeo, de 1,20 × 0,80 × 0,144 m, con el lado largo a través del vagón. Los sacos son 40 de 25 kg por palé. La masa de las cajas (750 kg por palé) es supuesta. Las marcas son inventadas.

## Volver a generarlo

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py piezas vagon
```

Hace falta lo mismo que para la [MMC3](../../vagones/renfe_mmc3/README.md). `verificar.py` comprueba también que seis grupos caben en el JJ2, así que antes hay que generar el vagón.

## Pendiente

- No se ha probado en Unity.
