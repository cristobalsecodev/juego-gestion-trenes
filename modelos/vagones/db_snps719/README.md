# Plataforma para troncos Snps 719 (DB)

Plataforma alemana de bogies con ocho parejas de teleros altos por costado, para troncos, tubos y otras cargas largas. El modelo trae cuatro pilas de troncos. Está hecha con scripts de Blender, a escala real y en metros.

![Tres cuartos](renders/tres_cuartos.jpg)

![Testero](renders/extremo.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `DB_Snps719_LOD0.glb` | 46 596 | Primeros planos. Trae las animaciones |
| `DB_Snps719_LOD1.glb` | 15 736 | Uso general |
| `DB_Snps719_LOD2.glb` | 4 620 | Vista lejana |

Los números cuentan los troncos.
## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md): `Caja`, `Detalles`, `Bogie_1`, `Bogie_2`, `Eje_1` a `Eje_4` y `Carga`.

- `Carga` son los troncos: cuatro pilas de 64 a 70, unos 65 m³ de madera. Se oculta para llevarla vacía.
- Animación de LOD0: `Ruedas_avance` (una vuelta, en bucle).

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 20,84 m | Catálogo de DB Cargo |
| Piso | 19,00 × 2,723 m | Catálogo de DB Cargo |
| Alto de los teleros | 2,00 m | Catálogo de DB Cargo |
| Tara / carga máxima | 24,99 t / 63 t | Catálogo de DB Cargo, línea D |
| Entre pivotes | 15,80 m | Ficha de un modelo a escala, en hellertal.startbilder.de |
| Altura del piso y radio de rueda | 1,26 m y 0,46 m | Supuestos |
| Vientre del bastidor, testeros y teleros por dentro | — | Supuestos |

Fuente: [ficha del Snps 719](https://gueterwagenkatalog.dbcargo.com/catalogue/by-wagon-category/s-bogie-flat-wagons-with-indirect-fastening-equipment/Snps-719-0-9121094).

## Volver a generarlo

Hace falta lo mismo que para la [MMC3](../renfe_mmc3/README.md), con la que comparte código.

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral extremo
```

Antes hay que tener las texturas de la [XX](../renfe_xx/README.md): los troncos son los suyos.

## Pendiente

- Solo lleva madera. Por medidas también le cabrían los [tubos y las vigas](../../cargas/acero/README.md).
- No lleva cinchas sobre los troncos.
- El número y los rótulos pequeños son inventados.
- No se ha probado en Unity.
