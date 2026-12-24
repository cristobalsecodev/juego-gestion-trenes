# Renfe serie 278 «Panchorga» (7807, después 278-007)

Locomotora eléctrica para todo tipo de trenes, con tres bogies de dos ejes. Se hicieron 29 entre 1954 y 1960: la mecánica es de Baldwin y el equipo eléctrico de Westinghouse, y las montó en España la Sociedad Española de Construcción Naval. Se numeraron primero como serie 7800. Rodaron hasta 1992.

El modelo es la 278-007-0, que se conserva en Vilanova i la Geltrú, tal como estaba en el museo antes de volver a sus colores de origen: verde, con una línea amarilla que baja hacia la puerta del morro. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Costado](renders/lateral.jpg)

![Morro](renders/morro.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_278_LOD0.glb` | 89 780 | Primeros planos. Trae las animaciones |
| `Renfe_278_LOD1.glb` | 35 032 | Uso general |
| `Renfe_278_LOD2.glb` | 8 866 | Vista lejana |
| `fuente/Renfe_278.blend` | — | Los tres niveles, en colecciones, con las texturas dentro |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`, como la 252, y `Enganche_1` y `Enganche_2`, en el plano de los topes.

- Tres bogies, como la 251: `Eje_1` y `Eje_2` en `Bogie_1`, `Eje_3` y `Eje_4` en `Bogie_2`, el del centro, y `Eje_5` y `Eje_6` en `Bogie_3`. En curva, el del centro tiene que desplazarse hacia un lado respecto a la caja.
- `Pantografo_1` está plegado y `Pantografo_2`, en toma.
- Animaciones de LOD0: `Ruedas_avance` (una vuelta, en bucle), `Pantografo_1_subir` y `Pantografo_2_subir`.
- La segunda mitad es la primera girada media vuelta. Por eso los peldaños de cada esquina están en un solo lado, como en la real.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 20,193 m | Plano acotado |
| Entre pivotes seguidos | 5,817 m | Plano acotado. Del primero al tercero, 11,634 m |
| Entre ejes de un bogie | 2,82 m | Plano acotado |
| Anchura | 2,953 m | Publicada. Con el vierteaguas de la cabina, 3,01 m; con los retrovisores, 3,42 m |
| Altura del techo de la cabina | 4,10 m | Medida en el plano. La publicada es 4,115 m |
| Diámetro de rueda | 1,118 m | Medido en el plano, que da 44 pulgadas |
| Pantógrafo plegado | 4,59 m | En el plano, unos 4,46 m |
| Morro, puertas, persianas y caperuza | — | Medidos en el plano y en las fotos |

Fuentes: plano lateral acotado de la serie, [Wikipedia](https://es.wikipedia.org/wiki/Serie_278_de_Renfe) (medidas publicadas y foto de la 278-007 con la cabina de lado), [wefer.com](https://wefer.com/renfe-locomotora-electrica-serie-278/) (datos y foto del morro de frente) y [All Andorra](https://all-andorra.com/panchorga-locomotor-278-007-renfe-7807-from-1954/) (foto del morro).

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral morro cabina techo bogie
```

Todo sale en `fuente/salida/`. El pantógrafo es el de la [276](../renfe_276/README.md); las herramientas de mallas y la exportación, las de los [vagones](../../vagones/renfe_mmc3/README.md).

## Pendiente

- El equipo del techo está aproximado: en el plano y en las fotos solo se ve de perfil.
- Los rótulos pequeños del costado son supuestos; en la foto están casi borrados.
- El interior de cabina que se ve desde fuera es sencillo. La vista del maquinista usa [su propia cabina](../../cabinas/README.md).
- No se ha encontrado publicado el esfuerzo de arranque; el de la ficha es calculado.
- No se ha probado en Unity.
