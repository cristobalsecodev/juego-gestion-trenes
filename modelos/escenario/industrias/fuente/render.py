"""Renders de las industrias con su via y un tren cargando. Uso: python render.py [vista]...   Van a ../renders"""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from vista import *
SAL = AQUI+'/../renders/'; V_ = 'vagones/renfe_'; I = 'industrias/'
def esc(n, tren, y, de, a, lente=30, y0=-70, y1=90, suelo=(.13, .14, .08), mas=(), pose=None):
    def f():
        p = Playa(color=suelo); p.recta((0, y0, 0), 0-y0); p.recta((0, 0, 0), y1, lv=1); p.pon(I+n, 0, 0, pose=pose); [p.pon(*q) for q in mas]; p.tren(0, y, tren); p.luz(3.6, 48, 40); p.foto(SAL+n.lower()+'.jpg', de, a, lente, (1500, 850), 14)
    return f
L3, TT4, RR = 'locomotoras/renfe_333_3', V_+'tt4', V_+'rr92'; TR = 'mercancias/Pila_Troncos'
VISTAS = {
    'mina_carbon': esc('Mina_Carbon', [L3, TT4, TT4, TT4, TT4], 32, (-32, -52, 22), (26, -2, 11), 27), 'central_termica': esc('Central_Termica', [TT4]*5, 8, (-62, -95, 42), (42, 4, 40), 23, -110, 130, mas=[(I+'Torre_Refrigeracion', 60, 100), (I+'Torre_Refrigeracion', 150, 70)]),
    'alto_horno': esc('Alto_Horno', [TT4]*4, 22, (-34, -58, 26), (34, 0, 20), 24), 'aceria': esc('Aceria', [L3, V_+'mmb', V_+'mmb', V_+'mm2'], -20, (-40, -92, 26), (22, -12, 11), 27, -110, 110), 'chatarreria': esc('Chatarreria', [V_+'x7', V_+'x7', V_+'xx'], 18, (-14, -34, 15), (20, -2, 0), 30, mas=[('mercancias/Grua_Pinza', 0, 0)]),
    'mina_hierro': esc('Mina_Hierro', [L3, *['vagones/obb_fansx']*4], 32, (-30, -54, 24), (28, 0, 4), 30, suelo=(.22, .15, .11)),
    'cantera': esc('Cantera', [L3, V_+'t3', V_+'t3', V_+'t3'], 28, (-30, -54, 24), (28, 0, 4), 30, suelo=(.22, .19, .13)), 'cementera': esc('Cementera', [V_+'ttc9']*4, 28, (-48, -76, 36), (44, 0, 22), 27, -90, 110), 'aserradero': esc('Aserradero', [V_+'x8', V_+'x8', V_+'jj2', V_+'jj2'], -2, (-20, -48, 20), (26, -2, 0), 30), 'parque_madera': esc('Parque_Madera', [L3, V_+'xx', V_+'xx'], 34, (-15, -36, 11), (12, 0, 0), 30, mas=[('mercancias/Grua_Pinza', 0, -6)]),
    'refineria': esc('Refineria', [RR]*5, 40, (-50, -84, 38), (44, -2, 12), 30, -100, 120), 'parque_combustible': esc('Parque_Combustible', [L3, RR, RR, RR], 34, (-20, -42, 16), (24, 0, 2), 30), 'cooperativa': esc('Cooperativa', [L3, V_+'tt5', V_+'tt5', V_+'tt5'], 26, (-26, -48, 18), (22, -2, 10), 27), 'harinera': esc('Harinera', [V_+'tt5', V_+'tt5', V_+'jj2', V_+'jj2'], 32, (-30, -50, 18), (20, 0, 9.5), 27),
    'fabrica_abono': esc('Fabrica_Abono', [V_+'tt8']*4, 34, (-44, -72, 34), (42, 0, 20), 26, -90, 100), 'fabrica_automoviles': esc('Fabrica_Automoviles', [L3, V_+'jj5' if 0 else V_+'mmb', V_+'jj2', V_+'jj2'], 8, (-56, -100, 46), (48, 0, 0), 30, -130, 130), 'centro_logistico': esc('Centro_Logistico', [V_+'jj2']*4, 30, (-36, -74, 24), (28, 0, 2), 30, -90, 110), 'obra': esc('Obra', [L3, V_+'mm2'], 16, (-26, -46, 18), (24, 0, 18), 22), 'cuartel': esc('Cuartel', [L3, V_+'pmm', V_+'pmm'], 6, (-34, -66, 26), (38, 0, 0), 30, mas=[('modelos/cargas/carros/Leopard_2E', 28+7*i, -12, 180, -.67) for i in range(3)]),
    'puerto': lambda: puerto()}
def puerto():
    p = Playa(color=(.14, .15, .13), suelo=None); [p.pon(I+'Muelle_Puerto', 0, 24*i) for i in range(-4, 6)]; p.recta((0, -96, 0), 240); p.recta((-4.5, -96, 0), 240); p.pon(I+'Grua_Puerto', 0, 0, pose={'Carro': (12, 0, 0)}); p.pon(I+'Grua_Puerto', 0, 48); C = 'contenedores/Contenedor_'
    p.tren(0, 45, [L3]+[(V_+'mmc3', ((C+'40_Azul', -3.05, 0), (C+'20_Rojo', 6.1, 0)))]*4); r = [(12+3*(i % 3), -30+13*(i//3 % 7), k, ('40_Verde', '40_Azul', '20_Renfe', '20_Gris', '20_Rojo')[(i*3+k) % 5]) for i in range(21) for k in range(1+(i*7) % 3)]; [p.pon('modelos/cargas/'+C+n, x, y, 0, -.65+2.591*k) for x, y, k, n in r]
    me = bpy.data.meshes.new('agua'); me.from_pydata([(-900, -900, -3.2), (-20, -900, -3.2), (-20, 900, -3.2), (-900, 900, -3.2)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('agua', me); p.sc.collection.objects.link(o); m = bpy.data.materials.new('agua'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.02, .07, .09, 1); b.inputs['Roughness'].default_value = .12; N, L = m.node_tree.nodes, m.node_tree.links; t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = .6; g = N.new('ShaderNodeNewGeometry'); L.new(g.outputs['Position'], t.inputs['Vector']); q = N.new('ShaderNodeBump'); q.inputs['Strength'].default_value = .25; L.new(t.outputs[0], q.inputs['Height']); L.new(q.outputs[0], b.inputs['Normal']); me.materials.append(m)
    me = bpy.data.meshes.new('tierra'); me.from_pydata([(-2.7, -900, -.7), (900, -900, -.7), (900, 900, -.7), (-2.7, 900, -.7)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('tierra', me); p.sc.collection.objects.link(o); m = bpy.data.materials.new('tierra'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.17, .16, .13, 1); me.materials.append(m)
    p.luz(3.6, 48, 40); p.foto(SAL+'puerto.jpg', (-34, -62, 26), (18, 14, 18), 24, (1500, 850), 14)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a: [VISTAS[n]() for n in a]
    else:
        import subprocess; ns = list(VISTAS); ps = [subprocess.Popen([sys.executable, __file__, *ns[i::2]]) for i in range(2)]; sys.exit(any([p.wait() for p in ps]))
