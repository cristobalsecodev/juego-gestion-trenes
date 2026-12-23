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
| `Runtime/Red.cs` | Tramos de vía, desvíos, toperas y salidas |
| `Runtime/Corte.cs` | Vehículos enganchados y el trozo de vía que ocupan |
| `Runtime/Patio.cs` | Conducir, cambiar agujas, enganchar, desenganchar y chocar |
| `Runtime/Pedido.cs` | Los pedidos: inventarlos y revisar si el tren está bien |
| `Runtime/Partida.cs` | La partida entera, las estrellas, y guardar y cargar |
| `Runtime/Fisica.cs` | Fuerza y peso, y el azar repetible |

## Cómo se usa

```csharp
var catalogo = Catalogo.DesdeCarpeta("datos");
var red = Red.DesdeJson(File.ReadAllText("datos/patios/patio_1.json"));
var partida = Partida.Nueva(catalogo, red, semilla: 1);

partida.Patio.PonerAguja("d1", true);
partida.Patio.Regulador = 0.5;
var eventos = partida.Avanzar(Time.deltaTime);   // enganches, golpes, paradas
var faltas = partida.DarSalida();                // vacía si el tren está bien
```

Para dibujar, `Corte.Punto(metros)` dice en qué tramo cae cada punto de un tren. La forma de los tramos en el terreno la ponen las piezas de vía: sus líneas centrales están en `datos/escenario/`. Una prueba comprueba que las medidas de la playa 1 cuadran con ellas.

## Pruebas

Con el SDK de .NET 8 (en Ubuntu, `apt-get install dotnet-sdk-8.0`):

```bash
dotnet test logica/dotnet~/Trenes.Logica.Pruebas
```

Una de ellas es un jugador automático que cumple 1800 pedidos, en 100 partidas y de todos los niveles. Cambia agujas, engancha y suelta como el jugador, pero mueve la locomotora metro a metro, sin regulador ni freno; la conducción se prueba aparte. Sirve para comprobar que los pedidos tienen solución.

Unity no mira las carpetas acabadas en `~`, así que `dotnet~` no le estorba.

## Pendiente

- No coloca las cargas sobre el vagón: dice cuáles lleva, no en qué punto va cada una.
- Solo locomotoras y vagones. Faltan las unidades y los coches de viajeros.
- Los contenedores cuentan a tres cuartos de su masa máxima, y las densidades de `datos/mercancias.json` son aproximadas.
- El vapor corre y frena como las demás: sin agua ni carbón.
