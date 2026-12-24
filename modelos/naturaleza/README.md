# Naturaleza

Lo que hace que el mapa parezca un sitio de verdad: árboles, plantas, rocas, montañas, suelos y construcciones del campo, repartidos por climas. Hecho desde cero con scripts de Blender, a escala real y en metros. Las reglas (alturas, niveles de detalle, materiales) están en el [contrato](../../docs/contrato_modelos.md#naturaleza).

## Paisajes de muestra

Montados con estos modelos, la vía del escenario y trenes que ya había. Sirven para comprobar que todo casa; no son mapas del juego.

| | |
|---|---|
| ![Norte](renders/Paisaje_Atlantico.jpg) Asturias y Galicia | ![Alpes](renders/Paisaje_Alpino.jpg) Suiza |
| ![La Mancha](renders/Paisaje_Meseta.jpg) Castilla-La Mancha | ![Tabernas](renders/Paisaje_Desierto.jpg) Desierto de Tabernas |
| ![Otoño](renders/Paisaje_Otono.jpg) El norte en otoño | ![Primavera](renders/Paisaje_Primavera.jpg) El norte en primavera |
| ![Mediterráneo](renders/Paisaje_Mediterraneo.jpg) Costa mediterránea | ![Noruega](renders/Paisaje_Nordico.jpg) Fiordo noruego |
| ![Siberia](renders/Paisaje_Boreal.jpg) Siberia | ![Alpes en invierno](renders/Paisaje_Alpino_Invierno.jpg) Suiza en invierno |

## Grupos

| Grupo | Qué tiene |
|---|---|
| [`arboles/`](arboles/README.md) | 62 modelos: hoja ancha, coníferas, palmeras, otoño, en flor y nevados. Cuatro niveles de detalle |
| [`plantas/`](plantas/README.md) | 33: matas, hierbas, flores, cultivos, pitas y chumberas |
| [`rocas/`](rocas/README.md) | 47: piedras, cortados, menhires, ladera de fiordo, cárcavas, nieve, hielo y ocho montañas de fondo |
| [`rural/`](rural/README.md) | 48: casas de cada región, de Escocia y Noruega al Mediterráneo, molino, muros, vallas, tendidos y aerogenerador |

## Suelos

En `suelos/`, 23 texturas de 4 × 4 m que se repiten sin junta: `Hierba`, `Hierba_seca`, `Hojarasca`, `Acicula`, `Musgo`, `Tierra`, `Labrado`, `Arena`, `Rambla`, `Arcilla`, `Barro_seco`, `Caliza`, `Granito`, `Arenisca`, `Esquisto`, `Nieve` y `Hielo`, más `Calzada`, `Acera` y `Adoquin` para las calles y `Rio`, `Mar` (8 × 8 m) y `Espuma` para el [agua](../agua/README.md). Son las capas para el terreno de Unity, y las rocas usan las mismas.

## Qué va en cada clima

La receta está en [`datos/naturaleza/biomas.json`](../../datos/naturaleza/biomas.json): especies con su peso, cuántas por hectárea, suelos, casas, cercas y montañas de fondo. Los paisajes de muestra plantan los bosques y los matorrales con ella.

## Carpetas comunes

| Carpeta | Para qué |
|---|---|
| `texturas/`, `suelos/` | Las texturas, compartidas. Los `.glb` las enlazan, junto con las de `../escenario/texturas/`: **no se pueden mover por separado** |
| `comun/` | Código que comparten los grupos |

| Archivo de `comun/` | Para qué |
|---|---|
| `follaje.py` | Pinta las hojas, hierbas y flores |
| `tierra.py` | Pinta los suelos y las cortezas |
| `montes.py` | Calcula y pinta las montañas: crestas y erosión por agua |
| `lejanos.py` | Fotografía cada árbol para su último nivel |
| `nat.py` | Hace crecer los árboles, monta los niveles y exporta. Usa el `kit.py` del escenario |
| `revisar_nat.py`, `revisar_biomas.py` | Comprobaciones |
| `ver.py`, `muestrario.py`, `paisaje.py`, `tabla.py` | Fotos, paisajes y tablas |

## Volver a generarlo

Con los mismos paquetes que el [escenario](../escenario/README.md#volver-a-generarlo):

```bash
cd modelos/naturaleza/comun
python follaje.py && python tierra.py && python montes.py     # texturas, solo si se cambian
cd ../arboles/fuente && python modelo.py                      # todo el grupo, o solo unos: python modelo.py 'Roble*'
python verificar.py                                           # triángulos, tamaños, texturas y fichas
cd ../../comun && python lejanos.py                           # si cambia un árbol: su foto, y después otra vez modelo.py
../../escenario/comun/caras.sh --suelo ../arboles/*.glb       # caras del revés
python muestrario.py arboles && python paisaje.py atlantico   # fotos
```

## Qué es supuesto

- Los modelos son **tipos**, no edificios ni árboles concretos: un hórreo asturiano, un molino manchego. Las medidas son las habituales, puestas a ojo, no de un plano.
- Las montañas no copian ninguna real. La erosión es una aproximación rápida, no una simulación.
- Los pesos y densidades de `biomas.json` son un punto de partida.

## Pendiente

- Probarlo en Unity: las distancias de los niveles y el coste de la hierba se han elegido sin medirlo allí.
- Más montañas de fondo: para Noruega solo hay la ladera de fiordo.
- Escocia y Noruega en invierno.
