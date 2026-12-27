import bpy,sys,os,math,numpy as np
from mathutils import Vector,Matrix
from mathutils.geometry import tessellate_polygon
D=os.path.dirname(os.path.abspath(__file__))+'/'; a=sys.argv[sys.argv.index('--')+1:]; opt=dict(x.split('=') for x in a)
SCALE=float(opt.get('scale','.5')); SPP=int(opt.get('spp','96')); TAG=opt.get('tag','wide'); g_=lambda k,d: float(opt.get(k,d))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mesh(name,v,f,mat,uv=None):
    v=np.asarray(v,'f4'); f=np.asarray(f,'i4'); m=bpy.data.meshes.new(name); n=f.shape[1]
    m.vertices.add(len(v)); m.vertices.foreach_set('co',v.ravel()); m.loops.add(f.size); m.loops.foreach_set('vertex_index',f.ravel())
    m.polygons.add(len(f)); m.polygons.foreach_set('loop_start',np.arange(0,f.size,n,dtype='i4')); m.polygons.foreach_set('loop_total',np.full(len(f),n,'i4')); m.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    if uv is not None: l=m.uv_layers.new(); l.data.foreach_set('uv',np.asarray(uv,'f4')[f.ravel()].ravel())
    m.update(); m.validate(); m.materials.append(mat); o=bpy.data.objects.new(name,m); sc.collection.objects.link(o); return o
class M:
    def __init__(s,name): s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.b=s.t.nodes['Principled BSDF']
    def n(s,ty,inp={},**kw):
        x=s.t.nodes.new('ShaderNode'+ty)
        for k,v in kw.items(): setattr(x,k,v)
        for k,v in inp.items():
            if hasattr(v,'node'): s.t.links.new(v,x.inputs[k])
            else: x.inputs[k].default_value=v
        return x
    def set(s,**kw):
        for k,v in kw.items():
            k=k.replace('_',' ')
            if hasattr(v,'node'): s.t.links.new(v,s.b.inputs[k])
            else: s.b.inputs[k].default_value=v
    def math(s,op,a,b=0.,c=0.,clamp=False):
        x=s.t.nodes.new('ShaderNodeMath'); x.operation=op; x.use_clamp=clamp
        for i,v in enumerate((a,b,c)):
            if hasattr(v,'node'): s.t.links.new(v,x.inputs[i])
            else: x.inputs[i].default_value=v
        return x.outputs[0]
    def ramp(s,v,lo,hi,a=0.,b=1.):
        x=s.n('MapRange',{'Value':v,'From Min':lo,'From Max':hi,'To Min':a,'To Max':b}); x.interpolation_type='SMOOTHSTEP'; return x.outputs[0]
    def mix(s,f,a,b):
        x=s.t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'
        for i,v in ((0,f),(6,a),(7,b)):
            if hasattr(v,'node'): s.t.links.new(v,x.inputs[i])
            else: x.inputs[i].default_value=v
        return x.outputs[2]
    def obj(s): return s.n('TexCoord').outputs['Object']
    def noise(s,v,scale,detail=5,rough=.55,st=None):
        if st: v=s.n('Mapping',{'Vector':v,'Scale':st}).outputs[0]
        return s.n('TexNoise',{'Vector':v,'Scale':scale,'Detail':detail,'Roughness':rough}).outputs[0]
    def bump(s,h,st,d,nrm=None):
        i={'Height':h,'Strength':st,'Distance':d}
        if nrm is not None: i['Normal']=nrm
        return s.n('Bump',i).outputs[0]
# ---- gold
m=M('gold'); p=m.obj(); im=m.n('TexImage',{'Vector':m.n('TexCoord').outputs['UV']},image=bpy.data.images.load(D+'r/m.png')); im.image.colorspace_settings.name='Non-Color'
s=m.n('SeparateColor',{'Color':im.outputs[0]}); gr,hi,sc_=s.outputs[:3]; n1=m.noise(p,2.2,6); n2=m.noise(p,60,3)
col=m.mix(m.ramp(n1,.35,.7),(1.,.66,.25,1),(.90,.52,.17,1)); field=m.math('SUBTRACT',1.,hi); col=m.mix(m.math('MULTIPLY',field,.62),col,(.42,.20,.055,1)); col=m.mix(m.math('MULTIPLY',gr,.85),col,(.06,.030,.012,1))
m.set(Base_Color=col,Metallic=m.math('SUBTRACT',1.,m.math('MULTIPLY',gr,.45)),
      Roughness=m.math('ADD',m.math('ADD',m.ramp(n1,.3,.75,.15,.27),m.math('MULTIPLY',gr,.32)),m.math('MULTIPLY',field,.20)),Normal=m.bump(m.math('ADD',m.math('MULTIPLY',n2,.5),m.math('MULTIPLY',sc_,-1.)),.18,.006)); GOLD=m.m
