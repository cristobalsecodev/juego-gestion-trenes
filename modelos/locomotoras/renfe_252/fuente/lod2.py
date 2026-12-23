"""Vista lejana (LOD2) de Detalles y de los bogies, hecha a proposito con formas simples.
La reduccion automatica no sirve para estas piezas: son cientos de solidos pequenos y los deja en astillas y con caras del reves.
Aqui todo son solidos cerrados con las caras hacia fuera; solo faltan caras donde quedan metidas en otra pieza.
Lo usa finalizar.py. Suelto, rehace solo el LOD2 (GLB y coleccion del .blend) sin tocar LOD0 ni LOD1:
    python lod2.py [Renfe_252.blend] [carpeta_salida]"""
import bpy,bmesh,math,os,sys
AQUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,AQUI)
from geometria import *; from texturas import uv_rect,sw,GR,AD
from mathutils.bvhtree import BVHTree
pi=math.pi; ROT=Matrix.Rotation(pi,4,'Z'); CARAS=('x-','x+','y-','y+','z-','z+')
WS=[(-1.10,2.52),(1.10,2.52),(1.10,3.07),(.955,3.326),(-.955,3.326),(-1.10,3.07)]          # mismos huecos que en modelo.py
SW=roundpoly([(-8.63,2.568),(-7.988,2.568),(-7.988,3.199),(-8.47,3.199)],.08,1)
TL=[(-.226,3.36),(.226,3.36),(.226,3.665),(-.226,3.665)]; LB=[(.36,1.553),(1.042,1.553),(1.042,1.822),(.36,1.822)]

class Simple(Part):
    """Part que recuerda cada solido (para orientarlo), si es curvo (para suavizarlo) y que caras sobran por no verse"""
    def __init__(s): super().__init__(); s.solidos=[]; s.quitar=set(); s.arriba=set(); s.curvo=False
    def add(s,vs,fs,col,uvs=None): a=len(s.f); super().add(vs,fs,col,uvs); s.solidos.append((a,len(s.f),s.curvo))
    def caja(s,a,b,col,sin=(),R=None):
        n=len(s.f); a,b=[min(p) for p in zip(a,b)],[max(p) for p in zip(a,b)]; s.box(a,b,col,0,R); s.quitar|={n+CARAS.index(c) for c in sin}
    def cil(s,a,b,r,n,col,sin='',r2=None):              # sin: 'a' y/o 'b', las tapas que no se ven
        s.curvo=n>=5; s.cyl(a,b,r,n,col,r2); s.curvo=False; k=len(s.f); s.quitar|={k-2} if 'a' in sin else set(); s.quitar|={k-1} if 'b' in sin else set()
    def chapa(s,x0,x1,y0,y1,z,u):                       # antideslizante, mirando hacia arriba
        x0,x1=sorted((x0,x1)); s.arriba.add(len(s.solidos)); s.add([V((x0,y0,z)),V((x1,y0,z)),V((x1,y1,z)),V((x0,y1,z))],[(0,1,2,3)],'#ad',[[uv_rect(AD,a,b) for a,b in ((0,0),(u,0),(u,1),(0,1))]])
    def disco(s,o,d,r,n,col): o=V(o); u,w=s.frame(d); s.add([o+(u*math.cos(2*pi*(k+.5)/n)+w*math.sin(2*pi*(k+.5)/n))*r for k in range(n)],[tuple(range(n))],col)
    def aro(s,A,B,col): s.ring2(A,B,col)
    def muelle(s,a,b,r,n,vueltas,sin=''):               # cilindro con la textura de aletas de la rejilla: a distancia se lee como espiras
        i=len(s.f); s.cil(a,b,r,n,'muelle',sin); u0,u1=.30,.30+vueltas/57
        for k in range(n): s.uvq[i+k]=[uv_rect(GR,u,v) for u,v in ((u0,.2),(u0,.3),(u1,.3),(u1,.2))]

