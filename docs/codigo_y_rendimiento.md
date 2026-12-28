# Código y rendimiento

Normas para quien escriba código en este proyecto, sea una persona o un agente. Valen para lo que ya hay (`logica/` y `prototipo/`) y para el proyecto de Unity cuando exista. Los topes de los modelos 3D están en su [contrato](contrato_modelos.md).

## Lo que no se negocia

1. **Nada se queda ocupando memoria.** Quien crea algo que hay que soltar es quien lo suelta, y se escribe a la vez.
2. **Cada cosa en su sitio.** Las reglas del juego, en `logica/`; dibujar, sonar y leer mandos, fuera de ella.
3. **Nada de código espagueti.** Si para añadir algo hay que tocar cinco sitios o meter otro caso especial, primero se ordena y luego se añade.
4. **El rendimiento se mide.** No se optimiza por intuición, ni se deja pasar un problema medido.

## El presupuesto

El equipo más modesto en el que tiene que ir bien es un Mac mini M1 con 16 GB. A 60 imágenes por segundo, cada una tiene **16,7 ms** para todo.

| Qué | Tope |
|---|---|
| Reglas del juego, por imagen | 2 ms de media en Unity |
| Cualquier trabajo suelto que el jugador note, por imagen | 8 ms. Si dura más, se reparte entre varias imágenes o va en otro hilo |
| Memoria nueva por imagen con la partida en marcha, en Unity | 0 en lo que se escriba nuevo, y ninguna subida al repetir la misma acción |
| Trabajo al construir, abrir o cargar | Se puede notar, pero no pasar de medio segundo sin enseñar que se está trabajando |

La partida de referencia es la peor razonable: **mapa grande, unos 100 vehículos y una docena de trenes moviéndose solos.** Medir en una playa vacía no sirve.

## Cuándo optimizar

1. **Medir** con la partida de referencia. Se apunta la media y el peor caso: un tirón de 100 ms cada segundo no sale en la media.
2. **¿Se sale del presupuesto, o se saldrá con algo que ya está previsto?** Si no, se deja el código sencillo y no se toca.
3. Si se sale y el arreglo es **pequeño y no cambia cómo se juega**, se hace y se vuelve a medir.
4. Si se sale y el arreglo es **grande, o cambia algo del juego**, se propone antes de hacerlo: qué se ha medido, por qué pasa, una o dos soluciones, qué cuesta cada una y cuál se recomienda.

Lo mismo antes de empezar una función que vaya a pedir mucho, como miles de personas, agua que se mueve o un mapa mucho mayor: se calcula o se prueba en pequeño, y se propone solución solo si va a dar un problema de verdad. «Podría ir lento» no es un problema; «con 100 vehículos tarda 40 ms» sí.

En el PR van las cifras de antes y de después, y con qué partida.

## Fugas de memoria

Una fuga es lo que crece al repetir. La prueba es siempre la misma: hacer algo, deshacerlo, repetirlo varias veces y mirar que la memoria vuelve a donde estaba.

**En C# y Unity**

- Cada `+=` a un evento tiene su `-=`: en `OnEnable` y `OnDisable`, por parejas. Sobre todo si el evento es de algo que vive más, o es estático.
- Lo que se crea por código (`new Mesh`, `new Material`, `new Texture2D`, `RenderTexture`) **no lo recoge el recolector de basura**: hay que hacerle `Destroy` o `Release`. Leer `renderer.material` ya crea una copia; se usa `sharedMaterial`, o `MaterialPropertyBlock` si solo cambia un color.
- Lo que se carga con Addressables o glTFast se suelta cuando ya no lo usa nadie. `NativeArray`, ficheros y todo lo que sea `IDisposable`, con `using` o en `OnDestroy`.
- Las corrutinas y las tareas se paran con el objeto que las lanzó (`CancellationToken`).
- Nada estático que acumule. Una caché tiene un tope o un momento claro en el que se vacía, y se escribe cuál es.

**En el prototipo (JavaScript y three.js)**

- Quitar algo de la escena no libera la tarjeta gráfica: hace falta `dispose()` de su geometría, de su material, de sus texturas y del propio `InstancedMesh`.
- Lo que no cambia de un mundo a otro se crea **una vez**, fuera de la función que se repite. Lo compartido no se libera al quitar uno de los que lo usan.
- Un material con otro color se pide a `tenido()`, que lo comparte. No se clona uno por vehículo.
- Los temporizadores y lo que escucha a la página o a la ventana se quitan al cerrar lo que los puso.

## Código limpio

- **Una clase, una responsabilidad; una función, una cosa.** Si para explicar qué hace hace falta una «y», probablemente son dos.
- **Las dependencias van en un solo sentido:** la interfaz y el dibujo conocen las reglas; las reglas no conocen a nadie. `logica/` no usa Unity.
- **Los datos, en `datos/`,** y las cifras con nombre. Un vagón nuevo no debería pedir código nuevo.
- **No se repite.** Antes de escribir algo se busca si ya existe; los índices están en [`logica/`](../logica/README.md) y [`prototipo/`](../prototipo/README.md).
- **Pocos niveles.** Se sale pronto de la función cuando algo no vale, en vez de meter un `if` dentro de otro.
- **Una instrucción por línea y líneas que se lean sin desplazarse,** unos 140 caracteres. Parte del código actual no lo cumple: lo nuevo sí, y lo viejo se ordena al tocarlo, solo en la parte que se toca y sin mezclarlo con un cambio de comportamiento.
- **Un fichero que pasa de unas 500 líneas** se mira para partirlo antes de seguir añadiéndole.
- **Los comentarios dicen por qué,** no qué. No se deja código muerto ni comentado.
- **Los errores no se tragan.** Un `catch` vacío esconde el fallo a quien venga después.
- Lo que cambia las reglas lleva su prueba en `logica/Tests`. Lo que arregla un fallo, una prueba que fallaba antes.

