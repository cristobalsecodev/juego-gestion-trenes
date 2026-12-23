# Vagón abierto Renfe XX de cuatro puertas (Ealos)

Vagón de bogies con la caja abierta y de bordes altos. Es polivalente, y uno de sus trabajos ha sido llevar troncos de eucalipto a las papeleras. Se construyeron 200 en 1983. Está hecho desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Los troncos de cerca](renders/troncos.jpg)

![Dos vagones detrás de una 333](renders/composicion_333.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_XX_LOD0.glb` | 68 970 | Primeros planos. Trae la animación |
| `Renfe_XX_LOD1.glb` | 20 454 | Uso general |
| `Renfe_XX_LOD2.glb` | 5 974 | Vista lejana |
| `fuente/Renfe_XX.blend` | — | Los tres niveles, en colecciones, con las texturas dentro |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px, y 2048 × 1024 px para la madera. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md): `Caja`, `Detalles`, `Carga`, `Bogie_1` y `Bogie_2`, y `Eje_1` a `Eje_4`. El extremo 1 es el más cercano al volante amarillo del freno.

- **`Carga`** son los troncos, con su propio material. Van atravesados y asoman unos 30 cm sobre el borde, como en las fotos. Solo están modelados los de arriba: debajo hay un fondo oscuro que no llega a verse.
- `Carga` tiene la deformación **`Vaciado`**: 0 = lleno, 1 = queda una sola capa sobre el piso. Los troncos bajan enteros, sin aplastarse.
- **Para dejarlo vacío del todo se oculta `Carga`**. El interior está modelado, con el piso de chapa ondulada. En esto se distingue de las tolvas, donde `Vaciado` = 1 ya es vacía.
- La animación `Ruedas_avance` da una vuelta y se repite en bucle.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 14,04 m | Ficha de Renfe |
| Entre pivotes de bogie | 9,00 m | Ficha de Renfe |
| Altura del borde y del piso | 3,24 m y 1,23 m | Ficha de Renfe |
| Interior | 12,80 × 2,76 × 2,00 m | Ficha de Renfe |
| Tara, carga máxima y volumen | 23,2 t, 56,8 t y 70 m³ | Ficha de Renfe |
| Puertas, montantes y chapas | — | Medidos en el plano de la ficha. El hueco dibujado es algo mayor que los 1,80 m útiles que indica |
| Cartelas, cierres, bisagras y rótulos | — | Situados a partir de fotos |
| Anchura total | 3,05 m | Supuesta: la interior más el grueso de los montantes |
| Empate de bogie | 2,00 m | El de la TT4: los dos llevan bogies Y-21 |
| Diámetro de rueda | 920 mm | Supuesto |
| Separación entre topes | 1,95 m | Supuesta |

Fuentes: ficha «Abiertos. Bordes máximos. Cuatro puertas», tipo XX, del catálogo de Renfe Mercancías, [publicado en Slideshare](https://www.slideshare.net/BernabMalo/vagones-abiertos-renfe) (página 53.1); la [página de Renfe Alquiler](https://grupo.renfe.com/es/es/sociedades/alquiler/nuestra-flota/vagones/abiertos-xx); fotos del [287.139 en Meijo Ferroviario](http://meijoferroviario.blogspot.com/2015/11/los-vagones-de-mercancias-abiertos-de.html); y el hilo [«Vagones de mercancías abiertos en Renfe»](https://www.escalan.es/thread-3799.html) de Escalan, que trae un tren cargado de eucalipto. Solo se enlazan; no se incluye ninguna imagen suya.

La decoración es la verde, con el bastidor gris. El número 32 71 5928 364-4 (XX 287.064) está dentro de la serie real y su dígito de control es correcto, pero no copia un vagón concreto.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral extremo extremo2 puerta troncos arriba_vacio composicion
```

Todo sale en `fuente/salida/`. El bogie y el constructor de mallas son los de la TT4, y la pintura y la exportación, los de la MM1 (`comun.py`).

## Pendiente

- Las puertas no se abren.
- El bogie es el de la TT4, con los huecos del larguero solo oscurecidos. En las fotos, el larguero está calado de verdad.
- Los bajos (depósito, freno y palancas) están simplificados.
- El logotipo de «renfe Mercancías» está escrito con una letra parecida, no con la original.
- No se ha probado en Unity.
