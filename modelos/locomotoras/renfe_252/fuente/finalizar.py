"""Niveles de detalle, exportacion GLB y .blend final. Uso: python finalizar.py [carpeta_salida]"""
import bpy,bmesh,sys,os,math
AQUI=os.path.dirname(os.path.abspath(__file__)); SAL=AQUI+'/salida/'; sys.path.insert(0,AQUI); from geometria import grad,V; import lod2, texturas as tx
OUT=sys.argv[1].rstrip('/')+'/' if len(sys.argv)>1 else SAL
bpy.ops.wm.open_mainfile(filepath=SAL+'base.blend'); sc=bpy.context.scene
c0=bpy.data.collections.new('LOD0'); sc.collection.children.link(c0)
src=list(sc.collection.objects)
for o in src: c0.objects.link(o); sc.collection.objects.unlink(o)
def tris(col): 
    n=0
    for o in col.objects:
        if o.type=='MESH': o.data.calc_loop_triangles(); n+=len(o.data.loop_triangles)
    return n
def proyectar(me):
    """al simplificar, los triangulos cruzan la costura entre las dos mitades del costado y rompen los rotulos: se corta la caja
    por el centro y se recalcula la proyeccion de costados, testeros y techo a partir de la posicion"""
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=(0,0,0),plane_no=(0,1,0),dist=1e-5); bmesh.ops.triangulate(bm,faces=[q for q in bm.faces if len(q.verts)>3])
    U=bm.loops.layers.uv.active; pal=[tx.sw(n) for n in tx.names]; e=6/tx.N; G=[(R[0]/tx.N,(R[0]+R[2])/tx.N,1-(R[1]+R[3])/tx.N,1-R[1]/tx.N) for R in (tx.GR,tx.AD)]
    fijo=lambda t: any(abs(t[0]-a)<e and abs(t[1]-b)<e for a,b in pal) or any(a<=t[0]<=b and c<=t[1]<=d for a,b,c,d in G)
    for q in bm.faces:
        if any(fijo(l[U].uv) for l in q.loops): continue          # color liso o rejilla
        c=q.calc_center_median(); g=grad(c); s=1 if c.y<0 else -1; sx=1 if c.x>0 else -1; m='r' if g.z>.88 or c.z>3.775 else 'f' if abs(g.y)>abs(g.x) else 's'
        for l in q.loops:
            v=l.vert.co
            if m=='r': l[U].uv=tx.uv_roof(max(-1.2,min(1.2,v.x)),v.y)
            elif m=='f': l[U].uv=tx.uv_front(v.x*s,v.z)
            else: u=v.y*sx; l[U].uv=tx.uv_side(min(u,-1e-4) if c.y*sx<0 else max(u,1e-4),min(v.z,3.795))
    bm.to_mesh(me); bm.free()
def lod(k,ratio,mins):
    col=bpy.data.collections.new(f'LOD{k}'); sc.collection.children.link(col); mp={}; md={}
    for o in src:
        q=o.copy(); q.name=f'{o.name}_LOD{k}'; q.animation_data_clear(); col.objects.link(q); mp[o]=q
    for o in src:
        q=mp[o]
        if o.parent: q.parent=mp[o.parent]
        if o.type!='MESH': continue
        if o.data.name in md: q.data=md[o.data.name]; continue
        me=o.data.copy(); me.name=f'{o.data.name}_LOD{k}'; md[o.data.name]=me; q.data=me; caja=o.name=='Caja'
        if not caja and o.name!='Cristales':
            bm=bmesh.new(); bm.from_mesh(me); seen=set(); kill=[]; bm.faces.ensure_lookup_table()
            for f0 in bm.faces:
                if f0 in seen: continue
                st=[f0]; seen.add(f0); isl=[]
                while st:
                    a=st.pop(); isl.append(a)
                    for e in a.edges:
                        for g in e.link_faces:
                            if g not in seen: seen.add(g); st.append(g)
                P=[v.co for a in isl for v in a.verts]; d=[max(p[i] for p in P)-min(p[i] for p in P) for i in range(3)]
                if sorted(d)[-1]<mins: kill+=isl
            bmesh.ops.delete(bm,geom=kill,context='FACES'); bm.to_mesh(me); bm.free()
        t=q.copy(); t.data=me; t.parent=None; sc.collection.objects.link(t); m=t.modifiers.new('d','DECIMATE'); m.ratio=1 if o.name=='Cristales' else min(1,ratio*(1.6 if o.name.startswith('Eje') else 1.15 if caja else 1)); 
        bpy.context.view_layer.update(); n=bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()),preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())
        bpy.data.objects.remove(t); n.validate(); n.name=me.name+'_d'; md[o.data.name]=n; q.data=n
        if caja:
            proyectar(n); nl=[]
            for p in n.polygons:
                for vi in p.vertices:
                    g=grad(n.vertices[vi].co); nl.append(tuple(g if g.dot(p.normal)>.75 else p.normal))
            n.normals_split_custom_set(nl)
    return col
REST={o.name:(o.rotation_euler.copy(),o.location.copy()) for o in src}
def rest():
    for o in src:
        if o.animation_data:
            o.animation_data.action=None; o.animation_data.use_nla=True
            for t in o.animation_data.nla_tracks: t.mute=True; t.is_solo=False
        o.rotation_euler,o.location=REST[o.name][0],REST[o.name][1]
    bpy.context.view_layer.update()
c1=lod(1,.33,.10); c2=lod(2,.10,.30); lod2.rehacer(c2)   # Detalles y bogies no aguantan esa reduccion: en LOD2 se hacen a proposito
for k,c in enumerate((c0,c1,c2)):
    print(f'LOD{k}',tris(c),'triangulos'); rest(); lod2.exportar(c,OUT+f'Renfe_252_LOD{k}.glb',k==0); rest()
vl=bpy.context.view_layer.layer_collection
for n in ('LOD1','LOD2'): vl.children[n].hide_viewport=True; bpy.data.collections[n].hide_render=True
for o in bpy.data.objects: o.select_set(False)
bpy.context.scene.unit_settings.system='METRIC'; sc.frame_end=121
bpy.ops.wm.save_as_mainfile(filepath=OUT+'Renfe_252.blend',compress=True)