## Rendimiento

**Reglas (C#)**

- Lo que se hace en cada paso no recorre el mapa ni todas las vías. Si depende solo de las vías, se guarda y se recalcula al construir: `Trazado` nunca se modifica, se cambia por otro, así que basta comparar si es el mismo. Ejemplos: `Partida.Senales` y `Partida.Cargaderos`.
- Buscar camino es lo más caro que hay. Se hace al salir o cuando algo cambia, nunca en cada paso, y si lo piden varios trenes se reparten (`Conductor`).
- En lo que se ejecuta en cada imagen no se usa LINQ, ni se juntan textos, ni se crean listas: se reutilizan. En Unity esa basura acaba en tirones. En lo que pasa una vez, como construir o generar un pedido, LINQ está bien.
- La simulación va a pasos fijos y separada del dibujo.

**Unity**

- Nada de `Find`, `GetComponent` ni `Camera.main` dentro de `Update`: se buscan una vez. Y mejor un solo `Update` que recorra los trenes que uno por vagón.
- Lo que aparece y desaparece mucho, como humo, personas o avisos, sale de una reserva de objetos (`ObjectPool`).
- Vías, árboles y edificios repetidos se dibujan de una vez (GPU instancing o SRP Batcher), con los tres niveles de detalle de cada modelo.
- Los modelos se cargan en segundo plano y solo los que hacen falta. Lo pesado que no toque objetos de Unity va en Jobs con Burst o en otro hilo.
- Se mide en una compilación, con el Profiler y el Memory Profiler. El editor engaña.

**Prototipo**

- El C# va interpretado, entre 10 y 30 veces más lento que en Unity: cada llamada a `J.` cuenta, y `Estado()` es la más cara. Se pide dos veces por segundo, no en cada imagen.
- No se dibuja si nada se ha movido (`sucio`).

## Cómo medir

- **Reglas:** un proyecto de consola aparte, en `Release`, que cargue una partida guardada y repita la llamada, con `Stopwatch` y `GC.GetAllocatedBytesForCurrentThread()`. Para saber dónde se va el tiempo, `dotnet-trace`.
- **Prototipo:** `performance.now()` alrededor de la llamada, o la pestaña *Performance* del navegador. Para fugas, `renderer.info.memory` tras crear varios mundos seguidos: geometrías y texturas tienen que estabilizarse.
- **Unity:** Profiler, Memory Profiler y Frame Debugger.

## Cómo está ahora

Medido en diciembre de 2026 con la partida de referencia (98 vehículos, 11 trenes en marcha), en un servidor sin tarjeta gráfica. Sirve para comparar un antes con un después, no como cifra del M1.

| Qué | Antes | Después |
|---|---|---|
| Prototipo, `Estado()` en el plano y en 3D | 27 y 37 ms | 21 y 20 ms |
| Prototipo, avanzar una imagen a velocidad ×4, el 5 % peor, en el plano y en 3D | 50 y 61 ms | 16 y 13 ms |
| Texturas vivas tras crear 6 mundos seguidos | De 24 a 53, y subiendo | Entre 35 y 43, estables |

**Lo que se sabe y no se ha tocado**

| Qué | Cuánto | Cuándo importa y qué se propone |
|---|---|---|
| Avanzar las reglas crea listas nuevas en cada paso (`Patio.Avanzar`, `CorteDe`, `Ocupacion`) y `Posturas` rehace la línea de cada tren | Unos 135 KB por paso de 0,05 s, y otros 165 KB por imagen | En el navegador no se nota. **En Unity sí dará tirones.** Al crear el proyecto: guardar el eje de cada tren mientras no se mueva y reutilizar las listas. Es lo primero que hay que medir allí |
| Una sola búsqueda de camino en un mapa grande | Hasta unos 120 ms en el navegador, de vez en cuando | En Unity será mucho menos. Si allí pasa de 8 ms, se hace en otro hilo sobre una copia |
| `Estado()` devuelve la partida entera | Unos 20 ms, dos veces por segundo, solo en el prototipo | El prototipo es para tirar. Unity leerá los objetos directamente, sin pasar por texto |
| Los modelos cargados no se sueltan en el prototipo | Tope: los 372 que hay | No crece sin límite. En la ciudad, con muchos más modelos, habrá que soltar los que no se vean |
| `escena.js` y `juego.js` lo hacen casi todo, con líneas larguísimas | 550 y 1100 líneas | No se reescriben, porque el prototipo se tira. En Unity se parte desde el principio: vías, trenes, edificios, terreno y cámara, cada uno en lo suyo |

## Antes de entregar

- [ ] Lo que se crea se suelta, y se ha probado a repetirlo.
- [ ] Nada de lo que se ejecuta en cada imagen recorre todo ni crea memoria sin necesidad.
- [ ] Si la función pide mucho, está medida con la partida de referencia y las cifras van en el PR.
- [ ] Cada cosa está en su sitio y no hay nada repetido ni muerto.
- [ ] Las pruebas pasan, y hay una nueva si han cambiado las reglas.
