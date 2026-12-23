# Contrato de los modelos 3D

Todos los trenes siguen estas reglas. Así el juego puede cambiar un modelo por otro mejor sin tocar su código. La referencia de calidad es la [Renfe 252](../modelos/locomotoras/renfe_252/README.md).

## Formato

- **glTF binario (`.glb`)** con las texturas dentro. Unity lo importa con el paquete oficial **glTFast** (`com.unity.cloud.gltfast`).
- Un archivo por nivel de detalle: `<Tren>_LOD0.glb` (primer plano), `_LOD1` (uso general) y `_LOD2` (vista lejana).
- Unidades en **metros**, a escala real.

## Orientación

| | En Blender | En el GLB |
|---|---|---|
| Vertical | +Z | +Y |
| Delante (extremo 1) | -Y | +Z |

La altura 0 es la **cabeza del carril**. El origen está en el centro del vehículo, a media distancia entre los pivotes de bogie.

## Trenes de viajeros: un modelo por coche

Cada coche es un modelo suelto, igual que un vagón. Así gira en las curvas por sus propios bogies y se pueden formar trenes de distinta longitud. Hay dos casos:

| Caso | Ejemplo | Cómo se organiza |
|---|---|---|
| **Locomotora y coches** | Una 269 con coches de viajeros | La locomotora en `modelos/locomotoras/` y cada coche en `modelos/coches/`, con su ficha en `datos/coches/`. El jugador los combina libremente |
| **Unidad de tren** (autopropulsada) | La 440 y casi todo el material de cercanías | No tiene locomotora: el motor va en uno de sus coches. Todos en `modelos/unidades/<unidad>/`, con una sola ficha. El juego la compra, la vende y la mueve entera |

En una unidad de tren:

- Los archivos se llaman `<Unidad>_<Coche>_LOD0.glb`. Los coches se nombran como en Renfe: `M` (motor), `Ri` (remolque intermedio) y `Rc` (remolque con cabina). En la Civia, `A1` a `A5`.
- Todo coche con cabina la lleva **delante** (extremo 1). El de cola se coloca **girado 180°**.
- La ficha dice qué coches hay y en qué orden van (`composiciones`, con `girado` en cada coche).
- Los coches se unen haciendo coincidir sus puntos `Enganche_1` y `Enganche_2`. No basta con la longitud, porque el extremo de la cabina es más largo que el otro.
- El ferrobús no tiene bogies: cada coche va sobre dos ejes, hijos de la raíz, como un vagón. En su ficha, `distancia_ejes_m` sustituye a `distancia_pivotes_m`.

### Trenes articulados

En un tren articulado, como la Civia, dos coches seguidos se apoyan en un mismo bogie. La ficha lo indica con `articulada`. Cambia esto:

- El bogie compartido **pertenece al coche de delante**, como su `Bogie_2`. El de detrás no lo trae, así que ningún bogie sale repetido.
- `bogies`, en la ficha de cada coche, dice cuáles trae su modelo. Si falta uno, el coche se apoya en ese extremo en el bogie de su vecino.
- Si un tren lleva coches **girados**, como el AVE 100, en ellos el `Bogie_2` queda delante. El coche donde cambia el sentido puede no traer ningún bogie: `bogies` va vacío y se apoya en los dos vecinos. En la composición, cada articulación sigue teniendo uno solo.
- En las articulaciones, el pivote del bogie y el punto de enganche están en el mismo sitio. `distancia_pivotes_m` cuenta también el pivote que está en el vecino, y el origen sigue en el centro de los dos.
- Los Talgo no llevan bogies de dos ejes, sino **rodales de un solo eje**. Cada rodal es un `Bogie_i` con un único hijo, `Eje_i` del mismo número. La ficha lo indica con `ejes_por_bogie: 1` en ese coche.
- En una curva, cada coche une sus dos pivotes y cada bogie sigue la tangente de la vía.

## Locomotoras de vapor

La máquina y el ténder son **dos modelos**, `<Loco>_Maquina` y `<Loco>_Tender`, con una sola ficha. El juego los compra y los mueve juntos, y los une haciendo coincidir el `Enganche_2` de la máquina con el `Enganche_1` del ténder. El ténder es como un vagón: dos bogies y, en la ficha, su propio bloque `tender`. Su presupuesto de triángulos es el de un vagón.

En la máquina cambia esto:

