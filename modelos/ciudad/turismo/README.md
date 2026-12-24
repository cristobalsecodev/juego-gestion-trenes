# Turismo y ocio

A dónde van los viajeros los días de fiesta: la nieve, el camping, la playa, el golf, el zoo y las pistas del barrio.

![Esquí](renders/esqui.jpg)

![Camping](renders/camping.jpg)

![Playa](renders/playa.jpg)

![Golf y zoo](renders/golf_y_zoo.jpg)

![Deporte y parque](renders/deporte.jpg)

- El frente mira a +Z y el suelo está en la altura 0.
- **Telecabina.** Hace falta una `Telecabina_Estacion` abajo y otra arriba, con `Telecabina_Pilona` en medio. Los nodos `Cable_1` y `Cable_2` de cada pilona dicen por dónde pasa el cable, y el juego lo traza. `Telecabina_Cabina` y `Telesilla_Silla` llevan `"colgado": true`: su altura 0 es el cable.
- **Animaciones** (LOD0): `Funcionar` (volante de la estación), `Subir` (hoja del pisapistas) y `Abrir` (barrera del camping).
- **Mirador:** la base baja 2,5 m para apoyarse en una ladera; las vistas quedan al fondo.
- **Zoo:** los animales se ponen aparte, de [`modelos/vida/animales`](../../vida/animales/README.md).
- `Pasarela_Playa` se repite cada 6 m.
- Los carteles son inventados, sin marcas.

## Modelos

Los números son triángulos.

