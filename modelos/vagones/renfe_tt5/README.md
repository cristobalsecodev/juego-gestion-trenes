# Tolva de cereales Renfe TT5 (Tagpp)

Vagón cerrado de cuatro ejes para «transporte de cereales y abono», según la ficha de Renfe. Se carga por una boca larga en el techo y se descarga por dos bocas inferiores. Se construyó entre 1970 y 1976. Está hecho desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Dos tolvas detrás de una 333](renders/composicion_333.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_TT5_LOD0.glb` | 51 548 | Primeros planos. Trae las animaciones |
| `Renfe_TT5_LOD1.glb` | 17 466 | Uso general |
| `Renfe_TT5_LOD2.glb` | 5 192 | Vista lejana |
| `fuente/Renfe_TT5.blend` | — | Los tres niveles, en colecciones, con las texturas dentro |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px, y 1024 px para el grano. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md): `Caja`, `Detalles`, `Tapa`, `Carga`, `Bogie_1` y `Bogie_2`, y `Eje_1` a `Eje_4`. El extremo 1 es el de la plataforma y la escalera.

- **`Tapa`** cierra la boca de carga. Su origen está en la bisagra y se abre girando 115° sobre el eje largo del vagón. La animación `Tapa_abrir` lo hace en segundo y medio.
- **`Carga`** es el grano, con su propio material. Solo se ve con la tapa abierta. Si se oculta, queda a la vista el interior.
- `Carga` tiene la deformación **`Vaciado`** (0 = llena, 1 = vacía), como la TT4.
- La animación `Ruedas_avance` da una vuelta y se repite en bucle.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 14,16 m | Ficha de Renfe |
| Entre pivotes de bogie | 8,87 m | Ficha de Renfe |
| Altura máxima | 4,25 m | Ficha de Renfe |
| Boca de carga | 10,47 × 0,50 m | Ficha de Renfe |
| Bocas de descarga | 2, de 0,90 × 0,80 m, a 0,70 m del carril | Ficha de Renfe |
| Tara, carga máxima y volumen | 24,0 t, 56,0 t y 75 m³ | Ficha de Renfe. El interior del modelo da 73,6 m³ |
| Perfil de la caja, caballetes, cartelas y bastidor | — | Medidos en el plano de la ficha |
| Anchura | 3,10 m | Medida en el plano, aproximada |
| Empate de bogie | 2,00 m | El de la TT4: los dos llevan bogies Y-21 |
| Diámetro de rueda | 920 mm | Supuesto |
| Separación entre topes | 1,95 m | Supuesta |

La ficha mezcla dos subseries. El modelo es de la segunda (TT 571.301 a 571.700, tipo Tagpp).

Fuente: ficha «Tolva cerrada, para transporte de cereales / abono, tipo TT5» del catálogo de Renfe Mercancías, [publicado en Slideshare](https://www.slideshare.net/BernabMalo/vagones-tolvas-renfe) (página 45), y una foto de 1973 del hilo [«Tolvas de cereales por España»](https://www.forotrenes.com/foro/viewtopic.php?f=9&t=18926) de ForoTrenes. Solo se enlazan; no se incluye ninguna imagen suya.

El número 81 71 066 2 137-5 está dentro de la serie real y su dígito de control es correcto, pero no copia un vagón concreto.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral extremo extremo2 bajos boca_abierta composicion
```

Todo sale en `fuente/salida/`. El bogie y el constructor de mallas son los de la TT4, y la pintura y la exportación, los de la MM1 (`comun.py`).

## Pendiente

- Cómo se abre la tapa está supuesto: la ficha solo dice «techo articulado».
- El mecanismo de descarga y las palancas amarillas están interpretados a partir de una foto. Las compuertas no se abren.
- El extremo 2 apenas se ve en las fotos: sale del plano.
- No se ha probado en Unity.
