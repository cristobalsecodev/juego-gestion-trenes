# Juego de gestión de trenes

Qué es el juego y cómo está organizado: [README.md](README.md). Reglas de los modelos 3D: [docs/contrato_modelos.md](docs/contrato_modelos.md). Cómo se juega: [docs/formar_trenes.md](docs/formar_trenes.md).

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