# ---- steel plate: turned finish round the slot is not used, plain long grinding lines, wear, fingerprints
def steel(name,base,r0,r1,line=1.,grime=1.):
    m=M(name); p=m.obj(); g=m.noise(p,1.,8,.72,(.35,46,1)); g2=m.noise(p,1.,4,.6,(.12,11,1)); b=m.noise(p,1.5,7,.62); f=m.noise(p,9.,8,.7)
    sx=m.n('TexNoise',{'Vector':m.n('Mapping',{'Vector':p,'Rotation':(0,0,.5),'Scale':(.5,26,1)}).outputs[0],'Scale':1.3,'Detail':2}).outputs[0]; scr=m.ramp(sx,.70,.74)
    st=m.math('MULTIPLY',m.ramp(m.math('ADD',b,m.math('MULTIPLY',f,.35)),.72,1.02),grime*.8)
    c=m.mix(m.ramp(g2,.3,.7),tuple(base)+(1,),tuple(q*.72 for q in base)+(1,)); c=m.mix(m.math('MULTIPLY',st,.7),c,(.060,.052,.045,1))
    m.set(Base_Color=c,Metallic=m.math('SUBTRACT',1.,m.math('MULTIPLY',st,.35)),Roughness=m.math('ADD',m.math('ADD',m.ramp(g,.3,.72,r0,r1),m.math('MULTIPLY',st,.25)),m.math('MULTIPLY',b,.08)),
          Normal=m.bump(m.math('ADD',m.math('MULTIPLY',g,line),m.math('MULTIPLY',scr,-.7)),.30,.012)); return m.m
COLLAR=steel('collar',(.58,.59,.60),.16,.30,.6,.5)
PH=opt.get('cam','desk')=='phone'
def emis(name,col,E,core=0.,edge=1.):      # neon: pale where one looks through the middle of the tube, deep and dim at its edge
    m=M(name); f=m.ramp(m.n('LayerWeight',{'Blend':.5}).outputs['Facing'],.10,.62); c=m.mix(f,tuple(q+(1-q)*core for q in col)+(1,),tuple(q**1.35 for q in col)+(1,))
    m.set(Base_Color=(.02,.02,.02,1),Roughness=.08,Coat_Weight=1.,Coat_Roughness=.03,Emission_Color=c,Emission_Strength=m.math('MULTIPLY',E,m.ramp(f,0.,1.,1.,edge))); return m.m
