"""Saca medidas a escala real de los dibujos vectoriales de un PDF (fichas de fabricante).

Muchas fichas de fabricante (Stadler, Siemens, Alstom…) traen el alzado lateral y el
frontal del vehículo dibujados con trazos vectoriales, no como foto. Este script lee esos
trazos, separa cada vista y, con una medida conocida (la longitud entre topes, por
ejemplo), los pasa a metros.

Requisitos: Python 3.9+ y PyMuPDF (`pip install pymupdf`). No necesita Blender.

Uso:
  python alzado_pdf.py vistas  FICHA.pdf [--pagina N] [--salida DIR]
      Lista los grupos de trazos (vistas) de la página con su caja en puntos PDF
      y guarda DIR/vistas_pN.png con cada vista recuadrada y numerada.

  python alzado_pdf.py perfil  FICHA.pdf --pagina N (--vista K | --caja x0,y0,x1,y1)
                               (--medida M | --escala E) [--por largo|alto]
                               [--paso 0.05] [--invertir] [--salida DIR] [--nombre X]
      --medida M  metros que mide la caja de la vista a lo ancho (p. ej. longitud
                  entre topes en el lateral, anchura de caja en el frontal).
      --escala E  metros por punto PDF (la que imprime otra vista de la misma lámina).
      --por largo (por defecto): para cada x, la altura del contorno superior e inferior.
      --por alto: para cada altura z, los extremos izquierdo y derecho (útil en el frontal).
      Z = 0 es el borde inferior de la vista (la base de las ruedas = cabeza de carril);
      --suelo Y lo cambia a la altura Y (en puntos PDF), p. ej. para alinear dos vistas.
      Guarda: X.csv (perfil), X.svg (la vista recortada, vectorial) y
      X_rejilla.png (la vista con una rejilla métrica cada 0,5 m para medir a ojo).
"""
import argparse
import csv
import math
import os
import sys

try:
    import pymupdf
except ImportError:  # versiones antiguas de PyMuPDF
    try:
        import fitz as pymupdf
    except ImportError:
        sys.exit('Falta PyMuPDF: instálalo con  pip install pymupdf')


# ------------------------------------------------------------------ trazos

def _tramo(a, b, sep):
    """Puntos de la recta a-b separados como mucho `sep` puntos PDF."""
    n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / sep))
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]


def puntos_de_trazo(path, sep=0.5, pasos_curva=12):
    """Puntos (x, y) a lo largo de un trazo: rectas y curvas de Bézier muestreadas cada `sep` pt."""
    pts = []
    for it in path['items']:
        op = it[0]
        if op == 'l':
            pts += _tramo((it[1].x, it[1].y), (it[2].x, it[2].y), sep)
        elif op == 'c':
            p0, p1, p2, p3 = it[1:5]
            curva = []
            for i in range(pasos_curva + 1):
                t = i / pasos_curva
                a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
                curva.append((a * p0.x + b * p1.x + c * p2.x + d * p3.x,
                              a * p0.y + b * p1.y + c * p2.y + d * p3.y))
            for u, v in zip(curva, curva[1:]):
                pts += _tramo(u, v, sep)
        elif op in ('re', 'qu'):
            if op == 're':
                r = it[1]
                esq = [(r.x0, r.y0), (r.x1, r.y0), (r.x1, r.y1), (r.x0, r.y1)]
            else:
                q = it[1]
                esq = [(q.ul.x, q.ul.y), (q.ur.x, q.ur.y), (q.lr.x, q.lr.y), (q.ll.x, q.ll.y)]
            for u, v in zip(esq, esq[1:] + esq[:1]):
                pts += _tramo(u, v, sep)
    return pts


def trazos_utiles(page):
    """Trazos de la página sin los fondos grandes (bandas de color, marcos de página)."""
    pw, ph = page.rect.width, page.rect.height
    out = []
    for p in page.get_drawings():
        r = p['rect']
        if r.width > 0.9 * pw or r.height > 0.9 * ph:
            continue
        relleno_sin_linea = p.get('fill') is not None and p.get('color') is None
        if relleno_sin_linea and r.width * r.height > 0.05 * pw * ph:
            continue
        out.append(p)
    return out


