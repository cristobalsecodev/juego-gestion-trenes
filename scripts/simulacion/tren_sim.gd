class_name TrenSim
extends RefCounted
## Estado y física longitudinal de un tren. Solo datos: no sabe nada de gráficos.

const G := 9.81

var loco: LocomotoraDatos
var posicion := 0.0          ## metros recorridos sobre el trazado (centro de la locomotora)
var velocidad := 0.0         ## m/s; por ahora solo marcha hacia delante
var regulador := 0.0         ## 0..1, mando de tracción
var freno := 0.0             ## 0..1, mando de freno
var adherencia := 0.33       ## rueda-carril: seco 0,33 · mojado 0,20 · nieve o hielo 0,10
var masa_remolcada_t := 0.0  ## coches o vagones enganchados
var esfuerzo_kn := 0.0       ## esfuerzo de tracción aplicado en el último paso
var patinando := false


func _init(datos: LocomotoraDatos) -> void:
	loco = datos


func masa_total_kg() -> float:
	return (loco.masa_t + masa_remolcada_t) * 1000.0


func velocidad_kmh() -> float:
	return velocidad * 3.6


## Avanza la física un paso de dt segundos. pendiente: subida en tanto por uno (0,01 = 10 milésimas).
func paso(dt: float, pendiente: float = 0.0) -> void:
	var m := masa_total_kg()
	var v := velocidad
	var v_max := loco.velocidad_max_kmh / 3.6

	# Tracción: limitada por el esfuerzo de arranque, por la potencia (F = P / v) y por la adherencia.
	var f_arranque := loco.esfuerzo_arranque_kn * 1000.0
	var f_potencia := loco.potencia_kw * 1000.0 / maxf(v, 1.0)
	var f_traccion := regulador * minf(f_arranque, f_potencia)
	if v >= v_max:
		f_traccion = 0.0
	var f_adherencia := adherencia * loco.masa_t * 1000.0 * G
	patinando = f_traccion > f_adherencia
	if patinando:
		f_traccion = f_adherencia * 0.8  # al patinar se pierde parte del esfuerzo
	esfuerzo_kn = f_traccion / 1000.0

	# Resistencias: rodadura, aire y pendiente.
	var f_resistencia := m * G * 0.0015 + 0.5 * 1.2 * 9.0 * v * v
	var f_pendiente := m * G * pendiente

	velocidad = v + (f_traccion - f_resistencia - f_pendiente) / m * dt

	# Freno: hasta 1 m/s², también limitado por la adherencia.
	var deceleracion := minf(freno * 1.0, adherencia * G)
	velocidad = clampf(velocidad - deceleracion * dt, 0.0, v_max * 1.02)
	posicion += velocidad * dt
