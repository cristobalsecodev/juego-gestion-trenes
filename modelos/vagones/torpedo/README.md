# Vagón torpedo para arrabio

Lleva hierro fundido, a unos 1 400 °C, de los altos hornos a la acería. Es un recipiente forrado de ladrillo refractario, colgado entre dos carros de siete ejes: con catorce, sus 300 t llenas pueden ir por la vía. Para vaciarse gira sobre sí mismo. Está hecho con scripts de Blender, a escala real y en metros.

![Tres cuartos](renders/tres_cuartos.jpg)

![Volcando](renders/vuelco.jpg)

![La boca](renders/boca.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Torpedo_LOD0.glb` | 38 070 | Primeros planos. Trae las animaciones |
| `Torpedo_LOD1.glb` | 11 814 | Uso general |
| `Torpedo_LOD2.glb` | 3 148 | Vista lejana |

Los números cuentan el arrabio.
## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md): `Caja`, `Bogie_1`, `Bogie_2`, `Eje_1` a `Eje_14` y `Carga`. Es distinto de los demás en dos cosas:

- **Cada `Bogie_n` es un carro entero,** con su bastidor, sus topes, su enganche y siete ejes. El extremo del vagón gira con él en las curvas.
- **`Caja` es solo el recipiente.** Gira 105° hacia la derecha, mirando hacia el extremo 1, alrededor de un eje que está a 2,62 m de altura.

`Carga` es el arrabio que se ve por la boca, con un material que brilla, `M_Arrabio`. Baja hasta el fondo del pozo al vaciarse.

Animaciones de LOD0: `Ruedas_avance` (una vuelta, en bucle) y `Caja_abrir`, que gira el recipiente con el arrabio dentro.

## En el juego

Solo viene si el jugador lo pide (`solo_a_peticion`, en la ficha). Se carga en la [nave de colada](../../escenario/mercancias/README.md).

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Tara / carga máxima | 150 t / 150 t | Torpedos franceses de los años setenta |
| Ejes | 14, en dos carros de 7 | Los mismos |
| Longitud, pivotes, recipiente y carros | 30 m, 18 m… | Supuestos, a partir de fotos |
| Velocidad máxima | 60 km/h | Supuesta |

Es un tipo, no un vagón concreto. Fuentes: [Wagon-torpille](https://fr.wikipedia.org/wiki/Wagon-torpille) y [Pfannenwagen](https://de.wikipedia.org/wiki/Pfannenwagen), en la Wikipedia, y el [manual de un torpedo para simulador](https://rail-sim.de/forum/wcf/attachment/482456-eisenbahnwerk-torpedopfannenwagen-de-pdf).

## Volver a generarlo

Hace falta lo mismo que para la [MMC3](../renfe_mmc3/README.md), con la que comparte código.

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral boca vuelco@volcado
```

## Pendiente

- Cada carro es rígido en el modelo; en los de verdad, sus bogies también giran un poco.
- El arrabio no se ve caer al volcar.
- No se ha probado en Unity.
