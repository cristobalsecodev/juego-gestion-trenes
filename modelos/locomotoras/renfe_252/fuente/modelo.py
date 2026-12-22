"""Renfe 252: geometria completa, UV, normales analiticas, oclusion por vertice y animaciones.
Uso: python texturas.py && python modelo.py && python finalizar.py && python verificar.py   (con el modulo bpy)"""
import bpy, bmesh, os, sys, math, time, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI,'salida'); sys.path.insert(0,AQUI)
from geometria import *; import texturas as tex
from texturas import uv_side,uv_front,uv_roof,uv_rect,sw,GR,AD,CIF
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sin,cos,pi = math.sin,math.cos,math.pi
ROT = Matrix.Rotation(pi,4,'Z')

# ================= CAJA =================
def shell():
    xs = [i*.18 for i in range(-5,6)]; yc = -8.3
    ang = [math.radians(a) for a in (5,10,13,16,18.5,21,23.5,26,29,32.5,36.5,41,47,54,63,75)]
    ys = [-8.05,-7.8,-7.55,-7.35,-7.22,-7.13,-7.04,-6.9,-5.9,-5,-3,-1]
    ring = []                                    # (origen, direccion) recorrido antihorario visto desde arriba
    for x in xs: ring.append(((x,yc),(0,-1)))
    for a in ang: ring.append(((.9,yc),(sin(a),-cos(a))))
    for y in [yc]+ys: ring.append(((0,y),(1,0)))
    half = ring[:]
    left = [((-.9,yc),(-sin(a),-cos(a))) for a in ang][::-1]
    for y in ([yc]+ys)[::-1]: left_y = None
    ry = [((0,-y),(1,0)) for y in ([yc]+ys)[::-1]]
    ring1 = half + ry                                      # testero 1, lado +X completo
    rot = lambda q: ((-q[0][0],-q[0][1]),(-q[1][0],-q[1][1]))
    ring2 = [((.9,-yc),(sin(a),cos(a))) for a in ang][::-1]    # esquina +X de cabina 2
    side = ring1 + ring2
    full = side + [rot(q) for q in side]; n = len(full); h = n//2
    zs = [1.033,1.5,1.94,1.972,1.988,2.004,2.05,2.198,2.45,2.75,3.0,3.14,3.18,3.205,3.22,3.235,3.26,3.31,3.365,3.42,3.47,3.52,3.565,3.605,3.64,3.67,3.70,3.725,3.745,3.76]
    O = np.array([q[0] for q in full]); D = np.array([q[1] for q in full]); vs = []; fs = []
    for z in zs:
        t = bis(lambda t: f(O[:,0]+t*D[:,0], O[:,1]+t*D[:,1], z), np.zeros(n), np.full(n,2.6))
        vs += [V((O[i,0]+t[i]*D[i,0], O[i,1]+t[i]*D[i,1], z)) for i in range(n)]
    R = len(zs)
    for r in range(R-1):
        for i in range(n): fs.append((r*n+i, r*n+(i+1)%n, (r+1)*n+(i+1)%n, (r+1)*n+i))
    # techo
    top = (R-1)*n; key = {}
    def P(x,y):
        k = (round(x,4),round(y,4))
        if k not in key:
            z = float(bis(lambda z: f(x,y,z), 3.0, 4.6)); key[k] = len(vs); vs.append(V((x,y,z)))
        return key[k]
    fr = [.35,.65,.85,.95]
    def row(iR,iL):                               # fila transversal entre borde +X (iR) y -X (iL)
        a = vs[top+iL]; b = vs[top+iR]; y = a.y; out = [top+iL]
        for q in fr[::-1]: out.append(P(-.9+(a.x+.9)*q, y))
        for x in xs: out.append(P(x,y))
        for q in fr: out.append(P(.9+(b.x-.9)*q, y))
        return out+[top+iR]
    nx, na = len(xs), len(ang); base = nx+na; ny = len(ry)+len(ys)+1
    rows = []
    for j in range(ny):
        iR = base+j; iL = h+base+(ny-1-j); rows.append(row(iR,iL))
    for a,b in zip(rows,rows[1:]):
        for i in range(len(a)-1): fs.append((a[i],a[i+1],b[i+1],b[i]))
    def nose(sg, ring0, rowi):                    # sg=1 cabina 1
        cx = lambda x: x*sg; Y = yc*sg; r = rowi if sg==1 else rowi[::-1]   # r va de -x*sg a +x*sg
        mid = r[5:5+nx]; prev = mid; e = [top+ring0+i for i in range(nx)]
        for q in fr:
            cur = [P(cx(xs[i]), Y+(vs[e[i]].y-Y)*q) for i in range(nx)]
            for i in range(nx-1): fs.append((cur[i],cur[i+1],prev[i+1],prev[i]))
            prev = cur
        for i in range(nx-1): fs.append((e[i],e[i+1],prev[i+1],prev[i]))
        for s in (1,-1):
            c = V((.9*s*sg,Y,0)); ce = mid[-1] if s==1 else mid[0]
            col0 = [ce]+[P(c.x, Y+(vs[e[-1 if s==1 else 0]].y-Y)*q) for q in fr]+[e[-1 if s==1 else 0]]
            cols = [col0]
            for k in range(na):
                idx = top+(ring0+nx+k if s==1 else (ring0-1-k)%n); E = vs[idx]
                cols.append([ce]+[P(c.x+(E.x-c.x)*q, Y+(E.y-Y)*q) for q in fr]+[idx])
            last = r[5+nx-1:] if s==1 else r[:6][::-1]
            cols.append(list(last))
            for a,b in zip(cols,cols[1:]):
                for i in range(5):
                    q = [a[i],a[i+1],b[i+1],b[i]]
                    if i==0: q = [a[0],a[1],b[1]]
                    fs.append(tuple(q) if s==1 else tuple(q[::-1]))
    nose(1,0,rows[0]); nose(-1,h,rows[-1])
    fs.append(tuple(range(n))[::-1])
    me = bpy.data.meshes.new('caja'); me.from_pydata(vs,[],fs); me.validate(); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    print('shell',len(bm.faces),'abiertas',sum(e.is_boundary for e in bm.edges),'nm',sum(not e.is_manifold for e in bm.edges)); bm.to_mesh(me); bm.free()
    return me

CUT = ['#shell','negro','interior','crema','#panel','cortina','bastidor','gris']
def mats_for(me):
    for c in CUT:
        m = bpy.data.materials.get('cut_'+c) or bpy.data.materials.new('cut_'+c); me.materials.append(m)

# ventanas y huecos (coordenadas de cabina 1)
WS  = roundpoly([(-1.10,2.52),(1.10,2.52),(1.10,3.07),(.955,3.326),(-.955,3.326),(-1.10,3.07)],[.03,.03,.03,.03,.03,.03],2)
SW  = roundpoly([(-8.63,2.568),(-7.988,2.568),(-7.988,3.199),(-8.47,3.199)],[.08,.08,.08,.08],4)
LB  = lambda s: [(s*a,b) for a,b in ((.36,1.553),(1.042,1.553),(1.042,1.822),(.36,1.822))][::s]
TL  = [(-.226,3.36),(.226,3.36),(.226,3.665),(-.226,3.665)]
STEP= roundpoly([(-7.685,1.16),(-7.121,1.16),(-7.121,1.348),(-7.685,1.348)],.07,4)
SG = Matrix.Rotation(-math.atan2(.571,.821),3,'Y')        # inclinacion del costado del techo (+X)
GY = [-6.482+1.2964*i for i in range(10)]

