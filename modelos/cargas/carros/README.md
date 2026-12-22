# Carros de combate

Tres carros del Ejército español de la época de la [plataforma MM1](../../vagones/renfe_mm1/README.md), para cargarlos en ella. Están hechos con scripts de Blender, a escala real y en metros.

![Los tres en sus MM1, detrás de una 269](renders/tren_militar.jpg)

| | |
|---|---|
| ![AMX-30E](renders/amx_30e.jpg) | ![M-47](renders/m_47.jpg) |
| ![M-41](renders/m_41.jpg) | ![M-47 cargado](renders/m_47_en_mm1.jpg) |

Más vistas en [`renders/`](renders).

- **AMX-30E:** carro medio francés montado en España desde 1974: 180 al principio y 100 más después.
- **M-47 Patton:** el carro norteamericano para el que se pensó la MM1.
- **M-41:** carro ligero norteamericano, unos 180 en España, retirados en 1991.

## Archivos

Cada carro tiene sus tres niveles: `<Carro>_LOD0.glb`, `_LOD1.glb` y `_LOD2.glb`.

| Carro | LOD0 | LOD1 | LOD2 | Largo × ancho × alto | Masa |
|---|---|---|---|---|---|
| `AMX_30E` | 24 352 | 8 492 | 1 896 | 9,37 × 3,10 × 2,84 m | 34 t |
| `M_47` | 24 332 | 8 654 | 2 190 | 8,48 × 3,51 × 3,00 m | 46,2 t |
| `M_41` | 20 540 | 7 232 | 1 818 | 8,21 × 3,21 × 2,78 m | 23,5 t |

Los números de cada nivel son triángulos y el largo cuenta el cañón. Los tres comparten el mismo dibujo de texturas, de 2048 px en LOD0. `fuente/Carros_combate.blend` los trae todos.

## Piezas y colocación

Siguen el apartado «Cargas sueltas» del [contrato de modelos](../../../docs/contrato_modelos.md): `Vehiculo` y `Calzos`. El cañón mira al extremo 1 del vagón.

- **Va uno por vagón**, colgado de `Carga` sin moverlo. El origen está en el centro del casco, no del largo total, y así el peso queda centrado y el cañón vuela por delante sin salirse del piso.
- **El M-47 es más ancho que el vagón:** sobresale unos 15 cm por cada lado, de los que unos 9 son de cadena.
- **La torre y las cadenas no se mueven**, porque están pensados para viajar cargados.

Con cualquiera de ellos, la MM1 respeta el tope de triángulos de un vagón, por poco: con el AMX-30E suma 69 940 de 70 000 en LOD0.

## Medidas

- **AMX-30E:** dimensiones, masa y tren de rodaje de la [ficha del Ejército](https://ejercito.defensa.gob.es/unidades/Madrid/rac61/Enlaces/CARRO_DE_COMBATE_AMX-30_E.pdf). La ficha da 9,50 m con el cañón hacia delante; el modelo mide 13 cm menos.
- **M-47:** [ficha del Ejército](https://ejercito.defensa.gob.es/unidades/Madrid/rac61/Enlaces/CARRO_DE_COMBATE_M-47_PATTON.pdf) y [AFV Database](https://afvdatabase.com/usa/m47patton.html).
- **M-41:** [ficha del Ejército](https://ejercito.defensa.gob.es/unidades/Madrid/rac61/Enlaces/M-41.pdf) para la masa y el número de carros; las dimensiones generales, de una tabla comparativa.
- **Formas del casco y la torre:** medidas en planos sin cotas ([AMX-30](https://the-blueprints.com/blueprints/tanks/tanks-a/38952/view/amx-30), [M-47](https://getoutlines.com/blueprints/18237/m47-patton-blueprints), [M-41](https://getoutlines.com/blueprints/18236/m41-walker-bulldog-blueprints)) y ajustadas con fotos de carros conservados. Solo se enlazan; no se incluye ninguna imagen.
- **Uso en la MM1:** según el hilo de [ForoTrenes](https://www.forotrenes.com/foro/viewtopic.php?t=2147&p=851318) sobre estos vagones.

Los números de torre y las matrículas son inventados.

## Volver a generarlos

Con los mismos paquetes que la MM1:

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py AMX_30E M_47:atras M_41:arriba   # sueltos
python render.py vagon@M_47 vagon_lado@M_47 tren  # sobre la MM1
```

Todo sale en `fuente/salida/`.

## Pendiente

- El M-47 y el M-41 van sin la ametralladora del techo, como si se hubiera desmontado para el viaje. Es una suposición.
- La cubierta del motor, los bajos y la suspensión están simplificados.
- Van calzados, pero sin cadenas de amarre.
- No se han probado en Unity.
