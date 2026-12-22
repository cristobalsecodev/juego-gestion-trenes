"""Escribe las piezas y main.asm de 3D Builds. Uso: python ensamblaje_3dbuilds.py <carpeta project/>  y luego importar salida/imp/*.stl"""
import os,glob,subprocess,json,re
import sys; AQUI=os.path.dirname(os.path.abspath(__file__)); SAL=AQUI+'/salida'; R=sys.argv[1].rstrip('/')+'/'; keep={'design.json','try_it.tab.txt','manifest.txt','change.json','saved-views.json'}
for p in os.listdir(R):
    if p not in keep: os.remove(R+p)
st='1018 steel'
# archivo: (titulo, material, masa kg, color, usos)  usos: '1'=una vez, 'c'=dos cabinas, 'b'=bogies, 'p'=pantografos
D={
'caja_blanca':('Caja blanca',st,22000,'#eceeec','1'),'caja_gris':('Caja gris',st,9000,'#59666a','1'),'bandas':('Bandas moradas',st,600,'#833a68','1'),
'huecos_negros':('Huecos interiores',st,200,'#3a3d3f','1'),'cazoletas':('Cazoletas de puerta e izado',st,60,'#c6b78f','1'),
'bajos_gris':('Cajón central',st,10000,'#7f898a','1'),'bajos_negro':('Bastidor inferior',st,6000,'#4b4c4b','1'),
'marcos_todo':('Marcos de ventanas','EPDM rubber',40,'#3a3c3e','c'),'cristales':('Cristales','Glass',90,'#2c373d','c'),'interior_todo':('Interior de cabina','PA12',300,'#5d6668','c'),
'accesorios_blanco':('Pasamanos',st,60,'#e6e8e6','c'),'accesorios_gris':('Asideros frontales',st,5,'#59666a','c'),'accesorios_metal':('Cerraduras y herrajes',st,20,'#a9adaf','c'),'accesorios_negro':('Limpias y bocinas',st,30,'#3a3c3e','c'),
'faros_blanco':('Lamas de los faros',st,3,'#e6e8e6','c'),'faros_negro':('Cajas de los faros',st,20,'#3a3c3e','c'),'faros_optica':('Parábolas de los faros','Glass',8,'#d5dadd','c'),
'opticas_blancas':('Luces blancas','Polycarbonate',2,'#ffe2b0','c'),'opticas_rojas':('Luces rojas','Polycarbonate',2,'#b5252b','c'),'numeracion':('Numeración','PA12',1,'#4a5054','c'),
'testero_negro':('Testero y topes',st,2500,'#4d4e4e','c'),'testero_metal':('Herrajes del testero',st,60,'#8b8e90','c'),'testero_rojo':('Llaves rojas',st,4,'#b5252b','c'),'testero_azul':('Llaves azules',st,4,'#2358a5','c'),
'faldones_faldon':('Faldones',st,350,'#7f898a','c'),'faldones_gris':('Cuñas de faldón',st,60,'#59666a','c'),'faldones_metal':('Estribos',st,40,'#a0a4a6','c'),'faldones_negro':('Soportes de estribo',st,40,'#4b4c4b','c'),
'techo_gris':('Bastidor del techo',st,350,'#59666a','c'),'techo_rejilla':('Rejillas de aletas',st,300,'#454b4e','c'),'techo_grisclaro':('Rejilla de lamas',st,60,'#98a0a3','c'),'techo_aislador':('Aisladores','Porcelain',80,'#6e3a30','c'),
'techo_barra':('Barra de alta tensión','C110 copper',30,'#8a3a33','c'),'techo_metal':('Seccionador',st,60,'#a0a4a6','c'),'techo_negro':('Trampillas de techo',st,80,'#4b4c4b','c'),'pasamuros_todo':('Pasamuros de alta tensión','Porcelain',90,'#c6c3ba','h'),
'bogie_bastidor':('Bastidor de bogie',st,8000,'#575653','b'),'bogie_muelles':('Muelles','Spring steel',500,'#8a8a84','b'),'bogie_metal':('Bielas y herrajes',st,200,'#a0a4a6','b'),'bogie_equipo':('Motores y freno',st,2500,'#474a4c','b'),
'panto_base':('Base de pantógrafo',st,80,'#8f9596','p'),'panto_aisladores':('Aisladores de pantógrafo','Porcelain',12,'#6e3a30','p'),'panto_brazo_inferior':('Brazo inferior',st,35,'#8f9596','p'),'panto_brazo_superior':('Brazo superior',st,22,'#8f9596','p'),
'panto_mesilla':('Mesilla','6061-T6',14,'#8f9596','p'),'panto_frotadores':('Frotadores','Graphite',4,'#3a3c3e','p')}
src={'opticas_blancas':'faros_faro','opticas_rojas':'faros_piloto'}
dens={'EPDM rubber':'0.0011','Glass':'0.0025','Polycarbonate':'0.0012','Porcelain':'0.0024','C110 copper':'0.00894','Spring steel':'0.00785','Graphite':'0.0018'}
os.makedirs(SAL+'/imp',exist_ok=True)
for q in glob.glob(SAL+'/imp/*'): os.remove(q)
L1,L2,YB,ZP=1560,2158,-5850,3990
fr={'panto_base':[f'frame pivote = place(origin: [0, {YB}, {ZP}], z: [-1, 0, 0], x: [0, -1, 0])'],
 'panto_brazo_inferior':['frame raiz = place(origin: [0, 0, 0], z: [-1, 0, 0], x: [0, -1, 0])',f'frame punta = place(origin: [0, {-L1}, 0], z: [-1, 0, 0], x: [0, -1, 0])'],
 'panto_brazo_superior':['frame raiz = place(origin: [0, 0, 0], z: [-1, 0, 0], x: [0, -1, 0])',f'frame punta = place(origin: [0, {L2}, 0], z: [-1, 0, 0], x: [0, -1, 0])'],
 'panto_mesilla':['frame eje = place(origin: [0, 0, 0], z: [-1, 0, 0], x: [0, -1, 0])'],
 'bogie_bastidor':['frame eje_a = place(origin: [0, -1500, 625], z: [1, 0, 0], x: [0, 1, 0])','frame eje_b = place(origin: [0, 1500, 625], z: [1, 0, 0], x: [0, 1, 0])']}
