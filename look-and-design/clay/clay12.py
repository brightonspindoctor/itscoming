import bpy,bmesh,math,random,sys
from mathutils import Vector as V,Matrix,Euler
R=random.Random(3)
which=sys.argv[1]; scale=float(sys.argv[2]); spp=int(sys.argv[3]); out=sys.argv[4]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; col=sc.collection
def lin(h):
    h=h.lstrip('#'); return tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in(int(h[i:i+2],16)/255 for i in(0,2,4)))+(1,)
MATS={}
def clay(h,rough=.52,prints=1,sss=.06,sheen=0,k=1.0):
    key=(h,rough,prints,k)
    if key in MATS: return MATS[key]
    m=bpy.data.materials.new(h); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; p=n['Principled BSDF']
    tc=n.new('ShaderNodeTexCoord'); geo=n.new('ShaderNodeNewGeometry')
    oi=n.new('ShaderNodeObjectInfo'); add=n.new('ShaderNodeVectorMath'); l.new(geo.outputs['Position'],add.inputs[0]); 
    sm=n.new('ShaderNodeVectorMath'); sm.operation='SCALE'; sm.inputs[0].default_value=(13,7,5); l.new(oi.outputs['Random'],sm.inputs['Scale']); l.new(sm.outputs[0],add.inputs[1])
    def noise(s,d=3):
        q=n.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=s; q.inputs['Detail'].default_value=d; l.new(add.outputs[0],q.inputs['Vector']); return q
    big=noise(2.2/k,2); mid=noise(7/k,3); fine=noise(60/k,2)
    # fingerprints: ridged waves, masked in patches
    w=n.new('ShaderNodeTexWave'); w.wave_type='RINGS'; w.inputs['Scale'].default_value=9/k; w.inputs['Distortion'].default_value=7; w.inputs['Detail'].default_value=1; w.inputs['Detail Scale'].default_value=.7; l.new(add.outputs[0],w.inputs['Vector'])
    mask=n.new('ShaderNodeMapRange'); mask.inputs['From Min'].default_value=.52; mask.inputs['From Max'].default_value=.66; l.new(noise(1.7/k,1).outputs[0],mask.inputs['Value'])
    mul=n.new('ShaderNodeMath'); mul.operation='MULTIPLY'; l.new(w.outputs['Fac'],mul.inputs[0]); l.new(mask.outputs[0],mul.inputs[1])
    prev=None
    for src,st,di in((big.outputs[0],.5,.16*k),(mid.outputs[0],.5,.05*k),(mul.outputs[0],.35*prints,.012*k),(fine.outputs[0],.25,.006*k)):
        b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=st; b.inputs['Distance'].default_value=di; l.new(src,b.inputs['Height'])
        if prev: l.new(prev.outputs[0],b.inputs['Normal'])
        prev=b
    l.new(prev.outputs[0],p.inputs['Normal'])
    c=lin(h); mix=n.new('ShaderNodeMix'); mix.data_type='RGBA'; mix.inputs[6].default_value=tuple(x*.82 for x in c[:3])+(1,); mix.inputs[7].default_value=tuple(min(1,x*1.12+.004) for x in c[:3])+(1,)
    l.new(mid.outputs[0],mix.inputs[0]); l.new(mix.outputs[2],p.inputs['Base Color'])
    p.inputs['Roughness'].default_value=rough; p.inputs['Subsurface Weight'].default_value=sss; p.inputs['Subsurface Radius'].default_value=(.12,.07,.05); p.inputs['Specular IOR Level'].default_value=.42
    MATS[key]=m; return m
TX=bpy.data.textures.new('l',type='CLOUDS'); TX.noise_scale=.55; TX.noise_depth=1
TS=bpy.data.textures.new('s',type='CLOUDS'); TS.noise_scale=.2; TS.noise_depth=1
def fin(o,mat,bev=0,sub=2,lump=.05,simple=False,tex=None,parent=None):
    o.data.materials.clear(); o.data.materials.append(mat if not isinstance(mat,str) else clay(mat))
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=4; b.limit_method='ANGLE'; b.angle_limit=.6
    if sub:
        s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=sub; s.subdivision_type='SIMPLE' if simple else 'CATMULL_CLARK'
    if lump:
        d=o.modifiers.new('d','DISPLACE'); d.texture=tex or (TX if lump>=.035 else TS); d.texture_coords='GLOBAL'; d.strength=lump*2; d.mid_level=.5
    if o.type=='MESH':
        for f in o.data.polygons: f.use_smooth=True
    if parent: o.parent=parent
    return o
def mesh(name,verts,faces):
    m=bpy.data.meshes.new(name); m.from_pydata(verts,[],faces); m.update(); o=bpy.data.objects.new(name,m); col.objects.link(o); return o
def grid_box(w,d,h,step=.12):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); 
    for v in bm.verts: v.co=V((v.co.x*w,v.co.y*d,v.co.z*h))
    me=bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('b',me); col.objects.link(o); return o
def box(x,y,z,w,d,h,mat,bev=.08,lump=.03,rot=0,parent=None,tilt=(0,0)):
    o=grid_box(w,d,h); o.location=(x,y,z+h/2); o.rotation_euler=(tilt[0],tilt[1],rot)
    b=o.modifiers.new('b','BEVEL'); b.width=min(bev,.45*min(w,d,h)); b.segments=4; b.limit_method='NONE'
    r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=max(.012,min(.05,min(w,d,h)/6)); r.use_smooth_shade=True
    return fin(o,mat,0,0,lump,parent=parent)
def ball(x,y,z,r,mat,s=(1,1,1),lump=None,rot=(0,0,0),parent=None,sub=4):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r); me=bpy.data.meshes.new('i'); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new('i',me); col.objects.link(o); o.location=(x,y,z); o.scale=s; o.rotation_euler=rot
    return fin(o,mat,0,0 if r<.6 else 1,r*.07 if lump is None else lump,parent=parent)
def lathe(x,y,z,prof,mat,lump=.02,rot=(0,0,0),parent=None,seg=40):
    # prof: smooth radius profile [(r,z)]
    P=[]; N=8
    for i in range(len(prof)-1):
        p0=prof[max(0,i-1)];p1=prof[i];p2=prof[i+1];p3=prof[min(len(prof)-1,i+2)]
        for k in range(N):
            u=k/N; P.append(tuple(.5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3) for a,b,c,d in zip(p0,p1,p2,p3)))
    P.append(prof[-1]); vs=[];fs=[]
    for r,h in P:
        for j in range(seg): a=2*math.pi*j/seg; vs.append((max(r,.001)*math.cos(a),max(r,.001)*math.sin(a),h))
    for i in range(len(P)-1):
        for j in range(seg): fs.append((i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j))
    o=mesh('l',vs,fs); o.location=(x,y,z); o.rotation_euler=rot; return fin(o,mat,0,0,lump,parent=parent)
def snake(pts,r,mat,lump=.03,taper=None,parent=None,cyc=False):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=6; c.use_fill_caps=True; c.resolution_u=14
    s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1); s.use_cyclic_u=cyc
    for i,p in enumerate(pts):
        b=s.bezier_points[i]; b.co=p; b.handle_left_type=b.handle_right_type='AUTO'; b.radius=(taper[i] if taper else 1)
    o=bpy.data.objects.new('c',c); col.objects.link(o)
    if parent: o.parent=parent
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    o=bpy.data.objects.new('cm',me); col.objects.link(o); fin(o,mat,0,0,lump,parent=parent)
    for q,k in((pts[0],0),(pts[-1],-1)):
        if not cyc: ball(*q,r*(taper[k] if taper else 1)*.99,mat,parent=parent,sub=3)
    return o
def empty(x,y,z,rz=0,s=1,tilt=0):
    e=bpy.data.objects.new('e',None); col.objects.link(e); e.location=(x,y,z); e.rotation_euler=(0,tilt,rz); e.scale=(s,)*3; return e
# ---------- props
def P(x,y,z=0): return (x-3.2,3.2-y,z)
DOUGH='#e8b48c'
def hut(cx,cy,w,d,h,wall,roof,z=0,parent=None,rot=0):
    e=empty(cx,cy,z,rot,1); e.parent=parent
    box(0,0,0,w,d,h,wall,.1,.05,parent=e)
    rh=d*.52; ov=.2; X=w/2+ov; Y=d/2+ov; b=h-.1
    # gable
    g=mesh('g',[(sx*w/2*.97,sy*d/2*.96,h-.12) for sx in(-1,1) for sy in(-1,1)]+[(-w/2*.97,0,h+rh*.9),(w/2*.97,0,h+rh*.9)],[(0,1,3,2),(0,4,1),(2,3,5),(0,2,5,4),(1,4,5,3)])
    r=g.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=.04; fin(g,wall,0,0,.03,parent=e)
    L=math.hypot(Y,rh+.1); an=math.atan2(rh+.1,Y)
    for s in(-1,1):
        o=box(0,s*Y/2,h-.18+(rh+.1)/2,2*X,L+.08,.17,roof,.08,.05,parent=e); o.rotation_euler=(-s*an,0,0)
    snake([(-X-.02,0,h+rh+.0),(0,.02,h+rh+.03),(X+.02,0,h+rh)],.1,roof,.03,parent=e)
    box(w/2+.02,0,0,.1,.42,.62*h+.08,'#5b3a4a',.05,.015,parent=e); ball(w/2+.09,-.12,.32,.035,'#ffd45e',parent=e)
    n=max(1,int(w/.7))
    for k in range(n):
        a=(k-(n-1)/2)*.7
        box(a,-d/2-.02,.3*h,.36,.1,.4*h,'#ffdf7a',.05,.012,parent=e)
        snake([(a,-d/2-.085,.3*h+.03),(a,-d/2-.085,.7*h-.02)],.022,'#8a5238',.004,parent=e); snake([(a-.16,-d/2-.085,.5*h),(a+.16,-d/2-.085,.5*h)],.022,'#8a5238',.004,parent=e)
    box(-w*.22,d*.12,h+rh*.55,.24,.24,.6,'#a86a5a',.05,.03,parent=e)
    return e
def tree(x,y,z=0,h=1,c='#3f9d5a',parent=None):
    e=empty(x,y,z,R.uniform(0,6),h,R.uniform(-.06,.06)); e.parent=parent
    lathe(0,0,0,[(.0,0),(.12,.0),(.1,.2),(.09,.45)],'#7a4a32',.02,parent=e)
    for r,b,t in((.5,.28,.62),(.4,.6,.6),(.28,.92,.6)):
        lathe(R.uniform(-.03,.03),R.uniform(-.03,.03),b,[(.0,.03),(r*.75,-.02),(r,.05),(r*.72,t*.42),(r*.3,t*.82),(0.04,t),(0,t+.01)],c,.05,parent=e)
def bush(x,y,z,s,c,parent=None):
    for k in range(4): ball(x+R.uniform(-.1,.1)*s,y+R.uniform(-.1,.1)*s,z+.08*s+R.uniform(0,.08)*s,.13*s,c,parent=parent,sub=3)
SK=['#eeb48e','#8f5a3c','#d99a6c','#f3c9a8']
def person(x,y,z,shirt,skin,hat='',hair='#4a2a1c',s=1,rz=math.radians(45),mood=0,arms='down',parent=None):
    e=empty(x,y,z,rz,s); e.parent=parent
    for q in(-1,1):
        lathe(q*.12,0,.0,[(0,0),(.09,.0),(.085,.12),(.08,.26)],'#3a4568',.012,parent=e); ball(q*.12,-.06,.05,.1,'#4a2f28',(1,1.35,.62),parent=e,sub=3)
    lathe(0,0,.2,[(0,0),(.27,.02),(.29,.14),(.25,.36),(.17,.54),(.09,.62),(0,.63)],shirt,.03,parent=e)
    H=1.03; hr=.29
    ball(0,0,H,hr,skin,(1,.95,.96),.03,parent=e)
    ball(0,-.285,H-.03,.055,skin,parent=e,sub=3)
    for q in(-1,1):
        ball(q*.1,-.262,H+.04,.036,'#17131a',(1,.6,1.15),0,parent=e,sub=3); ball(q*.1+.012,-.297,H+.056,.011,'#ffffff',(1,.6,1),0,parent=e,sub=3); ball(q*.28,0,H-.01,.06,skin,(.6,1,1),parent=e,sub=3)
        ball(q*.17,-.225,H-.07,.05,'#e8837a',(1,.35,.7),0,parent=e,sub=3)
    m=[(-.08,-.262,H-.105),(0,-.272,H-.135 if mood>=0 else H-.085),(.08,-.262,H-.105)]
    if mood<9: snake(m,.014,'#7a2f2a',0,parent=e)
    else: ball(0,-.262,H-.12,.045,'#5a1f1c',(1,.5,1.2),0,parent=e,sub=3)
    A={'down':[(.22,0,.68),(.36,-.03,.52),(.38,-.09,.36)],'up':[(.2,0,.68),(.38,-.02,.78),(.46,-.04,1.02)],'carry':[(.21,0,.66),(.34,-.16,.52),(.2,-.36,.5)],'hold':[(.22,0,.68),(.38,-.08,.6),(.34,-.24,.72)]}
    al,ar=(arms,arms) if isinstance(arms,str) else arms
    for q,aa in((-1,al),(1,ar)):
        p=[(q*a,b,c) for a,b,c in A[aa]]; snake(p,.07,shirt,.012,parent=e); ball(*p[-1],.085,skin,parent=e,sub=3)
    if hat=='cap':
        lathe(0,.0,H+.09,[(.3,-.01),(.305,.06),(.25,.2),(.12,.28),(0,.29)],'#c8352e',.02,parent=e); ball(0,-.25,H+.1,.2,'#a32822',(1.05,.95,.18),.01,parent=e); ball(0,0,H+.39,.05,'#a32822',parent=e,sub=3)
        for q in(-1,1): ball(q*.285,.03,H-.03,.11,'#8a5a3a',(.45,.9,1.35),parent=e,sub=3)
    elif hat=='straw':
        lathe(0,0,H+.13,[(0,0),(.46,-.02),(.5,.02),(.44,.05),(.27,.05),(.25,.2),(.14,.27),(0,.28)],'#f0c04a',.03,parent=e); snake([(.27*math.cos(a),.27*math.sin(a),H+.21) for a in(0,1.05,2.1,3.14,4.2,5.24)],.03,'#c8352e',0,parent=e,cyc=True)
    elif hat=='hard':
        lathe(0,0,H+.1,[(0,.0),(.33,-.01),(.35,.02),(.3,.05),(.27,.17),(.15,.27),(0,.28)],'#ff9a2e',.015,parent=e); snake([(0,-.3,H+.16),(0,-.17,H+.36),(0,0,H+.4),(0,.2,H+.34)],.035,'#e07d14',0,parent=e)
    elif hat=='jester':
        lathe(0,0,H+.13,[(0,.27),(.16,.23),(.27,.14),(.31,.0),(.3,-.05),(0,-.05)][::-1],'#c23a8c',.015,parent=e)
        for (hx,hy,hz),cc in(((-.52,-.04,H+.2),'#f0b02e'),((.52,-.04,H+.2),'#3f9d8a'),((.05,.02,H+.72),'#c23a8c')):
            mid=(hx*.62,hy,max(hz,H+.42)+.06); snake([(hx*.15,0,H+.2),mid,(hx,hy,hz)],.12,cc,.012,taper=[1.35,1,.4],parent=e); ball(hx,hy-.01,hz-(.04 if abs(hx)>.2 else -.05),.062,'#ffd84a',parent=e,sub=3)
        for k in range(10):
            a=k*math.pi/5; ball(.21*math.cos(a),.19*math.sin(a),.79,.085,('#f0b02e','#3f9d8a')[k%2],(1,1,.6),parent=e,sub=3)
    elif hat=='scarf':
        lathe(0,.05,H+.05,[(0,.27),(.15,.25),(.26,.15),(.305,.02),(.3,-.04),(0,-.04)][::-1],'#e2685f',.015,rot=(-.38,0,0),parent=e)
        ball(0,.27,H-.05,.17,hair,parent=e,sub=3)
        for q in(-1,1): ball(q*.27,.04,H-.02,.09,hair,(.6,1,1.4),parent=e,sub=3)
    else:
        for k in range(15 if hat=='curl' else 12):
            a=k*2.4; q=math.sqrt((k+.5)/12)*.95; q=min(q,1); xx=q*.27*math.cos(a); yy=.05+q*.25*math.sin(a); zz=H+.07+.24*math.sqrt(max(0,1-q*q))
            if yy<-.12 and zz<H+.17: continue
            ball(xx,yy,zz,.105,hair,parent=e,sub=3)
        if hat=='bun': 
            ball(0,.06,H+.38,.13,hair,parent=e,sub=3)
    return e
