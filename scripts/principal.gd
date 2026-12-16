extends Node3D
## Escena de prueba: un circuito con una estación y la Renfe 252 circulando.
## Monta el mundo, la simulación, el tren, la cámara y el panel, y recoge los mandos.
##
## Para capturas automáticas (sin ventana visible), tras "--" en la línea de órdenes:
##   --captura=ruta.png  --segundos=4  --velocidad=120  --regulador=0.6
##   --posicion=350  --distancia=45  --cabeceo=28  --giro=-35  --via=seca|mojada|nevada

const RECTA := 700.0
const RADIO := 350.0
const ESTADOS_VIA := [
	{"nombre": "seca", "adherencia": 0.33},
	{"nombre": "mojada", "adherencia": 0.20},
	{"nombre": "nevada", "adherencia": 0.10},
]

var simulacion: Simulacion
var trazado: Trazado
var tren: TrenSim
var tren_visual: TrenVisual
var camara: CamaraJuego
var hud: Hud
var estado_via := 0

var _args := {}
var _tiempo_captura := -1.0


func _ready() -> void:
	_leer_argumentos()
	_crear_entorno()

	trazado = Trazado.ovalo(RECTA, RADIO)
	var via := ViaVisual.new()
	via.name = "Via"
	add_child(via)
	via.construir(trazado)
	_crear_estacion()
	_crear_arboles()

	simulacion = Simulacion.new()
	simulacion.name = "Simulacion"
	simulacion.trazado = trazado
	add_child(simulacion)

	var datos := LocomotoraDatos.cargar("res://datos/locomotoras/renfe_252.json")
	tren = TrenSim.new(datos)
	tren.posicion = RECTA / 2.0 - 60.0  # junto al andén, en la recta sur
	simulacion.trenes.append(tren)

	tren_visual = TrenVisual.new()
	tren_visual.name = "Renfe252"
	add_child(tren_visual)
	tren_visual.configurar(tren, trazado, simulacion)

	camara = CamaraJuego.new()
	camara.name = "Camara"
	add_child(camara)
	camara.position = tren_visual.global_position
	camara.seguir = tren_visual

	hud = Hud.new()
	add_child(hud)

	_aplicar_argumentos()


func _process(delta: float) -> void:
	var dt := delta  # los mandos responden en tiempo real, aunque el tiempo vaya acelerado
	if Input.is_key_pressed(KEY_UP):
		if tren.freno > 0.0:
			tren.freno = maxf(0.0, tren.freno - 0.8 * dt)
		else:
			tren.regulador = minf(1.0, tren.regulador + 0.35 * dt)
	if Input.is_key_pressed(KEY_DOWN):
		if tren.regulador > 0.0:
			tren.regulador = maxf(0.0, tren.regulador - 0.6 * dt)
		else:
			tren.freno = minf(1.0, tren.freno + 0.5 * dt)
	hud.actualizar(tren, simulacion, ESTADOS_VIA[estado_via].nombre)
	_quizas_capturar(delta)


func _unhandled_input(event: InputEvent) -> void:
	if not (event is InputEventKey and event.pressed and not event.echo):
		return
	match (event as InputEventKey).keycode:
		KEY_SPACE:
			tren.regulador = 0.0
			tren.freno = 1.0
		KEY_C:
			camara.seguir = null if camara.seguir else tren_visual
		KEY_N:
			estado_via = (estado_via + 1) % ESTADOS_VIA.size()
			tren.adherencia = ESTADOS_VIA[estado_via].adherencia
		KEY_P:
			simulacion.escala_tiempo = 1.0 if simulacion.escala_tiempo == 0.0 else 0.0
		KEY_1:
			simulacion.escala_tiempo = 1.0
		KEY_2:
			simulacion.escala_tiempo = 2.0
		KEY_3:
			simulacion.escala_tiempo = 4.0
		KEY_4:
			simulacion.escala_tiempo = 8.0


# ------------------------------------------------------------------ mundo

func _crear_entorno() -> void:
	var cielo_mat := ProceduralSkyMaterial.new()
	cielo_mat.sky_top_color = Color(0.30, 0.48, 0.76)
	cielo_mat.sky_horizon_color = Color(0.70, 0.78, 0.86)
	cielo_mat.ground_horizon_color = Color(0.62, 0.66, 0.66)
	cielo_mat.ground_bottom_color = Color(0.30, 0.32, 0.30)
	var cielo := Sky.new()
	cielo.sky_material = cielo_mat

	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = cielo
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 0.85
	env.ssao_enabled = true
	env.fog_enabled = true
	env.fog_light_color = Color(0.74, 0.80, 0.88)
	env.fog_density = 0.00035
	var mundo := WorldEnvironment.new()
	mundo.environment = env
	add_child(mundo)

	var sol := DirectionalLight3D.new()
	sol.name = "Sol"
	sol.rotation_degrees = Vector3(-38.0, -35.0, 0.0)
	sol.light_energy = 1.05
	sol.shadow_enabled = true
	sol.directional_shadow_max_distance = 350.0
	add_child(sol)

	var suelo := MeshInstance3D.new()
	suelo.name = "Suelo"
	var plano := PlaneMesh.new()
	plano.size = Vector2(8000, 8000)
	suelo.mesh = plano
	suelo.position.y = -0.62
	suelo.material_override = _material(Color(0.25, 0.33, 0.16), 0.95)
	add_child(suelo)


