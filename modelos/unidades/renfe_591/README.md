# Ferrobús, serie 591

El tren de las líneas secundarias españolas desde los años sesenta: dos coches cortos de dos ejes, con motores de autobús. Este es el 591-528-5, de la subserie 400/500, en crema y granate. Está hecho con scripts de Blender, a escala real y en metros.

![Los dos coches](renders/tren.jpg)

![Vista lateral](renders/unidad.jpg)

![El morro](renders/morro.jpg)

![Con las puertas abiertas](renders/puertas_abiertas.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos (Mc / Rc) | Para qué |
|---|---|---|
| `Renfe_591_Mc_LOD0.glb` y `Renfe_591_Rc_LOD0.glb` | 32 915 / 31 979 | Primeros planos. Traen las animaciones |
| `Renfe_591_Mc_LOD1.glb` y `Renfe_591_Rc_LOD1.glb` | 15 839 / 15 199 | Uso general |
| `Renfe_591_Mc_LOD2.glb` y `Renfe_591_Rc_LOD2.glb` | 2 361 / 2 177 | Vista lejana. Puertas fijas y cristales opacos |
| `fuente/Renfe_591_Mc.blend` y `fuente/Renfe_591_Rc.blend` | — | Los tres niveles, con las texturas dentro |

## Cómo se monta

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md), como unidad de tren. La [ficha](../../../datos/unidades/renfe_591.json) dice el orden.

- `Mc` es el coche motor y `Rc`, el remolque con cabina. El Rc va **girado 180°** en la cola, y los dos se unen por su `Enganche_2`. El tren mide 27,5 m.
- Por el lado de la cabina lleva topes y gancho, como un vagón: `Enganche_1` está en el plano de los topes.
- **No tiene bogies.** `Eje_1` y `Eje_2` cuelgan directamente del coche y, en la ficha, `distancia_ejes_m` sustituye a la distancia entre pivotes.
- Piezas: `Caja`, `Detalles`, `Cristales`, `Eje_1`, `Eje_2` y cuatro puertas, `Puertas_izq_1`, `Puertas_izq_2`, `Puertas_der_1` y `Puertas_der_2`.
- Las puertas son de fuelle. Cada una tiene la clave de forma `Plegada`: 0 es cerrada y 1, recogida contra las jambas.
- Animaciones de LOD0: `Ruedas_avance` (una vuelta, en bucle) y una por puerta, `Puertas_izq_1_abrir`…, que mueve `Plegada`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Caja de cada coche | 12,75 m | Plano acotado |
| De los topes al plano de enganche | 13,75 m | Plano acotado |
| Entre ejes | 6,00 m | Plano acotado |
| Altura del techo | 3,30 m, sin los respiraderos | Plano acotado |
| Entre los dos coches | 0,80 m | Plano acotado |
| Radio de rueda | 0,45 m | Publicado |
| Masa y plazas | Mc: 21 t y 56. Rc: 11 t y 55 | Publicadas |
| Potencia y velocidad | Dos motores de 150 CV y 90 km/h | Publicadas |
| Anchura | 3,00 m | Medida en la planta del plano |
| Ventanas, puertas, molduras y faros | — | Medidos en el plano y las fotos |
| Interior y bajos | — | Aproximados |
| Esfuerzo de arranque | 40 kN | Supuesto |

Fuente: [página del ferrobús 591 en wefer.com](http://www.wefer.com/k591.htm), con el plano acotado y las fotos.

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos tren morro puertas@abierta
```

El montaje viene de la MMC3; los marcos de las ventanas y el perfil del techo, de los coches de la serie 8000.

## Pendiente

- Los dos coches llevan el número 591-528-5, porque no se ha encontrado el del remolque. Los rótulos pequeños son de relleno.
- Solo está la decoración crema y granate.
- Los faros no se encienden.
- El interior tiene once filas de asientos, así que las plazas no salen exactas.
- No se ha probado en Unity.
