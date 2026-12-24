# Renfe serie 141F, «Mikado»

Locomotora de vapor para trenes de todo tipo. Entre 1953 y 1960 llegaron a Renfe 242, y una de ellas, la 141F-2348, fue la última de vapor en servicio comercial, en junio de 1975. Se representa la **141F-2295**, construida por Euskalduna en Bilbao en 1955 y conservada en la Escuela de Ingenieros Industriales de Valencia. Quema fuel y lleva precalentador de agua.

![Máquina y ténder](renders/conjunto.jpg)

| | |
|---|---|
| ![Costado izquierdo](renders/lateral.jpg) | ![Costado derecho](renders/lateral_dcho.jpg) |
| ![Frente](renders/frente.jpg) | ![Cabina](renders/cabina.jpg) |
| ![Mecanismo](renders/mecanismo.jpg) | ![El mismo, tras un cuarto de vuelta](renders/mecanismo_2.jpg) |
| ![Ténder](renders/tender.jpg) | ![Trasera del ténder](renders/trasera.jpg) |
| ![Puesto de conducción](renders/interior.jpg) | ![Techo](renders/techo.jpg) |

## Ficheros

La máquina y el ténder son dos modelos, para que cada uno siga la vía en las curvas. Se unen por sus puntos de enganche: el 2 de la máquina con el 1 del ténder.

| Fichero | Triángulos | Uso |
|---|---|---|
| `Renfe_141F_Maquina_LOD0.glb` y `Renfe_141F_Tender_LOD0.glb` | 98 134 y 43 174 | Cerca |
| `Renfe_141F_Maquina_LOD1.glb` y `Renfe_141F_Tender_LOD1.glb` | 39 930 y 15 990 | Media distancia |
| `Renfe_141F_Maquina_LOD2.glb` y `Renfe_141F_Tender_LOD2.glb` | 8 790 y 4 160 | Lejos |

Los `.blend` con los tres niveles están en `fuente/`. Datos para el juego: [`datos/locomotoras/renfe_141f.json`](../../../datos/locomotoras/renfe_141f.json).

Piezas y animaciones de una locomotora de vapor: [contrato](../../../docs/contrato_modelos.md#locomotoras-de-vapor). El mecanismo es completo y está calculado: en cada cuadro de la vuelta las articulaciones coinciden, con una holgura máxima de 13 mm en el taco de la corredera. LOD2 solo lleva las bielas y las crucetas.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Empate de los ejes acoplados | 5,12 m | Publicado |
| Empate de la máquina y total con el ténder | 10,85 y 19,57 m | Publicados |
| Ruedas acopladas | 1,56 m | Publicado |
| Carrera de los pistones | 710 mm | Publicada |
| Masa en servicio | 103 t la máquina y 63,5 t el ténder | Publicada |
| Longitud con el ténder | 23,06 m | Medida en foto |
| Altura | 4,40 m | Medida en foto |
| Caldera, cabina, bielas y ténder | — | Medidas en foto |

No he encontrado ningún plano acotado ni la longitud publicada. Lo que falta se ha medido en las fotos, reconstruyendo la posición de las cámaras y ajustándola a los empates publicados. El error es de unos pocos centímetros. La maqueta comercial de la serie en escala H0 mide 265 mm, que corresponden a 23,05 m.

## Aproximaciones

- La trasera del ténder solo se ve de perfil en las fotos: los faros, la traviesa y los estribos de ese lado están deducidos.
- Los radios de las ruedas delanteras y traseras, 0,40 y 0,55 m, están medidos en foto y son los menos seguros.
- Las tuberías y los aparatos de cada costado son los principales, no todos. Los dos costados son distintos, como en la real.
- En la distribución, el radio de la contramanivela está ajustado para que el mecanismo cierre.
- La puesta a cero de la distribución es fija: el modelo no cambia la marcha al ir hacia atrás.
- El puesto de conducción que se ve desde fuera es aproximado: los aparatos del hogar están pintados. La vista del maquinista usa [su propia cabina](../../cabinas/README.md).
- La letra pequeña de las placas es aproximada.

## Fuentes

- [loco-info, serie 141F](https://loco-info.com/view.aspx?id=17910), [steamlocomotive.com](https://www.steamlocomotive.com/locobase.php?country=Spain&wheel=2-8-2&railroad=renfe) y [Wikipedia, Mikado](https://es.wikipedia.org/wiki/Mikado_(locomotora_de_vapor)).
- Fotos de Wikimedia Commons: [141F-2295](https://commons.wikimedia.org/wiki/Category:RENFE_141F-2295).
- [Vía Libre](https://vialibre-ffe.com/pdf/10805_pdf_03.pdf) y [Arnold HN2449](https://es.arnoldmodel.com/products/arnold-n-1160-renfe-steam-locomotive-141f-mikado-pre-heater-period-iii-hn2449).

## Regenerar

El mecanismo, las ruedas y el montaje comparten código con la 242F.

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py conjunto lateral
```