func _crear_estacion() -> void:
	# Andén de 220 m junto a la recta sur, con marquesina en su parte central.
	var borde := RADIO + 1.85
	var anden := _caja(Vector3(220, 1.38, 6.0), Vector3(-60, 0.07, borde + 3.0), _material(Color(0.52, 0.50, 0.47), 0.9))
	anden.name = "Anden"
	_caja(Vector3(220, 0.02, 0.4), Vector3(-60, 0.77, borde + 0.45), _material(Color(0.95, 0.80, 0.10), 0.7))
	var metal := _material(Color(0.28, 0.30, 0.33), 0.5, 0.5)
	_caja(Vector3(110, 0.25, 5.0), Vector3(-60, 4.6, borde + 3.2), metal)
	for i in 12:
		_caja(Vector3(0.25, 3.8, 0.25), Vector3(-112 + i * 9.5, 2.7, borde + 4.8), metal)
	var cartel := Label3D.new()
	cartel.text = "Estación de pruebas"
	cartel.font_size = 160
	cartel.pixel_size = 0.01
	cartel.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	cartel.position = Vector3(-60, 7.0, borde + 3.0)
	add_child(cartel)


func _crear_arboles() -> void:
	var copa := CylinderMesh.new()
	copa.top_radius = 0.0
	copa.bottom_radius = 2.4
	copa.height = 7.0
	var tronco := CylinderMesh.new()
	tronco.top_radius = 0.22
	tronco.bottom_radius = 0.3
	tronco.height = 2.2
	var azar := RandomNumberGenerator.new()
	azar.seed = 252
	var posiciones := []
	while posiciones.size() < 900:
		var p := Vector3(azar.randf_range(-1400, 1400), 0.0, azar.randf_range(-900, 900))
		if trazado.distancia_a_via(p) > 18.0 and not (p.z > RADIO and p.z < RADIO + 40 and absf(p.x + 60) < 140):
			posiciones.append([p, azar.randf_range(0.7, 1.5)])
	for parte in [[copa, 5.4, Color(0.20, 0.34, 0.16)], [tronco, 0.5, Color(0.33, 0.24, 0.16)]]:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = parte[0]
		mm.instance_count = posiciones.size()
		for i in posiciones.size():
			var escala: float = posiciones[i][1]
			var base: Vector3 = posiciones[i][0]
			mm.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ONE * escala), base + Vector3(0, parte[1] * escala - 0.6, 0)))
		var mmi := MultiMeshInstance3D.new()
		mmi.multimesh = mm
		mmi.material_override = _material(parte[2], 0.9)
		add_child(mmi)


func _caja(tamano: Vector3, pos: Vector3, material: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var malla := BoxMesh.new()
	malla.size = tamano
	mi.mesh = malla
	mi.position = pos
	mi.material_override = material
	add_child(mi)
	return mi


func _material(color: Color, rugosidad: float, metalico: float = 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = rugosidad
	m.metallic = metalico
	return m


# ------------------------------------------------------------------ capturas automáticas

func _leer_argumentos() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--") and "=" in arg:
			var partes := arg.substr(2).split("=", true, 1)
			_args[partes[0]] = partes[1]


func _aplicar_argumentos() -> void:
	if _args.has("posicion"):
		tren.posicion = float(_args.posicion)
	if _args.has("velocidad"):
		tren.velocidad = float(_args.velocidad) / 3.6
	if _args.has("regulador"):
		tren.regulador = float(_args.regulador)
	if _args.has("via"):
		for i in ESTADOS_VIA.size():
			if ESTADOS_VIA[i].nombre == _args.via:
				estado_via = i
				tren.adherencia = ESTADOS_VIA[i].adherencia
	if _args.has("distancia"):
		camara.distancia = float(_args.distancia)
	if _args.has("cabeceo"):
		camara.cabeceo = deg_to_rad(float(_args.cabeceo))
	if _args.has("giro"):
		camara.giro = deg_to_rad(float(_args.giro))
	if _args.has("captura"):
		_tiempo_captura = float(_args.get("segundos", "3"))


func _quizas_capturar(delta: float) -> void:
	if _tiempo_captura < 0.0:
		return
	_tiempo_captura -= delta
	if _tiempo_captura <= 0.0:
		var imagen := get_viewport().get_texture().get_image()
		imagen.save_png(_args.captura)
		print("CAPTURA ", _args.captura, " velocidad=", roundi(tren.velocidad_kmh()), " km/h")
		get_tree().quit()
