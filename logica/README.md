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
| `Runtime/Vehiculo.cs` | Un vagón o una locomotora de la partida, y qué cabe en cada vagón |
| `Runtime/Trazado.cs` | La forma de las vías en una cuadrícula y los edificios, y cómo cambiarlos: tender, quitar, electrificar, poner |
| `Runtime/Red.cs` | Tramos de vía, desvíos, toperas y salidas |
| `Runtime/Corte.cs` | Vehículos enganchados y el trozo de vía que ocupan |
| `Runtime/Patio.cs` | Conducir, cambiar agujas, enganchar, desenganchar y chocar |
| `Runtime/Rutas.cs` | Qué agujas llevan a una vía, y si hay que ir y volver |
| `Runtime/Pedido.cs` | Los pedidos: inventarlos y revisar si el tren está bien |
| `Runtime/Partida.cs` | La partida entera: trenes que llegan, obras, estrellas, y guardar y cargar |
| `Runtime/Fisica.cs` | Fuerza y peso, y el azar repetible |
| `Runtime/Eje.cs` | La línea central de la vía, en metros y con sus curvas |
| `Runtime/Colocacion.cs` | Dónde va cada vehículo, cada bogie y cada carga, para dibujarlos |
| `Runtime/Montaje.cs` | Qué piezas de vía, de catenaria y qué edificios hay que poner, y dónde |

## Cómo se usa

```csharp
var catalogo = Catalogo.DesdeCarpeta("datos");
var trazado = Trazado.DesdeJson(File.ReadAllText("datos/patios/patio_1.json"), catalogo.Construcciones);
var partida = Partida.Nueva(catalogo, trazado, semilla: 1);

partida.DarEntrada(partida.Esperan[0].Numero);   // devuelve por qué no puede, o null

partida.Patio.PonerAguja("d1", true);
partida.Patio.Regulador = 0.5;
var eventos = partida.Avanzar(Time.deltaTime);   // enganches, golpes, paradas
var faltas = partida.DarSalida();                // vacía si el tren está bien

var obra = partida.Trazado.Tender(12, 4, 27, 5, electrificada: false);   // puntos de la cuadrícula
if (obra.Error == null) partida.Construir(obra.Resultado);               // cambia partida.Patio por otro
```

Para dibujar:

```csharp
foreach (var pieza in Montaje.Todo(partida.Trazado)) { }              // modelo, sitio, giro y cuánto se estira
foreach (var corte in partida.Patio.Cortes)
    foreach (var (vehiculo, cuerpos) in Colocacion.De(partida.Patio.Red, corte)) { }   // cada modelo y sus bogies
var cargas = Colocacion.Cargas(vagon, catalogo);                      // respecto al nodo Carga del vagón
```

Todo sale en metros y con los ejes de Unity: X a la derecha del plano, Z hacia arriba, y el rumbo en grados, como el giro en Y. No se ha comprobado aún en Unity, pero sí con los modelos en el [prototipo](../prototipo/README.md). Las líneas centrales de las piezas de vía están en `datos/escenario/`, y una prueba comprueba que las medidas de la cuadrícula cuadran con ellas.

## Pruebas

Con el SDK de .NET 8 (en Ubuntu, `apt-get install dotnet-sdk-8.0`):

```bash
dotnet test logica/dotnet~/Trenes.Logica.Pruebas
```

Una de ellas es un jugador automático que cumple 1800 pedidos, en 100 partidas y de todos los niveles. Da entrada a los trenes, los aparta, cambia agujas, engancha y suelta como el jugador, pero mueve la locomotora metro a metro, sin regulador ni freno; la conducción se prueba aparte. Sirve para comprobar que los pedidos tienen solución con las vías del principio. Otra construye y quita vías al azar con vagones encima, y comprueba que nada se mueve de su sitio.

Unity no mira las carpetas acabadas en `~`, así que `dotnet~` no le estorba.

## Pendiente

- Los edificios ocupan sitio, pero no hacen nada: ni cargan vagones, ni giran ni guardan locomotoras.
- Solo locomotoras y vagones. Faltan las unidades y los coches de viajeros.
- Los contenedores cuentan a tres cuartos de su masa máxima, y las densidades de `datos/mercancias.json` son aproximadas.
- El vapor corre y frena como las demás: sin agua ni carbón.
