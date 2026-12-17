# Contrato de los modelos 3D

Todos los trenes deben seguir estas reglas. Así el juego puede cargar cualquier versión de un modelo (la base generada por script, una mejorada o una encargada a un artista) sin cambiar su código.

## Formato y orientación

- Formato **glTF binario (`.glb`)**, con las texturas incrustadas.
- Unidades en **metros**, a escala real.
- **+X** apunta hacia la cabina A (la "delantera"), **Y** es el eje transversal y **Z** el vertical.
- **Z = 0** es la cabeza del carril. El origen está en el centro del vehículo, a media distancia entre los dos pivotes de bogie.

## Jerarquía y nombres de piezas

El objeto raíz se llama como el tren (por ejemplo `Renfe_252`). Sus hijos:

| Pieza | Para qué la usa el juego |
|---|---|
| `Caja` | Carrocería con la textura de la librea |
| `Detalles` | Piezas fijas: bastidor, topes, faros, rótulos y equipos del techo |
| `Bogie_A`, `Bogie_B` | Giran sobre su eje vertical para seguir las curvas (`A` es el lado +X). Origen en el pivote: centrado y a la altura de los ejes |
| `Eje_A1`, `Eje_A2`, `Eje_B1`, `Eje_B2` | **Hijos de su bogie**. Giran sobre su propio eje transversal según la velocidad. Origen en el centro del eje |
| `Pantografo_A`, `Pantografo_B` | Suben y bajan (solo en trenes eléctricos). Origen en el centro de su base |

Si un tren tiene más bogies o ejes, se siguen numerando igual (`Bogie_C`, `Eje_C1`…). Un tren que no tenga alguna de estas piezas simplemente no la incluye.

## Presupuesto

- Modelo base: unos **40 000 triángulos** por vehículo como máximo, con una textura de librea de 4096 × 4096.
- Cuando haya muchos trenes en pantalla se añadirán niveles de detalle (LOD), con el sufijo `_LOD1`, `_LOD2`…

## Datos técnicos

Cada tren tiene además su ficha de datos en `datos/locomotoras/<id>.json` (potencia, esfuerzo de arranque, velocidad máxima, masa, distancia entre pivotes, radio de rueda, ruta del modelo y precios del juego). El campo `modelo` apunta al `.glb`.

## Ficha de referencia

Cada tren tiene un `FICHA.md` junto a su script con:

- medidas oficiales y sus fuentes;
- planos o alzados usados, con qué medida se escalaron y cómo se comprobó la escala;
- fotos de referencia (enlaces, no copias);
- qué se ha medido en las fotos y cómo;
- lo que falta por mejorar.

Cómo buscar esos planos y pasarlos a metros: skill [`planos-trenes`](../.claude/skills/planos-trenes/SKILL.md).
