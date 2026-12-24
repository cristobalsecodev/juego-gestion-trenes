"""Renfe 289-020: geometria de la 269 con lo que las distingue.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, cabina 1 hacia -Y, Z = 0 en la cabeza del carril."""
import os, sys, base
import texturas
t = open(base.B269+'/modelo.py', encoding='utf-8').read(); a = t.index("    # ---- emblema alado de RENFE"); b = t.index("    # ---- hueco del enganche, gancho y husillo"); EMBLEMA = """    # ---- emblema de alas, con el numero antiguo
    if d2:
        c = F(0, 2.42); n = V((0, -1, .045)); lamina(P, [F(x, 2.42+h, .021) for x, h in ((-.60, -.264), (.60, -.264), (.60, .264), (-.60, .264))], '#uv', n, UVR(tex.EMB)) if not d1 else None
        if d1:
            U = lambda x, h: tex.uv_rect(tex.EMB, .5+x/1.20, .5+h/.528); al_ = [(.58, .085), (.17, .085), (.17, .20), (-.17, .20), (-.17, .085), (-.58, .085), (-.56, .035), (-.25, .005), (-.19, -.06)]+[(-.175*cos(k), -.07-.175*sin(k)) for k in (.1+(pi-.2)*i/16 for i in range(17))]+[(.19, -.06), (.25, .005), (.56, .035)]
            for i in tessellate_polygon([[V((*q, 0)) for q in al_]]): lamina(P, [F(al_[k][0], 2.42+al_[k][1], .024) for k in i], '#uv', n, [U(*al_[k]) for k in i])
            for p, q in zip(al_, al_[1:]+al_[:1]): lamina(P, [F(p[0], 2.42+p[1], 0), F(q[0], 2.42+q[1], 0), F(q[0], 2.42+q[1], .024), F(p[0], 2.42+p[1], .024)], 'amarillo', (p[0]+q[0], 0, p[1]+q[1]))
"""
CAMBIOS = [(t[a:b], EMBLEMA, 1), ("((1.05, '$faro'), (.50, 'optroja'))", "((1.05, '$faro'), (.50, '$faro'))", 1), ("'amarillo' if x > 1 else 'negro', True)", "'amarillo', True)", 1), ("'Renfe_269'", "'Renfe_289'", 2), ("generar('Renfe_289', '269'", "generar('Renfe_289', '289'", 1), ("def materiales(sigla='269'", "def materiales(sigla='289'", 1), ("-.05, .008, 'gris')\n            if d1:", "-.05, .008, 'plata')\n            if d1:", 1), ("-.040)], 'gris', (s, 0, .6))", "-.040)], 'plata', (s, 0, .6))", 1), ("-.002), 'gris', .003)\n            else", "-.002), 'plata', .003)\n            else", 1)]
if __name__ == '__main__': base.derivar('modelo.py', CAMBIOS, globals())