def rifle(e,at,rot):
    g=empty(*at); g.rotation_euler=rot; g.parent=e
    snake([(0,0,0),(0,0,.95)],.035,'#5c6470',.006,parent=g); box(0,.03,-.05,.09,.1,.5,'#8a5230',.035,.01,parent=g); snake([(0,.05,-.02),(0,.08,-.2),(0,.13,-.4)],.075,'#8a5230',.012,taper=[.7,1,1.3],parent=g); snake([(0,-.06,.32),(0,-.06,.6)],.035,'#2e333c',.004,parent=g)
def fire(x,y,z=0,s=1,parent=None):
    for a in(0,1.05,2.1): 
        d=V((math.cos(a),math.sin(a),0))*.26*s; snake([(x-d.x,y-d.y,z+.05),(x+d.x,y+d.y,z+.1)],.055*s,'#7a4a32',.012,parent=parent)
    for r,h,c,dy in((.17,.62,'#f2601f',0),(.115,.42,'#ffb52e',-.09),(.06,.22,'#fff0a0',-.16)):
        o=lathe(x-dy*.0+(-dy)*.7,y+dy*.7,z+.08,[(0,0),(r*s,.04*s),(r*1.05*s,.16*s),(r*.5*s,h*.65*s),(0,h*s)],c,.03,parent=parent)
        n=o.data.materials[0].node_tree.nodes['Principled BSDF']; n.inputs['Emission Color'].default_value=lin(c); n.inputs['Emission Strength'].default_value=.55
def slab(n,top,z=0,h=.62,parent=None):
    box(0,0,z-h,n,n,h-.12,'#9a5e42',.14,.09,parent=parent); box(0,0,z-.24,n+.1,n+.1,.24,top,.11,.05,parent=parent)
    for k in range(int(n*3)):
        t_=R.uniform(-n/2,n/2)*.92; q=R.choice([0,1]); r=R.uniform(.05,.12)
        p=(n/2+.01,t_) if q else (t_,-n/2-.01); ball(p[0],p[1],z-R.uniform(.34,h-.08),r,R.choice(['#b8765a','#7e4a36','#c9a184']),(.5,1,.8) if q else (1,.5,.8),parent=parent,sub=3)
def cubes(x,y,z,cs,s=.3,parent=None):
    for (dx,dy,dz),c in cs: box(x+dx,y+dy,z+dz,s,s,s,c,.05,.012,rot=R.uniform(-.2,.2),parent=parent)
IK='#26222b'
def aim(p,d):
    e=empty(*p); e.rotation_euler=V(d).to_track_quat('Z','Y').to_euler(); return e
def plug(p,d,s=1,c='#d8cdb8'):
    e=aim(p,d); e.scale=(s,)*3
    lathe(0,0,-.12,[(0,0),(.1,0),(.13,.1),(.13,.16)],IK,.004,parent=e); lathe(0,0,.02,[(0,0),(.15,.0),(.24,.1),(.25,.34),(.22,.42),(0,.43)],c,.012,parent=e)
    for q in(-1,1): box(q*.105,0,.4,.075,.13,.3,'#aab0ba',.025,.004,parent=e)
def lamp(p,d,r,c,k=3.2):
    e=aim(p,d); lathe(0,0,-.1,[(0,0),(r*1.45,0),(r*1.5,.1),(r*1.1,.17),(0,.17)],'#6a6f7a',.006,parent=e)
    m=clay(c,.3,.2,0).copy(); n=m.node_tree.nodes['Principled BSDF']; n.inputs['Emission Color'].default_value=lin(c); n.inputs['Emission Strength'].default_value=k; ball(0,0,r*.95,r,m,lump=.004,parent=e,sub=3)
def IT(cx,cy,cz,r,look=(0,0),n=78):
    rt=V((1,1,0)).normalized(); fw=V((1,-1,0)).normalized(); up=V((0,0,1)); C=V((cx,cy,cz)); m=clay(IK,.42,1,.02,k=1.3)
    ball(cx,cy,cz,r*.9,m,lump=.12)
    for k in range(n):
        ax=V((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized(); u=ax.orthogonal().normalized(); w=ax.cross(u); a0=R.uniform(0,6.28); off=R.uniform(-.45,.45)*r; span=R.uniform(2.6,5.4); pts=[]
        q=math.sqrt(max(.1,r*r*.93-off*off))
        for j in range(9):
            a=a0+span*j/8; pts.append(tuple(C+ax*(off+.16*r*math.sin(j*1.3+k))+(u*math.cos(a)+w*math.sin(a))*q*R.uniform(.97,1.05)))
        hue={5:'#c0322a',11:'#3b6fb8',17:'#e0a020',23:'#c0322a',29:'#3b6fb8',35:'#e0a020',41:'#c0322a',47:'#3b6fb8',53:'#e0a020',60:'#c0322a'}.get(k); snake([tuple(C+(V(q_)-C)*(1.045 if hue else 1)) for q_ in pts],r*(.04 if hue else R.uniform(.042,.062)),hue or m,.012 if hue else .02,taper=[1]*9)
    return C,rt,fw,up,m
def itface(C,rt,fw,up,r,lk=(0,-.35)):
    for a,b,q in((-.3,.3,.24),(.33,.36,.33)):
        d=(fw+rt*a+up*b).normalized(); p=C+d*r*.99; ball(*p,r*q,clay('#e9dfc9',.35,.4),lump=.03)
        v=(fw+rt*(lk[0]-a*.2)+up*lk[1]).normalized(); pp=p+v*r*q*.93; o=ball(*pp,r*q*.4,clay('#d2281f',.35),lump=.01); ball(*(pp+v*r*q*.3),r*q*.19,clay('#17131a',.3),lump=0)
def island(parent=None):
    slab(6.4,'#86c95c')
    # paths
    box(*P(3,3.2,-.06)[:2],-.07,.62,6.2,.11,'#e6c68e',.05,.03); box(*P(3.2,3.45,-.06)[:2],-.08,6.2,.55,.11,'#e6c68e',.05,.03)
    for k in range(12):
        for q in(0,1):
            a=.22+k*.535; x,y=(a,.12) if q else (.12,a); hh=.62+R.uniform(-.06,.1); p=P(x,y)
            lathe(p[0],p[1],-.05,[(0,0),(.17,0),(.165,hh*.6),(.13,hh),(.03,hh+.17),(0,hh+.175)],R.choice(['#a5673f','#94593a','#b2744a']),.03,rot=(R.uniform(-.05,.05),R.uniform(-.05,.05),0))
    hut(*P(1.55,1.4)[:2],1.7,1.3,.85,'#f6dfbe','#dc4a3c',rot=.04); hut(*P(4.85,1.5)[:2],1.55,1.25,.85,'#f6dfbe','#3f78cf',rot=-.05); hut(*P(1.4,4.85)[:2],1.55,1.3,.85,'#f6dfbe','#f0a52e',rot=.03)
    for x,y,h in((3.05,.62,1),(5.95,.75,1.05),(.55,2.75,.9),(6,2.65,.85),(2.62,5.95,.9),(.55,6,.85)): tree(*P(x,y)[:2],0,h)
    box(*P(4.95,5.0)[:2],-.04,2.2,2.0,.12,'#8a4f36',.05,.04)
    for k in range(4):
        y=4.35+k*.45; a=P(4.05,y); b=P(5.85,y); snake([(a[0],a[1],.09),((a[0]+b[0])/2,a[1]+.02,.11),(b[0],b[1],.09)],.09,'#9d5f42',.03)
        for j in range(5): bush(*P(4.2+j*.38,y)[:2],.14,.62,'#5fb84a')
    x,y,_=P(3.35,3.4); fire(x,y,0,1.05)
    person(*P(2.62,3.5),'#c8352e',SK[3],'cap',s=.86,rz=math.radians(62),arms=('down','up')); person(*P(3.35,2.55),'#3f78cf',SK[1],'curl',hair='#231a1c',s=.86,rz=math.radians(36))
    person(*P(4.2,3.35),'#f0a52e',SK[2],'straw',s=.86,rz=math.radians(20)); person(*P(3.5,4.35),'#8d57c4',SK[0],'bun',hair='#b5532a',s=.8,rz=math.radians(120))
# ---------- stage
def light(loc,energy,size,colr,at=(0,0,0)):
    d=bpy.data.lights.new('l','AREA'); d.energy=energy; d.size=size; d.color=colr; o=bpy.data.objects.new('l',d); col.objects.link(o); o.location=loc; o.rotation_euler=(V(at)-V(loc)).to_track_quat('-Z','Y').to_euler()
def cam(loc,at,lens,w,h,fstop=None,shift=(0,0)):
    d=bpy.data.cameras.new('c'); d.lens=lens; d.sensor_fit='HORIZONTAL'; o=bpy.data.objects.new('c',d); col.objects.link(o); o.location=loc; o.rotation_euler=(V(at)-V(loc)).to_track_quat('-Z','Y').to_euler(); sc.camera=o; d.shift_x,d.shift_y=shift
    if fstop: d.dof.use_dof=True; d.dof.focus_distance=(V(at)-V(loc)).length; d.dof.aperture_fstop=fstop
    sc.render.resolution_x=int(w*scale); sc.render.resolution_y=int(h*scale); bpy.context.view_layer.update(); return o
def world(h,s):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=lin(h); b.inputs[1].default_value=s
def sweep(h,z=-3,fwd=V((1,-1,0)).normalized(),back=9):
    rt=V((-fwd.y,fwd.x,0)); m=clay(h,.75,.5,.0,k=4); vs=[];fs=[]; prof=[]
    for k in range(24): prof.append((20-k*(20+back-4)/23,0))
    for k in range(1,17): a=k/16*math.pi/2; prof.append((-back+4-4*math.sin(a),4-4*math.cos(a)))
    for k in range(1,14): prof.append((-back,4+k*2))
    for f,h_ in prof:
        for j in range(41): p=fwd*f+rt*(j-20)*1.4; vs.append((p.x,p.y,z+h_))
    for i in range(len(prof)-1):
        for j in range(40): fs.append((i*41+j,i*41+j+1,(i+1)*41+j+1,(i+1)*41+j))
    o=mesh('sw',vs,fs); fin(o,m,0,1,.1)
def text(s,cols,camo,cx,cy,dist,size,depth=.09):
    f=bpy.data.fonts.load('/home/user/clay/gochi.ttf'); M=camo.matrix_world; xs=[];x=0; objs=[]
    for ch,cc in zip(s,cols):
        if ch==' ': x+=.24*size; continue
        t=bpy.data.curves.new('t','FONT'); t.body=ch; t.font=f; t.size=size; t.offset=-.02*size; t.extrude=.03*size; t.bevel_depth=.034*size; t.bevel_resolution=5; t.resolution_u=8
        o=bpy.data.objects.new('t',t); col.objects.link(o); dg=bpy.context.evaluated_depsgraph_get(); dg.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
        a=min(v.co.x for v in me.vertices); b=max(v.co.x for v in me.vertices); o=bpy.data.objects.new('tm',me); col.objects.link(o)
        r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=.011*size; sm=o.modifiers.new('m','SMOOTH'); sm.factor=.5; sm.iterations=2
        fin(o,cc,0,0,.006*size,tex=TS); objs.append((o,x-a)); x+=b-a+.055*size
    x-=.055*size
    for o,ox in objs:
        o.matrix_world=M@Matrix.Translation((cx-x/2+ox,cy+R.uniform(-.03,.03)*size,-dist))@Matrix.Rotation(R.uniform(-.05,.05),4,'Z')
FW=V((1,-1,0)).normalized(); RT=V((1,1,0)).normalized()
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def flat(pts,z,h,mat,lump=.015,vx=.03,par=None):
    n=len(pts); a=sum(pts[k][0]*pts[(k+1)%n][1]-pts[(k+1)%n][0]*pts[k][1] for k in range(n)); pts=pts if a>0 else pts[::-1]
    o=mesh('f',[(x,y,z) for x,y in pts]+[(x,y,z+h) for x,y in pts],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)])
    r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=vx; q=o.modifiers.new('m','SMOOTH'); q.factor=.5; q.iterations=5
    return fin(o,mat,0,0,lump,parent=par)
def badge(x,y,z,n,par=None,r_=.55):
    lathe(x,y,z,[(0,0),(r_,0),(r_*1.06,.07),(r_*.98,.17),(0,.19)],'#d0261f',.008,parent=par); ring_=snake([(x+r_*.99*math.cos(k*math.pi/4),y+r_*.99*math.sin(k*math.pi/4),z+.15) for k in range(8)],.06,'#fff4e0',.003,cyc=True,parent=par)
    num(x,y,z+.2,n,r_*1.62,'#fffaf0',par)
def num(x,y,z,n,size,colr,par=None):
    t=bpy.data.curves.new('t','FONT'); t.body=str(n); t.font=bpy.data.fonts.load(BOLD); t.size=size; t.extrude=.05; t.bevel_depth=.012; t.bevel_resolution=4; t.resolution_u=8
    o=bpy.data.objects.new('t',t); col.objects.link(o); dg=bpy.context.evaluated_depsgraph_get(); dg.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    vx_=[v.co.x for v in me.vertices]; vy_=[v.co.y for v in me.vertices]; cx_,cy_=(min(vx_)+max(vx_))/2,(min(vy_)+max(vy_))/2
    for v in me.vertices: v.co=V((v.co.x-cx_,v.co.y-cy_,v.co.z))
    o=bpy.data.objects.new('tm',me); col.objects.link(o); q=o.modifiers.new('r','REMESH'); q.mode='VOXEL'; q.voxel_size=.012; fin(o,colr,0,0,.001,tex=TS,parent=par); o.location=(x,y,z)