def cutters():
    P = Part()
    # cavidad de cabina
    b=[(1.12,-9.46),(1.30,-9.02),(1.31,-7.9),(-1.31,-7.9),(-1.30,-9.02),(-1.12,-9.46)]; m=[(1.05,-9.10),(1.24,-8.82),(1.31,-7.9),(-1.31,-7.9),(-1.24,-8.82),(-1.05,-9.10)]; t=[(.92,-8.95),(1.08,-8.75),(1.15,-7.9),(-1.15,-7.9),(-1.08,-8.75),(-.92,-8.95)]
    P.loft([[V((x,y,1.93)) for x,y in b],[V((x,y,3.05)) for x,y in m],[V((x,y,3.40)) for x,y in t]],'interior')
    C = Part()
    def pr(poly,ax,a,b,col): C.parts.append((poly,ax,a,b,col))
    C.parts=[]
    pr(WS,'y',-10.2,-8.7,'negro')
    for s in (1,-1): pr(SW,'x',s*1.7,s*1.05,'negro')
    out=[P]
    for poly,ax,a,b,col in C.parts:
        q=Part(); q.prism(poly,ax,a,b,col); out.append(q)
    for s in (1,-1):
        q=Part(); y0=pf(.7*s,1.7).y; q.prism(LB(s),'y',-10.2,y0+.13,'negro'); out.append(q)
        q=Part(); q.prism(STEP,'x',s*1.7,s*1.2,'negro'); out.append(q)
        for zz in (2.247,1.792):                       # cazoletas de cerradura de la puerta
            q=Part(); q.cyl((s*1.7,-7.60,zz),(s*1.385,-7.60,zz),.135,20,'crema'); out.append(q)
        for y,z in ((-8.328,1.14),(-2.36,1.337)):
            q=Part(); q.cyl((s*1.7,y,z),(s*1.395,y,z),.085,16,'crema'); out.append(q)
    q=Part(); q.prism(TL,'y',-9.6,-8.86,'negro'); out.append(q)
    q=Part(); q.box((-2,-10.3,.9),(2,-9.195,1.35),'negro',0); out.append(q)
    n = V((.821,0,.571))
    for i,y in enumerate(GY):                            # rejillas del lado +X; la doble de lamas es 6-7
        if i==7: continue
        a=y+.045; w=1.2964*(2 if i==6 else 1)-.09; dep=.14 if i==6 else .022
        c=V((1.293,a+w/2,3.5)); c = c - n*(((c.x-1.492)*.821+(c.z-3.22)*.571))
        q=Part(); q.box(c+V((-dep,-w/2,-.262)),c+V((dep,w/2,.262)),'negro' if i==6 else '#panel',0,R=SG); out.append(q)
    return out
def tomesh(P,name,slots=CUT):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in P.v],[],P.f); mats_for(me)
    for p,c in zip(me.polygons,P.c): p.material_index=slots.index(c)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); return me
t0=time.time()
sh=bpy.data.objects.new('Caja',shell()); sc.collection.objects.link(sh); mats_for(sh.data)
cc=bpy.data.collections.new('cut'); sc.collection.children.link(cc); cu=cutters()
for M in (Matrix(),ROT):
    for q in cu:
        o=bpy.data.objects.new('c',tomesh(q,'c')); o.data.transform(M); cc.objects.link(o)
m=sh.modifiers.new('b','BOOLEAN'); m.operation='DIFFERENCE'; m.operand_type='COLLECTION'; m.collection=cc; m.solver='EXACT'; m.material_mode='TRANSFER' if hasattr(m,'material_mode') else m.material_mode
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(sh.evaluated_get(dg)); sh.modifiers.clear(); sh.data=me
for o in list(cc.objects): bpy.data.objects.remove(o)
bpy.data.collections.remove(cc)
from collections import Counter
print('boolean',len(me.polygons),Counter(p.material_index for p in me.polygons),round(time.time()-t0,1))

# ================= MATERIALES =================
def img(n,cs): i=bpy.data.images.load(f'{SAL}/{n}'); i.colorspace_settings.name=cs; i.pack(); return i
def mk(name,atlas=True):
    m=bpy.data.materials.new(name); m.use_nodes=True; return m,m.node_tree,m.node_tree.nodes['Principled BSDF']
M_P,nt,bs=mk('M_252'); N_=nt.nodes; L_=nt.links
tc=N_.new('ShaderNodeTexImage'); tc.image=img('T_252_Color.png','sRGB'); to=N_.new('ShaderNodeTexImage'); to.image=img('T_252_ORM.png','Non-Color'); tn=N_.new('ShaderNodeTexImage'); tn.image=img('T_252_Normal.png','Non-Color')
nm=N_.new('ShaderNodeNormalMap'); sp=N_.new('ShaderNodeSeparateColor'); va=N_.new('ShaderNodeVertexColor'); va.layer_name='AO'; mx=N_.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1
L_.new(tc.outputs[0],mx.inputs[6]); L_.new(va.outputs[0],mx.inputs[7]); L_.new(mx.outputs[2],bs.inputs['Base Color'])
L_.new(to.outputs[0],sp.inputs[0]); L_.new(sp.outputs[1],bs.inputs['Roughness']); L_.new(sp.outputs[2],bs.inputs['Metallic']); L_.new(tn.outputs[0],nm.inputs[1]); L_.new(nm.outputs[0],bs.inputs['Normal'])
for i,(n,p) in enumerate(((tc,(-900,300)),(to,(-900,0)),(tn,(-900,-300)),(va,(-600,450)),(mx,(-300,350)),(sp,(-500,0)),(nm,(-500,-300)))): n.location=p
M_G,nt,b=mk('M_Cristal'); b.inputs['Base Color'].default_value=(.012,.02,.024,1); b.inputs['Roughness'].default_value=.04; b.inputs['Alpha'].default_value=.62; M_G.surface_render_method='BLENDED'
M_F,nt,b=mk('M_Faro'); b.inputs['Base Color'].default_value=(1,.8,.55,1); b.inputs['Emission Color'].default_value=(1,.62,.28,1); b.inputs['Emission Strength'].default_value=2.2
MATS={'$cristal':M_G,'$faro':M_F}

def obj(P,name,parent=None,origin=(0,0,0),angle=32,rot=None):
    origin=V(origin); me=bpy.data.meshes.new(name); me.from_pydata([tuple(v-origin) for v in P.v],[],P.f)
    sl=[]; uv=me.uv_layers.new(name='UVMap')
    for p,c in zip(me.polygons,P.c):
        m=MATS.get(c,M_P)
        if m not in sl: sl.append(m); me.materials.append(m)
        p.material_index=sl.index(m); q=P.uvq.get(p.index); s=(0,0) if c[0]=='$' else sw(c) if c[0]!='#' else None
        for k,li in enumerate(p.loop_indices): uv.data[li].uv=q[k] if q else s
        p.use_smooth=True
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); o.location=origin
    bm=bmesh.new(); bm.from_mesh(me)
    for e in bm.edges:
        if len(e.link_faces)==2: e.smooth = e.calc_face_angle(4)<math.radians(angle)
        else: e.smooth=False
    bm.to_mesh(me); bm.free()
    if parent: o.parent=parent; o.location=origin-V(parent.get('org',(0,0,0)))
    o['org']=tuple(origin); return o

# ================= CABINA Y TECHO (se repite girado 180 grados) =================
def strip_front(P,poly,w0,w1,h,col,s0=-.01):
    A0=subdiv(poly,.14); a=[pf(x,z,s0) for x,z in offpoly(A0,w0)]; b=[pf(x,z,h) for x,z in offpoly(A0,w0)]; c=[pf(x,z,h) for x,z in offpoly(A0,w1)]; d=[pf(x,z,s0) for x,z in offpoly(A0,w1)]
    P.ring2(a,b,col,True);P.ring2(b,c,col,True);P.ring2(c,d,col,True)
def strip_side(P,s,poly,w0,w1,h,col,s0=-.01):
    A0=subdiv(poly,.14); fl=s<0
    L=[[ps(y,z,o,s) for y,z in offpoly(A0,w)] for w,o in ((w0,s0),(w0,h),(w1,h),(w1,s0))]
    for a,b in zip(L,L[1:]): P.ring2(a,b,col,not fl if False else fl==False)
def patch(P,poly,fn,col,n,flip=False):
    us=[p[0] for p in poly]; lo,hi=min(us)+1e-4,max(us)-1e-4; vs=[]
    ks=sorted(set([lo+(hi-lo)*i/n for i in range(n+1)]+[min(max(u,lo),hi) for u in us]))
    def cross(u):
        r=[]
        for i in range(len(poly)):
            a=poly[i];b=poly[(i+1)%len(poly)]
            if (a[0]-u)*(b[0]-u)<=0 and abs(a[0]-b[0])>1e-9: r.append(a[1]+(b[1]-a[1])*(u-a[0])/(b[0]-a[0]))
        return min(r),max(r)
    for u in ks:
        a,b=cross(u); vs+=[fn(u,a),fn(u,(a+b)/2),fn(u,b)]
    fs=[]
    for i in range(len(ks)-1):
        for j in (0,1):
            q=(3*i+j,3*i+3+j,3*i+4+j,3*i+1+j); fs.append(q[::-1] if flip else q)
    P.add(vs,fs,col)

