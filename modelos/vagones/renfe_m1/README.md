# Plataforma de dos ejes M1 (Ks)

Plataforma corta con costados bajos y teleros, de las construidas en 1972-75. Es el vagón para partidas pequeñas: lleva la mitad que una [MM2](../renfe_mm2/README.md). Está hecho con scripts de Blender, a escala real y en metros.

![Cargada de alambrón](renders/con_alambron.jpg)

![Vista lateral](renders/lateral.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_M1_LOD0.glb` | 40 720 | Primeros planos. Trae la animación |
| `Renfe_M1_LOD1.glb` | 14 820 | Uso general |
| `Renfe_M1_LOD2.glb` | 3 088 | Vista lejana |
| `fuente/Renfe_M1.blend` | — | Los tres niveles, con las texturas dentro |

Con la [carga de acero](../../cargas/acero/README.md) más pesada en triángulos sigue por debajo del tope de un vagón. Con [bultos](../../cargas/bultos/README.md) suma como mucho 53 712, 17 188 y 4 144.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md): `Caja`, `Detalles`, `Eje_1`, `Eje_2` y `Carga`.

- **No tiene bogies:** los dos ejes cuelgan de la raíz y el vagón entero gira con la vía. La ficha trae `distancia_ejes_m` en lugar de `distancia_pivotes_m`.
- `Carga` es un nodo vacío a la altura del piso, 1,23 m.
- Animación de LOD0: `Ruedas_avance` (una vuelta, en bucle).

Admite 27 t. De las cargas de acero le valen `Tubos_12`, `Palanquilla_12` y `Alambron_24`. También lleva [bultos](../../cargas/bultos/README.md): tres o cuatro grupos en fila.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 13,86 m | Ficha de Renfe |
| Entre ejes | 8,00 m | Ficha de Renfe |
| Piso | 12,50 × 2,77 m, a 1,23 m | Ficha de Renfe |
| Costados / teleros | 0,45 m / 1,18 m sobre el piso | Ficha de Renfe |
| Altura con los teleros de testero | 3,24 m | Ficha de Renfe |
| Tara / carga máxima | 13,0 t / 27,0 t | Ficha de Renfe |
| Velocidad máxima | 100 km/h | Ficha de Renfe |
| Teleros, cierres y tirante central | — | Medidos en el plano de la ficha |
| Nervios, bisagras, manetas y rótulos | — | Estimados en la foto de la ficha |
| Radio de rueda, ballestas y placas de guarda | 0,50 m | Supuestos, según lo habitual en vagones de dos ejes |

Fuente: catálogo de plataformas de Renfe Mercancías, página 9 ([copia en SlideShare](https://es.slideshare.net/slideshow/vagones-plataformas-renfe/14783865)).

## Volver a generarlo

Hace falta lo mismo que para la [MMC3](../renfe_mmc3/README.md). `fuente/dos_ejes.py` tiene el rodaje que comparten los vagones de dos ejes.

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py lateral tres_cuartos@Alambron_24
```

## Pendiente

- Los costados, los testeros y los teleros no se abaten.
- Los rótulos pequeños son de relleno. El número está dentro de la serie real, con su dígito de control.
- No se ha probado en Unity.