AM,CY,RD=(1.,.36,.05),(.08,.72,1.),(1.,.035,.06)
AMBER=emis('amber',AM,g_('eam',4.2),.05,.30); CYAN=emis('cyan',CY,g_('ecy',5),.35,.25); RED=emis('red',RD,g_('erd',9),.14,.3); LABEL=emis('label',(1.,.56,.18),g_('ela',1.7)); LAB2=emis('label2',(.66,.88,1.),g_('el2',1.5))
m=M('dark'); m.set(Base_Color=(.012,.012,.013,1),Roughness=.7); DARK=m.m
m=M('cap'); m.set(Base_Color=(.012,.012,.013,1),Roughness=.35); CAP=m.m
m=M('rubber'); m.set(Base_Color=(.035,.037,.042,1),Roughness=.25); RUB=m.m
m=M('copper'); m.set(Base_Color=(1.,.45,.22,1),Metallic=1.,Roughness=.22); COP=m.m
# ---- wet painted steel: worn paint, bare metal, rust runs, drops of rain
def wet(name,paint,flat=False):
    m=M(name); p=m.n('NewGeometry').outputs['Position']; big=m.noise(p,.7,8,.65); fine=m.noise(p,9.,8,.7); run_=m.noise(p,1.,6,.65,(5.,1.,.35) if not flat else (1.2,1.2,1.)); br=m.noise(p,1.,6,.7,(.5,40,60) if not flat else (.5,40,1.))
    wear=m.ramp(m.math('ADD',big,m.math('MULTIPLY',fine,.42)),.80,.86); rust=m.math('MULTIPLY',m.ramp(run_,.56,.74),m.ramp(big,.42,.62))
    c=m.mix(m.ramp(fine,.3,.7),tuple(paint)+(1,),tuple(q*.6 for q in paint)+(1,)); c=m.mix(wear,c,(.30,.31,.32,1)); c=m.mix(m.math('MULTIPLY',rust,.75),c,(.085,.030,.012,1))
    def drops(sc,r,keep):
        v=m.n('TexVoronoi',{'Vector':p,'Scale':sc,'Randomness':1.}); g=m.n('SeparateColor',{'Color':v.outputs['Color']}).outputs[0]
        q=m.ramp(v.outputs['Distance'],r,r*.15); return m.math('MULTIPLY',q,m.math('GREATER_THAN',g,keep))
    d=m.math('MAXIMUM',drops(7.,.30,.55),m.math('MAXIMUM',drops(15.,.32,.45),drops(30.,.34,.5))); wetm=m.ramp(run_,.40,.62)
    r=m.math('SUBTRACT',m.math('ADD',.40,m.math('MULTIPLY',fine,.22)),m.math('MULTIPLY',wetm,.26)); r=m.math('MULTIPLY',r,m.math('SUBTRACT',1.,m.math('MULTIPLY',m.ramp(d,.02,.12),.85)))
    pud=m.ramp(big,.40,.52) if flat else 0.
    if flat: r=m.math('ADD',m.math('MULTIPLY',r,m.math('SUBTRACT',1.,pud)),m.math('MULTIPLY',pud,.045)); d=m.math('MULTIPLY',d,m.math('SUBTRACT',1.,pud))
    n=m.bump(m.math('ADD',m.math('MULTIPLY',fine,.5),m.math('ADD',m.math('MULTIPLY',br,.35),m.math('MULTIPLY',wear,-.6))),m.math('MULTIPLY',.35,m.math('SUBTRACT',1.,m.math('MULTIPLY',pud,.93))) if flat else .35,.012); n=m.bump(d,1.,.030,n)
    m.set(Base_Color=c,Metallic=m.math('ADD',.35,m.math('MULTIPLY',wear,.6)),Roughness=r,Normal=n,Coat_Weight=.35,Coat_Roughness=.12); return m.m
WALL=wet('wall',(.060,.070,.080)); FRAME=wet('frame',(.030,.034,.040)); LEDGE=wet('ledge',(.085,.095,.105),True)
# ---- coin: a turned body whose face follows the relief
H=np.load(D+'r/h.npy'); N=H.shape[0]; RC=2.; TH=.17; REL=.062; NT=2200 if SCALE>.6 else 1300
rr=np.concatenate([np.linspace(.0008,.93,640 if SCALE>.6 else 380),np.linspace(.93,.998,60)[1:]]); th=np.linspace(0,2*np.pi,NT,endpoint=False)
from numpy import cos,sin
def samp(x,y):
    u=np.clip((x+1)*N/2-.5,0,N-1.001); v=np.clip((1-y)*N/2-.5,0,N-1.001); i=u.astype(int); j=v.astype(int); fu=u-i; fv=v-j
    return (H[j,i]*(1-fu)+H[j,i+1]*fu)*(1-fv)+(H[j+1,i]*(1-fu)+H[j+1,i+1]*fu)*fv
