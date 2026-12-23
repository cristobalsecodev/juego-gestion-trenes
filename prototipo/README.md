# Prototipo de «Formar trenes»

El primer modo de juego, en el navegador y visto desde arriba, con formas sencillas. Sirve para comprobar si maniobrar es divertido antes de montar nada en Unity. **Es para tirar:** lo que queda es lo que se aprenda y las reglas.

No copia las reglas: ejecuta el mismo C# de [`logica/`](../logica/README.md) dentro del navegador, con las fichas de `datos/`.

| Fichero | Qué hace |
|---|---|
| `Puente.cs` | Lo que la página puede pedirle al juego |
| `Conductor.cs` | Maneja regulador y freno para ir a la velocidad pedida, y frena solo al acercarse a algo |
| `wwwroot/juego.js` | Mandos, cámara, avisos, obras y dibujo de la playa |
| `wwwroot/dibujo.js` | Cada vehículo, visto desde arriba |
| `wwwroot/sonido.js` | Sonidos hechos por el navegador, sin grabaciones |

La forma de las vías sale de la cuadrícula de las reglas, que empieza en `datos/patios/patio_1.json` y el jugador cambia. Las vías se dibujan más separadas de lo real (18 m y no 4,50) para que se vean bien.

## Probarlo

Con el SDK de .NET 8. Hace falta un servidor web, porque no funciona abriendo el fichero:

```bash
dotnet publish prototipo -c Release -o /tmp/prototipo
```

```bash
python3 -m http.server 8000 --directory /tmp/prototipo/wwwroot
```

Y se abre `http://localhost:8000`. La partida se guarda en el navegador.