# ================= DETALLES =================
def cabina(P):
    # marcos: una banda sobre la chapa, 1,5 cm por fuera para salvar la caja reducida
    def frente(q,a,b,paso=9): q=subdiv(q,paso); P.aro([pf(x,z,.015) for x,z in offpoly(q,a)],[pf(x,z,.015) for x,z in offpoly(q,b)],'marco')
    frente(WS,-.022,.026,.56); frente(TL,-.008,.026); P.add([pf(x,z,.012) for x,z in ((-.03,2.53),(.03,2.53),(.03,3.32),(-.03,3.32))],[(0,1,2,3)],'marco')
    for x in (-.107,.107): P.disco(pf(x,3.512,-.012),(0,-.93,.18),.09,6,'lente')
    P.caja(pf(-.34,2.30,-.02)-V((.13,0,.035)),pf(-.34,2.30,.10)+V((.13,0,.035)),'negro',('y+',))
    for s in (1,-1):
        frente([(s*a,b) for a,b in LB],-.006,.02)
        for x,c in ((.905,'crema'),(.70,'optroja')): P.disco(pf(x*s,1.688,-.02),(0,-1,0),.095,6,c)
        P.add([pf(x*s,z,-.004) for x,z in ((.375,1.575),(.53,1.575),(.53,1.80),(.375,1.80))],[(0,1,2,3)],'grisclaro')
        P.aro(*[[ps(y,z,.012,s) for y,z in offpoly(SW,w)] for w in (-.012,.024)],'marco')
        P.cil(pf(.76*s,2.475,.02),pf(.985*s,2.93,.05),.014,3,'marco')
        # puerta: pasamanos y cerraduras
        for y in (-7.839,-6.967): x=ps(y,2.0).x*s; P.cil((x+.052*s,y,1.241),(x+.052*s,y,2.702),.019,4,'blanco')
        for z in (2.247,1.792):
            x=ps(-7.6,z).x*s; c=[(math.cos(pi*(k+.5)/3),math.sin(pi*(k+.5)/3)) for k in range(6)]
            P.aro(*[[V((x+.006*s,-7.6+r*a,z+r*b)) for a,b in c] for r in (.112,.152)],'blanco'); P.disco((x-.03*s,-7.6,z),(s,0,0),.055,6,'acero')
    a=pf(1.21,1.5,.02)+V((0,-.05,0)); P.cil(a-V((0,0,.13)),a+V((0,0,.14)),.052,6,'blanco')       # toma de corriente
    # --- traviesa, topes y enganche
    P.caja((-1.36,-9.60,.87),(1.36,-9.18,1.29),'negro'); P.caja((-1.30,-9.36,1.27),(1.30,-9.15,1.40),'cable',('z-',)); P.caja((-.30,-9.66,.88),(.30,-9.58,1.28),'cable',('y+',))
    P.caja((-.075,-9.98,1.02),(.075,-9.64,1.13),'bastidor',('y+',)); P.caja((-.035,-10.09,.98),(.035,-9.95,1.14),'hierro'); P.caja((-.06,-9.94,.37),(.06,-9.87,1.05),'hierro')
    BP=[(.665,1.06),(.79,.865),(1.33,.865),(1.375,.91),(1.375,1.235),(1.33,1.275),(.79,1.275)]
    for s in (1,-1):
        P.loft([[V(((x+(1.03-x)*k)*s,y,z+(1.065-z)*k)) for x,z in BP] for k,y in ((0,-10.08),(0,-10.165),(.45,-10.196))],'negro')
        P.caja((.80*s,-10.09,.915),(1.33*s,-9.58,1.27),'bastidor',('y-','y+','z+')); x0,x1=sorted((.70*s,1.385*s)); P.caja((x0,-10.09,1.262),(x1,-9.24,1.292),'negro',('z+',))
        P.chapa(x0,x1,-10.09,-9.24,1.292,1)
        P.caja((1.36*s,-10.06,.84),(1.40*s,-9.16,1.30),'bastidor'); P.caja((1.02*s,-9.66,1.28),(1.07*s,-9.56,1.42),'bastidor',('z-',))
        for x in (1.16,1.36): P.caja((x*s,-9.86,.50),((x+.035)*s,-9.62,.90),'negro',('z+',))
        P.caja((1.15*s,-9.88,.49),(1.41*s,-9.60,.515),'piso')
        for x,c,g in ((.42,'rojo',-1),(.54,'azul',1)):                              # mangas de freno
            P.caja(((x-.03)*s,-9.76,.78),((x+.03)*s,-9.58,.90),c,('y+',))
            P.tube([(x*s,-9.70,.82),((x+.03*g)*s,-9.88,.52),((x+.15*g)*s,-9.60,.44)],.028,3,'goma')
        # faldon delantero, su remate y estribos de acceso
        fr=lambda yt,yb: [V((x*s,y,z)) for x,y,z in ((1.428,yt,1.04),(1.428,yt,.60),(1.168,yb,.31),(.80,yb,.31),(.80,yt,1.04))]; P.loft([fr(-9.22,-9.22),fr(-7.67,-7.96)],'faldon')
        T=[(-9.205,1.036),(-9.205,.850),(-8.52,.850),(-7.10,1.036)]; P.loft([[V(((halfw(y)+o)*s,y,z)) for y,z in T] for o in (-.04,.004)],'gris')
        for y in (-7.62,-7.16): P.caja((1.36*s,y-.014,.45),(1.40*s,y+.014,1.04),'bastidor',('z+',))
        for z in (.445,.76): P.caja((1.20*s,-7.64,z),(1.43*s,-7.14,z+.03),'piso')
        P.caja((s*.89,-9.36,.10),(s*1.03,-9.30,.55),'bastidor',('z+',))
    q=[(-1.32,.90),(-1.30,.56),(-1.06,.24),(1.06,.24),(1.30,.56),(1.32,.90)]; P.loft([[V((x,-9.50+.05*x*x+(.86-z)*.16,z)) for x,z in q],[V((x,-9.20,z)) for x,z in q]],'negro')
    # --- techo
    techo=('z-',); zb=4.075
    for x,y,h,r in ((.53,-3.53,.27,.075),(0,-2.35,.27,.075),(0,-1.39,.27,.075),(0,-.40,.27,.075),(.10,-4.62,.30,.09),(.45,-4.40,.30,.09),(-.50,-4.55,.24,.075)): P.cil((x,y,3.76),(x,y,3.79+h),r,5,'aislador','a',r*.8)
    P.tube([(.36,-4.55,zb),(.53,-4.0,zb),(.53,-3.40,zb),(0,-2.55,zb),(0,.02,zb)],.018,3,'barra')
    if P.M[0][0]>0:                                    # disyuntor, solo en un extremo
        P.curvo=True; P.lathe((-.47,-1.86,3.76),(0,0,1),[(.13,0),(.21,.10),(.13,.17),(.21,.24),(.13,.31),(.21,.38),(.12,.45)],8,'aislclaro'); P.curvo=False; P.quitar.add(len(P.f)-2); P.tube([(-.47,-1.86,4.19),(0,-1.86,zb)],.016,3,'barra')
    P.caja((-.89,-3.76,3.76),(-.255,-2.77,3.816),'bastidor',('z-','z+')); P.chapa(-.89,-.255,-3.76,-2.77,3.816,.8)
    for a,b in (((-.93,-6.90),(.93,-6.84)),((-.93,-4.02),(.93,-3.96)),((-.93,-6.84),(-.87,-4.02)),((.87,-6.84),(.93,-4.02))): P.caja((*a,3.76),(*b,3.837),'gris',techo)
    P.caja((-.22,-4.86,3.76),(.62,-4.24,3.83),'bastidor',techo); P.caja((.02,-4.70,4.08),(.18,-4.54,4.20),'alu'); P.caja((.38,-4.47,4.08),(.52,-4.33,4.16),'alu')
    for s in (1,-1): P.caja((s*1.09,-6.55,3.74),(s*1.115,0,3.80),'gris',('z-','y+'))
    P.caja((-.86,-6.72,3.78),(-.60,-6.44,4.13),'grisclaro',('z-',))
    z=float(bis(lambda z:f(0,-7.62,z),3,5)); P.cil((0,-7.62,z-.05),(0,-7.63,z+.04),.19,8,'gris','a',.15); P.caja((.55,-7.35,3.90),(.72,-7.24,4.075),'gris',techo)
    # rejilla doble: un plano con aletas a lo largo, en la boca del hueco
    n=V((.821,0,.571)); t=V((-.571,0,.821)); y0=-6.482+1.2964*6+.03; y1=y0+2*1.2964-.06; c=V((1.293,0,3.5)); c-=n*((c.x-1.492)*.821+(c.z-3.22)*.571+.012)
    P.add([c+t*q+V((0,y,0)) for q,y in ((-.27,y0),(-.27,y1),(.27,y1),(.27,y0))],[(0,1,2,3)],'#gr',[[uv_rect(GR,a,b) for a,b in ((.30,0),(.30,1),(.475,1),(.475,0))]])
    # --- lo que se adivina por el parabrisas
    P.caja((-1.2,-9.2,1.95),(1.2,-8.72,2.38),'mesa',('z-',))
    for x in (.62,-.6): P.caja((x-.24,-8.10,1.95),(x+.24,-7.98,3.0),'asiento',('z-',))

