# Tolva de cemento y cenizas TTC9 (Uacns)

Tolva cerrada para cemento y cenizas. Se carga por dos bocas del techo y se vacía con aire a presión, que empuja el polvo hacia cuatro tubos. Está hecha con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Extremo sin escalera](renders/extremo_liso.jpg)

![Con las bocas abiertas](renders/bocas_abiertas.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_TTC9_LOD0.glb` | 48 644 | Primeros planos. Trae las animaciones |
| `Renfe_TTC9_LOD1.glb` | 18 684 | Uso general |
| `Renfe_TTC9_LOD2.glb` | 4 252 | Vista lejana. Sin tapas sueltas |
| `fuente/Renfe_TTC9.blend` | — | Los tres niveles, con las texturas dentro |

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md): `Caja`, `Detalles`, `Bogie_1`, `Bogie_2`, `Eje_1` a `Eje_4`, `Tapa_1`, `Tapa_2` y `Carga`.

- `Tapa_1` y `Tapa_2` son las de las dos bocas de carga. Giran 115° sobre su bisagra, en el lado derecho del vagón.
- `Carga` es un nodo vacío en el fondo de los conos de descarga: el cemento no se ve desde fuera.
- Animaciones de LOD0: `Ruedas_avance` (una vuelta, en bucle), `Tapa_1_abrir` y `Tapa_2_abrir`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 14,24 m | Ficha de Renfe |
| Entre pivotes | 9,20 m | Ficha de Renfe |
| Altura | 4,29 m | Ficha de Renfe |
| Tara / carga máxima | 23,1 t / 66,9 t | Ficha de Renfe |
| Volumen útil | 67 m³ | Ficha de Renfe; el depósito del modelo tiene 67,7 m³ |
| Velocidad máxima | 100 km/h | Ficha de Renfe |
| Bocas de carga | Dos, de 488 mm | Ficha de Renfe |
| Tubos de descarga | Cuatro, de 102 mm, a 0,443 m del carril | Ficha de Renfe |
| Tomas de aire | Dos, de 50,8 mm, a 2 kg/cm² | Ficha de Renfe |
| Depósito, faldones, conos, escalera y plataforma | — | Medidos en el plano y la foto de la ficha |
| Válvulas y tubos de aire | — | Aproximados: la foto apenas los enseña |
| Empate de bogie y radio de rueda | 2,00 m y 0,46 m | Supuestos, como en la TT4 |

Fuente: catálogo de tolvas de Renfe Mercancías, página 48 ([copia en SlideShare](https://es.slideshare.net/BernabMalo/vagones-tolvas-renfe)).

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral foto boca@abierta
```

El depósito viene de `cisterna.py`, de la [RR92](../renfe_rr92/README.md); el bogie y el montaje, de la MMC3.

## Pendiente

- El número, 32 71 932 6 002-0, es de la serie, pero en la foto no se lee bien. Los rótulos pequeños son de relleno.
- Las válvulas de descarga no se mueven.
- No se ha probado en Unity.
