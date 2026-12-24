# Grandes lugares

Los sitios que hacen que una ciudad parezca grande: estadio, aeropuerto, universidad, museo, centro comercial, rascacielos y servicios.

![Estadio y terminal](renders/grandes.jpg)

![Universidad y rascacielos](renders/torres.jpg)

![Edificios públicos](renders/publicos.jpg)

![Aeropuerto](renders/aeropuerto.jpg)

![Piscina](renders/piscina.jpg)

- La fachada mira a +Z y el suelo está en la altura 0.
- **Aeropuerto.** `Aeropuerto_Terminal` tiene la calle delante y los aviones detrás. La pista son tramos de 60 m: se empieza con `Pista_Cabecera` y se sigue con `Pista`.
- **Aviones.** El morro mira a +Z y las ruedas están en la altura 0. La franja y la cola usan `M_Pintura`, para poner el color de cada compañía. `Helice_girar` y `Volar` se repiten sin salto.
- **Estadio.** Unos 25 000 asientos, con el césped marcado. Las luces están en la pieza `Lampara`.
- El centro comercial tiene muelles de carga a los lados: sirve de destino para mercancías.

## Modelos

Los números son triángulos.

| Modelo | Qué es | Planta | Alto | LOD0 | LOD1 | LOD2 |
|---|---|---|---|---|---|---|
| `Aeropuerto_Terminal` | Terminal de aeropuerto | 108,4 × 69,5 m | 18,7 m | 11 388 | 3 972 | 1 724 |
| `Avion` | Avión de pasajeros | 35,8 × 37,2 m | 11,3 m | 9 624 | 3 002 | 1 480 |
| `Avioneta` | Avioneta | 11,2 × 8,1 m | 3,0 m | 2 350 | 1 114 | 770 |
| `Centro_Comercial` | Centro comercial | 76,8 × 52,3 m | 19,5 m | 24 652 | 3 142 | 1 442 |
| `Comisaria` | Comisaría | 24,8 × 17,7 m | 23,8 m | 17 254 | 2 622 | 512 |
| `Estadio` | Estadio de fútbol | 137,2 × 176,4 m | 29,9 m | 65 432 | 9 976 | 3 684 |
| `Hangar` | Hangar | 36,6 × 26,5 m | 12,6 m | 1 580 | 1 044 | 544 |
| `Helicoptero` | Helicóptero | 10,6 × 13,1 m | 4,0 m | 2 262 | 1 052 | 790 |
| `Museo` | Museo de arte moderno | 49,2 × 32,3 m | 33,4 m | 6 176 | 1 942 | 806 |
| `Palacio_Justicia` | Palacio de justicia | 30,8 × 24,1 m | 19,4 m | 26 500 | 7 166 | 1 342 |
| `Piscina` | Piscina municipal | 40,4 × 52,4 m | 4,5 m | 18 020 | 4 732 | 1 884 |
| `Pista_Cabecera` | Cabecera de pista, 60 m | 53 × 60 m | 0,2 m | 776 | 352 | 88 |
| `Pista` | Pista de aterrizaje, 60 m | 53 × 60 m | 0,2 m | 696 | 272 | 48 |
| `Rascacielos_Cristal` | Rascacielos de cristal | 34,8 × 36,6 m | 175,6 m | 18 434 | 3 692 | 1 028 |
| `Rascacielos_Escalonado` | Rascacielos de los años treinta | 29,2 × 29,2 m | 106,3 m | 56 498 | 18 620 | 2 090 |
| `Torre_Control` | Torre de control | 18,4 × 19,2 m | 49,0 m | 6 918 | 1 562 | 706 |
| `Universidad` | Universidad | 74,4 × 27 m | 31,4 m | 76 114 | 16 197 | 2 650 |

## Qué es supuesto

- Los edificios son inventados. Las medidas son las habituales de cada tipo.

## Pendiente

- El tren de aterrizaje no se recoge.
- Interiores vacíos.
