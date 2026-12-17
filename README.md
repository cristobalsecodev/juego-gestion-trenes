# Juego de gestión de tráfico ferroviario

Juego de gestión centrado solo en el ferrocarril, a medio camino entre Trainz y Cities: Skylines. Sobre ciudades reales se construyen vías, señales, estaciones y rutas para resolver sus problemas de tráfico, con:

- trenes reales reconocibles, sobre todo españoles y europeos;
- economía: compra o alquiler de locomotoras según su potencia, mantenimiento de trenes e infraestructura, e ingresos por viajeros y mercancías;
- mapas variados (nieve, montaña, desierto) con eventos climáticos que obligan a decidir.

Debe funcionar en **Windows** y en **macOS**, incluidos los Mac con Apple Silicon (M1 o posteriores).

## Tecnología

| Parte | Herramienta |
|---|---|
| Motor del juego | Godot 4.8 con GDScript |
| Modelos 3D | Scripts de Python para Blender 4.2 LTS, exportados a `.glb` |

Cada modelo sale de un script, no de un trabajo manual. Así se puede mejorar y volver a generar sin tocar el código del juego, siempre que respete el [contrato de modelos](docs/contrato_modelos.md).

## Estructura

```
project.godot                   proyecto de Godot (ábrelo con Godot 4.8)
escenas/                        escenas del juego
scripts/simulacion/             física y reloj del juego: solo datos, sin gráficos
scripts/mundo/                  trazado de la vía y su dibujo, colocación de los trenes
scripts/camara/, interfaz/      cámara de juego y paneles
datos/locomotoras/              ficha técnica de cada locomotora (.json)
assets/trenes/<tren>/           modelo .glb y su textura
herramientas/blender/<tren>/    script que genera el modelo y su ficha de referencia
herramientas/referencias/       medir alzados en PDF y superponer el modelo a un plano
.claude/skills/planos-trenes/   cómo buscar planos y medidas de un tren antes de modelarlo
docs/                           documentación del proyecto
```

La **simulación** avanza a paso fijo (10 veces por segundo de juego) y no sabe nada de gráficos. Los **gráficos** solo leen su estado y lo suavizan entre pasos. Así el juego se comporta igual en cualquier ordenador y se puede acelerar el tiempo.

## Versión de prueba actual

Un circuito ovalado (dos rectas de 700 m y curvas de 350 m de radio) con una estación y catenaria. La Renfe 252 circula con física de tracción realista: el esfuerzo está limitado por la potencia, el esfuerzo de arranque y la **adherencia**. Con la vía nevada patina si se acelera de golpe.

| Tecla | Acción |
|---|---|
| ↑ / ↓ | Subir o bajar el regulador; con el regulador a cero, ↓ frena |
| Espacio | Freno de emergencia |
| N | Cambiar el estado de la vía: seca, mojada o nevada |
| 1 – 4 | Velocidad del tiempo ×1, ×2, ×4 y ×8 |
| P | Pausa |
| C | Seguir el tren con la cámara o soltarla |
| WASD, Q / E | Mover y girar la cámara |
| Botón derecho + ratón, rueda | Orbitar y acercar o alejar |

### Jugar sin instalar nada

Los ejecutables se generan en `builds/` (no se suben al repositorio):

- **Mac:** descomprime `GestionTrenes.zip`. La primera vez, haz clic derecho en «Gestión de Trenes» y elige **Abrir**. La app no está firmada por un desarrollador de Apple, así que macOS lo pregunta una vez.
- **Windows:** ejecuta `GestionTrenes.exe`. Si SmartScreen avisa, pulsa «Más información» y luego «Ejecutar de todas formas».

### Exportar de nuevo

Con Godot 4.8 y sus plantillas de exportación instaladas:

```bash
godot --headless --path . --export-release "macOS" builds/macos/GestionTrenes.zip
godot --headless --path . --export-release "Windows" builds/windows/GestionTrenes.exe
```

## Trenes

| Tren | Estado | Ficha |
|---|---|---|
| Renfe serie 252 (librea Renfe actual) | Modelo v6 de alto detalle (unos 200 000 triángulos), ajustado a los planos, con [GIF en marcha](assets/trenes/renfe_252/renders/renfe_252_movimiento.gif) | [ficha](herramientas/blender/renfe_252/FICHA.md) |

## Regenerar un modelo

Con Blender 4.2 LTS instalado:

```bash
blender -b --python herramientas/blender/renfe_252/build_252.py -- salida all 64
```

Genera en `salida/` las imágenes de presentación, la textura de la librea y `renfe_252.glb`.
