# Renfe serie 253 (253-094-7)

Locomotora eléctrica de mercancías, la TRAXX de Bombardier para corriente continua. Renfe recibió cien entre 2008 y 2011. Cuatro ejes, 87 t y 5400 kW. Es la 253-094-7 con la decoración blanca, gris y morada de Renfe Mercancías, como estaba en 2013. Está hecha desde cero con scripts de Blender, a escala real y en metros.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

![Costado](renders/lateral.jpg)

Más vistas en [`renders/`](renders).

## Archivos

| Archivo | Triángulos | Para qué |
|---|---|---|
| `Renfe_253_LOD0.glb` | 89 476 | Primeros planos. Trae las animaciones |
| `Renfe_253_LOD1.glb` | 35 380 | Uso general |
| `Renfe_253_LOD2.glb` | 6 896 | Vista lejana |
| `fuente/Renfe_253.blend` | — | Los tres niveles, en colecciones, con las texturas dentro |

Texturas de LOD0: color y normales de 4096 px, rugosidad y metal de 2048 px. LOD1 usa la mitad y LOD2 la cuarta parte.

## Piezas

Sigue el [contrato de modelos](../../../docs/contrato_modelos.md). Además lleva `Cristales`, como la 252.

- Cada pantógrafo se articula: `brazo_inferior` → `brazo_superior` → `mesilla`. El 1 viene plegado y el 2 levantado, con el frotador a 5,40 m del carril.
- Animaciones de LOD0: `Ruedas_avance` (una vuelta, en bucle), `Pantografo_1_subir` y `Pantografo_2_subir`.
- No lleva espejos: la real usa cámaras, que son los botones blancos junto a las puertas.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 18,90 m | Renfe, y rotulada en la locomotora |
| Entre pivotes de bogie | 10,44 m | Rotulada en la locomotora. La web de Renfe da 10,39 |
| Empate de bogie y diámetro de rueda | 2,60 m y 1250 mm | Renfe |
| Anchura de la caja | 2,977 m | Renfe |
| Altura con los pantógrafos plegados | 4,28 m | Renfe: 4,27 m |
| Perfil del testero, puerta, ventanilla, estribos, topes, quitanieves y rejillas del techo | — | Plano de Akiem de la E 483 |
| Anchura del frente, techo, rótulos y equipos bajo la caja | — | Medidos en una foto de la 253-094 |

La E 483 es la versión italiana de la misma locomotora. Su plano solo enseña un extremo, y se ha comprobado su escala con la rueda y los topes. Para lo demás se ha calculado desde dónde se hizo la foto, con las piezas del plano como referencia; el error es de unos 6 cm de media, y mayor en el techo.

Fuentes: [Renfe](https://renfeofamerica.com/es/es/renfe-world-wide/flota-de-trenes/mercancias-s253), [Akiem E 483](https://www.akiem.com/wp-content/uploads/2018/07/E-483-EN-1.pdf) y [Akiem BR 186](https://www.akiem.com/wp-content/uploads/2018/07/BR-186-EN-1.pdf). Fotos de referencia (solo enlaces): la 253-094 en el [archivo de FUNET](https://www.nic.funet.fi/index/pics/railways/Spain/locomotives/index.html), y la 007, la 024 y la 077 en [Trenes y tiempos](http://trenesytiempos.blogspot.com/2020_06_17_archive.html).

## Volver a generarlo

Con Python y los paquetes `bpy`, `numpy`, `scipy`, `opencv-python` y `Pillow` (probado con Blender 5.3.1 y las fuentes Liberation en Linux):

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral techo bogie morro
```

Todo sale en `fuente/salida/`. Los pantógrafos y la exportación son los del `modelo.py` de la [269](../renfe_269/README.md), con el brazo superior más corto. Los colores están en la tabla `PAL` de `texturas.py`.

## Pendiente

- El equipo del techo entre pantógrafos está aproximado: casi no se ve en las fotos.
- Los aparatos bajo la caja salen de una foto de un costado, y el otro se ha hecho igual.
- El pantógrafo es el de la 269 adaptado, no el Stemmann que lleva la real.
- Los rótulos «renfe» y «Mercancías» usan letras parecidas, no las originales. Los recuadros más pequeños del bastidor son aproximados.
- El interior de cabina que se ve desde fuera es sencillo. La vista del maquinista usa [su propia cabina](../../cabinas/README.md).
- No se ha probado en Unity.