def weapon(k,x,y,z,sc_=1):
    E_=empty(x,y,z,0,sc_); lg=k in('sniper','m15','shotgun'); e=empty(-.46 if lg else -.2,.06 if lg else 0,0,0,.8 if lg else 1); e.parent=E_; DK='#39404c'; BL='#262b35'; WD='#8a5434'
    sq=lambda a,b,c_,d_:[(a,b),(c_,b),(c_,d_),(a,d_)]
    if k=='sniper':
        flat([(-2.1,-.42),(-1.72,-.46),(-1.3,-.12),(-.95,-.1),(-.85,-.42),(-.62,-.4),(-.6,-.08),(.75,-.04),(.8,.02),(2.05,.04),(2.05,.17),(.8,.2),(-.9,.22),(-1.35,.12),(-2.1,.05)],0,.22,WD,.012,par=e)
        snake([(-.55,.2,.26),(.7,.2,.24),(2.12,.12,.2)],.09,DK,.006,parent=e); snake([(-.75,.42,.32),(.25,.42,.32)],.1,BL,.006,parent=e)
        for a in(-.55,.05): snake([(a,.22,.26),(a,.42,.3)],.045,BL,0,parent=e)
        for a in(-.82,.32): ball(a,.42,.32,.13,BL,(.5,1,1),.004,parent=e,sub=3)
        snake([(-.72,-.05,.2),(-.55,-.24,.2),(-.3,-.05,.2)],.035,DK,0,parent=e); badge(1.72,0,.02,5,E_)
    if k=='m15':
        flat([(-2.1,-.4),(-1.95,-.42),(-1.3,-.12),(-1.1,-.08),(-1.1,.18),(-2.1,.22)],0,.2,DK,.01,par=e); flat(sq(-1.15,-.12,.2,.24),0,.26,DK,.01,par=e); flat(sq(.15,-.08,1.15,.2),0,.28,'#4c5563',.012,par=e)
        for a in(.35,.55,.75,.95): box(a,.06,.26,.06,.2,.05,BL,.015,0,parent=e)
        flat([(-.95,-.1),(-.72,-.1),(-.82,-.58),(-1.08,-.54)],0,.2,BL,.008,par=e); flat([(-.3,-.1),(.02,-.1),(.12,-.62),(-.18,-.68)],0,.2,BL,.008,par=e)
        snake([(1.1,.08,.16),(2.1,.08,.16)],.065,BL,.004,parent=e); snake([(1.95,.08,.16),(2.12,.08,.16)],.095,BL,.004,parent=e); snake([(1.1,.1,.2),(1.12,.42,.2)],.05,BL,0,parent=e)
        snake([(-.85,.22,.2),(-.75,.44,.2),(-.2,.44,.2),(-.1,.22,.2)],.05,BL,.003,parent=e); snake([(-.7,-.1,.18),(-.52,-.28,.18),(-.32,-.1,.18)],.03,BL,0,parent=e); badge(1.72,0,.02,3,E_)
    if k=='shotgun':
        flat([(-2.1,-.46),(-1.75,-.48),(-1.2,-.12),(-.9,-.1),(-.9,.2),(-1.25,.18),(-2.1,.04)],0,.22,'#a5602f',.014,par=e); flat(sq(-.95,-.14,-.1,.24),0,.26,DK,.01,par=e)
        snake([(-.15,.16,.18),(2.1,.16,.18)],.1,DK,.006,parent=e); snake([(-.15,-.04,.14),(1.75,-.04,.14)],.075,BL,.005,parent=e); flat(sq(.3,-.17,1.05,.09),.02,.3,'#a5602f',.012,par=e)
        for a in(.45,.6,.75,.9): box(a,-.04,.3,.05,.24,.05,'#7a4320',.012,0,parent=e)
        snake([(-.8,-.1,.18),(-.6,-.3,.18),(-.38,-.12,.18)],.035,BL,0,parent=e); ball(2.0,.29,.2,.05,'#e0a020',lump=0,parent=e,sub=3); badge(1.72,0,.02,4,E_)
    if k=='handgun':
        flat([(-1.0,-.02),(.95,-.02),(.95,.42),(-.9,.45),(-1.05,.3)],0,.26,DK,.01,par=e); flat([(-.95,.04),(-.45,.04),(-.62,-.62),(-1.12,-.58)],0,.24,'#6b4028',.014,par=e); snake([(-.42,.0,.16),(-.25,-.28,.16),(.05,-.02,.16)],.04,BL,0,parent=e)
        for a in(-.82,-.72,-.62): box(a,.3,.25,.04,.2,.05,BL,.01,0,parent=e)
        box(.86,.45,.1,.08,.09,.12,BL,.02,0,parent=e); box(.0,.2,.25,.5,.1,.04,'#525c6c',.02,0,parent=e); badge(1.72,0,.02,2,E_)
    if k=='grenade':
        ball(-.3,-.1,.2,.5,'#5f8a35',(1,1.12,.62),.012,parent=e)
        for q in(-.3,0,.3): snake([(-.3+q-.0,-.1-.45*math.sqrt(max(0,1-(q/.5)**2)),.42-abs(q)*.3),(-.3+q*1.1,-.1,.52-abs(q)*.35),(-.3+q,-.1+.45*math.sqrt(max(0,1-(q/.5)**2)),.42-abs(q)*.3)],.028,'#3f6122',0,parent=e)
        for q in(-.25,.08): snake([(-.72,-.1+q,.32),(-.3,-.1+q,.53),(.12,-.1+q,.32)],.028,'#3f6122',0,parent=e)
        box(-.3,.5,.1,.34,.24,.24,'#8d95a3',.04,.005,parent=e); snake([(-.3,.62,.32),(.12,.56,.32),(.3,.2,.3),(.32,-.12,.26)],.05,'#8d95a3',.003,parent=e); snake([(-.62+.17*math.cos(k*math.pi/3),.52+.17*math.sin(k*math.pi/3),.28) for k in range(6)],.032,'#e0a020',0,cyc=True,parent=e); badge(1.72,0,.02,6,E_)
    if k=='knife':
        f=empty(-.4,-.05,0,.2,1.25); f.parent=e
        flat([(-.1,-.17),(.9,-.17),(1.12,-.02),(1.2,.17),(-.1,.17)],.0,.12,'#c3c9d1',.008,par=f); flat([(-.95,-.15),(-.2,-.14),(-.2,.14),(-.95,.17),(-1.02,0)],0,.2,'#7a4a32',.012,par=f); flat([(-.24,-.27),(-.08,-.27),(-.08,.27),(-.24,.27)],0,.24,'#e0a020',.008,par=f)
        for a in(-.75,-.45): ball(a,0,.2,.045,'#e0c080',(1,1,.5),0,parent=f,sub=3)
        badge(1.72,0,.02,1,E_)
    if k in('sniper','grenade'):
        h=empty(-2.02,.52,.06,.25,.62); h.parent=E_; ball(0,0,.05,.3,'#c8352e',(1,.85,.35),.004,parent=h,sub=3); ball(.27,-.05,.04,.18,'#a32822',(1.1,.75,.25),.003,parent=h,sub=3); ball(0,.02,.17,.05,'#a32822',lump=0,parent=h,sub=3)
TR_=[]
def isocam(dist,el,at,lens,w,h,f=None):
    e=math.radians(el); return cam(V(at)+FW*dist*math.cos(e)+V((0,0,dist*math.sin(e))),at,lens,w,h,f)
if which=='cover':
    c=isocam(34,27,(0,0,1.95),97,1120,1400,1.6)
    world('#bfe0ea',.55); light((9,-3,13),3000,5,(1,.93,.82)); light((-6,-12,6),700,8,(.75,.86,1)); light((-3,14,10),1100,5,(1,.8,.62))
    sweep('#6fb7c4',z=-3.2,back=11)
    island()
    r=3.35; cc=V((0,0,0))-FW*5.2; C,rt,fw,up,m=IT(cc.x,cc.y,1.9,r); itface(C,rt,fw,up,r)
    for s in(-1,1):
        rr=rt*s; sh=C+rr*r*.9+up*(-.3)
        hand=V((0,0,0))+rr*3.75+fw*1.15+up*(-.1)
        snake([tuple(sh),tuple(sh+rr*1.35+fw*.9+up*.9),tuple(C+rr*5.15+fw*3.6+up*(-1.0)),tuple(hand+rr*.55+up*-.1)],.3,m,.05,taper=[1.1,1,.95,1.15])
        for k in range(4):
            b=hand+rr*(.5-.12*k)+fw*(-.65+.42*k)+up*(-.12); ed=b-rr*(.75)+up*.42; snake([tuple(b),tuple(b-rr*.25+up*.42),tuple(ed),tuple(ed-rr*.42-up*.16)],.145,m,.025,taper=[1.2,1.1,1,.8])
        ball(*(hand+rr*.55+fw*.0),.5,m,(.8,1.3,.7),rot=(0,0,math.radians(45)))
    for a,b,q in((-.55,.95,.6),(-.06,1.1,.02),(.55,.95,.6)):
        d=(up*b+rt*a+fw*.12).normalized(); p=C+d*r*.95; t1=p+d*(.55*q+.2)+rt*a*.7; snake([tuple(p),tuple(p+d*.35+rt*.1),tuple(t1)],.11,m,.012); plug(t1,(t1-p-d*.2),1.45)
    for s_,ln_,c_ in((-1,.75,'#d0342a'),(1,1.05,'#eda81c')):
        p=C+rt*s_*r*.86+up*(-.62)+fw*1.0; q=p+rt*s_*.62+up*(-.35); e_=q+up*(-ln_*.55)+rt*s_*.05; snake([tuple(p),tuple(p+rt*s_*.4+up*.02),tuple(q),tuple(e_)],.1,m,.012); plug(e_,(rt*s_*.12-up),1.35,c_)
    LP=[]
    for a,b,rr_,cc_ in((-.62,.42,.1,'#4dff6e'),(-.36,.78,.085,'#ff4a3a'),(.02,.62,.075,'#ffc13a'),(.78,.2,.1,'#ff4a3a'),(.5,.86,.085,'#4dff6e'),(-.74,-.06,.08,'#ffc13a'),(.84,-.18,.08,'#4dff6e'),(.03,.98,.07,'#4dff6e')):
        d=(fw*math.sqrt(max(.05,1-min(.95,a*a+b*b)))+rt*a+up*b).normalized(); lamp(C+d*r*1.07,d,rr_*1.95,cc_,2.2); LP.append((C+d*(r*1.07+rr_*1.9),cc_))
    text("It’s coming",['#d0342a','#eda81c','#e6dcc8','#e6dcc8','#fff','#eda81c','#d0342a','#e6dcc8','#e0608f','#e8761a','#eda81c'],c,0,4.92,29,2.02)
elif which=='hunter':
    c=cam((0,-11,2.1),(0,0,.95),104,600,540,1.6); world('#ffe6b0',.6); light((4,-6,7),520,3,(1,.93,.82),(0,0,.8)); light((-5,-4,3),150,4,(.8,.88,1),(0,0,.8)); light((-2,5,5),420,2,(1,.8,.6),(0,0,1))
    sweep('#f5b83d',z=-.0,fwd=V((0,-1,0)),back=5.5)
    ball(0,0,.04,2.0,'#7fc455',(1,.95,.1),.03)
    e=person(0,0,.16,'#c8352e',SK[3],'cap',s=1.15,rz=0,arms=('down','hold')); rifle(e,(.36,-.3,.5),(-.08,.16,0))
    tree(-1.2,.8,.12,1.05); tree(1.22,.95,.12,.95); tree(-.95,1.3,.12,.8)
    bush(-.95,-.75,.16,1.1,'#5fb84a'); bush(1.1,-.6,.16,.9,'#5fb84a')
