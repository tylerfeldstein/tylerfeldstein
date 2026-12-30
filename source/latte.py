"""The latte in a double-walled glass above the "Buy me a coffee" button: milk is poured, and a tulip grows.
python3 latte_art.py ART_DIR; blender -b -P latte.py -- ART_DIR FRAMES_DIR [only these pictures: 0 20 40]; python3 donate.py latte ART_DIR FRAMES_DIR
The glass is clear, so the page shows through it. Its edges are a middle grey that can be seen on white and on black."""
import bpy,sys,math,json
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; ART,OUT=A[:2]; POUR=json.load(open(ART+'/pour.json')); ONLY=[int(i) for i in A[2:]] or range(len(POUR))
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
def nodes(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; return m,t,t.nodes['Principled BSDF'],t.nodes['Material Output']
def glass(name,edge,power,shine=1.):       # clear in the middle, darker where the wall is seen from the side, with sharp reflections
    m,t,b,o=nodes(name); L=t.links; t.nodes.remove(b); new=t.nodes.new
    clear=new('ShaderNodeBsdfTransparent'); tint=new('ShaderNodeEmission'); tint.inputs[0].default_value=(*edge,1); w=new('ShaderNodeLayerWeight'); w.inputs[0].default_value=.5
    p=new('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=power; L.new(w.outputs['Facing'],p.inputs[0]); q=new('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=.95; L.new(p.outputs[0],q.inputs[0])
    a=new('ShaderNodeMixShader'); L.new(q.outputs[0],a.inputs[0]); L.new(clear.outputs[0],a.inputs[1]); L.new(tint.outputs[0],a.inputs[2])
    g=new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.10; f=new('ShaderNodeFresnel'); f.inputs[0].default_value=1.5; c=new('ShaderNodeMixShader'); k=new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=shine; ge=new('ShaderNodeNewGeometry'); bk=new('ShaderNodeMath'); bk.operation='SUBTRACT'; bk.inputs[0].default_value=1; L.new(ge.outputs['Backfacing'],bk.inputs[1]); fr=new('ShaderNodeMath'); fr.operation='MULTIPLY'; L.new(f.outputs[0],k.inputs[0]); L.new(k.outputs[0],fr.inputs[0]); L.new(bk.outputs[0],fr.inputs[1]); L.new(fr.outputs[0],c.inputs[0]); L.new(a.outputs[0],c.inputs[1]); L.new(g.outputs[0],c.inputs[2]); L.new(c.outputs[0],o.inputs[0]); return m
WALL=glass('wall',(.10,.14,.17),2.9); BOWL=glass('bowl',(.13,.10,.08),6.,.12)
def smooth(P,k=10):               # a soft curve through the points
    P=[Vector(p) for p in P]; R=[]
    for i in range(len(P)-1):
        a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]
        for j in range(k): u=j/k; R.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return [(max(p[0],.0005),p[1]) for p in R+[P[-1]]]
def lathe(name,prof,m,n=160):
    v=[(r*math.cos(2*math.pi*k/n),r*math.sin(2*math.pi*k/n),z) for r,z in prof for k in range(n)]
    f=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(prof)-1) for k in range(n)]
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); o=bpy.data.objects.new(name,me); S.collection.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth=True
    return o
