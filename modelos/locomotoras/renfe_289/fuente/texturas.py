"""Atlas 4096 de la Renfe 289-020: verde con linea amarilla, como esta conservada. Parte del de la 269."""
import base
CAMBIOS = [("'gris':('#3d515d',.45,0),'amarillo':('#e8b812',.40,0)", "'gris':('#17733a',.30,0),'amarillo':('#17733a',.30,0),'plata':('#a9aeb0',.40,.5),'linea':('#e6a81c',.4,0)", 1), ("'faldon':('#35454f',.5,0)", "'faldon':('#17191a',.45,0)", 1), ("'cofre':('#434f55',.6,.1)", "'cofre':('#1f2223',.55,.1)", 1), ("'techo':('#584f43',.85,0)", "'techo':('#2c5a3a',.8,0)", 1), ("'bastidor':('#2c2e2f',.72,.1)", "'bastidor':('#1c1d1e',.6,.1)", 1),
 ("EMB = (3400, 1310, 420, 150)", "EMB = (1400, 3480, 1000, 440)", 1), ("T_269_", "T_289_", 3), ("d = np.clip(.05+.035*m", "d = .45*np.clip(.05+.035*m", 1), ("d = np.clip(.06+.04*m", "d = .45*np.clip(.06+.04*m", 1), ("'#46535a', 3", "'#a9aeb0', 3", 1), ("'#4a3a33', 6", "'#9aa0a3', 6", 1), ("'oxido':('#4d3024',.8,.1)", "'oxido':('#8e959a',.45,.5)", 1),
 ("c = mix(c, F, aa(ZL-Z))\n", "c = mix(c, rgb(PAL['linea'][0]), np.minimum(aa(Z-ZA), aa(ZA+.095-Z))); c = mix(c, F, aa(ZL-Z))\n", 1), ("ZL, ZT, YC = 1.54, 3.45, 6.30", "ZA = 2.40; ZL, ZT, YC = 1.54, 3.45, 6.30", 1),
 ("c = mix(np.broadcast_to(A, X_.shape+(3,)), F, aa(ZL-Zf))", "c = mix(np.broadcast_to(A, X_.shape+(3,)), rgb(PAL['linea'][0]), np.minimum(np.minimum(aa(Zf-ZA), aa(ZA+.095-Zf)), aa(np.abs(X_)-.72))); c = mix(c, F, aa(ZL-Zf))", 1),
 ("texto(im, q(-.36, 0)[0], q(0, 1.61)[1], '269-038-6', .105, (28, 30, 30))", "texto(im, q(-.33, 0)[0], q(0, 1.98)[1], '289-020-0', .10, (230, 168, 28))", 1)]
# rotulos del costado: placa ovalada junto a la cabina, matricula amarilla y placas bajo la ventana central
ROT = """        AM = (230, 168, 28); x = 1 if r else -1
        for cx, cz in ((x*7.25, 2.14),):
            dr.rounded_rectangle((X(cx-.21), Q(cz+.075), X(cx+.21), Q(cz-.075)), int(.075*K), fill=(222, 224, 220), outline=(30, 32, 34), width=4); texto(im, X(cx-.165), Q(cz-.045), '8920', .09, (40, 44, 48))
        texto(im, X(x*7.75 if r == 0 else 7.55), Q(1.86), 'T', .11, AM); texto(im, X(x*7.35 if r == 0 else 7.15), Q(1.60), '1' if r == 0 else '2', .11, AM); a = .30 if r else -99
        texto(im, X(a), Q(2.20), '289-020-0', .085, AM, .92); dr.rectangle((X(a+.10), Q(2.09), X(a+.52), Q(1.97)), outline=AM, width=4); texto(im, X(a+.135), Q(1.995), 'RENFE', .07, AM, .95)
        dr.rounded_rectangle((X(a+.19), Q(1.90), X(a+.43), Q(1.68)), 12, fill=(168, 40, 28), outline=AM, width=4); texto(im, X(a+.225), Q(1.77), 'CAF', .05, AM, .95)
        for k in (.8, 5.6): dr.rectangle((X(x*k), Q(1.475), X(x*k+.28), Q(1.40)), outline=AM, width=2); texto(im, X(x*k+.03), Q(1.42), '84 t', .035, AM)
        sl = (slice(o, o+HS+8)"""
def main_():
    t = open(base.B269+'/texturas.py', encoding='utf-8').read(); a = t.index("        if r == 1:\n            x = X(1.40)"); b = t.index("        sl = (slice(o, o+HS+8)"); CAMBIOS.append((t[a:b]+"        sl = (slice(o, o+HS+8)", ROT, 1))
    a = t.index("im = Image.new('RGB', (gw, gh), tuple(int(v) for v in A*.93))"); b = t.index("col[gy:gy+gh, gx:gx+gw] = np.asarray(im, np.float32); rough[gy:gy+gh, gx:gx+gw] = .45")
    # emblema de alas de la 289: numero arriba, alas y escudo con el circulo de RENFE. 1,20 x 0,528 m
    CAMBIOS.append((t[a:b], "im = Image.new('RGB', (gw, gh), tuple(int(v) for v in A*.98)); dr = ImageDraw.Draw(im); s_ = gw/1.20; L = (14, 30, 20); O = lambda x, z: (gw/2+x*s_, gh/2-z*s_); Al = [(.58, .085), (.17, .085), (.17, .20), (-.17, .20), (-.17, .085), (-.58, .085), (-.56, .035), (-.25, .005), (-.19, -.06)]+[(-.175*np.cos(k), -.07-.175*np.sin(k)) for k in np.linspace(.1, np.pi-.1, 24)]+[(.19, -.06), (.25, .005), (.56, .035)]; dr.line([O(*p) for p in Al+Al[:2]], fill=L, width=9, joint='curve'); [dr.line([O(k*.20, .045), O(k*.54, .058)], fill=L, width=6) for k in (1, -1)]; dr.text(O(0, .137), '8920', font=F_(.085), fill=(205, 208, 200), anchor='mm'); dr.ellipse((*O(-.125, .045), *O(.125, -.205)), outline=L, width=8); dr.text(O(0, -.08), 'RENFE', font=F_(.052), fill=(205, 208, 200), anchor='mm'); ", 1))
    return CAMBIOS
base.derivar('texturas.py', main_(), globals())
