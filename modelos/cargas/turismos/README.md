# Turismos

Cuatro coches para el portaautomóviles [MA5](../../vagones/renfe_ma5/README.md): dos de los noventa y dos actuales. Están basados en coches reales hechos en España, sin marcas ni nombres en el modelo. Hechos con scripts de Blender, a escala real y en metros.

![Los cuatro turismos](renders/piezas.jpg)

![Por detrás](renders/detras.jpg)

## Archivos

Cada uno tiene sus tres niveles: `<Coche>_LOD0.glb`, `_LOD1.glb` y `_LOD2.glb`.

| Coche | Basado en | LOD0 | LOD1 | LOD2 | Largo × ancho × alto | Masa |
|---|---|---|---|---|---|---|
| `Utilitario_90` | Renault Clio I (Valladolid) | 2 676 | 794 | 206 | 3,71 × 1,62 × 1,40 m | 0,85 t |
| `Berlina_90` | Seat Toledo I (Martorell) | 2 704 | 807 | 192 | 4,32 × 1,66 × 1,42 m | 1,05 t |
| `Compacto_actual` | Seat Ibiza V (Martorell) | 2 668 | 777 | 191 | 4,06 × 1,78 × 1,44 m | 1,05 t |
| `Todocamino_actual` | Renault Captur II (Valladolid) | 3 009 | 1 054 | 219 | 4,23 × 1,80 × 1,58 m | 1,19 t |

Los números de cada nivel son triángulos. La anchura es sin retrovisores. `fuente/Turismos.blend` trae los cuatro.

## Piezas y color

Siguen el apartado «Cargas sueltas» del [contrato de modelos](../../../docs/contrato_modelos.md):

- `Pintura` es la chapa. **Su color se cambia en el juego**, con el color base del material `M_Pintura`; las juntas de puertas y capó se conservan. El color que trae cada GLB es solo una muestra.
- `Vehiculo` es todo lo demás: cristales, faros, parrilla, plásticos y ruedas. El techo negro del todocamino va aquí.
- `Calzos` son las cuñas de las ruedas. LOD2 no las lleva.

El **todocamino solo cabe en el piso de arriba** del MA5: abajo hay 1,46 m de altura libre. Los demás van en cualquiera de los dos.

## Medidas

Longitud, anchura, altura, batalla y masa son las de cada coche real. Las formas y los detalles están sacados de fotos, sin planos: los contornos son aproximados. Los cristales son opacos y no hay interior. Van sin matrícula, como los coches nuevos.

Fuentes de las medidas: [Clio I](https://auto-data.net/en/renault-clio-i-phase-i-1.4-i-80hp-10434), [Toledo I](https://www.auto-data.net/en/seat-toledo-i-1l-1.8-i-90hp-13557), [Ibiza V](https://www.auto-data.net/en/seat-ibiza-v-1.0-ecotsi-95hp-start-stop-29625) y [Captur II](https://www.auto-data.net/en/renault-captur-ii-1.0-tce-100hp-37825) en Auto-Data. La altura del Captur es la que da Renault sin barras en el techo.

## Volver a generarlo

```bash
cd fuente
python modelo.py && python verificar.py
python render.py piezas detras
```

Hace falta lo mismo que para la [MMC3](../../vagones/renfe_mmc3/README.md). Las medidas y el dibujo de cada coche están en `coches.py`: para añadir otro basta con una entrada más. `verificar.py` comprueba también qué coches caben en cada piso del MA5, así que antes hay que generar el vagón.

## Pendiente

- No se han probado en Unity.
