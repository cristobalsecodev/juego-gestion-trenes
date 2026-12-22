# Vehículos militares

Cuatro vehículos de transporte del Ejército español, sin armamento, para cargar en la [plataforma MM1](../../vagones/renfe_mm1/README.md). Están hechos con scripts de Blender, a escala real y en metros.

| | |
|---|---|
| ![Pegaso con lona](renders/pegaso_lona.jpg) | ![Pegaso aljibe](renders/pegaso_aljibe.jpg) |
| ![Pegaso grúa](renders/pegaso_grua.jpg) | ![Jeep](renders/jeep.jpg) |

## Archivos

Cada vehículo tiene sus tres niveles: `<Vehiculo>_LOD0.glb`, `_LOD1.glb` y `_LOD2.glb`.

| Vehículo | LOD0 | LOD1 | LOD2 | Largo × ancho × alto |
|---|---|---|---|---|
| `Pegaso_3046_Lona` | 12 718 | 4 818 | 1 136 | 6,38 × 2,98 × 2,90 m |
| `Pegaso_3046_Aljibe` | 12 992 | 5 728 | 1 196 | 6,41 × 2,98 × 2,80 m |
| `Pegaso_3046_Grua` | 11 826 | 5 394 | 1 270 | 6,97 × 2,98 × 2,83 m |
| `Jeep` | 7 418 | 2 838 | 896 | 3,29 × 1,62 × 1,71 m |

Los números de cada nivel son triángulos. El ancho cuenta los espejos: la carrocería del Pegaso mide 2,58 m. Los cuatro comparten el mismo dibujo de texturas, de 2048 px en LOD0. `fuente/Vehiculos_militares.blend` los trae todos.

## Piezas y colocación

Siguen el apartado «Cargas sueltas» del [contrato de modelos](../../../docs/contrato_modelos.md): `Vehiculo` y `Calzos`. El morro mira al extremo 1. Las ruedas no giran, porque están pensados para viajar cargados.

## Medidas

- **Pegaso 3046:** cabina, bastidor, ruedas, ejes y caja, medidos en un plano a escala 1:35 del 3046/50 ([getoutlines.com](https://getoutlines.com/blueprints/14552/pegaso-3046-heavy-truck-blueprints)). El plano no trae cotas: la escala sale de suponer 1,26 m de diámetro de rueda.
- **Toldo:** rebajado de 3,2 a 2,9 m para que el conjunto no pase de 4,3 m sobre el carril.
- **Aljibe y grúa:** el camión es el mismo; la cisterna es inventada y la grúa está interpretada a partir de fotos de una miniatura.
- **Jeep:** medidas habituales del Willys MB, sin plano.
- **Masas de `datos/cargas/`:** supuestas.

Las matrículas son inventadas.

## Volver a generarlos

Con los mismos paquetes que la MM1:

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py Pegaso_3046_Lona Pegaso_3046_Aljibe Pegaso_3046_Grua:atras Jeep
```

## Pendiente

- Los cristales son opacos y las cabinas de los Pegaso no tienen interior.
- No se han probado en Unity.
