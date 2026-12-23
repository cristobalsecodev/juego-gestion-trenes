# Plataforma Renfe MM1

Plataforma de seis ejes «para cargas concentradas», según la ficha de Renfe. CAF construyó cien (MM 250.101 a 250.200) entre 1956 y 1959, y el Ejército las usó para mover sus vehículos en tren. Está hecha desde cero con scripts de Blender, a escala real y en metros, con el gris de los primeros años.

![Con un Pegaso y un Jeep](renders/con_pegaso_y_jeep.jpg)

![De lado, con el Pegaso grúa](renders/lateral_con_grua.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_MM1_LOD0.glb` | 45 588 | Primeros planos. Trae la animación de las ruedas |
| `Renfe_MM1_LOD1.glb` | 13 272 | Uso general |
| `Renfe_MM1_LOD2.glb` | 3 282 | Vista lejana |
| `fuente/Renfe_MM1.blend` | — | Los tres niveles, en colecciones, con las texturas dentro |

Texturas de LOD0: color y normales de 4096 × 2048 px, rugosidad y metal de 2048 × 1024 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md): `Caja`, `Detalles`, `Bogie_1` y `Bogie_2`, y `Eje_1` a `Eje_6`. La animación `Ruedas_avance` da una vuelta y se repite en bucle.

**`Carga`** es un nodo vacío en el centro del piso. De él se cuelgan los [vehículos militares](../../cargas/militares/README.md) y los [carros de combate](../../cargas/carros/README.md), que son modelos aparte. En los 12,25 m del piso caben:

| Carga | Largo, con 35 cm entre vehículos |
|---|---|
| Un Pegaso (lona, aljibe o grúa) y un Jeep | 10,0 a 10,6 m |
| Tres Jeeps | 10,6 m |
| Un carro de combate (AMX-30E, M-47 o M-41) | 8,2 a 9,4 m con el cañón |

Dos Pegasos no caben. El M-47 sobresale unos 15 cm por cada lado. El Leopardo 2E pesa demasiado para este vagón: va en la [PMM](../renfe_pmm/README.md). Con todas esas cargas, el conjunto respeta el tope de triángulos de un vagón.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 13,70 m | Fichas de Renfe |
| Entre pivotes de bogie | 7,80 m | Ficha de Renfe |
| Entre ejes extremos | 10,80 m | Plano acotado de Renfe |
| Piso | 12,25 × 3,20 m | Fichas de Renfe |
| Altura del piso | 1,375 m | Plano acotado (la otra ficha da 1,36 m) |
| Altura de los testeros | 0,50 m | Ficha de Renfe |
| Tara y carga máxima | 33,5 t y 60 t | Fichas de Renfe. Con más de 55 t, a 80 km/h como máximo |
| Perfil del larguero, volante, tarjeteros y alojamientos de los teleros | — | Medidos en el plano |
| Diámetro de rueda | 920 mm | Medido en el plano, aproximado |
| Separación entre topes | 1,95 m | Supuesta |

Fuente: las dos fichas de Renfe y las fotos publicadas en el hilo [«Vagón MM-1 serie 250.101 - 250.200»](https://forotrenes.com/foro/viewtopic.php?t=7882) de ForoTrenes. Solo se enlazan; no se incluye ninguna imagen suya.

El número MM 250.137 está dentro de la serie real, pero no copia un vagón concreto.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos bogie extremo
python render.py tres_cuartos@Pegaso_3046_Lona,Jeep   # con carga: hay que generar antes los vehículos
```

Todo sale en `fuente/salida/`. El constructor de mallas y las luces de los renders se comparten con la 252 y la TT4; `comun.py` lo usan también los vehículos.

## Pendiente

- El bogie Krupp está interpretado a partir de fotos, sin un plano propio.
- Los ocho teleros desmontables no están: solo sus alojamientos en el piso.
- Los testeros no se abaten.
- Los vehículos van calzados, pero sin cadenas de amarre.
- No se ha probado en Unity.