def centro(P):
    P.caja((-1.38,-9.1,.98),(1.38,9.1,1.036),'negro',('z+',)); P.caja((-.5,-2.6,.35),(.5,2.6,1.0),'negro',('z+',))
    for y in (-2.62,2.62): P.caja((-1.25,y-.05,.45),(1.25,y+.05,1.0),'negro',('z+',))
    for s in (1,-1):
        pr=lambda k: [V((x*s,y*k,z)) for x,y,z in ((1.458,2.52,1.036),(1.458,2.52,.66),(1.163,2.20,.30),(.3,2.20,.30),(.3,2.52,1.036))]; P.loft([pr(-1),pr(1)],'faldon')
        for y in (-5.87,-4.63,4.63,5.87): P.caja((1.425*s,y-.045,.74),(1.445*s,y+.045,1.036),'faldon',('z+','x-' if s>0 else 'x+'))
        for y in (-2.86,2.86): P.caja((1.0*s,y-.16,.52),(1.40*s,y+.16,1.0),'negro',('z+',))

# ================= BOGIE =================
def bogie(P):
    for s in (1,-1):
        X0,X1=1.06*s,1.24*s
        for y0,y1,z0,z1,sin in ((-2.05,-1.02,.86,.985,('y+',)),(1.02,2.05,.86,.985,('y-',)),(-.78,.78,.36,.50,())): P.caja((X0,y0,z0),(X1,y1,z1),'bastidor',sin)
        for k in (1,-1): P.prism([(k*.70,.36),(k*.70,.50),(k*1.02,.985),(k*1.12,.985),(k*1.12,.86)],'x',X0,X1,'bastidor')
        P.caja((1.0*s,-.36,.47),(1.40*s,.36,.505),'bastidor')
        for y in (-.165,.165): P.muelle((1.235*s,y,.49),(1.235*s,y,1.02),.135,8,6.2,'ab')         # suspension secundaria; arriba entra en el bajo de la caja
        P.cil((1.33*s,-.50,.40),(1.33*s,-.50,1.01),.042,6,'bastidor','b')                          # amortiguador vertical y antilazo
        P.cil((1.36*s,.50,.80),(1.36*s,1.12,.80),.045,6,'cable','ab'); P.caja((1.24*s,1.08,.72),(1.406*s,1.17,.90),'bastidor'); P.caja((1.24*s,.44,.74),(1.406*s,.54,1.0),'bastidor',('z+',))
        for y in (-1.5,1.5):
            i=-1 if y<0 else 1; P.cil((1.02*s,y,.625),(1.22*s,y,.625),.172,8,'bastidor'); P.cil((1.20*s,y,.625),(1.27*s,y,.625),.06,6,'acero' if (y>0)==(s>0) else 'negro','a')
            for k in (1,-1):
                P.prism([(y+k*.04,.475),(y+k*.13,.565),(y+k*.42,.40),(y+k*.42,.31),(y+k*.27,.325)],'x',1.05*s,1.19*s,'bastidor')
                P.muelle((1.13*s,y+k*.335,.39),(1.13*s,y+k*.335,.90),.095,6,6.5,'b'); P.caja((.78*s,y+k*.66,.42),(.90*s,y+k*.795,.97),'polvo')
            P.cil((1.245*s,y-i*.36,.355),(1.245*s,y-i*.80,.42),.032,4,'bastidor'); P.cil((1.29*s,y+i*.30,.38),(1.255*s,y+i*.49,.90),.034,4,'negro')
            P.caja((1.02*s,i*1.96,.62),(1.22*s,i*2.12,.98),'bastidor'); P.tube([(1.0*s,i*2.08,.66),(.95*s,i*2.10,.40),(.86*s,i*2.02,.139)],.02,3,'acero')
    P.caja((-1.07,-.32,.40),(1.07,.32,.72),'bastidor')
    for y in (-2.0,2.0): P.caja((-1.07,y-.05,.865),(1.07,y+.05,.97),'bastidor',('x-','x+'))
    for k in (1,-1): P.cil((-.60,k*.93,.66),(.60,k*.93,.66),.29,8,'negro')