elif which in('teacher','joker','healer','farmer','builder'):
    bg={'teacher':'#3f78c4','joker':'#e8699c','healer':'#8fd0b8','farmer':'#7cc4e8','builder':'#e8805a'}[which]; gr={'teacher':'#d9a566','joker':'#7a4fb0','healer':'#e6d3b0','farmer':'#7fc455','builder':'#c9a477'}[which]
    c=cam((0,-11,2.1),(0,0,.95),104,600,540,1.6); world('#f2ece4',.6); light((4,-6,7),500,3,(1,.94,.85),(0,0,.8)); light((-5,-4,3),150,4,(.8,.88,1),(0,0,.8)); light((-2,5,5),330,2,(1,.85,.7),(0,0,1))
    sweep(bg,z=0,fwd=V((0,-1,0)),back=5.5); ball(0,0,.04,2.0,gr,(1,.95,.1),.03)
    Hh=1.03; WH='#f4efe4'
    def bib(e,cc):
        lathe(0,0,.2,[(0,-.01),(.285,.01),(.305,.14),(.275,.27),(.27,.3),(0,.3)],cc,.012,parent=e); box(0,-.235,.42,.26,.07,.24,cc,.03,.01,parent=e,tilt=(-.22,0))
        for q in(-1,1): snake([(q*.1,-.24,.64),(q*.14,-.17,.76),(q*.15,-.02,.82),(q*.12,.15,.7)],.03,cc,.004,parent=e); ball(q*.1,-.275,.62,.026,'#ffd84a',parent=e,sub=3)
    def heart(at,s_,cc,par):
        h=empty(*at); h.parent=par
        for q in(-1,1): ball(q*.055*s_,0,.03*s_,.075*s_,cc,(1,.55,1),0,parent=h,sub=3)
        o=mesh('hh',[(-.12*s_,-.03*s_,.02*s_),(.12*s_,-.03*s_,.02*s_),(0,-.03*s_,-.14*s_),(-.12*s_,.03*s_,.02*s_),(.12*s_,.03*s_,.02*s_),(0,.03*s_,-.14*s_)],[(0,1,2)[::-1],(3,4,5),(0,3,4,1),(1,4,5,2),(2,5,3,0)]); fin(o,cc,.02*s_,1,0,parent=h)
    if which=='teacher':
        box(-.0,1.0,.5,2.9,.12,1.35,'#8a5230',.05,.03); box(0,.93,.6,2.65,.08,1.15,'#2f5d4a',.03,.02)
        for xx in(-1.2,1.2): box(xx,1.02,0,.14,.14,.6,'#8a5230',.04,.02)
        y=.87
        snake([(-1.1,y,1.2),(-1.0,y,1.52),(-.88,y,1.2)],.026,WH,.004); snake([(-1.05,y,1.32),(-.92,y,1.32)],.026,WH,.004)
        snake([(-1.05,y,.95),(-.7,y,.95)],.024,WH,.004); snake([(-1.05,y,.82),(-.8,y,.82)],.024,WH,.004)
        snake([(.72,y,1.2),(.9,y,1.5),(1.08,y,1.2),(.72,y,1.2)],.024,'#ffd84a',.004); snake([(.76,y,1.18),(.76,y,.9),(1.04,y,.9),(1.04,y,1.18)],.024,'#ffd84a',.004)
        e=person(0,0,.16,'#2f8f7a',SK[1],'bun',hair='#cfc9c4',s=1.15,rz=0,arms=('up','carry'))
        for q in(-1,1): snake([(q*.1+.082*math.cos(a),-.3,Hh+.04+.078*math.sin(a)) for a in[k*math.pi/4 for k in range(8)]],.014,'#d2281f',0,parent=e,cyc=True)
        snake([(-.025,-.31,Hh+.045),(.025,-.31,Hh+.045)],.012,'#d2281f',0,parent=e)
        snake([(-.46,-.06,1.0),(-.44,-.09,1.22)],.03,WH,.003,parent=e)
        box(.13,-.36,.42,.3,.09,.36,'#d0342a',.03,.008,parent=e,tilt=(-.15,0)); box(.145,-.36,.44,.29,.06,.32,WH,.015,.003,parent=e,tilt=(-.15,0))
        for k,(cc,w) in enumerate((('#e0a020',.62),('#3b6fb8',.55),('#c0322a',.5))): box(1.15+.03*k,-.35,.17+k*.15,w,.42,.14,cc,.03,.01,rot=(-.15,.2,-.05)[k])
        ball(1.2,-.35,.71,.11,'#c8352e'); snake([(1.2,-.35,.8),(1.23,-.35,.88)],.018,'#6b3a2c',0)
        box(-1.15,-.4,.16,.36,.36,.34,'#f0b02e',.05,.015,rot=.25)
    if which=='joker':
        e=person(0,0,.16,'#f0b02e',SK[0],'jester',s=1.13,rz=0,arms='up')
        ball(0,-.31,Hh-.02,.075,'#d2281f',parent=e,sub=3)
        for zz in(.34,.5,.66): ball(0,-.285+.05*(zz-.34)*2,zz,.05,'#3f9d8a',parent=e,sub=3)
        cs_=['#d2281f','#3b6fb8','#ffd84a','#4fb84f','#ffffff']
        for k in range(5):
            a=math.pi*(.03+k*.235); ball(1.02*math.cos(a),-.15,1.36+.62*math.sin(a),.125,cs_[k])
        for k in range(9):
            x=-1.9+k*.475; z=1.98-.22*math.sin(math.pi*k/8)
            o=mesh('fl',[(x-.16,1.6,z+.1),(x+.16,1.6,z+.1),(x,1.6,z-.24),(x-.16,1.66,z+.1),(x+.16,1.66,z+.1),(x,1.66,z-.24)],[(2,1,0),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)]); fin(o,cs_[k%4],.02,1,.006)
        snake([(-2.2,1.62,2.12),(-1.1,1.62,1.95),(0,1.62,1.87),(1.1,1.62,1.95),(2.2,1.62,2.12)],.025,WH,.004)
        ball(-1.2,-.2,.42,.32,'#3f9d8a'); ball(-1.2,-.2,.42,.327,'#ffd84a',(1.0,1,.16),.0)
        lathe(1.2,-.25,.16,[(0,0),(.3,0),(.32,.1),(.3,.3),(.32,.4),(.28,.42),(0,.42)],'#c23a8c',.02)
    if which=='healer':
        e=person(0,0,.16,WH,'#8a5638','scarf',hair='#1f1719',s=1.15,rz=0,arms=('down','carry'))
        heart((-.0,-.31,.62),.75,'#d2281f',e)
        snake([(-.16,-.12,.8),(.05,-.24,.66),(.22,-.2,.45),(.3,-.08,.38)],.028,'#8a5230',.003,parent=e)
        box(.34,-.02,.2,.16,.34,.28,'#a5673f',.05,.01,parent=e)
        cubes(.19,-.45,.44,[((0,0,0),'#d2281f')],.2,parent=e)
        box(1.15,.35,.16,.95,.55,.5,'#a5673f',.07,.03); box(1.15,.05,.3,.3,.06,.26,WH,.03,.008); q_=empty(1.15,0,.44); heart((0,0,.0),.9,'#d2281f',q_); snake([(.9,.35,.66),(.95,.35,.86),(1.35,.35,.86),(1.4,.35,.66)],.045,'#7a4a32',.008)
        cubes(-1.15,-.3,.15,[((-.2,0,0),'#d2281f'),((.18,.04,0),'#d2281f'),((0,0,.31),'#d2281f')],.32)
        for x,cc,h in((-1.45,'#3b6fb8',.5),(-1.12,'#4fb84f',.38),(-.8,'#e0a020',.55)):
            lathe(x,.75,.16,[(0,0),(.13,0),(.14,.05),(.14,h*.65),(.06,h*.85),(.06,h),(0,h)],cc,.01); lathe(x,.75,.14+h,[(0,0),(.075,0),(.075,.09),(0,.1)],'#8a5230',.005)
        lathe(.95,-.62,.3,[(0,-.13),(.14,-.13),(.15,0),(.14,.13),(0,.13)],WH,.008,rot=(0,1.57,.5)); snake([(1.0,-.76,.2),(.8,-.85,.19),(.6,-.8,.2)],.05,WH,.006)
    if which=='farmer':
        e=person(0,0,.16,'#f0a52e',SK[2],'straw',hair='#8a4a24',s=1.15,rz=0,arms=('hold','carry')); bib(e,'#3f66a8')
        for q in(-1,1): ball(q*.27,.06,Hh-.02,.1,'#8a4a24',(.6,1,1.4),parent=e,sub=3)
        snake([(-.36,-.29,.0),(-.36,-.29,1.2)],.03,'#8a5230',.005,parent=e); snake([(-.5,-.29,1.48),(-.5,-.29,1.26),(-.36,-.29,1.2),(-.22,-.29,1.26),(-.22,-.29,1.48)],.022,'#7d858f',.002,parent=e); snake([(-.36,-.29,1.2),(-.36,-.29,1.5)],.022,'#7d858f',.002,parent=e)
        cubes(.17,-.46,.43,[((0,0,0),'#4fae3f')],.22,parent=e)
        for k in range(3):
            y=.95-k*.42; snake([(.62,y,.16),(1.2,y+.02,.18),(1.8,y,.14)],.13,'#8a4f36',.03)
            for j in range(3):
                x=.78+j*.42; bush(x,y,.26,.95,'#5fb84a')
                if (j+k)%2==0: ball(x+.02,y-.14,.33,.07,'#e8622a',(1,1,1.2),parent=None,sub=3)
        cubes(-1.2,-.25,.15,[((-.2,0,0),'#4fae3f'),((.18,.04,0),'#4fae3f'),((-.02,0,.31),'#4fae3f')],.32)
        ball(-1.15,.85,.36,.34,'#ee7a22',(1.15,1.15,.82)); 
        for k in range(5): a=k*1.2566; snake([(-1.15+.36*math.cos(a)*.3,.85+.36*math.sin(a)*.3,.64),(-1.15+.4*math.cos(a),.85+.4*math.sin(a),.38),(-1.15+.2*math.cos(a),.85+.2*math.sin(a),.14)],.03,'#d4621a',.0)
        snake([(-1.15,.85,.6),(-1.12,.85,.8)],.05,'#4a7a34',.006)
    if which=='builder':
        e=person(0,0,.16,'#f4c542',SK[3],'hard',s=1.17,rz=0,arms=('hold','down')); e.scale=(1.27,1.2,1.17); bib(e,'#5c6b4a')
        ball(0,-.245,Hh-.15,.13,'#8a4a24',(1.25,.55,.8),parent=e,sub=3); snake([(-.13,-.29,Hh-.07),(0,-.315,Hh-.055),(.13,-.29,Hh-.07)],.036,'#8a4a24',.004,parent=e)
        g=empty(-.34,-.27,.72); g.parent=e; g.rotation_euler=(0,-.3,0); snake([(0,0,-.2),(0,0,.42)],.032,'#c98a4e',.004,parent=g); box(-.02,0,.4,.36,.13,.14,'#6b7380',.04,.006,parent=g)
        for row in range(5):
            for j in range(4):
                if row>=3 and j<row-1: continue
                x=.72+j*.36+(.18 if row%2 else 0)
                if x<1.95: box(x,.55,.14+row*.235,.34,.3,.22,R.choice(['#8a5230','#94593a','#7d4828']),.04,.015,rot=R.uniform(-.05,.05))
        cubes(-1.2,-.2,.15,[((-.2,0,0),'#8a5230'),((.18,.04,0),'#8a5230'),((-.02,0,.31),'#8a5230')],.32)
        for q in(-1,1): snake([(-1.15+q*.16,1.0,.12),(-1.15+q*.13,1.15,1.6)],.045,'#d9a566',.01)
        for k in range(5): snake([(-1.32+.01*k,1.0+.03*k,.35+k*.27),(-.98-.01*k,1.0+.03*k,.35+k*.27)],.036,'#d9a566',.006)
