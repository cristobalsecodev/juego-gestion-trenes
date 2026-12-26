# Molde común de locomotoras

Las locomotoras europeas comparten este código. Cada una pone en su `fuente/modelo.py` las medidas, los colores, los rótulos y las piezas que solo tiene ella; el resto sale de aquí. Las locomotoras de Renfe son anteriores y llevan sus scripts completos en su carpeta.

| Archivo | Qué hace |
|---|---|
| `maquina.py` | Monta la locomotora: caja con sus huecos, frente, cabinas, bogies, niveles de detalle, animaciones, ficha, verificación y renders |
| `hoja.py` | Pinta la hoja de texturas: costados, techo, frentes, rótulos, suciedad y relieve |
| `piezas.py` | Piezas de caja y techo: topes, enganche, mangas, faros, puertas, asideros, lamas, limpiaparabrisas, aisladores |
| `bogies.py` | Piezas de bogie: largueros, muelles, ballestas, cajas de grasa, areneros, zapatas, motores y ruedas de radios |
| `pantografos.py` | Pantógrafos de rombo y de un solo brazo, con su animación. Desplegados tocan el hilo a 5,30 m |
| `vapor.py` | Ruedas de radios con su manivela, bielas acanaladas y distribución Walschaerts, resuelta con sus articulaciones en toda la vuelta |

## El frente

El frente es una superficie: `fondo(x, z)` dice cuánto se retrasa cada punto respecto al plano más avanzado. Con esa función se hacen los frentes planos, los redondeados y los de varias caras. Las lunas se recortan sobre ella, y así siguen su curva.

## Medidas

Las distancias `d` se cuentan desde el plano de topes delantero. Lo demás sigue el [contrato de modelos](../../../docs/contrato_modelos.md): metros, Z hacia arriba, cabina 1 hacia −Y y origen a media distancia entre los pivotes.