# ================= MALLAS =================
def malla(P,nombre,mat,origen=(0,0,0)):
    """solidos cerrados: volumen positivo; bandas y planos sueltos: del lado de la normal de la carroceria, y las chapas hacia arriba"""
    F=[list(q) for q in P.f]; UV={i:list(q) for i,q in P.uvq.items()}
    for h,(a,b,_) in enumerate(P.solidos):
        ar={}
        for q in F[a:b]:
            for i,j in zip(q,q[1:]+q[:1]): ar[(i,j)]=ar.get((i,j),0)+1
        assert all(n==1 for n in ar.values()),f'{nombre}: caras vecinas con giro distinto en {P.v[F[a][0]]}'
        if all((j,i) in ar for i,j in ar): c=P.v[F[a][0]]; t=sum((P.v[q[0]]-c).dot((P.v[q[k]]-c).cross(P.v[q[k+1]]-c)) for q in F[a:b] for k in range(1,len(q)-1))
        else: t=sum((P.v[q[k]]-P.v[q[0]]).cross(P.v[q[k+1]]-P.v[q[0]]).dot(V((0,0,1)) if h in P.arriba else grad(P.v[q[0]])) for q in F[a:b] for k in range(1,len(q)-1))
        assert abs(t)>1e-9,f'{nombre}: solido sin volumen en {P.v[F[a][0]]}'
        if t<0:
            for i in range(a,b): F[i].reverse(); UV[i]=UV[i][::-1] if i in UV else None
    curvo=[c for a,b,c in P.solidos for _ in range(a,b)]; ok=[i for i in range(len(F)) if i not in P.quitar]
    me=bpy.data.meshes.new(nombre); me.from_pydata([tuple(v-V(origen)) for v in P.v],[],[F[i] for i in ok]); me.materials.append(mat); uv=me.uv_layers.new(name='UVMap')
    for p,i in zip(me.polygons,ok):
        p.use_smooth=True
        for k,li in enumerate(p.loop_indices): uv.data[li].uv=UV[i][k] if UV.get(i) else sw(P.c[i])
    bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    for e in bm.edges: e.smooth=len(e.link_faces)==2 and all(curvo[ok[q.index]] for q in e.link_faces) and e.calc_face_angle(4)<math.radians(75)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(me); bm.free(); return me