R_,T_=np.meshgrid(rr,th,indexing='ij'); x,y=R_*cos(T_),R_*sin(T_); V=[np.stack([x*RC,-(TH+REL*samp(x,y)),y*RC],-1).reshape(-1,3)]; U=[np.stack([(x+1)/2,(y+1)/2],-1).reshape(-1,2)]
top=-V[0][-NT:,1].mean(); reeds=.5+.5*np.sign(np.sin(th*165))*np.abs(np.sin(th*165))**.45
rows=[(1.004,top-.006,0),(1.010,top-.020,.0),(1.010,top-.036,.010),(1.010,-top+.036,.010),(1.010,-top+.020,0),(1.004,-top+.006,0),(.95,-top,0),(.0,-top+.03,0)]
for q,d,am in rows: rad=(q-am*(1-reeds))*RC; V.append(np.stack([rad*cos(th),np.full(NT,-d),rad*sin(th)],1)); U.append(np.stack([.5+.498*cos(th),.5+.498*sin(th)],1))
V=np.concatenate(V); U=np.concatenate(U); nr=len(V)//NT; i=(np.arange(nr-1)[:,None]*NT+np.arange(NT)[None]).ravel(); j=(np.arange(nr-1)[:,None]*NT+(np.arange(NT)+1)%NT).ravel(); F=np.stack([i,j,j+NT,i+NT],1)[:,::-1]
coin=mesh('coin',V,F,GOLD,U)
# ---- where everything goes. x across, z up, the wall is y=0, in units of 128 pixels
class L: pass
if PH: L.W,L.rows=924/128,(690,270,500); L.tiles=4; L.coinx,L.cs,L.cy=1.35,.68,-1.8
else: L.W,L.rows=1692/128.18,(500,330,470); L.coinx,L.cs,L.cy=2.75,.76,-1.95
px=(924 if PH else 1692)/L.W; BOT=-1.35; z3=BOT+L.rows[2]/px; z2=z3+L.rows[1]/px; z1=z2+L.rows[0]/px; X=L.W/2
def put(o,M_): o.matrix_world=M_@o.matrix_world; return o
def box(x0,x1,z0,z1,y,d,mat,bev=.03):
    bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,y+d/2,(z0+z1)/2)); o=bpy.context.object; o.scale=(x1-x0,d,z1-z0); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3; b.harden_normals=True; o.data.materials.append(mat)
    for q in o.data.polygons: q.use_smooth=True
    return o
def tube(pts,r,mat,closed=False):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=6; cu.use_fill_caps=True; s_=cu.splines.new('POLY'); s_.points.add(len(pts)-1); s_.points.foreach_set('co',np.column_stack([np.asarray(pts,'f4'),np.ones(len(pts))]).ravel()); s_.use_cyclic_u=closed; s_.use_smooth=True
    cu.materials.append(mat); o=bpy.data.objects.new('t',cu); sc.collection.objects.link(o); return o
def fillet(P,r,closed=False,n=9):     # a tube cannot have a sharp corner
    P=[np.array(q,float) for q in P]; k=len(P); out=[]
    for i in range(k):
        if not closed and i in (0,k-1): out.append(P[i]); continue
        a,b,c=P[i-1],P[i],P[(i+1)%k]; u,v=(a-b),(c-b); lu,lv=np.linalg.norm(u),np.linalg.norm(v); q=min(r,lu*.49,lv*.49)
        for t in np.linspace(0,1,n): out.append((1-t)**2*(b+u/lu*q)+2*t*(1-t)*b+t*t*(b+v/lv*q))
    return np.array(out)
YT=-.24
def neon(P,x,z,s,mat,r=.040,closed=False,fil=.16,y=YT):
    Q=fillet(P,fil,closed) if fil else np.array(P,float); Q=np.column_stack([x+Q[:,0]*s,np.full(len(Q),y),z+Q[:,1]*s])
    if closed: # opened at the lowest left point, where the two electrodes go into the wall
        k=int(np.argmin(Q[:,2]*1.0+Q[:,0]*.02)); Q=np.roll(Q,-k,0); d=Q[1]-Q[0]; Q=np.vstack([Q[0]+d*.0,Q[1:],Q[0]-(Q[0]-Q[-1])*min(.9,.10/max(1e-6,np.linalg.norm(Q[0]-Q[-1])))])
    tube(Q,r,mat)
    for a in (Q[0],Q[-1]): tube([a,a+np.array([0,.06,0]),a+np.array([0,-y+.02,0])],r*1.5,CAP)
    L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
    for t in np.arange(.55,L_[-1]-.3,1.15): q=np.array([np.interp(t,L_,Q[:,k]) for k in range(3)]); tube([q+np.array([0,r*.6,0]),q+np.array([0,-y+.02,0])],.016,CAP)
