# Renfe serie 151F «Santa Fe» (151F-3101)

La locomotora de vapor más potente que hubo en España: cinco ejes acoplados, tres cilindros y casi 4000 caballos. La Maquinista construyó 22 en Barcelona entre 1942 y 1946 para los carbones de León. Se conserva la primera, en Vilanova i la Geltrú. Está como allí: **negra con la traviesa, las bielas y los filetes rojos**, pero con el ténder de carbón. Está hecha con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Costado derecho](renders/lateral_dcho.jpg)

![Mecanismo](renders/mecanismo.jpg)

![Frente](renders/frente.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Nivel | Máquina | Ténder | Para qué |
|---|---|---|---|
| LOD0 | 80 828 | 33 200 | Primeros planos. Trae las animaciones |
| LOD1 | 32 136 | 11 214 | Uso general |
| LOD2 | 7 114 | 3 674 | Vista lejana |

Las cifras son triángulos. Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md), en su apartado de locomotoras de vapor. La máquina y el ténder son modelos separados.

- **Ejes**: el 1 va en `Bogie_1` y el 7 en `Bogie_2`, que son bogies de un solo eje. Los cinco acoplados, del 2 al 6, cuelgan de la raíz. Los cilindros de fuera mueven el del centro.
- **Bielas**: `Acople`, `Motriz`, `Cruceta`, `Excentrica`, `Corredera`, `Radio`, `Palanca`, `Bieleta` y `Vastago`, en los dos costados. Encajan en toda la vuelta con menos de 1 cm de holgura.
- **Animaciones de LOD0**: `Ruedas_avance` y `Ruedas_libres_avance`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Entre los ejes acoplados extremos | 7,20 m | Publicada |
| Entre los ejes extremos, máquina sola y con ténder | 13,50 y 22,20 m | Publicadas |
| Ruedas acopladas y carrera | 1,56 m y 750 mm | Publicadas |
| Masas de máquina y ténder, y adherente | 140, 63 y 105 t | Publicadas |
| Altura | 4,436 m | Publicada |
| Longitud entre topes, con ténder | 25,65 m | Medida en foto |
| Caldera, domos, cabina, deflectores, ténder y reparto de los ejes | — | Medidos en la foto lateral de fábrica |

Fuentes: [Locobase](https://www.steamlocomotive.com/locobase.php?country=Spain&wheel=2-10-2), [Trenes y tiempos](http://trenesytiempos.blogspot.com/2024/05/la-traccion-vapor-en-renfe-clxvii-las.html), de donde son las fotos de fábrica consultadas, y [Museu del Ferrocarril de Catalunya](https://museudelferrocarril.org/es/colecciones/coleccion.asp?cat=%27Locomotoras+de+vapor%27&id=25). Ninguna foto se incluye aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral_dcho frente
```

Las bielas, los topes, los bogies del ténder y el montaje salen del código de la [242F](../renfe_242f/README.md), y el atlas, del [molde de unidades](../../unidades/comun/README.md). Si se tocan, hay que comprobar también esta.

## Lo que es aproximado

- La distribución de fuera es una Walschaerts como la de la 242F. La real mandaba válvulas de asiento por levas.
- El cilindro de dentro está, pero no se mueve: apenas se ve.
- Los números de las placas pequeñas y la carga de carbón son supuestos.
- No se ha probado en Unity.
