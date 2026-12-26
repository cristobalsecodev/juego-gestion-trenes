# Bultos y envases

Seis cargas para dar variedad a la mercancía en palés. Van en los vagones cerrados [JJ2](../../vagones/renfe_jj2/README.md) y [J-300.000](../../vagones/renfe_j300000/README.md) y también a la vista, en las plataformas [M1](../../vagones/renfe_m1/README.md) y [MM2](../../vagones/renfe_mm2/README.md). Están hechas con scripts de Blender, a escala real y en metros.

![Las seis cargas](renders/piezas.jpg)

![En una M1 y una MM2](renders/tren.jpg)

## Archivos

Cada una tiene sus tres niveles: `<Carga>_LOD0.glb`, `_LOD1.glb` y `_LOD2.glb`.

| Carga | Qué es | LOD0 | LOD1 | LOD2 | Masa |
|---|---|---|---|---|---|
| `Bidones` | Dieciséis bidones de 200 litros, de cuatro colores | 3 248 | 592 | 264 | 3,2 t |
| `Depositos_1000` | Seis depósitos de 1 000 litros con su jaula de tubo | 3 060 | 360 | 72 | 6,4 t |
| `Cajones_madera` | Cinco cajones de embalaje con maquinaria | 1 500 | 420 | 60 | 6 t |
| `Palets_lona` | Ocho palés tapados con lonas de cuatro colores | 2 976 | 544 | 48 | 6 t |
| `Sacas` | Seis sacas de cuarzo o de sal, de 1 000 kg | 3 012 | 516 | 72 | 6 t |
| `Bobinas_cable` | Cuatro bobinas de cable, negro o naranja | 2 096 | 624 | 272 | 5,6 t |

Los números de cada nivel son triángulos. Todas usan la misma textura. `fuente/Bultos.blend` las trae todas.

## Piezas y colocación

Siguen el apartado «Cargas sueltas» del [contrato de modelos](../../../docs/contrato_modelos.md). `Mercancia` es el bulto con sus cinchas; `Palets`, la madera de debajo: palés, patines o cuñas. LOD2 no lleva `Palets`: el bulto baja hasta el piso.

Ninguna pasa de 3,22 m de largo ni de 2,48 m de ancho, así que valen para todos los `huecos_carga_m` de los cerrados. En una plataforma van en fila. Las reglas las mezclan dentro de un mismo vagón, porque la mercancía lleva `mezcla` en `datos/mercancias.json`.

## Medidas

Los envases tienen las medidas corrientes: bidón de 0,58 × 0,88 m, depósito de 1,2 × 1,0 × 1,16 m, europalé de 1,2 × 0,8 m. Los cajones, las bobinas y todas las masas son supuestos. Las marcas son inventadas.

La idea de qué envases hacer salió de mirar la colección [SimReady de NVIDIA](https://huggingface.co/datasets/nvidia/simready-assets). No se ha usado ninguno de sus modelos ni de sus texturas.

## Volver a generarlo

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py piezas detalle tren
```

Hace falta lo mismo que para la [MMC3](../../vagones/renfe_mmc3/README.md). `verificar.py` comprueba también que caben en los cuatro vagones y que, llenos, no pasan de su tope de triángulos.

## Pendiente

- No se ha probado en Unity.
