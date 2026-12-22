# Mercancía de acero

Siete cargas para tres vagones: las largas y los rollos de alambrón van en la [MM2](../../vagones/renfe_mm2/README.md), algunas también en la [M1](../../vagones/renfe_m1/README.md), y las bobinas de chapa en la [MMB](../../vagones/renfe_mmb/README.md). Están hechas con scripts de Blender, a escala real y en metros.

![Tren de acero con la 310](renders/tren.jpg)

![Las siete cargas](renders/piezas.jpg)

## Archivos

Cada una tiene sus tres niveles: `<Carga>_LOD0.glb`, `_LOD1.glb` y `_LOD2.glb`.

| Carga | Qué es | LOD0 | LOD1 | LOD2 | Masa | Va en |
|---|---|---|---|---|---|---|
| `Carriles_18` | 56 carriles UIC 54 de 18 m | 3 600 | 2 704 | 204 | 55,2 t | MM2 |
| `Vigas_12` | 24 vigas HEB 300 de 12,1 m | 1 200 | 1 200 | 1 056 | 34,0 t | MM2 |
| `Tubos_12` | 9 tubos de 508 mm y 12 m | 2 668 | 1 588 | 828 | 16,7 t | MM2 o M1 |
| `Palanquilla_12` | 16 barras de 130 × 130 mm y 12 m | 544 | 288 | 192 | 25,5 t | MM2 o M1 |
| `Alambron_24` | 16 rollos de alambrón | 14 384 | 3 888 | 1 536 | 24,0 t | MM2 o M1 |
| `Bobina_15` | Bobina de 1,70 m de diámetro | 1 508 | 528 | 112 | 15,0 t | MMB, en cualquier cuna |
| `Bobina_28` | Bobina de 2,25 m de diámetro | 1 508 | 528 | 112 | 28,2 t | MMB, cunas 1, 3 y 5 |

Los números de cada nivel son triángulos. Todas usan la misma textura. `fuente/Acero.blend` las trae todas.

## Piezas y colocación

Siguen el apartado «Cargas sueltas» del [contrato de modelos](../../../docs/contrato_modelos.md):

- `Acero` es la mercancía. `Calzos` es la madera que la separa del piso; las bobinas no la tienen, y LOD2 tampoco.
- Las de la MM2 y la M1 se cuelgan de `Carga` sin moverlas.
- Las bobinas se colocan en una cuna: la posición y la altura de cada una están en la [ficha de la MMB](../../../datos/vagones/renfe_mmb.json).

## Medidas

Los perfiles son los normalizados, simplificados en las curvas. La masa sale del peso por metro del perfil o del volumen de la bobina; la de los rollos de alambrón (1,5 t cada uno) es supuesta. La forma de apilar las piezas es una suposición razonable, no una copia de un tren concreto. Los diámetros de bobina son los que admite la ficha de la MMB.

## Volver a generarlo

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py piezas bobinas tren
```

Hace falta lo mismo que para la [MMC3](../../vagones/renfe_mmc3/README.md). `verificar.py` comprueba también que caben entre los teleros y que cada bobina asienta en su cuna sin atravesar nada, así que antes hay que generar los tres vagones.

## Pendiente

- Los carriles, las vigas, los tubos y la palanquilla no llevan cadenas ni cintas de amarre.
- No se ha probado en Unity.