w_=.58
FONT={'D':[([(0,0),(0,1),(w_*.62,1),(w_,.72),(w_,.28),(w_*.62,0)],1)],'E':[([(w_*.92,1),(0,1),(0,0),(w_*.92,0)],0),([(.10,.5),(w_*.80,.5)],0)],'C':[([(w_,.78),(w_,1),(0,1),(0,0),(w_,0),(w_,.22)],0)],
 'L':[([(0,1),(0,0),(w_*.9,0)],0)],'O':[([(0,0),(0,1),(w_,1),(w_,0)],1)],'U':[([(0,1),(0,0),(w_,0),(w_,1)],0)],'Y':[([(0,1),(w_/2,.48),(w_,1)],0),([(w_/2,.38),(w_/2,0)],0)],
 'R':[([(0,0),(0,1),(w_,1),(w_,.46),(.10,.46)],0),([(w_*.52,.36),(w_,0)],0)],'H':[([(0,0),(0,1)],0),([(w_,0),(w_,1)],0),([(.10,.5),(w_-.10,.5)],0)],'M':[([(0,0),(0,1),(w_*.6,.42),(w_*1.2,1),(w_*1.2,0)],0)],
 'I':[([(0,0),(0,1)],0)],'N':[([(0,0),(0,1),(w_,0),(w_,1)],0)],'S':[([(w_,.80),(w_,1),(0,1),(0,.52),(w_,.52),(w_,0),(0,0),(0,.20)],0)],'T':[([(0,1),(w_,1)],0),([(w_/2,.90),(w_/2,0)],0)]}
def word(t,x,z,h,mat,r=.036,gap=.26,space=.50):
    for ch in t:
        if ch==' ': x+=space*h; continue
        for P,cl in FONT[ch]: neon(P,x,z,h,mat,r,bool(cl),.17 if ch not in 'MNY' else .05)
        x+=(max(q[0] for P,_ in FONT[ch] for q in P)+gap)*h
    return x-gap*h
def text(t,x,z,size,mat,y=-.045,align='LEFT',sp=1.12):
    cu=bpy.data.curves.new('w','FONT'); cu.body=t; cu.size=size; cu.space_character=sp; cu.align_x=align; cu.extrude=.018; cu.bevel_depth=.004; cu.font=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf',check_existing=True); cu.materials.append(mat)
    o=bpy.data.objects.new('w',cu); sc.collection.objects.link(o); o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(math.pi/2,4,'X'); return o
def screw(x,z,y=0.,r=.085,rot=.3):
    n=40; t=np.linspace(0,2*np.pi,n,endpoint=False); pr=[(0.,.05),(.70,.048),(.93,.034),(1.,.0),(1.,-.05)]
    V=np.concatenate([np.column_stack([x+r*q*cos(t),np.full(n,y-h_),z+r*q*sin(t)]) for q,h_ in pr]); F=np.concatenate([np.stack([np.arange(n)+k*n,(np.arange(n)+1)%n+k*n,(np.arange(n)+1)%n+(k+1)*n,np.arange(n)+(k+1)*n],1) for k in range(len(pr)-1)]); mesh('screw',V,F,COLLAR)
    k=np.arange(6)*np.pi/3+rot; mesh('hex',np.column_stack([x+r*.46*cos(k),np.full(6,y-.052),z+r*.46*sin(k)]),[(0,1,2),(0,2,3),(0,3,4),(0,4,5)],DARK)
# ---- wall
rng=np.random.default_rng(4); G=.022
box(-X-2,X+2,-3,z1+3,.35,.3,DARK,.001)
def panel(x0,x1,z0,z1,mat=WALL,y=0.,d=.3,scr=True,ins=.17):
    box(x0+G,x1-G,z0+G,z1-G,y,d,mat)
    if scr:
        for sx in (x0+ins,x1-ins):
            for sz in (z0+ins,z1-ins): screw(sx,sz,y,rot=rng.uniform(0,6))
