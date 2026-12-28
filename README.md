# Juego de gestión de trenes

Juego de gestión de mercancías y viajeros, con una vista parecida a la de Cities: Skylines y mucho zoom para ver los trenes de cerca mientras trabajan.

## Modos de juego

1. **Formar trenes.** El juego de maniobras. Se juega en un mapa inventado con las zonas que elija el jugador, como una mina, un puerto o un pueblo, alrededor de su playa de vías. El juego pide una composición, por ejemplo 3 vagones de carbón, 2 de grano, 5 de madera y 2 militares con tanques, o un tren de coches de viajeros: se monta en la zona de maniobras, el tren sale del mapa y llega el siguiente pedido. Además, cada zona da lo suyo y pide lo que dan las demás. Es el primero que se va a hacer: [cómo se juega](docs/formar_trenes.md).
2. **Ciudad.** Una ciudad que crece y tiene necesidades ferroviarias, que se cubren construyendo infraestructura y líneas. Es para más adelante: de momento solo hay una [propuesta](docs/ciudad.md).

## Tecnología

| Parte | Herramienta |
|---|---|
| Motor del juego | Unity, con C# |
| Reglas del juego | C# sin Unity, en [`logica/`](logica/README.md) |
| Prototipo para probar el juego | Navegador, en 3D y con esas mismas reglas, en [`prototipo/`](prototipo/README.md) |
| Modelos 3D | Scripts de Python para Blender, exportados a `.glb` |

El proyecto de Unity **todavía no está creado**: hace falta un ordenador con el editor. Mientras tanto se avanza con los modelos y con las reglas del juego, que ya se pueden jugar en 3D en el prototipo.

Cuando se cree, hay que añadirle el paquete `com.unity.cloud.gltfast` (glTFast) para que Unity pueda leer los `.glb`.

Cómo se escribe el código, para que no pierda memoria ni vaya lento: [código y rendimiento](docs/codigo_y_rendimiento.md).

## Estructura

```
modelos/locomotoras/<tren>/   modelo .glb en tres niveles de detalle, renders y scripts
modelos/vagones/<vagon>/      lo mismo, para vagones
modelos/coches/<coche>/       lo mismo, para coches de viajeros que lleva una locomotora
modelos/coches/comun/         molde de los coches de viajeros europeos y del coche camas: caja, puertas, interiores y comprobación
modelos/unidades/<unidad>/    lo mismo, para trenes autopropulsados de viajeros: un modelo por coche
modelos/cabinas/              scripts de los puestos de conducción por dentro; cada cabina está junto a su tren
modelos/cargas/<grupo>/       lo mismo, para lo que se pone encima de una plataforma
modelos/escenario/<grupo>/    vías, señales, cargaderos, estaciones: lo ferroviario que no es un tren
modelos/naturaleza/<grupo>/   árboles, plantas, rocas, montañas y casas de campo, por climas
modelos/ciudad/<grupo>/       edificios, calles, mobiliario y vehículos
modelos/agua/<grupo>/         ríos, lagos, costa, presa, puentes y barcos
modelos/vida/<grupo>/         personas y animales, con sus animaciones
datos/                        ficha técnica de cada vehículo, carga y objeto del escenario, de la naturaleza, de la ciudad, del agua, personas y animales, mercancías y playas de vías (.json)
logica/                       reglas del juego en C#, con sus pruebas
prototipo/                    «Formar trenes» jugable en el navegador, para probar ideas
docs/                         contrato que cumplen todos los modelos, normas de código y diseño de los modos de juego
assets/, herramientas/        primera versión de la 252, sustituida por la de modelos/
```

## Trenes

