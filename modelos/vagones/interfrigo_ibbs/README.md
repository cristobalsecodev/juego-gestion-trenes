# Frigorífico Ibbs (Interfrigo)

Vagón blanco de dos ejes para fruta y otras mercancías que se estropean, de los que Interfrigo movía por toda Europa. Se enfría con hielo, que se echa por las trampillas del techo. Está hecho con scripts de Blender, a escala real y en metros.

![Tres cuartos](renders/tres_cuartos.jpg)

![Con la puerta abierta y cargado de fruta](renders/puerta_cargado.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Interfrigo_Ibbs_LOD0.glb` | 23 066 | Primeros planos. Trae las animaciones |
| `Interfrigo_Ibbs_LOD1.glb` | 8 456 | Uso general |
| `Interfrigo_Ibbs_LOD2.glb` | 1 666 | Vista lejana |

Lleno de [fruta en palés](../../cargas/fruta/README.md) suma, como mucho, 32 910, 11 320 y 2 118.
## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md): `Caja`, `Detalles`, `Eje_1`, `Eje_2`, `Carga` y las puertas.

- `Puertas_izq_1` y `Puertas_der_1`: una por costado. Primero salen 19 cm y luego corren.
- `Carga` es un nodo vacío a la altura del piso, 1,30 m. Caben tres grupos de palés, en los sitios que dice `huecos_carga_m` en la ficha.
- Animaciones de LOD0: `Ruedas_avance` (una vuelta, en bucle) y la de abrir cada puerta.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 14,02 m | Norma UIC 571-3 |
| Entre ejes | 8,00 m | Norma UIC 571-3 |
| Por dentro | 10,50 × 2,57 m | Norma UIC 571-3 |
| Puerta | 2,70 × 1,90 m | Norma UIC 571-3 |
| Tara | 15,5 t | La máxima de la norma |
| Carga máxima | 24,5 t | Supuesta: lo que falta hasta 20 t por eje |
| Velocidad, alturas, techo y trampillas | — | Supuestos |

Fuentes: [Kühlwagen, en la Wikipedia alemana](https://de.wikipedia.org/wiki/K%C3%BChlwagen_(Eisenbahn)), que recoge la norma, y la [ficha del modelo de Märklin](https://www.maerklin.de/de/produkte/details/article/47323).

## Volver a generarlo

Hace falta lo mismo que para la [MMC3](../renfe_mmc3/README.md), con la que comparte código.

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral puerta@cargado
```

## Pendiente

- Las trampillas del hielo no se abren.
- El número y los rótulos pequeños son de relleno.
- No se ha probado en Unity.
