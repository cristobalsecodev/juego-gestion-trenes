# Portaautomóviles MA5 (Laaes)

Vagón de dos pisos para llevar coches. Renfe lo formó en 1995 uniendo de dos en dos vagones J2 de dos ejes, así que son dos mitades iguales que nunca se separan. Está hecho con scripts de Blender, a escala real y en metros.

![Cargado con coches de los noventa](renders/noventa.jpg)

![Cargado con coches actuales](renders/actuales.jpg)

![Vista lateral](renders/lateral.jpg)

Más vistas en [`renders/`](renders).

## Archivos

El modelo es **una mitad**; el vagón la usa dos veces.

| Archivo | Triángulos por mitad | Vagón vacío | Lleno, como mucho | Para qué |
|---|---|---|---|---|
| `Renfe_MA5_LOD0.glb` | 14 548 | 29 096 | 63 318 | Primeros planos. Trae la animación |
| `Renfe_MA5_LOD1.glb` | 5 076 | 10 152 | 21 292 | Uso general |
| `Renfe_MA5_LOD2.glb` | 1 648 | 3 296 | 5 846 | Vista lejana |
| `fuente/Renfe_MA5.blend` | — | — | — | Los tres niveles, con las texturas dentro |

## Cómo se monta

Sigue el apartado «Vagones de dos mitades» del [contrato de modelos](../../../docs/contrato_modelos.md):

- La segunda mitad va girada 180°. Las posiciones están en `mitades`, en la [ficha](../../../datos/vagones/renfe_ma5.json). Las dos se unen por su `Enganche_2`.
- Piezas de cada mitad: `Caja`, `Detalles`, `Eje_1`, `Eje_2`, `Carga`, `Enganche_1`, `Enganche_2` y, en LOD0, `Mallas` (la tela metálica, con transparencia por recorte).
- Animación de LOD0: `Ruedas_avance` (una vuelta, en bucle).

## Los coches

Caben **doce**: tres por piso en cada mitad. Los [turismos](../../cargas/turismos/README.md) se cuelgan de `Carga` y se reparten según su longitud en el tramo que da `pisos`:

| Piso | Largo útil por mitad | Altura libre | Qué cabe |
|---|---|---|---|
| Abajo | 12,79 m | 1,46 m | Utilitarios y berlinas; como mucho dos berlinas de 4,32 m |
| Arriba | 13,22 m | Sin límite en el modelo | Cualquiera; tres berlinas entran justas |

En la mitad girada, para que todos los coches miren al mismo lado, también hay que girar los coches 180°. La carga completa pesa como mucho 13,4 t.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 27,00 m | Ficha de Renfe |
| Entre ejes de cada mitad | 8,62 m | Ficha de Renfe |
| Altura total | 3,61 m | Ficha de Renfe |
| Altura de los pisos | 1,22 m y 2,81 m | Ficha de Renfe |
| Largo de los pisos y ancho útil | 25,68 m, 26,52 m y 2,75 m | Ficha de Renfe |
| Tara y carga máxima | 27,7 t y 21,5 t | Ficha de Renfe |
| Velocidad máxima | 100 km/h | Ficha de Renfe |
| Costados, huecos y barandas | — | Medidos en el plano y la foto de la ficha |
| Mecanismo del extremo, frenos y unión central | — | Estimados: la ficha apenas los enseña |
| Altura libre de abajo | 1,46 m | Medida en el modelo; el grueso del piso de arriba es supuesto |
| Anchura total y radio de rueda | 3,00 m y 0,50 m | Supuestos |

El número 26 71 435 2050-5 está dentro de la serie y su dígito de control es correcto, pero no corresponde a un vagón concreto. Las dos mitades llevan los mismos rótulos.

Fuente: catálogo de plataformas de Renfe Mercancías, página 15 ([copia en SlideShare](https://es.slideshare.net/slideshow/vagones-plataformas-renfe/14783865)).

## Volver a generarlo

Hace falta lo mismo que para la [MMC3](../renfe_mmc3/README.md), de la que usa el módulo común.

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py foto@noventa tres_cuartos@actuales arriba@mezcla
```

`verificar.py` monta el vagón entero y mide cuánto les falta a los coches para tocar el piso de arriba. Necesita los GLB de los turismos.

## Pendiente

- La rampa para cargar y los extremos abatibles del piso de arriba están fijos.
- Los rótulos pequeños son de relleno.
- No se ha probado en Unity.
