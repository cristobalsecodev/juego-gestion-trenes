# Tolva de balasto T3

Tolva para echar balasto en la vía: son dos vagones de dos ejes, unidos para siempre por una barra. Se construyó en 1974 y 1975. En cada vagón, tres volantes abren la salida del centro, entre los carriles, y las dos de los lados. Está hecha con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Vista lateral](renders/lateral.jpg)

![Las plataformas del centro, con los volantes](renders/centro.jpg)

Más vistas en [`renders/`](renders).

## Archivos

El modelo es **uno de los dos vagones**; la tolva lo usa dos veces.

| Archivo | Triángulos por mitad | Tolva entera | Para qué |
|---|---|---|---|
| `Renfe_T3_LOD0.glb` | 23 138 | 46 276 | Primeros planos. Trae la animación |
| `Renfe_T3_LOD1.glb` | 9 600 | 19 200 | Uso general |
| `Renfe_T3_LOD2.glb` | 2 018 | 4 036 | Vista lejana |
| `fuente/Renfe_T3.blend` | — | — | Los tres niveles, con las texturas dentro |

## Cómo se monta

Sigue el apartado «Vagones de dos mitades» del [contrato de modelos](../../../docs/contrato_modelos.md):

- La segunda mitad va girada 180°. Las posiciones están en `mitades`, en la [ficha](../../../datos/vagones/renfe_t3.json). Las dos se unen por su `Enganche_2`.
- Piezas de cada mitad: `Caja`, `Detalles`, `Eje_1`, `Eje_2`, `Carga`, `Enganche_1` y `Enganche_2`.
- `Carga` es el balasto. Con la clave de forma `Vaciado` a 1, la tolva queda vacía. Cada mitad se puede vaciar por su cuenta.
- Animación de LOD0: `Ruedas_avance` (una vuelta, en bucle).

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 15,94 m | Ficha de Renfe, que da también 15,60 m; esta es la que cuadra con el plano |
| Entre ejes de cada vagón | 4,73 m | Ficha de Renfe |
| Altura | 2,23 m | Ficha de Renfe |
| Tara / carga máxima | 26,4 t / 46 t | Ficha de Renfe |
| Volumen | 30 m³ | Ficha de Renfe; el modelo tiene 27,1 m³ a ras, y el colmo aparte |
| Velocidad máxima | 100 km/h | Ficha de Renfe |
| Boca de carga y salida central de cada vagón | 4,86 × 3,09 m y 2,92 × 1,24 m | Ficha de Renfe |
| Altura de las salidas de los lados | 0,37 m | Ficha de Renfe |
| Hueco entre los dos vagones | 0,35 m | Ficha de Renfe |
| Costados, cartelas, depósitos y plataformas | — | Medidos en el plano y la foto de la ficha |
| Lomos de dentro | — | Supuestos |
| Radio de rueda | 0,50 m | Supuesto |

Fuente: catálogo de tolvas de Renfe Mercancías, página 37 ([copia en SlideShare](https://es.slideshare.net/BernabMalo/vagones-tolvas-renfe)).

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral centro boca@vacia
```

El rodaje viene de la M1 y lo demás, de la MMC3.

## Pendiente

- En la real, solo uno de los dos vagones lleva el freno. Aquí las dos mitades son iguales, así que los depósitos de aire salen en las dos puntas.
- El número, 40 71 956 1341-6, es el de la foto de la ficha, y lo llevan las dos mitades. Los rótulos pequeños son de relleno.
- Las compuertas y los volantes no se mueven.
- No se ha probado en Unity.