def cab(P,G):
    # --- parabrisas
    strip_front(P,WS,-.022,.022,.010,'marco'); p=[(-.028,2.53),(.028,2.53),(.028,3.32),(-.028,3.32)]
    patch(P,p,lambda x,z:pf(x,z,.010),'marco',2)
    patch(G,offpoly(WS,-.01),lambda x,z:pf(x,z,-.008),'$cristal',14)
    # --- ventanillas y espejo escamoteable
    for s in (1,-1):
        strip_side(P,s,SW,-.012,.016,.008,'marco'); patch(G,offpoly(SW,-.01),lambda y,z:ps(y,z,-.010,s),'$cristal',3,flip=s<0)
        mp=roundpoly([(-8.905,2.718),(-8.66,2.718),(-8.565,3.119),(-8.905,3.119)],.02,2)
        strip_side(P,s,mp,-.02,.0,.016,'gris'); patch(P,offpoly(mp,-.02),lambda y,z:ps(y,z,.016,s),'gris',2,flip=s<0); strip_side(P,s,mp,.002,.010,.003,'marco')
        q=[(-8.655,2.955),(-8.607,2.955),(-8.571,3.105),(-8.655,3.105)]; patch(P,q,lambda y,z:ps(y,z,.019,s),'marco',1,flip=s<0)
    # --- limpiaparabrisas
    for s in (1,-1):
        a=pf(.76*s,2.475,.03); b=pf(.985*s,2.93,.055); P.cyl(pf(.76*s,2.475,-.01),pf(.76*s,2.475,.05),.028,10,'marco',bev=.006)
        P.tube([a,b],.011,6,'marco'); P.tube([pf(.79*s,2.475,.03),pf(1.0*s,2.90,.05)],.006,5,'marco')
        q=[pf((1.03-.02*k)*s,2.62+.125*k,.024) for k in range(5)]; P.tube(q,.013,5,'goma'); P.tube([v+V((0,-.014,.01)) for v in q],.006,5,'negro'); P.box(b-V((.024,.018,.035)),b+V((.024,.018,.035)),'acero',.006); P.tube([a.lerp(b,.10)+V((0,-.004,.014)),a.lerp(b,.52)+V((0,-.004,.014))],.017,6,'marco'); P.cyl(a+V((0,-.03,0)),a+V((0,-.012,0)),.014,6,'acero')
        # asideros horizontales
        z=2.405; P.tube([pf(.70*s,z,-.01),pf(.70*s,z-.02,.075),pf(1.04*s,z-.02,.075),pf(1.04*s,z,-.01)],.012,7,'gris',bend=.04,seg=3)
        # asideros blancos de esquina
        h=[]
        for zz,o in ((1.93,-.01),(1.93,.07),(1.60,.07),(1.60,-.01)):
            d=V((cos(math.radians(38))*s,-sin(math.radians(38)),0)); h.append(psurf((.9*s,-8.9,zz),d,1.6,o))
        P.tube(h,.014,7,'blanco',bend=.04,seg=3)
    # --- bocinas
    P.box(pf(-.34,2.30,-.01)-V((.13,0,.035)),pf(-.34,2.30,.035)+V((.13,0,.035)),'marco',.006)
    for x,r,L in ((-.43,.052,.13),(-.235,.066,.19)):
        o=pf(x,2.31,.0); P.lathe(o,(0,-1,.05),[(.02,0),(.034,.04),(.036,L-.06),(r,L-.02),(r,L),(r*.80,L-.003),(r*.62,L-.04)],14,'negro',False); d=V((0,-1,.05)).normalized(); P.cyl(o+d*(L-.05),o+d*(L-.036),r*.68,12,'rojo'); P.cyl(o+d*(L-.038),o+d*(L-.024),r*.20,8,'acero')
        P.box(o+V((-.045,-.055,-.048)),o+V((.045,-.02,-.02)),'negro',.004)
    # --- faros
    for s in (1,-1):
        y=pf(.79*s,1.69).y; nrm=V((-.09*s*-1,-1,-.02)).normalized(); bx=LB(s)
        for x,c,g in ((.905*s,'$faro','optica'),(.672*s,'optroja','optroja')):
            o=pf(x,1.688,-.085); P.lathe(o,(0,-1,0),[(.045,0),(.085,.045),(.098,.062),(.106,.062),(.106,.03)],18,'optica' if c=='$faro' else 'negro',False)
            P.lathe(o+V((0,-.03,0)),(0,-1,0),[(.075,-.02),(.07,.008),(.045,.02),(0,.025)],14,c)
        gl=[(s*a,b) for a,b in ((.545,1.560),(1.035,1.560),(1.035,1.815),(.545,1.815))][::s]
        patch(G,gl,lambda x,z:pf(x,z,-.006),'$cristal',4); strip_front(P,[(s*a,b) for a,b in ((.36,1.553),(1.042,1.553),(1.042,1.822),(.36,1.822))][::s],-.006,.012,.006,'marco')
        P.box(V((.537*s-.008,y-.0,1.555)),V((.537*s+.008,y+.09,1.82)),'marco',0)
        for k in range(7):                                  # ranuras blancas de ventilacion
            z=1.578+.0365*k; a=pf(.37*s,z,.002); b=pf(.53*s,z,.002); d=V((0,.02,.012)); e=V((0,0,.017))
            q=[a,b,b+e,a+e] if s>0 else [b,a,a+e,b+e]; w=[v+V((0,.05,.018)) for v in q]; P.loft([q,w],'blanco',flip=True)
    # faros superiores
    c=pf(0,3.512); strip_front(P,TL,-.008,.022,.010,'marco')
    for x in (-.107,.107):
        o=pf(x,3.512,-.07); d=V((0,-.93,.18)); P.lathe(o,d,[(.03,0),(.075,.04),(.092,.055),(.10,.055),(.10,.02)],18,'optica',False); P.lathe(o+d*.02,d,[(.07,.012),(.05,.03),(0,.036)],14,'lente')
    patch(G,offpoly(TL,-.006),lambda x,z:pf(x,z,-.004),'$cristal',2)
    # --- toma con rayo, esquina +X
    a=pf(1.21,1.5,.02); P.cyl(a+V((0,-.05,-.13)),a+V((0,-.05,.14)),.052,14,'blanco',bev=.012); P.box(a+V((.03,-.06,-.12)),a+V((.13,.04,.02)),'blanco',.01)
    for zz in (-.09,-.02,.05): P.cyl(a+V((.06,-.09,zz)),a+V((.12,-.09,zz)),.018,8,'acero')
    P.tube([a+V((0,-.05,-.12)),a+V((0,-.05,-.3)),a+V((0,.2,-.42))],.022,7,'goma',bend=.08)
    # --- pasamanos de puerta, umbral, cerraduras, izado
    for s in (1,-1):
        for y in (-7.839,-6.967):
            x=ps(y,2.0).x*s
            for o in (-.030,.030):                             # dos perfiles paralelos, partidos a la altura del umbral
                for z0,z1 in ((1.241,1.508),(1.532,2.702)): P.cyl((x+.046*s,y+o,z0),(x+.046*s,y+o,z1),.0215,8,'blanco')
            for zz in (1.27,1.48,1.56,2.10,2.67): P.box((x-.012*s,y-.034,zz-.016),(x+.042*s,y+.034,zz+.016),'alu',0)
        x=ps(-7.42,1.5).x*s; P.box((x-.01*s,-7.70,1.497),(x+.010*s,-7.145,1.572),'grisclaro',.004); P.box((x-.01*s,-7.70,1.555),(x+.030*s,-7.145,1.574),'alu',.004); xn=ps(-7.27,1.70,.0025).x*s; e=V((0,.030*s,0)); c_=V((xn,-7.27,1.70)); h_=V((0,0,.043)); P.add([c_-e-h_,c_+e-h_,c_+e+h_,c_-e+h_],[(0,1,2,3)],'#num',[[uv_rect(CIF['1' if P.M[0][0]>0 else '2'],a,b) for a,b in ((0,0),(1,0),(1,1),(0,1))]]); P.box((x-.3*s,-7.68,1.150),(x+.004*s,-7.126,1.168),'alu',.003)
        for zz in (2.247,1.792):
            x=ps(-7.6,zz).x*s; P.lathe((x-.045*s,-7.6,zz),(s,0,0),[(.05,0),(.05,.02),(.035,.03)],14,'acero'); P.box((x-.03*s,-7.70,zz-.014),(x-.012*s,-7.585,zz+.014),'negro',.004)
            P.lathe((x,-7.6,zz),(s,0,0),[(.134,-.004),(.134,.004),(.148,.004),(.150,-.004)],20,'gris' if zz>2.9 else 'blanco',False)
        for y,z in ((-8.328,1.14),(-2.36,1.337)):
            x=ps(y,z).x*s; P.lathe((x,y,z),(s,0,0),[(.084,-.004),(.084,.005),(.10,.005),(.104,-.004)],18,'blanco',False)
            P.box((x-.075*s,y-.018,z-.065),(x-.01*s,y+.018,z+.065),'acero',.006); P.cyl((x-.06*s,y,z),(x-.004*s,y,z),.03,10,'negro')
    # --- traviesa de topes
    P.box((-1.36,-9.60,.87),(1.36,-9.18,1.29),'negro',.015); P.box((-1.30,-9.36,1.24),(1.30,-9.15,1.40),'cable',0)
    P.box((-.30,-9.66,.88),(.30,-9.58,1.28),'negro',.02); P.box((-.21,-9.68,.95),(.21,-9.62,1.21),'cable',.02)
    for x in (-.26,.26):
        for z in (.93,1.01,1.09,1.17,1.24): P.bolt((x,-9.66,z),(0,-1,0),.019,'acero')
    for x in (-.40,-.50):
        for z in (.95,1.04,1.13,1.22): P.bolt((x*1.25,-9.60,z),(0,-1,0),.016,'bastidor'); P.bolt((-x*1.25,-9.60,z),(0,-1,0),.016,'bastidor')
    BP=[(.665,1.06),(.79,.865),(1.33,.865),(1.375,.91),(1.375,1.235),(1.33,1.275),(.79,1.275)]
    for s in (1,-1):
        q=[(s*a,b) for a,b in BP][::s]; q=roundpoly(q,.025,2); cx=1.03*s; rg=[]
        for ins,y in ((.0,-10.12),(0,-10.15),(.02,-10.168),(.14,-10.186),(.30,-10.19)):
            rg.append([V((x+(cx-x)*ins/.36*.9,y,z+(1.065-z)*ins/.36*.9)) for x,z in q])
        P.loft(rg,'negro',flip=False if s<0 else False); P.lathe((cx,-10.1885,1.070),(0,-1,0),[(.062,-.004),(.056,.0025),(.030,.004)],14,'bastidor',False); P.cyl((cx,-10.186,1.070),(cx,-10.1935,1.070),.028,10,'cable')
        P.box((.80*s,-10.00,.915),(1.33*s,-9.58,1.235),'bastidor',.012); P.cyl((1.03*s,-10.13,1.065),(1.03*s,-9.98,1.065),.13,18,'acero')
        # plataforma antideslizante
        a,b,c,d=(s*.70,-10.09),(s*1.385,-10.09),(s*1.385,-9.24),(s*.70,-9.24); T=[V((x,y,1.292)) for x,y in ((a,b,c,d) if s>0 else (b,a,d,c))]
        P.box((min(a[0],b[0]),-10.09,1.262),(max(a[0],b[0]),-9.24,1.290),'negro',.004)
        P.add(T,[(0,1,2,3)],'#ad',[[uv_rect(AD,u,v) for u,v in ((0,0),(1,0),(1,1),(0,1))]])
        # costado con ventana
        for bx in (((1.36,-10.06,.84),(1.40,-9.94,1.30)),((1.36,-9.62,.84),(1.40,-9.16,1.30)),((1.36,-9.95,.84),(1.40,-9.61,.93)),((1.36,-9.95,1.19),(1.40,-9.61,1.30))): P.box([bx[0][0]*s]+list(bx[0][1:]),[bx[1][0]*s]+list(bx[1][1:]),'bastidor',0 if bx[0][1]!=-10.06 else .003)
        P.box((1.02*s,-9.66,1.29),(1.07*s,-9.56,1.42),'bastidor',.005)
        # estribo bajo el tope
        P.box((1.16*s,-9.86,.50),(1.20*s,-9.62,.87),'negro',.004); P.box((1.36*s,-9.86,.50),(1.395*s,-9.62,.87),'negro',.004); P.box((1.17*s,-9.88,.49),(1.39*s,-9.60,.515),'piso',.003); P.box((1.17*s,-9.88,.68),(1.39*s,-9.66,.70),'piso',.003)
        P.tube([(1.33*s,-9.9,1.29),(1.41*s,-9.94,1.26),(1.41*s,-9.94,.62),(1.36*s,-9.8,.56)],.012,6,'bastidor',bend=.04,seg=2)
        # mangas y llaves de freno
        for k,(x,c,r) in enumerate(((.42,'rojo',.026),(.54,'azul',.026),(.80,'goma',.022),(.92,'goma',.022))):
            x*=s; z=.80 if k<2 else .78; P.box((x-.03,-9.72,z-.02),(x+.03,-9.60,z+.05),c if k<2 else 'negro',.008); P.cyl((x,-9.72,z+.01),(x,-9.80,z-.005),.03,10,c if k<2 else 'acero')
            if k<2: P.box((x-.012,-9.76,z+.04),(x+.012,-9.68,z+.13),c,.004)
            sg=-1 if k in(0,2) else 1; P.tube([(x,-9.79,z),(x,-9.87,z-.08),(x+.02*sg,-9.88,z-.30),(x+.10*sg,-9.80,z-.40),(x+.17*sg,-9.64,z-.34),(x+.17*sg,-9.55,z-.25)],r,8,'goma',bend=.12,seg=4)
    # --- enganche
    P.box((-.075,-9.98,1.02),(.075,-9.64,1.13),'bastidor',.02); P.tube([(0,-9.93,1.10),(0,-10.02,1.13),(0,-10.09,1.09),(0,-10.09,1.01),(0,-10.02,.98)],.032,8,'hierro',bend=.04)
    P.cyl((-.10,-9.90,1.06),(.10,-9.90,1.06),.028,10,'hierro')
    for x in (-.085,.085): P.box((x-.013,-9.95,.80),(x+.013,-9.87,1.08),'hierro',.008)
    P.cyl((-.11,-9.90,.81),(.11,-9.90,.81),.026,10,'hierro'); P.cyl((0,-9.90,.90),(0,-9.90,.52),.022,8,'hierro'); P.cyl((-.10,-9.90,.66),(.10,-9.90,.66),.02,8,'bastidor')
    P.tube([(-.07,-9.90,.60),(-.075,-9.90,.42),(0,-9.90,.37),(.075,-9.90,.42),(.07,-9.90,.60)],.021,7,'hierro',bend=.05,seg=3); P.box((-.10,-9.93,.57),(.10,-9.87,.63),'hierro',.01)
    # --- quitapiedras
    q=[(-1.32,.86),(-1.30,.56),(-1.06,.24),(1.06,.24),(1.30,.56),(1.32,.86)]
    P.loft([[V((x,-9.50+.05*abs(x)**2+(.86-z)*.16,z)) for x,z in subdiv(q,.35)],[V((x,-9.20,z)) for x,z in subdiv(q,.35)]],'negro',flip=False)
    for x in (-.96,.96): P.box((x-.07,-9.36,.10),(x+.07,-9.30,.5),'bastidor',.006)
    # --- faldones laterales
    for s in (1,-1):
        w0,w1=1.388,1.428
        def pr(w,yt,yb,o=0): return [V(((w+o)*s,yt,1.04)),V(((w+o)*s,yt,.60)),V(((w-.26+o*.6)*s,yb,.31)),V((.80*s,yb,.31)),V((.80*s,yt,1.04))]
        P.loft([pr(w0,-9.22,-9.22),pr(w0,-9.20,-9.20,.004),pr(w1,-7.69,-7.98,.004),pr(w1,-7.67,-7.96)],'faldon',flip=s>0)
        T=[(-9.205,1.034),(-9.205,.850),(-8.52,.850),(-7.10,1.034)]; X=lambda y,o:(halfw(y)+o)*s
        P.loft([[V((X(y,-.03),y,z)) for y,z in T],[V((X(y,.0),y,z)) for y,z in T],[V((X(y,.006),y+(.006 if i<2 else -.006),z)) for i,(y,z) in enumerate(T)]],'gris',flip=s<0)
        P.box(((w0+.004)*s,-8.45,.62),((w0+.012)*s,-8.43,.84),'bastidor',0); P.box((1.41*s,-8.05,.60),(1.424*s,-8.035,.90),'bastidor',0)
        for y in (-9.1,-8.7,-8.25,-7.85): P.bolt((X(y,.0),y,.70),(s,0,0),.014,'gris')
        # estribos de acceso
        for y in (-7.62,-7.16): P.box((1.36*s,y-.012,.44),(1.40*s,y+.012,1.04),'bastidor',.004)
        for z in (.45,.76): P.box((1.20*s,-7.63,z),(1.43*s,-7.15,z+.025),'piso',.004); P.box((1.41*s,-7.63,z-.02),(1.43*s,-7.15,z+.035),'acero',.003); xa,xb=sorted((1.20*s,1.41*s)); P.add([V((xa,-7.63,z+.0265)),V((xb,-7.63,z+.0265)),V((xb,-7.15,z+.0265)),V((xa,-7.15,z+.0265))],[(0,1,2,3)],'#ad',[[uv_rect(AD,u,v) for u,v in ((0,0),(.3,0),(.3,.7),(0,.7))]])
    # --- techo: tapa de pantografo, aisladores, seccionador
    def ins(x,y,h,r=.085,n=5,z0=3.79,c='aislador',seg=12):
        P.cyl((x,y,z0-.01),(x,y,z0+.03),r*.95,seg,'bastidor'); pr=[(r*.55,.03)]
        for k in range(n):
            a=.03+(h-.05)*k/n; b=(h-.05)/n; pr+=[(r*.6,a+b*.15),(r,a+b*.35),(r*.96,a+b*.5),(r*.58,a+b*.75)]
        P.lathe((x,y,z0),(0,0,1),pr+[(r*.5,h-.02)],seg,c); P.cyl((x,y,z0+h-.025),(x,y,z0+h+.015),r*.55,8,'acero')
    zb=4.075
    for x,y in ((.53,-3.53),(0,-2.35),(0,-1.39),(0,-.40)): ins(x,y,.27)
    P.tube([(.36,-4.55,zb),(.53,-4.2,zb),(.53,-3.40,zb),(0,-2.55,zb),(0,.02,zb)],.015,7,'barra',bend=.12,seg=4)
    if P.M[0][0]>0: ins(-.47,-1.86,.40,.22,5,c='aislclaro',seg=20); P.tube([(-.47,-1.86,4.20),(-.25,-1.86,4.17),(0,-1.86,zb)],.016,6,'barra',bend=.08)
    P.box((-.89,-3.76,3.785),(-.255,-2.77,3.815),'bastidor',.006); P.add([V((x,y,3.8165)) for x,y in ((-.87,-3.74),(-.275,-3.74),(-.275,-2.79),(-.87,-2.79))],[(0,1,2,3)],'#ad',[[uv_rect(AD,u,v) for u,v in ((0,0),(.8,0),(.8,1),(0,1))]])
    # marco elevado del pantografo
    for a,b in (((-.93,-6.90,3.785),(.93,-6.84,3.835)),((-.93,-4.02,3.785),(.93,-3.96,3.835)),((-.932,-6.838,3.785),(-.872,-4.022,3.837)),((.872,-6.838,3.785),(.932,-4.022,3.837))): P.box(a,b,'gris',.008)
    P.box((-.22,-4.86,3.785),(.62,-4.24,3.83),'bastidor',.01); ins(.10,-4.62,.30,.10); ins(.45,-4.40,.30,.10); ins(-.50,-4.55,.24)
    P.box((.02,-4.70,4.09),(.18,-4.54,4.20),'alu',.012); P.tube([(.10,-4.62,4.15),(.45,-4.40,4.13)],.026,8,'acero'); P.box((.38,-4.47,4.08),(.52,-4.33,4.16),'alu',.012)
    P.box((-.95+.2,-4.32,3.79),(-.45+.02,-4.08,3.93),'gris',.015); P.tube([(-.50,-4.55,4.04),(-.2,-4.75,4.1),(.10,-4.62,4.14)],.014,6,'barra',bend=.1)
    P.tube([(.10,-4.70,4.12),(.06,-5.0,4.03),(.12,-5.35,4.02)],.013,6,'barra',bend=.08)
    for s in (1,-1):
        for y in np.arange(-6.7,-.1,1.3): P.box((s*1.02,y-.05,3.785),(s*1.06,y+.05,3.83),'gris',.006); 
        P.box((s*1.09,-6.55,3.775),(s*1.115,0,3.80),'gris',0)
        P.tube([(s*1.075,-6.62,3.806),(s*1.075,0,3.806)],.013,6,'cable')
        for y in np.arange(-6.05,-.1,1.3): P.box((s*1.055,y-.025,3.785),(s*1.098,y+.025,3.826),'marco',0)
    # armario de mando del pantografo, con su tubo y sus latiguillos
    P.box((-.86,-6.72,3.785),(-.60,-6.44,4.13),'grisclaro',.012); P.box((-.872,-6.70,3.83),(-.858,-6.46,4.10),'alu',.004); P.cyl((-.50,-6.66,3.79),(-.50,-6.66,4.06),.028,8,'grisclaro',bev=.008)
    for y,z in ((-6.67,3.86),(-6.49,3.86),(-6.67,4.07),(-6.49,4.07)): P.bolt((-.872,y,z),(-1,0,0),.010,'acero')
    P.tube([(-.66,-6.45,3.90),(-.62,-6.28,3.92),(-.50,-6.10,3.82),(-.36,-6.02,3.86),(-.30,-5.94,4.0)],.012,6,'crema',bend=.12); P.tube([(-.60,-6.60,4.0),(-.40,-6.55,4.02),(-.24,-6.30,3.90),(-.20,-6.05,3.98)],.012,6,'cable',bend=.10)
    # zocalo atornillado de la antena, en la joroba
    zj=lambda x,y: float(bis(lambda z:f(x,y,z),3,5)); q=roundpoly([(-.25,-7.86),(.25,-7.86),(.25,-7.42),(-.25,-7.42)],.05,2)
    P.loft([[V((x*k,-7.64+(y+7.64)*k,zj(x*k,-7.64+(y+7.64)*k)+h)) for x,y in q] for k,h in ((1,-.01),(1,.018),(.84,.062),(.80,.068))],'gris')
    for x in (-.225,.225):
        for y in (-7.84,-7.64,-7.44): P.bolt((x,y,zj(x,y)+.018),(0,-.17,1),.011,'acero')
    zz=zj(0,-7.64)+.06; P.lathe((0,-7.64,zz),(0,-.17,1),[(.075,0),(.07,.02),(.045,.05),(0,.06)],12,'negro')
    P.box((.55,-7.35,3.95),(.72,-7.24,4.075),'gris',.012)
    # lamas de la rejilla doble (+X)
    n=V((.821,0,.571)); t=V((-.571,0,.821)); y0=GY[6]+.045; y1=y0+2*1.2964-.09; c0=V((1.293,0,3.5)); c0-=n*((c0.x-1.492)*.821+(c0.z-3.22)*.571)
    for k in range(12):
        o=c0+t*(-.236+.0429*k)-n*.03; R=Matrix.Rotation(-math.atan2(.571,.821)-.85,3,'Y'); P.box(V((o.x-.004,y0,o.z-.026)),V((o.x+.004,y1,o.z+.026)),'grisclaro',0,R=R)
    for j in range(1,12):                                      # tabiques entre lamas
        if j==6: continue
        c=c0-n*.034; c.y=y0+(y1-y0)*j/12; P.box(c+V((-.018,-.004,-.258)),c+V((.018,.004,.258)),'grisclaro',0,R=SG)
    for y in (GY[0]-.0,GY[2],GY[4],GY[6],GY[8],GY[9]+1.2964):     # pestillos entre rejillas
        c=c0+t*.06; c.y=y; P.box(c+V((-.01,-.034,-.032)),c+V((.030,.034,.032)),'marco',.005,R=SG); c=c0-t*.0+n*.0; c.y=y; P.box(c+V((-.01,-.014,-.07)),c+V((.016,.014,.07)),'marco',0,R=SG)
    P.box(V((c0.x-.02,(y0+y1)/2-.02,c0.z-.262))-n*.035,V((c0.x+.0,(y0+y1)/2+.02,c0.z+.262))-n*.035,'gris',0,R=SG)
    # marcos de rejilla
    for i,y in enumerate(GY):
        if i==7: continue
        a=y+.045; b=a+1.2964*(2 if i==6 else 1)-.09
        for yy in (a+.012,b-.012): c=c0.copy(); c.y=yy; P.box(c+V((-.012,-.012,-.262)),c+V((.004,.012,.262)),'gris',0,R=SG)
        for q in (-.25,.25): c=c0+t*q; c.y=(a+b)/2; P.box(c+V((-.012,-(b-a)/2,-.012)),c+V((.004,(b-a)/2,.012)),'gris',0,R=SG)
    # --- interior de cabina
    P.box((-1.2,-9.35,1.93),(1.2,-8.72,2.33),'mesa',.03); P.box((-1.1,-9.2,2.33),(1.1,-8.86,2.42),'mesa',.03)
    for x in (.35,.62,.89): P.box((x-.11,-8.875,2.34),(x+.11,-8.835,2.50),'marco',.01); P.box((x-.095,-8.838,2.355),(x+.095,-8.829,2.485),'pantalla',0)
    for x in (.62,-.6): P.box((x-.24,-8.45,2.15),(x+.24,-8.02,2.27),'asiento',.04); P.box((x-.24,-8.10,2.25),(x+.24,-7.98,2.88),'asiento',.04); P.box((x-.13,-8.09,2.88),(x+.13,-8.0,3.05),'asiento',.03); P.cyl((x,-8.25,1.93),(x,-8.25,2.16),.05,8,'negro')
    P.box((-.4,-7.93,1.94),(.3,-7.905,3.30),'mesa',.01)
    fy=lambda x,z: pf(x,z).y+.055
    for x0,x1,z0 in ((-1.03,-.05,3.10),(.05,1.03,2.98)):
        xs=[x0,(x0+x1)/2,x1]; A=[V((x,fy(x,z0),z0)) for x in xs]; B=[V((min(max(x,-.95),.95),fy(x,3.31),3.31)) for x in xs]; e=V((0,.012,0)); P.loft([A+[v+e for v in A[::-1]],B+[v+e for v in B[::-1]]],'cortina'); P.tube([v+V((0,-.004,0)) for v in A],.010,5,'alu')
    for x in (-.115,.10): c=V((x,fy(x,2.60)+.04,2.60)); P.box(c-V((.034,.03,.05)),c+V((.034,.03,.05)),'alu',.006); P.cyl(c+V((0,-.03,.012)),c+V((0,-.045,.012)),.018,8,'cable')

