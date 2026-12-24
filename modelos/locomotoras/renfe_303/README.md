# Renfe serie 303 (10332, después 303-032)

Locomotora diésel de maniobras, con motor Sulzer de 350 CV y tres ejes unidos por bielas. Se hicieron 202 entre 1953 y 1966, en los talleres de MTM y de Babcock & Wilcox. No pasa de 45 km/h.

El modelo es la 303-032-7 con la pintura verde y amarilla y los testeros a rayas. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Costado](renders/lateral.jpg)

![Por detrás](renders/detras.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_303_LOD0.glb` | 39 775 | Primeros planos. Trae la animación |
| `Renfe_303_LOD1.glb` | 16 225 | Uso general |
| `Renfe_303_LOD2.glb` | 3 889 | Vista lejana |
| `fuente/Renfe_303.blend` | — | Los tres niveles, en colecciones, con las texturas dentro |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md), con una diferencia: no lleva bogies.

- `Eje_1`, `Eje_2` y `Eje_3` son hijos de la raíz y no giran en las curvas. El origen está a media distancia entre el primero y el último.
- `Acople_izq` y `Acople_der` son las bielas, con el mismo nombre que en las locomotoras de vapor. La derecha va un cuarto de vuelta por delante de la izquierda.
- Animación de LOD0: `Ruedas_avance`, una vuelta en bucle, con los tres ejes y las dos bielas.
- `Enganche_1` y `Enganche_2` están en el plano de los topes. `Cristales` va aparte, como en la 252.
- El capó del motor va delante. El armario con persianas que hay junto a la cabina solo está en el lado derecho, como en la real.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 9,80 m | Plano acotado. Otras fuentes dan 9,73 m |
| Entre ejes | 2,00 y 2,20 m | Plano acotado |
| Capó, cabina y caja de atrás | 4,30, 2,50 y 0,60 m | Plano acotado |
| Anchura | 3,04 m | La publicada es 3,03 m |
| Altura | 4,187 m | Publicada |
| Diámetro de rueda | 1,20 m | Publicado; coincide con el plano |
| Alturas, puertas, ventanas, persianas y rodaje | — | Medidos en el plano y en las fotos |

Fuentes: [Derby Sulzers](https://www.derbysulzers.com/spain.html) (plano acotado, descripción técnica de 1954, foto de la cabina por dentro y fotos de la 303-032 y de otras de la serie), [Wikipedia](https://es.wikipedia.org/wiki/Serie_303_de_Renfe) (datos y medidas) y Listadotren (la longitud de 9,73 m, vista solo en el resumen del buscador).

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos derecha detras lateral cabina arriba bielas
```

Todo sale en `fuente/salida/`. Las herramientas de mallas y la exportación son las de los [vagones](../../vagones/renfe_mmc3/README.md).

## Pendiente

- El plano es de la primera entrega y la caja de atrás sale más estrecha: la del modelo está medida en las fotos, donde llega casi al ancho de la cabina.
- No hay foto de la 303-032 por detrás ni por la derecha: esas partes salen de otras de la serie.
- Los rótulos pequeños del costado son supuestos, y los bajos entre ruedas están simplificados.
- El interior de cabina que se ve desde fuera es sencillo. La vista del maquinista usa [su propia cabina](../../cabinas/README.md).
- No se ha probado en Unity.
