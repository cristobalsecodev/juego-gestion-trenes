# Contrato de los modelos 3D

Todos los trenes siguen estas reglas. Así el juego puede cambiar un modelo por otro mejor sin tocar su código. La referencia de calidad es la [Renfe 252](../modelos/locomotoras/renfe_252/README.md).

## Formato

- **glTF binario (`.glb`)** con las texturas dentro. Unity lo importa con el paquete oficial **glTFast** (`com.unity.cloud.gltfast`).
- Un archivo por nivel de detalle: `<Tren>_LOD0.glb` (primer plano), `_LOD1` (uso general) y `_LOD2` (vista lejana).
- Unidades en **metros**, a escala real.

## Orientación

| | En Blender | En el GLB |
|---|---|---|
| Vertical | +Z | +Y |
| Delante (extremo 1) | -Y | +Z |

La altura 0 es la **cabeza del carril**. El origen está en el centro del vehículo, a media distancia entre los pivotes de bogie.

## Piezas

El objeto raíz se llama como el tren (`Renfe_252`, `Renfe_TT4`…). En LOD1 y LOD2 cada nombre lleva el sufijo `_LOD1` o `_LOD2`.

| Pieza | Para qué la usa el juego |
|---|---|
| `Caja`, `Detalles` | Partes fijas |
| `Bogie_1`, `Bogie_2` | Giran sobre su eje vertical en las curvas. El 1 es el delantero. Origen en el pivote, a la altura de los ejes |
| `Eje_1`, `Eje_2`… | Hijos de su bogie, numerados desde el extremo 1. Giran según la velocidad. Origen en el centro del eje |
| `Pantografo_1`, `Pantografo_2` | Solo en trenes eléctricos |
| `Carga` | Solo en vagones: la mercancía, separada para poder ocultarla o cambiarla. En una plataforma es un nodo vacío, en el centro y a la altura del piso, del que se cuelgan las [cargas sueltas](#cargas-sueltas) |

Si a un tren le falta alguna pieza, simplemente no la incluye.

## Presupuesto de triángulos

| | LOD0 | LOD1 | LOD2 |
|---|---|---|---|
| Locomotora | 120 000 | 40 000 | 9 000 |
| Vagón | 70 000 | 22 000 | 6 000 |

Los vagones llevan menos porque un tren enseña muchos a la vez. El tope de un vagón incluye su carga: una plataforma tiene que dejar sitio para lo que lleve encima.

## Cargas sueltas

Lo que se pone sobre una plataforma es un modelo aparte, en `modelos/cargas/`, con las mismas reglas de formato, unidades, orientación y niveles. Cambia esto:

- La altura 0 es la superficie donde se apoya, y el origen está en el centro de la carga.
- Para colocarla, se hace hija del nodo `Carga` del vagón y se desplaza a lo largo (eje Z del GLB).
- Un vehículo tiene dos piezas: `Vehiculo` y `Calzos`, las cuñas de las ruedas, que se pueden ocultar si no va sobre un vagón. LOD2 no lleva calzos.

## Datos técnicos

Cada vehículo y cada carga suelta tiene su ficha en `datos/` (masa, longitud, velocidad máxima, distancia entre pivotes, radio de rueda…). El campo `modelo` es la ruta del modelo sin el sufijo de nivel: a `modelos/…/Renfe_252` se le añade `_LOD0.glb`, `_LOD1.glb` o `_LOD2.glb`.