def center(P):
    P.box((-1.38,-9.1,.98),(1.38,9.1,1.034),'negro',0)
    for s in (1,-1):
        def pr(y,yb,o=0): return [V(((1.452+o)*s,y,1.035)),V(((1.452+o)*s,y,.66)),V(((1.16+o*.5)*s,yb,.30)),V((.3*s,yb,.30)),V((.3*s,y,1.035))]
        P.loft([pr(-2.52,-2.20),pr(-2.505,-2.185,.006),pr(2.505,2.185,.006),pr(2.52,2.20)],'faldon',flip=s>0)
        for y in (-1.62,.30,1.62): P.box((1.452*s,y-.005,.665),(1.4605*s,y+.005,1.03),'bastidor',0)
        for y in (-2.06,1.98):
            for k in (-.13,0,.13): P.cyl((1.45*s,y+k,.93),(1.462*s,y+k,.93),.012,8,'negro')
        P.box((1.452*s,-2.5,.655),(1.4615*s,2.5,.663),'bastidor',0)
    P.box((-.5,-2.6,.35),(.5,2.6,1.0),'negro',.03)
    for s in (1,-1):                      # orejetas de izado bogie-caja y cajas bajo bastidor
        for y in (-4.63,-5.87,4.63,5.87):
            P.prism([(y-.05,1.035),(y+.05,1.035),(y+.03,.74),(y-.03,.74)],'x',1.425*s,1.445*s,'faldon'); P.cyl((1.42*s,y,.78),(1.452*s,y,.78),.022,8,'acero')
            if (abs(y)<5)==(y*s>0):                            # tirante: horquilla, tensor y argolla; en el otro, solo el gancho
                for o in (-.022,.022): P.box((1.405*s,y+o-.006,.60),(1.440*s,y+o+.006,.80),'hierro',0)
                P.cyl((1.422*s,y,.655),(1.422*s,y,.455),.026,8,'hierro',bev=.006); P.box((1.400*s,y-.036,.60),(1.444*s,y+.036,.645),'bastidor',.006); P.box((1.408*s,y-.026,.40),(1.436*s,y+.026,.47),'hierro',.006); P.tube([(1.422*s,y-.028,.43),(1.422*s,y-.034,.365),(1.422*s,y,.335),(1.422*s,y+.034,.365),(1.422*s,y+.028,.43)],.011,5,'acero',bend=.02,seg=2)
            else: P.prism([(y-.032,.745),(y+.032,.745),(y+.028,.69),(y-.005,.655),(y-.045,.665),(y-.045,.690),(y-.012,.695)],'x',1.424*s,1.446*s,'faldon')
        for y in (-2.86,2.86): P.box((1.0*s,y-.16,.52),(1.40*s,y+.16,.98),'negro',.02); P.cyl((1.40*s,y,.74),(1.43*s,y,.74),.05,12,'bastidor')
        P.tube([(1.30*s,-2.62,.90),(1.36*s,-3.0,.86),(1.30*s,-3.25,.70)],.02,6,'goma',bend=.1); P.tube([(1.30*s,2.62,.90),(1.36*s,3.0,.86),(1.30*s,3.25,.70)],.02,6,'goma',bend=.1)
    for y in (-2.62,2.62): P.box((-1.25,y-.05,.45),(1.25,y+.05,1.0),'negro',.02)

