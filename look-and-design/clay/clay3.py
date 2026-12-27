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
