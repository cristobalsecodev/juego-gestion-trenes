# Personas y animales

Lo que da vida al mapa. Hecho desde cero con scripts de Blender, a escala real y en metros. Las reglas están en el [contrato](../../docs/contrato_modelos.md#personas-y-animales).

![Andén](renders/anden.jpg)

![Prado](renders/prado.jpg)

| Grupo | Qué tiene |
|---|---|
| [`personas/`](personas/README.md) | 34: viajeros, gente de 1900 a 1960, jefe de estación, maquinistas, revisora, obreros, agricultor y gente sentada |
| [`animales/`](animales/README.md) | Vacas, caballos, ovejas, cabras, cerdos, ciervos, perros, gato y pájaros |

`texturas/Vida_*` tiene telas, piel, pelo y pelajes casi blancos, que se tiñen con el color de vértice, y las caras. La pinta `comun/telas.py`.

## Volver a generarlo

Con los mismos paquetes que el [escenario](../escenario/README.md#volver-a-generarlo):

```bash
cd modelos/vida/personas/fuente && python modelo.py && python verificar.py
cd ../../comun && ../../escenario/comun/caras.sh --suelo ../personas/*.glb
python muestrario.py personas && python paisaje.py anden && python tabla.py personas --pon
```
