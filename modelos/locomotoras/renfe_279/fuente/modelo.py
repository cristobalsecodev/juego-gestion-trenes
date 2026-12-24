"""Renfe 279-009: geometria de la 269 con el escudo de la 289 y sus propios faros: tres abajo y tres en el techo.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, cabina 1 hacia -Y, Z = 0 en la cabeza del carril."""
import base
import texturas
base.de_la_289('modelo.py', 'if __name__', globals())
CAMBIOS = [tuple(q.replace("Renfe_289", "Renfe_279").replace("'289'", "'279'") if isinstance(q, str) else q for q in c) for c in CAMBIOS]
CAMBIOS = [c for c in CAMBIOS if c[0] not in ("((1.05, '$faro'), (.50, 'optroja'))", "'amarillo' if x > 1 else 'negro', True)")]          # sus faros de abajo son otros
corte = lambda a, b: t[t.index(a):t.index(b, t.index(a))]
CAMBIOS += [(corte("        # ---- faros del testero", "        # ---- pasamanos\n"), """        # ---- faros de abajo: uno por lado y otro en el centro, sobre su peana
        for x in ((1.05, 0.) if s > 0 else (1.05,)):
            o = FS(x, 1.86); d = V((0, -1, 0)); P.lathe(o+d*-.03, d, [(.105, 0), (.105, .10), (.118, .102), (.118, .125), (.095, .128), (.085, .09), (.05, .07)] if d2 else [(.105, 0), (.112, .12)], 20, 'plata', True)
            P.lathe(o+d*.045, d, [(.088, 0), (.086, .02), (.055, .034), (0, .040)] if d2 else [(.09, .04), (0, .062)], 16, '$faro')
            if d2: P.box(FS(x-.075, 1.70, -.01), FS(x+.075, 1.755, .07), 'plata', .006); [P.box(FS(x+k*.118-.012, 1.80, 0), FS(x+k*.118+.012, 1.90, .06), 'amarillo', .003) for k in (1, -1)]
""", 1),
 (corte("        # ---- aletas de chapa", "    # ---- faro alto en su capota"), """        # ---- faros del techo, uno en cada esquina
        o = V((s*1.03, -7.70, 3.775)); d = V((0, -1, 0)); P.lathe(o+V((0, .10, 0)), d, [(.0, -.03), (.09, 0), (.135, .05), (.14, .16), (.158, .162), (.158, .185), (.125, .188), (.115, .15), (.07, .13)] if d2 else [(.09, 0), (.14, .05), (.15, .185)], 22, 'amarillo', True)
        P.lathe(o+d*.055, d, [(.118, 0), (.115, .015), (.07, .035), (0, .042)], 18, '$faro'); P.box(o+V((-.05, -.02, -.22)), o+V((.05, .06, -.12)), 'amarillo', .006 if d1 else 0)
        if d2: P.lathe(o+d*.09, d, [(.135, 0), (.150, 0), (.150, .012), (.135, .012)], 20, 'alu', False); P.box(o+V((-.03, -.07, .13)), o+V((.03, .02, .185)), 'amarillo', .004)
""", 1),
 (corte("    # ---- faro alto en su capota", "    # ---- barra horizontal"), """    # ---- gran faro central
    o = V((0, -7.80, 3.89)); d = V((0, -1, 0)); P.lathe(o+V((0, .22, 0)), d, [(0, -.05), (.10, -.03), (.17, .03), (.20, .12), (.205, .30), (.228, .302), (.228, .345), (.195, .348), (.18, .30), (.10, .26)] if d2 else [(.10, 0), (.20, .10), (.215, .345)], 26, 'amarillo', True)
    P.lathe(o+d*.09, d, [(.185, 0), (.18, .02), (.11, .048), (0, .058)], 22, '$faro'); P.box(o+V((-.09, -.06, -.32)), o+V((.09, .10, -.17)), 'amarillo', .01 if d1 else 0)
    if d2: P.lathe(o+d*.125, d, [(.20, 0), (.222, 0), (.222, .015), (.20, .015)], 24, 'alu', False); P.box(o+V((-.04, -.11, .19)), o+V((.04, .06, .26)), 'amarillo', .005)
    if d1: P.tube([o+V((.04, .26, -.05)), (.10, -7.35, 3.70), (.40, -7.15, 3.66)], .012, 5, 'cable', bend=.05)
""", 1)]
if __name__ == '__main__': base.derivar('modelo.py', CAMBIOS, globals())
