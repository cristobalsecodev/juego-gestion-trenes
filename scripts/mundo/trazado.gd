class_name Trazado
extends RefCounted
## Geometría de una vía cerrada, descrita como curva 3D en metros (Y hacia arriba, Y = 0 cabeza de carril).
## Más adelante esto será un grafo de tramos con desvíos y señales; por ahora es un circuito.

var curva := Curve3D.new()
var longitud := 0.0
var recta := 0.0
var radio := 0.0


## Circuito en forma de estadio: dos rectas unidas por dos curvas de radio constante.
static func ovalo(largo_recta: float, radio_curva: float, paso: float = 2.0) -> Trazado:
	var t := Trazado.new()
	t.recta = largo_recta
	t.radio = radio_curva
	t.curva.bake_interval = 0.5
	var puntos: Array[Vector3] = []
	var n_recta := int(largo_recta / paso)
	var n_curva := int(PI * radio_curva / paso)
	for i in n_recta:  # recta sur, hacia +X
		puntos.append(Vector3(-largo_recta / 2.0 + i * paso, 0.0, radio_curva))
	for i in n_curva:  # curva este
		var ang := PI / 2.0 - PI * i / n_curva
		puntos.append(Vector3(largo_recta / 2.0 + radio_curva * cos(ang), 0.0, radio_curva * sin(ang)))
	for i in n_recta:  # recta norte, hacia -X
		puntos.append(Vector3(largo_recta / 2.0 - i * paso, 0.0, -radio_curva))
	for i in n_curva:  # curva oeste
		var ang := -PI / 2.0 - PI * i / n_curva
		puntos.append(Vector3(-largo_recta / 2.0 + radio_curva * cos(ang), 0.0, radio_curva * sin(ang)))
	puntos.append(puntos[0])
	for p in puntos:
		t.curva.add_point(p)
	t.longitud = t.curva.get_baked_length()
	return t


func punto(s: float) -> Vector3:
	return curva.sample_baked(fposmod(s, longitud), true)


func tangente(s: float) -> Vector3:
	return (punto(s + 0.5) - punto(s - 0.5)).normalized()


## Pendiente en tanto por uno (el circuito de prueba es llano).
func pendiente_en(_s: float) -> float:
	return 0.0


## Distancia horizontal de un punto al eje de la vía (aprovecha que es un estadio).
func distancia_a_via(p: Vector3) -> float:
	var x := clampf(p.x, -recta / 2.0, recta / 2.0)
	return absf(Vector2(p.x - x, p.z).length() - radio)
