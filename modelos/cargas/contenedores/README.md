# Contenedores

Cinco contenedores marítimos para la [portacontenedores MMC3](../../vagones/renfe_mmc3/README.md): tres de 20 pies y dos de 40. Están hechos con scripts de Blender, a escala real y en metros.

![Tren de contenedores detrás de una 252](renders/tren.jpg)

![Los cinco contenedores](renders/fila.jpg)

## Archivos

Cada uno tiene sus tres niveles: `<Contenedor>_LOD0.glb`, `_LOD1.glb` y `_LOD2.glb`.

| Contenedor | LOD0 | LOD1 | LOD2 | Largo × ancho × alto | Vacío | Masa máxima |
|---|---|---|---|---|---|---|
| `Contenedor_20_Renfe`, `_20_Rojo`, `_20_Gris` | 3 530 | 892 | 266 | 6,058 × 2,438 × 2,591 m | unas 2,3 t | 24 t |
| `Contenedor_40_Azul`, `_40_Verde` | 3 994 | 1 236 | 266 | 12,192 × 2,438 × 2,591 m | unas 3,8 t | 30,5 t |

Los números de cada nivel son triángulos. Cada contenedor trae su propia textura. `fuente/Contenedores.blend` los trae todos.

## Colocación

Siguen el apartado «Cargas sueltas» del [contrato de modelos](../../../docs/contrato_modelos.md), con una sola pieza, `Contenedor`. Se hacen hijos del nodo `Carga` del vagón y se desplazan a lo largo hasta que caen sobre las clavijas:

| Carga de la MMC3 | Posición a lo largo (m) |
|---|---|
| Tres de 20 pies | −6,096 · 0 · +6,096 |
| Uno de 40 y uno de 20 | −3,048 el de 40 y +6,096 el de 20, o al revés |

Las puertas miran al extremo 2 (+Y en Blender); se pueden girar 180°.

## Medidas y fuentes

- Medidas y posición de las cantoneras: norma ISO 668.
- La decoración amarilla, blanca y azul de Renfe sigue una foto de la ficha del vagón MMC3 en el [catálogo de plataformas de Renfe](https://es.slideshare.net/slideshow/vagones-plataformas-renfe/14783865).
- Las empresas y las matrículas de los otros cuatro son inventadas. Los dígitos de control son correctos.

## Volver a generarlo

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py fila tren
```

Hace falta lo mismo que para la [MMC3](../../vagones/renfe_mmc3/README.md). `verificar.py` comprueba también que cada cantonera cae sobre una clavija del vagón.

## Pendiente

- Las puertas no se abren.
- No se ha probado en Unity.
