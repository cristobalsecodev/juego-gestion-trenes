"""Separa el modelo en solidos cerrados por funcion y color (STL en mm) para 3D Builds. Necesita manifold3d."""
import re,sys,os,json,math,time,numpy as np
AQUI=os.path.dirname(os.path.abspath(__file__)); SAL=AQUI+'/salida'; os.makedirs(SAL+'/stl',exist_ok=True); sys.path.insert(0,AQUI); src=open(AQUI+'/modelo.py').read()
import manifold3d as m3; from manifold3d import Manifold,Mesh,OpType
a=src.index("t0=time.time()"); b=src.index("def strip_front"); c=src.index("# ================= MONTAJE")
body=src[b:c]
for mark,g in (("    # --- parabrisas","marcos"),("    # --- limpiaparabrisas","accesorios"),("    # --- faros","faros"),("    # --- toma con rayo","accesorios"),("    # --- traviesa de topes","testero"),("    # --- faldones laterales","faldones"),("    # --- techo: tapa","techo"),("    # --- interior","interior")):
    assert mark in body,mark; body=body.replace(mark,f"    P.g='{g}'\n"+mark)
_i=body.index("    if P.M[0][0]>0: ins("); _j=body.index("\n",_i); _l=body[_i:_j]; _x,_y=_l.split("; P.tube",1)
body=body[:_i]+"    P.g='pasamuros'\n"+_x+"\n    P.tube"+_y+"\n    P.g='techo'"+body[_j:]
exec(src[:a]+body)
import geometria as lib
class TP(Part):
    g=''
    def __init__(s): super().__init__(); s.G=[]
    def add(s,vs,fs,col,uvs=None): super().add(vs,fs,col,uvs); s.G+=[s.g]*len(fs)
def man(V_,F_):
    T=[]
    for f_ in F_:
        for k in range(1,len(f_)-1): T.append((f_[0],f_[k],f_[k+1]))
    m=Mesh(np.asarray(V_,np.float32),np.asarray(T,np.uint32)); m.merge(); return Manifold(m)
def bm_man(bm):
    bmesh.ops.triangulate(bm,faces=list(bm.faces)); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.verts.index_update()
    r=man([tuple(v.co) for v in bm.verts],[[v.index for v in q.verts] for q in bm.faces])
    if r.volume()<0:
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces)); r=man([tuple(v.co) for v in bm.verts],[[v.index for v in q.verts] for q in bm.faces])
    return r
stat={'ok':0,'casco':0,'nulo':0}
def islands(P,sel):
    out=[]; idx=[i for i,g in enumerate(zip(P.G,P.c)) if sel(*g)]
    if not idx: return out
    bm=bmesh.new(); vm={}
    for i in idx:
        for k in P.f[i]:
            if k not in vm: vm[k]=bm.verts.new(P.v[k])
    for i in idx:
        try: bm.faces.new([vm[k] for k in P.f[i]])
        except ValueError: pass
    bm.faces.index_update(); seen=set(); isl=[]
    for f0 in bm.faces:
        if f0 in seen: continue
        st=[f0]; seen.add(f0); I=[]
        while st:
            q=st.pop(); I.append(q)
            for e in q.edges:
                for h in e.link_faces:
                    if h not in seen: seen.add(h); st.append(h)
        isl.append(I)
    for I in isl:
        b2=bmesh.new(); m={}
        for q in I:
            for v in q.verts:
                if v not in m: m[v]=b2.verts.new(v.co)
        for q in I: b2.faces.new([m[v] for v in q.verts])
        bmesh.ops.remove_doubles(b2,verts=list(b2.verts),dist=2e-5)
        bmesh.ops.recalc_face_normals(b2,faces=list(b2.faces))
        if any(e.is_boundary for e in b2.edges):
            r=bmesh.ops.solidify(b2,geom=list(b2.faces),thickness=.007)
        x=bm_man(b2); b2.free()
        if x.status()!=m3.Error.NoError or x.is_empty() or abs(x.volume())<1e-10:
            x=Manifold.hull_points(np.asarray([tuple(v.co) for v in m.values()] if False else [tuple(p) for p in {tuple(v.co) for q in I for v in q.verts}],np.float32)); stat['casco']+=1
        else: stat['ok']+=1
        if x.is_empty(): stat['nulo']+=1; continue
        out.append(x)
    bm.free(); return out
