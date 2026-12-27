# Lógica del juego

Las reglas del modo [«Formar trenes»](../docs/formar_trenes.md) en C#, sin nada de Unity: no dibuja ni lee el teclado. Así se puede escribir y probar sin el editor.

La carpeta es un paquete de Unity. Cuando exista el proyecto, se añade a su `Packages/manifest.json`:

```json
"com.trenes.logica": "file:../../logica"
```

La ruta es relativa a la carpeta `Packages` del proyecto. **Todavía no se ha probado dentro de Unity.** Se compila con sus mismos límites, C# 9 y .NET Standard 2.1.

## Qué hay

| Fichero | Qué hace |
|---|---|
| `Runtime/Catalogo.cs` | Lee las fichas de `datos/` |
| `Runtime/Vehiculo.cs` | Un vagón, un coche, una unidad o una locomotora de la partida, y qué cabe en cada vagón |
| `Runtime/Trazado.cs` | La forma de las vías en sus cuadrículas y los edificios, y cómo cambiarlos: tender, quitar, electrificar, poner, dar nombre |
| `Runtime/Malla.cs` | Las doce cuadrículas del terreno, iguales y giradas de 15 en 15 grados. Cuál es va dentro de la X de cada punto |
| `Runtime/Mundo.cs` | Inventa el mapa con las zonas elegidas, y dice qué da y qué necesita cada una |
| `Runtime/Relieve.cs` | Los montes: dónde están, qué altura tienen y qué parte de una vía va en túnel |
| `Runtime/Rio.cs` | El río: por dónde pasa, qué hondo es su valle y qué parte de una vía va por un puente |
| `Runtime/Cuestas.cs` | El suelo que sube y baja: a qué altura está cada punto del mapa y, con eso, cada vía |
| `Runtime/Lineas.cs` | Las vías de llegada y de salida: en qué esquina acaba cada una, su túnel y cómo se unen a la playa |
| `Runtime/Red.cs` | Tramos de vía, desvíos, toperas y salidas |
| `Runtime/Cruce.cs` | Dónde se cruzan dos vías, con qué ángulo y qué vehículos están encima |
| `Runtime/Alzado.cs` | Los pasos elevados: qué altura tiene cada curva que pasa por encima de otras vías |
| `Runtime/Corte.cs` | Vehículos enganchados y el trozo de vía que ocupan |
| `Runtime/Patio.cs` | Conducir, cambiar agujas, enganchar, desenganchar y chocar |
| `Runtime/Marcha.cs` | Los mandos de cada locomotora que se mueve y el camino que tiene reservado |
| `Runtime/Rutas.cs` | Qué agujas llevan a una vía, y si hay que ir y volver |
| `Runtime/Viaje.cs` | Cómo llega un tren solo a una vía, mirando si cabe donde tiene que dar la vuelta |
| `Runtime/Recorrido.cs` | Las paradas que un tren repite, y lo que lleva hecho |
| `Runtime/Turnos.cs` | Cuándo puede salir un tren solo si hay otros moviéndose: espera, da un rodeo o se aparta. También quién pasa antes por un cruce |
| `Runtime/Senales.cs` | Dónde va cada señal, qué enseña y por qué |
| `Runtime/Conductor.cs` | Maneja regulador y freno: ayuda al jugador, y lleva los trenes que van solos |
| `Runtime/Pedido.cs` | Los pedidos, de mercancías y de viajeros: inventarlos y revisar si el tren está bien |
| `Runtime/Partida.cs` | La partida entera: trenes que llegan, obras, estrellas, y guardar y cargar |
| `Runtime/Clientes.cs` | Lo que pide cada zona y lo que se le ha llevado |
| `Runtime/Viajeros.cs` | Las estaciones, y la gente que espera y viaja |
| `Runtime/Edificios.cs` | Lo que hacen los edificios: cargar y vaciar vagones, girar y guardar locomotoras |
| `Runtime/Depositos.cs` | Lo que gastan las locomotoras, y las tomas donde repostan |
| `Runtime/Fisica.cs` | Fuerza y peso, y el azar repetible |
| `Runtime/Curva.cs` | Una vía curva entre dos puntos cualesquiera de la cuadrícula |
| `Runtime/Eje.cs` | La línea central de la vía, en metros y con sus curvas |
| `Runtime/Colocacion.cs` | Dónde va cada vehículo, cada bogie y cada carga, para dibujarlos |
| `Runtime/Montaje.cs` | Qué piezas de vía, de catenaria y qué edificios hay que poner, y dónde |

