# Prototipo de «Formar trenes»

El primer modo de juego, en el navegador. Se ve en 3D con los modelos del repositorio, o como un plano desde arriba. Sirve para comprobar si maniobrar es divertido antes de montar nada en Unity. **El dibujo es para tirar:** lo que queda son las reglas y lo que se aprenda.

No copia las reglas: ejecuta el mismo C# de [`logica/`](../logica/README.md) dentro del navegador, con las fichas de `datos/`.

| Fichero | Qué hace |
|---|---|
| `Puente.cs` | Lo que la página puede pedirle al juego |
| `preparar.mjs` | Aligera los modelos para el navegador y los deja en `wwwroot/modelos` |
| `wwwroot/juego.js` | Pantalla para elegir el mundo, mandos, cámara, avisos, obras y dibujo del plano |
| `wwwroot/escena.js` | La vista en 3D: coloca cada modelo donde dicen las reglas |
| `wwwroot/relieve.js` | Los montes en el plano y en 3D, con sus trincheras y las bocas de los túneles, y las líneas de altura del plano |
| `wwwroot/rios.js` | El río en el plano y en 3D, con sus laderas, y los puentes de piedra |
| `wwwroot/suelo.js` | El suelo que sube y baja en 3D, y que todo suba y baje con él |
| `wwwroot/clima.js` | Lluvia, nieve y tormenta de arena |
| `wwwroot/dibujo.js` | Cada vehículo en el plano |
| `wwwroot/malla.js` | Las doce direcciones en las que se construye: pasa de la cuadrícula a metros y dibuja lo que va girado |
| `wwwroot/cruces.js` | Ajusta el modelo de un cruce a sus dos vías |
| `wwwroot/alzadas.js` | Los pasos elevados en 3D: levanta la vía, dobla el viaducto y hace el terraplén |
| `wwwroot/senales.js` | Las luces de las señales |
| `wwwroot/sonido.js` | Sonidos hechos por el navegador, sin grabaciones |

La forma de las vías sale de las reglas, que empiezan con `datos/patios/patio_2.json` y el jugador cambia. El plano y el 3D van a la misma escala, la real.

## La vista en 3D

Usa [three.js](https://threejs.org). `escena.js` no calcula nada del juego: pregunta a las reglas dónde va cada pieza de vía, cada vehículo, cada bogie y cada carga (`Montaje` y `Colocacion`, en `logica/`). En Unity se harán las mismas preguntas.

- **Modelos:** los originales no se tocan. `preparar.mjs` hace copias comprimidas, con los tres niveles de detalle en un fichero: 353 modelos en unos 211 MB. Los coches de un tren comparten sus texturas, que van aparte, en un fichero por tren: así las de un AVE entero ocupan lo mismo en la tarjeta gráfica que las de un solo coche. Van como glTF en texto, porque hay sitios web que no sirven ficheros `.glb`. Al abrir solo se bajan los que hacen falta, unos 14 MB. Los vagones y las cargas van sin el nivel de primer plano. Se guardan fuera de git, porque se rehacen con una orden.
- **Cámaras:** cerca, lejos, desde arriba, delante del tren y desde la cabina. En la cabina se mueven los mandos, la aguja del velocímetro y los limpiaparabrisas, y arrastrando se mira alrededor. Con dos cabinas se cambia de una a otra según el sentido; con una sola, al ir hacia atrás el maquinista se asoma.
- **Edificios:** los que tienen piezas que se mueven van sueltos y no en lotes. `trabajar()` pone cada pieza según por dónde va el trabajo, y va llenando el vagón. El surtidor y la torre de arena no se mueven: mientras una locomotora reposta, la página les dibuja una manguera.
- **Los viajeros:** la gente que espera sale en el andén, hasta 16 personas por estación, en los sitios que dicen las reglas. Mientras suben, el tren abre las puertas de ese lado, en los coches que quedan junto al andén. Los modelos de las estaciones traen un nombre de ejemplo; la página pone encima el de cada una.
- **El mundo:** el suelo de cada zona, el mar y los bosques los dibuja la página con lo que dicen las reglas (`Mundo`). Los árboles son formas sencillas repetidas, para que un mapa grande cueste lo mismo que la playa sola. De un túnel solo se enseña por dentro aquel en el que está la cámara.
- **Las cuestas:** la escena se monta como si todo fuera llano. Al dibujar, la tarjeta gráfica sube cada punto lo que mide el suelo ahí, así que ni los modelos ni las posturas cambian. La cámara y lo que se toca con el ratón hacen la misma cuenta en `suelo.js`. La luz del terreno exagera la cuesta, que a su escala casi no se ve.
- **El río:** su modelo es un tramo recto de 12 m. `rios.js` pone uno detrás de otro y los dobla por la línea que dan las reglas; las laderas las hace la página, porque su altura cambia. En la hierba y en la grava se abre el hueco con una máscara. Los puentes de piedra también se doblan, para que valgan en una curva, y donde hay varios pegados se reparten el ancho y se quedan sin pretil en medio.
- **Los pasos elevados:** las reglas dan la altura de la vía a trozos y dónde hay viaducto. `alzadas.js` sube los módulos de vía y la catenaria, dobla los vanos de hormigón y hace el terraplén. Los trenes traen su altura y su inclinación en la postura. En el plano, cada vía elevada se dibuja encima de las que tiene debajo, con sus trenes.
- **Las señales:** el modelo va con todos los focos apagados. `senales.js` pone delante el que está encendido, con un resplandor que se ve desde lejos y solo por delante.
- **El tiempo:** se elige en «Ayuda», o que vaya cambiando. No hay capas por modelo: todos los materiales llevan el mismo añadido con tres medidas (mojado, nieve y polvo), y las partículas van con la cámara. En Unity se haría igual, con un sombreador común y un sistema global. Solo se ve y se oye: las reglas no cambian.
- **Si el equipo va justo,** baja la nitidez él solo. El 3D nunca impide jugar: si falla o tarda demasiado, se abre el plano y se puede volver a intentar con «Ver en 3D».
- La chatarra y el abono no tienen modelo propio dentro de algunos vagones: es el de otra mercancía, teñido.

## Probarlo

Con el SDK de .NET 8 y Node 20 o posterior. Primero, los modelos; medio minuto la primera vez, y luego solo los que hayan cambiado:

```bash
npm --prefix prototipo ci
```

```bash
npm --prefix prototipo run preparar
```

Después, el juego. Hace falta un servidor web, porque no funciona abriendo el fichero:

```bash
dotnet publish prototipo -c Release -o /tmp/prototipo
```

```bash
python3 -m http.server 8000 --directory /tmp/prototipo/wwwroot
```

Y se abre `http://localhost:8000`. La partida se guarda en el navegador.

## Ponerlo en un sitio web

Se sube `wwwroot` entero. La carpeta `motor` va siempre completa y de la misma compilación: `blazor.boot.json` guarda la huella de cada pieza, y si una es de otra compilación el juego no se abre, aunque pese lo mismo. Al terminar, se comparan las huellas de lo subido con las locales, no los tamaños.
