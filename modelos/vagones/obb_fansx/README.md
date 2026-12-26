# Tolva basculante Fans-x (ÖBB)

Vagón de bogies para mineral de hierro de Rail Cargo Austria. No se vacía por abajo: la cuba entera se vuelca hacia un lado y ese costado se abre. Hace pareja con las locomotoras austriacas y va de la mina a los altos hornos. Está hecho con scripts de Blender, a escala real y en metros.

![Tres cuartos](renders/tres_cuartos.jpg)

![Volcada](renders/vuelco.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `OBB_Fansx_LOD0.glb` | 31 300 | Primeros planos. Trae las animaciones |
| `OBB_Fansx_LOD1.glb` | 11 236 | Uso general |
| `OBB_Fansx_LOD2.glb` | 3 168 | Vista lejana |

Los números cuentan el mineral.
## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md): `Caja`, `Detalles`, `Bogie_1`, `Bogie_2`, `Eje_1` a `Eje_4` y `Carga`. Además:

- `Costado` es el lado que se abre y `Bielas`, las que lo guían. Vuelca hacia la **derecha**, mirando hacia el extremo 1.
- `Carga` es el montón de mineral. Se puede ocultar, o bajar con su escala vertical.
- Animaciones de LOD0: `Ruedas_avance` (una vuelta, en bucle), `Caja_abrir`, que mueve las tres piezas a la vez.
- Volcada llega a 2,70 m del eje: por ese lado hace falta sitio.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 11,94 m | Ficha de Rail Cargo |
| Entre pivotes / empate de bogie | 6,30 m / 1,80 m | Ficha de Rail Cargo |
| Alto / ancho | 3,63 m / 3,03 m | Ficha de Rail Cargo |
| Tara / carga máxima | 26 t / 64 t | Ficha de Rail Cargo, línea D4 |
| Volumen | 40 m³ | Ficha de Rail Cargo. En el modelo caben 39,4 a ras |
| Cuba, nervios, barandillas y mecanismo | — | Medidos en el plano de la ficha |
| Velocidad máxima | 100 km/h | Supuesta: la ficha no la da |

Fuente: [ficha del Fans-x 6769](https://www.railcargo.com/sl/dam/jcr:ea575646-4554-4147-a64d-68011b1cd945/fansx-6769.pdf).

## Volver a generarlo

Hace falta lo mismo que para la [MMC3](../renfe_mmc3/README.md), con la que comparte código.

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral vuelco@volcado
```

## Pendiente

- El mineral desaparece al volcar; no se ve caer.
- El logotipo y los rótulos pequeños son inventados.
- No se ha probado en Unity.
