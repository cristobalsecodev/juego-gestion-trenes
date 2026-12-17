# Ficha: Renfe serie 252

Locomotora eléctrica Bo'Bo' construida por CAF, Meinfesa, Siemens y Krauss-Maffei. De ancho ibérico hay 60 unidades y de ancho estándar 15, estas para la línea AVE Madrid–Sevilla. Tiene una potencia de unos 5600 kW, cuatro motores de tracción y una masa de 86 a 90 t según la versión de tensión.

Modelo actual: **versión 6**, con la librea Renfe actual (blanca con franja gris superior y filetes morados), unidad 252-016-1. La forma de la caja, la puerta, las ventanillas, los faros, los pantógrafos y los equipos de techo salen del alzado acotado de wefer.com. El frontal bajo, los bogies y los bajos salen además de los planos de Vía Libre y de la presentación técnica de Renfe (sección «Planos»). Los colores y las franjas de la librea siguen saliendo de fotos.

**Versión de alto detalle.** Para esta versión se quitó a propósito el límite de unos 40 000 triángulos del contrato de modelos, para ver hasta dónde se puede llegar. Tiene unos 200 000 triángulos: la caja con más secciones, las lamas de las rejillas, las juntas de las ventanas, ruedas torneadas con su perfil, bogies completos, bajos con transformador, baterías y depósitos, y enganche de husillo con sus mangueras. Para el juego hará falta una versión ligera (LOD) que vuelva a cumplir el contrato.

## Medidas usadas

| Medida | Valor | Fuente |
|---|---|---|
| Longitud entre topes | 20,38 m | Wikipedia (es y en) y cota del plano |
| Anchura | 3,00 m | Wikipedia (es y en) y cota del plano |
| Altura | 4,31 m con el pantógrafo bajado | Wikipedia (es) y cota del plano |
| Distancia entre pivotes de bogie | 10,50 m | Wikipedia (en) y cota del plano |
| Empate de bogie | 3,00 m | Wikipedia (en) y cota del plano |
| Bajo de caja (centro) | 1,34 m | Cota del plano |
| Altura de topes | 1,06 m | Cota del plano |
| Distancia entre centros de topes | 1,85 m | Cota del plano (se lee «1850» en la cadena de cotas del frontal) |
| Bajo del quitapiedras | 0,165 m | Cota del plano |
| Diámetro de rueda | 1,25 m nueva, 1,17 m gastada | Vía Libre (enero de 2005) y presentación de Renfe |
| Ancho de vía | 1668 mm (ibérico) | Wikipedia |
| Freno | Dos zapatas por rueda, más freno eléctrico | Vía Libre (enero de 2005) |
| Enganche | Gancho y tensor de husillo | Vía Libre (enero de 2005) |

## Planos

**Alzado lateral, frontal (media vista) y planta** de wefer.com, `imatges/renfe/252-07.gif`. Se tomó de la copia del Internet Archive del 10 de abril de 2023: `http://web.archive.org/web/20230410104314/https://www.wefer.com/imatges/renfe/252-07.gif`. Es una imagen de 1100 × 464 px con cotas en mm. La copia local está en `referencias/` y no se sube al repositorio.

**Escala:** 0,021475 m/px, sacada de los 20 380 mm entre topes (949 px). Se comprobó con otras dos cotas: los 10 500 mm entre pivotes miden 488 px (21,5 mm/px) y los 3000 mm de empate miden 141 px (21,3 mm/px). La diferencia es menor del 1 %, así que la precisión es de unos ±2 cm.

**Referencias en la imagen:**
- la cabeza de carril está en y = 225,5 px, tanto en el lateral como en el frontal;
- el centro del vehículo está en x = 495,5 px;
- el eje del frontal está en x = 1076 px.

**Medidas sacadas del plano** (X desde el centro del vehículo, Z desde la cabeza de carril):

- **Perfil del frontal** en el eje (tablas `LEAN_Z` / `LEAN_L`):
  - el punto más adelantado está a 2,0 m de altura, a 0,41 m de la cara de los topes (X = 9,78);
  - por debajo de ese punto el frontal retrocede un poco, hasta 0,11 m en el bastidor;
  - el parabrisas es una rampa recta de unos 27° hasta la esquina del techo, a 3,88 m de altura y 1,48 m de los topes;
  - el techo de la cabina sube hasta la cumbrera unos 2,9 m por detrás del punto más adelantado.
- **Sección de la caja** (alzado frontal):
  - el costado es vertical hasta 3,12 m;
  - el faldón inclinado de las rejillas va de 3,27 m (a 1,46 m del eje) a 3,80 m (a 1,14 m del eje);
  - el techo es curvo y llega a la cumbrera a 4,10 m.
