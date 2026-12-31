"""The glass tip jar above "Donate crypto": all the coins the tip jar takes, and four more that drop in. Glass, camera and lights are those of latte.py.
mkdir -p r tex frames; for c in bitcoin lightning ethereum usdc tron zcash monero; do python3 coin.py $c; done; python3 textures.py
blender -b -P jar.py -- sim; blender -b -P jar.py -- render frames $(python3 keep.py); python3 pack.py
A new coin needs its sign in coin.py, its colors in textures.py, and its name in KINDS and want below."""
import bpy,sys,math,json
from mathutils import Vector,Quaternion
import random,os
A=sys.argv[sys.argv.index('--')+1:]; MODE=A[0]; HERE=os.path.dirname(os.path.abspath(__file__))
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

OUTER=smooth([(0,0),(.70,0),(.83,.02),(.895,.09),(.91,.25),(.915,.60),(.91,.95),(.88,1.08),(.79,1.17),(.745,1.23),(.745,1.29)])
LIP=smooth([(.745,1.29),(.80,1.315),(.815,1.36),(.785,1.405),(.735,1.40),(.70,1.365),(.695,1.29)])
INNER=smooth([(0,.075),(.64,.075),(.79,.10),(.845,.19),(.86,.40),(.86,.93),(.83,1.04),(.74,1.13),(.695,1.21),(.695,1.29)])
CR,CT=.262,.058                       # a coin: radius and thickness
KINDS=['bitcoin','lightning','ethereum','usdc','tron','zcash','monero']
def coin(name,kind,mat):
    n=180; v=[];f=[]
    for z,r in ((-CT/2,.965),(-CT/2+.008,1),(CT/2-.008,1),(CT/2,.965)):
        for k in range(n): q=r*CR*(1-(.010 if (k//2)%2 and r==1 else 0)); v.append((q*math.cos(2*math.pi*k/n),q*math.sin(2*math.pi*k/n),z))
    for i in range(3):
        for k in range(n): f.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    f+=[tuple(range(3*n,4*n)),tuple(range(n-1,-1,-1))]
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.materials.append(mat[kind][0]); me.materials.append(mat[kind][1]); uv=me.uv_layers.new()
    for p in me.polygons:
        p.material_index=0 if len(p.vertices)>4 else 1; s=1 if p.normal.z>0 else -1
        if len(p.vertices)>4:
            for l in p.loop_indices: c=me.vertices[me.loops[l].vertex_index].co; uv.data[l].uv=(s*c.x/CR/2+.5,c.y/CR/2+.5)
    o=bpy.data.objects.new(name,me); S.collection.objects.link(o); return o
N,DROPS,FPS=int(os.environ.get('COINS',70)),4,16
if MODE=='sim':
    rnd=random.Random(int(os.environ.get('SEED',5))); S.render.fps=FPS; mt={k:(bpy.data.materials.new('a'),bpy.data.materials.new('b')) for k in KINDS}
    bpy.ops.rigidbody.world_add(); W=S.rigidbody_world; W.substeps_per_frame=24; W.solver_iterations=30; W.collection=bpy.data.collections.new('rb'); W.point_cache.frame_end=600; S.frame_end=600
    def body(o,kind,shape):
        W.collection.objects.link(o); b=o.rigid_body; b.type=kind; b.collision_shape=shape; b.use_margin=True; b.collision_margin=.002; b.friction=.35; b.restitution=.12; return b
    def box(x,y,z,sx,sy,sz,a):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z),rotation=(0,0,a)); q=bpy.context.object; q.scale=(sx,sy,sz); bpy.ops.object.transform_apply(location=False,rotation=False); body(q,'PASSIVE','BOX')
    box(0,0,-.39,3,3,1,0)         # solid floor and walls, just inside the glass
    for k in range(32): a=2*math.pi*k/32; box((.835+.25)*math.cos(a),(.835+.25)*math.sin(a),7,.5,.24,40,a)
    order=[KINDS[i%7] for i in range(N)]; rnd.shuffle(order); objs=[]
    for i,k in enumerate(order+['bitcoin','usdc','ethereum','tron'][:DROPS]):
        o=coin(f'c{i}',k,mt); d=i-N; a=rnd.uniform(0,6.28); r=rnd.uniform(0,.30)
        if d<0: o.location=(r*math.cos(a),r*math.sin(a),.4+.20*i); o.rotation_euler=(rnd.uniform(-.7,.7),rnd.uniform(-.7,.7),rnd.uniform(0,6))
        b=body(o,'ACTIVE','CYLINDER'); b.mass=1; b.linear_damping=.25; b.angular_damping=.25
        if d>=0:                # held above the picture, then let go one after another
            o.location=(.17*math.cos(d*2.2),.17*math.sin(d*2.2),24+.2*d); o.rotation_euler=(rnd.uniform(-.5,.5),rnd.uniform(-.5,.5),rnd.uniform(0,6))
            b.kinematic=True; b.keyframe_insert('kinematic',frame=1); z=o.location.z
            o.keyframe_insert('location',frame=250); o.location.z=2.72+.16*d; o.keyframe_insert('location',frame=300); b.kinematic=True; b.keyframe_insert('kinematic',frame=340+d*15); b.kinematic=False; b.keyframe_insert('kinematic',frame=341+d*15)
        objs.append(o)
    T=[]
    for fr in range(1,441):
        S.frame_set(fr)
        if fr>=338: T.append([[round(x,5) for x in (*o.matrix_world.translation,*o.matrix_world.to_quaternion())] for o in objs])
    # which coins show most to the camera: those get one of each kind, and every coin is turned so that its sign stands upright
    bpy.ops.rigidbody.world_remove()
    for o in [o for o in S.objects if o not in objs]: bpy.data.objects.remove(o)
    for o,c in zip(objs,T[-1]): o.animation_data_clear(); o.location=c[:3]; o.rotation_mode='QUATERNION'; o.rotation_quaternion=c[3:]
    bpy.context.view_layer.update()
    el=math.radians(31); view=Vector((0,math.cos(el),-math.sin(el))); up=Vector((0,math.sin(el),math.cos(el))); dg=bpy.context.evaluated_depsgraph_get(); seen={}
    for x in range(-60,61):
        for y in range(-60,61):
            hit,_,nor,_,ob,_=S.ray_cast(dg,Vector((0,0,.6))+Vector((1,0,0))*x/60+up*y/60-view*9,view)
            if hit and abs((ob.matrix_world.to_3x3().inverted()@nor).normalized().z)>.9: seen.setdefault(ob.name,[0,0,0]); q=seen[ob.name]; q[0]+=1; q[1]+=x; q[2]+=y
    rank=[int(n[1:]) for n in sorted(seen,key=lambda n:-seen[n][0]) if int(n[1:])<N]; want=['bitcoin','tron','ethereum','monero','usdc','lightning','zcash']; print('SEEN',[(i,seen[f'c{i}'][0]) for i in rank[:14]])
    kinds=order+['bitcoin','usdc','ethereum','tron']
    for j,i in enumerate(rank): kinds[i]=want[j%7]
    for i,o in enumerate(objs):
        u=o.matrix_world.to_3x3().transposed()@up; th=math.atan2(u.y,u.x)-math.pi/2+rnd.uniform(-.35,.35); r=Quaternion((0,0,1),th)
        for t in T: q=Quaternion(t[i][3:])@r; t[i][3:]=[round(v,5) for v in q]
    json.dump({'kinds':kinds,'n':N,'t':T},open(HERE+'/coins.json','w'))
    z=[c[2] for c in T[0][:N]]; print('PILE',min(z),max(z),'escaped',sum(math.hypot(c[0],c[1])>.86 or c[2]<0 for c in T[-1]),'drops end at',[c[2] for c in T[-1][N:]],'still moving',max(abs(a-b) for p,q in zip(T[-1],T[-4]) for a,b in zip(p[:3],q[:3])))
    sys.exit()
lathe('outer',OUTER,WALL); lathe('lip',LIP,WALL); lathe('inner',INNER,BOWL)
def metal(kind):
    m,t,b,_=nodes(kind); new=t.nodes.new; L=t.links; i=new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f'{HERE}/tex/{kind}.png'); L.new(i.outputs[0],b.inputs['Base Color'])
    j=new('ShaderNodeTexImage'); j.image=bpy.data.images.load(f'{HERE}/tex/{kind}-n.png'); j.image.colorspace_settings.name='Non-Color'; q=new('ShaderNodeNormalMap'); q.inputs[0].default_value=.8; L.new(j.outputs[0],q.inputs[1]); L.new(q.outputs[0],b.inputs['Normal'])
    b.inputs['Metallic'].default_value=.75; b.inputs['Roughness'].default_value=.30
    e,t,b,_=nodes(kind+'-edge'); b.inputs['Base Color'].default_value=(*{'bitcoin':(.90,.50,.09),'lightning':(1.,.66,.12),'zcash':(1.,.66,.12)}.get(kind,(.80,.81,.84)),1); b.inputs['Metallic'].default_value=.8; b.inputs['Roughness'].default_value=.3; return m,e