# ================= BOGIE =================
def bogie(P):          # origen en (0,0,.625); avance -Y
    Z=.625
    for s in (1,-1):
        X0,X1=1.06*s,1.24*s
        prof=[(-2.05,.86),(-2.05,.98),(-1.05,.98),(-.72,.60),(.72,.60),(1.05,.98),(2.05,.98),(2.05,.86),(1.12,.84),(.80,.40),(-.80,.40),(-1.12,.84)]
        # larguero: se construye por tramos convexos
        for y0,y1,z0,z1 in ((-2.05,-1.02,.86,.985),(1.02,2.05,.86,.985),(-.78,.78,.36,.50)): P.box((X0,y0,z0),(X1,y1,z1),'bastidor',.012)
        for k in (1,-1): P.prism([(k*.70,.36),(k*.70,.50),(k*1.02,.985),(k*1.12,.985),(k*1.12,.86)],'x',X0,X1,'bastidor')
        P.box((1.0*s,-.36,.47),(1.40*s,.36,.505),'bastidor',.008); P.prism([(-.035,.505),(.035,.505),(.010,.60),(-.010,.60)],'x',1.30*s,1.385*s,'hierro'); [P.prism([(o*.36,.505),(o*.30,.505),(o*.36,.66)],'x',1.24*s,1.255*s,'bastidor') for o in (1,-1)]; [P.bolt((1.40*s,o,.4875),(s,0,0),.012,'acero') for o in (-.30,-.10,.10,.30)]
        for y in (-.165,.165):                      # muelles secundarios gemelos
            P.coil((1.235*s,y,.505),(1.235*s,y,1.02),.118,.0265,6.2,'muelle',seg=11,n=5); P.cyl((1.235*s,y,.505),(1.235*s,y,.98),.07,10,'cable')
            P.cyl((1.235*s,y,.50),(1.235*s,y,.525),.145,16,'bastidor'); P.cyl((1.235*s,y,1.0),(1.235*s,y,1.03),.145,16,'bastidor')
        # amortiguador vertical y antilazo
        P.cyl((1.33*s,-.50,.42),(1.33*s,-.50,.78),.045,10,'bastidor',bev=.008); P.cyl((1.33*s,-.50,.78),(1.33*s,-.50,1.0),.028,8,'acero'); P.box((1.18*s,-.55,.40),(1.36*s,-.45,.45),'bastidor',.008)
        P.cyl((1.36*s,.52,.80),(1.36*s,.86,.80),.05,12,'negro',bev=.008); P.cyl((1.36*s,.86,.80),(1.36*s,1.12,.80),.028,8,'acero'); P.box((1.24*s,1.08,.72),(1.40*s,1.17,.90),'bastidor',.01); P.box((1.24*s,.44,.74),(1.40*s,.54,1.0),'bastidor',.01)
        for y in (-1.5,1.5):                         # caja de grasa, brazos y muelles primarios
            P.lathe((1.02*s,y,Z),(s,0,0),[(.17,0),(.175,.02),(.175,.17),(.155,.195),(.10,.20),(.095,.215),(.0,.216)],18,'bastidor')
            for k in range(6): a=k*pi/3+.3; P.bolt((1.215*s,y+.127*cos(a),Z+.127*sin(a)),(s,0,0),.016,'acero')
            P.lathe((1.23*s,y,Z),(s,0,0),[(.06,0),(.06,.03),(.045,.04)],10,'acero' if (y>0)==(s>0) else 'negro')
            for k in (1,-1):
                q=[(y+k*.06,Z-.15),(y+k*.13,Z-.06),(y+k*.40,.40),(y+k*.40,.325),(y+k*.27,.325)]
                P.prism(q,'x',1.07*s,1.17*s,'bastidor'); P.cyl((1.03*s,y+k*.36,.355),(1.21*s,y+k*.36,.355),.045,12,'bastidor',bev=.008)
                P.coil((1.13*s,y+k*.335,.405),(1.13*s,y+k*.335,.865),.082,.019,6.5,'muelle',seg=8,n=4); P.cyl((1.13*s,y+k*.335,.40),(1.13*s,y+k*.335,.86),.045,8,'cable')
                P.cyl((1.13*s,y+k*.335,.39),(1.13*s,y+k*.335,.41),.105,12,'bastidor')
            i=-1 if y<0 else 1                          # biela de guiado hacia el centro
            P.cyl((1.21*s,y-i*.36,.355),(1.27*s,y-i*.36,.355),.03,8,'acero'); P.tube([(1.245*s,y-i*.36,.355),(1.245*s,y-i*.80,.42)],.028,8,'bastidor'); P.lathe((1.21*s,y-i*.80,.42),(s,0,0),[(.05,0),(.05,.07)],12,'bastidor')
            # amortiguador primario exterior
            P.cyl((1.29*s,y+i*.30,.38),(1.27*s,y+i*.42,.66),.036,8,'negro'); P.cyl((1.27*s,y+i*.42,.66),(1.255*s,y+i*.48,.86),.022,8,'acero'); P.box((1.2*s,y+i*.43,.82),(1.29*s,y+i*.54,.93),'bastidor',.008)
            # freno: portazapata y cilindro
            for k in (1,-1):
                P.prism([(y+k*.655,.42),(y+k*.66,.80),(y+k*.72,.80),(y+k*.75,.60),(y+k*.72,.42)],'x',.78*s,.90*s,'polvo'); P.box((.80*s,y+k*.71,.52),(.88*s,y+k*.80,.98),'bastidor',.01)
            P.cyl((.90*s,y-i*.80,.80),(.90*s,y-i*.62,.80),.10,12,'negro',bev=.01)
            # arenero y tubo
        P.box((1.02*s,-2.12,.62),(1.22*s,-1.96,.98),'bastidor',.015); P.box((1.02*s,1.96,.62),(1.22*s,2.12,.98),'bastidor',.015)
        for k in (1,-1): P.tube([(1.0*s,k*2.08,.66),(.95*s,k*2.10,.40),(.86*s,k*2.02,.14)],.018,6,'acero',bend=.1); P.tube([(1.28*s,k*.93,.98),(1.36*s,k*.93,.74),(1.385*s,k*1.02,.42),(1.36*s,k*1.30,.33),(1.30*s,k*1.46,.44),(1.25*s,k*1.5,.60)],.020,7,'goma',bend=.16); P.cyl((1.245*s,k*1.5,.575),(1.262*s,k*1.5,.625),.028,8,'acero')
        P.tube([(1.25*s,-1.98,.95),(1.262*s,-.95,.93),(1.262*s,-.62,.55),(1.262*s,.62,.55),(1.262*s,.95,.93),(1.25*s,1.98,.95)],.011,5,'barra',bend=.08,seg=2)
        P.box((1.238*s,-1.75,.88),(1.246*s,-1.45,.96),'alu',0)
    P.box((-1.06,-.32,.40),(1.06,.32,.72),'bastidor',.03)
    for y in (-2.0,2.0): P.box((-1.06,y-.05,.84),(1.06,y+.05,.97),'bastidor',.01)
    for k in (1,-1):
        P.cyl((-.46,k*.93,.66),(.46,k*.93,.66),.29,18,'negro',bev=.03); P.cyl((.44,k*.93,.66),(.62,k*.93,.66),.20,14,'bastidor'); P.box((-.3,k*.93-.34,.55),(.3,k*.93+.34,.80),'negro',.02)
        P.cyl((.46,k*1.5,.625),(.70,k*1.5,.625),.36,18,'bastidor',bev=.03)