- **Rejillas:** 10 paneles de 1,22 m cada 1,30 m, entre X = ±6,50 y entre 3,27 y 3,80 m de altura.
- **Puerta de cabina:** X 7,05–7,72, Z 1,58–3,20. Tiene dos luces redondas a 1,84 y 2,27 m y asideros a los dos lados, entre 1,30 y 2,74 m.
- **Ventanilla lateral:** X 7,96–8,64, Z 2,61–3,22. Delante hay otra pequeña, junto al parabrisas: X 8,71 hasta el frontal, Z 2,74–3,15.
- **Frontal:**
  - parabrisas entre 2,62 y 3,30 m;
  - caja de faros bajos entre 0,39 y 1,05 m del eje y entre 1,56 y 1,80 m de altura, con el faro redondo por fuera y el piloto y la rejilla por dentro;
  - faro alto a unos 3,6 m, por encima del parabrisas.
- **Techo entre cabinas:** está rebajado. Entre los faldones de las rejillas hay un foso casi plano a 3,82 m (alzado: la base de los aisladores; planta: las líneas a Y = ±1,1 m). Termina en una pared a unos 45° que arranca en X = ±7,03 y llega al techo de la cabina hacia ±7,28 (en la planta, el arco que cruza el techo junto a cada cabina). Solo el techo de las cabinas llega a la cumbrera. En el modelo el foso se vacía de la caja con una resta booleana.
- **Pantógrafos** (bajados):
  - base a X = ±5,65, sobre cuatro aisladores a ±5,24 y ±6,07 que van de 3,82 a 4,00 m;
  - codo hacia la cabina, a X = ±7,50 y unos 4,19 m;
  - frotador a X = ±5,25, a 4,31 m, con los cuernos a Y = ±1,0 m;
  - cada pantógrafo va sobre una chapa desmontable de X = ±4,0 a ±6,55 y unos 2 m de ancho.
- **Equipos de techo** (planta, Y positiva hacia arriba en el dibujo):
  - barra de alta tensión a 4,07 m, por el eje entre X = −2,62 y 2,50; en cada extremo hace un quiebro en S hacia un lado distinto (Y = −0,36 hacia B, Y = +0,60 hacia A) y llega al pantógrafo;
  - aisladores de la barra en X = −3,60, −2,39, −1,42, −0,40, 0,31, 1,33, 2,35 y 3,54 (unos 0,22 m de alto);
  - disyuntor principal en X = 1,87, Y = −0,34: base redonda de 0,54 m y columna hasta 4,16 m;
  - junto al pantógrafo B (X −4,9 a −4,3): seccionador con un disco de 0,27 m, pararrayos y una caja pequeña;
  - junto al pantógrafo A (X 4,1 a 4,9): caja del seccionador, el aislador final de la barra, pararrayos y aisladores pequeños;
  - dos rejillas de ventilación de 1,0 × 0,64 m en X = −3,32 (Y = +0,71) y X = 3,30 (Y = −0,52);
  - una junta transversal del techo en el centro.
- **Bogies** (bogie izquierdo, centro en x = 253,5 px; tabla `FRAME_PROFILE`):
  - bastidor lateral de 4,4 m de largo con la cara superior a 1,03 m, por fuera de las ruedas;
  - entre las ruedas el bastidor baja en U hasta 0,38 m; ahí van dos muelles flexicoil por lado, de 0,47 a 1,03 m y unos 0,29 m de diámetro, que sostienen la caja;
  - sobre cada caja de grasa el bastidor queda a 0,88 m y apoya en dos muelles primarios, a ±0,25 m del eje;
  - amortiguador vertical a 0,72 m del centro, hacia un extremo, y amortiguador horizontal de lazo a unos 0,95 m de altura, hacia el otro;
  - motor de tracción entre los ejes. El freno, que en el plano parecía de disco, es de zapatas (Vía Libre).
  - la caja baja con una traviesa hasta la cara superior de los flexicoil.

**Alzados de Vía Libre** (enero de 2005, artículo «Locomotora 252»): `https://www.vialibre-ffe.com/pdf/5934_Locomotora_252.pdf`. En la página 92 hay un alzado lateral y un frontal completo, los dos acotados. La página 93 trae las características y la 97 la vista lateral en color de cada librea. Del frontal salen:
- **carenados de los topes:** de 0,63 a 1,34 m del eje y de 0,85 a 1,25 m de altura;
- **frontal bajo:** vertical hasta 0,55 m y luego en chaflán hasta 0,97 m del eje y 0,26 m de altura;
- **limpiavías:** delante de cada carril, a 0,85 m del eje;
- **faldón bajo la cabina:** baja hasta unos 0,29 m y no hasta 0,87 m, como se había leído en wefer.

**Presentación técnica de Renfe** («Las locomotoras de la serie 252 de RENFE», Grup Ferroviari de Enginyers Industrials de Catalunya): `https://www.eic.cat/gfe/docs/21807.pdf`. Trae dibujos en color con leyenda:
- **Bogie** (diapositiva 17), del que sale la disposición del modelo:
  - bastidor soldado cerrado;
  - cajas de grasa guiadas por brazos con silentblocs;
  - dos muelles primarios por caja;
  - dos flexicoil por lado, por fuera del bastidor, con un amortiguador vertical secundario;
  - amortiguadores verticales primarios y amortiguadores antilazo en esquinas opuestas;
  - motor y reductor entre los ejes, con árbol hueco;
  - areneros en los extremos;
  - captador ASFA bajo el extremo delantero.
