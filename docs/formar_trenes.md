# Modo «Formar trenes»

Cómo se juega al primer modo, el de maniobras, que es también el del mapa con zonas. Las reglas están programadas y probadas en [`logica/`](../logica/README.md); se puede jugar en el [prototipo de navegador](../prototipo/README.md), y el aspecto definitivo llegará con Unity.

Estado de cada cosa: **decidido** (lo ha elegido el responsable del proyecto), **propuesto** (ya funciona así, pero falta su visto bueno) y **abierto**.

## La idea

Llegan trenes de mercancías con vagones al azar. El jugador decide en qué vía deja cada uno, carga los que vienen vacíos y, con ellos, le hacen un pedido: «3 vagones de carbón, 2 de grano y 5 de madera, para Sevilla». Uno de cada tres es de viajeros: una unidad que recoge gente en el pueblo y se va, o un tren de coches que se forma igual que los demás. Conduce la locomotora de maniobras, cambia agujas, engancha, empuja y suelta hasta formar el tren. Luego le pone una locomotora de línea, da la salida, y llega el siguiente pedido. Si las vías se le quedan cortas, construye otras.

**Decidido:**

- El objetivo es cargar los vagones de los trenes que llegan, montar cuando se quiera el tren que se pide, y mandarlo a la salida, a mano o solo.
- Maniobras de verdad, no elegir los vagones de una lista.
- Los trenes llegan con vagones al azar y el pedido sale de los vagones que hay. Pueden llegar varios, y el jugador elige dónde dejarlos.
- Los trenes no aparecen sin más: llegan por una vía desde fuera del mapa, saliendo de un túnel, y se van por otra. Cada una puede estar en cualquier esquina: ver [Por dónde llegan y se van](#por-dónde-llegan-y-se-van).
- Ninguno de los dos túneles está unido a la playa al empezar: la vía la hace el jugador.
- Un tren es de mercancías o de viajeros, nunca las dos cosas.
- El jugador construye sus propias vías de maniobra, y es gratis.
- No hay dinero: ni se gana ni se gasta.
- Los edificios se ponen donde el jugador quiera.
- Se juega en un mapa inventado con las zonas que elija el jugador. Es parte de las maniobras, no un modo aparte.
- Ninguna zona crece: son las que se eligen al configurar la partida, y se quedan como salen. Lo principal es hacer maniobras. Las zonas que crecen van en otro modo: [«Ciudad»](ciudad.md).
- El pueblo es una zona más: su estación da viajeros como la mina da carbón. En los mapas medianos y grandes puede haber varios.
- A una vía se le puede poner nombre y mandar allí un tren, que va solo.
- Un vagón parado cerca de un desvío no cierra la vía de al lado. Lo único que no se puede es mover una aguja con un vehículo encima.

## Una vuelta completa

Al empezar, antes de nada, se une cada túnel a la playa.

1. Hay un pedido y uno o más trenes esperando fuera. De cada uno se ve qué vagones trae y cuáles sirven.
2. Se da entrada a un tren. Sale del túnel de llegada, viene solo hasta la playa y, desde ahí, se conduce su locomotora hasta la vía que se quiera. O se le manda derecho a una vía, y va solo.
3. Su locomotora se suelta y se aparta, para llevarse luego el pedido. Si no hace falta, se puede ir sola.
4. Con la locomotora de maniobras se junta el pedido **en la vía que se quiera**. Los vagones que han venido vacíos, antes se cargan en su zona: ver [Cargar vagones](#cargar-vagones).
5. Se engancha una locomotora de línea por el lado de la salida y se da la salida, o se lleva el tren a mano hasta el túnel. Si algo está mal, el tren no sale y el juego dice qué falla. Se corrige y se vuelve a intentar.
6. Aparece el siguiente pedido y, si hay sitio, llegan más trenes. Lo que no se usó sigue donde se dejó.

**Propuesto:**

- Los trenes esperan el tiempo que haga falta: no hay prisa. Esperan uno, dos o tres según el nivel, y se puede pedir que venga otro.
- El juego solo trae vagones hasta llenar un 30 % de las vías, para que quede sitio donde maniobrar. Con más vías construidas, llegan más. Pidiendo trenes se puede pasar de ahí.
- Vale cualquier locomotora de línea que pueda con el peso, o varias. Siempre hay una que puede, en la playa o esperando.

## Por dónde llegan y se van

**Decidido:** hay dos vías que siguen fuera del mapa, una de llegada y otra de salida. Cada una sale de un túnel, y puede estar en cualquier esquina. Además:

- **Ninguno de los dos túneles está unido a la playa.** La vía la hace el jugador.
- **Al dejar pasar un tren que espera, se le puede mandar derecho a una vía,** si se quiere.
- **El tren acabado se manda a la salida a mano o automáticamente.**

**Propuesto** lo demás:

- **De cada túnel asoma un trozo de vía,** y la playa acaba en un mango por cada lado. Falta la vía de en medio. Mientras falte, abajo lo dice, con un botón «Tender su vía» que abre «Construir» con la curva y la catenaria ya elegidas y enseña de dónde a dónde hay que arrastrar. Con una curva por túnel basta, en cualquier mapa.
- **La vía que llega a cada túnel se llama sola** «Vía de llegada» o «Vía de salida», se haga como se haga. Sin catenaria, los trenes eléctricos no entran, y el juego lo dice.
- **Al mandarlo derecho a una vía** se elige lo mismo que con cualquier otro: que pare, enganche, suelte los vagones o los cargue, o que vaya a una estación. Si algo se lo impide, sigue esperando fuera, o entra y espera a que se quite.
- **Salida automática:** con «Dar la salida», el tren va solo desde la vía en la que esté. Pone las agujas y espera a los que pasen.
- **Salida a mano:** se lleva el tren al túnel. Al llegar a la boca se revisa sin pararlo y, si está bien, sigue y cuenta igual. Si no, se para y dice qué le falta. La de maniobras puede entrar y volver.
- **Las esquinas las echa a suertes el mapa,** y siempre son dos distintas. Se ven en la muestra de antes de empezar, y «Otro mapa» las cambia. También las hay si se juega sin zonas.
- **El tren que espera está dentro del túnel,** donde no se ve. Al darle entrada sale con la locomotora por delante, recorre la vía de llegada y, si no se le ha dado otro destino, se para solo antes del primer desvío. Con el ritmo del juego en «Muy rápido» suele tardar unos 40 segundos en un mapa pequeño y un minuto en uno grande.
- **Mientras viene se puede hacer otra cosa:** se cambia de locomotora y se sigue con lo de antes. O se coge ese tren a medio camino, con ◀ o ▶.
- **Llegan de uno en uno.** Si la vía de llegada está ocupada, antes hay que apartar lo que haya en ella.
- **Al dar la salida, el pedido ya cuenta como hecho.** El tren se va solo, el jugador vuelve a la locomotora de maniobras, y desaparece cuando está entero dentro del túnel. A un tren que se va ya no se le puede mandar nada.
- **La locomotora va del lado por el que se sale,** que puede ser la izquierda o la derecha. Si llega por el otro, hay que darle la vuelta al tren por una vía libre.
- **Lo que hay junto a cada boca no se toca.** El resto es del jugador: puede quitar esas vías cuando quiera y llevarlas por otro sitio.
- A los lados de la playa quedan dos mangos, uno a la izquierda y otro a la derecha, para maniobrar sin meterse en las líneas.
- Las partidas que ya estaban empezadas siguen con las vías que tenían.

## Elegir el mundo

**Decidido:** antes de empezar se eligen las zonas del mapa según lo que se quiera cargar, y el juego inventa uno distinto cada vez. El mapa es pequeño, mediano o grande. El jugador pone los cargaderos y las vías que unen las zonas. Un cargadero solo carga en su zona. Una barra dice cómo de escarpado es el terreno.

**Propuesto** lo demás:

| Zona | Qué da | Qué pide primero, si alguien lo da | Qué hay |
|---|---|---|---|
| Monte maderero | Madera | Combustible, abono, carbón | Bosque, aserradero y pilas de troncos |
| Mina de carbón | Carbón | Madera, acero, combustible | Mina y montones |
| Mina de hierro | Mineral de hierro | Combustible, acero, madera | Mina a cielo abierto y montones |
| Cantera | Balasto | Combustible, acero, madera | Cantera y montones |
| Puerto | Contenedores | Automóviles, grano, bobinas | Muelle, grúas, barcos y mar |
| Campo de cereal | Grano, abono y fruta | Combustible, palés, madera | Campos, cooperativa y silos |
| Cementera | Cemento y ceniza | Carbón, balasto, mineral de hierro | Fábrica |
| Refinería | Combustible | Acero, cemento, contenedores | Refinería y depósitos |
| Altos hornos | Arrabio | Mineral de hierro, carbón, balasto | Alto horno y montones |
| Acería | Bobinas, acero y chatarra | Arrabio, carbón, combustible | Acería y chatarrería |
| Polígono industrial | Mercancía en palés y paquetería | Contenedores, bobinas, madera | Naves |
| Fábrica de automóviles | Automóviles | Bobinas, acero, palés | Fábrica |
| Cuartel | Vehículos militares | Combustible, paquetería, grano | Cuartel |
| Pueblo | Viajeros | Madera, cemento, carbón | Casas, plaza, iglesia y estación |

Del hierro al coche hay una cadena entera: la mina da el mineral, los altos hornos lo convierten en arrabio, la acería en bobinas y la fábrica en automóviles. Se puede jugar con una parte.

Lo que pide cada una está contado en [Lo que piden las zonas](#lo-que-piden-las-zonas).

| Tamaño | Terreno | Zonas | De ellas, pueblos |
|---|---|---|---|
| Pequeño | 4,3 × 2,2 km | Hasta 14: una de cada | Uno |
| Mediano | 5,4 × 2,7 km | Hasta 15 | Hasta 2 |
| Grande | 6,5 × 3,2 km | Hasta 16 | Hasta 3 |

**Decidido:** hasta en el mapa pequeño caben todas las zonas a la vez, una de cada, y además un tren muy largo. **Propuestas** las medidas.

- Si se eligen más pueblos de los que caben, el mapa crece solo. Las partidas ya empezadas siguen con el tamaño que tenían. «Otro mapa» inventa otro con lo mismo.
- Cada zona mide unos 600 × 300 m y tiene una parte libre para las vías y los cargaderos. El puerto siempre está en un borde, junto al mar.
- **Dónde se carga:** un cargadero carga lo que da la zona donde está. Al ponerlo, el juego dice qué cargará y qué se puede vaciar. Para vaciar vagones sirve en cualquier parte. Las partidas que empezaron con la carga en cualquier sitio siguen así.
- Se empieza con la playa de vías hecha, o solo con las dos líneas, un apartadero y la vía larga, para hacerla uno mismo.
- Todos los trenes traen algo de lo que dan las zonas, y los pedidos lo prefieren.
- Se va más deprisa que en la playa: ver [Velocidad](#velocidad).
- Los edificios de las zonas se pueden quitar, y también poner otros.
- Se puede jugar sin zonas, como hasta ahora. Las partidas ya empezadas siguen igual.

Las zonas y los tamaños están en [`datos/mundo.json`](../datos/mundo.json).

### Montes y túneles

**Decidido:** con una barra se elige si el mapa es más o menos escarpado. Entre la playa de vías y las zonas puede haber montes, y hay que atravesarlos o rodearlos.

**Propuesto** lo demás:

- La barra va de **llano** a **muy escarpado**, pasando por **con lomas** y **montañoso**. El mapa se ve cambiar al moverla. Las zonas no se mueven de sitio. Al principio sale un poco por debajo de la mitad.
- **En túnel o en trinchera, sin elegirlo.** Donde el monte sube 9 m o más, va en túnel; donde sube menos, se abre una trinchera. Las bocas salen solas, y al trazar la vía se ve cuántos metros irán en túnel.
- **Rodear siempre se puede.** A cada zona se llega sin túneles, por lo llano o por un puerto entre los montes, aunque se tarde más.
- Un túnel no cuesta nada ni tiene largo máximo, como el resto de lo que se construye. Puede llevar curvas y desvíos dentro.
- La playa de vías, las zonas y la salida de los dos túneles no tienen montes encima. Las dos líneas sí pueden pasar por alguno, y lo atraviesan en túnel. En una ladera no se pueden poner edificios.
- En el plano, los túneles van a rayas y los trenes que van dentro se ven más claros. Desde la cabina se ve el túnel por dentro.

### Cuestas

**Decidido:** las vías suben y bajan. **Propuesto** cómo:

- **La vía va pegada al suelo,** menos en un [paso elevado](#pasos-elevados), y el suelo sube y baja tan poco a poco que cualquier tren puede con él. No hay que elegir alturas ni hacer rampas: se tiende la vía como siempre, y las cuestas nuevas no impiden construir nada.
- **La playa y la costa están a la misma altura, y cada zona a la suya.** El monte maderero, la mina y la cantera suelen quedar en alto. El suelo de cada zona es llano. Con muchas zonas en un mapa pequeño quedan tan juntas que no da tiempo a subir mucho: ahí lo que hay son lomas por el camino.
- **La misma barra de los montes dice cuánto.** En llano no hay cuestas. Con la barra a la mitad son de 28 milésimas como mucho, es decir, 28 metros por kilómetro, y en lo más escarpado, de 46. Entre el sitio más alto y el más bajo suele haber entre 20 y 30 metros, y entre 40 y 50 en lo más escarpado. En un mapa pequeño con todas las zonas, 8 y 16.
- **Los montes van encima,** con sus túneles y sus trincheras, y un túnel puede ir en cuesta. Rodear también sirve para subir más despacio.
- **Cuesta arriba, un tren cargado tarda más en coger velocidad;** cuesta abajo, menos. Con 20 vagones y una cuesta de 25 milésimas, 1350 m se hacen en casi 4 minutos en lugar de 2 y pico. A una locomotora sola casi no le afecta.
- **Ninguno se queda sin poder subir.** Por debajo de 20 km/h siempre queda fuerza para seguir, por mucho que pese. Al frenar se para en los mismos metros que en llano, y un tren o un vagón parado no se va cuesta abajo.
- **Se ve antes de construir.** En el plano, cada línea fina son 5 metros más de altura, y al lado del nombre de cada zona pone cuánto está por encima de la playa. Al tender una vía sale lo que sube, su cuesta más dura y un dibujo de su perfil. Al conducir, la cuesta que lleva el tren sale junto a la velocidad: «↗ 12‰».
- Las partidas que ya estaban empezadas siguen siendo llanas.

### Ríos y puentes

**Decidido:** hay ríos y se cruzan por puentes. **Propuesto** cómo:

- **Un río por mapa, y se puede quitar.** Al elegir el mundo se pone «Con un río» o «Sin río». Cruza el mapa de lado a lado, baja siempre y, si hay puerto, acaba en el mar. Pasa entre la playa de vías y alguna zona, así que para llegar a ella hay que cruzarlo. Si alguna vez no cabe, el juego lo dice.
- **El puente sale solo, como el túnel.** Se tiende la vía por encima del río y ya está: no se elige ni cuesta nada. Al trazarla se ve cuántos metros irán por el puente.
- **Encima se puede hacer lo mismo que en tierra:** curvas, desvíos, cruces, catenaria y varias vías juntas. Los trenes no van más despacio.
- **De hierro o de piedra, según el sitio.** Una vía recta y sola sobre un valle poco hondo va por un puente de hierro. Las demás van por arcos de piedra, más altos cuanto más hondo es el valle.
- **El valle depende de la barra del terreno.** En llano, el agua va casi a ras de suelo. En lo más escarpado, el valle puede tener más de 20 metros de hondo. Cerca del mar siempre es bajo.
- La playa de vías, las zonas y las bocas de los dos túneles quedan fuera del río. Las dos líneas sí pueden cruzarlo, por un puente. Dentro de él no se pueden poner edificios, y un andén acaba antes de llegar.
- El río se ve en el plano, en el mapa pequeño y en la muestra de antes de empezar.
- Las partidas que ya estaban empezadas siguen sin río.

## La playa de vías

Así empieza:

```
            ┌──────────────────── vía larga ─────────────────────────────────┐
topera ── mango ──D1─────────── vía 1 ───────────────────D5──D6── mango derecho ── topera
                    └D2──────── vía 2 ───────────────────┘    └── apartadero
                       └D3───── vía 3 ── topera
                          └D4── vía 4 ── topera
                             └─ vía 5 ── topera
                                └── vía 6, con el silo de grano y el cargadero de carbón ── topera
```

El **mango** es la vía sin salida donde la locomotora retrocede con los vagones para pasar de una vía a otra. Las dos líneas, la de llegada y la de salida, salen con un desvío del final del mango o del final del mango derecho, según a qué esquina vayan. La vía 6 no cuenta como sitio para guardar vagones.

**Decidido:** en cualquier mapa, también en el pequeño, hay sitio para un tren muy largo. **Propuesto** cómo: con la **vía larga**, que va por detrás de la vía 1 de un mango al otro. En ella cabe entero un tren de 750 m sin pisar ninguna aguja, y se entra y se sale por los dos lados, así que se forma ahí sin cortar la salida. Tiene catenaria. No cuenta para los vagones que trae el juego, aunque se puede usar para lo que se quiera. En el lado por el que no sale ninguna línea hay detrás una **vía de vuelta**, para que las locomotoras pasen de una punta a otra del tren. Si se juega sin playa, también está. Las partidas ya empezadas no la tienen, pero se puede construir.

El trazado, sin la vía larga ni las dos líneas, que las pone el juego, está en [`datos/patios/patio_2.json`](../datos/patios/patio_2.json): otra playa es otro fichero, sin tocar código. `patio_1.json` es la misma sin la vía 6; las partidas empezadas con ella siguen valiendo.

El terreno mide unos 3000 × 855 m, con las vías del principio en el centro. Las partidas empezadas con menos ganan el resto al abrirlas. **Propuesto** el tamaño.

## Mandar un tren a una vía

**Decidido:** se le pone nombre a un tramo de vías, se manda allí un tren y va solo. Puede haber varios a la vez, y pueden repetir sus viajes hasta que se les diga.

**Propuesto** cómo:

- Se elige qué tren, a qué vía y qué hace al llegar: **parar**, **enganchar lo que haya**, **soltar los vagones** o, si allí hay un cargadero, **cargar** o **vaciar**. Donde hay agua o combustible, también **repostar**: ver [Repostar](#repostar).
- Para cargar o vaciar, va poniendo cada vagón en su sitio, uno detrás de otro. Si a alguno no llega porque falta vía para moverse, lo dice.
- Pone las agujas él solo y da la vuelta donde le cabe el tren entero, casi siempre en el mango. No toca ni aparta nada: si hay vagones en medio, no hay sitio o falta catenaria, lo dice antes de salir. Si lo que estorba son vehículos parados, se le puede decir que espere, y sale cuando se quitan.
- Se para al fondo de la vía, un metro antes de lo que haya, o debajo del cargadero si lleva un vagón que le sirva.
- Va a la velocidad elegida, que en un mundo es la que pueda si no se le dice otra, y engancha despacio, así que no da golpes. Se puede parar cuando se quiera, y al pulsar una flecha se vuelve a conducir a mano.
- Ir solo no cambia los puntos.

### Repetir viajes

**Propuesto** cómo:

- En la misma ventana, «Que lo repita». Se añaden las paradas en orden, cada una con su vía y lo que hace allí: «cargar en la mina, vaciar en el puerto». Hacen falta dos por lo menos.
- Da vueltas hasta que se pare. Abajo se ve por cuál va, qué vagón está cargando y qué le toca después.
- **También cambia de vagones:** «enganchar los de la vía 2, cargar en la mina, soltar en la vía 3». Solo engancha vagones sueltos, nunca un tren con su locomotora.
- **Carga lo que luego pueda vaciar** en las otras paradas, si no se le dice qué.
- **Si le falta algo, espera** y sale solo cuando lo hay: que haya vagones, que haya sitio, que se quite lo que estorba o que pase otro tren. Dice a qué espera.
- **Si no tiene arreglo, se para y dice por qué,** por ejemplo si se ha quitado el cargadero. Con «Continuar» sigue por la parada que le tocaba, también después de llevarlo a mano o de mandarlo a otro sitio.
- **No se encierra:** en una vía sin salida o en una rampa entra empujando los vagones. Si para eso la locomotora tiene que ir al otro lado, se le ponen dos paradas más, soltar y enganchar en una vía con dos salidas, y ella da la vuelta.
- Sus vagones no cuentan para los pedidos mientras da vueltas.
- Se guarda con la partida. Si se parte una vía al construir, va al trozo que tiene el cargadero.
- No da estrellas ni dinero. Solo se ve lo que lleva hecho.

### Varios a la vez

**Propuesto** cómo:

- Se pueden mandar todos los que se quiera, cada uno a su velocidad, y llevar otro a mano mientras tanto. Mandar un tren no cambia el que se lleva; con «Ver» se pasa a mirar otro, que sigue yendo solo.
- Abajo sale una línea por cada uno: adónde va, a qué espera si espera, y un botón para pararlo.
- **Cada tren reserva su camino antes de salir,** entero, y suelta lo que va dejando atrás. Por eso no se quedan a medias tapándose el paso. Si el camino coincide con el de otro, espera a que pase, o da un rodeo si es corto. Si solo se cruza con él, sale, y espera al llegar al [cruce](#cruces) si hace falta.
- **Si cada uno quiere ir adonde está el otro,** uno se aparta a una vía libre, deja pasar y luego sigue. Solo cuando no hay dónde apartarse se quedan parados, y lo dicen: hay que mandar uno a otra parte.
- **El tren que lleva el jugador** se para solo antes de la vía por la que va a pasar otro, y sigue después si se mantiene pulsada la flecha. Con la ayuda quitada, no.
- Las agujas de un camino reservado salen en gris y no se pueden mover. En el plano, el camino sale en azul.
- Si algo aparece en medio, el tren se para antes y sigue cuando se quita.
- Mientras se construye, o con una ventana abierta, todos se paran. Se puede construir con trenes de camino, menos en las vías por las que van a pasar.
- Los viajes se guardan con la partida: al volver a abrirla, los trenes siguen a donde iban.
- Si hay dos locomotoras iguales, cada una lleva su número.

### Señales

**Decidido:** las señales están a la vista, para que se vea por qué espera un tren. **Propuesto** cómo:

- **Las pone el juego,** una antes de cada desvío y de cada cruce, y las cambia de sitio si se construye. Solo informan: no quitan ni añaden ninguna regla.
- **Hay dos tipos.** Las altas van donde se llega corriendo, en una vía larga y sin otras al lado: verde, amarilla o roja. En la playa son bajas, blancas o rojas, y caben entre dos vías.
- **Roja:** la aguja está puesta para la otra vía, hay algo encima de la aguja o del cruce, por ahí va a pasar otro tren, o el que tiene delante está esperando.
- **Amarilla:** se puede pasar, pero la siguiente está roja o la vía se acaba.
- **Al tocarla dice por qué,** con el nombre del tren al que se espera.
- Los trenes que van solos se paran antes de ella, a unos 40 m del desvío, si la vía es larga. El que lleva el jugador también, cuando viene otro.
- Van a la derecha de la vía, y a la izquierda si no caben. No las hay en túneles, en puentes ni en lo alto de un paso elevado, ni donde no queda sitio para esperar.
- En 3D, la que se ve por detrás lleva un punto con su color, salvo las blancas.

Los nombres se ponen en «Construir», con «Nombres»: hasta 20 letras, sin repetir. Valen para cualquier vía, de desvío a desvío y también las curvas, menos los dos túneles por los que se llega y se sale, y se conservan aunque se siga construyendo.

## Lo que piden las zonas

**Decidido:** todas las zonas piden algo que dan las demás, para que cada viaje tenga un destino. No se gana nada con ello: al completar un pedido se avisa, se cuenta y la zona pide otra cosa. **Propuesto** todo lo demás:

- **Cada zona necesita hasta tres cosas,** de las que dan las otras zonas del mapa, y las va pidiendo por turno. Las primeras son las más suyas: carbón para los hornos de la acería, madera para apuntalar la mina. Con cualquier mezcla de zonas, lo que da una lo necesita alguna otra. Si se eligen pocas zonas, alguna puede no pedir nada.
- **Empieza por 4 vagones** y cada pedido completo tiene uno más que el anterior, hasta 12.
- **Se vacían en la zona,** en un edificio que descargue eso y que pone el jugador. Al ponerlo, el juego dice si allí se puede vaciar algo que haga falta.
- **Lo que llega antes de tiempo se guarda** y cuenta cuando le toque. Si se lleva algo que la zona no necesita, se vacía igual, pero no cuenta.
- **«Zonas» lo cuenta todo:** qué pide cada una y para qué, quién lo da, qué edificio falta y cuántos pedidos ha completado. Desde ahí se puede ir a verla y **traer vagones vacíos** para llevarlo: de 4 a 8 iguales, con una locomotora que puede con ellos llenos. También se lee en el mapa, debajo de su nombre.
- **El arrabio va en vagones torpedo,** que pesan 300 t llenos. No salen del mapa: ni vienen en los trenes que llegan ni se piden para otra ciudad. Solo vienen con «traer vagones vacíos», y menos de los que se pidan, porque una locomotora no puede con más.
- **Una zona da siempre lo suyo,** aunque no reciba nada, y esto está decidido: la acería da acero aunque no le llegue carbón. Así nunca falta qué cargar.
- **No hay prisa ni castigo.** Si no se le hace caso, una zona se queda como está. No da estrellas.
- Al elegir el mundo se ve qué pedirá cada zona. Las partidas de antes también lo tienen, y las que empezaron cuando las zonas crecían conservan los edificios que salieron.

Lo que hay en cada zona y lo que pide está en [`datos/mundo.json`](../datos/mundo.json).

## El pueblo y los viajeros

**Decidido:** el pueblo es una zona más del mapa. Se genera con sus casas y su estación, y da viajeros como la mina da carbón. En los mapas medianos y grandes puede haber varios, y la gente viaja de uno a otro. Los viajeros son la carga de los trenes de viajeros, y el pueblo, con su estación, el sitio donde se cargan. **Propuesto** todo lo demás:

- **Es la única zona que se puede repetir:** hasta dos pueblos en un mapa mediano y tres en uno grande. Al elegir el pueblo sale debajo «Cuántos pueblos».
- **Quedan lejos unos de otros:** siempre a más de 1 km, y lo normal son casi 3. Así hay viaje, y rectas para los trenes rápidos.
- **No son iguales.** El primero es el de siempre. El segundo es más grande, con pisos y casas con soportales, y el tercero es de chalés. Tampoco empiezan pidiendo lo mismo.
- **Con una estación con vía basta.** Cada pueblo ya viene con la suya: la gente que sube se va por el túnel de salida. Con dos, además, va de una a otra. La otra puede ser la de otro pueblo o ponerse donde se quiera, al lado de una vía. Hay tres: apeadero, estación de pueblo y estación grande, con andenes de 48, 84 y 120 m.
- **Una estación se llama como su pueblo** o, si está fuera, como la vía que pasa por ella. El nombre sale en sus carteles.
- **La gente llega sola al andén,** hasta que esperan tantos como viven en el pueblo. Tarda unos 8 minutos. En el primero viven unas 200 personas, que llenan un tren de cercanías, pero no un AVE; en el segundo, unas 600, que sí lo llenan; y en el de chalés, unas 170. Si el jugador pone más casas, hay más gente.
- **Cada pueblo manda a los suyos,** así que un tren va lleno de gente en los dos sentidos. Si se bajan en una estación de fuera, quieren volver al cabo de un par de minutos. Un viaje entre dos pueblos cuenta en los dos. Nadie se enfada ni se va, por mucho que tarde el tren.
- **Los trenes de viajeros se piden** en «Zonas», en la ficha del pueblo, con «Traer un tren de viajeros», y llegan ya formados, por el túnel, como los demás. Esperan tres como mucho, y no quitan sitio a los de los pedidos.
- **Llevándolo a mano,** se para en el andén y se pulsa «Abrir las puertas». Basta con que queden 10 m de tren junto al andén: un tren más largo que el andén abre solo los coches que tiene delante. Suben y bajan en 8 segundos, más un poco por cada persona, hasta 40. Si el tren se mueve antes, nadie sube ni baja.
- **Yendo solo,** en «Mandar un tren» se elige una estación en vez de una vía: para centrado en el andén y abre él. También sirve de parada en un recorrido que se repite, y entonces la gente va a donde el tren para.
- Las eléctricas necesitan catenaria hasta el andén.

| Tren | Qué lleva |
|---|---|
| Ferrobús, TRD, «Camello» y serie 599 | Unidades diésel. Van a cualquier vía |
| Cercanías 440 y 447, Civia y serie 449 | Unidades eléctricas |
| AVE 100, 102 «Pato» y 103, y Avlo | Unidades eléctricas de 200 m, con entre 318 y 581 plazas |
| Alvia 130 | Unidad eléctrica de 184 m |
| Talgo Pendular con una 354 | Diésel, siete coches que van siempre juntos |
| Coches 8000 con una «Mikado» | Vapor, tres coches |
| Coches 10000 con una 319 | Diésel, tres coches |
| Coches Estrella con una 269 | Eléctrica, cuatro coches |
| Expreso de noche con una 269 | Eléctrica, cuatro coches: uno de segunda, dos de literas y uno de camas |
| TEE francés «Grand Confort» con una BB 15000 | Eléctrica, cuatro coches |
| TEE «Rheingold» con una 103 | Eléctrica, cuatro coches, con el mirador |

La lista está en [`datos/trenes_viajeros.json`](../datos/trenes_viajeros.json). Una unidad no se parte; de una locomotora sí se sueltan los coches. El Talgo se engancha y se suelta entero, porque sus coches comparten las ruedas, y por eso no sirve para los pedidos de viajeros.

Los rápidos corren más que los demás en las rectas largas: ver [Velocidad](#velocidad). Un tren de 200 m cabe en la vía de llegada y en casi todas las vías de la playa.

## Construir vías

Las vías van sobre una cuadrícula que sale de las [piezas de vía](contrato_modelos.md#vías), para que lo construido se pueda montar con ellas:

| Medida | Valor | De dónde sale |
|---|---|---|
| Entre dos vías | 4,50 m | Dos desvíos iguales unidos por la rama desviada |
| Celda, a lo largo | 13,50 m | Un tercio de lo que hace falta para cambiar de vía |
| Pasar a la vía de al lado | 40,50 m, tres celdas | Los mismos dos desvíos |

- **Tender:** se arrastra de un punto a otro. Donde toca otra vía se pone el desvío solo, y donde dos se cruzan, la travesía. Por ella pasan los trenes de uno en uno, como en cualquier [cruce](#cruces).
- **Curva:** une dos puntos cualesquiera; ver [Curvas](#curvas).
- **Quitar:** una vía entera, de desvío a desvío, o solo un trozo.
- **Catenaria:** se pone y se quita en cada vía.
- **No se puede:** meter desvíos más juntos de lo que miden, salirse del terreno, tocar lo que hay junto a los dos túneles, ni cambiar una vía que tiene un vehículo encima. El juego dice por qué.
- Las vías rectas de unos 70 m o más reciben un número.

### En cualquier dirección

**Decidido:** una playa y sus edificios se pueden poner a lo largo del mapa, en vertical o en diagonal. **Propuesto** cómo:

- **De 15 en 15 grados,** que son doce direcciones. En cada una hay la misma cuadrícula, girada, así que los desvíos, los cargaderos, la catenaria y el puente giratorio funcionan igual en todas.
- **La dirección la pone el dedo.** Una vía suelta toma la más parecida a la que se arrastra. Si empieza o acaba en otra vía, sigue la de ella, y al lado de una que va casi igual queda en paralelo. Los puntos del suelo se giran para enseñarla.
- **Dos vías de direcciones distintas se unen con una curva.** También se pueden cruzar si se llevan 30° o más y no hay un desvío a menos de 15 m.
- **La curva que acaba donde no hay nada** elige su final según hacia dónde va. «Girar el final» lo cambia de 15 en 15 grados.
- **Un edificio al lado de una vía se pone en la dirección de ella.** Lejos de las vías, se gira con «Girar 15°».
- Las flechas mueven el tren a la izquierda o a la derecha de la pantalla, como siempre. En una vía vertical, la derecha es hacia arriba.
- Lo que trae el mapa al empezar sigue yendo a lo largo: la playa de maniobras, las zonas y las estaciones de los pueblos.

### Curvas

Con ellas se llega a cualquier sitio del terreno y se da la vuelta. **Propuesto** todo:

- Se arrastra de un punto a otro. Si se empieza o se acaba donde termina una vía, la continúa; si es en medio, se pone el desvío solo.
- El juego busca el camino más corto que cabe, con arcos de 190 m de radio, el de las piezas de vía. «Otra forma» prueba otro recorrido entre los mismos puntos.
- Cada una es una vía con su nombre, «Curva 1», que se puede cambiar. Se le puede poner catenaria y mandar allí un tren.
- Puede cruzar otras vías si no van casi en paralelo ni hay un desvío cerca, o pasar por encima de ellas. Junto a las bocas de los dos túneles, no. Ver [Cruces](#cruces) y [Pasos elevados](#pasos-elevados).
- Una media vuelta ocupa 380 m de ancho. Por eso el terreno es ahora más grande.
- Las flechas mueven el tren hacia ese lado de la pantalla. Si a mitad de curva cambia de dirección, sigue avanzando hasta que se para.
- Sus extremos pueden mirar a cualquiera de las [doce direcciones](#en-cualquier-dirección), y así se llega a una playa en diagonal.

### Cruces

**Decidido:** donde se cruzan dos vías, un tren espera a que pase el otro, y el cruce tiene su propio modelo. **Propuesto** cómo:

- **Los trenes que van solos** piden el cruce al acercarse, no al salir, para no tener parados a los demás mientras vienen de lejos. El que llega segundo se para unos 10 m antes, dice a quién espera y sigue él solo.
- **El que lleva el jugador** también se para solo si viene otro, a unos 40 m, y sigue si se mantiene pulsada la flecha. Con la ayuda quitada no se para, y puede chocar.
- **Un vagón cierra el cruce si está encima,** a menos de 8 m del centro, o de menos si las vías se cruzan casi en ángulo recto. Más lejos no estorba, como pasa con los desvíos. Si nadie lo va a mover, los trenes dan un rodeo o esperan a que se quite.
- Un tren que va solo intenta no quedarse parado encima de un cruce.
- En el plano, un cruce cerrado lleva un aro naranja.
- Las vías se pueden cruzar con cualquier ángulo a partir de 24°. Con menos, casi en paralelo, el juego no deja.
- El modelo se pone solo, siempre con traviesas de madera, y se ajusta al ángulo y a la curva. Si está pegado a un desvío o a otro cruce no cabe, y las vías se ven una encima de otra. Los trenes esperan igual.
- Los postes de la catenaria se apartan para no quedar en medio de la vía que cruza.

### Pasos elevados

**Decidido:** una vía puede pasar por encima de otra, y así ningún tren espera. **Propuesto** cómo:

- **Se elige al trazar una curva,** con la casilla «Por encima de otras». Una curva que ya está hecha se sube, o se baja al suelo, tocándola con «Por encima». Las vías rectas van siempre por el suelo.
- **La altura la pone el juego:** 8,7 m de carril a carril, para que quepa debajo un tren con catenaria. La rampa es la más suave que cabe, entre 25 y 50 milésimas. Si el terreno ya sube o baja, cuenta con ello, y entre los dos pueden llegar a unas 80 en un mapa muy escarpado.
- **Hace falta sitio:** unos 230 m a cada lado de la vía de abajo. Si no lo hay, el juego lo dice.
- **Puede pasar por encima de varias vías, de sus desvíos y de otra curva ya elevada,** hasta tres alturas. También de sí misma, si da la vuelta. Bajo un monte, no.
- **Se pone al día sola.** Si se quita la vía de abajo, baja al suelo. Si se tiende otra que la cruza, pasa por debajo.
- **La parte baja va sobre un terraplén de hierba y la alta, sobre un viaducto de hormigón,** que sirve también de puente si por ahí pasa el río. Los pilares se apartan de las vías de abajo.
- Encima se puede poner catenaria. En la rampa, los trenes notan la cuesta como cualquier otra.
- Para volver a bajarla al suelo no puede haber vehículos en las dos vías, justo donde se cruzan.

### Edificios

También se ponen y se quitan edificios, con sus modelos: silos, cargaderos, grúas, muelles, puente giratorio, cocheras, surtidores, talleres, luces, montones, fábricas y casas de pueblo. La lista está en [`datos/construcciones.json`](../datos/construcciones.json).

- Los que cargan vagones van al lado de una vía, y se elige a qué lado. La cochera, el puente giratorio y las rampas, donde acaba una vía.
- No pueden pisar una vía ni otro edificio, y donde hay uno no se puede tender vía.

**Decidido:** construir es gratis. Los edificios de carga, el puente giratorio y las cocheras se pueden poner.

**Propuesto:** se hace con todo parado y se puede deshacer.

## Cargar vagones

**Decidido:** los vagones de los trenes que llegan se cargan: hay que ponerlos bajo la tolva o la grúa antes de formar el tren.

**Propuesto** todo lo demás:

- **En un mundo, todo lo que da alguna zona llega vacío,** desde el primer pedido, y el pedido cuenta con que se cargue allí. Lo que no da ninguna llega cargado, porque no habría dónde. Con el pedido delante, el juego dice en qué zona se carga y si falta el cargadero.
- Los que faltan para un [pedido grande](#trenes-grandes) siguen llegando cargados.
- Jugando sin zonas, el primer pedido viene siempre cargado. Desde el segundo pueden llegar vacíos, pero solo de los que se puedan cargar en algún edificio de la playa.
- Al principio hay dos edificios: el silo de grano y abono, y el cargadero de carbón, balasto y mineral. Los demás se construyen, y a partir de ahí también llegan vacíos sus vagones.
- La ayuda para el tren sola cuando el vagón está en su sitio. Entonces salen los botones para cargar, con lo que pide el pedido delante.
- Cargar tarda de 25 a 45 segundos del juego. Si el vagón se mueve antes de acabar, se queda como estaba.
- Todos los edificios que cargan también vacían, por si uno se equivoca de mercancía.
- Las rampas, al final de una vía, cargan varios vagones seguidos: primero el del fondo, porque los vehículos pasan de uno a otro.
- Un tren con un vagón vacío no sale.

| Edificio | Qué carga |
|---|---|
| Silo de cereal y abono | Grano, abono |
| Cargadero de carbón, balasto y mineral | Carbón, balasto, mineral de hierro |
| Nave de colada | Arrabio |
| Muelle cubierto | Palés, paquetería, fruta |
| Los demás | Lo que dice `carga` en [`datos/construcciones.json`](../datos/construcciones.json). Entre todos, cualquier mercancía |

## Puente giratorio y cochera

**Decidido:** el puente da la vuelta a una locomotora y la cochera la guarda.

**Propuesto:**

- El puente es un trozo de vía más y se puede cruzar. Con una locomotora sola encima y parada, da media vuelta en 20 segundos. Mientras gira no se puede mover; los demás trenes siguen.
- En la cochera se guardan las locomotoras que se quiera, de una en una y enteras dentro. Se sacan con «Cambiar de locomotora», mirando a la puerta. La de maniobras no se guarda.
- Ninguno de los dos se quita mientras se usa.

## Repostar

**Decidido:** los edificios que dan agua, arena y combustible a las locomotoras sirven para algo, pero **viene quitado de entrada**. Se pone en las opciones, con «Las locomotoras gastan agua, combustible y arena». Mientras está quitado, todo va como si esto no existiera: nadie gasta ni reposta, y esos edificios son de adorno.

**Propuesto** cómo es cuando está puesto:

- **Qué gasta cada una.** Las de vapor, agua y además fuel o carbón: la 151F y la A4 queman carbón, y las demás fuel. Las diésel, gasóleo. Las eléctricas no gastan. Todas llevan arena. Llegan llenas, y las de las partidas de antes también lo están.
- **Se gasta al andar,** y más cuanto más pesa el tren. Con uno de 400 t, el agua da para 25 km, el fuel y el carbón para 50 y el gasóleo para 80. Con la locomotora sola dan para algo más, y con un tren de 1.200 t, para la mitad. Paradas no gastan.
- **Nunca se queda un tren tirado.** Sin agua o sin combustible, la locomotora sigue, pero no pasa de 15 km/h. El juego avisa cuando queda menos de una quinta parte y cuando se acaba.
- **La arena se echa sola** cuando a un tren pesado le cuesta arrancar, y le da un 30 % más de fuerza. Sin arena arranca como hasta ahora.
- **Dónde se llena:** en la aguada, la toma de fuel, la carbonera, el surtidor de gasóleo y la torre de arena, puestos al lado de cualquier vía, también fuera de las zonas. Con la locomotora parada delante sale el botón «Repostar». El depósito vacío tarda 40 segundos en llenarse, y el de arena 20. Si se va antes, se lleva lo que le haya dado tiempo.
- **El depósito de agua y el de combustible** hacen que las tomas que tengan a menos de 150 m llenen el doble de deprisa. No hacen falta para que funcionen.
- **La ayuda para el tren en su sitio,** con el ténder debajo del brazo, solo si a la locomotora le queda menos de la mitad.
- **Los trenes que van solos** también repostan: es una de las cosas que pueden hacer al llegar. Si en la vía hay varias tomas, pasa por todas las que le sirven. En un recorrido, esa parada se la salta mientras lleve más de la mitad.
- **Se pone y se quita cuando se quiera,** también a media partida. Al quitarlo quedan todas llenas.

## Reglas de las maniobras

Propuestas todas, salvo las de las agujas y la del tiempo, que están decididas. La intención es que sea realista, pero tranquilo: **nada descarrila ni se rompe**.

| Situación | Qué pasa |
|---|---|
| Enganchar | Solo, al tocar otro vagón. Hasta 5 km/h es suave; más deprisa cuenta como golpe |
| Desenganchar | Entre dos vehículos cualesquiera, en parado |
| Topera | El tren se para. A más de 5 km/h cuenta como golpe |
| Aguja en contra | El tren se para solo al llegar al desvío |
| Aguja con vehículos encima | No se mueve |
| Vagón parado cerca de un desvío | No molesta a la vía de al lado. En 3D dos vagones podrían llegar a rozarse; se acepta |
| Locomotora eléctrica | No pasa de donde acaba la catenaria. Al principio solo la hay en el mango, las vías 1 y 2, la vía larga, el apartadero, el mango derecho y las dos líneas |
| Velocidad | 30 km/h como mucho si se juega sin zonas. En un mundo, más: ver [Velocidad](#velocidad) |
| Peso | Un tren pesado tarda más en arrancar y en frenar, y más todavía en coger velocidad cuesta arriba: ver [Cuestas](#cuestas) |
| Lluvia, nieve o tormenta de arena | Se ven y se oyen, pero los trenes arrancan y frenan igual. Por ahora no se busca tanto realismo |

## Velocidad

**Decidido:** en un mundo, los trenes rápidos pasan de 60 km/h en las rectas largas, y en las curvas siguen a 60.

**Propuesto** cómo:

- **Una recta es larga desde 500 m.** Da igual que tenga desvíos por en medio, si el tren sigue recto. También vale lo que va recto dentro de una vía con curvas.
- **Cada tren corre lo que pueda el más lento de sus vehículos,** hasta 160 km/h. Los de mercancías también: sus vagones aguantan 80, 100 o 120.
- **Frena solo antes de la curva,** y no vuelve a correr hasta que ha salido entero de ella. Pasa siempre, también a mano y con la ayuda quitada. Si se mueve una aguja justo delante de un tren que va deprisa, da un frenazo, pero no descarrila.
- **Mira más lejos cuanto más corre,** así que llega despacio a un vagón, a un andén o a una vía por la que va a pasar otro.
- El último botón de velocidad es lo que puede el tren que se lleva. Al mandar uno solo se elige entre 30, 60 y «Lo que pueda».
- Las partidas ya empezadas con zonas también lo tienen. Sin zonas, el límite sigue siendo de 30 km/h.

Saliendo parado y con una curva al final, se llega más o menos a esto:

| Recta | AVE 103 | Talgo Pendular | «Camello» |
|---|---|---|---|
| 1 km | 96 km/h | 93 km/h | 70 km/h |
| 2 km | 126 km/h | 118 km/h | 85 km/h |
| 3,4 km | 156 km/h | 143 km/h | 102 km/h |

## Pedidos

Un pedido siempre se puede cumplir con los vagones que hay en la playa y los de los trenes que esperan. Hay tres exigencias de orden:

- **Libre:** da igual cómo vayan.
- **Por grupos:** los de cada mercancía, seguidos.
- **Exacto:** los grupos, además, en el orden del pedido, empezando por la locomotora de línea.

**Decidido:** también se forman trenes de viajeros, y sus coches pueden ser de colores distintos. Cómo, en [Trenes de viajeros](#trenes-de-viajeros).

**Propuesto:** ocho niveles, con dos pedidos en cada uno. El último se repite sin fin.

| Nivel | Mercancías | Vagones | Orden |
|---|---|---|---|
| 1 | 1 | 2 o 3 | Libre |
| 2 | 2 | 3 o 4 | Libre |
| 3 | 3 | 5 o 6 | Libre |
| 4 | 2 | 4 a 6 | Por grupos |
| 5 | 3 | 6 a 8 | Por grupos |
| 6 | 2 | 4 a 6 | Exacto |
| 7 | 3 | 6 a 9 | Exacto |
| 8 | 4 | 8 a 12 | Exacto |

### Trenes grandes

**Decidido:** también hay pedidos grandes, realistas: el tren mide como mucho 750 m, y salen menos que los normales. **Propuesto** lo demás:

- **Son uno de cada seis pedidos,** desde el octavo: el 8, el 14, el 20… Nunca coinciden con uno de viajeros. Si la playa está muy llena de vagones que no le sirven, en su lugar sale uno normal.
- **Se llevan lo que ha ido sobrando.** Casi siempre se piden las mercancías de las que más vagones quedan en la playa, y así se vacía.
- **Miden entre unos 500 y 750 m,** contando dos locomotoras. Con las mercancías que pesan mucho y ocupan poco, como el mineral solo, no se llega a ese largo, así que van con otra o salen otras.
- **Pesan 2400 t como mucho,** sin las locomotoras.
- **Llevan pocas mercancías y muchos vagones de cada una:** una o dos en los niveles 4 y 5, y hasta tres del 6 en adelante. El orden que se exige es el de su nivel.
- **Suelen hacer falta dos locomotoras.** De las que llegan con sus vagones, cuatro de cada cinco veces ninguna puede sola, pero dos juntas sí. Si ya había una fuerte en la playa, a lo mejor basta con ella. Cuando van dos juntas, tiran las dos y las dos gastan.
- **Los vagones que falten llegan ya cargados,** en trenes normales, de 250 m como mucho. Los de cada mercancía vienen seguidos, y en la mitad de los trenes hay uno de otra cosa que hay que apartar. «Que venga otro tren» trae los que falten, si se ha perdido alguno.
- **Caben enteros en la [vía larga](#la-playa-de-vías).** Se juntan unos vagones en otra vía, la de maniobras los lleva allí y vuelve a por los siguientes. Al final se enganchan las locomotoras de línea por el lado de la salida. En las partidas de antes, que no tienen esa vía, se forman por partes en la de salida: las locomotoras de línea se llevan cada parte y vuelven marcha atrás a por la siguiente.
- **El túnel de salida es más largo que ellos:** tampoco estos desaparecen a la vista. En las partidas empezadas con túneles más cortos, se alargan al cargarlas.
- **En las partidas de una sola línea,** de antes de los túneles, no salen si no hay una vía lo bastante larga.

### Trenes de viajeros

**Decidido:** hay dos clases. Las **unidades** son lo sencillo: se mandan al pueblo y luego se van. Y un pedido también puede ser de **coches que no son de ninguna unidad**, como «3 coches de segunda, 1 de primera y 1 con cafetería, para Vigo», que se maniobra igual que con los vagones. Los trenes son de mercancías o de viajeros, nunca mezclados. **Propuesto:**

- **Son uno de cada tres pedidos:** el tercero, el sexto, el noveno… En un mundo con zonas, solo si se ha elegido algún pueblo. Jugando solo en la playa, siempre, y son todos de coches.
- **Se turnan:** el tercer pedido es una unidad, el sexto de coches, el noveno otra unidad… Las unidades son de cercanías hasta el nivel 3, y luego de cualquier clase, también un AVE.
- **La unidad que se pide llega de fuera.** Al darle entrada, o en «Mandar un tren», se elige la estación y si después **se queda o se va**. Si se va, no hay que hacer nada más: sube la gente, se le da la salida y el pedido cuenta. También se puede llevar a mano. Si se marcha vacía y sin contar, viene otra igual.
- **En un mundo, los dos tienen que llevar gente:** con que haya subido alguien en alguna estación, vale.
- **Hay cinco tipos de coche:** de primera, de segunda, con cafetería, de literas y de camas. Un coche restaurante cuenta como cafetería. La decoración y el país dan igual: que los colores se mezclan está decidido, y los coches franceses y alemanes entran igual que los de Renfe.
- **Son tan difíciles como los de mercancías de su nivel,** con dos o tres tipos de coche y siete coches como mucho. Siempre hay alguno de segunda, dos de primera como mucho y no más de uno con cafetería.
- **Uno de cada cuatro es de noche:** lleva coches de literas, dos como mucho, y uno de camas si es de tres tipos, en lugar de primera y cafetería. Los demás son de segunda.
- **Los coches llegan en un tren,** mezclados: los que faltan y alguno más, hasta que sobren dos contando los que ya haya en la playa. Son largos, y con más no quedaría sitio para maniobrar. Los que sobran sirven para el siguiente.
- **Si hacen falta más,** «Que venga otro tren con coches» los trae.
- **Los trenes de viajeros ya formados,** los que se piden para el pueblo, no cuentan: ni el pedido se hace pensando en sus coches, ni se resuelve nunca con uno de ellos tal como viene. Se pueden desmontar, si se quiere.
- **Un tren de coches que no es el del pedido se puede ir.** Al dar la salida, el juego dice qué le falta y deja elegir entre corregirlo y que se vaya sin contar. Así se va el tren que ha llevado a la gente, o los coches que estorban. Si se va sin contar, no cuesta estrella.

## Puntos

**Decidido:** sin dinero. **Propuesto:** sin reloj. Cada tren da de una a tres estrellas: una por salir, otra si estaba bien a la primera y otra si no hubo golpes. No se puede perder.

## Abierto

- **Los vagones de los pedidos grandes:** llegan ya cargados. Si también hay que ir a cargarlos, son unos treinta por pedido.
- **Los demás edificios:** las casetas, los montones y las fábricas siguen siendo de adorno.
