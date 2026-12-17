---
name: planos-trenes
description: Busca planos, alzados y medidas oficiales de un tren real y los convierte en medidas a escala para su modelo 3D. Úsala siempre que haya que crear o mejorar el modelo de un tren de este proyecto (“haz el modelo de la 253”, “mejora el frontal de la 252”, “añade el Talgo Avril”), antes de escribir o tocar su script de Blender, y cuando pregunten dónde encontrar planos, alzados o dibujos acotados de un tren.
---

# Planos y medidas para los modelos de trenes

Cada modelo sale de un script de Blender (`herramientas/blender/<tren>/build_<tren>.py`) y debe cumplir [el contrato de modelos](../../../docs/contrato_modelos.md). Esta skill cubre el paso anterior: reunir las medidas y los dibujos que hacen falta para que el modelo sea fiel, y dejarlos anotados en la `FICHA.md` del tren.

El catálogo de fuentes, con lo que se ha comprobado de cada una, está en [fuentes.md](fuentes.md). Léelo antes de buscar.

## 1. Identifica el vehículo

Antes de buscar, fija qué se va a modelar: serie y subserie (p. ej. 252 de ancho ibérico o estándar), fabricante, versión, librea y, si es posible, una unidad concreta. Así no se mezclan dibujos o fotos de otra variante.

## 2. Reúne las medidas oficiales

Hacen falta como mínimo: la longitud entre topes, la anchura y la altura de la caja, la distancia entre pivotes de bogie, el empate de bogie, el diámetro de rueda y el ancho de vía. Apunta de dónde sale cada dato. Los datos sin fuente se marcan como «supuesto».

Por orden de preferencia, salen de la ficha o el catálogo del fabricante, de Wikipedia (compara la versión en español con la inglesa y la alemana) y de las publicaciones técnicas (Vía Libre, el anuario de la FFE). Si dos fuentes no coinciden, anota las dos.

## 3. Busca un dibujo a escala

Sigue este orden y para en cuanto tengas un buen alzado:

1. **Ficha de referencia del fabricante en PDF.** Es lo mejor: muchas traen el alzado lateral y el frontal **en vectorial**, a la misma escala. Busca «<fabricante> <modelo o cliente> data sheet / reference sheet / Datenblatt pdf» y el enlace «Download data sheet» de la página de referencias del fabricante. Stadler lo hace de forma sistemática (ver [fuentes.md](fuentes.md)).
2. **Las referencias de los artículos de Wikipedia** del tren. A veces citan alzados, como el de la 252 en wefer.com.
3. **Los alzados antiguos de wefer.com.** Se quitaron al renovar la web en 2020, pero siguen en el Internet Archive. Este entorno en la nube no llega a `web.archive.org`. Pide al usuario que descargue la imagen desde su navegador y la deje en la carpeta de referencias del tren (paso 6).
4. **Artículos de Vía Libre y presentaciones técnicas en PDF** (ver [fuentes.md](fuentes.md)). Traen alzados acotados escaneados y, a veces, el bogie, el techo y los bajos con la leyenda de cada pieza. Sirven sobre todo para el frontal completo, los bogies y los equipos, que los alzados pequeños no dejan leer. En la 252, por ejemplo, aclararon que el freno es de zapatas y no de disco.
5. **Trenes históricos:** los planos de fábrica del Archivo Histórico Ferroviario (FFE). Solo el catálogo está en línea y los planos se piden al archivo.
6. **Si no hay ningún dibujo:** fotos casi perpendiculares (lateral, frontal y techo) de Wikimedia Commons, escaladas con las medidas oficiales. Es lo que se hizo con la 252.

## 4. Pasa el dibujo a metros

Si el alzado está en un PDF vectorial, usa `herramientas/referencias/alzado_pdf.py`. Necesita PyMuPDF (`pip install pymupdf`). No hace falta Blender.

```bash
# 1. Qué vistas hay en la página (crea vistas_p2.png con cada una numerada)
python herramientas/referencias/alzado_pdf.py vistas ficha.pdf --pagina 2 --salida <carpeta>

# 2. Perfil del lateral, escalado con la longitud entre topes
python herramientas/referencias/alzado_pdf.py perfil ficha.pdf --pagina 2 --vista 1 \
    --medida 20.38 --salida <carpeta> --nombre lateral

# 3. Frontal con la MISMA escala que imprime el paso 2 y el suelo del lateral
python herramientas/referencias/alzado_pdf.py perfil ficha.pdf --pagina 2 --vista 2 \
    --escala <m/pt> --suelo <y del lateral> --por alto --salida <carpeta> --nombre frontal
```

