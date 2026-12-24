# Agua

Ríos, lagos, costa, obras de agua y barcos. Hecho desde cero con scripts de Blender, a escala real y en metros. Las reglas están en el [contrato](../../docs/contrato_modelos.md#agua).

## Escenas de muestra

Montadas con estos modelos y los que ya había. En la del río, los tramos están doblados como lo hará el juego.

![Río](renders/rio.jpg)

![Costa](renders/costa.jpg)

## Grupos

| Grupo | Qué tiene |
|---|---|
| [`rios/`](rios/README.md) | Río, rápidos, arroyo, canal, cascada, orilla y agua de lago |
| [`costa/`](costa/README.md) | Playa, dunas, acantilados, escollera, mar, rocas, faro y embarcadero |
| [`obras/`](obras/README.md) | Puente de piedra, puente de carretera, presa, azud, molino y esclusa |
| [`barcos/`](barcos/README.md) | Barca, lancha, velero, pesquero, gabarra, granelero, portacontenedores y transbordador |

Las texturas del agua (`Rio`, `Mar` y `Espuma`) están con los [suelos](../naturaleza/README.md#suelos). En `comun/` está el código compartido.

## Volver a generarlo

Con los mismos paquetes que el [escenario](../escenario/README.md#volver-a-generarlo):

```bash
cd modelos/agua/rios/fuente && python modelo.py && python verificar.py
cd ../../comun && ../../escenario/comun/caras.sh --suelo ../rios/*.glb
python muestrario.py rios && python paisaje.py rio && python tabla.py rios --pon
```

## Pendiente

- Un sombreador de agua en Unity: transparencia, reflejos y movimiento. Las piezas ya vienen separadas para eso.