def wheelset(P):
    for s in (1,-1):
        p=[(.10,.76),(.10,.92),(.17,.92),(.20,.885),(.44,.872),(.535,.90),(.60,.905),(.6225,.90),(.625,.834),(.6285,.80),(.638,.782),(.6535,.772),(.6535,.757),(.640,.747),(.54,.747),(.50,.765),(.22,.79),(.17,.76)]
        N=34
        for a,b,c in ((0,6,'rueda'),(6,11,'pulido'),(11,18,'rueda')):
            q=(p+[p[0]])[a:b+1]; q=[(r,h*s) for r,h in q]; P.lathe((0,0,0),(1,0,0),q if s<0 else q[::-1],N,c,False)
        for k in range(8): a=k*pi/4; P.cyl((s*.874,.33*cos(a),.33*sin(a)),(s*.880,.33*cos(a),.33*sin(a)),.035,7,'cable')
        P.cyl((s*.90,0,0),(s*1.03,0,0),.085,14,'acero')
    P.cyl((-.78,0,0),(.78,0,0),.095,16,'polvo')

# ================= PANTOGRAFO (pivote base en origen; codo hacia -Y) =================
L1,L2,YH,ZP=1.56,2.158,.60,3.99; YB=-5.85
def pose(th):                      # angulo del brazo superior para que la mesilla suba en vertical
    return math.acos(min(1,(YH+L1*cos(th))/L2))
