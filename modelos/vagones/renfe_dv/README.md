# Furgón DV-340.000

Furgón de dos ejes de 1961 y 1962, para trenes de mercancías. En un extremo viaja el jefe de tren, con su puerta, su estufa y dos miradores para vigilar el tren; el resto es para paquetes, y al fondo hay perreras. Renfe tuvo 150, sobre el bastidor de los vagones J-300.000. Está hecho con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![El departamento del jefe de tren](renders/jefe_de_tren.jpg)

![Con las puertas abiertas](renders/puerta_abierta.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_DV_LOD0.glb` | 33 190 | Primeros planos. Trae las animaciones |
| `Renfe_DV_LOD1.glb` | 12 408 | Uso general |
| `Renfe_DV_LOD2.glb` | 2 448 | Vista lejana. Puertas fijas |
| `fuente/Renfe_DV.blend` | — | Los tres niveles, con las texturas dentro |

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md): `Caja`, `Detalles`, `Eje_1`, `Eje_2`, `Puertas_izq_1`, `Puertas_der_1` y `Carga`.

- El extremo 1 es el del jefe de tren.
- Los dos costados son iguales, en espejo. Las puertas corren 1,86 m hacia el extremo 2.
- `Carga` es un nodo vacío a la altura del piso.
- Animaciones de LOD0: `Ruedas_avance` (una vuelta, en bucle), `Puertas_izq_1_abrir` y `Puertas_der_1_abrir`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 9,95 m | Publicada |
| Anchura de la caja | 2,65 m | Publicada |
| Tara / carga máxima | 12,7 t / 10 t | Rótulos de un modelo a escala |
| Bastidor, entre ejes y altura del techo | 8,75, 6,00 y 3,71 m | Los del [J-300.000](../renfe_j300000/README.md) |
| Puertas, ventanas, mirador, rejillas y riostras | — | Medidos en fotos de modelos a escala, corrigiendo la perspectiva: pueden variar unos centímetros |
| Velocidad máxima | 80 km/h | Supuesta |
| Radio de rueda | 0,50 m | Supuesto |

Fuentes: [Museo del Ferrocarril](https://www.museodelferrocarril.org), que conserva uno, y las fotos de los modelos KTRAIN de la serie 0801. No se ha encontrado un plano.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral jefe puerta@abierta
```

El techo viene del J-300.000; el bastidor, del X7.

## Pendiente

- Los cristales son oscuros y opacos: el departamento del jefe de tren no está hecho por dentro.
- La numeración, DV 340.058 y 40 71 950 1057-1, es la de un modelo a escala.
- La puerta del jefe de tren no se abre.
- No se ha probado en Unity.
