# Coches Renfe serie 10000

Los coches de los trenes Estrella y de los diurnos de los años ochenta y noventa. Se hicieron entre 1984 y 1989 a partir de los Corail franceses, con aire acondicionado y bogies Gran Confort, para ir a 160 km/h. Hay cuatro tipos. Tres llevan dos decoraciones: la **Estrella** (marrón, crema y naranja) y la **blanca y azul** posterior. El de literas, solo la Estrella. Están hechos desde cero con scripts de Blender, a escala real y en metros.

![Las dos decoraciones](renders/libreas.jpg)

![Un Estrella con la 269](renders/tren.jpg)

![Extremo](renders/extremo.jpg)

![Puerta abierta](renders/puerta.jpg)

Más vistas en [`renders/`](renders).

![Literas](renders/Bc10x_Estrella_departamentos.jpg)

## Los siete modelos

| Modelo | Qué es | Plazas | Ficha |
|---|---|---|---|
| `Renfe_A10x_Estrella`, `Renfe_A10x_Azul` | Primera, 10 departamentos de seis | 60 | [`renfe_a10x_estrella`](../../../datos/coches/renfe_a10x_estrella.json), [`renfe_a10x_azul`](../../../datos/coches/renfe_a10x_azul.json) |
| `Renfe_B11x_Estrella`, `Renfe_B11x_Azul` | Segunda, 11 departamentos de ocho | 88 | [`renfe_b11x_estrella`](../../../datos/coches/renfe_b11x_estrella.json), [`renfe_b11x_azul`](../../../datos/coches/renfe_b11x_azul.json) |
| `Renfe_BR4x_Estrella`, `Renfe_BR4x_Azul` | Segunda, 4 departamentos y media cafetería | 32 | [`renfe_br4x_estrella`](../../../datos/coches/renfe_br4x_estrella.json), [`renfe_br4x_azul`](../../../datos/coches/renfe_br4x_azul.json) |
| `Renfe_Bc10x_Estrella` | Literas, 10 departamentos de seis | 60 | [`renfe_bc10x_estrella`](../../../datos/coches/renfe_bc10x_estrella.json) |

Son coches sueltos: el jugador los combina detrás de una locomotora.

## Archivos

| Nivel | A10x | B11x | BR4x | Bc10x | Para qué |
|---|---|---|---|---|---|
| LOD0 | 57 106 | 58 146 | 53 210 | 56 946 | Primeros planos. Trae las animaciones |
| LOD1 | 21 628 | 21 944 | 21 072 | 21 980 | Uso general |
| LOD2 | 3 876 | 3 880 | 3 872 | 3 764 | Vista lejana |

Las cifras son triángulos, y las dos decoraciones tienen los mismos. Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`.

- **Puertas**: cuatro hojas, `Puertas_izq_1`, `Puertas_izq_2`, `Puertas_der_1` y `Puertas_der_2`. Salen unos centímetros y corren por fuera hacia el centro del coche. En LOD2 van dibujadas.
- **Animaciones de LOD0**: `Ruedas_avance`, `Puertas_izq_abrir` y `Puertas_der_abrir`. Las dos puertas de cada costado se abren a la vez.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 26,400 m | Publicada |
| Ancho y alto | 2,870 y 4,050 m | Publicados |
| Peso | 44 t | Publicado, sin decir de qué tipo |
| Velocidad, plazas y departamentos | — | Publicados |
| Paso de los departamentos, ventanas, puertas y franjas | — | Medidos en una foto del B11x-10204: las once ventanas, separadas por igual, dan la perspectiva |
| Distancia entre pivotes | 18,40 m | Medida en la misma foto, y redondeada a la del Corail |
| Empate y radio de rueda | 2,56 m y 0,46 m | Supuestos |

Fuentes: Wikipedia ([serie 10000](https://es.wikipedia.org/wiki/Serie_10000_de_Renfe) y [Estrella](https://es.wikipedia.org/wiki/Estrella_(Renfe))) y fotos de [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Renfe_Class_10000), que no se incluyen aquí.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py B11x_Estrella tres_cuartos extremo
```

Los tres scripts admiten nombres de coche (`B11x_Azul`) para no rehacerlos todos. Lo que cambia de un coche a otro está en `COCHES`, en `texturas.py`. Los departamentos, los marcos y el perfil del techo vienen de los coches 8000. No se guarda un `.blend`, para no engordar el repositorio.

## Lo que es aproximado

- El B11x-10204 es el coche de la foto. Los números de los otros siguen la norma, pero no están comprobados.
- Las dos caras llevan las mismas ventanas, giradas, así que el lado del pasillo es igual que el de los departamentos.
- El de literas va siempre con las camas hechas. La separación de sus departamentos es la del coche de primera, supuesta.
- Los bajos, las tomas del techo y el interior de la cafetería son supuestos.
- Los emblemas están dibujados a mano, parecidos a los reales. Los rótulos pequeños son de relleno.
- No se ha probado en Unity.