- Los **ejes acoplados** son hijos de la raíz, no de un bogie, y no giran en las curvas. El origen está en su centro, y `distancia_pivotes_m` es la distancia entre el primero y el último: por esos dos puntos se apoya la máquina en la vía.
- `Bogie_1` y `Bogie_2`, los de delante y detrás, van **más allá de esos puntos**. En una curva giran y además se desplazan hacia un lado para seguir la vía. Si la máquina no tiene alguno, no aparece.
- Los ejes se numeran seguidos desde delante, sean de un bogie o acoplados.
- La masa y la longitud de la ficha son del conjunto. `radio_rueda_m` es el de las ruedas acopladas y `radio_rueda_libre_m` el de las demás.

Las bielas y la distribución son piezas sueltas, hijas de la raíz, con el sufijo `_izq` o `_der`: `Acople` (une los ejes acoplados), `Motriz`, `Cruceta` (con el vástago del pistón), `Excentrica`, `Corredera`, `Radio`, `Palanca`, `Bieleta` y `Vastago`. LOD1 las lleva todas; LOD2, solo las tres primeras.

Se mueven con dos animaciones, que solo están en LOD0:

| Animación | Qué mueve | Una vuelta |
|---|---|---|
| `Ruedas_avance` | Los ejes acoplados con todas las bielas | 1 segundo |
| `Ruedas_libres_avance` | Los ejes de los bogies, que giran más deprisa | 1 segundo |

El juego las repite en bucle, a `velocidad / (2π · radio)` vueltas por segundo, cada una con su radio. Hacia atrás se reproducen al revés. En LOD1 las piezas tienen los mismos nombres más el sufijo, así que se les puede copiar la posición de las de LOD0.

### Garratt

Una Garratt es **un solo modelo**, sin ténder: la caldera y la cabina van sobre un bastidor central, apoyado en dos grupos motores que giran.

- Cada grupo motor es un `Bogie_i` completo: lleva como hijos sus ejes, acoplados y libres, y todas sus bielas. Su malla incluye el bastidor, los cilindros y el depósito de encima, que gira con él.
- `Caja` y `Detalles` son el cuerpo central. El origen está en el centro de los dos pivotes y `distancia_pivotes_m` es la distancia entre ellos.
- El pivote no está en el centro del grupo, así que **no basta con seguir la tangente de la vía** en ese punto. Cada grupo se coloca por su primer y su último eje acoplado, y el cuerpo central une los dos pivotes. `apoyos_grupo_m`, en la ficha, da la posición de esos dos ejes respecto al pivote, positiva hacia el extremo de la máquina.
- Los ejes se numeran seguidos desde delante. Las bielas añaden el número del grupo: `Motriz_izq_1`, `Motriz_izq_2`.
- Las dos animaciones son las mismas y mueven los dos grupos a la vez.

## Piezas

El objeto raíz se llama como el tren (`Renfe_252`, `Renfe_TT4`…). En LOD1 y LOD2 cada nombre lleva el sufijo `_LOD1` o `_LOD2`.