def agrupar(paths, page, hueco=3.0, celda=2.0):
    """Agrupa los trazos que se tocan (con un margen de `hueco` puntos) en vistas."""
    nx = int(page.rect.width / celda) + 2
    ny = int(page.rect.height / celda) + 2
    ocup = bytearray(nx * ny)
    for p in paths:
        r = p['rect']
        x0 = max(0, int((r.x0 - hueco) / celda)); x1 = min(nx - 1, int((r.x1 + hueco) / celda))
        y0 = max(0, int((r.y0 - hueco) / celda)); y1 = min(ny - 1, int((r.y1 + hueco) / celda))
        for j in range(y0, y1 + 1):
            ocup[j * nx + x0: j * nx + x1 + 1] = b'\x01' * (x1 - x0 + 1)
    etiqueta = [0] * (nx * ny)
    n = 0
    for start in range(nx * ny):
        if not ocup[start] or etiqueta[start]:
            continue
        n += 1
        pila = [start]
        etiqueta[start] = n
        while pila:
            k = pila.pop()
            j, i = divmod(k, nx)
            for v in (k - 1 if i > 0 else -1, k + 1 if i < nx - 1 else -1,
                      k - nx if j > 0 else -1, k + nx if j < ny - 1 else -1):
                if v >= 0 and ocup[v] and not etiqueta[v]:
                    etiqueta[v] = n
                    pila.append(v)
    grupos = {}
    for p in paths:
        r = p['rect']
        c = etiqueta[int((r.y0 + r.y1) / 2 / celda) * nx + int((r.x0 + r.x1) / 2 / celda)]
        grupos.setdefault(c, []).append(p)
    vistas = []
    for lista in grupos.values():
        caja = pymupdf.Rect(lista[0]['rect'])
        for p in lista[1:]:
            caja |= p['rect']
        vistas.append({'caja': caja, 'trazos': lista})
    vistas.sort(key=lambda v: -len(v['trazos']))
    return vistas


def tipo_probable(caja):
    prop = caja.width / max(caja.height, 1e-6)
    if prop > 2.5:
        return 'lateral o planta'
    if 0.4 < prop < 1.3:
        return 'frontal'
    return '?'


# ------------------------------------------------------------------ órdenes

def orden_vistas(a):
    doc = pymupdf.open(a.pdf)
    page = doc[a.pagina - 1]
    vistas = [v for v in agrupar(trazos_utiles(page), page) if len(v['trazos']) >= a.minimo]
    if not vistas:
        print('No hay dibujos vectoriales en esta página (puede que el alzado sea una imagen).')
        print('Imágenes de la página:', len(page.get_images()))
        return
    print(f'Página {a.pagina}: {page.rect.width:.0f} x {page.rect.height:.0f} pt')
    print(' n  trazos       x0      y0      x1      y1   ancho    alto  tipo')
    for i, v in enumerate(vistas, 1):
        c = v['caja']
        print(f'{i:2d} {len(v["trazos"]):7d} {c.x0:8.1f}{c.y0:8.1f}{c.x1:8.1f}{c.y1:8.1f}'
              f'{c.width:8.1f}{c.height:8.1f}  {tipo_probable(c)}')
    os.makedirs(a.salida, exist_ok=True)
    for i, v in enumerate(vistas, 1):
        page.draw_rect(v['caja'], color=(1, 0, 0), width=0.8)
        page.insert_text(v['caja'].tl + (0, -2), str(i), fontsize=9, color=(1, 0, 0))
    ruta = os.path.join(a.salida, f'vistas_p{a.pagina}.png')
    page.get_pixmap(dpi=110).save(ruta)
    print('Vista previa:', ruta)


