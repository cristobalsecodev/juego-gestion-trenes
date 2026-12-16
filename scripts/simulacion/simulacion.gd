class_name Simulacion
extends Node
## Reloj del mundo: avanza la simulación a paso fijo, independiente de los fotogramas,
## para que el juego se comporte igual en cualquier ordenador y se pueda acelerar el tiempo.

signal tick

const PASO := 0.1  ## segundos de juego por tick (10 por segundo)

var escala_tiempo := 1.0  ## 0 = pausa, 1 = tiempo real, 2, 4, 8...
var tiempo_juego := 0.0
var alfa := 0.0  ## fracción entre el último tick y el siguiente, para suavizar el movimiento
var trenes: Array[TrenSim] = []
var trazado: Trazado

var _acumulado := 0.0
var _posicion_anterior := {}


func _process(delta: float) -> void:
	_acumulado += delta * escala_tiempo
	var pasos := 0
	while _acumulado >= PASO and pasos < 80:
		for tren in trenes:
			_posicion_anterior[tren] = tren.posicion
			tren.paso(PASO, trazado.pendiente_en(tren.posicion))
		tiempo_juego += PASO
		_acumulado -= PASO
		pasos += 1
		tick.emit()
	if pasos == 80:
		_acumulado = 0.0  # el ordenador no da abasto: se pierde tiempo antes que congelarse
	alfa = _acumulado / PASO


## Posición del tren interpolada entre ticks, para dibujarlo sin saltos.
func posicion_suavizada(tren: TrenSim) -> float:
	var anterior: float = _posicion_anterior.get(tren, tren.posicion)
	return lerpf(anterior, tren.posicion, alfa)