panel(-X-1,X+1,z1,z1+2.5,scr=False); 
panel(-X,X,z2,z1); panel(-X,X,-.02,z3,scr=False); screw(-X+.17,z3-.17); screw(X-.17,z3-.17)
for s_ in (-1,1): panel(min(s_*X,s_*(X+2)),max(s_*X,s_*(X+2)),-.1,z1,scr=False)
tw=2*X/4
for i in range(4):
    x0=-X+i*tw; f=.085 if PH else .12; panel(x0,x0+tw,z3,z2,FRAME,scr=False); 
    # a raised frame round a sunk plate
    for a,b,c,d in ((x0+G,x0+f,z3+G,z2-G),(x0+tw-f,x0+tw-G,z3+G,z2-G),(x0+G,x0+tw-G,z3+G,z3+f),(x0+G,x0+tw-G,z2-f,z2-G)): box(a,b,c,d,-.13,.2,WALL,.018)
    if not PH:
        for sx in (x0+.26,x0+tw-.26):
            for sz in (z3+.26,z2-.26): screw(sx,sz,0.,.06,rng.uniform(0,6))
# ---- signs
def arc(cx,cz,r,a0,a1,n=26): t=np.radians(np.linspace(a0,a1,n)); return [(cx+r*math.cos(q),cz+r*math.sin(q)) for q in t]
CLOUD=[(-.62,-.42)]+arc(-.66,-.10,.32,262,100)+arc(-.30,.16,.36,165,62)+arc(.18,.12,.40,122,28)+arc(.66,-.09,.33,82,-82)+[(.60,-.42)]
def cloud(x,z,s):
    neon(CLOUD,x,z,s,CYAN,.055,True,0,-.26); neon([(-.98,-.72),(.98,.74)],x,z,s,RED,.062,False,0,-.46)
    # the lines that used to feed it, cut
    for k,(dx,l,b) in enumerate(((-.30,.95,.10),(-.12,.62,-.06),(.10,1.12,.05))):
        l*=s*(.22 if PH else .46); t=np.linspace(0,1,20); P=np.column_stack([x+dx*s+b*np.sin(t*3.0)*t,-.10-.16*np.sin(t*2.6),z-.42*s-t*l]); tube(P,.042,RUB)
        e=P[-1]; d=P[-1]-P[-3]; d/=np.linalg.norm(d)
        for j in range(9): q=rng.normal(size=3)*.35; q[1]-=.1; tube([e-d*.02,e+d*.07+q*.03,e+(d+q)*rng.uniform(.12,.21)],.0105,COP)
def grinder(x,z,s): neon([(-.30,.50),(-.16,.20),(.16,.20),(.30,.50)],x,z,s,AMBER,closed=True,fil=.05); neon([(-.20,.12),(-.20,-.50),(.24,-.50),(.24,-.42),(.02,-.42),(.02,-.12),(.20,-.12),(.20,.12)],x,z,s,AMBER,closed=True,fil=.05); neon([(.09,-.20),(.09,-.33)],x,z,s,AMBER,fil=0)
def washer(x,z,s): neon([(-.40,-.50),(-.40,.50),(.40,.50),(.40,-.50)],x,z,s,AMBER,closed=True,fil=.10); neon(arc(0,-.09,.25,0,350,40),x,z,s,AMBER,closed=True,fil=0); neon([(-.27,.33),(-.05,.33)],x,z,s,AMBER,fil=0); neon(arc(.23,.33,.055,0,340,16),x,z,s,AMBER,.03,True,0); neon([(-.13+.026*i,-.10+.045*math.sin(i*.63)) for i in range(11)],x,z,s,AMBER,.030,fil=0)
def tv(x,z,s): neon([(-.62,-.16),(-.62,.50),(.62,.50),(.62,-.16)],x,z,s,AMBER,closed=True,fil=.09); neon([(-.10,.02),(-.10,.34),(.17,.18)],x,z,s,AMBER,closed=True,fil=.03); neon([(-.30,-.50),(-.30,-.30),(.30,-.30),(.30,-.50)],x,z,s,AMBER,closed=True,fil=.05)
def meat(x,z,s):
    neon([(-.60,-.32)]+arc(-.05,-.32,.0,0,1,1)[:0]+[(-.55,-.02),(-.30,.17),(.06,.17),(.42,.06),(.56,-.32)],x,z,s,AMBER,closed=True,fil=.16); neon([(-.70,-.49),(.66,-.49)],x,z,s,AMBER,fil=0)
    neon([(-.33,-.03),(-.24,-.17)],x,z,s,AMBER,.030,fil=0); neon([(-.13,.0),(-.04,-.14)],x,z,s,AMBER,.030,fil=0)
    neon([(.375,.235),(.135,-.17)],x,z,s,AMBER,.034,fil=0,y=-.36); neon(arc(.47,.40,.19,240,-105,34),x,z,s,AMBER,.036,True,0,-.36); neon([(.47,.40),(.555,.485)],x,z,s,AMBER,.028,fil=0,y=-.36)
