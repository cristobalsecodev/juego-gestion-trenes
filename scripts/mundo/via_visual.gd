class_name ViaVisual
extends Node3D
## Dibuja la vía a lo largo de un trazado: balasto, traviesas, carriles y catenaria.

const SEMI_ENTRECARRIL := 0.869  ## (1668 mm de ancho ibérico + 70 mm de cabeza) / 2
const PASO_MUESTRA := 1.0
const PASO_TRAVIESAS := 0.6
const PASO_POSTES := 60.0


func construir(trazado: Trazado) -> void:
	var muestras := _muestrear(trazado, PASO_MUESTRA)

	# Balasto: trapecio bajo las traviesas.
	var balasto := [Vector2(-2.4, -0.62), Vector2(-1.6, -0.26), Vector2(1.6, -0.26), Vector2(2.4, -0.62)]
	add_child(_extruir(muestras, balasto, _material(Color(0.50, 0.48, 0.45), 0.95), "Balasto"))

	# Carriles: perfil simplificado de patín, alma y cabeza (de izquierda a derecha por encima).
	var acero := _material(Color(0.40, 0.35, 0.31), 0.45, 0.7)
	for lado in [-1.0, 1.0]:
		var y0: float = lado * SEMI_ENTRECARRIL
		var perfil := [
			Vector2(y0 - 0.075, -0.17), Vector2(y0 - 0.075, -0.155), Vector2(y0 - 0.012, -0.14),
			Vector2(y0 - 0.012, -0.045), Vector2(y0 - 0.035, -0.035), Vector2(y0 - 0.035, 0.0),
			Vector2(y0 + 0.035, 0.0), Vector2(y0 + 0.035, -0.035), Vector2(y0 + 0.012, -0.045),
			Vector2(y0 + 0.012, -0.14), Vector2(y0 + 0.075, -0.155), Vector2(y0 + 0.075, -0.17),
		]
		add_child(_extruir(muestras, perfil, acero, "Carril"))

	add_child(_traviesas(trazado))
	_catenaria(trazado)


func _muestrear(trazado: Trazado, paso: float) -> Array:
	var resultado := []
	var n := int(ceil(trazado.longitud / paso))
	for i in n + 1:
		var s := minf(i * paso, trazado.longitud)
		var t := trazado.tangente(s)
		resultado.append({"pos": trazado.punto(s), "lado": t.cross(Vector3.UP).normalized()})
	return resultado


## Extruye un perfil 2D (x = desplazamiento lateral, y = altura) a lo largo de las muestras.
## El perfil va de izquierda a derecha pasando por encima, así las normales salen hacia fuera.
func _extruir(muestras: Array, perfil: Array, material: Material, nombre: String) -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in muestras.size() - 1:
		var a: Dictionary = muestras[i]
		var b: Dictionary = muestras[i + 1]
		for j in perfil.size() - 1:
			var p0: Vector2 = perfil[j]
			var p1: Vector2 = perfil[j + 1]
			var d := p1 - p0
			var n2 := Vector2(-d.y, d.x).normalized()
			var a0: Vector3 = a.pos + a.lado * p0.x + Vector3.UP * p0.y
			var a1: Vector3 = a.pos + a.lado * p1.x + Vector3.UP * p1.y
			var b0: Vector3 = b.pos + b.lado * p0.x + Vector3.UP * p0.y
			var b1: Vector3 = b.pos + b.lado * p1.x + Vector3.UP * p1.y
			var na: Vector3 = a.lado * n2.x + Vector3.UP * n2.y
			var nb: Vector3 = b.lado * n2.x + Vector3.UP * n2.y
			for v in [[a0, na], [b0, nb], [a1, na], [a1, na], [b0, nb], [b1, nb]]:
				st.set_normal(v[1])
				st.add_vertex(v[0])
	var mi := MeshInstance3D.new()
	mi.name = nombre
	mi.mesh = st.commit()
	mi.material_override = material
	return mi


func _traviesas(trazado: Trazado) -> MultiMeshInstance3D:
	var caja := BoxMesh.new()
	caja.size = Vector3(0.26, 0.2, 2.6)  # a lo largo, alto, ancho
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = caja
	var n := int(trazado.longitud / PASO_TRAVIESAS)
	mm.instance_count = n
	for i in n:
		var s := i * PASO_TRAVIESAS
		var t := trazado.tangente(s)
		var basis := Basis(t, Vector3.UP, t.cross(Vector3.UP).normalized())
		mm.set_instance_transform(i, Transform3D(basis, trazado.punto(s) + Vector3(0, -0.27, 0)))
	var mmi := MultiMeshInstance3D.new()
	mmi.name = "Traviesas"
	mmi.multimesh = mm
	mmi.material_override = _material(Color(0.62, 0.60, 0.56), 0.9)
	return mmi


func _catenaria(trazado: Trazado) -> void:
	var gris := _material(Color(0.55, 0.57, 0.55), 0.6, 0.6)
	var poste := BoxMesh.new()
	poste.size = Vector3(0.3, 7.2, 0.3)
	var mensula := BoxMesh.new()
	mensula.size = Vector3(0.08, 0.08, 3.6)
	var n := int(trazado.longitud / PASO_POSTES)
	var mm_postes := MultiMesh.new()
	mm_postes.transform_format = MultiMesh.TRANSFORM_3D
	mm_postes.mesh = poste
	mm_postes.instance_count = n
	var mm_mensulas := MultiMesh.new()
	mm_mensulas.transform_format = MultiMesh.TRANSFORM_3D
	mm_mensulas.mesh = mensula
	mm_mensulas.instance_count = n
	for i in n:
		var s := i * PASO_POSTES
		var t := trazado.tangente(s)
		var lado := t.cross(Vector3.UP).normalized()
		var basis := Basis(t, Vector3.UP, lado)
		var base := trazado.punto(s) - lado * 3.4  # postes por el exterior izquierdo
		mm_postes.set_instance_transform(i, Transform3D(basis, base + Vector3(0, 3.0, 0)))
		mm_mensulas.set_instance_transform(i, Transform3D(basis, base + lado * 1.8 + Vector3(0, 6.3, 0)))
	for mm in [mm_postes, mm_mensulas]:
		var mmi := MultiMeshInstance3D.new()
		mmi.multimesh = mm
		mmi.material_override = gris
		add_child(mmi)
	# Hilo de contacto y sustentador.
	var muestras := _muestrear(trazado, 5.0)
	var cobre := _material(Color(0.35, 0.30, 0.25), 0.5, 0.8)
	for h in [5.3, 6.25]:
		var perfil := [Vector2(-0.012, h - 0.012), Vector2(-0.012, h + 0.012), Vector2(0.012, h + 0.012), Vector2(0.012, h - 0.012)]
		add_child(_extruir(muestras, perfil, cobre, "Hilo"))


func _material(color: Color, rugosidad: float, metalico: float = 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = rugosidad
	m.metallic = metalico
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m
