# Plataforma Renfe PMM

Plataforma de cuatro ejes para carros de combate, la que usa hoy el Ejército para mover los suyos en tren. Hace falta para el Leopardo 2E: pesa 63 t y la [MM1](../renfe_mm1/README.md) admite 60. Está hecha desde cero con scripts de Blender, a escala real y en metros, en verde militar.

![Con un Leopardo 2E](renders/con_leopardo.jpg)

![De lado](renders/lateral_con_leopardo.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_PMM_LOD0.glb` | 38 880 | Primeros planos. Trae la animación de las ruedas |
| `Renfe_PMM_LOD1.glb` | 11 916 | Uso general |
| `Renfe_PMM_LOD2.glb` | 3 324 | Vista lejana |
| `fuente/Renfe_PMM.blend` | — | Los tres niveles, en colecciones, con las texturas dentro |

Las texturas de LOD0 son de 4096 × 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas y carga

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md): `Caja`, `Detalles`, `Bogie_1` y `Bogie_2`, y `Eje_1` a `Eje_4`. La animación `Ruedas_avance` da una vuelta y se repite en bucle.

**`Carga`** es un nodo vacío en el centro del piso. De él se cuelga un vehículo, sin moverlo: el Leopardo 2E o el Pizarro, que están con los [carros de combate](../../cargas/carros/README.md). Con cualquiera de los dos, el conjunto respeta el tope de triángulos de un vagón.

La carga máxima depende de la línea: 68,9 t en las de categoría D3 o D4, y 58,9 t en las C y D2. **Por estas últimas no puede pasar un Leopardo.**

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Entre pivotes de bogie | 7,26 m | Rótulo del vagón |
| Largo útil con los testeros abatidos | 12,50 m | Rótulo |
| Largo útil con los testeros levantados | 11,46 m | Medido en fotos |
| Ancho del piso | 2,96 m | Sale de los 37,0 m² rotulados |
| Tara y carga máxima | 21,1 t y 68,9 t | Rótulos |
| Velocidad máxima | 120 km/h | Rótulo |
| Longitud entre topes | 12,96 m | Estimada en fotos: puede variar unos 30 cm |
| Altura del piso | 1,20 m | Medida en fotos, aproximada |
| Diámetro de rueda | 920 mm | Medido en fotos, aproximado |

Fuentes:

- Fotos del tren de los Leopardo de la Brigada Extremadura XI en [defensa.com](https://www.defensa.com/galeria/imagenes-despliegue-tren-leopard-brigada-extremadura-xi).
- Fotos de los trenes militares de Renfe en [Contando Estrelas](https://www.outono.net/elentir/2020/10/28/el-transporte-de-unidades-acorazadas-del-ejercito-espanol-mediante-trenes-de-renfe/).
- Hilo de [ForoTrenes](https://www.forotrenes.com/foro/viewtopic.php?t=2147&p=848101) sobre estos vagones.
- Como comparación, la [Rmms 664](https://gueterwagenkatalog.dbcargo.com/catalogue/by-wagon-category/r-bogie-flat-wagons-with-4-wheelsets/Rmms-664-9120856) alemana, con el piso a 1,235 m.

Solo se enlazan; no se incluye ninguna imagen suya. La numeración (PMM ce3.073, 83 71 397 1 047-4) sigue la forma de la serie, pero no está comprobado que corresponda a un vagón real.

## Volver a generarlo

Con los mismos paquetes que la [MM1](../renfe_mm1/README.md#volver-a-generarlo):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos bogie extremo
python render.py tres_cuartos@Leopard_2E   # con carga
```

Todo sale en `fuente/salida/`.

## Pendiente

- No se ha encontrado un plano: la longitud entre topes, los bajos y el bogie salen de fotos.
- El piso de chapa estriada es una suposición; en las fotos lo tapa la carga.
- Los testeros no se abaten.
- Los vehículos van calzados, pero sin cadenas de amarre.
- No se ha probado en Unity.