| Vehículo | Estado |
|---|---|
| [Renfe serie 252](modelos/locomotoras/renfe_252/README.md) | Terminado. Referencia de calidad |
| [Renfe serie 269](modelos/locomotoras/renfe_269/README.md) | Terminado |
| [Euro 4000, serie 335](modelos/locomotoras/euro_4000/README.md) | Terminado. Primera diésel, con los colores de Captrain España |
| [Renfe serie 319](modelos/locomotoras/renfe_319/README.md) | Terminado. Diésel de los años sesenta con mecánica de General Motors, verde con franjas amarillas |
| [Renfe serie 333](modelos/locomotoras/renfe_333/README.md) | Terminado. Diésel, en su estado original |
| [Renfe serie 333.3](modelos/locomotoras/renfe_333_3/README.md) | Terminado. Diésel de mercancías reconstruida, decoración de Renfe Mercancías |
| [Renfe serie 354](modelos/locomotoras/renfe_354/README.md) | Terminado. Diésel de los Talgo, «Virgen del Pilar» |
| [Renfe serie 276](modelos/locomotoras/renfe_276/README.md) | Terminado. Eléctrica clásica de los años cincuenta, con pantógrafos de rombo |
| [Renfe serie 251](modelos/locomotoras/renfe_251/README.md) | Terminado. Eléctrica de tres bogies para trenes pesados |
| [Renfe serie 278 «Panchorga»](modelos/locomotoras/renfe_278/README.md) | Terminado. Eléctrica de los años cincuenta con tres bogies y morro largo |
| [Renfe serie 279](modelos/locomotoras/renfe_279/README.md) | Terminado. Eléctrica bitensión de 1967, la primera de la familia, con seis faros por frente |
| [Renfe serie 289](modelos/locomotoras/renfe_289/README.md) | Terminado. Eléctrica bitensión de 1969, la madre de la 269, en verde con línea amarilla |
| [Renfe serie 321](modelos/locomotoras/renfe_321/README.md) | Terminado. Diésel de Alco de los años sesenta, verde con franjas amarillas |
| [Renfe serie 253](modelos/locomotoras/renfe_253/README.md) | Terminado. Eléctrica actual de mercancías |
| [Renfe serie 256](modelos/locomotoras/renfe_256/README.md) | Terminado. Euro 6000: eléctrica de seis ejes, la más potente para mercancías |
| [Renfe serie 242F, «Confederación»](modelos/locomotoras/renfe_242f/README.md) | Terminado. Primera de vapor, con su ténder y todo el mecanismo en movimiento |
| [Renfe serie 151F «Santa Fe»](modelos/locomotoras/renfe_151f/README.md) | Terminado. Vapor de cinco ejes acoplados y tres cilindros, con su ténder de carbón |
| [Renfe serie 141F, «Mikado»](modelos/locomotoras/renfe_141f/README.md) | Terminado. Vapor para todo tipo de trenes, con su ténder y el mecanismo en movimiento |
| [Renfe serie 282F, «Garrafeta»](modelos/locomotoras/renfe_282f/README.md) | Terminado. Garratt: vapor articulada, con dos grupos motores que giran en las curvas |
| [Renfe serie 310](modelos/locomotoras/renfe_310/README.md) | Terminado. Diésel de maniobras |
| [Renfe serie 303](modelos/locomotoras/renfe_303/README.md) | Terminado. Diésel pequeña de maniobras, con tres ejes unidos por bielas |
| [DB serie 140 (E 40 128)](modelos/locomotoras/db_140/README.md) | Terminado. Alemana. Eléctrica de mercancías de los años cincuenta, verde botella, con pantógrafos de rombo rojos |
| [DB serie 103.1 de caja corta (103 113-7)](modelos/locomotoras/db_103/README.md) | Terminado. Alemana. La eléctrica de los TEE y los Intercity, 200 km/h, crema y rojo |
| [SBB Ae 6/6 (11411 «Zug»)](modelos/locomotoras/sbb_ae66/README.md) | Terminado. Suiza. Eléctrica de seis ejes del San Gotardo, verde con bigote cromado y escudo de cantón |
| [FS E.424 N «navetta» (E.424.243)](modelos/locomotoras/fs_e424/README.md) | Terminado. Italiana. Eléctrica de los años cuarenta con la reforma «navetta», gris con flechas rojas |
| [FS E.636 (E.636.131)](modelos/locomotoras/fs_e636/README.md) | Terminado. Italiana. Eléctrica articulada de tres bogies, en castaño e isabella |
| [SNCB serie 54 (5404)](modelos/locomotoras/sncb_54/README.md) | Terminado. Belga. Diésel NOHAB de morro redondo, verde con bandas amarillas |
| [MÁV serie M61 (M61.006)](modelos/locomotoras/mav_m61/README.md) | Terminado. Húngara. Diésel NOHAB de morro redondo, roja con banda crema y estrella alada |
| [OSE serie A 411-430 (A 420)](modelos/locomotoras/ose_a411/README.md) | Terminado. Griega. Diésel-hidráulica, la V 200.1 alemana en crema y azul |
| [SNCF BB 15000 (BB 15001)](modelos/locomotoras/sncf_bb15000/README.md) | Terminado. Francesa. Morro quebrado «nez cassé», gris, roja y naranja de los TEE |
| [OSE serie A 301-310 (A 304)](modelos/locomotoras/ose_a301/README.md) | Terminado. Griega. Diésel Alco DL500C, hermana de la 318 de Renfe, roja con uve blanca |
| [NS serie 1100 (la 1110)](modelos/locomotoras/ns_1100/README.md) | Terminado. Neerlandesa. Alsthom, gris y amarilla con el «morro de choque» |
| [ČS7 (ЧС7) de los ferrocarriles rusos (la 014)](modelos/locomotoras/rzd_chs7/README.md) | Terminado. Rusa, checoslovaca de origen. Dos secciones, dos azules con franja blanca |
| [2TE116 (2ТЭ116) de los ferrocarriles rusos (la 1406)](modelos/locomotoras/rzd_2te116/README.md) | Terminado. Rusa. Diésel de dos secciones, verde con rectángulos naranjas |
| [VL80S (ВЛ80С) de los ferrocarriles rusos (la 206)](modelos/locomotoras/rzd_vl80/README.md) | Terminado. Rusa. Eléctrica de dos secciones, verde con franjas rojas |
| [Serie 1163 de los ferrocarriles austriacos (1163 016-7)](modelos/locomotoras/obb_1163/README.md) | Terminado. Austriaca. Eléctrica de maniobras con la cabina en el centro, roja y gris |
| [Locomotora D 10 del ferrocarril del Zillertal](modelos/locomotoras/zb_d10/README.md) | Terminado. Austriaca, de vía estrecha. Diésel del Zillertal, roja con franja crema |
| [De 6/6 de los ferrocarriles suizos, el «cocodrilo del Seetal» (15301)](modelos/locomotoras/sbb_de66/README.md) | Terminado. Suiza. El «cocodrilo del Seetal», rojo, con capós que giran con los bogies y bielas animadas |
| [Ge 6/6 I del Ferrocarril Rético, el «cocodrilo rético» (414)](modelos/locomotoras/rhb_ge66/README.md) | Terminado. Suiza. El «cocodrilo rético», marrón, con capós que giran con los bogies y bielas animadas |
| [LNER A4 60007 «Sir Nigel Gresley»](modelos/locomotoras/lner_a4/README.md) | Terminado. Reino Unido. De vapor y carenada, hermana de la del récord de velocidad, azul de los expresos británicos, con su ténder de pasillo y todo el mecanismo en movimiento |
| [Unidad de cercanías serie 440](modelos/unidades/renfe_440/README.md) | Terminado. Tres coches separados |
| [Unidad de cercanías serie 447](modelos/unidades/renfe_447/README.md) | Terminado. Dos coches que forman un tren de tres |
| [AVE serie 100](modelos/unidades/renfe_100/README.md) | Terminado. Seis coches articulados que forman el tren de diez, de 200 m |
| [AVE serie 102, «Pato»](modelos/unidades/renfe_102/README.md) | Terminado. Talgo 350: ocho coches con rodales Talgo que forman el tren de catorce, de 200 m |
| [AVE serie 103](modelos/unidades/renfe_103/README.md) | Terminado. Siemens Velaro: cinco coches que forman el tren de ocho, de 200 m |
| [Alvia serie 130](modelos/unidades/renfe_130/README.md) | Terminado. Siete coches con rodales Talgo que forman el tren de trece, de 184 m |
| [Avlo serie 106](modelos/unidades/renfe_106/README.md) | Terminado. Talgo Avril: siete coches con rodales Talgo que forman el tren de catorce, de 201,8 m |
| [Automotor diésel serie 592, «Camello»](modelos/unidades/renfe_592/README.md) | Terminado. Dos coches que forman un tren de tres |
| [Automotor diésel serie 594, TRD](modelos/unidades/renfe_594/README.md) | Terminado. Tren de dos coches, con el frente de goma de origen o con el reformado |
| [Unidad eléctrica serie 449](modelos/unidades/renfe_449/README.md) | Terminado. Tren de cinco coches con bogies compartidos y un coche de piso bajo |
| [Automotor diésel serie 599](modelos/unidades/renfe_599/README.md) | Terminado. Tren de tres coches, hermano diésel de la 449, con el centro de piso bajo |
| [Civia, series 462 a 465](modelos/unidades/renfe_civia/README.md) | Terminado. Cinco coches articulados, para trenes de dos a cinco |
| [Ferrobús, serie 591](modelos/unidades/renfe_591/README.md) | Terminado. Dos coches de dos ejes, con puertas de fuelle |
| [Coches de viajeros serie 8000](modelos/coches/renfe_8000/README.md) | Terminado. Uno de primera y otro de segunda, en verde. Primeros coches para llevar con locomotora |
| [Coches de viajeros serie 10000](modelos/coches/renfe_10000/README.md) | Terminado. Primera, segunda y cafetería, cada uno en decoración Estrella y en blanco y azul, y uno de literas |
| [Coche camas serie 7100](modelos/coches/renfe_7100/README.md) | Terminado. En blanco y morado, para los trenes de noche |
| [Coches Grand Confort](modelos/coches/sncf_grand_confort/README.md) | Terminado. Departamentos, salón y restaurante de los TEE franceses, a juego con la BB 15000 |
| [Coches TEE alemanes](modelos/coches/db_tee/README.md) | Terminado. Departamentos, salón, restaurante y el mirador del *Rheingold*, a juego con la 103 |
| [Talgo Pendular](modelos/coches/talgo_pendular/README.md) | Terminado. Cinco coches en azul y crema para formar la rama que lleva la 354 |
| [Tolva de carbón TT4](modelos/vagones/renfe_tt4/README.md) | Terminado |
| [Tolva de cereales TT5](modelos/vagones/renfe_tt5/README.md) | Terminado |
| [Vagón abierto XX, para madera](modelos/vagones/renfe_xx/README.md) | Terminado |
| [Plataforma MM1](modelos/vagones/renfe_mm1/README.md) | Terminado |
| [Plataforma PMM, para carros pesados](modelos/vagones/renfe_pmm/README.md) | Terminado |
| [Portacontenedores MMC3](modelos/vagones/renfe_mmc3/README.md) | Terminado |
| [Plataforma de teleros MM2](modelos/vagones/renfe_mm2/README.md) | Terminado |
| [Portabobinas MMB](modelos/vagones/renfe_mmb/README.md) | Terminado |
| [Plataforma de dos ejes M1](modelos/vagones/renfe_m1/README.md) | Terminado |
| [Abierto de dos ejes X7, para madera](modelos/vagones/renfe_x7/README.md) | Terminado |
| [Abierto de dos ejes X8, para madera](modelos/vagones/renfe_x8/README.md) | Terminado |
| [Cerrado de paredes deslizantes JJ2](modelos/vagones/renfe_jj2/README.md) | Terminado |
| [Portaautomóviles MA5](modelos/vagones/renfe_ma5/README.md) | Terminado |
| [Cerrado de madera J-300.000](modelos/vagones/renfe_j300000/README.md) | Terminado |
| [Cisterna RR92](modelos/vagones/renfe_rr92/README.md) | Terminado. Primera cisterna |
| [Tolva TT8](modelos/vagones/renfe_tt8/README.md) | Terminado. De cereales y graneles |
| [Tolva TTC9](modelos/vagones/renfe_ttc9/README.md) | Terminado. De cemento y cenizas; se descarga con aire a presión |
| [Tolva de balasto T3](modelos/vagones/renfe_t3/README.md) | Terminado. Dos mitades unidas |
| [Portabobinas con toldo JJ5](modelos/vagones/renfe_jj5/README.md) | Terminado. El toldo se recoge |
| [Furgón DV](modelos/vagones/renfe_dv/README.md) | Terminado. Para el jefe de tren, con puertas correderas |
| [Tolva basculante Fans-x](modelos/vagones/obb_fansx/README.md) | Terminado. Austriaca, de mineral de hierro; se vuelca hacia un lado |
| [Plataforma para troncos Snps 719](modelos/vagones/db_snps719/README.md) | Terminado. Alemana, con teleros altos |
| [Frigorífico Ibbs de Interfrigo](modelos/vagones/interfrigo_ibbs/README.md) | Terminado. Para fruta, con puertas que salen y corren |
| [Vagón torpedo](modelos/vagones/torpedo/README.md) | Terminado. De arrabio, con catorce ejes; el recipiente gira para vaciarse |

