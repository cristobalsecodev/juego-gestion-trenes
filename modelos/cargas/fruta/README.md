# Fruta en palés

Dos cargas para el frigorífico [Ibbs](../../vagones/interfrigo_ibbs/README.md). Están hechas con scripts de Blender, a escala real y en metros.

![Naranjas y plátanos](renders/piezas.jpg)

## Archivos

Cada una tiene sus tres niveles: `<Carga>_LOD0.glb`, `_LOD1.glb` y `_LOD2.glb`.

| Carga | Qué es | LOD0 | LOD1 | LOD2 | Masa |
|---|---|---|---|---|---|
| `Palets_naranjas` | Ocho palés de cajones de naranjas | 2 496 | 480 | 96 | 5,6 t |
| `Palets_platanos` | Ocho palés de cajas de plátanos | 1 824 | 480 | 96 | 6 t |

Los números de cada nivel son triángulos. Las dos usan la misma textura.

## Piezas y colocación

Siguen el apartado «Cargas sueltas» del [contrato de modelos](../../../docs/contrato_modelos.md). `Mercancia` es la fruta con sus cajas; `Palets`, la madera, que en LOD2 no se dibuja. En el Ibbs caben tres grupos.

## Medidas

Los palés son los de la [mercancía en palés](../palets/README.md). Las masas (700 y 750 kg por palé) son supuestas, y las marcas, inventadas.

## Volver a generarlo

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py piezas
```

Hace falta lo mismo que para la [MMC3](../../vagones/renfe_mmc3/README.md). `verificar.py` comprueba también que tres grupos caben en el Ibbs, así que antes hay que generar el vagón.

## Pendiente

- No se ha probado en Unity.
