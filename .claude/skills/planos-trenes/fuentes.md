# Fuentes de planos y medidas de trenes

Comprobado el 17 de diciembre de 2026 desde un entorno en la nube. Cuando una fuente cambie, actualiza su entrada y la fecha.

## Lo mejor: fichas de fabricante con alzado vectorial

Algunos fabricantes publican fichas en PDF con el alzado lateral y el frontal dibujados en vectorial y a la misma escala. Con `herramientas/referencias/alzado_pdf.py` se pasan a metros con mucha precisión. No suelen traer cotas, así que se escalan con una medida oficial.

| Fabricante | Qué publica | Comprobado |
|---|---|---|
| **Stadler** | Ficha de cada contrato («reference sheet») con alzado lateral y frontal vectorial. URL del tipo `stadlerrail.com/api/docs/x/<id>/<nombre>.pdf`, enlazada desde la página de cada referencia. | Sí: [Euro6000 de Renfe Mercancías](https://stadlerrail.com/api/docs/x/0ced7ec5e9/leuro6000renfe0323_en.pdf), [Eurolight de Adif (serie 335)](https://stadlerrail.com/api/docs/x/81ce45fefe/eurolight-adif-en.pdf) y [Euro6000 genérica](https://stadlerrail.com/api/docs/x/f3427350e8/euro6000-en.pdf). En la de Renfe, la escala sacada de 23 m de longitud da 3,02 m de anchura y ruedas de unos 1,25 m. Stadler fabrica para Renfe, FGC, Euskotren, Metro de Valencia y otros, así que conviene buscar la ficha de cada contrato. |
| **Siemens Mobility** | Fichas («datasheet») con tablas de medidas. El [Velaro E (AVE serie 103)](https://assets.new.siemens.com/siemens/assets/api/uuid:b546889f-1ed4-41ff-8042-cc4af5bba79c/siemens-mobility-velaro-e-datasheet-en.pdf) trae un esquema lateral pequeño del tren completo con la posición de bogies y equipos. | Las fichas del Vectron solo traen medidas y vistas en perspectiva. |
| **CAF** | [Catálogo de locomotoras Bitrac](https://admin.cafmobility.com/uploads/caf_locomotoras_catalogo_5ae5b29f1d.pdf): ficha técnica con longitud, altura, empate y diámetro de rueda. | Sin alzado. |
| **Alstom, Talgo** | Notas de prensa y folletos. | No se encontró ningún alzado a escala. |

Para buscar más fichas, prueba «<fabricante> <modelo> <cliente> data sheet pdf», «reference sheet», «Datenblatt» y «ficha técnica pdf».

## Alzados de aficionados

- **wefer.com** (Marçal Guardiola, desde 1997). Tenía alzados lateral, frontal y de planta de series de Renfe en `www.wefer.com/imatges/renfe/<serie>-NN.gif`. Por ejemplo, el de la 252 es `252-07.gif`, y Wikipedia en inglés lo cita como «top, side and front elevations». La web se renovó en 2020 y esas imágenes ya no están: hoy solo hay fotos y texto. El Internet Archive guarda una copia de `252-07.gif` del 10 de abril de 2023:
  `http://web.archive.org/web/20230410104314/https://www.wefer.com/imatges/renfe/252-07.gif`
  **Desde el entorno en la nube no se llega a web.archive.org**, así que hay que pedir al usuario que la descargue desde su navegador. Para ver qué otras series hay archivadas, busca `wefer.com/imatges/renfe/` en el Internet Archive. La web tiene copyright del autor: úsalas solo como referencia.
  Comprobado con la 252: es un GIF de 1100 × 464 px con el lateral, la planta y medio frontal, con cotas en mm (longitud, pivotes, empate, altura, bajo de caja, topes). La escala cuadra con las cotas oficiales con menos de un 1 % de diferencia. La ficha de la 252 explica cómo se midió.
- **Referencias de Wikipedia:** revisa las notas del artículo de cada serie, que a veces enlazan alzados.

## Revistas y presentaciones técnicas

- **Vía Libre** (revista de la Fundación de los Ferrocarriles Españoles). Sus artículos de material motor están en PDF abierto en `www.vialibre-ffe.com/pdf/<id>_<titulo>.pdf`. Traen alzados acotados escaneados, una tabla de características y, a veces, vistas laterales en color de cada librea. Ejemplo: [«Locomotora 252», enero de 2005](https://www.vialibre-ffe.com/pdf/5934_Locomotora_252.pdf). En la página 92 tiene un alzado lateral y un **frontal completo acotado**, y en la 93 las características (rueda nueva y gastada, masas, enganche, freno). Busca «vialibre-ffe.com pdf <serie>». Tiene copyright: úsalo solo como referencia.
- **Presentaciones técnicas de ingenieros ferroviarios.** Por ejemplo, la del Grup Ferroviari de Enginyers Industrials de Catalunya (`www.eic.cat/gfe/docs/<n>.pdf`). La [de la serie 252](https://www.eic.cat/gfe/docs/21807.pdf), de Renfe, tiene en color la planta del techo, el bogie en alzado y planta con la leyenda de piezas, la disposición de equipos bajo la caja y un esquema del frontal con cada conexión. Con PyMuPDF se extraen las imágenes a su resolución original. Tiene copyright: úsala solo como referencia.
- **Hojas de despiece de fabricantes de modelismo** (Arnold, Electrotren): sirven para entender la forma de las piezas, pero no tienen escala fiable.

## Archivos históricos (trenes antiguos)

- **Archivo Histórico Ferroviario** de la Fundación de los Ferrocarriles Españoles (catálogo en `archivo.docutren.com`). Tiene planos de fábrica, por ejemplo de [MACOSA para la serie 274](https://archivo.docutren.com/index.php/planos-de-macosa-para-la-construccion-de-locomotoras-electricas-de-la-serie-274-de-renfe-ex-7400-norte-2), [documentación técnica de la M-4000](https://archivo.docutren.com/index.php/documentacion-tecnica-sobre-las-locomotoras-de-las-serie-m-4000-de-renfe) y planos de locomotoras de vapor de La Maquinista. Solo el catálogo está en línea: los planos se piden al archivo. Rechaza el acceso automático, así que solo se abre desde un navegador.
- **Deutsches Museum** (catálogo digital) y **Science Museum Group**: dibujos de locomotoras de vapor del siglo XIX, algunos con licencia CC BY-SA.

## Fotos de referencia

- **Wikimedia Commons:** las categorías por serie (p. ej. `Category:Renfe_Class_252`) traen fotos laterales, frontales y de techo con licencia libre. La API exige una cabecera `User-Agent` y limita las peticiones (responde 429 si se hacen muchas seguidas). Desde la nube bloquea a menudo tanto la API como `upload.wikimedia.org`: deja unos 30 s entre peticiones y cuenta con bajar pocas fotos. Sus categorías de dibujos (`Category:Drawings_and_diagrams_of_locomotives`) son casi todo vapor antiguo.
- **RailPictures.net, Trainpix, trenvista.net:** buenas fotos para mirar y medir, pero con derechos de autor. Enlázalas, no las copies.

## Datos técnicos

- Wikipedia (es, en y de), las fichas de fabricante de arriba, el anuario de Vía Libre (`vialibre-ffe.com`) y [listadotren.es](https://listadotren.es/) (fichas de todas las series españolas; rechaza el acceso automático).

## Descartadas

- **the-blueprints.com:** no tiene trenes españoles (la búsqueda «renfe» no da resultados), cobra por el tamaño completo y sus condiciones prohíben reutilizar los dibujos.

## Sin comprobar

- **Diseños registrados en la EUIPO** (eSearch Designs, clase de Locarno 12-03, locomotoras y material rodante): los registros de diseño de trenes suelen traer vistas ortogonales del vehículo, sin cotas.
