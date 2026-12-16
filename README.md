# Juego de gestión de tráfico ferroviario

Juego de gestión centrado solo en el ferrocarril, a medio camino entre Trainz y Cities: Skylines. Sobre ciudades reales se construyen vías, señales, estaciones y rutas para resolver sus problemas de tráfico, con:

- trenes reales reconocibles, sobre todo españoles y europeos;
- economía: compra o alquiler de locomotoras según su potencia, mantenimiento de trenes e infraestructura, e ingresos por viajeros y mercancías;
- mapas variados (nieve, montaña, desierto) con eventos climáticos que obligan a decidir.

Debe funcionar en **Windows** y en **macOS**, incluidos los Mac con Apple Silicon (M1 o posteriores).

## Tecnología

| Parte | Herramienta |
|---|---|
| Motor del juego | Godot 4 con GDScript (pendiente de crear) |
| Modelos 3D | Scripts de Python para Blender 4.2 LTS, exportados a `.glb` |

Cada modelo sale de un script, no de un trabajo manual. Así se puede mejorar y volver a generar sin tocar el código del juego, siempre que respete el [contrato de modelos](docs/contrato_modelos.md).

## Estructura

```
assets/trenes/<tren>/           modelo .glb, textura e imágenes de presentación
herramientas/blender/<tren>/    script que genera el modelo y su ficha de referencia
docs/                           documentación del proyecto
```

## Trenes

| Tren | Estado | Ficha |
|---|---|---|
| Renfe serie 252 (librea Renfe actual) | Modelo base v2 | [ficha](herramientas/blender/renfe_252/FICHA.md) |

## Regenerar un modelo

Con Blender 4.2 LTS instalado:

```bash
blender -b --python herramientas/blender/renfe_252/build_252.py -- salida all 64
```

Genera en `salida/` las imágenes de presentación, la textura de la librea y `renfe_252.glb`.
