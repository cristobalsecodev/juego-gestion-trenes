# Ciudad

Pueblos y ciudades: casas, edificios públicos, calles, carreteras, vehículos y todo lo que hay en las aceras. Hecho desde cero con scripts de Blender, a escala real y en metros. Las reglas están en el [contrato](../../docs/contrato_modelos.md#ciudad).

## Escenas de muestra

Montadas con estos modelos, los árboles, la vía y trenes que ya había. Sirven para comprobar que todo casa; no son mapas del juego.

![Pueblo](renders/pueblo.jpg)

![Ciudad](renders/ciudad.jpg)

## Grupos

| Grupo | Qué tiene |
|---|---|
| [`edificios/`](edificios/README.md) | Casas de pueblo, chalés, bloques, torres y edificios típicos de Francia, Alemania, Países Bajos, Inglaterra y los países nórdicos |
| [`servicios/`](servicios/README.md) | Ayuntamiento, iglesia, colegio, hospital, bomberos, mercado, supermercado, gasolinera, hotel, teatro, naves y campo de fútbol |
| [`mobiliario/`](mobiliario/README.md) | Farolas, bancos, contenedores, marquesina, fuente, parque infantil… |
| [`carretera/`](carretera/README.md) | Calles, avenida, carretera, autovía, cruces, rotondas, semáforos y señales |
| [`vehiculos/`](vehiculos/README.md) | 27: turismos, furgonetas, camiones, autobuses, emergencias y máquinas del campo |
| [`epoca/`](epoca/README.md) | 26 de 1900 a 1960: carros, coches de caballos, automóviles, camiones, autobuses, surtidor, farola de gas, equipajes… |
| [`obra/`](obra/README.md) | 29: excavadora, pala, grúa torre, apiladora de contenedores, edificio en obras, carriles y traviesas apilados, vallas… |
| [`monumentos/`](monumentos/README.md) | 14: catedral, castillo, murallas, acueducto, plaza de toros, iglesias, torre del reloj, estatuas… |
| [`lugares/`](lugares/README.md) | 17: estadio, aeropuerto con aviones, universidad, museo, centro comercial, rascacielos, juzgado, comisaría y piscina |
| [`feria/`](feria/README.md) | 11: noria, tiovivo, montaña rusa, circo, casetas… Las atracciones se mueven |
| [`granja/`](granja/README.md) | 29: establo, silos, invernaderos, bodega, riego, aperos, placas solares, biogás, subestación… |
| [`turismo/`](turismo/README.md) | 44: esquí con telecabina, camping, playa, golf, zoo, pistas deportivas y globo |

## Carpetas comunes

| Archivo | Para qué |
|---|---|
| `texturas/` | Dos hojas de letreros, señales de tráfico, carteles y matrículas. Lo demás usa las texturas del escenario y de la naturaleza: **no se pueden mover por separado** |
| `comun/ciu.py` | Fachadas, tejados, balcones y letreros |
| `comun/letreros.py`, `letreros2.py` | Pintan las dos hojas de letreros |
| `comun/revisar_ciu.py` | Comprobaciones |
| `comun/muestrario.py`, `paisaje.py`, `tabla.py` | Fotos, escenas y tablas |

## Volver a generarlo

Con los mismos paquetes que el [escenario](../escenario/README.md#volver-a-generarlo), más `shapely` para las calles:

```bash
cd modelos/ciudad/edificios/fuente && python modelo.py        # todo el grupo, o solo unos: python modelo.py 'Casa_*'
python verificar.py                                           # triángulos, tamaños, texturas y fichas
cd ../../comun && ../../escenario/comun/caras.sh --suelo ../edificios/*.glb       # caras del revés
python muestrario.py edificios && python paisaje.py pueblo && python tabla.py edificios --pon
```

## Pendiente

- Probarlo en Unity: distancias de los niveles y coste de una ciudad grande.
- Los edificios no tienen versión nocturna: las ventanas son `M_Ventana` y se pueden encender cambiando el material.