| Modelo | Qué es | Planta | Alto | LOD0 | LOD1 | LOD2 |
|---|---|---|---|---|---|---|
| `Autocaravana` | Autocaravana | 2,6 × 6,8 m | 3,1 m | 20 434 | 2 848 | 1 354 |
| `Barbacoa` | Barbacoa de obra | 2,2 × 1 m | 2,9 m | 838 | 142 | 94 |
| `Bungalow` | Bungaló de madera | 7 × 8,6 m | 4,2 m | 2 800 | 902 | 826 |
| `Canon_Nieve` | Cañón de nieve | 2 × 2,2 m | 2,3 m | 1 226 | 490 | 228 |
| `Caravana` | Caravana | 2,4 × 6,3 m | 2,6 m | 5 258 | 1 140 | 598 |
| `Carrito_Golf` | Carrito de golf | 1,3 × 2,9 m | 1,8 m | 11 596 | 2 402 | 1 100 |
| `Casetas_Playa` | Casetas de baño | 11,2 × 2,9 m | 3,1 m | 1 810 | 1 570 | 490 |
| `Castillo_Arena` | Castillo de arena | 1,85 × 1,55 m | 1,0 m | 1 378 | 606 | 424 |
| `Chiringuito` | Chiringuito de playa | 14,4 × 11,1 m | 4,4 m | 14 580 | 3 760 | 2 278 |
| `Club_Golf` | Club de golf | 19,8 × 14,9 m | 9,9 m | 8 268 | 1 268 | 600 |
| `Ducha_Playa` | Ducha de playa | 1,5 × 1,65 m | 2,2 m | 570 | 170 | 134 |
| `Escuela_Esqui` | Escuela y alquiler de esquís | 18,9 × 9,6 m | 5,0 m | 1 586 | 1 082 | 714 |
| `Globo_Aerostatico` | Globo aerostático | 14,6 × 14,6 m | 22,2 m | 2 800 | 1 808 | 824 |
| `Golf_Green` | Green de golf con búnkeres | 38 × 24,4 m | 2,3 m | 505 | 257 | 202 |
| `Hoguera` | Hoguera con troncos | 4 × 4 m | 0,5 m | 1 079 | 395 | 380 |
| `Mesa_Picnic` | Mesa de merendero | 1,9 × 1,8 m | 0,8 m | 156 | 108 | 48 |
| `Mirador` | Mirador | 7,6 × 7,4 m | 1,6 m | 1 893 | 1 063 | 514 |
| `Muneco_Nieve` | Muñeco de nieve | 1,7 × 1,1 m | 2,1 m | 2 878 | 686 | 342 |
| `Pasarela_Playa` | Pasarela de madera, 6 m | 1,9 × 6 m | 0,1 m | 600 | 44 | 36 |
| `Patin_Pedales` | Patín de pedales | 2,4 × 3,7 m | 2,1 m | 716 | 480 | 308 |
| `Pisapistas` | Máquina pisapistas | 5 × 7,9 m | 3,0 m | 4 824 | 1 238 | 674 |
| `Pista_Baloncesto` | Pista de baloncesto | 19,2 × 32,2 m | 4,0 m | 4 238 | 1 310 | 798 |
| `Pista_Skate` | Pista de monopatín | 14,2 × 24,2 m | 2,7 m | 1 228 | 516 | 354 |
| `Pista_Tenis` | Pista de tenis | 18,2 × 36,2 m | 3,0 m | 7 890 | 2 278 | 746 |
| `Recepcion_Camping` | Recepción y entrada de camping | 19,8 × 8 m | 4,7 m | 4 974 | 666 | 494 |
| `Red_Voley` | Campo de vóley playa | 9,4 × 16 m | 2,5 m | 1 026 | 330 | 116 |
| `Refugio` | Refugio de montaña | 19,4 × 16,6 m | 10,4 m | 11 034 | 2 772 | 1 366 |
| `Senal_Pistas` | Panel de pistas | 3 × 0,7 m | 2,5 m | 422 | 166 | 118 |
| `Sombrillas_Paja` | Sombrillas de paja con tumbonas | 7,2 × 7,2 m | 2,8 m | 3 200 | 1 460 | 600 |
| `Sombrillas_Playa` | Sombrillas y toallas | 10,7 × 7,5 m | 2,1 m | 1 140 | 612 | 342 |
| `Tablas_Surf` | Tablas de surf | 3,6 × 0,7 m | 2,1 m | 528 | 264 | 264 |
| `Telecabina_Cabina` | Cabina de telecabina | 2,3 × 2,2 m | 0,1 m | 1 196 | 576 | 412 |
| `Telecabina_Estacion` | Estación de telecabina | 19,8 × 24,3 m | 9,5 m | 8 696 | 2 352 | 706 |
| `Telecabina_Pilona` | Pilona de telecabina | 6,4 × 2,8 m | 14,0 m | 4 096 | 1 552 | 388 |
| `Telesilla_Pilona` | Pilona de telesilla | 5 × 2,4 m | 9,0 m | 2 804 | 1 088 | 388 |
| `Telesilla_Silla` | Silla de cuatro plazas | 2,9 × 1,3 m | 0,1 m | 1 456 | 542 | 288 |
| `Tienda_Familiar` | Tienda familiar con avance | 6,8 × 7 m | 2,5 m | 382 | 286 | 142 |
| `Tienda_Iglu_Azul` | Tienda de iglú | 4 × 3,5 m | 1,4 m | 1 272 | 288 | 78 |
| `Tienda_Iglu_Naranja` | Tienda de iglú | 4 × 3,5 m | 1,4 m | 1 272 | 288 | 78 |
| `Tienda_Iglu_Verde` | Tienda de iglú | 4 × 3,5 m | 1,4 m | 1 272 | 288 | 78 |
| `Torre_Socorrista` | Puesto de socorrista | 4,3 × 5,5 m | 6,9 m | 1 354 | 822 | 622 |
| `Zoo_Aviario` | Aviario | 14,8 × 16,1 m | 8,4 m | 17 886 | 1 756 | 702 |
| `Zoo_Entrada` | Entrada del zoo | 20 × 5,4 m | 6,6 m | 2 546 | 990 | 630 |
| `Zoo_Recinto` | Recinto de animales | 34 × 32 m | 5,5 m | 6 230 | 2 210 | 840 |

## Pendiente

- Esquiadores y bañistas.
- Animales salvajes de otros continentes para el zoo.
