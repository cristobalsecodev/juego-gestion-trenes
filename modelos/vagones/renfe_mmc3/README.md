# Plataforma portacontenedores MMC3 (Sgss)

Vagón de bogies para contenedores, construido en 1974-75 y entre 1980 y 1982; el número del modelo es de los de 1980-81. Lleva hasta tres de 20 pies, o uno de 40 y otro de 20. No tiene piso: es un bastidor abierto con clavijas. Está hecho con scripts de Blender, a escala real y en metros.

La familia MMC empezó en 1971; se ha elegido la MMC3 porque es la que tiene mejor foto en el catálogo de Renfe. La MMC mide lo mismo.

![Con tres contenedores de 20 pies](renders/con_contenedores.jpg)

![Vista lateral](renders/lateral.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_MMC3_LOD0.glb` | 41 916 | Primeros planos. Trae la animación |
| `Renfe_MMC3_LOD1.glb` | 15 724 | Uso general |
| `Renfe_MMC3_LOD2.glb` | 4 552 | Vista lejana |
| `fuente/Renfe_MMC3.blend` | — | Los tres niveles, con las texturas dentro |

Con tres contenedores suma 52 506, 18 400 y 5 350 triángulos: por debajo del tope de un vagón en los tres niveles.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md): `Caja`, `Detalles`, `Bogie_1`, `Bogie_2`, `Eje_1` a `Eje_4` y `Carga`.

- `Carga` es un nodo vacío a 1,21 m, la altura donde se apoyan los [contenedores](../../cargas/contenedores/README.md). Allí están las posiciones de cada uno.
- Animación de LOD0: `Ruedas_avance` (una vuelta, en bucle).

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 19,90 m | Ficha de Renfe |
| Entre pivotes | 14,60 m | Ficha de Renfe |
| Bastidor | 18,66 × 2,10 m | Ficha de Renfe |
| Altura de apoyo | 1,21 m | Ficha de Renfe |
| Tara / carga máxima | 19,8 t / 60,2 t | Ficha de Renfe, que da también 20,0 y 60,0 t para los de 1974-75 |
| Velocidad máxima | 120 km/h | Ficha de Renfe |
| Clavijas | 10 dobles y 4 sencillas | Ficha de Renfe; la posición sale de la norma ISO |
| Vigas, traviesas y cartelas | — | Medidas en el plano y la foto de la ficha |
| Empate de bogie y radio de rueda | 2,00 m y 0,46 m | Supuestos, como en la TT4 |

**Reparto de la carga:** con tres de 20 pies, 12, 36 y 12 toneladas como máximo; con uno de 40 y otro de 20, 40 y 20.

Fuentes: catálogo de plataformas de Renfe Mercancías, página 33 ([copia en SlideShare](https://es.slideshare.net/slideshow/vagones-plataformas-renfe/14783865)), y [ficha de la MMC en Renfe Alquiler](https://grupo.renfe.com/es/es/sociedades/alquiler/nuestra-flota/vagones/portacontenedores-mmc).

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py lateral extremo tres_cuartos@Contenedor_20_Renfe,Contenedor_20_Rojo,Contenedor_20_Gris
```

`plataforma.py` reúne lo que servirá para otras plataformas de bogies: textura, topes, freno, bogie Y-21, montaje y comprobaciones. La pintura y la exportación vienen de la MM1.

## Pendiente

- El azul grisáceo está tomado de una foto descolorida: es aproximado.
- Los rótulos pequeños son de relleno. El número está dentro de la serie real, con su dígito de control.
- Las clavijas no se abaten.
- No se ha probado en Unity.