IC=((grinder,'COFFEE GRINDER','GRINDER'),(washer,'WASHER AND DRYER','WASHER'),(tv,'TV BOX','TV BOX'),(meat,'MEAT THERMOMETER','MEAT PROBE'))
for i,(fn,a_,b_) in enumerate(IC):
    xc=-X+(i+.5)*tw
    if PH: fn(xc,z3+1.30,{tv:.90,meat:.90}.get(fn,.98)); text(b_,xc,z3+.28,.33,LABEL,align='CENTER',sp=1.05)
    else: fn(xc,z3+1.66,1.32); text(a_,xc,z3+.33,.37,LABEL,align='CENTER',sp=1.10)
if PH:
    cloud(0,z1-1.42,1.42); h=.86; word('DECLOUD',-2.40,z2+1.98,h,AMBER,.040,.25); word('YOUR HOME',-2.40,z2+1.10,h*.80,AMBER,.036,.25,.42)
    text('TYLER FELDSTEIN, CYBERSECURITY ARCHITECT',0,z2+.63,.34,LAB2,align='CENTER',sp=1.08); text('OPEN TO NEW WORK',0,z2+.22,.34,LABEL,align='CENTER',sp=1.08)
    word('INSERT',-3.05,1.18,.42,AMBER,.026,.27); word('COIN',-3.05,.52,.42,AMBER,.026,.27); text('BITCOIN TIPS',-3.07,.13,.32,LABEL)
else:
    cloud(3.55,z2+2.08,1.72); word('DECLOUD',-5.85,z2+2.28,.98,AMBER,.044); word('YOUR HOME',-5.85,z2+1.02,.80,AMBER,.040,.255,.46)
    text('TYLER FELDSTEIN, CYBERSECURITY ARCHITECT',-5.88,z2+.44,.40,LAB2,sp=1.10); text('OPEN TO NEW WORK',-5.88+5.75,z2+.44,.40,LABEL,sp=1.10)
    word('INSERT COIN',-5.75,.98,.62,AMBER,.034,.26,.5); text('BITCOIN TIPS',-5.78,.42,.40,LABEL,sp=1.10)
# ---- ledge, slot and coin
A=Matrix.Translation((L.coinx,L.cy,0))@Matrix.Rotation(math.radians(g_('turn',24)),4,'Z')@Matrix.Scale(L.cs,4)
SINK=g_('sink',.72); coin.matrix_world=A@Matrix.Translation((0,.10,RC-SINK))@Matrix.Rotation(math.radians(g_('lean',-10.0)),4,'X')
# ---- plate with the slot
def stadium(L,W,n=40):
    r=W/2; c=L/2-r; t=np.linspace(-np.pi/2,np.pi/2,n); return np.concatenate([np.stack([c+r*cos(t),r*sin(t)],1),np.stack([-c-r*cos(t),-r*sin(t)],1)])
SL,SW=4.36,.60
def ring(name,prof,mat):       # prof: list of (grow, z) from the inside out
    P=[]; 
    for gq,z in prof: s_=stadium(SL+2*gq,SW+2*gq); P.append(np.column_stack([s_,np.full(len(s_),z)]))
    n=len(P[0]); V=np.concatenate(P); F=[]
    for k in range(len(P)-1): i=np.arange(n)+k*n; j=(np.arange(n)+1)%n+k*n; F.append(np.stack([i,j,j+n,i+n],1))
    return mesh(name,V,np.concatenate(F),mat)
ring('collar',[(0,-1.8),(0,.10),(.006,.125),(.02,.145),(.04,.155),(.06,.16),(.40,.16),(.42,.157),(.44,.147),(.455,.13),(.46,.11),(.46,.012),(.475,.0),(.49,-.03)],COLLAR)