D=json.load(open(HERE+'/coins.json')); MT={k:metal(k) for k in KINDS}; objs=[coin(f'c{i}',k,MT) for i,k in enumerate(D['kinds'])]
# camera, and three lights: key high front-left, soft fill, rim from behind
el=math.radians(31); aim=Vector((0,0,.80)); cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera=cam; cam.location=aim+Vector((0,-math.cos(el),math.sin(el)))*12; cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.type='ORTHO'; cam.data.ortho_scale=2.50
def light(loc,power,x,y):
    l=bpy.data.lights.new('l','AREA'); l.energy=power; l.shape='RECTANGLE'; l.size=x; l.size_y=y; q=bpy.data.objects.new('l',l); S.collection.objects.link(q); q.location=loc; q.rotation_euler=(Vector((0,0,.8))-q.location).to_track_quat('-Z','Y').to_euler()
light((-4.2,-3.8,4.6),300,1.3,3.2); light((4.6,-3.2,2.2),100,1.2,3.5); light((1.5,4.5,4.5),130,2,2)
# two tall windows that only the glass reflects: the camera looks down, so upright glass mirrors what is low
def window(az,dist,x,y,z,power):
    a=math.radians(az); light((dist*math.sin(a),-dist*math.cos(a),z),power,x,y); q=S.collection.objects[-1]; q.visible_diffuse=False; q.visible_transmission=False; q.visible_camera=False
window(-82,6,1.5,6.5,-3.2,330); window(98,6,.55,6.5,-3.2,130)
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.38
S.render.engine='CYCLES'; S.cycles.samples=int(os.environ.get('SAMPLES',160)); S.cycles.use_denoising=True; S.cycles.seed=1; S.cycles.transparent_max_bounces=24; S.render.film_transparent=True; S.view_settings.view_transform='Standard'
pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); [setattr(d,'use',d.type=='METAL') for d in pr.devices]; S.cycles.device='GPU'
S.render.use_persistent_data=True; S.render.resolution_x=S.render.resolution_y=int(os.environ.get('SIZE',480)); S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'

OUT=os.path.abspath(A[1]); ONLY=[int(i) for i in A[2:]] or range(len(D['t']))
for i in ONLY:
    for o,c in zip(objs,D['t'][i]): o.location=c[:3]; o.rotation_mode='QUATERNION'; o.rotation_quaternion=c[3:]
    S.render.filepath=f'{OUT}/{i:03d}.png'; bpy.ops.render.render(write_still=True)