elif which in('pb0','pb1','pb2','weap'):
    st={'pb0':None,'weap':None,'pb1':dict(h=3,m=0,w='sniper',a=1,k=0,c='#d0342a'),'pb2':dict(h=2,m=1,w=None,a=0,k=1,c='#e8701a')}[which]
    c=cam((0,0,30),(0,0,0),50,1360,860); c.data.type='ORTHO'; c.data.ortho_scale=13.6; c.rotation_euler=(0,0,0); world('#f3e9dc',.55)
    light((-9,8,9),1500,3,(1,.93,.82),(0,0,0)); light((9,-6,10),420,7,(.78,.86,1),(0,0,0))
    X=lambda p:(p-680)/100; Y=lambda p:(430-p)/100
    def panel(x0,y0,x1,y1,floor,rim):
        w,h=(x1-x0)/100,(y1-y0)/100; cx,cy=X((x0+x1)/2),Y((y0+y1)/2)
        box(cx,cy,.3,w,h,.06,floor,.025,.02)
        q=.18; a,b=w/2,h/2; pts=[(cx-a+q,cy-b),(cx,cy-b),(cx+a-q,cy-b),(cx+a,cy-b+q),(cx+a,cy),(cx+a,cy+b-q),(cx+a-q,cy+b),(cx,cy+b),(cx-a+q,cy+b),(cx-a,cy+b-q),(cx-a,cy),(cx-a,cy-b+q)]
        snake([(p,r_,.36) for p,r_ in pts],.085,rim,.012,cyc=True)
    g=mesh('gr',[(x*.5-9,y*.5-7,-.35) for y in range(29) for x in range(37)],[(y*37+x,y*37+x+1,(y+1)*37+x+1,(y+1)*37+x) for y in range(28) for x in range(36)]); fin(g,'#3f8f97',0,1,.07)
    if which=='weap':
        for n,k in enumerate(('knife','handgun','m15','shotgun','sniper','grenade')):
            px,py=(360,1000)[n%2],(165,430,695)[n//2]; x,y=X(px),Y(py); box(x,y,-.3,6.0,2.1,.6,'#eec78d',.12,.03); panel(px-285,py-90,px+285,py+90,'#b9cfe0',('#4a78a8','#c0453a')[n>3])
            weapon(k,x,y,.38,1.16)
    else: box(0,0,-.3,12.75,7.95,.6,'#eec78d',.22,.05)
    if which!='weap':
        panel(70,130,474,728,'#b98a5c','#8a5a38')
        panel(508,85,884,300,'#f3b3a6','#c0453a'); panel(918,85,1290,300,'#ffe3a0','#dd9a26')
        panel(508,335,1290,560,'#b9cfe0','#4a78a8'); panel(508,595,1290,790,'#c6e0ae','#5b9a48')
        def hrt(px,py,s_,z,h,mat):
            pts=[]
            for k in [k for k in range(48) if k not in(23,24,25)]:
                t=k*2*math.pi/48; pts.append((X(px)+s_*math.sin(t)**3,Y(py)+s_*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/16+s_*.12))
            return flat(pts,z,h,mat)
        for k in range(3):
            px=580+116*k; hrt(px,200,.5,.33,.06,'#c9796c')
            if st and k<st['h']: hrt(px,200,.44,.4,.24,'#d2281f')
        def face(px,py,r,cc,sad):
            x,y=X(px),Y(py); lathe(x,y,.33,[(0,0),(r,0),(r*1.04,.1),(r*.97,.2),(r*.7,.25),(0,.27)],cc,.015)
            for q in(-1,1): ball(x+q*r*.36,y+r*.18,.6,r*.13,'#2a2226',(1,1.25,.5),0,sub=3)
            z=.61; a=-1 if sad else 1
            snake([(x-r*.45,y-r*(.42 if sad else .2),z-.03),(x-r*.25,y-r*(.25 if sad else .4),z),(x,y-r*(.18 if sad else .48),z),(x+r*.25,y-r*(.25 if sad else .4),z),(x+r*.45,y-r*(.42 if sad else .2),z-.03)],r*.065,'#2a2226',.002)
            if sad:
                for q in(-1,1): snake([(x+q*r*.2,y+r*.5,z),(x+q*r*.55,y+r*.38,z-.02)],r*.05,'#2a2226',0)
            else:
                for q in(-1,1): ball(x+q*r*.62,y-r*.08,.57,r*.15,'#f08a6a',(1,.75,.3),0,sub=3)
        def ring(px,py,r,cc):
            x,y=X(px),Y(py); snake([(x+r*math.cos(k*math.pi/4),y+r*math.sin(k*math.pi/4),.5) for k in range(8)],.095,cc,.014,cyc=True)
        face(1012,200,.56,'#ffcb3a',0); face(1196,200,.56,'#6f9fd6',1)
        badge(X(752),Y(492),.35,1,None,.42)
        # weapons: knife is part of the board, the other space is for one found weapon
        kx,ky=X(640),Y(440); e=empty(kx,ky,0,.32,1)
        flat([(-.1,-.17),(.9,-.17),(1.12,-.02),(1.2,.17),(-.1,.17)],.36,.12,'#c3c9d1',.008,par=e); flat([(-.95,-.15),(-.2,-.14),(-.2,.14),(-.95,.17),(-1.02,0)],.36,.2,'#7a4a32',.012,par=e); flat([(-.24,-.27),(-.08,-.27),(-.08,.27),(-.24,.27)],.36,.24,'#e0a020',.008,par=e)
        for a in(-.75,-.45): ball(a,0,.56,.045,'#e0c080',(1,1,.5),0,parent=e,sub=3)
        RF=[(-2.1,-.42),(-1.72,-.46),(-1.3,-.12),(-.95,-.1),(-.85,-.42),(-.62,-.4),(-.6,-.08),(.75,-.04),(.8,.02),(2.05,.04),(2.05,.17),(.8,.2),(-.9,.22),(-1.35,.12),(-2.1,.05)]
        HG=[(-.75,-.6),(-.35,-.62),(-.22,-.1),(.05,-.1),(.95,.0),(.95,.38),(-.82,.4),(-.85,.12)]
        ox,oy=X(1032),Y(438)
        q=[(-2.25,-.72),(2.25,-.72),(2.25,.68),(-2.25,.68)]; flat([(ox+a,oy+b) for a,b in q],.33,.05,'#8fb0c9',.01,.05)
        if st and st['w']: weapon(st['w'],ox,oy,.4,.95)
        # what you do this turn
        ys=678
        def spot(px): lathe(X(px),Y(ys),.345,[(0,0),(.62,0),(.63,.03),(0,.05)],'#a3c98a',.008)
        for px in(605,795,985,1190): spot(px)
        x,y=X(605),Y(ys); box(x,y,.36,.62,.86,.1,'#8a5a38',.05,.008); box(x,y+.02,.42,.52,.76,.1,'#fff6e6',.05,.008); box(x,y-.14,.46,.58,.5,.12,'#3f78cf',.05,.012); box(x,y+.25,.5,.38,.18,.08,'#ffffff',.04,.006)
        x,y=X(795),Y(ys); flat([(x-.36,y-.42),(x+.36,y-.42),(x+.39,y+.1),(x+.25,y+.4),(x-.25,y+.4),(x-.39,y+.1)],.36,.22,'#dc7a2c'); flat([(x-.24,y-.35),(x+.24,y-.35),(x+.24,y-.03),(x-.24,y-.03)],.56,.1,'#b85c1c',.008); box(x,y+.12,.56,.62,.1,.07,'#8a4316',.025,.004); snake([(x-.14,y+.38,.46),(x,y+.54,.46),(x+.14,y+.38,.46)],.04,'#8a4316',.003); box(x,y+.12,.62,.12,.14,.05,'#ffd45e',.02,0)
        x,y=X(985),Y(ys); e=empty(x,y,0,-.7,1); snake([(0,-.52,.46),(0,.22,.46)],.075,'#b07a4a',.008,parent=e); box(0,.28,.36,.68,.27,.24,'#6f7a88',.06,.01,parent=e)
        x,y=X(1190),Y(ys); flat([(x+(.5 if k%2==0 else .24)*math.sin(k*math.pi/5),y+(.5 if k%2==0 else .24)*math.cos(k*math.pi/5)) for k in range(10)],.36,.2,'#ffc928',.012)
        snake([(X(1088),Y(622),.35),(X(1088),Y(ys),.35),(X(1088),Y(762),.35)],.045,'#5b9a48',.01)
        if st:
            ring((1012,1196)[st['m']],200,.72,st['c']); ring((605,795,985)[st['a']],ys,.68,st['c'])
            if st['k']: ring(1190,ys,.68,st['c'])
elif which in('base0','base1'):
    full=which=='base1'
    c=cam((0,-17.9,23.2),(0,1.15,.35),48,2040,1320,None,(0,-.12255)); world('#efe6da',.62)
    light((-9,-7,13),2300,4,(1,.9,.76),(0,0,0)); light((9,-4,9),520,7,(.74,.84,1),(0,0,0)); light((2,10,9),500,4,(1,.8,.62),(0,0,0))
    g=grid=mesh('gr',[(x*.5-14,y*.5-12,0) for y in range(57) for x in range(57)],[(y*57+x,y*57+x+1,(y+1)*57+x+1,(y+1)*57+x) for y in range(56) for x in range(56)]); fin(g,'#4f8f4a',0,1,.09)
    ball(0,0,-.02,1,'#86bf55',(6.35,5.25,.1),.05); ball(0,0,.06,1,'#d9b27a',(2.55,2.2,.06),.03)
    for a,L_ in((-math.pi/2,6.6),):
        for k in range(8): y=-1.9-.52*k; ball(.12*math.sin(k*1.3),y,.05,.52,'#d9b27a',(1,.8,.09),.02)
    WX,WY=8.7,(4.55,2.95,1.35,-.25,-1.85)
    DK_=[(WX,y,3.4,1.35) for y in WY]+[(sx*x,-7.1,1.95,2.9) for sx in(-1,1) for x in(5.65,7.82)]+[(-8.75,1.6,2.6,3.8)]+[(x,6.5,5.0,1.2) for x in(-7.8,-2.6,2.6,7.8)]+[(-8.3,-3.1,2.3,1.5)]
    def bed(x,y,w,d,floor,rim,r_=.1):
        box(x,y,-.02,w,d,.12,floor,.04,.02); q=.16; a,b=w/2,d/2
        snake([(x-a+q,y-b,.13),(x,y-b,.13),(x+a-q,y-b,.13),(x+a,y-b+q,.13),(x+a,y,.13),(x+a,y+b-q,.13),(x+a-q,y+b,.13),(x,y+b,.13),(x-a+q,y+b,.13),(x-a,y+b-q,.13),(x-a,y,.13),(x-a,y-b+q,.13)],r_,rim,.014,cyc=True)
    def pile(x,y,w,d,h,back,n=5):
        for k in range(n): box(x+R.uniform(-.03,.03),y+R.uniform(-.03,.03),.1+k*h/n,w,d,h/n*1.02,'#fff4e0',.025,.006,rot=R.uniform(-.025,.025))
        box(x,y,.1+h,w-.22,d-.22,.035,back,.015,.006); return .1+h+.03
    def used(x,y,w,d,n):
        for k in range(n): box(x+R.uniform(-.07,.07),y+R.uniform(-.07,.07),.1+k*.045,w,d,.05,'#fff4e0',.02,.004,rot=R.uniform(-.13,.13))
    O0=set(bpy.data.objects)
    for sx,rim,back in((-1,'#6b46a0','#7a52b5'),(1,'#c46a1e','#e8862c')):
        a,b=(5.65,7.82) if sx>0 else (-7.82,-5.65)
        bed(a,-8.2,1.95,2.9,'#b98a5c',rim); bed(b,-8.2,1.95,2.9,'#b98a5c',rim); z=pile(a,-8.2,1.5,2.4,.5,back); used(b,-8.2,1.5,2.4,5 if full else 0)
        if sx<0: flat([(a-.17,-7.5),(a+.17,-7.5),(a+.1,-8.4),(a-.1,-8.4)],z,.12,'#ffd45e',.004,.02); ball(a,-8.75,z+.05,.16,'#ffd45e',(1,1,.6),.004,sub=3)
        else:
            y=-8.2; flat([(a-.36,y-.5),(a+.36,y-.5),(a+.39,y+.12),(a+.25,y+.45),(a-.25,y+.45),(a-.39,y+.12)],z,.16,'#fff0d2',.006,.02); flat([(a-.24,y-.4),(a+.24,y-.4),(a+.24,y-.06),(a-.24,y-.06)],z+.14,.08,'#f0c98f',.004,.02); box(a,y+.1,z+.14,.64,.1,.07,'#8a4316',.02,.003); snake([(a-.14,y+.42,z+.1),(a,y+.62,z+.1),(a+.14,y+.42,z+.1)],.045,'#fff0d2',.002)
    def up(O0):
        for o in set(bpy.data.objects)-O0:
            if o.parent is None: o.location.y+=1.1
    up(O0)
    # IT: one card, ringed by its own cables
    x,y=-8.75,1.6; bed(x,y,2.6,3.8,'#5c4a52','#2a2630',.13)
    for k,cc in enumerate((IK,IK,'#c0322a',IK,'#3b6fb8',IK,'#e0a020')):
        a0=k*.9; snake([(x+(1.42+.1*math.sin(j*2.1+k))*max(-1,min(1,1.35*math.cos(a0+j*.42))),y+(2.02+.1*math.cos(j*1.7+k))*max(-1,min(1,1.35*math.sin(a0+j*.42))),.24+.05*math.sin(j+k)) for j in range(9)],.075 if cc==IK else .055,cc,.008)
    for (a,b),d_ in(((-1.45,-2.1),(-.6,-1,0)),((1.5,2.05),(.8,.7,0)),((1.5,-1.9),(1,-.5,0))): plug(V((x+a,y+b,.22)),V(d_).normalized(),.8)
    for a,b,cc in((-1.5,1.2,'#ff4a3a'),(1.52,.3,'#4dff6e'),(-1.5,-.7,'#ffd23a')): lamp(V((x+a,y+b,.34)),(0,0,1),.1,cc)
    z=pile(x,y,1.95,3.0,.12,'#1f1b26',1)
    for q,r_ in((-.38,.3),(.36,.42)):
        ball(x+q,y+.25,z+.04,r_,clay('#e9dfc9',.35,.4),(1,1,.6),.004); ball(x+q,y+.12,z+.04+r_*.5,r_*.42,'#d2281f',(1,1,.5),0,sub=3); ball(x+q,y+.08,z+.04+r_*.68,r_*.2,'#17131a',(1,1,.5),0,sub=3)
    snake([(x-.5,y-.75,z+.03),(x-.2,y-.62,z+.03),(x+.12,y-.78,z+.03),(x+.5,y-.62,z+.03)],.05,'#e9dfc9',.002)
    now=10 if full else 1
    e=empty(-8.3,-3.1,.05,.06,1); box(0,0,0,2.1,1.35,.12,'#ecd0a0',.05,.02,parent=e)
    for q in(-1,1): box(0,q*.68,0,2.25,.14,.27,'#8a5a38',.05,.015,parent=e); box(q*1.06,0,0,.14,1.35,.27,'#8a5a38',.05,.015,parent=e)
    if full:
        for a_,b_,h_,cc in((-.7,-.3,0,'#5fc04a'),(-.32,-.28,0,'#5fc04a'),(.05,-.33,0,'#d2281f'),(-.6,.12,0,'#5fc04a'),(-.2,.14,0,'#7a3f20'),(.2,.1,0,'#5fc04a'),(.55,-.2,0,'#d2281f'),(-.45,-.1,1,'#5fc04a'),(.6,.25,0,'#7a3f20')): box(a_,b_,.12+h_*.3,.29,.29,.29,cc,.05,.012,rot=R.uniform(-.3,.3),parent=e)
    for q,(x,floor,rim) in enumerate(((-7.8,'#f6b3cb','#d9668f'),(-2.6,'#ffd95e','#d99a14'),(2.6,'#ee8a4c','#a8431b'),(7.8,'#dcebfa','#5f8fc4'))):
        y=6.5; bed(x,y,5.0,1.2,floor,rim,.085); a=x-1.88; z=.1
        if q==0:
            for k in range(5): ball(a+.2*math.cos(k*1.2566+.3),y+.2*math.sin(k*1.2566+.3),z,.15,'#fff0f5',(1,1,.5),.004,sub=3)
            ball(a,y,z+.06,.11,'#ffc928',(1,1,.6),.003,sub=3)
        if q==1:
            ball(a,y,z,.21,'#ff9a1e',(1,1,.5),.005,sub=3)
            for k in range(8): c_,s_=math.cos(k*math.pi/4),math.sin(k*math.pi/4); snake([(a+.28*c_,y+.28*s_,z+.03),(a+.38*c_,y+.38*s_,z+.03)],.038,'#ff9a1e',0)
        if q==2:
            flat([(a-.33,y-.2),(a-.22,y+.12),(a+.06,y+.3),(a+.34,y+.3),(a+.3,y+.02),(a+.1,y-.2),(a-.16,y-.26)],z-.02,.12,'#8f2f16',.006,.02); snake([(a-.4,y-.32,z+.1),(a-.1,y-.05,z+.13),(a+.22,y+.2,z+.12)],.028,'#ffd9a8',0)
        if q==3:
            for k in range(3): c_,s_=math.cos(k*math.pi/3+.52),math.sin(k*math.pi/3+.52); snake([(a-.35*c_,y-.35*s_,z+.04),(a+.35*c_,y+.35*s_,z+.04)],.045,'#ffffff',.003)
            for k in range(6): c_,s_=math.cos(k*math.pi/3+.52),math.sin(k*math.pi/3+.52); ball(a+.27*c_,y+.27*s_,z+.05,.075,'#ffffff',(1,1,.6),0,sub=2)
        for k in range(3):
            n=q*3+k+1; sx_=x-.7+1.22*k; last=n==12
            lathe(sx_,y,.05,[(0,0),(.45,0),(.48,.07),(.44,.15),(0,.17)],IK if last else '#fff4e0',.008); num(sx_,y,.22,n,.7 if n<10 else .6,'#ff5a3c' if last else '#3a2a30')
            if n==now: snake([(sx_+.52*math.cos(t*math.pi/4),y+.52*math.sin(t*math.pi/4),.24) for t in range(8)],.075,'#d0261f',.006,cyc=True)
    for y,k in zip(WY,('handgun','m15','shotgun','sniper','grenade')):
        bed(WX,y,3.4,1.35,'#b9cfe0',('#4a78a8','#c0453a')[k in('sniper','grenade')]); weapon(k,WX,y,.12,.67)
    # forest
    for k in range(900):
        x,y=R.uniform(-13.5,13.5),R.uniform(-11.5,10); q=min(math.hypot(x/6.75,y/5.6),math.hypot(x/4.75,(y+6.95)/2.15))
        if q<1.0 or (-8<y<-4 and abs(x)<1.25) or (y<-8.8 and abs(x)<4): continue
        if any(abs(x-a)<w/2+(1.05 if a in(-8.75,WX) else .55) and b-d/2-(2.1 if b in(6.5,1.6) else 1.35)<y<b+d/2+.45 for a,b,w,d in DK_): continue
        if any((x-a)**2+(y-b)**2<(.62 if y>0 else .75) for a,b in TR_): continue
        TR_.append((x,y)); hh_=R.uniform(1.25,1.9) if y>-2 else R.uniform(.85,1.15)
        tree(x,y,.03,hh_,c=R.choice(['#3f9d5a','#2f8650','#57ab52','#2a7a5a']))
    for k in range(34):
        a=R.uniform(0,6.28); x,y=6.0*math.cos(a),4.9*math.sin(a)
        if not full and not(y<-3 and abs(x)<1.4): bush(x,y,.05,R.uniform(1.0,1.7),R.choice(['#5aa24a','#4b9350']))
    for k in range(46):
        a=R.uniform(0,6.28); q=R.uniform(.5,.92); x,y=6*q*math.cos(a),5*q*math.sin(a)
        if abs(x)<.9 and y<0: continue
        ball(x,y,.09,.055,R.choice(['#f7f0e0','#f59abb','#ffcf3f']),sub=2,lump=0)
    O0=set(bpy.data.objects)
    # out scavenging
    ball(0,-8.0,-.0,1,'#a39c96',(4.1,1.72,.09),.05)
    for k in range(26):
        a=R.uniform(0,6.28); ball(4.0*math.cos(a),-8.0+1.66*math.sin(a),.05,R.uniform(.07,.16),R.choice(['#8b857f','#bdb5ac','#77716c']),(1.2,1,.6),.01,sub=3)
    for pts in([(-.9,-7.0),(-.5,-7.5),(-.8,-8.0),(-.35,-8.6)],[(1.5,-8.9),(1.2,-8.3),(1.6,-7.9)]): snake([(a,b,.09) for a,b in pts],.022,'#6d6762',.004)
    e=empty(-2.55,-7.55,.08,.32,1.0,.07); CR='#3f8f9a'
    box(0,0,.16,2.0,.95,.42,CR,.13,.04,parent=e); box(-.12,0,.55,1.05,.82,.42,CR,.14,.04,parent=e)
    box(-.12,-.4,.63,.8,.06,.25,'#2b3340',.05,.008,parent=e); box(.41,0,.63,.06,.62,.25,'#2b3340',.04,.008,parent=e); box(-.12,-.43,.62,.06,.05,.27,CR,.01,.004,parent=e)
    for a,b in((-.62,-.47),(.62,-.47),(-.62,.47)):
        ball(a,b,.17,.21,'#2a262c',(1,.45,1),.01,parent=e); ball(a,b-.08*(1 if b<0 else -1),.17,.1,'#b9b4ae',(1,.35,1),.004,parent=e,sub=3)
    for q in(-1,1): ball(1.0,q*.3,.4,.09,('#fff0b8','#4a4a50')[q>0],(.5,1,1),0,parent=e,sub=3)
    for a,b,z_ in((-.7,-.47,.42),(.55,-.485,.45),(.2,.1,.98)): ball(a,b,z_,.12,'#b5602f',(1.3,.25 if z_<.9 else 1,.8 if z_<.9 else .2),.02,parent=e,sub=3)
    ball(-1.35,-8.35,.16,.2,'#2a262c',(1,1,.4),.01); ball(-1.35,-8.35,.22,.1,'#b9b4ae',(1,1,.35),.004,sub=3)
    e=empty(2.75,-7.35,.07,-.28,1); BR=['#b5654a','#a45740','#c27757']
    for k,row in enumerate((5,5,4,2)):
        for j in range(row): box(.95-.41*j-(.2 if k%2 else 0),.35,.23*k,.38,.24,.21,R.choice(BR),.035,.012,rot=R.uniform(-.05,.05),parent=e)
    for k,row in enumerate((3,3,2)):
        for j in range(row): box(1.08,.35-.3-.41*j+(.15 if k%2 else 0),.23*k,.24,.38,.21,R.choice(BR),.035,.012,rot=R.uniform(-.05,.05),parent=e)
    box(.1,.02,.0,1.3,.36,.07,'#b98a5c',.02,.01,parent=e); box(.1,.05,.42,1.2,.34,.07,'#b98a5c',.02,.01,parent=e,tilt=(0,.1))
    for a,cc in((-.3,'#e0a020'),(-.05,'#d2442e'),(.38,'#3f78cf')): lathe(a,0,.07,[(0,0),(.1,0),(.1,.24),(0,.24)],cc,.005,parent=e); snake([(a+.1*math.cos(t),.1*math.sin(t),.19) for t in(0,1.57,3.14,4.71)],.018,'#f4efe4',0,cyc=True,parent=e)
    box(1.55,-8.95,.07,.5,.4,.36,'#b07a4a',.04,.02,rot=.4); box(1.55,-8.95,.42,.54,.44,.06,'#8a5a38',.02,.01,rot=.75)
    up(O0)
    # fire
    for k in range(13):
        a=k*2*math.pi/13; ball(.72*math.cos(a),.66*math.sin(a),.16,R.uniform(.15,.19),R.choice(['#9aa0a8','#7f8690','#b1aca4']),(1.1,.95,.8),.02,sub=3)
    ball(0,0,.1,.6,'#4a342c',(1,.9,.12)); fire(0,0,.12,1.95)
    d=bpy.data.lights.new('f','POINT'); d.energy=150; d.color=(1,.52,.18); d.shadow_soft_size=.35; o=bpy.data.objects.new('f',d); col.objects.link(o); o.location=(.1,-.5,1.3)
    # log seats, one for each survivor
    seats=[]
    for k in range(8):
        a=math.pi/8+k*math.pi/4; x,y=1.95*math.cos(a),1.66*math.sin(a); seats.append((x,y,a))
        lathe(x,y,.08,[(0,0),(.25,0),(.27,.05),(.25,.24),(.22,.27),(0,.27)],'#7a4a32',.02); lathe(x,y,.33,[(0,0),(.2,0),(.2,.035),(0,.04)],'#e3bd86',.008)
    # cube trays
    def tray(x,y,cc,cubes_,rz):
        e=empty(x,y,.07,rz,1); box(0,0,0,1.5,1.05,.12,'#ecd0a0',.05,.02,parent=e)
        for q in(-1,1): box(0,q*.53,0,1.6,.13,.27,'#8a5a38',.05,.015,parent=e); box(q*.76,0,0,.13,1.05,.27,'#8a5a38',.05,.015,parent=e)
        for (a,b,h_) in cubes_: box(a,b,.12+h_*.3,.29,.29,.29,cc,.05,.012,rot=R.uniform(-.25,.25),parent=e)
        return e
    spots=[(-.5,-.24,0),(-.12,-.26,0),(.27,-.22,0),(-.48,.18,0),(-.1,.17,0),(.3,.2,0),(-.3,-.05,1),(.08,-.04,1)]
    n=(4,2,2) if not full else (8,3,5)
    tray(-2.75,-3.0,'#5fc04a',spots[:n[0]],.32); tray(1.36,-3.1,'#7a3f20',spots[:n[1]],0).scale=(.8,.8,.8); tray(3.02,-2.95,'#d2281f',spots[:n[2]],-.36)
    # building plots
    PL={'lodgings':(-3.05,2.35,-.72),'common':(3.05,2.4,0),'food':(-4.45,-.75,-.62),'infirmary':(4.2,-.7,-2.45),'classroom':(0,3.45,0)}
    if not full:
        for nm,(x,y,rz) in PL.items():
            e=empty(x,y,.06,{'common':.72,'infirmary':.62}.get(nm,rz),1); w,d_=(2.1,1.5) if nm!='classroom' else (2.1,1.25); box(0,0,-.05,w,d_,.1,'#b98a5c',.05,.03,parent=e)
            cs=[(-w/2,-d_/2),(w/2,-d_/2),(w/2,d_/2),(-w/2,d_/2)]
            for (a,b) in cs: lathe(a,b,0,[(0,0),(.075,0),(.07,.36),(0,.4)],'#8a5a38',.01,parent=e)
            for k in range(4):
                a,b=cs[k],cs[(k+1)%4]; snake([(a[0],a[1],.3),((a[0]+b[0])/2,(a[1]+b[1])/2,.2),(b[0],b[1],.3)],.028,'#f3e6cc',.004,parent=e)
            m='#fff0d2'
            if nm=='lodgings': box(-.0,-.02,.05,.95,.5,.1,m,.04,.01,parent=e); box(-.3,-.02,.14,.24,.36,.08,'#3f78cf',.03,.01,parent=e); box(-.5,-.02,.05,.09,.56,.3,m,.03,.01,parent=e)
            if nm=='common':
                for q in(-1,1): ball(q*.28,.05,.12,.24,m,(1,1,.5),parent=e); [ball(q*.28+u*.08,.02,.23,.035,'#5a3a2a',lump=0,sub=2,parent=e) for u in(-1,1)]; snake([(q*.28-.1,-.08,.21),(q*.28,-.14,.2),(q*.28+.1,-.08,.21)],.02,'#5a3a2a',0,parent=e)
            if nm=='classroom': box(0,-.05,.05,1.0,.66,.09,'#8a5230',.03,.008,parent=e); box(0,-.05,.1,.86,.52,.07,'#2f5d4a',.02,.005,parent=e); snake([(-.3,-.22,.19),(-.18,.12,.19),(-.06,-.22,.19)],.03,m,.002,parent=e); snake([(-.25,-.1,.19),(-.11,-.1,.19)],.028,m,0,parent=e); snake([(.12,-.2,.19),(.12,.12,.19)],.03,m,0,parent=e); [snake([(.12,y0+.08,.19),(.28,y0+.06,.19),(.28,y0-.06,.19),(.12,y0-.08,.19)],.028,m,0,parent=e) for y0 in(.04,-.12)]
            if nm=='food': ball(0,0,.13,.27,'#d2442e',(1.05,1,.55),parent=e); snake([(0,.2,.18),(.06,.36,.2)],.035,'#5a3a2a',0,parent=e); ball(.2,.34,.17,.1,'#5fc04a',(1.4,.7,.5),parent=e,sub=3)
            if nm=='infirmary':
                for q in(-1,1): ball(q*.13,.1,.13,.18,'#d2442e',(1,1,.5),.01,parent=e)
                lathe(0,0,0,[(0,0),(.01,0),(.01,.01),(0,.01)],'#d2442e',0,parent=e); g=mesh('h',[(-.3,.05,.06),(.3,.05,.06),(0,-.36,.06),(-.28,.05,.2),(.28,.05,.2),(0,-.34,.2)],[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)]); fin(g,'#d2442e',.05,2,0,simple=True,parent=e)
        for k in range(40):
            a=-math.pi/2+(k+.5)*2*math.pi/40; x,y=5.75*math.cos(a),4.68*math.sin(a)
            if k%2==0 and not(y<0 and abs(x)<1.0): lathe(x,y,.03,[(0,0),(.07,0),(.065,.3),(0,.34)],'#a5734a',.01)
    else:
        x,y,rz=PL['lodgings']; e=hut(x,y,2.1,1.35,.95,'#f6dfbe','#3f78cf',z=.06,rot=rz)
        x,y,rz=PL['food']; e=hut(x,y,1.55,1.3,.95,'#c9704a','#4f9d48',z=.06,rot=rz)
        for a,b,cc in((-3.35,-1.75,'#a5673f'),(-3.0,-1.35,'#8f5636')):
            lathe(a,b,.06,[(0,0),(.2,0),(.25,.2),(.25,.32),(.2,.52),(0,.52)],cc,.012)
            for q in(.12,.4): snake([(a+.245*math.cos(t),b+.245*math.sin(t),.06+q) for t in(0,1.57,3.14,4.71)],.022,'#5b606b',0,cyc=True)
        for a,b,cc in((-3.35,-1.75,'#d2442e'),(-3.0,-1.35,'#f0932e')):
            for k in range(5): t=k*1.256; ball(a+.11*math.cos(t),b+.11*math.sin(t),.62,.09,cc,sub=3,lump=.004)
        x,y,rz=PL['infirmary']; e=hut(x,y,1.7,1.35,.95,'#fbf4e8','#d2443a',z=.06,rot=rz+1.65)
        q_=V((x-.62,y-1.35,0)); lathe(q_.x,q_.y,.06,[(0,0),(.05,0),(.045,.7),(0,.7)],'#8a5a38',.008)
        box(q_.x,q_.y-.02,.62,.66,.1,.56,'#fbf4e8',.05,.01)
        for q in(-1,1): ball(q_.x+q*.09,q_.y-.1,.97,.115,'#d2281f',(1,.4,1),0,sub=3)
        g=mesh('h',[(q_.x-.195,q_.y-.06,.95),(q_.x+.195,q_.y-.06,.95),(q_.x,q_.y-.06,.71),(q_.x-.19,q_.y-.14,.95),(q_.x+.19,q_.y-.14,.95),(q_.x,q_.y-.14,.72)],[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(2,5,3,0)]); fin(g,'#d2281f',.03,2,0,simple=True)
        x,y,rz=PL['classroom']; e=hut(x,y+.15,2.0,1.15,.95,'#f3d9a8','#e0a020',z=.06)
        box(0,-.66,.0,.42,.12,.74,'#5b3a4a',.06,.012,parent=e); ball(.11,-.74,.36,.035,'#ffd45e',parent=e)
        q=empty(x+.98,y-.8,.06,-.15,1,0)
        for a in(-.3,.3): snake([(a,0,0),(a*.8,.06,.92)],.035,'#8a5230',.004,parent=q)
        box(0,-.02,.28,.84,.07,.54,'#8a5230',.03,.006,parent=q); box(0,-.06,.33,.72,.05,.44,'#2f5d4a',.02,.004,parent=q)
        m='#fff0d2'; snake([(-.26,-.1,.41),(-.16,-.1,.69),(-.06,-.1,.41)],.026,m,.002,parent=q); snake([(-.21,-.1,.51),(-.11,-.1,.51)],.024,m,0,parent=q); snake([(.08,-.1,.41),(.08,-.1,.69)],.026,m,0,parent=q)
        for z0 in(.62,.48): snake([(.08,-.1,z0+.07),(.23,-.1,z0+.05),(.23,-.1,z0-.05),(.08,-.1,z0-.07)],.024,m,0,parent=q)
        x,y,rz=PL['common']; lathe(x,y,.06,[(0,0),(1.0,0),(1.03,.1),(1.0,1.3),(0,1.3)],'#f2b84a',.04); lathe(x,y,1.28,[(0,0),(1.25,-.04),(1.3,.05),(.75,.55),(.2,1.0),(0,1.04)],'#8d57c4',.05)
        snake([(x,y,2.25),(x,y,2.75)],.035,'#8a5a38',.004); g=mesh('fl',[(x,y-.03,2.75),(x,y-.03,2.47),(x+.45,y-.03,2.61),(x,y+.03,2.75),(x,y+.03,2.47),(x+.45,y+.03,2.61)],[(0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2),(0,3,4,1)]); fin(g,'#f59abb',.015,2,0,simple=True)
        def on(a,z,r=1.02): return (x+r*math.cos(a),y+r*math.sin(a),z)
        a0=-2.25; p=on(a0,.06,.97); box(*p,.5,.16,.85,'#5b3a4a',.07,.015,rot=a0+math.pi/2)
        for a in(-1.45,-.75,-3.0): p=on(a,.6,.98); box(*p,.34,.12,.34,'#ffdf7a',.05,.01,rot=a+math.pi/2)
        for k in range(9): a=-3.2+k*.33; p=on(a,1.23,1.2); ball(*p,.075,('#d2442e','#5fc04a','#3f9dd0','#f59abb')[k%4],sub=3,lump=0)
        for k in range(92):
            a=-math.pi/2+(k+.5)*2*math.pi/92; x,y=5.75*math.cos(a),4.68*math.sin(a)
            if y<0 and abs(x)<1.0: continue
            h_=(1.25 if y>0 else .78)+R.uniform(-.07,.07); lathe(x,y,.0,[(0,0),(.2,0),(.195,h_*.7),(.15,h_*.86),(.03,h_),(0,h_)],R.choice(['#a5673f','#94593a','#b2744a']),.03,rot=(R.uniform(-.04,.04),R.uniform(-.04,.04),0))
        for q in(-1,1): box(q*1.08,-4.62,0,.32,.34,1.35,'#7a4a32',.07,.03); fire(q*1.08,-4.62,1.33,.55)
        for k in range(5):
            x,y,a=seats[(4,3,1,0,6)[k]]; person(x,y,.24,('#cbb592','#a9b7a0','#c4a9a0','#b7aec2','#d0c08a')[k],SK[k%4],('curl','bun','curl','bun','curl')[k],hair=('#5a3a2a','#2a1c18','#b5652e','#d8b05a','#7a4a32')[k],s=.72,rz=math.atan2(-y,-x)+math.pi/2 if y>0 else math.atan2(-y,-x)+math.pi/2)
    hx,hy=(-.45,-6.9); fx,fy=(.75,-6.65) if full else (2.1,-1.75)
    for x,y,rz,k,hc,am in((hx,hy,.15,('#c8352e',SK[3],'cap'),'#8a5a3a','down'),(-1.02,-3.0,.15,('#2f8f7a',SK[1],'bun'),'#cfc9c4','down'),(-2.62,.0,.2,('#c23a8c',SK[0],'jester'),'#4a2a1c','up'),(fx,fy,-.3,('#f0a52e',SK[2],'straw'),'#8a4a24','down')):
        person(x,y,.08,k[0],k[1],k[2],hair=hc,s=.86,rz=rz,arms=am)
    from bpy_extras.object_utils import world_to_camera_view as wc
    bpy.context.view_layer.update()
    for nm,p_ in dict(fire=(0,0,0),seats=(0,1.7,0),cfood=(-2.75,-3.0,0),bricks=(0,3.35,0),heal=(2.75,-3.0,0),WB=(8.7,4.55,0),WB5=(8.7,-1.85,0),E1=(-8,-6.65,0),E2=(-5.75,-6.65,0),S1=(5.75,-6.65,0),S2=(8,-6.65,0),ITc=(-8.75,1.6,0),UC=(-8.3,-3.1,0),SP=(-7.8,7.1,0),SU=(-2.6,7.1,0),FA=(2.6,7.1,0),WI=(7.8,7.1,0),BR=(1.36,-2.6,0),SB=(-7.8,5.9,0),dk=(5.65,-5.65,0),gate=(0,-4.7,0),scav=(0,-6.9,0),scavb=(0,-8.6,0),**{a:(b[0],b[1],0) for a,b in PL.items()}).items():
        q=wc(sc,c,V(p_)); print('POS',nm,round(q.x*2040),round((1-q.y)*1320))