def oclusion(objs,entorno):
    """la misma oclusion que modelo.py, pero por esquina y medida un poco hacia dentro de la cara: los vertices de estas piezas suelen quedar metidos en otras"""
    vv=[]; ff=[]; dirs=[]
    for o in entorno: b=len(vv); vv+=[o.matrix_world@v.co for v in o.data.vertices]; ff+=[[b+i for i in p.vertices] for p in o.data.polygons]
    bvh=BVHTree.FromPolygons(vv,ff)
    for i in range(20): z=1-(i+.5)/20; r=math.sqrt(1-z*z); dirs.append(V((r*math.cos(i*2.39996),r*math.sin(i*2.39996),z)))
    for o in objs:
        me=o.data; at=me.color_attributes.new('AO','BYTE_COLOR','CORNER'); mw=o.matrix_world; r3=mw.to_3x3()
        for p in me.polygons:
            n=(r3@p.normal).normalized(); q=n.to_track_quat('Z','Y'); c=mw@p.center
            for li,vi in zip(p.loop_indices,p.vertices):
                w=(mw@me.vertices[vi].co).lerp(c,.25)+n*.006; hit=tot=0
                for d in dirs:
                    D=q@d; h=bvh.ray_cast(w,D,.7); tot+=d.z
                    if h[0] is not None: hit+=d.z*(1-h[3]/.7)
                    elif D.z<-.3: hit+=d.z*.35
                a=1-.72*hit/tot; at.data[li].color=(a,a,a,1)
        me.color_attributes.active_color=at