def pbase(P):
    for x in (-.42,.42):
        for y in (-.25,.70):
            P.cyl((x,YB+y,3.78),(x,YB+y,3.82),.09,10,'bastidor'); pr=[]
            for k in range(3): a=.035*k; pr+=[(.05,a),(.082,a+.012),(.05,a+.028)]
            P.lathe((x,YB+y,3.82),(0,0,1),pr,12,'aislador'); P.cyl((x,YB+y,3.92),(x,YB+y,3.945),.04,8,'acero')
        P.box((x-.035,YB-.30,3.945),(x+.035,YB+.76,3.99),'panto',.008)
    for y in (-.25,.70): P.box((-.384,YB+y-.035,3.949),(.384,YB+y+.035,3.986),'panto',.006)
    for x in (-.24,.24): P.prism([(YB-.10,3.98),(YB+.10,3.98),(YB+.045,4.07),(YB-.045,4.07)],'x',x-.015,x+.015,'panto')
    P.cyl((-.27,YB,ZP),(.27,YB,ZP),.026,10,'acero'); P.cyl((.13,YB+.12,4.0),(.13,YB+.62,4.0),.06,14,'alu',bev=.01); P.box((-.30,YB+.42,3.985),(-.08,YB+.68,4.09),'alu',.012)
    for x in (-.32,.32): P.box((x-.02,YB+.60,3.98),(x+.02,YB+.66,4.12),'panto',.005)
def plow(P):                       # a lo largo de -Y
    P.tube([(0,.06,0),(0,-L1,0)],.052,12,'panto'); P.tube([(-.20,0,0),(-.20,-.06,0),(0,-.55,0)],.026,8,'panto',bend=.05); P.tube([(.20,0,0),(.20,-.06,0),(0,-.55,0)],.026,8,'panto',bend=.05)
    P.cyl((-.23,0,0),(.23,0,0),.045,12,'panto'); P.cyl((-.14,-L1,0),(.14,-L1,0),.055,12,'panto',bev=.008); P.box((-.05,.02,-.05),(.05,.14,.03),'panto',.01)
def pup(P):                        # de codo (origen) hacia +Y
    P.cyl((-.115,0,0),(.115,0,0),.036,10,'acero')
    for s in (1,-1): P.tube([(.085*s,-.03,0),(.085*s,.10,0),(.39*s,L2-.05,0),(.39*s,L2,0)],.021,8,'panto',bend=.05,seg=2)
    P.tube([(-.15,.45,0),(.15,.45,0)],.013,6,'panto'); P.tube([(-.36,L2-.22,0),(.36,L2-.22,0)],.015,6,'panto'); P.tube([(-.16,.5,0),(.34,L2-.25,0)],.009,5,'panto'); P.tube([(.16,.5,0),(-.34,L2-.25,0)],.009,5,'panto')
    P.cyl((-.42,L2,0),(.42,L2,0),.018,8,'acero')
def rod(P,L): P.tube([(0,0,0),(0,-L,0)],.014,6,'acero')
def phead(P):
    for y in (-.19,.19):
        Q=[(-.80,.10),(-.62,.115),(.62,.115),(.80,.10),(.90,.05),(.965,-.04),(.975,-.12)]; Q=[(-.975,-.12),(-.965,-.04),(-.90,.05)]+Q
        P.tube([(x,y,z-.015) for x,z in Q],.013,6,'panto',bend=.04,seg=2); P.box((-.60,y-.02,.103),(.60,y+.02,.13),'carbon',.004)
    for x in (-.39,.39): P.box((x-.018,-.20,.055),(x+.018,.20,.085),'panto',.005); P.cyl((x,0,-.02),(x,0,.07),.02,8,'acero'); P.cyl((x,-.19,.07),(x,-.19,.115),.022,8,'acero'); P.cyl((x,.19,.07),(x,.19,.115),.022,8,'acero')