elif which in('titan','grey','plague','voice','copies','dark'):
    bg={'titan':'#e2703a','grey':'#c98fa6','plague':'#c6c04a','voice':'#5a4a9e','copies':'#4fa39a','dark':'#27305e'}[which]; night=which in('dark','voice')
    c=cam((0,-14,3.1),(0,0,1.95),76,800,800,2.2); world({'dark':'#5a6cb0','voice':'#a99ae0'}.get(which,'#f0e6dc'),.4 if night else .6)
    light((5,-7,9),(420 if which=='dark' else 900),4,(.7,.78,1) if which=='dark' else (1,.93,.84),(0,0,1.5)); light((-7,-5,4),(140 if night else 260),5,(.75,.84,1),(0,0,1.5)); light((-3,6,7),420,3,(1,.82,.66),(0,0,2))
    sweep(bg,z=0,fwd=V((0,-1,0)),back=6)
    m=clay(IK,.42,1,.02,k=1.1); GR='#6fae4c' if which!='dark' else '#4c7f56'
    def eye(p,r,lk=(0,-.5,-.8),lid=False):
        p=V(p); v=V(lk).normalized(); ball(*p,r,clay('#e9dfc9',.35,.4),lump=.02*r/.3); q=p+v*r*.8; ball(*q,r*.44,clay('#d2281f',.35),lump=.006); ball(*(q+v*r*.33),r*.2,clay('#17131a',.3),lump=0,sub=3)
    def camp(y=-1.5,people=1,sc_=.5,hx=1.15):
        ball(0,-1.0,.02,2.9,GR,(1,.72,.055),.03)
        for x,rf,rt_ in((-hx-.3,'#dc4a3c',-.75),(hx+.35,'#3f78cf',-2.2)):
            e=hut(x,y+.35,1.5,1.2,.85,'#f6dfbe',rf,z=.13,rot=rt_); e.scale=(sc_*1.05,)*3
        for x,yy,h_ in((-2.35,-.9,.7),(2.45,-.8,.75),(-.95,-.35,.55),(.95,-.3,.6)): tree(x,yy,.13,h_,c='#3f9d5a' if which!='dark' else '#2f6e58')
        if people:
            fire(0,y-.2,.14,.55)
            for x,yy,a in((-.5,y-.25,0),(.52,y-.2,1),(-.27,y-.62,2),(.3,y-.62,3)):
                k=(('#c8352e',SK[3],'cap'),('#f0a52e',SK[2],'straw'),('#2f8f7a',SK[1],'bun'),('#f4c542',SK[3],'hard'))[a]
                person(x,yy,.15,k[0],k[1],k[2],hair='#cfc9c4',s=.44,rz=(.35,-.35,.2,-.2)[a],mood=9,arms='up' if a in(0,3) else 'down')
    if which=='titan':
        camp(); MT='#6f7c8e'; DK='#4a5363'; Y='#e8ad2a'
        for q in(-1,1):
            box(q*.95,1.6,0,1.05,1.35,.5,DK,.14,.04); box(q*.92,1.75,.45,.62,.7,1.0,MT,.12,.04); snake([(q*.92,1.75,1.35),(q*.8,1.75,1.75)],.3,m,.02)
            for k in range(3): box(q*(.66+.27*k)+(.0),.9,.12,.13,.1,.28,Y,.03,.008,tilt=(0,.0))
        box(0,1.75,1.65,2.1,1.25,1.65,MT,.2,.06); box(0,1.08,1.9,1.3,.14,.95,DK,.06,.02)
        for k in range(4): box(-.45+.3*k,1.0,2.02,.16,.1,.7,(Y,IK)[k%2],.03,.01,tilt=(0,.28))
        for q in(-1,1):
            ball(q*1.32,1.7,3.05,.48,DK); snake([(q*1.4,1.65,3.0),(q*1.95,1.5,2.75),(q*2.12,1.2,2.2)],.2,m,.02); box(q*2.15,1.05,1.35,.62,.62,.85,MT,.14,.04)
            for k in range(3): snake([(q*2.15+(k-1)*.2,.78,1.42),(q*2.15+(k-1)*.21,.62,1.2),(q*2.15+(k-1)*.18,.74,1.02)],.095,DK,.01)
            snake([(q*.7,1.0,3.2),(q*1.15,.75,2.75),(q*.9,1.0,2.0)],.075,('#c0322a','#3b6fb8')[q>0],.01)
        snake([(0,1.7,3.2),(0,1.65,3.5)],.3,m,.02); box(0,1.6,3.45,1.35,1.05,.95,MT,.18,.05)
        eye((-.33,1.0,4.0),.24); eye((.32,.98,4.05),.33); box(0,1.05,3.52,.8,.12,.16,IK,.04,.01)
        for k in range(5): box(-.3+.15*k,.98,3.54,.09,.08,.12,'#e9dfc9',.02,.004)
        for q,cc in((-1,'#ff4a3a'),(1,'#4dff6e')): snake([(q*.45,1.6,4.35),(q*.6,1.6,4.7)],.05,m,.006); lamp(V((q*.6,1.6,4.7)),(q*.3,0,1),.11,cc)
        lathe(-1.05,2.1,3.2,[(0,0),(.2,0),(.19,.9),(.24,1.0),(.24,1.12),(0,1.12)],DK,.02); 
        for k in range(4): ball(-1.1-.18*k,2.2,4.5+.22*k,.16+.05*k,'#8d8791')
    if which=='grey':
        camp(people=1)
        base=[]
        for cc in('#8b919c','#6e747f','#a5abb5','#585e69'):
            b=ball(0,0,-50,.105,cc,(1,1,.8),.008,sub=2); base.append(b)
        rl=ball(0,0,-50,.03,'#ff3a2a',lump=0,sub=2)
        def bot(p,f=1):
            b=R.choice(base).copy(); col.objects.link(b); b.location=p; b.scale=(f,f,f*.8); b.rotation_euler=(R.uniform(-.6,.6),R.uniform(-.6,.6),0)
            if R.random()<.45:
                r_=rl.copy(); col.objects.link(r_); r_.location=(p[0]+R.uniform(-.03,.03),p[1]-.1*f,p[2]+.02); r_.scale=(f,)*3
        E1,E2=V((-.5,.55,3.25)),V((.45,.45,3.4))
        for k in range(1050):
            a=R.uniform(0,6.283); h_=R.random(); 
            if k<680:
                v=V((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized(); q=R.uniform(.82,1.03); p=V((0,1.6,3.15))+V((v.x*1.95*q,v.y*1.15*q,v.z*1.3*q)); p+=V((.25*math.sin(p.z*3),0,.18*math.sin(p.x*4)))
                if p.y>2.2: continue
            else:
                u=R.random(); w=.75*(1-u)+.2; cx_=1.45*u**.8; p=V((cx_+.15*math.sin(u*9)+R.gauss(0,.42)*w*.6,1.2-2.0*u+R.gauss(0,.3)*w,2.3-1.35*u+R.gauss(0,.3)*w))
            if (p-E1).length<.35 or (p-E2).length<.45: continue
            if (p.x-E1.x)**2+(p.z-E1.z)**2<.09 and p.y<.6: continue
            if (p.x-E2.x)**2+(p.z-E2.z)**2<.16 and p.y<.6: continue
            bot(p,R.uniform(.75,1.35))
        for k in range(95):
            bot((R.uniform(1.0,2.0),-1.15+R.uniform(-.38,.2),R.uniform(.55,1.05)),R.uniform(.55,.85))
        ball(0,1.8,3.15,1.35,'#4d535e',(1.32,.75,.88)); eye(E1,.28,(.35,-.6,-.7)); eye(E2,.38,(.3,-.6,-.7))
        for k in range(26): bot((R.uniform(-2.9,2.9),R.uniform(-.2,1.6),R.uniform(1.9,4.9)),R.uniform(.6,.95))
    if which=='plague':
        camp(); C=V((0,1.35,3.15)); BD='#7a9a2e'
        ball(*C,1.28,BD,lump=.1)
        n=44
        for k in range(n):
            z_=1-2*(k+.5)/n; a=k*2.39996; q=math.sqrt(1-z_*z_); d=V((q*math.cos(a),q*math.sin(a),z_))
            if d.y>.45: continue
            if d.y<-.45 and abs(d.x)<.72 and -.55<d.z<.6: continue
            L_=R.uniform(.38,.56); p=C+d*1.2; t1=C+d*(1.28+L_); snake([tuple(p),tuple(C+d*(1.28+L_*.5)+V((0,0,.04))),tuple(t1)],.085,BD,.01,taper=[1.5,.9,.8])
            if k%5==0: plug(t1-d*.05,d,.62,'#d8cdb8')
            else: ball(*t1,R.uniform(.15,.21),('#8d4fae','#a9489a')[k%2],(1,1,1),.012,sub=3)
        eye(C+V((-.42,-1.12,.2)),.27); eye(C+V((.4,-1.12,.28)),.38)
        snake([tuple(C+V((-.45,-1.2,-.42))),tuple(C+V((-.15,-1.27,-.32))),tuple(C+V((.15,-1.27,-.46))),tuple(C+V((.45,-1.18,-.34)))],.05,'#3f5218',.004)
        for x,y_,z_,r_ in((-2.35,.4,1.7,.26),(2.45,.3,1.85,.3),(-2.5,.8,4.2,.24),(2.35,.8,4.55,.22),(1.75,-.2,1.25,.17)):
            ball(x,y_,z_,r_,BD,lump=.015,sub=3)
            for k in range(11):
                zz=1-2*(k+.5)/11; a=k*2.4; q=math.sqrt(1-zz*zz); ball(x+q*math.cos(a)*r_*1.3,y_+q*math.sin(a)*r_*1.3,z_+zz*r_*1.3,r_*.24,'#8d4fae',lump=.003,sub=2)
            eye((x,y_-r_*.85,z_+.03),r_*.42)
        for x,y_,rz in((-1.55,-2.45,.5),(1.35,-2.5,-.7)):
            e=empty(x,y_,.17,rz,.85); ball(0,0,.12,.17,'#3b4a66',(1.35,1,.85),.01,parent=e,sub=3); ball(.25,0,.12,.1,'#3b4a66',lump=.005,parent=e,sub=3); snake([(.33,0,.13),(.43,0,.13)],.03,'#e8a21a',0,taper=[1.2,.4],parent=e)
            for q in(-1,1): snake([(-.05,q*.05,.25),(-.05,q*.06,.42)],.014,'#e8a21a',0,parent=e); ball(-.02,q*.17,.12,.1,'#2c3850',(1.2,.5,.5),.004,parent=e,sub=3)
    if which=='voice':
        camp(people=0); RDc,WHc='#d0342a','#efe6d6'
        B0=[(-.95,.7),(.95,.7),(.95,2.3),(-.95,2.3)]; T0=[(-.22,1.35),(.22,1.35),(.22,1.75),(-.22,1.75)]; zt=3.35
        def at(k,u): return (B0[k][0]*(1-u)+T0[k][0]*u,B0[k][1]*(1-u)+T0[k][1]*u,.05+zt*u)
        for k in range(4):
            for j in range(6): snake([at(k,j/6),at(k,(j+1)/6)],.085,(RDc,WHc)[j%2],.008)
            for j in range(1,6): snake([at(k,j/6),at((k+1)%4,j/6)],.045,WHc,.005)
            for j in range(0,5): snake([at(k,j/6),at((k+1)%4,(j+1)/6)],.035,'#8d95a3',.004)
        H_=V((0,1.5,3.75)); ball(*H_,.62,m,lump=.04)
        for k in range(26):
            ax=V((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized(); u=ax.orthogonal().normalized(); w=ax.cross(u); a0=R.uniform(0,6); snake([tuple(H_+(u*math.cos(a0+j*.5)+w*math.sin(a0+j*.5))*.64) for j in range(8)],.055,{4:'#c0322a',11:'#3b6fb8',18:'#e0a020'}.get(k,m),.008)
        eye(H_+V((-.25,-.55,.1)),.2,(0,-.6,-.7)); eye(H_+V((.24,-.55,.14)),.28,(0,-.6,-.7))
        for q in(-1,1):
            e=aim(tuple(H_+V((q*.5,-.1,-.02))),(q*1,-.55,-.12)); lathe(0,0,0,[(0,0),(.13,0),(.15,.2),(.24,.5),(.5,.82),(.56,.86),(.5,.84),(.2,.52),(0,.45)],'#e0a020',.012,parent=e); ball(0,0,.55,.1,RDc,parent=e,sub=3)
        snake([(0,1.5,4.3),(.03,1.5,4.75)],.045,m,.004); lamp(V((.03,1.5,4.75)),(0,0,1),.12,'#ff4a3a',5)
        for q in(-1,1):
            for j,r_ in enumerate((.5,.85,1.2)):
                cx=H_+V((q*1.25,-.75,-.12)); snake([tuple(cx+V((q*r_*math.cos(a)*.95,-.1*j,r_*math.sin(a)))) for a in(-.75,-.38,0,.38,.75)],.06-.008*j,('#f58ab0','#ff9ac0','#ffb8d4')[j],.006)
        for x,yy,k in((-.75,-1.35,('#c8352e',SK[3],'cap')),(-.1,-1.1,('#8d57c4',SK[0],'curl')),(.6,-1.4,('#f0a52e',SK[2],'straw')),(-.35,-2.0,('#3f78cf',SK[1],'curl')),(.3,-2.05,('#f4efe4','#8a5638','scarf'))):
            person(x,yy,.14,k[0],k[1],k[2],hair='#3a231a',s=.5,rz=math.pi+R.uniform(-.25,.25)-x*.25,arms='up' if x in(-.1,-.35,.6) else 'down')
    if which=='copies':
        c.data.lens=84 if hasattr(c,'data') else 76
        ball(0,-.6,.02,3.1,GR,(1,.8,.05),.03)
        for k in range(13):
            x=-2.9+k*.485
            if abs(x)<.62: continue
            lathe(x,1.55,.05,[(0,0),(.22,0),(.215,.9),(.18,1.3),(.04,1.62),(0,1.63)],R.choice(['#a5673f','#94593a','#b2744a']),.035,rot=(R.uniform(-.04,.04),R.uniform(-.05,.05),0))
        for q in(-1,1): box(q*.72,1.5,0,.26,.3,2.2,'#7a4a32',.06,.03)
        box(0,1.5,2.15,2.0,.34,.28,'#7a4a32',.07,.03)
        def fake(x,y,s_,rz,opened=0,arms='down'):
            e=person(x,y,.13,'#f0a52e',SK[2],'straw',hair='#8a4a24',s=s_,rz=rz,arms=arms)
            lathe(0,0,.2,[(0,-.01),(.285,.01),(.305,.14),(.275,.27),(.27,.3),(0,.3)],'#3f66a8',.012,parent=e); box(0,-.235,.42,.26,.07,.24,'#3f66a8',.03,.01,parent=e,tilt=(-.22,0))
            for q in(-1,1): snake([(q*.1,-.24,.64),(q*.14,-.17,.76),(q*.15,-.02,.82),(q*.12,.15,.7)],.03,'#3f66a8',.004,parent=e)
            return e
        def fakeface(e,big=1.25):
            for q,r_ in((-1,.075),(1,.1)):
                w=clay('#e9dfc9',.35,.4); ball(q*.108,-.27,1.08,r_,w,lump=.002,parent=e,sub=3); ball(q*.1,-.27-r_*.82,1.065,r_*.44,'#d2281f',lump=0,parent=e,sub=3); ball(q*.098,-.27-r_*1.13,1.06,r_*.2,'#17131a',lump=0,parent=e,sub=3)
            box(0,-.285,.855,.25,.05,.1,'#5a1f1c',.02,.0,parent=e)
            for k in range(5): box(-.09+.045*k,-.312,.868,.036,.03,.074,'#f4efe4',.008,0,parent=e)
        e=fake(0,-1.75,1.35,0,arms='up')
        for x,y,rz,sz,am in((-1.55,-.55,.2,1.45,'down'),(1.55,-.6,-.2,1.45,'down'),(0,2.1,0,2.55,'down'),(-2.35,.75,.25,1.4,'down'),(2.35,.75,-.25,1.4,'down')):
            f_=fake(x,y,sz,rz,arms=am); fakeface(f_)
            sd=-1 if x<0 else 1
            snake([(sd*.1,.2,.5),(sd*.35,.35,.3),(sd*.52,.1,.1),(sd*.62,-.25,.06)],.04,m,.004,parent=f_)
            q_=aim((sd*.62,-.25,.06),(sd*.2,-1,0)); q_.parent=f_; lathe(0,0,0,[(0,0),(.07,0),(.09,.06),(.09,.17),(0,.18)],'#d8cdb8',.004,parent=q_)
            for w_ in(-1,1): box(w_*.04,0,.17,.028,.05,.11,'#aab0ba',.008,0,parent=q_)
            if x==1.55:
                box(.0,-.3,.24,.26,.06,.22,IK,.02,.003,parent=f_)
                for k,cc in enumerate(('#c0322a','#e0a020','#3b6fb8')): snake([(-.08+.07*k,-.33,.44),(-.1+.09*k,-.44,.34),(-.06+.05*k,-.38,.2+.03*k)],.02,cc,.002,parent=f_)
                box(.2,-.42,.2,.05,.26,.24,'#3f66a8',.02,.003,parent=f_,rot=.5)
    if which=='dark':
        camp()
        S_=V((0,2.2,2.95)); o=ball(*S_,1.0,'#ffb030',lump=.05); n_=o.data.materials[0].node_tree.nodes['Principled BSDF']; n_.inputs['Emission Color'].default_value=lin('#ff9a20'); n_.inputs['Emission Strength'].default_value=1.1
        for k in range(14):
            a=k*math.pi/7; d=V((math.cos(a),0,math.sin(a))); u=snake([tuple(S_+d*1.13),tuple(S_+d*1.36)],.085,'#ffb030',.008,taper=[1.2,.6])
        for q in(-1,1):
            W=S_+V((q*2.05,-.35,.75)); snake([tuple(S_+V((q*3.6,.3,2.6))),tuple(S_+V((q*2.9,0,1.7))),tuple(W)],.36,m,.04)
            ball(*W,.52,m,(1,.8,1.05),.04)
            for k in range(5):
                a=(1.0-.5*k); b=W+V((-q*.25,-.12*(k%2),a*.38)); e_=S_+V((q*(.12+.1*abs(k-2)),-1.12+.1*abs(k-2),a*.78)); md=(b+e_)/2+V((0,-.42,.12)); snake([tuple(b),tuple(md),tuple(e_)],.15,m,.018,taper=[1.25,1.05,.8])
            snake([tuple(W+V((q*.1,-.38,.35))),tuple(W+V((q*.75,-.1,1.1))),tuple(W+V((q*1.5,.1,1.7)))],.08,('#c0322a','#3b6fb8')[q>0],.008)
        top=S_+V((0,.6,1.8)); ball(*top,1.5,m,(1.7,.8,.7),.08)
        for k in range(30):
            a0=R.uniform(0,6.28); z0=R.uniform(-.55,.4); snake([tuple(top+V((2.45*math.cos(a0+j*.35)*math.sqrt(1-z0*z0),-1.0*abs(math.sin(a0+j*.35))*math.sqrt(1-z0*z0)-.1,z0*1.05+.1*math.sin(j)))) for j in range(6)],.1,{5:'#e0a020',14:'#c0322a',22:'#3b6fb8'}.get(k,m),.012)
        eye(top+V((-.5,-1.42,-.3)),.27,(.1,-.55,-.8)); eye(top+V((.45,-1.42,-.22)),.37,(-.05,-.55,-.8))
        for k in range(16):
            x=R.uniform(-3.1,3.1); z_=R.uniform(1.6,3.0)
            ball(x,3.2,z_,R.uniform(.035,.065),'#fff0b8',lump=0,sub=2)
        d=bpy.data.lights.new('f','POINT'); d.energy=55; d.color=(1,.55,.2); d.shadow_soft_size=.25; o=bpy.data.objects.new('f',d); col.objects.link(o); o.location=(0,-2.0,.75)
        light((0,0,3.2),90,1.2,(1,.7,.35),(0,-1.5,0))
elif which=='dogs':
    c=cam((0,-11,1.75),(0,0,1.02),92,600,470,1.8); world('#c98a9a',.4); light((4.5,-6,6),520,2.5,(1,.86,.7),(0,0,.8)); light((-5,-4,3),150,4,(.62,.7,1),(0,0,.8)); light((-2,5,5),420,2,(1,.62,.5),(0,0,1))
    sweep('#c9503c',z=0,fwd=V((0,-1,0)),back=5.5); ball(0,0,.03,2.6,'#7a8f45',(1.05,.8,.07),.03)
    ball(1.45,4.2,2.75,.55,clay('#ffe9b0',.6,.3),(1,.3,1),.02)
    TE='#fff6e4'; BK='#241c20'
    def dog(x,y,s,rz,A,B,head=0,ear=0,patch=None,tail=1):
        e=empty(x,y,.1,rz,s)
        ball(0,.42,.74,.36,A,(.92,1.5,.9),.03,parent=e); ball(0,-.02,.78,.36,A,(.98,.95,1.05),.03,parent=e); ball(0,-.2,.68,.24,B,(.9,.8,1.15),.02,parent=e)
        for q in(-1,1):
            snake([(q*.2,-.08,.66),(q*.23,-.16,.36),(q*.22,-.14,.06)],.095,A,.012,taper=[1.35,.95,.95],parent=e); ball(q*.22,-.22,.06,.115,B,(1,1.3,.65),.008,parent=e,sub=3)
            snake([(q*.22,.78,.68),(q*.27,.9,.4),(q*.24,.78,.06)],.1,A,.012,taper=[1.6,1,.9],parent=e); ball(q*.24,.7,.06,.115,B,(1,1.3,.65),.008,parent=e,sub=3)
            for k in(-1,0,1): ball(q*.22+k*.055,-.36,.05,.026,BK,(1,1.3,1),0,parent=e,sub=2)
        snake([(0,.9,.9),(.05*tail,1.1,1.12),(.16*tail,1.12,1.4),(.3*tail,1.05,1.52)],.09,A,.02,taper=[1.1,1.15,.9,.35],parent=e)
        # scruffy fur along the back and neck
        for k in range(7): y_=.02+k*.12; snake([(.03*(-1)**k,y_,1.04-.012*k),(.05*(-1)**k,y_+.1,1.22-.02*k)],.065,B,.006,taper=[1.2,.15],parent=e)
        h=empty(0,-.34,1.12,head); h.parent=e
        ball(0,0,0,.33,A,(1.05,.95,.95),.025,parent=h)
        for q in(-1,1):
            snake([(q*.27,-.02,-.02),(q*.42,.03,-.1)],.085,B,.006,taper=[1.2,.15],parent=h); snake([(q*.24,-.02,-.12),(q*.36,.02,-.24)],.08,B,.006,taper=[1.2,.15],parent=h)
            if q==ear: snake([(q*.2,.03,.2),(q*.33,-.02,.4),(q*.42,-.12,.3)],.115,A,.01,taper=[1.15,.95,.25],parent=h)
            else: snake([(q*.19,.03,.18),(q*.27,.03,.5)],.14,A,.01,taper=[1.2,.12],parent=h); snake([(q*.195,-.075,.22),(q*.255,-.03,.41)],.075,'#d98a80',.004,taper=[1.1,.15],parent=h)
        ball(0,-.33,-.07,.185,B,(1.02,1.2,.72),.012,parent=h); ball(0,-.29,-.235,.15,B,(.95,1.2,.45),.008,parent=h)
        ball(0,-.34,-.165,.15,'#6b1f24',(1.02,1.16,.5),0,parent=h,sub=3)
        for k in range(6):
            a=(k-2.5)*.4; tx,ty=.158*math.sin(a),-.34-.175*math.cos(a); L_=.095 if k in(1,4) else .055
            lathe(tx,ty,-.125,[(0,.005),(.027,0),(.016,-L_*.55),(.002,-L_),(0,-L_)],TE,0,parent=h,seg=12)
        for k in range(5):
            a=(k-2)*.4; lathe(.14*math.sin(a),-.32-.165*math.cos(a),-.215,[(0,0),(.022,0),(.012,.03),(.001,.055),(0,.055)],TE,0,parent=h,seg=12)
        ball(0,-.545,.01,.075,BK,(1.25,.8,.85),.003,parent=h,sub=3)
        if patch: ball(patch*.15,-.235,.085,.135,B,(1,.55,1),.006,parent=h,sub=3)
        for q in(-1,1):
            ball(q*.14,-.27,.085,.088,'#ffe14a',(1,.7,1),0,parent=h,sub=3); ball(q*.128,-.335,.078,.036,BK,(1,.6,1.2),0,parent=h,sub=3)
            snake([(q*.05,-.335,.115),(q*.15,-.33,.17),(q*.25,-.25,.225)],.036,BK if A!='#4a4048' else '#2a2226',.004,taper=[1.1,1,.5],parent=h)
        return e
    dog(0,-.55,1.12,0,'#8a5a3c','#d9b48a',0,1,None,1)
    dog(-1.42,.35,1.0,.3,'#5d6470','#b9bec6',.1,0,1,-1)
    dog(1.42,.3,1.0,-.3,'#4a4048','#8d7f88',-.1,-1,None,1)
    for x,y,h in((-2.5,1.7,1.25),(-1.5,2.4,1.5),(2.55,1.6,1.2),(.35,2.7,1.45),(-3.2,2.6,1.6),(3.3,2.5,1.5)): tree(x,y,.0,h,'#3a5a48')
    bush(-2.35,-.35,.1,1.0,'#5a7a40'); bush(2.35,-.4,.1,1.1,'#5a7a40')
    snake([(-.95,-1.25,.13),(-.6,-1.33,.13)],.045,TE,.004); [ball(a,b,.13,.065,TE,sub=3,lump=.003) for a,b in((-.98,-1.3),(-.98,-1.2),(-.57,-1.38),(-.57,-1.28))]
elif which=='thief':
    c=cam((.0,-11,2.4),(-.35,0,.88),98,600,412,1.8); world('#9a86c8',.35); light((4,-5,6),330,2.5,(1,.86,.66),(0,0,.6)); light((-5,-5,3),110,4,(.62,.66,1),(0,0,.8)); light((-1,4,5),350,2,(1,.75,.55),(0,0,1))
    sweep('#6d57a8',z=0,fwd=V((0,-1,0)),back=4.5)
    G='#5fb84a'
    cubes(-1.35,.35,0,[((-.42,0,0),G),((0,.05,0),G),((.42,-.02,0),G),((-.22,0,.33),G),((.2,.02,.33),G)],.36)
    e=person(.62,-.1,0,'#8d57c4',SK[0],'curl',hair='#231a1c',s=1.12,rz=math.radians(-14),mood=9,arms='carry')
    cubes(0,-.44,.42,[((0,0,0),G),((.02,0,.0),G)][:1],.36,parent=e)
    box(-1.35,1.25,0,1.9,.4,.1,'#a5673f',.04,.02); 
    for zz in(.62,1.22): box(-1.35,1.25,zz,2,.42,.1,'#a5673f',.04,.02)
    for xx in(-2.3,-.4): box(xx,1.25,0,.12,.44,1.75,'#94593a',.04,.02)
    for xx,zz,cc in((-1.95,.72,'#dc4a3c'),(-1.55,.72,'#f0a52e'),(-.8,.72,'#dc4a3c'),(-1.85,1.32,'#3f78cf'),(-1.1,1.32,'#f0a52e')): lathe(xx,1.2,zz,[(0,0),(.15,0),(.15,.3),(.13,.33),(0,.33)],cc,.012)
elif which.startswith('s'):
    i=int(which[1]); bg=('#8fd0b0','#ffcf5a','#e98a4e','#7f97d8')[i]; top=('#97d768','#6fbf4b','#d0a04a','#f3f5fa')[i]; tc=('#f59abb','#3f9d5a','#e2703a','#c9d8f0')[i]; roof=('#dc4a3c','#dc4a3c','#dc4a3c','#f3f5fa')[i]
    c=isocam(16,29,(0,0,.42),112,310,480,2.5); world(('#d8f0e4','#fff0c0','#ffd8b8','#c8d4ff')[i],.6); light((5,-2,7),520,3,(1,.93,.82)); light((-4,-6,3),140,4,(.8,.88,1)); light((-2,6,5),150,3,(1,.82,.66))
    sweep(bg,z=-1.6,back=6)
    slab(2.9,top,h=.6)
    hut(.35,.25,1.3,1.05,.7,'#f6dfbe',roof,rot=.04); tree(-.95,.95,0,.98,tc); tree(-.9,-.75,0,.82,tc)
    if i==0:
        for x,y in((.9,-1),(1.1,-.6),(.45,-1.1),(-.3,-1.15)): ball(x,y,.05,.07,R.choice(['#f7f0e0','#f59abb','#ffcf3f']),sub=3)
        for q,z in((-1.05,2.55),(-.5,2.85),(.6,2.65),(1.1,2.9),(.1,2.45)): p=RT*q; snake([(p.x,p.y,z),(p.x+.02,p.y+.02,z-.16)],.05,'#4f93d8',.008,taper=[.4,1.2])
    if i==1:
        p=RT*.85+V((0,0,2.75)); ball(*p,.3,'#ff9a2e')
        for k in range(8): a=k*math.pi/4; d=RT*math.cos(a)+V((0,0,1))*math.sin(a); snake([tuple(p+d*.4),tuple(p+d*.56)],.06,'#ff9a2e',.008)
        cubes(0,0,0,[((-.05,-1.1,0),'#5fb84a'),((.6,-1.12,0),'#8a5230'),((1.12,-.8,0),'#d2281f')],.36)
    if i==2:
        for k in range(13): ball(R.uniform(-1.3,1.3),R.uniform(-1.35,-.6),.05,.08,R.choice(['#e2703a','#c8352e','#f0b02e']),(1.2,.8,.35),rot=(R.uniform(-.5,.5),0,R.uniform(0,3)),sub=3)
        for q,z in((-1.05,2.3),(-.3,2.75),(.75,2.45),(1.15,2.85)): p=RT*q; ball(p.x,p.y,z,.11,R.choice(['#c8352e','#f0b02e']),(1.3,.4,.7),rot=(.4,.6,.8),sub=3)
    if i==3:
        for k in range(17): p=RT*R.uniform(-1.35,1.35)-FW*R.uniform(-1,1.6); ball(p.x,p.y,R.uniform(1.5,3.2),R.uniform(.045,.08),'#ffffff',sub=3)
        ball(.95,-.95,.17,.24,'#ffffff'); ball(.95,-.95,.5,.17,'#ffffff'); 
        q=V((.95,-.95,.5))+FW*.17; snake([tuple(q),tuple(q+FW*.13)],.03,'#ff8a2e',.0,taper=[1,.3])
        for s_ in(-1,1): ball(*(q+RT*s_*.06+V((0,0,.06))-FW*.02),.02,'#17131a',lump=0,sub=3)
if which=='cover':
    from bpy_extras.object_utils import world_to_camera_view as wc
    bpy.context.view_layer.update(); print('LAMPS',[(round(q.x*560),round((1-q.y)*700),c_) for q,c_ in((wc(sc,c,p_),c_) for p_,c_ in LP)])
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.03; sc.cycles.max_bounces=5
sc.view_settings.view_transform='AgX' if False else 'Standard'; sc.view_settings.exposure=float(sys.argv[5]) if len(sys.argv)>5 else -.35
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGB'; sc.render.filepath=out
bpy.ops.render.render(write_still=True)
