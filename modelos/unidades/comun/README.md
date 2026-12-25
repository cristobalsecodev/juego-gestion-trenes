# Molde de unidades modernas

Código común para los trenes de caja lisa y morro curvo. Lo estrenan el [102](../renfe_102/README.md) y los que vengan detrás. Cada tren aporta sus medidas, su pintura y las piezas que solo lleva él, en un único `fuente/tren.py`.

| Archivo | Qué hace |
|---|---|
| `atlas.py` | Las texturas. Reparte la hoja, pinta costados con franjas, techo, paleta, rótulos y el morro, donde cada píxel conoce su punto del espacio |
| `unidad.py` | La geometría: caja con ventanas y puertas, morro, interior, bogies, techo, montaje en tres niveles, exportación, ficha, verificación y vistas |
| `locomotora.py` | El modo locomotora: dos cabinas iguales, topes, bogie Alco de tres ejes, ficha y verificación. Lo estrena la [321](../../locomotoras/renfe_321/README.md) |

## Cómo se hace un tren nuevo

1. `Atlas(...)`: franjas del costado por altura, colores que cambian y rótulos.
2. El frente, de una de estas dos clases. Las regiones recortan lunas y faros.
   - `Morro(largo, lineas, regiones, pintura)`, para los puntiagudos: líneas que van de la punta a la caja completa. `lineas_de` las calcula para los morros redondeados.
   - `Testero(seccion, perfil, fondo, regiones, pintura)`, para los planos con las esquinas redondas o con anillo de goma. Admite rótulos pintados en la chapa.
3. `Coche(...)` por cada coche: perfil, ventanas, puertas, filas de butacas, bogies y pantógrafos. Si el tren es articulado y el bogie extremo no es igual que el compartido, `emp` y `bogie` admiten una pareja. Con `bajo` el centro del coche tiene el piso más bajo, como en la [599](../renfe_599/README.md). Las distancias se toman desde el plano de enganche delantero.
4. Remates que ya están hechos: `redonda` y `curva` suavizan lunas y faros, `optica` pone un faro con su parábola, `enganche` el enganche automático, `quitapiedras` la pala del morro y `marca` un letrero sobre la chapa curva. `lados` guarda varios dibujos del costado en la misma textura. `cubeta` y `foco_led` hacen los faros hundidos con focos sueltos, y `pon_letrero` pone un rótulo en el costado del morro.
5. `Coche(enrasado=True)` incrusta en la chapa las ventanas, bandas y rótulos, para que no parpadeen de lejos. Úsalo en los trenes nuevos: lo pide el [contrato](../../../docs/contrato_modelos.md#sin-parpadeos). `placas` añade zonas de color lisas y `huecos` abre el paso de los bogies donde haga falta.
6. `generar`, `ficha`, `verificar` y `vistas` hacen el resto.

Las piezas pequeñas y los pantógrafos vienen de la 440 y la 269. Sigue el [contrato de modelos](../../../docs/contrato_modelos.md).