# ================= MONTAJE =================
def fixn(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.faces.ensure_lookup_table()
    seen=set(); w=o.matrix_world
    for f0 in bm.faces:
        if f0.index in seen: continue
        st=[f0]; isl=[]; seen.add(f0.index); opened=False
        while st:
            q=st.pop(); isl.append(q)
            for e in q.edges:
                if e.is_boundary: opened=True
                for g in e.link_faces:
                    if g.index not in seen: seen.add(g.index); st.append(g)
        if opened and o.get('env'):
            t=0
            for q in isl: c=q.calc_center_median(); t+=q.normal.dot(grad(c))*q.calc_area()
            if t<0: bmesh.ops.reverse_faces(bm,faces=isl)
    bm.to_mesh(o.data); bm.free()
root=bpy.data.objects.new('Renfe_252',None); sc.collection.objects.link(root); root.empty_display_size=2
P=Part(); G=Part()
for M in (Matrix(),ROT): P.M=M; G.M=M; cab(P,G)
P.M=Matrix(); center(P)
det=obj(P,'Detalles',root); gl=obj(G,'Cristales',root)
for o in (det,gl): o['env']=1; fixn(o)
Bo=Part(); bogie(Bo); We=Part(); wheelset(We)
b1=obj(Bo,'Bogie_1',root,(0,0,.625)); fixn(b1); b1.location=(0,-5.25,.625)
b2=bpy.data.objects.new('Bogie_2',b1.data); sc.collection.objects.link(b2); b2.parent=root; b2.location=(0,5.25,.625); b2.rotation_euler=(0,0,pi)
e0=obj(We,'Eje_1',None,(0,0,0)); fixn(e0); ejes=[]
for i,(b,y) in enumerate(((b1,-1.5),(b1,1.5),(b2,1.5),(b2,-1.5))):
    e=e0 if i==0 else bpy.data.objects.new(f'Eje_{i+1}',e0.data)
    if i: sc.collection.objects.link(e)
    e.parent=b; e.location=(0,y,0); ejes.append(e)
pan=[]
def part(fn): q=Part(); fn(q); return q
for i in (1,2):
    r=bpy.data.objects.new(f'Pantografo_{i}',None); sc.collection.objects.link(r); r.parent=root; r.empty_display_size=.4
    if i==2: r.rotation_euler=(0,0,pi)
    if i==1:
        a=obj(part(pbase),'Panto_1_base',r); fixn(a); lo=obj(part(plow),'Panto_1_brazo_inferior',r); up=obj(part(pup),'Panto_1_brazo_superior',lo); hd=obj(part(phead),'Panto_1_mesilla',up)
        for q in (lo,up,hd): fixn(q)
        M1=[a.data,lo.data,up.data,hd.data]
    else:
        L=[bpy.data.objects.new(f'Panto_2_{n}',m) for n,m in zip(('base','brazo_inferior','brazo_superior','mesilla'),M1)]
        for q in L: sc.collection.objects.link(q)
        a,lo,up,hd=L; a.parent=r; lo.parent=r; up.parent=lo; hd.parent=up
    lo.location=(0,YB,ZP); up.location=(0,-L1,0); hd.location=(0,L2,0); pan.append((lo,up,hd))
def setp(k,deg):
    th=math.radians(deg); ph=pose(th); lo,up,hd=pan[k]; lo.rotation_euler=(-th,0,0); up.rotation_euler=(ph+th,0,0); hd.rotation_euler=(-ph,0,0); return ZP+L1*sin(th)+L2*sin(ph)

# ---- caja: UV y normales analiticas
bm=bmesh.new(); bm.from_mesh(sh.data); bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=(0,0,0),plane_no=(0,1,0),dist=1e-6)
bmesh.ops.delete(bm,geom=[q for q in bm.faces if q.calc_area()<1e-10],context='FACES_ONLY'); bmesh.ops.triangulate(bm,faces=[q for q in bm.faces if len(q.verts)>4]); bm.to_mesh(sh.data); bm.free()
me=sh.data; me.name='Caja'; uv=me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]; nl=[None]*len(me.loops); gn=[grad(v.co) for v in me.vertices]
SN=V((.821,0,.571)); ST=V((-.571,0,.821))
for p in me.polygons:
    c=p.center; code=CUT[p.material_index]; q=grad(c); s=1 if c.y<0 else -1
    if code=='#shell':
        if q.z>.88 or c.z>3.775: m='r'
        elif abs(q.y)>abs(q.x): m='f'
        else: m='s'
        sx=1 if c.x>0 else -1; row=c.y*sx
        for li,vi in zip(p.loop_indices,p.vertices):
            v=me.vertices[vi].co; nl[li]=gn[vi]
            if m=='r': t=uv_roof(max(-1.2,min(1.2,v.x)),v.y)
            elif m=='f': t=uv_front(v.x*s,v.z)
            else:
                u=v.y*sx; u=min(u,-1e-4) if row<0 else max(u,1e-4); t=uv_side(u,min(v.z,3.795))
            uv.data[li].uv=t
    else:
        sx=1 if c.x>0 else -1; n=V((SN.x*sx,0,SN.z)); pan_=code=='#panel' and p.normal.dot(n)>.9
        if pan_: i=int((c.y+6.482)/1.2964); y0=GY[min(9,max(0,i))]+.045
        for li,vi in zip(p.loop_indices,p.vertices):
            v=me.vertices[vi].co; nl[li]=p.normal
            if pan_:
                a=(v.y-y0)/1.2064; b=((v.x*sx-1.293)*ST.x+(v.z-3.5)*ST.z)/.524+.5; uv.data[li].uv=uv_rect(GR,min(1,max(0,a)),min(1,max(0,b)))
            else: uv.data[li].uv=sw('gris' if code=='#panel' else code)
    p.use_smooth=True
me.materials.clear(); me.materials.append(M_P)
for p in me.polygons: p.material_index=0
me.normals_split_custom_set([tuple(n.normalized()) for n in nl]); sh.parent=root

# ---- oclusion ambiental por vertice
print('mesilla: plegado %.2f m, levantado %.2f m'%(setp(1,4),setp(0,30))); bpy.context.view_layer.update()
vv=[];ff=[]
objs=[o for o in sc.objects if o.type=='MESH' and o is not gl]
for o in objs:
    b=len(vv); vv+=[o.matrix_world@v.co for v in o.data.vertices]; ff+=[[b+i for i in p.vertices] for p in o.data.polygons]
bvh=BVHTree.FromPolygons(vv,ff); rng=np.random.default_rng(1); dirs=[]
for i in range(20):
    z=1-(i+.5)/20; r=math.sqrt(1-z*z); a=i*2.39996; dirs.append(V((r*cos(a),r*sin(a),z)))
done=set()
for o in objs:
    if o.data.name in done: continue
    done.add(o.data.name); me=o.data; at=me.color_attributes.new('AO','BYTE_COLOR','POINT'); mw=o.matrix_world; r3=mw.to_3x3()
    if o is sh: vals=np.ones(len(me.vertices))
    else:
        vals=np.empty(len(me.vertices))
        for v in me.vertices:
            n=(r3@v.normal).normalized(); w=mw@v.co+n*.006; q=n.to_track_quat('Z','Y'); hit=0; tot=0
            for d in dirs:
                D=q@d; h=bvh.ray_cast(w,D,.7); k=d.z; tot+=k
                if h[0] is not None: hit+=k*(1-(h[3]/.7)**1.0)
                elif D.z<-.3: hit+=k*.35
            vals[v.index]=1-.72*hit/tot
    c=np.repeat(vals[:,None],4,1); c[:,3]=1; at.data.foreach_set('color',c.astype(np.float32).ravel()); me.color_attributes.active_color=at
tri=0; print('--- triangulos')
for o in sc.objects:
    if o.type=='MESH': o.data.calc_loop_triangles(); t=len(o.data.loop_triangles); tri+=t; print(f'{o.name:26s}{t}')
print('TOTAL',tri,'s',round(time.time()-t0,1))

# ---- animaciones (pistas NLA)
def key(o,name,fr):
    act=bpy.data.actions.new(f'{name}|{o.name}'); o.animation_data_create(); o.animation_data.action=act; r0=o.rotation_euler.copy()
    for t,r in fr: o.rotation_euler=r; o.keyframe_insert('rotation_euler',frame=t)
    slot=getattr(o.animation_data,'action_slot',None); o.animation_data.action=None; tr=o.animation_data.nla_tracks.new(); tr.name=name; st=tr.strips.new(name,1,act)
    try: st.action_slot=slot
    except Exception: pass
    tr.mute=True; o.rotation_euler=r0
sc.render.fps=30
for k in (0,1):
    d=[[],[],[]]
    for t in range(1,122,6):
        q=(t-1)/120; q=q*q*(3-2*q); th=math.radians(4+26*q); ph=pose(th)
        for L,r in zip(d,((-th,0,0),(ph+th,0,0),(-ph,0,0))): L.append((t,r))
    for o,L in zip(pan[k],d): key(o,f'Pantografo_{k+1}_subir',L)
for i,e in enumerate(ejes): s=1 if i<2 else -1; key(e,'Ruedas_avance',[(t,(s*2*pi*(t-1)/30,0,0)) for t in range(1,32,5)])
for a in bpy.data.actions:
    for fc in (a.fcurves if hasattr(a,'fcurves') else [fc for l in a.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]):
        for kp in fc.keyframe_points: kp.interpolation='LINEAR'
for m in list(bpy.data.materials):
    if m.users==0: bpy.data.materials.remove(m)
bpy.ops.wm.save_as_mainfile(filepath=SAL+'/base.blend',compress=True)
