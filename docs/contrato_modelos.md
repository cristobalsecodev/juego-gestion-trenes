# Contrato de los modelos 3D

Todos los trenes siguen estas reglas. Lo que es ferroviario y no es un tren (vías, señales, cargaderos, estaciones) tiene además las suyas, al final, en [Escenario](#escenario), y lo que hace el paisaje (árboles, rocas, montañas, casas de campo), en [Naturaleza](#naturaleza). Así el juego puede cambiar un modelo por otro mejor sin tocar su código. La referencia de calidad es la [Renfe 252](../modelos/locomotoras/renfe_252/README.md).

## Formato

- **glTF binario (`.glb`)** con las texturas dentro. Unity lo importa con el paquete oficial **glTFast** (`com.unity.cloud.gltfast`).
- Un archivo por nivel de detalle: `<Tren>_LOD0.glb` (primer plano), `_LOD1` (uso general) y `_LOD2` (vista lejana).
- Unidades en **metros**, a escala real.
- Todas las ruedas van en el **ancho ibérico** (1 668 mm), también las de los trenes de otros países, para que rueden por la misma vía.
- Los modelos de naturaleza, ciudad, agua y vida guardan las normales y el color en 4 bytes (extensión `KHR_mesh_quantization`). Pesan un 40 % menos y glTFast los lee sin hacer nada.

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

### Ramas remolcadas

El Talgo Pendular es un tren articulado **sin motor**: lo lleva una locomotora, pero sus coches no se sueltan de uno en uno. Se organiza como una unidad de tren, con dos diferencias:

- Los modelos van en `modelos/coches/<rama>/` y la ficha, en `datos/coches/`, con `tipo` `rama_remolcada`. Lleva `coches` y `composiciones`, igual que una unidad.
- En los dos coches extremos, `Enganche_1` está en el plano de los topes. Ahí se engancha la locomotora. La longitud de la ficha los incluye.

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

Empiezan en el fotograma 1, no en el tiempo 0: la vuelta va de 0,033 a 1,033 segundos. El juego las repite en bucle, a `velocidad / (2π · radio)` vueltas por segundo, cada una con su radio. Hacia atrás se reproducen al revés. En LOD1 las piezas tienen los mismos nombres más el sufijo, así que se les puede copiar la posición de las de LOD0.

### Garratt

Una Garratt es **un solo modelo**, sin ténder: la caldera y la cabina van sobre un bastidor central, apoyado en dos grupos motores que giran.

- Cada grupo motor es un `Bogie_i` completo: lleva como hijos sus ejes, acoplados y libres, y todas sus bielas. Su malla incluye el bastidor, los cilindros y el depósito de encima, que gira con él.
- `Caja` y `Detalles` son el cuerpo central. El origen está en el centro de los dos pivotes y `distancia_pivotes_m` es la distancia entre ellos.
- El pivote no está en el centro del grupo, así que **no basta con seguir la tangente de la vía** en ese punto. Cada grupo se coloca por su primer y su último eje acoplado, y el cuerpo central une los dos pivotes. `apoyos_grupo_m`, en la ficha, da la posición de esos dos ejes respecto al pivote, positiva hacia el extremo de la máquina.
- Los ejes se numeran seguidos desde delante. Las bielas añaden el número del grupo: `Motriz_izq_1`, `Motriz_izq_2`.
- Las dos animaciones son las mismas y mueven los dos grupos a la vez.

### Cocodrilos

Los dos «cocodrilos» suizos, la De 6/6 y la Ge 6/6 I, son eléctricos pero se apoyan igual que una Garratt: la caja va en medio y cada `Bogie_i` es un grupo motor completo, que gira entero. También llevan `apoyos_grupo_m`.

- El capó es una pieza aparte, `Capo_i`, hija de su `Bogie_i`: gira con él y no con la caja.
- El falso eje, el que recibe la fuerza del motor y no toca el carril, se llama `Falso_eje_i`. No cuenta en la numeración de los ejes.
- Las bielas se llaman `Acople_izq_i` y `Acople_der_i`, con el número del grupo. `Ruedas_avance` mueve a la vez los ejes, los falsos ejes y las bielas.

## Locomotoras de dos secciones

La ЧС7, la 2ТЭ116 y la ВЛ80С son dos locomotoras iguales, unidas para siempre por el extremo sin cabina. Como en los [vagones de dos mitades](#vagones-de-dos-mitades), el modelo es **una sección** y se coloca dos veces, la segunda girada 180°.

- `secciones`, en la ficha, dice dónde va el centro de cada una con la vía recta. En las curvas se unen por sus puntos `Enganche_2`, que quedan en el mismo sitio.
- `longitud_m`, la masa, la potencia y el esfuerzo son de la locomotora entera. `longitud_seccion_m` y `distancia_pivotes_m`, de cada sección.
- Cada sección trae una cabina, la del extremo 1. La ficha dice `cabinas: 2` porque cuenta las dos: la segunda ya queda en su sitio al girar la sección, así que no hay que girarla otra vez.

## Piezas

El objeto raíz se llama como el tren (`Renfe_252`, `Renfe_TT4`…). En LOD1 y LOD2 cada nombre lleva el sufijo `_LOD1` o `_LOD2`.

| Pieza | Para qué la usa el juego |
|---|---|
| `Caja`, `Detalles` | Partes fijas |
| `Bogie_1`, `Bogie_2` | Giran sobre su eje vertical en las curvas. El 1 es el delantero. Origen en el pivote, a la altura de los ejes. En el torpedo cada uno es un carro entero, con su bastidor, sus topes y siete ejes. Una locomotora de tres bogies (la 251, la 278 y la E.636) lleva también `Bogie_3`: el del centro es el 2, y `distancia_pivotes_m` va del 1 al 3. En las curvas el central, además de girar, se desplaza hacia un lado para seguir la vía |
| `Eje_1`, `Eje_2`… | Hijos de su bogie (en un vagón de dos ejes, sin bogies, de la raíz), numerados desde el extremo 1. Giran según la velocidad. Origen en el centro del eje |
| `Acople_izq`, `Acople_der` | Bielas que unen los ejes. Las llevan las [locomotoras de vapor](#locomotoras-de-vapor), los [cocodrilos](#cocodrilos) y también la diésel 303, que no tiene bogies: sus tres ejes son hijos de la raíz y `distancia_pivotes_m` va del primero al último. `Ruedas_avance` mueve los ejes y las bielas a la vez |
| `Cristales` | En coches de viajeros: los cristales, con su propio material transparente. En LOD2 no está, porque los cristales son opacos y van en `Caja` |
| `Pantografo_1`, `Pantografo_2` | Solo en trenes eléctricos |
| `Enganche_1`, `Enganche_2` | Puntos vacíos en el plano de enganche de cada extremo. Obligatorios en las unidades de tren |
| `Puertas_izq_1`, `Puertas_izq_2`, `Puertas_der_1`, `Puertas_der_2` | En coches de viajeros y en vagones de paredes deslizantes. Izquierda y derecha, mirando hacia el extremo 1. Las `_1` se abren hacia el extremo 1 y las `_2` hacia el 2. Unas se esconden en la pared (440) y otras salen y corren por fuera (Civia): el recorrido está en la animación. Las del Talgo Pendular giran hacia dentro. Las del ferrobús son de fuelle: no se mueven enteras, se pliegan con la clave de forma `Plegada`. En los vagones la `_1` es la del extremo 1, y corre hacia la otra mitad; si solo hay una puerta por costado (J-300.000, Ibbs), se llama `_1`. La del Ibbs sale antes de correr |
| `Carga` | Solo en vagones: la mercancía, separada para poder ocultarla o cambiarla. En una plataforma o un vagón cerrado es un nodo vacío, en el centro y a la altura del piso, del que se cuelgan las [cargas sueltas](#cargas-sueltas). En una cisterna es un nodo vacío en el fondo del depósito |
| `Mallas` | En el portaautomóviles, solo en LOD0: la tela metálica. Tiene su propio material, con recorte por transparencia, y su textura se repite |
| `Tapa` | Solo en vagones cerrados que se cargan por arriba. Origen en la bisagra, paralela al eje largo del vagón. Se abre girando sobre ese eje; el ángulo está en el README del vagón. Si hay dos bocas (TTC9), son `Tapa_1` y `Tapa_2` |
| `Caja`, si se mueve | En los vagones que se vuelcan, la animación `Caja_abrir` la gira con su `Carga` alrededor de un eje a lo largo del vagón. En la tolva Fans-x van con ella `Costado`, el lado que se abre, y `Bielas`. En el torpedo, `Caja` es el recipiente |
| `Toldo` | En el portabobinas JJ5. Se recoge con la clave de forma `Recogido`: 0 es cerrado y 1, recogido. La animación `Toldo_abrir` mueve esa clave |

Si a un tren le falta alguna pieza, simplemente no la incluye.

### Vagones de dos mitades

El portaautomóviles MA5 y la tolva de balasto T3 son un vagón de dos ejes duplicado: dos mitades iguales, unidas para siempre. El modelo es **una mitad** y se coloca dos veces, la segunda girada 180°. Así cada una sigue la vía por su cuenta en las curvas.

- `mitades`, en la ficha, dice dónde va el centro de cada una con la vía recta. En las curvas se unen por sus puntos `Enganche_2`, que quedan en el mismo sitio.
- El extremo libre es el 1. `enganche_1_m` y `enganche_2_m` son las distancias desde el origen de la mitad.
- La tara, la carga y la longitud de la ficha son del vagón entero; `distancia_ejes_m` y `pisos`, de cada mitad. El presupuesto de triángulos cuenta las dos.

## Caras hacia fuera

El material se dibuja por un solo lado: una cara del revés deja un hueco en el juego, y en los renders de Blender no se nota. Antes de entregar un modelo se pasa `python modelos/comprobar_caras.py <GLB…>`, que falla si más del 1 % de lo que se ve desde fuera está del revés.

## Sin parpadeos

Un rótulo o una banda pegados a menos de 2,5 mm de la chapa parpadean al alejarse, y en los renders de Blender tampoco se nota. Lo que va pintado se incrusta: la chapa se recorta con su forma y la pieza ocupa el hueco. En el [molde de unidades](../modelos/unidades/comun/README.md) lo hace la opción `enrasado` de `Coche`.

Se comprueba con `python modelos/comprobar_parpadeo.py <GLB…>`, que falla si pasa en más del 0,1 % de lo que se ve. Lo cumplen el 102, el 103, el 449, el 594, el 599 y la Euro 4000. Los demás trenes son anteriores a esta regla y todavía no se han repasado.

## Presupuesto de triángulos

| | LOD0 | LOD1 | LOD2 |
|---|---|---|---|
| Locomotora o coche motor | 120 000 | 40 000 | 9 000 |
| Cada sección de una locomotora doble | 85 000 | 26 000 | 6 000 |
| Vagón, ténder o coche sin motor | 70 000 | 22 000 | 6 000 |

Los vagones y los coches llevan menos porque un tren enseña muchos a la vez. El tope de un vagón incluye su carga: una plataforma tiene que dejar sitio para lo que lleve encima.

## Cabinas

Todo tren con puesto de conducción lleva, además de sus tres niveles, su **cabina por dentro**, para la vista del maquinista. También los que se hagan a partir de ahora: es parte de terminar el tren. Cómo se generan y cómo se añade una, en [`modelos/cabinas/`](../modelos/cabinas/README.md).

- Es un fichero aparte, `<modelo>_Cabina.glb`, junto a los LOD. Solo se carga al entrar en la vista interior.
- Tiene el mismo origen, ejes y escala que el tren: se cuelga de su raíz sin mover nada.
- Mientras se ve, el juego **oculta `Caja`, `Detalles` y `Cristales`** de ese vehículo. Todo lo demás, incluidos sus bogies y el resto del tren, sigue a la vista.
- Tope de 30 000 triángulos.

En la ficha, `modelo_cabina` es la ruta del fichero sin `.glb`. En las unidades de tren está en cada coche con `cabina: true`. En una locomotora, `cabinas` dice cuántas tiene: si son 2, la del extremo 2 es el mismo modelo **girado 180°** (en las [de dos secciones](#locomotoras-de-dos-secciones) ya lo está la sección). `velocimetro_kmh` es lo que marca el velocímetro con la aguja al final.

| Pieza | Para qué la usa el juego |
|---|---|
| `Ojo_Maquinista`, `Ojo_Ayudante` | Puntos vacíos donde va la cámara. Mirando al frente, conviene inclinarla unos 12° hacia abajo para ver también el pupitre |
| `Cabina`, `Puesto` | Paredes, techo y suelo; pupitre, asientos y aparatos |
| `Pantallas` | Lo que da luz: pantallas y plafones. Con su propio material, para apagarlo |
| `Parabrisas` | Las lunas de delante, aparte del resto (`Cristales`) y con su material, `M_Parabrisas`. Su UV está en metros, para dibujar encima gotas, nieve o polvo a la misma escala en todos los trenes |
| `Limpia_1`, `Limpia_2`… | Limpiaparabrisas. En las de vapor no hay |
| `Exterior` | El morro, la caldera o el capó que se ven por las ventanas. No siempre está |
| `Mando_Traccion`, `Mando_Freno`, `Inversor` | Mandos. En las de vapor, la tracción es `Regulador` y el inversor es el volante del cambio de marcha |
| `Bocina`, `Freno_Loco`, `Freno_Dinamico`, `Puerta_Hogar` | Los que tenga cada una |
| `Aguja_Velocidad`, `Aguja_Freno`, `Aguja_Caldera` | Agujas de los relojes |

**Mandos y agujas.** Cada uno tiene una animación, `<pieza>_mover`, que dura 1 segundo y hace su recorrido entero. No se reproduce: se coloca en el punto que toque. Con la tracción a la mitad, `Mando_Traccion_mover` va al 50 %. Las agujas van de cero al fondo de escala; el del velocímetro es `velocimetro_kmh`. `Limpia_barrer` mueve todos los limpiaparabrisas y sí se repite en bucle.

## Cargas sueltas

Lo que se pone sobre una plataforma es un modelo aparte, en `modelos/cargas/`, con las mismas reglas de formato, unidades, orientación y niveles. Cambia esto:

- La altura 0 es la superficie donde se apoya, y el origen está en el centro de la carga.
- Para colocarla, se hace hija del nodo `Carga` del vagón y se desplaza a lo largo (eje Z del GLB).
- Un vehículo tiene dos piezas: `Vehiculo` y `Calzos`, las cuñas de las ruedas, que se pueden ocultar si no va sobre un vagón. LOD2 no lleva calzos.
- Un turismo tiene además `Pintura`, la chapa. **El color se cambia en su material**, `M_Pintura`: es el color base (`baseColorFactor`), que multiplica a una textura gris con las juntas. Cada coche necesita su copia del material o un `MaterialPropertyBlock`.
- En un portaautomóviles, `pisos` da el tramo donde caben coches (`desde_m` y `hasta_m`), la altura de cada piso sobre `Carga` y, si la hay, la altura libre. Los coches se colocan por su longitud, con al menos `separacion_coches_m` entre ellos.
- La mercancía en palés tiene `Mercancia` y `Palets`; LOD2 no lleva `Palets`.
- `a_cubierto`, en la ficha, es que la carga se estropea con la lluvia: solo va en vagones cerrados.
- `mezcla`, en `datos/mercancias.json`, es que en un mismo vagón pueden ir cargas distintas de esa mercancía. Sin ella se repite la misma.

## Datos técnicos

Cada vehículo y cada carga suelta tiene su ficha en `datos/` (masa, longitud, velocidad máxima, distancia entre pivotes, radio de rueda…). En las unidades de tren, la ficha es una sola y trae los datos de cada coche. El campo `modelo` es la ruta del modelo sin el sufijo de nivel: a `modelos/…/Renfe_252` se le añade `_LOD0.glb`, `_LOD1.glb` o `_LOD2.glb`. `modelo_cabina` es la de su [cabina](#cabinas).

**Posiciones a lo largo.** Se miden desde el origen del vehículo y **crecen hacia el extremo 2**, al revés que el avance del GLB: así van `cunas`, `huecos_carga_m`, `mitades`, `secciones`, `pisos` y `bogies_m`. La excepción es `apoyos_grupo_m`, en las Garratt y en los cocodrilos.

En una locomotora, si hace falta para ponerla en la vía:

- `bogies_m`: dónde está el centro de cada bogie, cuando no basta con `distancia_pivotes_m` porque hay tres, porque van más allá de los ejes acoplados o porque no hay ninguno (lista vacía).
- `enganche_1_m` y `enganche_2_m`: lo que hay del origen a cada enganche, los dos en positivo, para unir la máquina y el ténder.

`datos/construcciones.json` dice qué edificios se pueden poner en una playa de vías: su modelo y los rectángulos de suelo que ocupa (`huella_m`: derecha y avance de una esquina y de la contraria). El origen está en el eje de la vía a la que sirve. `al_final` es que va donde acaba una vía; `dentro_m`, cuánta vía cubre; y `radio_m`, el del foso del puente giratorio.

## Escenario

Vías, señales, cargaderos, catenaria, depósitos y estaciones. Están en `modelos/escenario/<grupo>/`, con sus fichas en `datos/escenario/`. Siguen las reglas de arriba (metros, tres niveles, caras hacia fuera, sufijos `_LOD1` y `_LOD2`) con estos cambios.

### Ejes y alturas

| | En el GLB y en Unity |
|---|---|
| Avance de la vía (o frente del objeto) | +Z |
| Vertical | +Y |
| Derecha, mirando hacia el avance | +X en Unity (−X en el GLB: glTFast le da la vuelta) |

- En las fichas, toda posición va como `[derecha, altura, avance]`, que son las **X, Y, Z de Unity**. Los giros van en grados, positivos hacia la derecha, como el giro en Y de Unity.
- La altura 0 es siempre la **cabeza del carril**, también en edificios y andenes. Todo se coloca con su origen a la altura de la vía a la que pertenece.
- Alrededor de la vía hay tres alturas fijas:

| Qué | Altura | Notas |
|---|---|---|
| Terreno, al pie del balasto | −0,70 m | La cota de la plataforma. Los edificios bajan hasta ahí o un poco más |
| Andén | +0,68 m | Borde a 1,75 m del eje de la vía |
| Muelle de carga | +1,20 m | Borde a 1,75 m del eje. Queda a la altura del piso de los vagones |

- Lo que va **al lado de una vía** tiene el origen **en el eje de esa vía**, y `lado: "derecha"` en su ficha. Así basta con ponerlo en un punto de la línea central; para el otro lado se gira 180°. Lo que no depende de una vía (una torre de luz, un depósito) tiene el origen en su centro, y su ficha no lleva `lado`.

### Gálibo

Medido en los vehículos que hay: el más ancho por debajo de 1,20 m llega a 1,65 m del eje, y por encima a 1,80 m (la 269, a la altura de las ventanillas). El más alto de los que no llevan pantógrafo, la 242F, mide 4,44 m.

Las locomotoras europeas caben en esas medidas, menos en la altura: las rusas están hechas para un gálibo mayor. La diésel 2ТЭ116 mide 5,09 m, así que **no pasa por un hueco de 5,00 m**; por las puertas de la cochera del depósito, de 5,35 m, sí. La ЧС7 y la ВЛ80С llegan a 5,28 y 5,18 m con el pantógrafo bajado, muy cerca del hilo.

| Zona | Nada fijo a menos de |
|---|---|
| Hasta 1,20 m de altura (andenes, muelles, señales enanas) | 1,75 m del eje |
| De 1,20 m a 5,30 m | 2,15 m del eje |
| Puertas, puentes y túneles en vías sin catenaria | 5,00 m de altura |
| Lo mismo en vías con catenaria | 6,20 m de altura |

El brazo de un cargadero, la pluma de una grúa o la manga de una aguada pueden entrar en el gálibo cuando trabajan; en reposo, no.

### Vías

**Una vía es un módulo recto que se repite y se dobla.** `Via_Madera_6` y `Via_Hormigon_6` (6 m, 10 traviesas) y sus hermanos de 1,2 m (2 traviesas) son una sola malla con todo: balasto, traviesas y carriles. Para construir cualquier vía:

1. Se parte la línea en módulos de 6 m y, para el resto, de 1,2 m.
2. Se estiran un poco para que cierren justo. Con 6 y 1,2 m nunca hace falta más de un 7 % a partir de 9 m.
3. En una curva se dobla la malla: cada vértice `(x, y, z)` va al punto de la línea central que está a la distancia `z`, desplazado `x` hacia la derecha. La malla tiene cortes cada 0,60 m (LOD0) o 1,5 m (LOD1), así que el carril no hace esquinas.

Se ha elegido así y no con piezas curvas fijas porque en el modo ciudad la vía irá por donde quiera el jugador. Tampoco se repiten la traviesa y el carril por separado: serían miles de objetos, y con el módulo entero hay uno cada 6 m. En recta, todos los módulos son la misma malla y Unity los dibuja de una vez (GPU instancing). La malla doblada se calcula una sola vez, al construir.

Las piezas `Curva_*_R190` están hechas exactamente con ese método. Sirven para montar una playa de vías sin programar nada y como muestra para comprobar el código que doble las mallas.

| Dato | Valor | Origen |
|---|---|---|
| Ancho de vía | 1,668 m entre caras activas | Ancho ibérico |
| Eje de cada carril | a 0,869 m del eje de la vía | Del ancho y el carril |
| Separación entre vías paralelas | 4,50 m | Elegida. El mínimo de la norma es 3,808 m, pero no deja sitio para nada en medio |
| Vías con andén, postes o torres en medio | 9,00 m o más, de 4,50 en 4,50 | Elegida |
| Radio mínimo | 190 m; en vías de maniobra muy apuradas, 150 m | Supuesto |
| Desvío | radio 190 m, tangente 1:9 (6,34°) | Muy parecido al de tangente 0,11 de Renfe |

**En cuesta no hace falta ninguna pieza distinta.** Todo se coloca como si el terreno fuera llano, y luego se sube cada vértice lo que mide el suelo en ese punto, `(x, y, z)` → `(x, y + suelo(x, z), z)`: vías, desvíos, cruces, trenes, edificios, bocas de túnel y árboles. Con cuestas de hasta 46 milésimas y cambios de pendiente suaves, la deformación no se ve. Para que una pieza larga siga el suelo tiene que llevar un corte cada 10 m como mucho en cualquiera de sus niveles; las de vía lo cumplen. En el prototipo lo hace el sombreador (`suelo.js`), y en Unity se puede hacer igual o al doblar la malla. Así las conexiones de dos piezas coinciden también en cuesta, porque están en el mismo punto del plano.

No hay vía de ancho estándar. El AVE 100 está modelado con las ruedas a ancho ibérico, como los demás, y circula bien por estas vías; en una de 1435 mm no cabría.

#### Conexiones y línea central

Cada extremo de una pieza es un punto vacío, `Via_A`, `Via_B`…, a la altura del carril y con el frente mirando hacia fuera. Dos piezas se unen haciendo coincidir sus puntos, uno de cara al otro.

La ficha repite esos puntos en `conexiones` y da en `lineas` el camino que siguen los trenes: de qué conexión a cuál, y sus tramos en orden (`recta` con `largo_m`, `curva` con `radio_m` y `giro_grados`). Con eso el juego sabe dónde está el tren a cualquier distancia sin mirar la malla. `A` es siempre el origen. En un desvío hay dos líneas, `directa` y `desviada`; en una travesía, `recta` y `diagonal`, y en un cruce, `una` y `otra`.

#### Cómo cierran las piezas

Todo sale de que con tangente 1:9 dos vías a 4,50 m se unen en 40,5 m justos.

| Montaje | Piezas |
|---|---|
| **Escape** entre dos vías paralelas | Dos desvíos iguales unidos por la rama. No hace falta nada en medio. Ocupa 69 m |
| **Vía paralela** que sale de otra | Desvío, 9,85 m de recta y `Curva` del lado contrario |
| **Haz de vías** (peine) sobre una recta | Un desvío cada 40,5 m: entre uno y otro, un módulo de 6 m |
| **Haz en diagonal** | Los desvíos van sobre la diagonal, uno cada 40,75 m: entre ellos, un módulo de 6 m estirado un 4 % |
| **Cruzar una vía intermedia** | Desvío, travesía y desvío. Ocupa 109,5 m |

#### Cruces

Una curva puede cruzar otra vía con cualquier ángulo. `Cruce_30`, `Cruce_45`, `Cruce_60` y `Cruce_80` están dibujados con dos vías rectas, y el juego los ajusta a las de verdad.

- El origen está donde se cruzan los ejes. `una` va a lo largo y `otra` pasa hacia su derecha, girada los grados del nombre (`angulo_grados`, en la ficha).
- Acaban donde el eje de cada vía está a **2,25 m** del de la otra (`hasta_la_otra_via_m`). Desde ahí sigue la vía normal.
- **Cómo se ajusta:** cada vértice se lleva al punto que está a las mismas distancias de los dos ejes. Así no cambian ni el ancho de vía ni las gargantas. En las cuatro puntas, el corte se pone a escuadra con su vía, para que case con el módulo que sigue. La cuenta está en `Encaje`, en [`trazado.py`](../modelos/escenario/comun/trazado.py), y para el navegador en [`cruces.js`](../prototipo/wwwroot/cruces.js). Como la malla doblada, se hace una sola vez, al construir.
- Las dos vías de un cruce pueden ser rectas o curvas de 190 m de radio o más.

| Ángulo entre las vías | Modelo |
|---|---|
| De 23,5 a 37° | `Cruce_30` |
| De 37 a 52° | `Cruce_45` |
| De 52 a 70° | `Cruce_60` |
| De 70 a 90° | `Cruce_80` |

#### Desvíos

- `Aguja_izq` y `Aguja_der` son las piezas móviles, y `Tirante` la barra que las une. En reposo, el desvío está para la vía directa. La animación `Agujas_cambiar` (1,5 s) lo pone para la desviada; hacia atrás, lo devuelve.
- El nodo `Accionamiento` marca dónde va `Palanca_Marmita` o `Motor_Aguja`, que son modelos aparte. Su animación `Cambiar` se reproduce a la vez que la del desvío. En un desvío a la izquierda van girados 180°.
- La garganta (el hueco para la pestaña de la rueda) mide 90 mm. La real es de unos 45, pero las ruedas de los modelos la necesitan así.

### Catenaria

El hilo de contacto está a **5,30 m**, la altura habitual en España. Los pantógrafos de los modelos, plegados, no pasan de 4,60 m, y arriba del todo llegan a entre 5,58 y 5,85 m, así que todos alcanzan el hilo.

- El juego sube cada pantógrafo **solo hasta el hilo**: para la animación `Pantografo_1_subir` en el momento en que la mesilla está a 5,30 m. Al importar el tren, el pantógrafo viene a medio subir; hay que ponerlo al principio de la animación para verlo plegado.
- Cada soporte lleva dos puntos vacíos: `Hilo` y `Sustentador`, este 1,40 m más arriba. Un **vano** es un modelo de cable recto que se coloca del `Hilo` de un soporte al del siguiente y se estira a lo largo.
- Los cables **no se doblan en las curvas**: van rectos de poste a poste, como en la realidad, y en la curva se ponen los postes más juntos. En recta, el hilo va en zigzag, 20 cm a cada lado; en curva, siempre 20 cm hacia fuera.

| Radio de la curva | Distancia máxima entre postes |
|---|---|
| Recta, o más de 1200 m | 60 m |
| 1000 m | 57 m |
| 600 m | 44 m |
| 400 m | 36 m |
| 300 m | 31 m |
| 190 m | 25 m |

### Triángulos

| Tipo de objeto | LOD0 | LOD1 | LOD2 |
|---|---|---|---|
| Módulo de vía de 6 m | 7 000 | 700 | 120 |
| Curva, desvío o travesía (20 a 40 m) | 52 000 | 7 000 | 900 |
| Objeto pequeño: señal, poste, topera, banco | 6 000 | 2 000 | 700 |
| Mediano: cargadero, módulo de andén, caseta | 30 000 | 9 000 | 2 500 |
| Grande: edificio, cochera, grúa pórtico, puente | 70 000 | 22 000 | 6 000 |

Son topes, no objetivos: casi todo queda muy por debajo. Una playa de 10 vías de 400 m son unos 700 módulos; con los tres niveles repartidos por distancia no pasa del medio millón de triángulos.

### Materiales y texturas compartidos

Aquí las texturas **no van dentro de cada `.glb`**: están una sola vez en `modelos/escenario/texturas/` y los GLB las enlazan con una ruta relativa. Hay que copiar la carpeta entera al proyecto, sin mover unas cosas respecto a otras.

| Material | Para qué |
|---|---|
| `M_Via` | Vías y lo que va pegado a ellas |
| `M_Escenario` | Todo lo demás: ladrillo, hormigón, chapa, madera… |
| `M_Rotulos` | Carteles, números, relojes |
| `M_Cristal`, `M_Ventana`, `M_Agua` | Lisos, sin textura. Solo `M_Cristal` es transparente |
| `M_Lampara`, `M_Foco_rojo`, `M_Foco_verde`… | Luces, apagadas |

- Son hojas de tiras que se repiten. El color de la pintura va en el **color de vértice** (con la sombra de los rincones), así que un poste gris y uno verde usan el mismo material. El sombreador de glTFast ya lo tiene en cuenta.
- El nombre del material es la clave: al importar, Unity crea una copia por archivo, y hay que sustituirlas por un único material del proyecto con ese nombre (*Remap Materials*). Así el dibujo se agrupa y todo el escenario se pinta con unos pocos cambios de material.
- LOD1 y LOD2 usan las mismas texturas.

### Piezas que se mueven y que se encienden

| Pieza | Qué es |
|---|---|
| `Aguja_izq`, `Aguja_der`, `Tirante` | Desvío |
| `Palanca`, `Barra` | Accionamiento manual o eléctrico |
| `Barrera` | Pluma de un paso a nivel. En reposo, bajada; `Barrera_subir` la levanta |
| `Brazo`, `Brazo_1`… | Brazo de una señal mecánica |
| `Puerta_1`, `Puerta_2`… | Puertas de naves y cocheras |
| `Foco_<color>` | Foco de una señal o luz de aviso. Si hay varios del mismo color, `Foco_rojo_1`, `Foco_rojo_2`… Cada uno es una pieza suelta |
| `Lampara` | Todas las luces de alumbrado de un objeto |
| `Ventanas` | Ventanas que se iluminan de noche |
| `Carga` | Nodo vacío donde cae o se deja la mercancía |

- Todas las luces están **apagadas**. Para encender una se le cambia el material por su versión encendida, que es el mismo color con emisión. Los nombres de las que tiene cada objeto están en `luces`, en su ficha.
- Las animaciones están solo en LOD0, y `animaciones` da su duración en segundos. En LOD1 las piezas se llaman igual más el sufijo y se les puede copiar la posición. LOD2 puede no llevar alguna pieza pequeña.

### Carga y descarga

Un cargadero lleva un nodo `Carga` en el punto exacto por donde sale o se deja la mercancía, y en la ficha:

- `mercancias`: las mismas palabras que en las fichas de los vagones. Un vagón se atiende si coincide alguna.
- `punto_carga_m`: el punto, medido desde el origen. El tren se para con la boca o el centro del vagón debajo.
- `operacion`: `carga`, `descarga` o `ambas`.

### Industrias

Una industria es un solo modelo, al lado derecho de su vía, con el origen en el eje de esa vía. Usa los topes de triángulos de los objetos grandes. En su ficha:

- `produce` y `consume`: las mercancías que salen y las que llegan, con las mismas palabras que en los vagones. Toda mercancía tiene al menos una industria que la produce y otra que la recibe.
- `puntos`: los sitios donde se para el vagón. Cada uno lleva el nombre de su nodo (`Carga`, `Carga_2`…), sus `mercancias`, la `operacion` y `posicion_m`.
- `huella_m`: el suelo que ocupa, con el mismo formato que en `construcciones.json`.
- `Humo`, `Humo_2`…, `Vapor` y `Llama` son nodos vacíos para los efectos. `Plaza_1`… son sitios donde el juego puede aparcar vehículos.

### Grandes obras

Están en `modelos/escenario/obras/` y siguen las reglas de la vía: altura 0 en la cabeza del carril y tablero a −0,70 m, para que los módulos de vía sigan por encima.

- `hunde_m`: cuánto bajan las pilas de la altura 0. Se meten en el terreno lo que haga falta.
- Viaductos: módulos que se repiten cada `largo_m`. Tal cual, **solo en recta**; para una curva el juego los dobla y los estira por la línea de la vía (`Montaje.Puentes` da la línea y el largo de cada vano). `Viaducto_Moderno_1` es el de los [pasos elevados](formar_trenes.md#pasos-elevados): además se inclina con la rampa, y sus vanos van de 14 a 46 m para que los pilares no caigan en otra vía (`Montaje.Alzadas`). `Galeria_Aludes` ya trae cortes para doblarse.
- `Cubierta_Estacion` cubre seis vías, en las posiciones de `vias_x_m`, medidas desde la primera.
- `Puente_Levadizo_*`: la vía de encima tiene que colgar de la pieza `Tablero`, para que suba con ella.
- `Tunel_Montana_*` y `Galeria_Aludes` usan también los suelos de la naturaleza.

| LOD0 | LOD1 | LOD2 |
|---|---|---|
| 80 000 | 22 000 | 9 000 |

## Naturaleza

Árboles, plantas, rocas, montañas y construcciones del campo. Están en `modelos/naturaleza/<grupo>/`, con sus fichas en `datos/naturaleza/`. Siguen las reglas del escenario (metros, ejes, caras hacia fuera, texturas enlazadas) con estos cambios.

### Altura y colocación

- La altura 0 es el **suelo**, no la cabeza del carril. El origen está en el centro de la base. Al lado de una vía, el terreno queda en la cota −0,70 m del escenario.
- Todo lleva un trozo por debajo de 0 para que no asome el hueco en una ladera. Los árboles se plantan verticales aunque el suelo esté inclinado.
- El frente de una casa mira a +Z. Muros y vallas avanzan hacia +Z y se repiten cada `largo_m`.
- Los `Cortado_*` se meten en la ladera: por detrás y por debajo no están pensados para verse. Se repiten solapándolos un poco.
- `Carambanos` es la excepción: cuelga de la altura 0.

### Niveles de detalle

Los árboles tienen **cuatro niveles**; lo demás, tres. Son la palanca principal para los ajustes de gráficos: basta con mover las distancias.

| Nivel | Qué es en un árbol | Distancia de partida |
|---|---|---|
| `_LOD0` | Tronco, ramas y hojas en grupos pequeños | Hasta 60 m |
| `_LOD1` | El mismo esqueleto con menos ramas y grupos de hojas más grandes | 60 a 150 m |
| `_LOD2` | Tronco y unas pocas tarjetas grandes | 150 a 330 m |
| `_LOD3` | Dos planos cruzados con la foto del árbol. **4 triángulos** | Desde 330 m |

El tamaño y la silueta son los mismos en todos.

| Tipo | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---|---|---|---|
| Árbol | 8 000 | 2 500 | 600 | 12 |
| Planta o cultivo | 6 000 | 2 500 | 1 100 | |
| Roca, cortado, nieve | 6 000 | 1 600 | 400 | |
| Montaña de fondo, cárcava | 18 000 | 4 500 | 800 | |
| Casa, molino, aerogenerador | 45 000 | 4 500 | 2 000 | |
| Muro, valla, poste, torre eléctrica | 7 000 | 1 600 | 900 | |

Son topes; la mayoría queda por debajo. Una mata de hierba tiene entre 20 y 30 triángulos, y a partir de unos 75 m no hace falta dibujarla.

### Materiales

| Material | Para qué | Notas |
|---|---|---|
| `M_Hojas` | Hojas, hierba y flores | Recorte por transparencia (*Alpha Clip*, 0,5) y **dos caras** |
| `M_Lejanos` | Último nivel de los árboles | Igual que el anterior |
| `M_Naturaleza` | Cortezas, paja, pizarra, troncos de pared | Tiras, como `M_Escenario` |
| `M_Suelo_<nombre>` | 23 suelos de 4 × 4 m (el mar, 8 × 8) que se repiten sin junta | Los usan las rocas, las calles y el agua, y sirven también para el terreno |
| `M_Montes` | Montañas de fondo | Una sola textura para las ocho |
| `M_Escenario`, `M_Via`, `M_Rotulos`, `M_Ventana`, `M_Agua` | Los del escenario | Las casas usan sus ladrillos, revocos, piedra y madera |

- Todos los árboles comparten `M_Hojas` y `M_Naturaleza`: un bosque entero son dos materiales.
- Las normales de las hojas apuntan **hacia fuera de la copa**, no de cada hoja, para que el árbol se ilumine como un volumen. No hay que recalcularlas al importar.
- En la textura de las hojas conviene activar *Preserve Coverage* (`Mip Maps Preserve Coverage`, 0,5). Sin eso, los árboles se ven pelados de lejos.
- El color de vértice lleva la sombra y un pequeño cambio de tono de una hoja a otra. Para que dos árboles iguales no se noten, el juego puede girarlos, escalarlos entre 0,85 y 1,2 y variar algo el color.
- La hierba, mejor **sin proyectar sombra**: queda más clara y cuesta mucho menos.
- El viento no está en el modelo. Un sombreador puede mover los vértices de `M_Hojas` según su altura sobre el origen.

### Suelos

`modelos/naturaleza/suelos/` tiene, para cada uno, color, normales y una tercera imagen con sombra, rugosidad y metal (`ORM`). Son las capas del terreno de Unity (*Terrain Layer*), con tamaño 4 × 4 m. Como las rocas usan los mismos, un cortado y la ladera donde se apoya tienen el mismo color.

### Qué va en cada clima

`datos/naturaleza/biomas.json` es la receta de cada clima: suelos, árboles y plantas con su peso, cuántos por hectárea, pendiente a partir de la que sale la roca, casas, cercas y montañas de fondo. En la ficha de cada modelo, `climas` dice dónde encaja. Los números son un punto de partida para ajustar en el juego.

| Clima | Dónde |
|---|---|
| `atlantico` | Asturias, Galicia |
| `alpino`, `alpino_invierno` | Suiza, en verano y nevada |
| `meseta` | Castilla-La Mancha |
| `mediterraneo` | Costa y monte bajo del sur |
| `desierto` | Tabernas |
| `boreal` | Siberia en invierno |
| `atlantico_otono`, `atlantico_primavera` | El norte, en otoño y en primavera |
| `nordico` | Escocia y Noruega |

En las fichas, `climas` solo lleva la primera palabra: `atlantico_otono` busca en los de `atlantico`. `alpino_invierno` tampoco aparece: sus modelos son los `_Nevado` y `_Nevada`, marcados como `alpino` o `boreal`.

### Montañas de fondo

Las ocho son montañas enteras, de 2,2 a 3,6 km de lado, para el horizonte. De cerca se nota que la textura es grande: van bien a partir de 1 km. La base queda a la altura 0 y conviene hundirla unos metros. El relieve donde se juega es el terreno de Unity, no un modelo.

### Piezas que se mueven

| Modelo | Pieza | Animación |
|---|---|---|
| `Molino_Manchego` | `Aspas` | `Aspas_girar`, una vuelta en 12 s |
| `Aerogenerador` | `Rotor` | `Rotor_girar`, una vuelta en 4 s |

Las dos se repiten sin salto. `Torre_Electrica` lleva los puntos vacíos `Cable_1` a `Cable_6` y `Cable_Guarda`, y `Poste_Telefono`, `Hilo_1` a `Hilo_8`, donde se cuelgan los cables.

## Ciudad

Edificios, calles, mobiliario y vehículos. Están en `modelos/ciudad/<grupo>/`, con sus fichas en `datos/ciudad/`. Siguen las reglas de la naturaleza (altura 0 = suelo, texturas enlazadas, tres niveles) con estos añadidos.

- **Frente.** La fachada de un edificio y el morro de un vehículo miran a +Z. Las señales y los semáforos, al revés: su cara mira a −Z, hacia quien llega avanzando en +Z.
- **`huella_m`**: el suelo que ocupa un edificio, con el mismo formato que en las industrias.
- **`Plaza_1`…**: sitios donde el juego puede aparcar un coche. En la calle con aparcamiento también dan el giro.
- **Alturas.** La calzada queda a 0,06 m y la acera a 0,20 m. Lo que se pone encima se sube eso.
- **Calles.** `conexiones` funciona como en las vías, con un dato más: `seccion`. Solo se unen dos bocas de la misma sección. Los tramos con `doblable` se repiten y se doblan.
- **Pintura.** `M_Pintura` es un color liso que cambia de un vehículo a otro. No hay que unificarlo al importar: es donde el juego pone el color.
- **Interior.** En el LOD0 de los turismos, los cristales usan `M_Cristal` (transparente) y dentro hay asientos, volante y salpicadero. En los demás niveles son `M_Ventana`, opacos.
- **Marcas.** Ningún coche, tienda ni cartel lleva marcas, nombres o logotipos reales.

- **`epoca`**: años en que encaja un vehículo u objeto (`modelos/ciudad/epoca`).
- **`clase_`** en la ficha dice con qué tope de triángulos se comprueba, cuando no es el de su grupo.
- **`se_repite`** y **`largo_m`**: tramos que casan consigo mismos hacia el fondo (murallas, vallas, pasarelas, pista de aterrizaje).
- **`colgado`**: la altura 0 no es el suelo, sino el cable del que cuelga (cabinas y sillas de telecabina).
- **Piezas que se ocultan.** `Carga`, `Equipaje` y `Contenedor` son mallas aparte: sin ellas, el vehículo va vacío.
- **Animaciones.** Solo en el LOD0, y la ficha dice cuántos segundos duran. Las de feria, riego, hélices y grúas se repiten sin salto.

| Material nuevo | Para qué |
|---|---|
| `M_Letreros`, `M_Letreros2` | Tiendas, señales de tráfico, carteles y matrículas |
| `M_Pintura`, `M_Plastico` | Carrocería y piezas negras de los vehículos |
| `M_Faro`, `M_Piloto` | Luces de los vehículos, apagadas |

| Tipo | LOD0 | LOD1 | LOD2 |
|---|---|---|---|
| Edificio | 80 000 | 14 000 | 6 000 |
| Vehículo | 32 000 | 5 500 | 2 400 |
| Tramo de calle | 4 000 | 1 500 | 600 |
| Cruce o rotonda | 4 500 | 3 000 | 1 500 |
| Grande: catedral, estadio, noria, grúa torre | 80 000 | 22 000 | 9 000 |
| Mobiliario, semáforo, señal | 8 000 | 1 500 | 700 |

## Agua

Están en `modelos/agua/<grupo>/`, con sus fichas en `datos/agua/`. Siguen las reglas de la naturaleza con estos añadidos.

- **Alturas.** En ríos, costa y obras, 0 es el terreno de la orilla. En los barcos, 0 es la línea de flotación. `agua_m` y `mar_m` dan la altura del agua: −1,1 m en los ríos y −2,5 m en el mar.
- **`hunde_m`**: lo que la pieza baja de la altura 0. El terreno tiene que dejar ese hueco.
- **Cauces.** `conexiones` y `seccion` (`rio`, `arroyo`, `canal`), como en las calles. Los que llevan `se_repite` casan consigo mismos cada `largo_m`.
- **Agua en movimiento.** `Agua`, `Espuma` y `Cascada` son piezas aparte y su dibujo va a lo largo de la corriente: basta con desplazar la textura.

| Tipo | LOD0 | LOD1 | LOD2 |
|---|---|---|---|
| Tramo de río o de costa | 7 000 | 2 600 | 900 |
| Obra, faro, acantilado, cascada | 45 000 | 9 000 | 4 000 |
| Barco | 40 000 | 7 000 | 3 200 |

## Personas y animales

Están en `modelos/vida/<grupo>/`, con sus fichas en `datos/vida/`. Pies en la altura 0 y la cara hacia +Z.

- **Material.** Todo usa `M_Vida`, salvo algún objeto que llevan en la mano. Una multitud son muy pocos cambios de material.
- **Animaciones.** `Andar`, `Pastar` y `Volar`, según el modelo. Aquí las tiene también el **LOD1**; el LOD2 va quieto. La postura de reposo es la de estar parado.
- **`paso_m`**: metros que avanza una persona en un ciclo de `Andar`.

| Tipo | LOD0 | LOD1 | LOD2 |
|---|---|---|---|
| Persona o animal | 15 000 | 1 500 | 600 |

De cerca, la cara tiene relieve, las manos tienen dedos y la ropa hace pliegues. Eso solo se carga en el LOD0.
