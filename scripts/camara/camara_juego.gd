class_name CamaraJuego
extends Node3D
## Cámara de juego de gestión: orbita alrededor de un punto del suelo.
## WASD mueve, botón derecho o central + ratón gira, rueda acerca y aleja.
## Puede seguir a un nodo (por ejemplo, un tren).

var distancia := 45.0
var cabeceo := deg_to_rad(28.0)  ## inclinación: 5° casi rasante, 85° vista cenital
var giro := deg_to_rad(-35.0)
var seguir: Node3D = null

var _camara: Camera3D
var _arrastrando := false


func _ready() -> void:
	_camara = Camera3D.new()
	_camara.fov = 50.0
	_camara.near = 0.2
	_camara.far = 8000.0
	add_child(_camara)
	_actualizar()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		var boton := event as InputEventMouseButton
		if boton.pressed and boton.button_index == MOUSE_BUTTON_WHEEL_UP:
			distancia = maxf(6.0, distancia * 0.9)
		elif boton.pressed and boton.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			distancia = minf(2500.0, distancia * 1.1)
		elif boton.button_index in [MOUSE_BUTTON_RIGHT, MOUSE_BUTTON_MIDDLE]:
			_arrastrando = boton.pressed
	elif event is InputEventMouseMotion and _arrastrando:
		var mov := event as InputEventMouseMotion
		giro -= mov.relative.x * 0.005
		cabeceo = clampf(cabeceo + mov.relative.y * 0.005, deg_to_rad(5.0), deg_to_rad(85.0))


func _process(delta: float) -> void:
	var mov := Vector3.ZERO
	if Input.is_key_pressed(KEY_W):
		mov.z -= 1.0
	if Input.is_key_pressed(KEY_S):
		mov.z += 1.0
	if Input.is_key_pressed(KEY_A):
		mov.x -= 1.0
	if Input.is_key_pressed(KEY_D):
		mov.x += 1.0
	if Input.is_key_pressed(KEY_Q):
		giro += 1.2 * delta
	if Input.is_key_pressed(KEY_E):
		giro -= 1.2 * delta
	if mov != Vector3.ZERO:
		seguir = null  # al mover la cámara a mano deja de seguir al tren
		position += Basis(Vector3.UP, giro) * mov.normalized() * distancia * 1.2 * delta
	if seguir:
		position = position.lerp(seguir.global_position, 1.0 - exp(-8.0 * delta))
	_actualizar()


func _actualizar() -> void:
	var direccion := Vector3(0.0, sin(cabeceo), cos(cabeceo))
	_camara.position = Basis(Vector3.UP, giro) * direccion * distancia
	_camara.look_at(global_position + Vector3(0, 1.5, 0), Vector3.UP)