## Cómo se usa

```csharp
var catalogo = Catalogo.DesdeCarpeta("datos");
var trazado = Trazado.DesdeJson(File.ReadAllText("datos/patios/patio_2.json"), catalogo.Construcciones);
var partida = Partida.Nueva(catalogo, trazado.ConTuneles(1), semilla: 1);     // con las vías de llegada y de salida en dos esquinas al azar, ya unidas. Con .SinUnir() las une el jugador. Sin túneles, los trenes aparecen en la línea de la derecha

// O en un mundo inventado, con las zonas de datos/mundo.json. Ya trae sus túneles, sin unir a la playa: LlegadaUnida y SalidaUnida dicen si ya lo están. "pueblo" se puede repetir: dos veces en uno mediano y tres en uno grande:
var (mundo, conZonas) = Mundo.Inventar(catalogo, trazado, new[] { "monte", "puerto" }, "pequeno", semilla: 1, escarpado: 40);
var otra = Partida.Nueva(catalogo, conZonas, semilla: 1, mundo: mundo);

partida.DarEntrada(partida.Esperan[0].Numero);   // devuelve por qué no puede, o null. Con túneles, el tren viene solo: lo lleva el Conductor, como a los demás

partida.Patio.PonerAguja("d1", true);
partida.Patio.Regulador = 0.5;
var eventos = partida.Avanzar(Time.deltaTime);   // enganches, golpes, paradas
var faltas = partida.DarSalida();                // vacía si el tren está bien. Con túneles, va solo desde donde esté

foreach (var o in partida.Ofertas()) { }                       // qué se puede cargar o vaciar con el tren donde está
var mal = partida.Cargar(vagon, "grano");                      // sin mercancía, lo vacía

var obra = partida.Trazado.Tender(12, 4, 27, 5, electrificada: false);   // puntos de la cuadrícula
if (obra.Error == null) partida.Construir(obra.Resultado);               // cambia partida.Patio por otro
```

Para que un tren vaya solo. Se puede repetir con otros sin esperar a que acabe. La velocidad es la que se le pide: si las vías o sus vehículos dan para menos, va a menos (`Tramo.Rectas` y `DefinicionPatio.VelocidadRectaKmh`):

```csharp
var conductor = new Conductor { VelocidadKmh = 30 };
var no = conductor.Enviar(partida, locomotora, "v5", AlLlegar.Enganchar);   // por qué no puede, o null
conductor.Mandar(partida, 0.05); partida.Avanzar(0.05);                     // en cada paso, de 0,05 s como mucho
foreach (var viaje in partida.Patio.Viajes) { }                             // adónde va cada uno y, en Espera, a qué espera
if (conductor.Aviso != null) { }                                            // alguno ha acabado: cómo, y si ha ido mal

no = conductor.DarEntrada(partida, partida.Esperan[0].Numero, "v2", AlLlegar.Soltar);   // uno que espera fuera, derecho a una vía. Si no puede, sigue esperando
if (conductor.Faltas != null) { }                                           // el jugador ha llevado su tren hasta el túnel de salida, y le falta algo

var r = new[] { new Parada(partida.Patio.Red.Tramos["v6"], AlLlegar.Cargar), new Parada(partida.Patio.Red.Tramos["v1"], AlLlegar.Vaciar) };
no = conductor.Repetir(partida, locomotora, r);                             // da vueltas hasta que se le diga; Cancelar lo para y Seguir lo continúa
foreach (var recorrido in partida.Recorridos) { }                           // por qué parada va, cuántas vueltas y, si se ha parado, por qué
conductor.Llevar(partida, otra);                                            // pasar a otra locomotora; las que van solas siguen
```

Con zonas, y con viajeros si hay un pueblo:

```csharp
partida.PedirTrenDeViajeros("camello");                                     // de datos/trenes_viajeros.json; espera fuera como los demás
foreach (var e in partida.Estaciones) { }                                   // por qué vía pasa, si sirve y cuánta gente espera
no = conductor.Enviar(partida, unidad, partida.Estaciones[0]);              // va sola, para en el andén y abre las puertas. Con ySale: true, cuando sube la gente se va por el túnel de salida
no = partida.Subir(partida.Patio.CorteDe(unidad), partida.Estaciones[0]);   // lo mismo, si se ha parado a mano
foreach (var c in partida.Clientes) { }                                     // de cada zona, qué pide, para qué y cuánto tiene
partida.PedirVagones("carbon", 4);                                          // vagones vacíos para llevarlo, con una locomotora que puede con ellos
while (partida.Noticia() is string que) { }                                 // lo que ha pasado en las zonas, para contarlo
```

