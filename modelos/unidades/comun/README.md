# Molde de unidades modernas

Código común para los trenes de caja lisa y morro curvo. Lo estrenan el [102](../renfe_102/README.md) y los que vengan detrás. Cada tren aporta sus medidas, su pintura y las piezas que solo lleva él, en un único `fuente/tren.py`.

| Archivo | Qué hace |
|---|---|
| `atlas.py` | Las texturas. Reparte la hoja, pinta costados con franjas, techo, paleta, rótulos y el morro, donde cada píxel conoce su punto del espacio |
| `unidad.py` | La geometría: caja con ventanas y puertas, morro, interior, bogies, techo, montaje en tres niveles, exportación, ficha, verificación y vistas |

## Cómo se hace un tren nuevo

1. `Atlas(...)`: franjas del costado por altura, colores que cambian y rótulos.
2. `Morro(largo, lineas, regiones, pintura)`: nueve líneas, más o menos, que van de la punta a la caja completa. Las regiones recortan lunas y faros.
3. `Coche(...)` por cada coche: perfil, ventanas, puertas, filas de butacas, bogies y pantógrafos. Las distancias se toman desde el plano de enganche delantero.
4. `generar`, `ficha`, `verificar` y `vistas` hacen el resto.

Las piezas pequeñas y los pantógrafos vienen de la 440 y la 269. Sigue el [contrato de modelos](../../../docs/contrato_modelos.md).