for n,(t,m,kg,c,u) in D.items():
    os.system(f'cp "{SAL}/stl/{src.get(n,n)}.stl" "{SAL}/imp/m_{n}.stl"')
    made='bought' if m in('Glass','Polycarbonate','Porcelain','EPDM rubber','Spring steel','Graphite') else 'made by cut then weld'
    L=['partdown 2',f'part "{t}" {{',f'  material "{m}"'+(f' (density: {dens[m]} g/mm3)' if m in dens else ''),f'  mass {int(kg*1000)} g',f'  {made}',f'  color "{c}"','  // Malla traida del modelo de Blender',f'  forma = import("m_{n}.stl")']
    L+=['  '+x for x in fr.get(n,[])]+['  frame origen = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])','}']
    open(R+n+'.part.txt','w').write('\n'.join(L)+'\n')
s=open(AQUI+'/plantillas_3dbuilds/rodado.part.txt').read(); s=re.sub(r'color "#\w+"','color "#77716b"',s); open(R+'rodado.part.txt','w').write(s)
A=['partdown 2','assembly "Locomotora 252" {']; J=[]
def use(i,f): A.append(f'  use {i} = part("{f}.part")')
A.append('  // Caja por capas')
for n,d in D.items():
    if d[4]=='1':
        use(n,n)
        if n!='caja_blanca': J.append(f'  joint fija_{n} = fixed(caja_blanca.origen, {n}.origen, same_way: true)')
A.append('  // Elementos de cada cabina y mitad: 1 hacia -Y, 2 hacia +Y')
for n,d in D.items():
    for k in ((1,2) if d[4]=='c' else (1,) if d[4]=='h' else ()): use(f'{n}_{k}',n); J.append(f'  joint fija_{n}_{k} = fixed(cabina_{k}, {n}_{k}.origen, same_way: true)')
A.append('  // Rodadura')
for k in (1,2):
    for n,d in D.items():
        if d[4]=='b':
            use(f'{n}_{k}',n)
            if n!='bogie_bastidor': J.append(f'  joint fija_{n}_{k} = fixed(bogie_bastidor_{k}.origen, {n}_{k}.origen, same_way: true)')