| Pieza | Para qué la usa el juego |
|---|---|
| `Caja`, `Detalles` | Partes fijas |
| `Bogie_1`, `Bogie_2` | Giran sobre su eje vertical en las curvas. El 1 es el delantero. Origen en el pivote, a la altura de los ejes. Una locomotora de tres bogies (la 251 y la 278) lleva también `Bogie_3`: el del centro es el 2, y `distancia_pivotes_m` va del 1 al 3. En las curvas el central, además de girar, se desplaza hacia un lado para seguir la vía |
| `Eje_1`, `Eje_2`… | Hijos de su bogie (en un vagón de dos ejes, sin bogies, de la raíz), numerados desde el extremo 1. Giran según la velocidad. Origen en el centro del eje |
| `Acople_izq`, `Acople_der` | Bielas que unen los ejes. Las llevan las [locomotoras de vapor](#locomotoras-de-vapor) y también la diésel 303, que no tiene bogies: sus tres ejes son hijos de la raíz y `distancia_pivotes_m` va del primero al último. `Ruedas_avance` mueve los ejes y las bielas a la vez |
| `Cristales` | En coches de viajeros: los cristales, con su propio material transparente. En LOD2 no está, porque los cristales son opacos y van en `Caja` |
| `Pantografo_1`, `Pantografo_2` | Solo en trenes eléctricos |
| `Enganche_1`, `Enganche_2` | Puntos vacíos en el plano de enganche de cada extremo. Obligatorios en las unidades de tren |
| `Puertas_izq_1`, `Puertas_izq_2`, `Puertas_der_1`, `Puertas_der_2` | En coches de viajeros y en vagones de paredes deslizantes. Izquierda y derecha, mirando hacia el extremo 1. Las `_1` se abren hacia el extremo 1 y las `_2` hacia el 2. Unas se esconden en la pared (440) y otras salen y corren por fuera (Civia): el recorrido está en la animación. Las del ferrobús son de fuelle: no se mueven enteras, se pliegan con la clave de forma `Plegada`. En los vagones la `_1` es la del extremo 1, y corre hacia la otra mitad; si solo hay una puerta por costado (J-300.000), se llama `_1` |
| `Carga` | Solo en vagones: la mercancía, separada para poder ocultarla o cambiarla. En una plataforma o un vagón cerrado es un nodo vacío, en el centro y a la altura del piso, del que se cuelgan las [cargas sueltas](#cargas-sueltas). En una cisterna es un nodo vacío en el fondo del depósito |
| `Mallas` | En el portaautomóviles, solo en LOD0: la tela metálica. Tiene su propio material, con recorte por transparencia, y su textura se repite |
| `Tapa` | Solo en vagones cerrados que se cargan por arriba. Origen en la bisagra, paralela al eje largo del vagón. Se abre girando sobre ese eje; el ángulo está en el README del vagón. Si hay dos bocas (TTC9), son `Tapa_1` y `Tapa_2` |
| `Toldo` | En el portabobinas JJ5. Se recoge con la clave de forma `Recogido`: 0 es cerrado y 1, recogido. La animación `Toldo_abrir` mueve esa clave |

Si a un tren le falta alguna pieza, simplemente no la incluye.

### Vagones de dos mitades

El portaautomóviles MA5 y la tolva de balasto T3 son un vagón de dos ejes duplicado: dos mitades iguales, unidas para siempre. El modelo es **una mitad** y se coloca dos veces, la segunda girada 180°. Así cada una sigue la vía por su cuenta en las curvas.

- `mitades`, en la ficha, dice dónde va el centro de cada una con la vía recta. En las curvas se unen por sus puntos `Enganche_2`, que quedan en el mismo sitio.
- El extremo libre es el 1. `enganche_1_m` y `enganche_2_m` son las distancias desde el origen de la mitad.
- La tara, la carga y la longitud de la ficha son del vagón entero; `distancia_ejes_m` y `pisos`, de cada mitad. El presupuesto de triángulos cuenta las dos.

## Caras hacia fuera

El material se dibuja por un solo lado: una cara del revés deja un hueco en el juego, y en los renders de Blender no se nota. Antes de entregar un modelo se pasa `python modelos/comprobar_caras.py <GLB…>`, que falla si más del 1 % de lo que se ve desde fuera está del revés.

## Presupuesto de triángulos

| | LOD0 | LOD1 | LOD2 |
|---|---|---|---|
| Locomotora o coche motor | 120 000 | 40 000 | 9 000 |
| Vagón o coche sin motor | 70 000 | 22 000 | 6 000 |

Los vagones y los coches llevan menos porque un tren enseña muchos a la vez. El tope de un vagón incluye su carga: una plataforma tiene que dejar sitio para lo que lleve encima.

## Cargas sueltas

Lo que se pone sobre una plataforma es un modelo aparte, en `modelos/cargas/`, con las mismas reglas de formato, unidades, orientación y niveles. Cambia esto:

- La altura 0 es la superficie donde se apoya, y el origen está en el centro de la carga.
- Para colocarla, se hace hija del nodo `Carga` del vagón y se desplaza a lo largo (eje Z del GLB).
- Un vehículo tiene dos piezas: `Vehiculo` y `Calzos`, las cuñas de las ruedas, que se pueden ocultar si no va sobre un vagón. LOD2 no lleva calzos.
- Un turismo tiene además `Pintura`, la chapa. **El color se cambia en su material**, `M_Pintura`: es el color base (`baseColorFactor`), que multiplica a una textura gris con las juntas. Cada coche necesita su copia del material o un `MaterialPropertyBlock`.
- En un portaautomóviles, `pisos` da el tramo donde caben coches (`desde_m` y `hasta_m`), la altura de cada piso sobre `Carga` y, si la hay, la altura libre. Los coches se colocan por su longitud, con al menos `separacion_coches_m` entre ellos.
- La mercancía en palés tiene `Mercancia` y `Palets`; LOD2 no lleva `Palets`.

## Datos técnicos

Cada vehículo y cada carga suelta tiene su ficha en `datos/` (masa, longitud, velocidad máxima, distancia entre pivotes, radio de rueda…). En las unidades de tren, la ficha es una sola y trae los datos de cada coche. El campo `modelo` es la ruta del modelo sin el sufijo de nivel: a `modelos/…/Renfe_252` se le añade `_LOD0.glb`, `_LOD1.glb` o `_LOD2.glb`.