U=lambda L: Manifold.batch_boolean(L,OpType.Add)
def save(name,m):
    k=m.to_mesh(); v=k.vert_properties[:,:3].astype(np.float32)*1000; t=v[k.tri_verts]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
    d=np.zeros(len(t),dtype=[('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]); d['n']=n; d['v']=t
    with open(f'{SAL}/stl/{name}.stl','wb') as h: h.write(b'\0'*80+np.uint32(len(t)).tobytes()+d.tobytes())
    bb=m.bounding_box(); print(f'{name:26s}{len(t):7d} tri  ',[round(x,2) for x in bb]); INFO[name]=len(t)
INFO={}
# ---- carcasa hueca por capas
def shell_man():
    me=shell(); return man([tuple(v.co) for v in me.vertices],[list(p.vertices) for p in me.polygons])
outer=shell_man(); f0=lib.f; OFF=.045
f=lambda x,y,z: f0(x,y,z)+OFF
s2=src[src.index("def shell():"):src.index("CUT = [")]
zs=re.search(r"zs = \[(.*?)\]",s2).group(1).split(','); z2=[1.08]+[str(round(float(z)-(OFF if float(z)>1.7 else 0),4)) for z in zs[1:]]
exec(s2.replace(re.search(r"zs = \[.*?\]",s2).group(0),"zs = ["+','.join(map(str,z2))+"]")); inner=shell_man(); f=f0
print('volumen',outer.volume(),inner.volume())
cu=cutters(); C=[]
for q in cu[1:]:
    b2=bmesh.new(); vs=[b2.verts.new(v) for v in q.v]
    for fc in q.f: b2.faces.new([vs[k] for k in fc])
    C.append((q.c[0],bm_man(b2),np.array([tuple(v) for v in q.v]))); b2.free()
tr=lambda m: m.rotate((0,0,180))
grow=lambda V_,e: Manifold.hull_points(np.concatenate([V_+np.array(d)*e for d in ((1,1,1),(1,1,-1),(1,-1,1),(1,-1,-1),(-1,1,1),(-1,1,-1),(-1,-1,1),(-1,-1,-1))]).astype(np.float32))
lin={'negro':[],'crema':[],'#panel':[]}; cuts=[]; hous=[]
for k,(col,m,V_) in enumerate(C):
    win=k<3; big=V_[:,0].min()<-1.9
    cuts+= [m,tr(m)]
    if win or big: continue
    h=grow(V_,.006 if col!='#panel' else .004); hous+=[h,tr(h)]; lin[col]+=[h,tr(h)]
solid=outer-(inner-U(hous))-U(cuts)
neg=solid^U(lin['negro']); cre=solid^U(lin['crema']); rest=solid-U(lin['negro']+lin['crema'])
import texturas as tex
ys=np.concatenate([np.linspace(-10.5,-8.05,30),np.linspace(-8,8,161),np.linspace(8.05,10.5,30)])
poly=[(y,float(tex.arch(min(9.9,abs(y))))) for y in ys]; rings=[[V((x,y,z)) for y,z in poly]+[V((x,y,5)) for y,z in poly[::-1]] for x in (-2,2)]
n=len(rings[0]); h=len(poly); Vv=[tuple(p) for r in rings for p in r]; F=[]
for i in range(n): F.append((i,(i+1)%n,n+(i+1)%n,n+i))
for i in range(h-1): F+= [(i,n-1-i,n-2-i,i+1)]; F+=[(n+i,n+i+1,2*n-2-i,2*n-1-i)]
A=man(Vv,F); A=man(Vv,[q[::-1] for q in F]) if A.volume()<0 else A; print('arco',A.status(),A.volume())
bx=lambda a,b: Manifold.cube(tuple(np.subtract(b,a))).translate(tuple(a))
S=bx((-2,-9.2,1.42),(2,9.2,1.52))+bx((-2,-9.2,1.205),(2,9.2,1.377))
BAY=U([bx((x-.17,y-.74,.9),(x+.17,y+.74,1.34)) for x in (-.83,.83) for y in (-6.75,-3.75,3.75,6.75)])
save('caja_blanca',rest-A-S-BAY); save('caja_gris',rest^A); save('bandas',rest^S); save('huecos_negros',neg); save('cazoletas',cre)
# ---- piezas de cada cabina / mitad
P=TP(); G=TP(); G.g='cristal'; cab(P,G)
P.g='techo'                                         # rejillas de aletas
n_=V((.821,0,.571)); c0=V((1.293,0,3.5)); c0-=n_*((c0.x-1.492)*.821+(c0.z-3.22)*.571)
for i,y in enumerate(GY):
    if i in (6,7): continue
    a0=y+.045; w=1.2064; c1=c0-n_*.020; P.box(V((c1.x-.006,a0,c1.z-.262)),V((c1.x+.004,a0+w,c1.z+.262)),'rejilla',0,R=SG)
    for q in np.arange(a0+.03,a0+w-.02,.05): c2=c0-n_*.012; P.box(V((c2.x-.009,q-.009,c2.z-.245)),V((c2.x+.009,q+.009,c2.z+.245)),'rejilla',0,R=SG)
MAP={'negro':'negro','marco':'negro','cable':'negro','goma':'negro','carbon':'negro','bastidor':'negro','polvo':'negro','hierro':'negro','acero':'metal','alu':'metal','pulido':'metal','piso':'metal','#ad':'negro','lente':'optica','optica':'optica','panto':'metal'}
key=lambda g,c_: {'faros':{'$faro':'faro','optroja':'piloto','optica':'optica','lente':'optica','blanco':'blanco'}.get(c_,'negro')}.get(g) or ('todo' if g in('interior','marcos','pasamuros') else MAP.get(c_,c_))
grp=sorted({(g,key(g,c_)) for g,c_ in zip(P.G,P.c)})
for g,k in grp: save(f'{g}_{k}',U(islands(P,lambda g2,c2: g2==g and key(g2,c2)==k)))
save('cristales',U([m for m in islands(G,lambda g2,c2: True) if 2.2<(m.bounding_box()[2]+m.bounding_box()[5])/2<3.3]))
# numero en el testero
cu_=bpy.data.curves.new('t','FONT'); cu_.body='252-064-1'; cu_.font=bpy.data.fonts.load('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'); cu_.size=.150*1.42; cu_.resolution_u=2
to=bpy.data.objects.new('t',cu_); sc.collection.objects.link(to); bpy.context.view_layer.update(); me=to.to_mesh(); bm=bmesh.new(); bm.from_mesh(me)
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-5); bmesh.ops.triangulate(bm,faces=list(bm.faces)); fr_=list(bm.faces); r=bmesh.ops.extrude_face_region(bm,geom=fr_); up=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]; ups=set(up)
for v in list(bm.verts): v.co=pf(-1.02+v.co.x,1.432+v.co.y,.004 if v in ups else -.004)
save('numeracion',bm_man(bm)); bm.free()
P=TP(); center(P); save('bajos_gris',U(islands(P,lambda g,c_: c_=='faldon'))); save('bajos_negro',U(islands(P,lambda g,c_: c_!='faldon'))-BAY)
P=TP(); bogie(P); bk=lambda c_: 'bastidor' if c_ in('bastidor','polvo') else 'muelles' if c_=='muelle' else 'metal' if c_ in('acero','alu') else 'equipo'
for k in ('bastidor','muelles','metal','equipo'): save('bogie_'+k,U(islands(P,lambda g,c_: bk(c_)==k)))
YB0=YB
P=TP(); P.M=Matrix.Translation((0,0,0)); pbase(P); save('panto_base',U(islands(P,lambda g,c_: c_!='aislador'))); save('panto_aisladores',U(islands(P,lambda g,c_: c_=='aislador')))
for fn,nm in ((plow,'panto_brazo_inferior'),(pup,'panto_brazo_superior')): P=TP(); fn(P); save(nm,U(islands(P,lambda g,c_: True)))
P=TP(); phead(P); save('panto_mesilla',U(islands(P,lambda g,c_: c_!='carbon'))); save('panto_frotadores',U(islands(P,lambda g,c_: c_=='carbon')))
ph=lambda d: math.degrees(pose(math.radians(d)))
print(stat,'total',sum(INFO.values()),'phi',ph(4),ph(26),ph(30),'max err',max(abs(ph(t)-(ph(4)+(ph(26)-ph(4))*(t-4)/22)) for t in range(4,27)),YB,ZP,L1,L2)