def rehacer(col):
    """cambia las mallas de Detalles_LOD2, Bogie_1_LOD2 y Bogie_2_LOD2 dentro de la coleccion LOD2"""
    bpy.context.view_layer.update(); O=col.objects; det,b1,b2=(O[n+'_LOD2'] for n in ('Detalles','Bogie_1','Bogie_2')); mat=next(m for m in det.data.materials if m.name=='M_252')
    D=Simple()
    for M in (Matrix(),ROT): D.M=M; cabina(D)
    D.M=Matrix(); centro(D); B=Simple(); bogie(B); viejas={det.data,b1.data}
    det.data=malla(D,'Detalles_LOD2_s',mat); b1.data=b2.data=malla(B,'Bogie_1_LOD2_s',mat,(0,0,.625))
    for m in viejas: bpy.data.meshes.remove(m)
    det.data.name,b1.data.name='Detalles_LOD2','Bogie_1_LOD2'; oclusion((det,b1),[o for o in O if o.type=='MESH' and not o.name.startswith('Cristales')])

def exportar(col,ruta,anim=False):
    for o in bpy.data.objects: o.select_set(False)
    for o in col.objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=ruta,export_format='GLB',use_selection=True,export_yup=True,export_apply=False,export_image_format='JPEG',export_jpeg_quality=92,export_animations=anim,export_animation_mode='NLA_TRACKS',export_tangents=False,export_attributes=False,export_extras=False)
def tris(col):
    n={}
    for o in col.objects:
        if o.type=='MESH': o.data.calc_loop_triangles(); n[o.name]=len(o.data.loop_triangles)
    return n

if __name__=='__main__':
    a=sys.argv[1:]; b=os.path.abspath(a[0]) if a else AQUI+'/Renfe_252.blend'; sal=os.path.abspath(a[1]) if len(a)>1 else os.path.dirname(AQUI)
    bpy.ops.wm.open_mainfile(filepath=b); c=bpy.data.collections['LOD2']; vl=bpy.context.view_layer.layer_collection.children['LOD2']; vl.hide_viewport=False; rehacer(c)
    t=tris(c); print(t,'TOTAL',sum(t.values())); assert sum(t.values())<=9000,'pasa del tope de 9 000'
    exportar(c,sal+'/Renfe_252_LOD2.glb'); vl.hide_viewport=True
    for o in bpy.data.objects: o.select_set(False)
    bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=b,compress=True)