- **Bajos** (diapositiva 16): el transformador va en el centro, entre los bogies, con las baterías y los depósitos de aire principales a los lados.
- **Frontal** (diapositiva 38):
  - mangueras de la tubería de freno (llave roja, por fuera) y del depósito principal (llave azul, por dentro);
  - manga de 3000 V a un lado y su conector al otro;
  - tomas de mando múltiple.
- **Techo** (diapositiva 35): confirma la planta de wefer.

**Fotos de Wikimedia Commons** (252-064, 252-069, 252-075 y 252-018, entre otras). Muestran:
- la viga de topes gris oscura a todo lo ancho;
- el frontal bajo y los faldones en gris claro;
- cuatro chapas de faldón entre los bogies, con cierres de cuarto de vuelta, que tapan el transformador;
- el borde trasero del faldón de cabina en diagonal.

**Comprobación:** `herramientas/referencias/comparar_alzado.py` renderiza el modelo a la escala del plano y lo superpone. Con la versión 3, la silueta del lateral y la del frontal coinciden con el plano en todo su contorno, salvo en los detalles finos de bogies, bajos y equipos de techo. Con la versión 4 el bastidor del bogie y los flexicoil también coinciden con el plano, y con la versión 5 el foso del techo y la altura de los equipos.

**Lo que no cuadra o no se ve en el plano:**
- **Faros bajos:** las fotos daban los faros a ±0,93 m del eje y 1,58 m de altura; el plano los pone más juntos y algo más altos. Se ha seguido el plano.
- **Librea:** el dibujo es de la época original, sin la librea actual. Los logotipos y las franjas siguen saliendo de las fotos.
- **Cota «1155»:** se lee en el lateral, junto a la cabina, pero no está claro a qué pieza se refiere.
- **Disyuntor:** en la planta está en X = +1,87, pero en el alzado hay una pieza alta, que parece el disyuntor, en X = −1,83, a la misma distancia del centro por el otro lado. Se ha seguido la planta, que es la que da su forma.
- **Equipos junto a los pantógrafos:** a esta escala no se distingue bien qué es cada aparato; los nombres (seccionador, pararrayos) son supuestos y las piezas son formas sencillas con la posición y el tamaño del plano.

## Medido en fotos

Usando la longitud y la anchura como escala. En la versión 2, el perfil del frontal, los faros, la puerta, las ventanillas y los pantógrafos también salían de fotos; ahora salen del plano.

- **Separación blanco/gris:** baja a 2,22 m en el morro y sube en curva hasta 3,24 m en el centro.
- **Filetes morados:** uno fino a 1,68–1,74 m y otro ancho a 1,49–1,63 m.
- **Logo "renfe"** centrado en el costado, de unos 4,4 m de ancho.
- **Colores** muestreados en la foto lateral: morado ≈ sRGB (0,47; 0,11; 0,32) y gris ≈ (0,36; 0,37; 0,41).

## Fotos de referencia (Wikimedia Commons)

- Frontal casi de frente, librea actual: 252-069-0 en Alicante (2024). Lateral con los faldones entre bogies: 252-064-1 en Valencia. Detalle de los faldones y la placa de datos: 252-075-7. Techo desde un puente: 252-018-7 (Altaria) en Vitoria.

- Categoría: https://commons.wikimedia.org/wiki/Category:Renfe_Class_252
- Vista lateral casi perpendicular, librea Renfe, 252-055-9 en Sagunto (Trainpix 94996).
- Tres cuartos frontal, librea Renfe: 252-066-6 entre Port Aventura y Tres Camins (Trainpix 199420).
- Frontal: 252.016 en Portbou. Lateral en movimiento: 252.044 en Martorell.
- Techo visto desde arriba, librea Altaria: 252-018 en Vitoria.

## Animación

`renders/renfe_252_movimiento.gif` muestra la locomotora pasando a 40 m en 4 s, con el pantógrafo trasero subido hasta el hilo de contacto (5,40 m). Se genera así:

```bash
blender -b --python herramientas/blender/renfe_252/build_252.py -- salida gif 24
python3 herramientas/blender/renfe_252/gif_252.py salida/gif salida/renfe_252_movimiento.gif 15 480
```

Las ruedas giran lo que corresponde al avance (ángulo = recorrido / radio).

## Pendiente de mejorar

- **Versión ligera (LOD)** que cumpla el contrato de unos 40 000 triángulos, para usarla en el juego.
- **Bogies:** faltan las bielas de tracción, las tuberías de freno y la timonería de las zapatas.
- **Bajos:** las piezas tapadas por los faldones son formas sencillas.
- **Equipos de techo:** son formas sencillas; faltan los cables finos entre aparatos y los detalles de cada pieza.
- **Logo:** se usa la tipografía de Blender con la "f" alargada a mano; el logotipo real de Renfe es más fino y espaciado.
- **Colores con sol directo:** el morado tiende a rosado en el render.
- **Variantes de librea:** Altaria (blanco y azul), AVE (blanco y gris) y las originales.
