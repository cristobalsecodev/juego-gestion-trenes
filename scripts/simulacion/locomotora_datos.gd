class_name LocomotoraDatos
extends RefCounted
## Ficha técnica de una locomotora, leída de datos/locomotoras/<id>.json.

var id := ""
var nombre := ""
var tipo := "electrica"
var potencia_kw := 0.0
var esfuerzo_arranque_kn := 0.0
var velocidad_max_kmh := 0.0
var masa_t := 0.0
var longitud_m := 0.0
var distancia_pivotes_m := 10.0
var radio_rueda_m := 0.5
var modelo := ""
var precio_compra := 0.0
var alquiler_mensual := 0.0
var mantenimiento_km := 0.0
var notas := ""


static func cargar(ruta: String) -> LocomotoraDatos:
	var datos = JSON.parse_string(FileAccess.get_file_as_string(ruta))
	if typeof(datos) != TYPE_DICTIONARY:
		push_error("No se pudo leer la ficha de locomotora %s" % ruta)
		return null
	var loco := LocomotoraDatos.new()
	for clave in datos:
		if clave in loco:
			loco.set(clave, datos[clave])
		else:
			push_warning("Campo desconocido '%s' en %s" % [clave, ruta])
	return loco
