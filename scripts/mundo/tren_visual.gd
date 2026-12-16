class_name TrenVisual
extends Node3D
## Coloca el modelo 3D de un tren según su estado en la simulación:
## la caja se apoya en los dos pivotes de bogie, los bogies siguen la curva y las ruedas giran.
## Espera un modelo que cumpla docs/contrato_modelos.md.

var tren: TrenSim
var trazado: Trazado
var simulacion: Simulacion

var _modelo: Node3D
var _bogies := {}         # "Bogie_A" -> [nodo, basis inicial]
var _ejes := []           # [nodo, basis inicial]
var _semi_pivotes := 5.0
var _radio_rueda := 0.5


func configurar(t: TrenSim, tr: Trazado, sim: Simulacion) -> void:
	tren = t
	trazado = tr
	simulacion = sim
	_semi_pivotes = t.loco.distancia_pivotes_m / 2.0
	_radio_rueda = t.loco.radio_rueda_m
	var escena: PackedScene = load(t.loco.modelo)
	_modelo = escena.instantiate()
	add_child(_modelo)
	for nombre in ["Bogie_A", "Bogie_B", "Bogie_C"]:
		var b := _modelo.find_child(nombre, true, false) as Node3D
		if b:
			_bogies[nombre] = [b, b.basis]
	for n in _modelo.find_children("Eje_*", "", true, false):
		_ejes.append([n, (n as Node3D).basis])
	_actualizar()


func _process(_delta: float) -> void:
	_actualizar()


func _actualizar() -> void:
	if tren == null:
		return
	var s := simulacion.posicion_suavizada(tren)
	var p_delante := trazado.punto(s + _semi_pivotes)
	var p_detras := trazado.punto(s - _semi_pivotes)
	var adelante := (p_delante - p_detras).normalized()
	var derecha := adelante.cross(Vector3.UP).normalized()
	var arriba := derecha.cross(adelante)
	global_transform = Transform3D(Basis(adelante, arriba, derecha), (p_delante + p_detras) / 2.0)

	# Los bogies giran sobre su pivote para seguir la tangente de la vía en su posición.
	var a_local := global_transform.basis.inverse()
	_girar_bogie("Bogie_A", a_local * trazado.tangente(s + _semi_pivotes))
	_girar_bogie("Bogie_B", a_local * trazado.tangente(s - _semi_pivotes))

	# Las ruedas giran según la distancia recorrida.
	var angulo := -s / _radio_rueda
	for e in _ejes:
		(e[0] as Node3D).basis = Basis(Vector3(0, 0, 1), angulo) * (e[1] as Basis)


func _girar_bogie(nombre: String, tangente_local: Vector3) -> void:
	if not _bogies.has(nombre):
		return
	var guinada := atan2(-tangente_local.z, tangente_local.x)
	var b: Array = _bogies[nombre]
	(b[0] as Node3D).basis = Basis(Vector3.UP, guinada) * (b[1] as Basis)
