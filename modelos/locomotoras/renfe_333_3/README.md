# Renfe serie 333.3

Locomotora diésel de mercancías reconstruida entre 2001 y 2003 en Albuixech (Alstom) a partir de las 333 originales: motor, alternador y motores de tracción aprovechados, y caja, cabinas y bogies nuevos, del tipo «Prima». Se representa la **333-301-0** con la decoración de Renfe Mercancías: cabinas blancas, costados grises acanalados y franja morada.

![Vista de tres cuartos](renders/tres_cuartos.jpg)

| | |
|---|---|
| ![Lateral](renders/lateral.jpg) | ![Testero](renders/morro.jpg) |
| ![Techo](renders/techo.jpg) | ![Bogie](renders/bogie.jpg) |
| ![Cabina](renders/ventanilla.jpg) | ![Cabina 1](renders/cabina_1.jpg) |

## Ficheros

| Fichero | Triángulos | Uso |
|---|---|---|
| `Renfe_333_3_LOD0.glb` | 106 698 | Cerca |
| `Renfe_333_3_LOD1.glb` | 38 914 | Media distancia |
| `Renfe_333_3_LOD2.glb` | 8 176 | Lejos |

El `.blend` con los tres niveles está en `fuente/`. Datos para el juego: [`datos/locomotoras/renfe_333_3.json`](../../../datos/locomotoras/renfe_333_3.json).

Piezas: `Caja`, `Detalles`, `Cristales` (no en el LOD2), `Bogie_1` y `Bogie_2`, `Eje_1` a `Eje_6`, y `Enganche_1` y `Enganche_2` en el plano de los topes. La cabina 1 mira hacia −Y. Los bogies giran sobre su pivote y el LOD0 lleva la animación `Ruedas_avance`.

## Medidas

| Medida | Valor | Origen |
|---|---|---|
| Longitud entre topes | 22,33 m | Publicada |
| Anchura máxima | 3,16 m | Publicada; la dan los amortiguadores de los bogies |
| Altura | 4,307 m | Publicada |
| Masa | 120 t | Publicada |
| Distancia entre pivotes | 14,40 m | Medida en fotos |
| Distancia entre ejes extremos de cada bogie | 3,90 m | Medida en fotos |
| Diámetro de rueda | 1,016 m | El de la 333 original |
| Anchura de la caja | 2,84 m | Medida en fotos |

No he encontrado ningún plano acotado. Lo que no está publicado se ha sacado ajustando a la vez la posición de cuatro fotografías y la forma de la máquina, con la longitud entre topes y la separación de los topes como referencia. El error típico es de unos centímetros en el testero y de unas decenas en la distancia entre pivotes.

## Aproximaciones

- El logotipo de Renfe está dibujado a mano a partir de las fotos. No es el original exacto.
- Los rótulos pequeños del bastidor no se leen en las fotos: son inventados, con los datos de la máquina.
- El techo solo se ve de lado: los ventiladores y rejillas están en su sitio, pero la forma de las tapas de arriba es una suposición.
- Los aparatos de debajo de la caja, aparte del cofre grande, son orientativos.
- El interior de la cabina es genérico.

## Fuentes

- [Trenes y tiempos, «Las primas»](http://trenesytiempos.blogspot.com/2020/02/las-tracciones-termica-y-electrica-en.html): historia y fotografías.
- [loco-info](https://loco-info.com/view.aspx?id=16437) e [iguadix](https://www.iguadix.es/content/locomotora-3333): medidas y prestaciones.
- [AVAF](https://www.avaf.es/locomotora-renfe-333/) y [Wikipedia](https://en.wikipedia.org/wiki/Renfe_Class_333).

## Regenerar

```bash
cd fuente
python texturas.py && python modelo.py && python verificar.py
python render.py tres_cuartos lateral
```