def orden_perfil(a):
    doc = pymupdf.open(a.pdf)
    page = doc[a.pagina - 1]
    paths = trazos_utiles(page)
    if a.caja:
        caja = pymupdf.Rect(*[float(v) for v in a.caja.split(',')])
        dentro = [p for p in paths if caja.contains((p['rect'].tl + p['rect'].br) / 2)]
        if not dentro:
            sys.exit('No hay trazos dentro de esa caja.')
        caja = pymupdf.Rect(dentro[0]['rect'])
        for p in dentro[1:]:
            caja |= p['rect']
    else:
        vistas = [v for v in agrupar(paths, page) if len(v['trazos']) >= a.minimo]
        if not 1 <= a.vista <= len(vistas):
            sys.exit(f'La página tiene {len(vistas)} vistas; usa  vistas  para verlas.')
        dentro, caja = vistas[a.vista - 1]['trazos'], vistas[a.vista - 1]['caja']

    escala = a.escala if a.escala else a.medida / caja.width  # metros por punto
    print(f'Caja de la vista (pt): {caja.x0:.2f}, {caja.y0:.2f}, {caja.x1:.2f}, {caja.y1:.2f}')
    print(f'Escala: {escala:.6f} m/pt   ->   ancho {caja.width * escala:.3f} m, '
          f'alto {caja.height * escala:.3f} m')

    suelo = a.suelo if a.suelo is not None else caja.y1  # y (pt) de la cabeza de carril
    if a.suelo is not None:
        print(f'Z = 0 en y = {suelo:.2f} pt (borde inferior de la vista a {(suelo - caja.y1) * escala:+.3f} m)')

    def a_metros(x, y):
        xm = (x - caja.x0) * escala
        if a.invertir:
            xm = caja.width * escala - xm
        return xm, (suelo - y) * escala

    sep = a.paso / escala / 2
    pts = [a_metros(x, y) for p in dentro for (x, y) in puntos_de_trazo(p, sep)]
    ancho_m, alto_m = caja.width * escala, (suelo - caja.y0) * escala
    paso = a.paso
    filas = []
    if a.por == 'largo':
        n = int(ancho_m / paso) + 1
        sup, inf = [None] * n, [None] * n
        for x, z in pts:
            k = min(n - 1, max(0, int(round(x / paso))))
            sup[k] = z if sup[k] is None else max(sup[k], z)
            inf[k] = z if inf[k] is None else min(inf[k], z)
        for k in range(n):
            if sup[k] is not None:
                x = k * paso
                filas.append((round(x, 4), round(x - ancho_m / 2, 4), round(sup[k], 4), round(inf[k], 4)))
        cab = ('x_m', 'x_centrado_m', 'z_superior_m', 'z_inferior_m')
    else:
        n = int(alto_m / paso) + 1
        izq, der = [None] * n, [None] * n
        for x, z in pts:
            k = min(n - 1, max(0, int(round(z / paso))))
            izq[k] = x if izq[k] is None else min(izq[k], x)
            der[k] = x if der[k] is None else max(der[k], x)
        for k in range(n):
            if izq[k] is not None:
                filas.append((round(k * paso, 4), round(izq[k] - ancho_m / 2, 4), round(der[k] - ancho_m / 2, 4)))
        cab = ('z_m', 'y_izquierda_m', 'y_derecha_m')

    os.makedirs(a.salida, exist_ok=True)
    base = os.path.join(a.salida, a.nombre)
    with open(base + '.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(cab)
        w.writerows(filas)

    # Vista recortada en vectorial y con rejilla métrica.
    margen = 0.3 / escala
    clip = pymupdf.Rect(caja.x0 - margen, caja.y0 - margen, caja.x1 + margen, caja.y1 + margen) & page.rect
    for con_rejilla in (False, True):
        nuevo = pymupdf.open()
        hoja = nuevo.new_page(width=clip.width, height=clip.height)
        hoja.show_pdf_page(hoja.rect, doc, a.pagina - 1, clip=clip)
        if con_rejilla:
            ox, oy = caja.x0 - clip.x0, suelo - clip.y0  # origen (borde izq., Z=0)
            paso_r = 0.5
            for i in range(int(ancho_m / paso_r) + 1):
                x = ox + i * paso_r / escala
                gruesa = i % 2 == 0
                hoja.draw_line((x, 0), (x, clip.height), color=(1, 0, 0) if gruesa else (1, .6, .6),
                               width=0.25 if gruesa else 0.12)
                if gruesa and i % 4 == 0:
                    etiqueta = ancho_m - i * paso_r if a.invertir else i * paso_r
                    hoja.insert_text((x + 0.5, clip.height - 1), f'{etiqueta:g}', fontsize=3, color=(1, 0, 0))
            for j in range(int(alto_m / paso_r) + 1):
                y = oy - j * paso_r / escala
                gruesa = j % 2 == 0
                hoja.draw_line((0, y), (clip.width, y), color=(0, 0, 1) if gruesa else (.6, .6, 1),
                               width=0.25 if gruesa else 0.12)
                if gruesa:
                    hoja.insert_text((0.5, y - 0.5), f'{j * paso_r:g}', fontsize=3, color=(0, 0, 1))
            dpi = max(150, min(1200, int(2400 / (clip.width / 72))))
            hoja.get_pixmap(dpi=dpi).save(base + '_rejilla.png')
        else:
            with open(base + '.svg', 'w', encoding='utf-8') as f:
                f.write(hoja.get_svg_image(text_as_path=True))
    print(f'Guardado: {base}.csv ({len(filas)} filas), {base}.svg, {base}_rejilla.png')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='orden', required=True)
    v = sub.add_parser('vistas')
    v.add_argument('pdf')
    v.add_argument('--pagina', type=int, default=1)
    v.add_argument('--minimo', type=int, default=30, help='trazos mínimos para contar como vista')
    v.add_argument('--salida', default='.')
    p = sub.add_parser('perfil')
    p.add_argument('pdf')
    p.add_argument('--pagina', type=int, default=1)
    p.add_argument('--vista', type=int, default=1)
    p.add_argument('--caja', help='x0,y0,x1,y1 en puntos PDF, en lugar de --vista')
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--medida', type=float, help='metros que mide la vista a lo ancho')
    g.add_argument('--escala', type=float, help='metros por punto PDF')
    p.add_argument('--por', choices=('largo', 'alto'), default='largo')
    p.add_argument('--paso', type=float, default=0.05, help='paso del perfil en metros')
    p.add_argument('--invertir', action='store_true', help='mide x desde el borde derecho')
    p.add_argument('--suelo', type=float, help='y en puntos PDF de la cabeza de carril (por defecto, '
                   'el borde inferior de la vista)')
    p.add_argument('--minimo', type=int, default=30)
    p.add_argument('--salida', default='.')
    p.add_argument('--nombre', default='perfil')
    a = ap.parse_args()
    if a.orden == 'vistas':
        orden_vistas(a)
    else:
        orden_perfil(a)


if __name__ == '__main__':
    main()
