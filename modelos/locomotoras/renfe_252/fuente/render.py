"""Renders de comprobacion con camaras fijas (Cycles, CPU)."""
import bpy,math,os,sys
from mathutils import Vector
DEST=os.path.dirname(os.path.abspath(__file__))+'/salida'
V={'v064':((-8.6,-21.5,2.6),(-.5,-4.6,2.05),50),'34':((-11.5,-21,3.2),(0,-3.2,1.95),40),'lado':((-60,0,2.1),(0,0,2.3),0),'frente':((0,-40,2.2),(0,0,2.3),0),
'techo':((-9,-19,11),(0,-2,2.6),38),'morro':((-4.6,-15.2,2.7),(-0.3,-9.0,2.15),45),'bogie':((-9,-7.5,1.2),(0,-5.25,0.95),50)}
def shoot(tag,views):
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=32;s.cycles.use_denoising=True
    s.cycles.max_bounces=5;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX';s.view_settings.exposure=0
    s.render.image_settings.file_format='JPEG'
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.72,.85,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8
    l=bpy.data.lights.new('sun','SUN');l.energy=3.2;l.angle=.03;o=bpy.data.objects.new('sun',l);s.collection.objects.link(o);o.rotation_euler=(math.radians(48),0,math.radians(-52))
    me=bpy.data.meshes.new('fl');me.from_pydata([(-300,-300,-.03),(300,-300,-.03),(300,300,-.03),(-300,300,-.03)],[],[(0,1,2,3)]);f=bpy.data.objects.new('fl',me);s.collection.objects.link(f)
    m=bpy.data.materials.new('fl');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.3,.29,.27,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9;me.materials.append(m)
    for v in views:
        p,t,fl=V[v];c=bpy.data.cameras.new(v);ob=bpy.data.objects.new(v,c);s.collection.objects.link(ob);ob.location=p
        ob.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();c.clip_end=500
        s.render.resolution_x,s.render.resolution_y=(1500,900)
        if fl: c.lens=fl
        else:
            c.type='ORTHO';c.ortho_scale=21.5 if v=='lado' else 5.2
            s.render.resolution_x,s.render.resolution_y=(1900,480) if v=='lado' else (900,900)
        s.camera=ob;s.render.filepath=f'{DEST}/{tag}_{v}.jpg';bpy.ops.render.render(write_still=True)

if __name__=='__main__':   # python render.py [archivo.blend] vista vista...
    a=sys.argv[1:]; b=a.pop(0) if a and a[0].endswith('.blend') else DEST+'/Renfe_252.blend'
    bpy.ops.wm.open_mainfile(filepath=b,use_scripts=False,load_ui=False); shoot('r252',a or list(V))
