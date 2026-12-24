# Escenario ferroviario

Todo lo que es ferroviario y no es un tren. Hecho desde cero con scripts de Blender, a escala real y en metros. Las reglas (ejes, alturas, cómo encajan las piezas, luces y texturas) están en el [contrato](../../docs/contrato_modelos.md#escenario).

| Grupo | Qué tiene |
|---|---|
| [`via/`](via/README.md) | Vías rectas y curvas, desvíos, travesías, toperas y paso a nivel |
| [`mercancias/`](mercancias/README.md) | Cargaderos para cada mercancía, muelles, grúas, báscula, calces y alumbrado |
| [`senales/`](senales/README.md) | Señales luminosas y de brazo, carteles y piquetes |
| [`catenaria/`](catenaria/README.md) | Postes, pórticos, soportes y cables |
| [`deposito/`](deposito/README.md) | Cochera, puente giratorio, surtidor, aguada, depósito de agua y carbonera |
| [`estacion/`](estacion/README.md) | Andenes, marquesinas, edificio de viajeros, enclavamiento, subestación, puentes y túneles |
| [`obras/`](obras/README.md) | Viaductos altos, gran arco de hierro, puente levadizo, túnel en la ladera, galería contra aludes, gran estación y estación de pueblo |
| [`industrias/`](industrias/README.md) | Mina, central, acería, cementera, refinería, fábricas, puerto… Un origen y un destino para cada mercancía |

## Carpetas comunes

| Carpeta | Para qué |
|---|---|
| `texturas/` | Las únicas texturas del escenario, compartidas por todos los modelos. Los `.glb` las enlazan: **no se pueden mover por separado** |
| `comun/` | Código que comparten los grupos |

| Archivo de `comun/` | Para qué |
|---|---|
| `hojas.py` | Pinta las texturas y dice dónde está cada tira |
| `kit.py` | Dibuja las mallas, monta los tres niveles, anima y exporta |
| `trazado.py` | Línea central de una vía: tramos rectos y curvos |
| `revisar.py` | Comprobaciones comunes de los `verificar.py` |
| `vista.py` | Coloca modelos ya exportados y los fotografía |
| `obra.py` | Naves, ventanas, tejados, celosías, escaleras y luces |
| `previa.py`, `tabla.py` | Vistas rápidas y tablas para los README |
| `caras.sh` | Busca caras del revés en muchos archivos a la vez |

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python`, `Pillow` y `shapely` (probado con Blender 5.3.1 en Linux):

```bash
cd modelos/escenario
python comun/hojas.py                     # texturas, solo si se cambian
cd via/fuente && python modelo.py         # todo el grupo, o solo unos: python modelo.py 'Desvio*'
python verificar.py                       # medidas, conexiones, gálibo y animaciones
../../comun/caras.sh ../*.glb             # caras del revés
python render.py
```

No se guardan archivos `.blend`: los scripts lo rehacen todo en menos de un minuto por grupo y así el repositorio crece menos.
