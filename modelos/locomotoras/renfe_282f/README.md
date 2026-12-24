# Renfe serie 282F, «Garrafeta»

Locomotora de vapor articulada, de tipo Garratt, para mercancías pesados en líneas de curvas y rampas. La caldera cuelga entre dos grupos motores que giran por separado, cada uno con sus cilindros y sus cuatro ejes acoplados. Seis llegaron en 1931 para el Central de Aragón y otras diez, ya de fuel, en 1960 y 1961: la última fue también la última locomotora de vapor construida en España. Se representa la **282F-0421**, de Babcock & Wilcox, de 1960, conservada en Lleida.

![Vista general](renders/tres_cuartos.jpg)

| | |
|---|---|
| ![Costado izquierdo](renders/lateral.jpg) | ![Costado derecho](renders/lateral_dcho.jpg) |
| ![Por la derecha](renders/derecha.jpg) | ![Trasera](renders/trasera.jpg) |
| ![Frente](renders/frente.jpg) | ![Testero trasero](renders/testero_tras.jpg) |
| ![Mecanismo](renders/mecanismo.jpg) | ![El mismo, tras un cuarto de vuelta](renders/mecanismo_2.jpg) |
| ![Caldera, izquierda](renders/caldera.jpg) | ![Caldera, derecha](renders/caldera_dcha.jpg) |
| ![Cabina](renders/cabina.jpg) | ![Techo](renders/techo.jpg) |

## Ficheros

Es un solo modelo: no lleva ténder.

| Fichero | Triángulos | Uso |
|---|---|---|
| `Renfe_282F_LOD0.glb` | 113 010 | Cerca |
| `Renfe_282F_LOD1.glb` | 39 763 | Media distancia |
| `Renfe_282F_LOD2.glb` | 8 875 | Lejos |

El `.blend` con los tres niveles está en `fuente/`. Datos para el juego: [`datos/locomotoras/renfe_282f.json`](../../../datos/locomotoras/renfe_282f.json).

Cada grupo motor es un `Bogie` que gira con su depósito, sus ejes y sus bielas. Cómo se colocan en las curvas: [contrato, apartado Garratt](../../../docs/contrato_modelos.md#garratt). El mecanismo de los cuatro costados está calculado: en cada cuadro de la vuelta las articulaciones coinciden, con una holgura máxima de 11 mm.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 25,36 m | Publicada |
| Empate total y de los ejes acoplados | 22,50 y 5,50 m | Publicados |
| Ruedas acopladas | 1,20 m | Publicado |
| Cilindros | 440 × 610 mm, cuatro | Publicados |
| Altura | 4,232 m | Publicada |
| Masa en servicio | 173 t | Publicada; otras fuentes dan 161,5 y 172 |
| Reparto de los ejes de cada grupo | 2,25 – 1,40 – 1,40 – 1,40 – 1,30 m | Medido en foto |
| Caldera, cabina, depósitos y bielas | — | Medidos en foto |

No he encontrado ningún plano de esta serie. Lo que falta se ha medido en las fotos, reconstruyendo la posición de las cámaras y ajustándola a las cotas publicadas. El reparto de ejes medido da justo los 5,50 m publicados. El error es de unos pocos centímetros, algo mayor en el mecanismo.

## Aproximaciones

- El pivote de cada grupo no se ve en las fotos: está puesto a 5,90 m del eje extremo, donde se cruzan los dos bastidores.
- Las ruedas libres, de 0,425 m de radio, están medidas en foto.
- La trasera está hecha por simetría con el frente y con dos fotos, sin medir.
- Las tuberías y los aparatos de cada costado son los principales, no todos. Los dos costados son distintos, como en la real.
- La distribución está ajustada para que cierre, y no cambia al ir hacia atrás.
- El puesto de conducción que se ve desde fuera es aproximado: los aparatos del hogar están pintados. La vista del maquinista usa [su propia cabina](../../cabinas/README.md).
- La letra pequeña de las placas es aproximada.

## Fuentes

- [loco-info](https://loco-info.com/locomotive/13815?lng=en), [Vía Libre](https://vialibre-ffe.com/noticias.asp?not=979), [treneando](https://treneando.com/2020/05/01/joyas-en-custodia-la-garrafeta-282f-0421/), [Wikipedia (fr)](https://fr.wikipedia.org/wiki/Renfe_282_0400) y [steamlocomotive.com](https://www.steamlocomotive.com/locobase.php?country=Spain&wheel=Beyer-Garratt&railroad=cda).
- [ForoTrenes, Locomotoras Garratt](https://www.forotrenes.com/foro/viewtopic.php?t=7886): fotos y un artículo de Arenillas y González Márquez de 1979-80.
- Fotos de Wikimedia Commons: [282F-0421](https://commons.wikimedia.org/wiki/Category:RENFE_282F_0421).

## Regenerar

El mecanismo, las ruedas y el montaje comparten código con la 141F y la 242F.

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral
```