Cada `perfil` guarda tres ficheros:

- un `.csv` con el contorno exterior: en el lateral, la altura superior e inferior cada 5 cm a lo largo; en el frontal, el ancho a cada altura;
- un `.svg` con la vista recortada;
- un `_rejilla.png` con una rejilla métrica cada 0,5 m, para medir puertas, ventanas, rejillas, faros, pantógrafos y bogies.

**Comprueba siempre la escala** con al menos dos medidas independientes de la escalada: anchura, altura, diámetro de rueda o distancia entre pivotes. Si alguna se desvía más de un 2 %, revísalo así:

- La caja de la vista puede incluir piezas que sobresalen de los topes, como el enganche, las mangueras o el quitapiedras. Recorta con `--caja x0,y0,x1,y1`, o mide en la rejilla una distancia conocida y corrige la escala: escala nueva = escala × (medida real ÷ medida leída).
- Z = 0 es el borde inferior de la vista. Comprueba en la rejilla que coincide con la base de las ruedas. Si el dibujo trae carriles o una línea de suelo, pasa su `y` con `--suelo`.
- El dibujo puede ser de otra variante: otro ancho de vía, la versión diésel o la de otro cliente. Compáralo con las fotos.

Si el alzado es una imagen (GIF, JPG o un PDF escaneado), mide sobre la imagen con la misma lógica: escala = medida conocida ÷ píxeles, y compruébala con una segunda medida.

- Muchos alzados traen cotas en mm. Úsalas: escala con la mayor (la longitud entre topes) y comprueba con las demás (pivotes, empate, alturas).
- Para leer coordenadas, amplía zonas de la imagen con una rejilla de píxeles cada 10 px. Apunta tres referencias en píxeles: la cabeza de carril, el centro del vehículo y el eje del frontal.
- Una imagen de unos 1000 px da ±2 cm. Mide las líneas que se ven claras y no fuerces detalles que no se distinguen.

## 5. Lleva las medidas al script de Blender y compara con el plano

- Convierte los perfiles en tablas del script, como `LEAN_Z` y `LEAN_L` del frontal de la 252: de 10 a 20 puntos bien elegidos, no el CSV entero.
- Pasa las posiciones al sistema del contrato: +X hacia la cabina A, origen a media distancia entre pivotes y Z = 0 en la cabeza de carril. El CSV trae `x_centrado_m`, medido desde el centro de la vista. Si los topes son simétricos, coincide con el origen del contrato. Usa `--invertir` si la cabina A está a la izquierda del dibujo.
- Los detalles (puertas, ventanillas, rejillas, faros) se miden en la rejilla y se anotan en metros en la ficha. Si la librea es un shader, que tome las medidas del script, para no tener dos copias.
- **Superpón el modelo al plano** antes y después de cada cambio. `herramientas/referencias/comparar_alzado.py` renderiza el `.glb` en ortográfica, exactamente a la escala del plano, y pinta su silueta en rojo bajo las líneas del dibujo. Funciona con Blender 4.2 y Cycles en CPU, sin tarjeta gráfica:

```bash
blender -b --python herramientas/referencias/comparar_alzado.py -- modelo.glb plano.png comparacion.png \
    --vista lateral --escala <m/px> --origen <px del centro>,<px de la cabeza de carril> --zoom 4 \
    --recorte x0,y0,x1,y1
```

  Si el rojo asoma fuera de las líneas, al modelo le sobra; si una línea queda fuera del rojo, le falta. Repite con `--vista frontal` (origen en el eje de la vía) y `--vista planta`.

## 6. Anota y guarda

- Guarda los PDF y las imágenes descargadas, lo que genera `alzado_pdf.py` y las comparaciones en `herramientas/blender/<tren>/referencias/`. Esa carpeta está en `.gitignore`: **no se suben copias** de dibujos o fotos con derechos de autor. Las medidas sacadas de ellos sí van en la ficha y en el script.
- En `FICHA.md`, añade una sección «Planos» con el enlace al documento, la página y la vista, la medida con la que se escaló, las comprobaciones hechas y lo que no cuadró. Añade también las medidas a la tabla y los enlaces nuevos a «Fotos de referencia».
- Si encuentras una fuente nueva o una que ha dejado de funcionar, actualiza [fuentes.md](fuentes.md).

## Lo que no hay que hacer

- Inventar medidas sin marcarlas como supuestas.
- Escalar con una sola medida sin comprobarla con otra.
- Subir al repositorio los PDF, las imágenes o los SVG de terceros.
- Usar dibujos de webs de pago (como the-blueprints.com): no tienen trenes españoles y sus condiciones prohíben reutilizarlos.
