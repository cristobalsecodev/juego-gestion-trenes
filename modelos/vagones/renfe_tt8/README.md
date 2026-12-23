# Tolva de cereales TT8 (Uagps)

Tolva cerrada para cereales y graneles. Renfe la hizo en 1986 aprovechando cisternas RR: abrió una boca corrida en el techo y le puso cuatro salidas por abajo. Por eso parece una cisterna. Está hecha con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Con la tapa abierta](renders/boca_abierta.jpg)

![Vista lateral](renders/lateral.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_TT8_LOD0.glb` | 48 138 | Primeros planos. Trae las animaciones |
| `Renfe_TT8_LOD1.glb` | 17 740 | Uso general |
| `Renfe_TT8_LOD2.glb` | 4 540 | Vista lejana |
| `fuente/Renfe_TT8.blend` | — | Los tres niveles, con las texturas dentro |

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md): `Caja`, `Detalles`, `Bogie_1`, `Bogie_2`, `Eje_1` a `Eje_4`, `Tapa` y `Carga`.

- `Carga` es el grano. Con la clave de forma `Vaciado` a 1, el depósito queda vacío.
- `Tapa` gira 115° sobre su bisagra, en el lado derecho del vagón.
- Animaciones de LOD0: `Ruedas_avance` (una vuelta, en bucle) y `Tapa_abrir`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 15,74 m | Ficha de Renfe |
| Entre pivotes | 9,50 m | Ficha de Renfe |
| Altura | 4,22 m | Ficha de Renfe |
| Tara / carga máxima | 25,5 t / 54,5 t | Ficha de Renfe |
| Volumen | 88 m³ | Ficha de Renfe; el depósito del modelo tiene 91,7 m³ |
| Velocidad máxima | 100 km/h | Ficha de Renfe |
| Boca de carga | 12,00 × 0,50 m, con volante | Ficha de Renfe |
| Bocas de descarga | Dos centrales y dos en los extremos, a 0,70 m del carril | Ficha de Renfe |
| Depósito, faldón y lomos de dentro | — | Medidos en el plano y la foto de la ficha |
| Escalera | — | Supuesta: la ficha no la enseña |
| Empate de bogie y radio de rueda | 2,00 m y 0,46 m | Supuestos, como en la TT4 |

Fuente: catálogo de tolvas de Renfe Mercancías, página 47 ([copia en SlideShare](https://es.slideshare.net/BernabMalo/vagones-tolvas-renfe)).

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral boca@abierta boca@vacia
```

El depósito viene de `cisterna.py`, de la [RR92](../renfe_rr92/README.md); el grano, de la TT5.

## Pendiente

- El número, 81 71 933 5038-3, es el de la foto de la ficha. Los rótulos pequeños son de relleno.
- El modelo solo trae grano. Otro granel necesita otro material.
- Las compuertas de abajo no se mueven.
- No se ha probado en Unity.
