"""Una entrada por cabina. Para un tren nuevo basta con anadir la suya: el interior se ajusta solo a la caja y a los cristales de su LOD0.
de: modelo del que se saca la forma, sin _LOD0.glb. familia: puesto de conduccion (ver comun/puestos.py). x: sitio del maquinista (negativo = derecha de la marcha).
Lo demas es opcional: suelo, fondo (y de la pared de atras), ojo_y, ojo_z, ayudante (x del segundo asiento), velocimetro (fondo de escala), colores..."""
def C(pared, zocalo, mesa, consola, mueble, asiento, suelo=(92, 94, 96), techo=(222, 222, 214)):
    return {'pared': (pared, .6, 0, 'grano'), 'zocalo': (zocalo, .6, 0, 'grano'), 'mesa': (mesa, .5, 0, 'grano'), 'consola': (consola, .6, 0, 'grano'), 'mueble': (mueble, .6, 0, 'grano'), 'asiento': (asiento, .85, 0, 'tela'), 'suelo': (suelo, .7, 0, 'estriado'), 'techo': (techo, .7, 0, 'grano'), 'parasol': ((52, 60, 56), .6, 0, 'grano')}
VERDE = C((176, 190, 170), (104, 128, 108), (92, 112, 98), (58, 62, 60), (120, 142, 124), (52, 46, 42)); CREMA = C((208, 200, 176), (142, 134, 112), (110, 106, 94), (52, 52, 52), (156, 148, 126), (70, 44, 34)); GRIS = C((196, 198, 194), (128, 134, 136), (112, 118, 120), (44, 45, 47), (140, 146, 148), (40, 52, 82))
AZUL = C((74, 122, 172), (62, 100, 142), (150, 158, 150), (66, 54, 50), (150, 158, 150), (48, 78, 140), (86, 84, 80)); AVE = C((206, 206, 202), (150, 156, 160), (134, 140, 148), (58, 50, 52), (146, 150, 154), (44, 58, 98)); CLARA = C((214, 216, 214), (150, 156, 160), (92, 98, 104), (40, 42, 46), (160, 166, 170), (36, 60, 110)); MODERNA = C((210, 212, 210), (120, 128, 134), (104, 110, 114), (36, 38, 41), (150, 156, 160), (34, 42, 58))
VAPOR = {**C((64, 82, 66), (44, 56, 46), (40, 40, 40), (30, 30, 31), (40, 40, 42), (90, 60, 36), (96, 76, 56), (186, 186, 172)), 'caldera': ((36, 37, 39), .5, .25, 'grano'), 'fuego': ((255, 120, 30), .9, 0, None), 'suelo': ((112, 90, 66), .85, 0, 'veta')}
CHAPA = lambda c: {**c, 'suelo': ((120, 122, 124), .5, .55, 'lagrima')}
L, U = 'modelos/locomotoras/', 'modelos/unidades/'
def loco(n, num, familia, vel, colores, **k): return {'de': f'{L}renfe_{n.lower()}/Renfe_{n}', 'nombre': f'Renfe {n.replace("_", ".")}', 'numero': num, 'familia': familia, 'velocimetro': vel, 'colores': colores, 'x': -.68, **k}
def unidad(n, c, num, familia, vel, colores, **k): return {'de': f'{U}renfe_{n.lower()}/Renfe_{n}_{c}', 'nombre': f'Renfe {n}', 'numero': num, 'familia': familia, 'velocimetro': vel, 'colores': colores, 'x': 0., **k}
def europea(carpeta, base, nombre, num, familia, vel, colores, **k): return {'de': f'{L}{carpeta}/{base}', 'nombre': nombre, 'numero': num, 'familia': familia, 'velocimetro': vel, 'colores': colores, 'x': -.68, **k}
ALEMANA = C((172, 176, 150), (112, 118, 98), (74, 78, 72), (52, 54, 52), (138, 142, 120), (44, 40, 38))
SUIZA = C((186, 194, 176), (118, 134, 118), (96, 104, 98), (56, 60, 58), (146, 156, 140), (58, 44, 36))
ITALIANA = C((142, 140, 112), (112, 104, 78), (92, 86, 66), (56, 54, 48), (128, 124, 98), (52, 42, 34))
BELGA = C((150, 166, 150), (104, 122, 106), (80, 92, 82), (52, 56, 53), (132, 146, 130), (48, 40, 34))
FRANCESA = C((168, 178, 172), (104, 118, 116), (62, 70, 72), (50, 53, 54), (128, 140, 136), (42, 40, 40))
RUSA = C((206, 208, 204), (128, 132, 134), (104, 108, 112), (50, 50, 50), (146, 150, 150), (84, 44, 38))
RUSA_D = C((184, 200, 182), (114, 128, 112), (88, 98, 90), (48, 50, 50), (138, 152, 136), (84, 44, 38))
RETICA = C((150, 154, 150), (112, 116, 114), (104, 108, 106), (58, 60, 60), (128, 132, 130), (52, 40, 32), (78, 74, 68), (150, 152, 148))
VAPOR_LNER = {**VAPOR, 'pared': ((46, 50, 60), .5, 0, 'grano'), 'zocalo': ((34, 37, 45), .5, 0, 'grano'), 'techo': ((150, 150, 144), .7, 0, 'grano')}
CABINAS = {
    # electricas clasicas
    'Renfe_269': loco('269', '269-038', 'clasica', 160, VERDE, ayudante=.70, esfuerzo=350), 'Renfe_279': loco('279', '279', 'clasica', 140, VERDE, ayudante=.70), 'Renfe_289': loco('289', '289', 'clasica', 140, VERDE, ayudante=.70), 'Renfe_251': loco('251', '251', 'clasica', 180, GRIS, ayudante=.70, fondo=-7.45),
    'Renfe_276': loco('276', '276', 'clasica', 120, CREMA, volante='laton', aro='laton', esferas='blancas', ayudante=.66), 'Renfe_278': loco('278', '278', 'americana', 120, CREMA, ayudante=.70, esferas='blancas', aro='laton', fondo=-5.75),
    # diesel
    'Renfe_319': loco('319', '319', 'americana', 140, VERDE, ayudante=.68), 'Renfe_321': loco('321', '321', 'americana', 140, VERDE, ayudante=.68, fondo=-6.35), 'Renfe_333': loco('333', '333', 'clasica', 160, GRIS, ayudante=.62, fondo=-7.45), 'Renfe_354': loco('354', '354-001', 'clasica', 200, CREMA, volante='negro', ayudante=.62),
    'Renfe_310': loco('310', '310-039', 'americana', 120, GRIS, x=-.72, planta=[(0, -5.33), (1.44, -5.33), (1.44, -3.22), (0, -3.22)], estrecha=[(2.0, 1.0), (3.12, 1.0), (3.63, .925), (4.1, .86)], suelo=2.08, ojo_z=3.60, fondo=-3.22), 'Renfe_303': loco('303', '10332', 'caseta', 60, VERDE, x=-.92, planta=[(0, .70), (1.33, .70), (1.33, 3.0), (0, 3.0)], suelo=1.90, ojo_y=1.62, ojo_z=3.46, fondo=3.0),
    # electricas y diesel modernas
    'Renfe_252': loco('252', '252-001', 'moderna', 250, AZUL, ayudante=.72, pantallas=('ambar', 'ertms', 'tren'), fondo=-7.10), 'Renfe_253': loco('253', '253-001', 'moderna', 160, MODERNA, x=-.45, digital=True, fondo=-6.46), 'Renfe_256': loco('256', '256-001', 'moderna', 140, MODERNA, x=-.40, digital=True, fondo=-8.65), 'Euro_4000': {**loco('335', '335-001', 'moderna', 140, MODERNA, x=-.42, digital=True, fondo=-8.05), 'de': L+'euro_4000/Euro_4000', 'nombre': 'Euro 4000'}, 'Renfe_333_3': loco('333_3', '333-301', 'moderna', 140, GRIS, x=-.45, fondo=-8.30),
    # vapor
    'Renfe_141F': {**loco('141F', '141F-2295', 'vapor', 120, VAPOR), 'de': L+'renfe_141f/Renfe_141F_Maquina', 'planta': [(0, 4.83), (1.0, 4.83), (1.49, 4.98), (1.50, 6.72), (0, 6.72)], 'x': -1.08, 'ojo_y': 6.0, 'ojo_z': 3.40, 'fondo': 6.72, 'caldera_y': 4.86, 'caldera_z': 3.72}, 'Renfe_151F': {**loco('151F', '151F-3101', 'vapor', 100, VAPOR), 'de': L+'renfe_151f/Renfe_151F_Maquina', 'planta': [(0, 5.96), (1.39, 5.96), (1.39, 7.90), (0, 7.90)], 'x': -1.05, 'ojo_y': 7.0, 'ojo_z': 3.28, 'fondo': 7.90, 'caldera_y': 5.98, 'caldera_z': 3.62},
    'Renfe_242F': {**loco('242F', '242F-2009', 'vapor', 160, VAPOR), 'de': L+'renfe_242f/Renfe_242F_Maquina', 'planta': [(0, 6.50), (1.08, 6.50), (1.42, 6.73), (1.42, 8.30), (0, 8.30)], 'x': -1.06, 'ojo_y': 7.5, 'ojo_z': 3.44, 'fondo': 8.30, 'caldera_y': 6.52, 'caldera_z': 3.80}, 'Renfe_282F': loco('282F', '282F-0421', 'vapor', 100, VAPOR, x=-1.10, planta=[(0, 2.79), (1.45, 2.79), (1.45, 5.01), (0, 5.01)], cerrada=True, ojo_y=3.95, ojo_z=3.34, fondo=5.01, caldera_y=2.81, caldera_z=3.62),
    # alta velocidad
    'Renfe_100_M': unidad('100', 'M', '100-001', 'alta', 300, CHAPA(AVE), volante=True, x=.0), 'Renfe_102_M': unidad('102', 'M', '102-001', 'alta', 350, CLARA), 'Renfe_103_E': unidad('103', 'E', '103-001', 'alta', 400, CLARA), 'Renfe_106_M': unidad('106', 'M', '106-001', 'alta', 400, MODERNA), 'Renfe_130_M': unidad('130', 'M', '130-001', 'alta', 300, CLARA),
    # cercanias y media distancia. 'tambien': otros coches con la misma cabina
    'Renfe_440_M': unidad('440', 'M', '440', 'clasica', 160, CREMA, x=-.80, ayudante=.80, tambien=['Rc']), 'Renfe_447_M': unidad('447', 'M', '447', 'clasica', 140, GRIS, x=-.55, ayudante=.65), 'Renfe_592_Mc': unidad('592', 'Mc', '592', 'clasica', 140, VERDE, x=-.82, ayudante=.82), 'Renfe_591_Mc': unidad('591', 'Mc', '591', 'clasica', 120, CREMA, x=-.60, volante='negro', esferas='blancas', aro='laton', tambien=['Rc']),
    'Renfe_449_A1': unidad('449', 'A1', '449-001', 'alta', 200, CLARA), 'Renfe_599_M': unidad('599', 'M', '599-001', 'alta', 200, CLARA), 'Renfe_594_M': unidad('594', 'M', '594-101', 'moderna', 180, CLARA, x=-.30), 'Renfe_594_G': unidad('594', 'G', '594-001', 'moderna', 180, CLARA), 'Renfe_Civia_A1': unidad('Civia', 'A1', '465-201', 'moderna', 160, MODERNA, x=-.25, digital=True, tambien=['A2']),
    # locomotoras europeas
    'DB_140': europea('db_140', 'DB_140', 'DB E 40', 'E 40 128', 'clasica', 150, ALEMANA, volante='negro', ayudante=.72, fondo=-5.20),
    'DB_103': europea('db_103', 'DB_103', 'DB 103', '103 113-7', 'clasica', 250, GRIS, volante='negro', ayudante=.62, x=-.62, fondo=-6.80),
    'SBB_Ae66': europea('sbb_ae66', 'SBB_Ae66', 'SBB Ae 6/6', '11411', 'clasica', 150, SUIZA, volante='negro', ayudante=-.68, x=.68, fondo=-6.70),
    'FS_E424': europea('fs_e424', 'FS_E424', 'FS E.424', 'E.424.243', 'clasica', 150, ITALIANA, volante='laton', ayudante=-.72, x=.72, fondo=-5.15),
    'FS_E636': europea('fs_e636', 'FS_E636', 'FS E.636', 'E.636.131', 'clasica', 150, ITALIANA, volante='laton', ayudante=-.72, x=.72, fondo=-6.52),
    'SNCB_54': europea('sncb_54', 'SNCB_54', 'SNCB 54', '5404', 'americana', 150, BELGA, volante='negro', ayudante=-.66, x=.66, fondo=-5.275),
    'MAV_M61': europea('mav_m61', 'MAV_M61', 'MÁV M61', 'M61.006', 'americana', 150, BELGA, volante='negro', ayudante=.66, x=-.66, fondo=-5.30),
    'OSE_A411': europea('ose_a411', 'OSE_A411', 'OSE A 411-430', 'A 420', 'clasica', 160, ALEMANA, volante='negro', ayudante=.52, x=-.52, fondo=-5.17),
    'OSE_A301': europea('ose_a301', 'OSE_A301', 'OSE A 301-310', 'A 304', 'americana', 140, BELGA, volante='negro', ayudante=.66, x=-.66, fondo=-5.04),
    'SNCF_BB15000': europea('sncf_bb15000', 'SNCF_BB15000', 'SNCF BB 15000', 'BB 15001', 'clasica', 200, FRANCESA, volante='negro', ayudante=-.62, x=.62, fondo=-5.79),
    'NS_1100': europea('ns_1100', 'NS_1100', 'NS 1100', '1110', 'clasica', 150, VERDE, volante='negro', ayudante=.62, x=-.62, fondo=-4.32),
    'RZD_ChS7': europea('rzd_chs7', 'RZD_ChS7', 'RZD ЧС7', 'ЧС7-014', 'clasica', 200, RUSA, volante='negro', ayudante=.66, x=-.66, fondo=-6.08),
    'RZD_2TE116': europea('rzd_2te116', 'RZD_2TE116', 'RZD 2ТЭ116', '2ТЭ116-1406', 'clasica', 120, RUSA_D, volante='negro', ayudante=.66, x=-.66, fondo=-7.39),
    'RZD_VL80': europea('rzd_vl80', 'RZD_VL80', 'RZD ВЛ80С', 'ВЛ80С-206', 'clasica', 150, RUSA_D, volante='negro', ayudante=.66, x=-.66, fondo=-5.71),
    'OBB_1163': europea('obb_1163', 'OBB_1163', 'ÖBB 1163', '1163 016-7', 'moderna', 120, GRIS, ayudante=.62, x=-.62, planta=[(0, -2.36), (.7, -2.34), (1.40, -2.26), (1.40, 1.36), (.7, 1.43), (0, 1.45)], suelo=1.80, ojo_z=3.12, fondo=1.45, ventanas_desde=2.9),
    'ZB_D10': europea('zb_d10', 'ZB_D10', 'Zillertalbahn D 10', 'D 10', 'clasica', 100, GRIS, ayudante=.55, x=-.55, planta=[(0, -3.125), (.55, -3.12), (1.065, -3.10), (1.065, -1.32), (.55, -1.295), (0, -1.29)], suelo=1.50, ojo_z=2.86, fondo=-1.29, ventanas_desde=2.2),
    'SBB_DE66': europea('sbb_de66', 'SBB_DE66', 'SBB De 6/6', '15301', 'clasica', 80, SUIZA, volante='laton', aro='laton', esferas='blancas', ayudante=-.60, x=.60, planta=[(0, -3.075), (.985, -3.075), (1.30, -2.52), (1.30, -1.75), (0, -1.75)], suelo=1.50, ojo_z=3.04, fondo=-1.75, ventanas_desde=2.4),
    'RHB_GE66': europea('rhb_ge66', 'RHB_GE66', 'RhB Ge 6/6 I', '414', 'clasica', 80, RETICA, volante='negro', aro='laton', esferas='blancas', x=.52, planta=[(0, -3.305), (.890, -3.305), (1.225, -2.80), (1.225, -2.05), (0, -2.05)], suelo=1.30, ojo_z=2.86, fondo=-2.05, ventanas_desde=2.1),
    'LNER_A4': {'de': L+'lner_a4/LNER_A4_Maquina', 'nombre': 'LNER A4', 'numero': '60007', 'familia': 'vapor', 'velocimetro': 200, 'colores': VAPOR_LNER, 'planta': [(0, 4.72), (.70, 4.72), (.72, 4.24), (1.27, 4.79), (1.27, 6.38), (0, 6.38)], 'x': .96, 'ojo_y': 5.70, 'ojo_z': 3.30, 'fondo': 6.38, 'caldera_y': 4.74, 'caldera_z': 3.62},
}
