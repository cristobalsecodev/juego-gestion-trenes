"""Atlas 4096 de la Renfe 279-009: verde con linea amarilla y rejillas claras. Parte del de la 289."""
import base
base.de_la_289('texturas.py', 'base.derivar', globals()); CAMBIOS_ = main_()
base.cambia(CAMBIOS_, [("T_289_", "T_279_"), ("'289-020-0'", "'279-009-5'"), ("'8920'", "'7909'"), ("'84 t'", "'80 t'"), ("#17733a", "#2f7b45"), ("'plata':('#a9aeb0',.40,.5)", "'plata':('#b9a287',.55,.15)"), ("#8e959a", "#6d7d70"), ("L = (14, 30, 20)", "L = (206, 210, 202)"), ("'#9aa0a3', 6", "'#a89378', 6"), ("'.10, (230, 168, 28)'"[1:-1], ".125, (230, 168, 28)"), ("q(-.33, 0)", "q(-.42, 0)")])
base.derivar('texturas.py', CAMBIOS_, globals())
