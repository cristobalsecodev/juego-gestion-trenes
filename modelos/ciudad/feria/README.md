# Feria

Una feria entera: noria, tiovivo, montaña rusa, sillas voladoras, barco pirata, coches de choque, circo, casetas y la portada. Todo lo que gira en una feria, gira aquí.

![Noria, montaña rusa y circo](renders/grandes.jpg)

![Atracciones](renders/atracciones.jpg)

![Casetas](renders/casetas.jpg)

- El público entra por delante (+Z) y el suelo está en la altura 0.
- **Animaciones** (solo en el LOD0), que se repiten sin salto:
  - `Girar`: noria (40 s, con las cabinas siempre derechas), tiovivo (12 s, y los caballos suben y bajan) y sillas voladoras (6 s).
  - `Correr`: el tren de la montaña rusa da la vuelta entera, despacio al subir y deprisa al bajar.
  - `Balancear`: barco pirata (4 s).
- Las bombillas están en las piezas `Lampara` y `Luces`, con el material `M_Lampara`, apagadas: el juego las enciende.
- Las casetas miden 4,8 m de frente y se ponen en fila.

## Modelos

Los números son triángulos.

| Modelo | Qué es | Planta | Alto | LOD0 | LOD1 | LOD2 |
|---|---|---|---|---|---|---|
| `Barco_Pirata` | Barco pirata | 8,8 × 17,8 m | 9,7 m | 6 978 | 1 940 | 868 |
| `Caseta_Churros` | Churrería | 4,8 × 4,1 m | 3,6 m | 3 720 | 1 186 | 436 |
| `Caseta_Helados` | Puesto de helados | 4,8 × 4,1 m | 5,3 m | 3 502 | 1 054 | 396 |
| `Caseta_Tiro` | Caseta de tiro y premios | 4,8 × 4,1 m | 3,6 m | 11 258 | 1 630 | 966 |
| `Circo` | Carpa de circo | 43,2 × 43,8 m | 18,4 m | 6 792 | 3 550 | 1 356 |
| `Coches_Choque` | Coches de choque | 20,8 × 15,2 m | 5,8 m | 8 636 | 2 648 | 1 486 |
| `Montana_Rusa` | Montaña rusa | 51,4 × 30,6 m | 16,1 m | 23 640 | 5 516 | 1 460 |
| `Noria` | Noria gigante | 39,8 × 17,6 m | 40,7 m | 41 254 | 10 346 | 3 328 |
| `Portada_Feria` | Portada de la feria | 17,2 × 1,4 m | 9,8 m | 9 996 | 820 | 568 |
| `Sillas_Voladoras` | Sillas voladoras | 17,6 × 19,8 m | 11,7 m | 8 682 | 2 844 | 1 766 |
| `Tiovivo` | Tiovivo | 14,4 × 16,8 m | 7,5 m | 20 240 | 7 654 | 2 854 |

## Pendiente

- Los coches de choque están quietos.
- No hay gente montada: el juego puede poner las figuras sentadas de [`modelos/vida/personas`](../../vida/personas/README.md).
