# Carros de combate

Cinco blindados del Ejército español para los trenes militares: tres de la época de la [plataforma MM1](../../vagones/renfe_mm1/README.md) y dos actuales, que van en la [PMM](../../vagones/renfe_pmm/README.md). Están hechos con scripts de Blender, a escala real y en metros.

![Los tres antiguos en sus MM1, detrás de una 269](renders/tren_militar.jpg)

![Dos Leopardos y un Pizarro en sus PMM, detrás de una Euro 4000](renders/tren_militar_actual.jpg)

| | |
|---|---|
| ![AMX-30E](renders/amx_30e.jpg) | ![M-47](renders/m_47.jpg) |
| ![M-41](renders/m_41.jpg) | ![M-47 cargado](renders/m_47_en_mm1.jpg) |
| ![Leopardo 2E](renders/leopard_2e.jpg) | ![Pizarro](renders/pizarro.jpg) |

Más vistas en [`renders/`](renders).

- **AMX-30E:** carro medio francés montado en España desde 1974: 180 al principio y 100 más después.
- **M-47 Patton:** el carro norteamericano para el que se pensó la MM1.
- **M-41:** carro ligero norteamericano, unos 180 en España, retirados en 1991.
- **Leopardo 2E:** el carro actual del Ejército. Va con la torre vuelta hacia atrás y las aletas delanteras levantadas, como en las fotos de los trenes reales.
- **Pizarro Fase II:** vehículo de combate de infantería, con cañón de 30 mm y losas de blindaje añadido.

## Archivos

Cada carro tiene sus tres niveles: `<Carro>_LOD0.glb`, `_LOD1.glb` y `_LOD2.glb`.

| Carro | LOD0 | LOD1 | LOD2 | Largo × ancho × alto | Masa | Vagón |
|---|---|---|---|---|---|---|
| `AMX_30E` | 24 352 | 8 492 | 1 896 | 9,37 × 3,10 × 2,84 m | 34 t | MM1 |
| `M_47` | 24 332 | 8 654 | 2 190 | 8,48 × 3,51 × 3,00 m | 46,2 t | MM1 |
| `M_41` | 20 540 | 7 232 | 1 818 | 8,21 × 3,21 × 2,78 m | 23,5 t | MM1 |
| `Leopard_2E` | 22 852 | 7 644 | 2 160 | 9,91 × 3,75 × 3,00 m | 63 t | PMM |
| `Pizarro` | 21 600 | 7 526 | 1 846 | 7,12 × 3,28 × 2,78 m | 30,8 t | PMM |

Los números de cada nivel son triángulos y el largo cuenta el cañón tal como viaja. Todos comparten el mismo dibujo de texturas, de 2048 px en LOD0. `fuente/Carros_combate.blend` los trae todos.

## Piezas y colocación

Siguen el apartado «Cargas sueltas» del [contrato de modelos](../../../docs/contrato_modelos.md): `Vehiculo` y `Calzos`. El cañón mira al extremo 1 del vagón, salvo el del Leopardo, que mira al 2.

- **Va uno por vagón**, colgado de `Carga` sin moverlo. El origen está en el centro del casco, no del largo total, y así el peso queda centrado y el cañón vuela por delante sin salirse del piso.
- **El M-47 es más ancho que el vagón:** sobresale unos 15 cm por cada lado, de los que unos 9 son de cadena.
- **El Leopardo sobresale unos 40 cm por cada lado de la PMM**: en la realidad es un transporte excepcional. El cañón pasa por encima del testero sin llegar a los topes.
- **La torre y las cadenas no se mueven**, porque están pensados para viajar cargados.

Con cualquiera de ellos, su vagón respeta el tope de triángulos. En la MM1 es por poco: con el AMX-30E suma 69 940 de 70 000 en LOD0. En la PMM sobra sitio: 61 732 con el Leopardo.

El Leopardo **no puede ir en la MM1**, porque pesa 3 t más de lo que admite. El Pizarro sí cabría en ella: por peso, por tamaño y por triángulos (67 188 en LOD0).

## Medidas

- **AMX-30E:** dimensiones, masa y tren de rodaje de la [ficha del Ejército](https://ejercito.defensa.gob.es/unidades/Madrid/rac61/Enlaces/CARRO_DE_COMBATE_AMX-30_E.pdf). La ficha da 9,50 m con el cañón hacia delante; el modelo mide 13 cm menos.
- **M-47:** [ficha del Ejército](https://ejercito.defensa.gob.es/unidades/Madrid/rac61/Enlaces/CARRO_DE_COMBATE_M-47_PATTON.pdf) y [AFV Database](https://afvdatabase.com/usa/m47patton.html).
- **M-41:** [ficha del Ejército](https://ejercito.defensa.gob.es/unidades/Madrid/rac61/Enlaces/M-41.pdf) para la masa y el número de carros; las dimensiones generales, de una tabla comparativa.
- **Leopardo 2E:** masa del [convenio de Defensa con Renfe](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2022-16316). Formas medidas en un [plano sin cotas](https://www.the-blueprints.com/blueprints/tanks/tanks-k-l/33572/view/leopard_2e/) y en las [fotos del tren](https://www.defensa.com/galeria/imagenes-despliegue-tren-leopard-brigada-extremadura-xi). Con el cañón delante mide 10,97 m.
- **Pizarro:** plano acotado reproducido en un [trabajo de la Universidad de Zaragoza](https://zaguan.unizar.es/record/155377/files/TAZ-TFG-2023-042.pdf) (p. 21) y [fotos](https://www.armyrecognition.com/military-products/army/infantry-fighting-vehicles/tracked-vehicles/pizarro-espagne-fr). El convenio con Renfe da 24 t; aquí se usan las 30,8 t en orden de marcha.
- **Formas del casco y la torre de los otros tres:** medidas en planos sin cotas ([AMX-30](https://the-blueprints.com/blueprints/tanks/tanks-a/38952/view/amx-30), [M-47](https://getoutlines.com/blueprints/18237/m47-patton-blueprints), [M-41](https://getoutlines.com/blueprints/18236/m41-walker-bulldog-blueprints)) y ajustadas con fotos de carros conservados. Solo se enlazan; no se incluye ninguna imagen.
- **Uso en la MM1:** según el hilo de [ForoTrenes](https://www.forotrenes.com/foro/viewtopic.php?t=2147&p=851318) sobre estos vagones.

Los números de torre y las matrículas son inventados.

## Volver a generarlos

Con los mismos paquetes que la MM1:

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py AMX_30E M_47:atras M_41:arriba   # sueltos
python render.py vagon@M_47 vagon_lado@Leopard_2E  # cada uno sobre su vagón
python render.py tren tren_actual                  # los dos trenes
```

Todo sale en `fuente/salida/`.

## Pendiente

- El M-47 y el M-41 van sin la ametralladora del techo, como si se hubiera desmontado para el viaje. Es una suposición.
- El Leopardo lleva una funda en el periscopio del jefe y cintas en la boca del cañón, como en las fotos; el Pizarro va sin nada tapado.
- La cubierta del motor, los bajos y la suspensión están simplificados.
- Van calzados, pero sin cadenas de amarre.
- No se han probado en Unity.
