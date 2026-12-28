# Juego de gestión de trenes

Qué es el juego y cómo está organizado: [README.md](README.md). Reglas de los modelos 3D: [docs/contrato_modelos.md](docs/contrato_modelos.md). Cómo se juega: [docs/formar_trenes.md](docs/formar_trenes.md).

## Código y rendimiento

Obligatorio en cualquier tarea que toque código. El detalle, el presupuesto y cómo medir: [docs/codigo_y_rendimiento.md](docs/codigo_y_rendimiento.md), que se lee **antes de escribir código**.

- **Sin fugas de memoria.** Lo que se crea se suelta, y quien lo crea es quien lo suelta: eventos, mallas, materiales, texturas, temporizadores. Las cachés tienen tope o un momento en el que se vacían.
- **Código limpio y bien estructurado, nunca espagueti.** Una responsabilidad por clase y por función, sin repetir, y con las reglas del juego en `logica/`, sin saber nada de quien las dibuja. Si algo no encaja, primero se ordena y luego se añade.
- **Pensar en el rendimiento.** Lo que se ejecuta en cada imagen no recorre todo el mapa ni crea memoria. Se mide con una partida grande, no se supone.
- **Lo que pida mucha carga se analiza antes.** Si las medidas dicen que va a ser un problema real, se propone una solución con sus cifras. Si no, se deja el código sencillo: no se optimiza por si acaso.

## Entrega

Cualquier cambio que se termine acaba en un PR hacia `main`, sin que haga falta pedirlo. Si está disponible, se usa la skill `entrega-pr`. Lo propio de este proyecto:

| Dato | Aquí |
|---|---|
| Rama base | `main` |
| Nombre de la rama | `cambio/<descripción-corta>`, salvo que la sesión ya traiga una rama asignada |
| Verificación | Si se toca un modelo que tenga `verificar.py` en su carpeta `fuente/`, ejecutarlo tras regenerarlo. Si se toca `logica/` o `datos/`, `dotnet test logica/dotnet~/Trenes.Logica.Pruebas` |
| Título | Descripción corta en español |
| Cuerpo del PR | Resumen, Verificación y Notas |
| No se entrega | Preguntas y consultas que no cambian ficheros |

- Nunca se hace commit ni push directo a `main`.
- El PR no se fusiona desde la sesión: lo revisa y lo fusiona el responsable del proyecto.
- Si la rama ya tiene un PR abierto, se sube a ese en lugar de abrir otro.
