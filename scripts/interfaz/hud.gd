class_name Hud
extends CanvasLayer
## Panel con el estado del tren y la ayuda de controles.

const AYUDA := "↑ / ↓  regulador y freno     Espacio  freno de emergencia\n" \
	+ "C  seguir el tren     N  estado de la vía     1-4  velocidad del tiempo     P  pausa\n" \
	+ "WASD  mover cámara     Q / E  girar     Botón derecho + ratón  orbitar     Rueda  zoom"

var _estado: Label
var _panel_ayuda: PanelContainer


func _ready() -> void:
	var panel := _panel()
	panel.position = Vector2(16, 16)
	_estado = _etiqueta(20)
	panel.add_child(_estado)
	add_child(panel)

	_panel_ayuda = _panel()
	var ayuda := _etiqueta(15)
	ayuda.text = AYUDA
	_panel_ayuda.add_child(ayuda)
	add_child(_panel_ayuda)


func _process(_delta: float) -> void:
	var alto := get_viewport().get_visible_rect().size.y
	_panel_ayuda.position = Vector2(16, alto - _panel_ayuda.size.y - 16)


func actualizar(tren: TrenSim, sim: Simulacion, estado_via: String) -> void:
	var tiempo := "pausa" if sim.escala_tiempo == 0.0 else "×%d" % int(sim.escala_tiempo)
	var aviso := "   ¡PATINA!" if tren.patinando else ""
	_estado.text = "%s\nVelocidad: %d km/h\nRegulador: %d %%    Freno: %d %%\nTracción: %d kN%s\nVía %s (adherencia %.2f)\nTiempo: %s" % [
		tren.loco.nombre,
		roundi(tren.velocidad_kmh()),
		roundi(tren.regulador * 100.0),
		roundi(tren.freno * 100.0),
		roundi(tren.esfuerzo_kn),
		aviso,
		estado_via,
		tren.adherencia,
		tiempo,
	]


func _panel() -> PanelContainer:
	var p := PanelContainer.new()
	var estilo := StyleBoxFlat.new()
	estilo.bg_color = Color(0.07, 0.08, 0.10, 0.82)
	estilo.set_corner_radius_all(8)
	estilo.set_content_margin_all(14)
	p.add_theme_stylebox_override("panel", estilo)
	return p


func _etiqueta(tamano: int) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override("font_size", tamano)
	l.add_theme_color_override("font_color", Color(0.95, 0.95, 0.95))
	return l
