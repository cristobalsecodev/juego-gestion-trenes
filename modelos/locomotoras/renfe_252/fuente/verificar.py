"""Reimporta los GLB y mide triangulos, tamano, jerarquia y pistas."""
import bpy,sys,os
OUT=sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.abspath(__file__))+'/salida'
for k in (0,1,2):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{OUT}/Renfe_252_LOD{k}.glb')
    n=0; lo=[9e9]*3; hi=[-9e9]*3; bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.type=='MESH':
            o.data.calc_loop_triangles(); n+=len(o.data.loop_triangles)
            for v in o.data.vertices:
                p=o.matrix_world@v.co
                for i in range(3): lo[i]=min(lo[i],p[i]); hi[i]=max(hi[i],p[i])
    print(k,n,[round(h-l,3) for l,h in zip(lo,hi)],'zmin',round(lo[2],3),'mats',[m.name for m in bpy.data.materials],[tuple(i.size) for i in bpy.data.images if i.size[0]],'tracks',sorted({t.name for o in bpy.data.objects if o.animation_data for t in o.animation_data.nla_tracks}))
    if k==0:
        for o in bpy.data.objects:
            if o.type!='LIGHT': print('  ',o.name,'<-',o.parent and o.parent.name,[round(x,2) for x in o.matrix_world.translation])
