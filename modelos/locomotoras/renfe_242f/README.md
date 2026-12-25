# Renfe serie 242F, «Confederación»

Locomotora de vapor para trenes de viajeros rápidos, construida por La Maquinista Terrestre y Marítima de Barcelona entre 1955 y 1957. Fueron diez y quemaban fuel. Se representa la **242F-2009**, la que conserva el Museo del Ferrocarril de Madrid, en el verde con el que se la conoce.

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
| `Renfe_242F_Maquina_LOD0.glb` y `Renfe_242F_Tender_LOD0.glb` | 102 409 y 34 926 | Cerca |
| `Renfe_242F_Maquina_LOD1.glb` y `Renfe_242F_Tender_LOD1.glb` | 39 719 y 13 546 | Media distancia |
| `Renfe_242F_Maquina_LOD2.glb` y `Renfe_242F_Tender_LOD2.glb` | 8 921 y 3 966 | Lejos |

Los `.blend` con los tres niveles están en `fuente/`. Datos para el juego: [`datos/locomotoras/renfe_242f.json`](../../../datos/locomotoras/renfe_242f.json).

Piezas y animaciones de una locomotora de vapor: [contrato](../../../docs/contrato_modelos.md#locomotoras-de-vapor). El mecanismo es completo y está calculado, no aproximado a ojo: en cada cuadro de la vuelta las articulaciones coinciden, con una holgura máxima de 10 mm en el taco de la corredera. LOD2 solo lleva las bielas y las crucetas.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud con el ténder | 26,83 m | Publicada |
| Empate total con el ténder | 22,93 m | Publicado |
| Altura | 4,436 m | Publicada |
| Ruedas acopladas | 1,90 m | Publicado |
| Carrera de los pistones | 710 mm | Publicada |
| Masa en servicio | 142,5 t la máquina y 70,2 t el ténder | Publicada |
| Posición de los ejes, caldera, cabina y ténder | — | Medidas en foto |

No he encontrado ningún plano acotado. Lo que no está publicado se ha medido en diez fotos, reconstruyendo la posición de todas las cámaras a la vez. Con el empate libre, ese cálculo daba 22,83 m, un 0,4 % menos que el publicado.

Dos cifras publicadas no encajan con las fotos y no se han usado: un empate rígido de 5,55 m (sale 6,55, así que parece una errata) y uno de 13,20 m para la máquina, que solo cuadra, y de forma aproximada, si se cuenta hasta el primer eje trasero (13,36 m).

## Aproximaciones

- Las tuberías y los aparatos de cada costado son los principales, no todos. Los dos costados son distintos, como en la real.
- En la distribución, el radio de la contramanivela y el brazo de la corredera están deducidos para que el mecanismo cierre.
- La puesta a cero de la distribución es fija: el modelo no cambia la marcha al ir hacia atrás.
- El puesto de conducción que se ve desde fuera es aproximado: los aparatos del hogar están pintados. La vista del maquinista usa [su propia cabina](../../cabinas/README.md).
- La cubierta del ténder se ve mal en las fotos y su trasera está simplificada.
- La letra pequeña de las placas es aproximada.

## Fuentes

- [loco-info, serie 242F](https://www.loco-info.com/view.aspx?id=18140), [steamlocomotive.com](https://www.steamlocomotive.com/locobase.php?country=Spain&wheel=4-8-4&railroad=renfe) y [Wikipedia en alemán](https://de.wikipedia.org/wiki/RENFE-Baureihe_242F).
- [Museo del Ferrocarril, ficha de la pieza](https://www.museodelferrocarril.org/pdf/PiezasMuseo/2013_10_DestacamosColecciones_Confederacion.pdf).
- [Trenes y tiempos](http://trenesytiempos.blogspot.com/2020/05/historias-del-vapor-cxlvii-el-breve.html), [Andenes y Dársenas](https://luisrpineiro.wordpress.com/2008/01/30/mquina-de-vapor-confederacin-242-f-2009/) y [Treneando](https://treneando.com/2020/04/09/joyas-de-delicias-confederacion-242-f-2009/).
- Fotos de Wikimedia Commons: [cabina](https://commons.wikimedia.org/wiki/File:242_F_2009,_F%C3%BChrerstand_rechts.jpg), [frente](https://commons.wikimedia.org/wiki/File:RENFE_242-F-2009_(Madrid_Railway_Museum).02.jpg) y [costado](https://commons.wikimedia.org/wiki/File:Locomotora_Confederacion_02.jpg).

## Regenerar

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py conjunto lateral
```