col_=bpy.data.objects['collar']; col_.matrix_world=A
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-5,-.30)); pl=bpy.context.object; pl.scale=(60,10.02,.6); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); pl.data.materials.append(LEDGE)
def cutter(poly,z0,z1):
    n=len(poly); V=np.concatenate([np.column_stack([poly,np.full(n,z)]) for z in (z0,z1)]); me=bpy.data.meshes.new('c'); me.from_pydata(V.tolist(),[],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]); o=bpy.data.objects.new('cut',me); sc.collection.objects.link(o); o.hide_render=True; return o
ct=cutter(stadium(SL+.96,SW+.96),-2,2); ct.matrix_world=A; bpy.context.view_layer.update(); b=pl.modifiers.new('b','BOOLEAN'); b.object=ct; b.operation='DIFFERENCE'; b.solver='EXACT'
# ---- light
def area(at,to,E,sx,sy,col,only=None):
    q=bpy.data.lights.new('l','AREA'); q.shape='RECTANGLE'; q.size=sx; q.size_y=sy; q.energy=E; q.color=col; o=bpy.data.objects.new('l',q); sc.collection.objects.link(o); o.location=at; o.rotation_euler=(Vector(to)-Vector(at)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False
    if only: c_=bpy.data.collections.new('only'); [c_.objects.link(k) for k in only]; o.light_linking.receiver_collection=c_
    return o
T=lambda x,y,z: tuple(A@Vector((x,y,z)))
area(T(0,0,-1.6),T(0,0,1),g_('slot',900)*L.cs**2,3.8*L.cs,.5*L.cs,AM); area(T(0,-.42,.05),T(0,-.05,1.2),g_('lip',22)*L.cs**2,3.4*L.cs,.10,AM)
area(T(7.6,-12.5,g_('cz',5.0)),T(0,0,1.4),g_('card',330)*L.cs**2,3.6*L.cs,4.6*L.cs,(1.,.90,.76),[coin,col_])
area(T(-7,-2,3.0),T(0,0,1.4),g_('rim',120)*L.cs**2,1.5,5,(.35,.8,1.),[coin,col_])
area((-X-1.5,-3.2,z1+3.0),(0,0,z2),g_('top',800),9,1.2,(.42,.70,1.))          # street light, grazing from the upper left
area((0,-16,9),(0,0,4),g_('fill',420),16,8,(.45,.68,1.))
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; bg=wd.node_tree.nodes['Background']; bg.inputs[0].default_value=(.10,.17,.23,1); bg.inputs[1].default_value=g_('amb',.10)
# ---- camera: looks straight ahead and is shifted, so that the joints of the wall stay level and upright
RX=924 if PH else 1692; RY=sum(L.rows); DI=26.; zc=7.; mid=(z1+BOT)/2
cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; cd.sensor_fit='HORIZONTAL'; cd.sensor_width=36; cd.lens=36*DI/L.W; cd.clip_end=400
co.matrix_world=Matrix.Translation((0,-DI,zc))@Matrix.Rotation(math.pi/2,4,'X'); cd.shift_y=(mid-zc)/L.W
cd.dof.use_dof=True; cd.dof.focus_distance=DI+L.cy*.35; cd.dof.aperture_fstop=cd.lens/1000/g_('ap',.018)/10
c=sc.cycles; sc.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices()
for d in pr.devices: d.use=d.type=='METAL'
c.device='GPU'; c.samples=SPP; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.use_adaptive_sampling=True; c.adaptive_threshold=.01; c.max_bounces=6; c.sample_clamp_indirect=5
sc.render.resolution_x=int(RX*SCALE); sc.render.resolution_y=int(RY*SCALE); sc.render.resolution_percentage=100; sc.view_settings.view_transform='Raw'
i=sc.render.image_settings; i.file_format='OPEN_EXR'; i.color_depth='32'; sc.render.filepath=D+'r/'+TAG+'.exr'; bpy.ops.render.render(write_still=True)
import OpenImageIO as oiio
np.savez(D+'r/'+TAG+'.npz',rgb=oiio.ImageBuf(D+'r/'+TAG+'.exr').get_pixels(oiio.FLOAT)[...,:3],rows=np.array(L.rows),coin=np.array([.5+L.coinx/L.W,(z1+.55)/(z1-BOT)])); print('DONE')