for k in range(1,5): use(f'rodado_{k}','rodado')
A.append('  // Pantografos: el 1 plegado y el 2 en captacion')
for k in (1,2):
    for n,d in D.items():
        if d[4]=='p': use(f'{n}_{k}',n)
import math
ph=lambda d: math.degrees(math.acos((600+L1*math.cos(math.radians(d)))/L2)); T0,T1=4,26; r=(ph(T1)-ph(T0))/(T1-T0)
A+=['  frame cabina_1 = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])','  frame cabina_2 = place(origin: [0, 0, 0], z: [0, 0, 1], x: [-1, 0, 0])','  frame pivote_1 = place(origin: [0, -5250, 0], z: [0, 0, 1], x: [1, 0, 0])','  frame pivote_2 = place(origin: [0, 5250, 0], z: [0, 0, 1], x: [-1, 0, 0])']
for k in (1,2): J.append(f'  joint giro_bogie_{k} = revolute(pivote_{k}, bogie_bastidor_{k}.origen, same_way: true, limit: -3..3 deg)')
J.append('  joint rodadura = revolute(bogie_bastidor_1.eje_a, rodado_1.centro, same_way: true)')
J.append('  joint rodadura_2 = revolute(bogie_bastidor_1.eje_b, rodado_2.centro, same_way: true, follows: rodadura, ratio: 1)')
J.append('  joint rodadura_3 = revolute(bogie_bastidor_2.eje_b, rodado_3.centro, same_way: true, follows: rodadura, ratio: -1)')
J.append('  joint rodadura_4 = revolute(bogie_bastidor_2.eje_a, rodado_4.centro, same_way: true, follows: rodadura, ratio: -1)')
for k,t in ((1,T0),(2,T1)):
    p=ph(T0)+r*(t-T0)
    J+=[f'  joint fija_panto_{k} = fixed(cabina_{k}, panto_base_{k}.origen, same_way: true)',f'  joint fija_panto_ais_{k} = fixed(panto_base_{k}.origen, panto_aisladores_{k}.origen, same_way: true)',
     f'  joint pantografo_{k} = revolute(panto_base_{k}.pivote, panto_brazo_inferior_{k}.raiz, same_way: true, limit: 4..30 deg, at: {t} deg)',
     f'  joint codo_{k} = revolute(panto_brazo_inferior_{k}.punta, panto_brazo_superior_{k}.raiz, same_way: true, follows: pantografo_{k}, ratio: {-(1+r):.5f}, at: {-(t+p):.4f} deg)',
     f'  joint mesilla_{k} = revolute(panto_brazo_superior_{k}.punta, panto_mesilla_{k}.eje, same_way: true, follows: pantografo_{k}, ratio: {r:.5f}, at: {p:.4f} deg)',
     f'  joint fija_frotadores_{k} = fixed(panto_mesilla_{k}.origen, panto_frotadores_{k}.origen, same_way: true)']
A+=J+['  pose captando_atras = [pantografo_1: 4 deg, pantografo_2: 26 deg]','  pose plegados = [pantografo_1: 4 deg, pantografo_2: 4 deg]','}']
open(R+'main.asm.txt','w').write('\n'.join(A)+'\n')
tot=sum(d[2]*{'1':1,'h':1}.get(d[4],2) for d in D.values())+4*2600; print('masa t',tot/1000,'piezas',len(D)+1)

# ---- escena Try it
U=re.findall(r'use (\w+) = part','\n'.join(A)); t=json.load(open(AQUI+'/plantillas_3dbuilds/try_it.tab.txt')); S=t['design']['standIns']
N={u:(S[u] if u.startswith('rodado') else []) for u in U}; N['caja_blanca']=[{"box":[2960,19000,2100],"at":[0,0,2150]}]
t['design']={"hollow":[],"flexible":[u for u in U if u.startswith('bogie')],"finish":{"cristales_1":"glass","cristales_2":"glass","caja_blanca":"gloss","caja_gris":"gloss","bandas":"gloss"},"standIns":N}
json.dump(t,open(R+'try_it.tab.txt','w'),ensure_ascii=False,separators=(',',':'))