## Cabinas

| Grupo | Estado |
|---|---|
| [Cabinas por dentro](modelos/cabinas/README.md): 54, para la vista del maquinista de todas las locomotoras y unidades, con mandos, agujas y limpiaparabrisas que se mueven | Terminado. Solo tres están hechas con fotos del original; las demás, por el tipo de puesto de su época |

## Cargas

| Carga | Estado |
|---|---|
| [Vehículos militares](modelos/cargas/militares/README.md): tres camiones Pegaso y un Jeep | Terminado |
| [Carros de combate](modelos/cargas/carros/README.md): AMX-30E, M-47, M-41, Leopardo 2E y Pizarro | Terminado |
| [Contenedores](modelos/cargas/contenedores/README.md): tres de 20 pies y dos de 40 | Terminado |
| [Mercancía de acero](modelos/cargas/acero/README.md): carriles, vigas, tubos, palanquilla, alambrón y bobinas | Terminado |
| [Mercancía en palés](modelos/cargas/palets/README.md): cajas y sacos | Terminado |
| [Fruta en palés](modelos/cargas/fruta/README.md): naranjas y plátanos | Terminado |
| [Bultos y envases](modelos/cargas/bultos/README.md): bidones, depósitos de 1 000 litros, cajones de madera, palés con lona, sacas y bobinas de cable | Terminado |
| [Turismos](modelos/cargas/turismos/README.md): dos de los noventa y dos actuales | Terminado |

