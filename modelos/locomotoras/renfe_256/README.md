# Renfe serie 256 (Euro 6000)

Locomotora eléctrica pesada de Renfe Mercancías, fabricada por Stadler en Albuixech y entregada desde 2023 para los trenes por la variante de Pajares. Seis ejes motores y cuatro pantógrafos, para circular con 25 kV en alterna y con 3 kV o 1,5 kV en continua. Se representa la **256-101** en gris, blanco y morado.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

| | |
|---|---|
| ![Costado izquierdo](renders/lateral.jpg) | ![Costado derecho](renders/lateral_dcho.jpg) |
| ![Testero](renders/morro.jpg) | ![Techo](renders/techo.jpg) |
| ![Bogie](renders/bogie.jpg) | ![Cabina](renders/ventanilla.jpg) |

## Ficheros

| Fichero | Triángulos | Uso |
|---|---|---|
| `Renfe_256_LOD0.glb` | 118 370 | Cerca |
| `Renfe_256_LOD1.glb` | 36 372 | Media distancia |
| `Renfe_256_LOD2.glb` | 7 680 | Lejos |

El `.blend` con los tres niveles está en `fuente/`. Datos para el juego: [`datos/locomotoras/renfe_256.json`](../../../datos/locomotoras/renfe_256.json).

Piezas: `Caja`, `Detalles`, `Cristales` (no en el LOD2), `Bogie_1` y `Bogie_2`, `Eje_1` a `Eje_6`, `Pantografo_1` a `Pantografo_4` con sus brazos y mesilla, y `Enganche_1` y `Enganche_2` en el plano de los topes. La cabina 1 mira hacia −Y.

El LOD0 lleva las animaciones `Ruedas_avance` y `Pantografo_1_subir` a `Pantografo_4_subir`. Los pantógrafos 1 y 2 están en el extremo de la cabina 1, y el 3 y el 4 en el de la cabina 2. En reposo, el 3 está levantado y los demás plegados.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 23,02 m | Publicada |
| Anchura de la caja | 2,90 m | Publicada; con las cámaras retrovisoras, 3,13 m |
| Altura con los pantógrafos plegados | 4,23 m | Publicada |
| Masa | 120 t | Publicada |
| Diámetro de rueda | 1,10 m | Publicado |
| Distancia entre ejes extremos de cada bogie | 3,60 m | Rotulada en la propia locomotora |
| Distancia entre pivotes | 14,00 m | Medida en foto |

No he encontrado ningún plano acotado. Lo que no está publicado sale de una foto de fábrica, reconstruyendo la posición de la cámara con las medidas conocidas. La distancia entre pivotes daba entre 13,9 y 14,0 m; se ha tomado 14,00, que es la de la Euro 4000, de la misma familia.

## Aproximaciones

- Los logotipos y el emblema verde están dibujados a mano a partir de las fotos, y las letras son parecidas a las originales.
- Los pantógrafos son de un modelo genérico. Cuántos son y hacia dónde pliegan sí sale de las fotos.
- El equipo del techo y los aparatos entre bogies están en su sitio, pero su forma es aproximada.
- Los rótulos pequeños del bastidor y el destino del frente son inventados.
- El interior de la cabina es genérico.

## Fuentes

- [Stadler, Euro 6000 de Renfe Mercancías](https://www.stadlerrail.com/solutions/references/euro6000-renfe-mercancias) y su [ficha técnica](https://stadlerrail.com/api/docs/x/0ced7ec5e9/leuro6000renfe0323_en.pdf).
- [Stadler, ficha general de la Euro 6000](https://stadlerrail.com/api/docs/x/f3427350e8/euro6000-en.pdf).
- [Wikipedia](https://es.wikipedia.org/wiki/Stadler_Euro_6000), [Railcolor](https://railcolornews.com/?p=112078), [Railvolution](https://www.railvolution.net/news/first-euro6000-locomotives-for-renfe-mercancias) y [Railway Gazette](https://railwaygazette.com/traction-and-rolling-stock/pajares-base-tunnel-freight-locomotive-unveiled/62813.article).

## Regenerar

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral
```