# the outer wall: flat foot, waist, shoulder, neck; the inner bowl hangs from the flared lip
lathe('outer',smooth([(0,.0),(.55,.0),(.73,.012),(.79,.06),(.805,.18),(.825,.34),(.865,.44),(.965,.575),(1.005,.665),(1.0,.76),(.965,.98),(.94,1.18)]),WALL)
lathe('foot',smooth([(0,.055),(.55,.055),(.72,.075),(.775,.14)]),WALL)
lip=[(.94,1.18),(.945,1.30),(.965,1.42),(1.0,1.505),(.995,1.52),(.982,1.515)]
bowl=[(0,.27),(.24,.292),(.47,.38),(.67,.54),(.815,.76),(.895,.99),(.925,1.18),(.932,1.30),(.952,1.42),(.982,1.515)]
lathe('lip',smooth(lip),WALL); lathe('bowl',smooth(bowl),BOWL)
ring=lathe('ring',[(.932+.010*math.cos(2*math.pi*k/12),1.18+.016*math.sin(2*math.pi*k/12)) for k in range(13)],glass('seam',(.10,.09,.08),.35))
# the drink: milk coffee below, a paler band of foam under the crema
m,t,b,_=nodes('drink'); new=t.nodes.new; co=new('ShaderNodeTexCoord'); sp=new('ShaderNodeSeparateXYZ'); mr=new('ShaderNodeMapRange'); mr.inputs[1].default_value=.27; mr.inputs[2].default_value=1.50; no=new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.2; ad=new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.10; ra=new('ShaderNodeValToRGB')
L=t.links; L.new(co.outputs['Object'],sp.inputs[0]); L.new(sp.outputs[2],mr.inputs[0]); L.new(co.outputs['Object'],no.inputs[0]); L.new(no.outputs[0],ad.inputs[0]); L.new(mr.outputs[0],ad.inputs[2]); L.new(ad.outputs[0],ra.inputs[0]); L.new(ra.outputs[0],b.inputs['Base Color'])
e=ra.color_ramp.elements; e[0].position=.03; e[0].color=(.36,.155,.052,1); e[1].position=.70; e[1].color=(.60,.31,.125,1)
for p,c in ((.80,(.68,.38,.17,1)),(.86,(.88,.67,.43,1)),(.97,(.88,.65,.40,1)),(1.0,(.42,.17,.05,1))): q=e.new(p); q.color=c
b.inputs['Roughness'].default_value=.45; b.inputs['Subsurface Weight'].default_value=.25; b.inputs['Subsurface Radius'].default_value=(.12,.06,.03)
TOP=1.492; lathe('drink',[(r*.985,z+.012) for r,z in smooth(bowl) if z<TOP-.03]+[(.970,TOP-.008),(.962,TOP)],m)
m,t,b,_=nodes('art'); tx=t.nodes.new('ShaderNodeTexImage'); tx.image=bpy.data.images.load(ART+'/00.png'); t.links.new(tx.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.42; b.inputs['Specular IOR Level'].default_value=.22
n=160; me=bpy.data.meshes.new('art'); me.from_pydata([(.964*math.cos(2*math.pi*k/n),.964*math.sin(2*math.pi*k/n),0) for k in range(n)],[],[tuple(range(n))]); art=bpy.data.objects.new('art',me); S.collection.objects.link(art); art.location.z=TOP; me.materials.append(m); uv=me.uv_layers.new()
for l in me.loops: c=me.vertices[l.vertex_index].co; uv.data[l.index].uv=((c.x/.964+1)/2,(c.y/.964+1)/2)
# camera, and three lights: key high front-left, soft fill, rim from behind
el=math.radians(31); aim=Vector((0,0,.93)); cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera=cam; cam.location=aim+Vector((0,-math.cos(el),math.sin(el)))*12; cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.type='ORTHO'; cam.data.ortho_scale=2.50
def light(loc,power,x,y):
    l=bpy.data.lights.new('l','AREA'); l.energy=power; l.shape='RECTANGLE'; l.size=x; l.size_y=y; q=bpy.data.objects.new('l',l); S.collection.objects.link(q); q.location=loc; q.rotation_euler=(Vector((0,0,.8))-q.location).to_track_quat('-Z','Y').to_euler()
light((-4.2,-3.8,4.6),300,1.3,3.2); light((4.6,-3.2,2.2),100,1.2,3.5); light((1.5,4.5,4.5),130,2,2)
# two tall windows that only the glass reflects: the camera looks down, so upright glass mirrors what is low
def window(az,dist,x,y,z,power):
    a=math.radians(az); light((dist*math.sin(a),-dist*math.cos(a),z),power,x,y); q=S.collection.objects[-1]; q.visible_diffuse=False; q.visible_transmission=False; q.visible_camera=False
window(-82,6,1.5,6.5,-3.2,330); window(98,6,.55,6.5,-3.2,130)
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.38
S.render.engine='CYCLES'; S.cycles.samples=160; S.cycles.use_denoising=True; S.cycles.seed=1; S.cycles.transparent_max_bounces=24; S.render.film_transparent=True; S.view_settings.view_transform='Standard'
pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); [setattr(d,'use',d.type=='METAL') for d in pr.devices]; S.cycles.device='GPU'
S.render.use_persistent_data=True; S.render.resolution_x=S.render.resolution_y=480; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'
# the stream of milk, which thins as it falls and fades out at the top of the picture
MILK,t,b,o=nodes('milk'); new=t.nodes.new; b.inputs['Base Color'].default_value=(.86,.77,.62,1); b.inputs['Roughness'].default_value=.3; b.inputs['Subsurface Weight'].default_value=.3; b.inputs['Subsurface Radius'].default_value=(.05,.04,.03)
co=new('ShaderNodeTexCoord'); sp=new('ShaderNodeSeparateXYZ'); mr=new('ShaderNodeMapRange'); mr.inputs[1].default_value=.93; mr.inputs[2].default_value=1.; mr.inputs[3].default_value=1; mr.inputs[4].default_value=0; tr=new('ShaderNodeBsdfTransparent'); mx=new('ShaderNodeMixShader'); L=t.links
L.new(co.outputs['Window'],sp.inputs[0]); L.new(sp.outputs[1],mr.inputs[0]); L.new(mr.outputs[0],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(b.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0])
def stream(y,force):
    prof=[(.115*force**.5*math.exp(-(h/.05))+.030*force**.5*(1+.55*h),h) for h in [j*j/900*2.2 for j in range(31)]]; q=lathe('stream',prof,MILK,32); q.location=(0,.964*y,TOP-.004)
    for v in q.data.vertices: v.co.y+=.16*v.co.z**1.5
    return q
for i in ONLY:
    old=tx.image; tx.image=bpy.data.images.load(f'{ART}/{i:02d}.png',check_existing=False); bpy.data.images.remove(old); f=POUR[i][1]; q=stream(*f) if f else None
    S.render.filepath=f'{OUT}/{i:02d}.png'; bpy.ops.render.render(write_still=True)
    if q: bpy.data.objects.remove(q)