## Escenario

Lo ferroviario que no es un tren. Reglas, medidas y cómo encajan las piezas: [contrato](docs/contrato_modelos.md#escenario).

| Grupo | Estado |
|---|---|
| [Vías](modelos/escenario/via/README.md): rectas, curvas, desvíos con agujas móviles, travesías, cruces, toperas y paso a nivel | Terminado |
| [Playa y mercancías](modelos/escenario/mercancias/README.md): cargadero de carbón, silos de grano y cemento, cisternas, grúas, muelles, rampas, báscula y alumbrado | Terminado |
| [Señales](modelos/escenario/senales/README.md): luminosas, de brazo, carteles y piquetes | Terminado |
| [Catenaria](modelos/escenario/catenaria/README.md): postes, pórticos y cables | Terminado |
| [Depósito](modelos/escenario/deposito/README.md): cochera, puente giratorio, surtidor, aguada, fuel, agua y carbonera | Terminado |
| [Estación e infraestructura](modelos/escenario/estacion/README.md): andenes, marquesinas, edificio de viajeros, enclavamiento, subestación, puentes y túneles | Terminado |
| [Grandes obras](modelos/escenario/obras/README.md): viaductos, gran arco de hierro, puente levadizo, túnel en la ladera, gran estación y estación de pueblo | Terminado |
| [Industrias](modelos/escenario/industrias/README.md): mina, central, acería, cementera, refinería, fábricas, puerto… Un origen y un destino para cada mercancía | Terminado |

## Naturaleza

Lo que hace que el mapa parezca un sitio de verdad, por climas: norte húmedo, Alpes, meseta, costa mediterránea, desierto de Tabernas, Siberia, Escocia y Noruega; y el norte también en otoño y en primavera. Hay [paisajes de muestra](modelos/naturaleza/README.md) de cada uno. Reglas: [contrato](docs/contrato_modelos.md#naturaleza).

| Grupo | Estado |
|---|---|
| [Árboles](modelos/naturaleza/arboles/README.md): 62, de hoja ancha, coníferas, palmeras, en otoño, en flor y nevados, con cuatro niveles de detalle | Terminado |
| [Plantas](modelos/naturaleza/plantas/README.md): matas, hierbas, flores y cultivos | Terminado |
| [Rocas y relieve](modelos/naturaleza/rocas/README.md): piedras, cortados, ladera de fiordo, cárcavas, nieve, hielo y ocho montañas de fondo | Terminado |
| [Casas de campo](modelos/naturaleza/rural/README.md): hórreos, chalets, molinos, isbas, casas blancas, cabañas noruegas, muros, vallas y tendidos | Terminado |
| [Suelos](modelos/naturaleza/README.md#suelos): 23 texturas para el terreno, las calles y el agua | Terminado |

## Ciudad

Pueblos y ciudades, con [dos escenas de muestra](modelos/ciudad/README.md). Reglas: [contrato](docs/contrato_modelos.md#ciudad).

| Grupo | Estado |
|---|---|
| [Edificios](modelos/ciudad/edificios/README.md): casas de pueblo, bloques, torres y edificios típicos de otros países de Europa | Terminado |
| [Servicios](modelos/ciudad/servicios/README.md): ayuntamiento, iglesia, colegio, hospital, mercado, gasolinera, campo de fútbol… | Terminado |
| [Mobiliario](modelos/ciudad/mobiliario/README.md): farolas, bancos, contenedores, marquesina, fuente, parque infantil… | Terminado |
| [Calles y carreteras](modelos/ciudad/carretera/README.md): tramos, cruces, rotondas, semáforos y señales | Terminado |
| [Vehículos](modelos/ciudad/vehiculos/README.md): 27, sin marcas | Terminado |
| [Época antigua](modelos/ciudad/epoca/README.md): 26 vehículos y objetos de 1900 a 1960 | Terminado |
| [Obra y maquinaria](modelos/ciudad/obra/README.md): 29, con las máquinas animadas | Terminado |
| [Monumentos](modelos/ciudad/monumentos/README.md): 14 | Terminado |
| [Grandes lugares](modelos/ciudad/lugares/README.md): 17, con aeropuerto y estadio | Terminado |
| [Feria](modelos/ciudad/feria/README.md): 11, con las atracciones en marcha | Terminado |
| [Granja, riego y energía](modelos/ciudad/granja/README.md): 29 | Terminado |
| [Turismo y ocio](modelos/ciudad/turismo/README.md): 44 | Terminado |

## Agua

Ríos, lagos y mar, con [dos escenas de muestra](modelos/agua/README.md). Reglas: [contrato](docs/contrato_modelos.md#agua).

| Grupo | Estado |
|---|---|
| [Ríos y lagos](modelos/agua/rios/README.md): tramos que se doblan, rápidos, arroyo, canal y cascada | Terminado |
| [Costa](modelos/agua/costa/README.md): playa, dunas, acantilados, escollera, faro y mar | Terminado |
| [Obras](modelos/agua/obras/README.md): puentes, presa, azud, molino y esclusa | Terminado |
| [Barcos](modelos/agua/barcos/README.md): ocho, de la barca de remos al portacontenedores | Terminado |

## Personas y animales

[Dos escenas de muestra](modelos/vida/README.md). Reglas: [contrato](docs/contrato_modelos.md#personas-y-animales).

| Grupo | Estado |
|---|---|
| [Personas](modelos/vida/personas/README.md): 34 viajeros, gente de época, ferroviarios, obreros y vecinos, que andan o van sentados | Terminado |
| [Animales](modelos/vida/animales/README.md): de granja, de monte, de compañía y pájaros, que andan, pastan y vuelan | Terminado |
