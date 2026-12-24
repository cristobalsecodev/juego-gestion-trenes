# Época antigua (1900-1960)

Lo que se veía en las calles y en los andenes cuando circulaban las locomotoras de vapor: carros, coches de caballos, los primeros automóviles, camiones, autobuses y objetos de calle. Son diseños propios, sin marcas.

![De tiro](renders/de_tiro.jpg)

![Coches](renders/coches.jpg)

![Camiones y autobuses](renders/camiones.jpg)

![Calle y andén](renders/calle.jpg)

- El campo `epoca` de la ficha dice entre qué años encaja cada uno.
- Valen las mismas reglas que en [`vehiculos/`](../vehiculos/README.md): morro hacia +Z, ruedas en piezas aparte con su eje, y `M_Pintura` para cambiar el color cuando la ficha dice `"pintura": true`.
- Ruedas: `Rueda_1D`, `Rueda_1I` (primer eje, derecha e izquierda), `Rueda_2D`, `Rueda_2I`. En la moto, `Rueda_D`, `Rueda_T` y `Rueda_S` (la del sidecar).
- Los carros van sin animal. Se coloca un `Caballo` o un `Burro` de [`modelos/vida/animales`](../../vida/animales/README.md) entre las varas; la galera y los coches de caballos llevan lanza para dos.
- `Carga` y `Equipaje` son piezas aparte: se pueden ocultar para tener el vehículo vacío.
- La gente de la época está en [`modelos/vida/personas`](../../vida/personas/README.md), con nombres que empiezan por `Epoca_`.

## Modelos

Los números son triángulos.

| Modelo | Qué es | Planta | Alto | LOD0 | LOD1 | LOD2 |
|---|---|---|---|---|---|---|
| `Autobus_1930` | Autobús de plataforma | 7,6 × 2,28 m | 2,6 m | 10 757 | 3 213 | 1 865 |
| `Autocar_1952` | Autocar con baca | 8,75 × 2,44 m | 3,0 m | 12 410 | 4 150 | 2 344 |
| `Berlina_1926` | Berlina de 1926 | 4,0 × 1,74 m | 1,9 m | 12 749 | 4 084 | 2 098 |
| `Berlina_1936` | Berlina de 1936 | 4,25 × 1,72 m | 1,6 m | 11 598 | 3 692 | 1 982 |
| `Berlina_1955` | Berlina de los cincuenta | 4,3 × 1,66 m | 1,5 m | 18 006 | 2 774 | 1 432 |
| `Berlina_Caballos` | Berlina de caballos | 5,13 × 1,68 m | 2,1 m | 8 320 | 2 462 | 1 416 |
| `Bicicleta` | Bicicleta de paseo | 1,76 × 0,56 m | 1,0 m | 3 392 | 1 248 | 741 |
| `Camion_1920` | Camión de ruedas macizas | 5,55 × 2,05 m | 2,4 m | 19 973 | 4 507 | 2 099 |
| `Camion_1938` | Camión de morro largo | 6,65 × 2,24 m | 2,3 m | 16 789 | 5 233 | 2 341 |
| `Camion_Cisterna_1938` | Camión cisterna antiguo | 6,75 × 2,24 m | 2,4 m | 12 941 | 4 061 | 2 205 |
| `Carro_Equipajes` | Carro de equipajes de andén | 2,97 × 1,0 m | 1,1 m | 7 456 | 1 158 | 672 |
| `Carro_Heno` | Carro cargado de heno | 4,6 × 1,96 m | 2,7 m | 4 938 | 1 632 | 916 |
| `Carro_Mula` | Carro de varas | 4,3 × 1,76 m | 1,5 m | 4 116 | 1 292 | 692 |
| `Carro_Sacos` | Carro con sacos de grano | 4,3 × 1,76 m | 1,5 m | 6 440 | 2 272 | 1 336 |
| `Coche_Caballos` | Coche de caballos descubierto | 5,13 × 1,68 m | 1,8 m | 8 780 | 2 342 | 1 440 |
| `Columna_Anuncios` | Columna de anuncios | 1,6 × 1,6 m | 3,7 m | 1 910 | 778 | 504 |
| `Equipaje_Antiguo` | Baúles y maletas | 0,8 × 1,8 m | 1,0 m | 1 074 | 206 | 140 |
| `Farola_Gas` | Farola de gas | 0,5 × 0,73 m | 4,1 m | 1 020 | 468 | 288 |
| `Fuente_Hierro` | Fuente de hierro con pilón | 1,0 × 0,84 m | 1,5 m | 1 036 | 352 | 252 |
| `Furgon_1950` | Furgón de chapa ondulada | 4,45 × 2,0 m | 2,1 m | 9 164 | 2 752 | 1 422 |
| `Galera` | Carro de mercancías de cuatro ruedas | 6,45 × 1,9 m | 2,1 m | 12 252 | 2 676 | 1 400 |
| `Lecheras` | Cántaras de leche | 0,8 × 1,18 m | 0,8 m | 3 032 | 1 272 | 352 |
| `Moto_Sidecar` | Moto con sidecar | 2,1 × 1,36 m | 1,0 m | 8 536 | 3 186 | 1 965 |
| `Quiosco_Antiguo` | Quiosco de madera | 2,77 × 3,0 m | 3,9 m | 1 012 | 916 | 248 |
| `Surtidor_Antiguo` | Surtidor de gasolina antiguo | 0,68 × 0,72 m | 1,9 m | 1 184 | 482 | 340 |
| `Torpedo_1912` | Automóvil descubierto de 1912 | 3,55 × 1,72 m | 2,0 m | 13 997 | 3 991 | 2 101 |

## Qué es supuesto

- Los años de `epoca` son orientativos: en el campo, un carro de varas duró décadas más que en la ciudad.
- Masas y plazas son valores típicos de cada tipo.

## Pendiente

- Arneses para enganchar los caballos.
- Interior de las berlinas cerradas: los cristales son opacos.