En un mundo escarpado las vías suben y bajan. Todo lo que sale para dibujar va como si el terreno fuera llano; lo que hay que subirlo lo dice `Relieve.Suelo`:

```csharp
double alto = mundo.Relieve?.Suelo(x, y) ?? 0;                              // metros sobre la playa; null si el mapa es llano
float[] perfil = partida.Trazado.Perfil(obra.Piezas);                       // la altura de una vía, a trozos iguales, con lo que la suba un paso elevado; null si es llana
double cuesta = partida.Patio.CuestaMilesimas;                              // la del tren que se conduce, positiva si sube
var puentes = partida.Trazado.Puentes(obra.Piezas);                         // desde qué metro hasta qué metro va por un puente
```

Para dibujar:

```csharp
foreach (var pieza in Montaje.Todo(partida.Trazado)) { }              // modelo, sitio, giro y cuánto se estira. Un cruce trae además por dónde van sus dos vías (Una y Otra)
foreach (var puente in Montaje.Puentes(partida.Trazado)) { }           // los de piedra no salen en Todo: se doblan por su Linea. Los de hierro sí salen, pieza a pieza
foreach (var alta in Montaje.Alzadas(partida.Trazado)) { }             // lo que va por encima de otras vías: su línea, su altura sobre el suelo y dónde lleva viaducto. El resto va en terraplén
foreach (var corte in partida.Patio.Cortes)
    foreach (var (vehiculo, cuerpos) in partida.Posturas(corte)) { }   // cada modelo y sus bogies
var cargas = Colocacion.Cargas(vagon, catalogo);                      // respecto al nodo Carga del vagón
```

Todo sale en metros y con los ejes de Unity: X a la derecha del plano, Z hacia arriba, y el rumbo en grados, como el giro en Y. No se ha comprobado aún en Unity, pero sí con los modelos en el [prototipo](../prototipo/README.md). Las líneas centrales de las piezas de vía están en `datos/escenario/`, y una prueba comprueba que las medidas de la cuadrícula cuadran con ellas.

## Pruebas

Con el SDK de .NET 8 (en Ubuntu, `apt-get install dotnet-sdk-8.0`):

```bash
dotnet test logica/dotnet~/Trenes.Logica.Pruebas
```

Una de ellas es un jugador automático que cumple 3600 pedidos, en 200 partidas y de todos los niveles, la mitad en una playa con cargaderos. Uno de cada tres es de viajeros. Da entrada a los trenes, los aparta, cambia agujas, engancha, carga y suelta como el jugador, pero mueve la locomotora metro a metro, sin regulador ni freno; la conducción se prueba aparte. Sirve para comprobar que los pedidos tienen solución con las vías del principio. En los mapas con túneles forma 240 pedidos más, en 40 mapas con las líneas en esquinas distintas: espera a que lleguen los trenes y a que se vayan. Ahí une antes los túneles, como el jugador, y da por hecho el viaje de cada vagón a su zona y el de los coches al pueblo: esos viajes se prueban aparte. Otra construye y quita vías al azar con vagones encima, y comprueba que nada se mueve de su sitio. Y otra manda trenes al azar durante horas de juego, hasta cinco a la vez, y comprueba que ninguno se toca y que el que se para dice por qué. Lo mismo con recorridos que cargan y vacían sin parar. Y otra pone tres trenes a repetir viaje por vías que se cruzan, y comprueba que esperan y que ninguno se atasca. Otra hace lo mismo con los pedidos grandes: forma cada tren por partes, con dos locomotoras si hacen falta, en veinte mapas.

Unity no mira las carpetas acabadas en `~`, así que `dotnet~` no le estorba.

## Pendiente

- Los edificios que dan agua, arena y combustible a las locomotoras ocupan sitio, pero no hacen nada.
- Una unidad cuenta como un solo vehículo, y una rama que no se separa, como el Talgo Pendular, también (`Catalogo.Ramas`). No se pueden acoplar dos unidades.
- Los contenedores cuentan a tres cuartos de su masa máxima, y las densidades de `datos/mercancias.json` son aproximadas.
- El vapor corre y frena como las demás: sin agua ni carbón.
