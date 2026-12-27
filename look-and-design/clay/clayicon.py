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
# ---------- event cards
WH='#f4efe4'; MT='#6f7c8e'; DK='#4a5363'; GRN='#4fae3f'; RED='#d2281f'; BRN='#8a5230'
BG={'attack':('#c9503c','#7a8f45'),'trouble':('#4d68a8','#6f8f6a'),'gone':('#d9853a','#6b5346'),'fight':('#6d57a8','#a98a6a'),'good':('#7cc4e8','#7fc455'),'depends':('#3f9a9a','#86a85a')}
SZ=(600,470)
KIND={'survivor':'good','patrol':'attack','airstrike':'attack','hunterkiller':'attack','signal':'attack','voices':'trouble','sickness':'trouble','hunger':'trouble','scorched':'gone','poisoned':'gone','traitor':'fight','thief':'fight','blows':'fight','usthem':'fight','believer':'fight','whispers':'fight','clear':'good','bunker':'good','friend':'good','lucky':'good','trader':'good','campask':'good','radio':'good','armoury':'good','strangers':'depends','fallen':'depends'}
kd=KIND.get(which,"good"); bgc,grc=BG[kd]; m=clay(IK,.42,1,.02,k=1.1)
def stage(bg=bgc,gr=grc,ground=True,lens=92,at=(0,0,1.02),cz=1.75,key=520,wld=None,trees=True,fst=1.8,tc='#3a5a48'):
    global C_
    C_=cam((0,-11,cz),at,lens,SZ[0],SZ[1],fst); world(wld or {'attack':'#c98a9a','trouble':'#a9b4e0','gone':'#ffd0a0','fight':'#b8a4e0','good':'#ffffff','depends':'#d0f0ea'}[kd],.6 if kd=='good' else .45)
    light((4.5,-6,6),key,2.5,(1,.9,.76),(0,0,.8)); light((-5,-4,3),150,4,(.66,.76,1),(0,0,.8)); light((-2,5,5),380,2,(1,.75,.58),(0,0,1))
    sweep(bg,z=0,fwd=V((0,-1,0)),back=5.5)
    if ground: ball(0,0,.03,2.6,gr,(1.05,.8,.07),.03)
    if trees:
        for x,y,h in((-2.5,1.9,1.2),(-1.7,2.6,1.4),(2.55,1.8,1.15),(1.75,2.7,1.4),(-3.2,2.8,1.5),(3.3,2.7,1.45)): tree(x,y,0,h,tc)
def glow(o,c,k):
    q=o.data.materials[0].copy(); o.data.materials.clear(); o.data.materials.append(q); n=q.node_tree.nodes['Principled BSDF']; n.inputs['Emission Color'].default_value=lin(c); n.inputs['Emission Strength'].default_value=k; return o
def eye(p,r,lk=(0,-1,-.15),parent=None):
    p=V(p); v=V(lk).normalized(); ball(*p,r,clay('#e9dfc9',.35,.4),lump=.02*r/.3,parent=parent); q=p+v*r*.8; ball(*q,r*.44,clay('#d2281f',.35),lump=.004,parent=parent,sub=3); ball(*(q+v*r*.33),r*.2,clay('#17131a',.3),lump=0,parent=parent,sub=3)
def pt(x,y,z,c,e=20,s=.2):
    d=bpy.data.lights.new('f','POINT'); d.energy=e; d.color=c; d.shadow_soft_size=s; o=bpy.data.objects.new('f',d); col.objects.link(o); o.location=(x,y,z)
def waves(x,y,z,q=1,n=3,c=('#f58ab0','#ff9ac0','#ffb8d4'),r0=.25,dr=.2,rz=0,w=.035,parent=None):
    for j in range(n):
        r_=r0+dr*j; snake([(x+q*r_*math.cos(a)*math.cos(rz),y+r_*math.cos(a)*math.sin(rz),z+r_*math.sin(a)) for a in(-.75,-.38,0,.38,.75)],w,c[j%len(c)],.004,parent=parent)
def cloud(x,y,z,s,c='#ffffff',n=9,parent=None):
    for k in range(n): ball(x+R.uniform(-.55,.55)*s,y+R.uniform(-.12,.12)*s,z+R.uniform(-.12,.2)*s,R.uniform(.2,.34)*s,c,parent=parent,sub=3)
def robot(x,y,s,rz,eyec=None,arm='gun',col_=MT):
    e=empty(x,y,.1,rz,s)
    for q in(-1,1):
        box(q*.2,-.05,0,.24,.38,.13,DK,.04,.01,parent=e); snake([(q*.2,0,.1),(q*.22,.03,.28),(q*.17,0,.46)],.065,m,.006,parent=e)
    box(0,0,.42,.66,.42,.56,col_,.09,.02,parent=e); box(0,-.21,.52,.4,.05,.3,DK,.03,.006,parent=e)
    for k in range(4): box(-.135+.09*k,-.245,.56,.05,.03,.22,('#e8ad2a',IK)[k%2],.012,0,parent=e,tilt=(0,.25))
    snake([(0,0,.95),(0,0,1.1)],.09,m,.004,parent=e); box(0,0,1.06,.58,.42,.42,col_,.08,.02,parent=e)
    eye((-.13,-.2,1.32),.1,parent=e); eye((.14,-.2,1.34),.14,parent=e)
    box(0,-.215,1.1,.34,.04,.08,IK,.015,0,parent=e)
    for k in range(5): box(-.12+.06*k,-.24,1.108,.04,.03,.058,'#e9dfc9',.008,0,parent=e)
    snake([(.18,0,1.46),(.22,0,1.62)],.022,m,.002,parent=e); o=ball(.22,0,1.66,.055,'#ff4a3a',lump=0,parent=e,sub=3); glow(o,'#ff4a3a',3)
    snake([(-.3,-.05,1.3),(-.46,0,1.0),(-.3,-.1,.7)],.035,'#c0322a',.004,parent=e); snake([(.3,.05,1.25),(.45,.05,1.05),(.3,.1,.85)],.03,'#3b6fb8',.004,parent=e)
    for q in(-1,1):
        ball(q*.38,0,.86,.13,DK,parent=e,sub=3)
        if arm=='gun' and q>0:
            snake([(q*.4,0,.84),(q*.52,-.12,.64),(q*.45,-.38,.66)],.065,m,.005,parent=e); snake([(q*.45,-.3,.66),(q*.45,-.8,.72)],.085,DK,.005,parent=e); snake([(q*.45,-.78,.72),(q*.45,-.9,.735)],.1,IK,.002,parent=e)
        else:
            snake([(q*.4,0,.84),(q*.56,-.06,.62),(q*.54,-.18,.42)],.065,m,.005,parent=e)
            for k in(-1,0,1): snake([(q*.54+k*.05,-.18,.42),(q*.54+k*.09,-.25,.32),(q*.54+k*.05,-.26,.22)],.032,DK,.002,parent=e)
    return e
def drone(x,y,z,s,rz=0,tilt=0,bomb=True):
    e=empty(x,y,z,rz,s,tilt); ball(0,0,0,.34,MT,(1.25,1,.6),.015,parent=e); ball(0,0,.12,.2,DK,(1.1,1,.7),.006,parent=e); eye((0,-.3,-.02),.14,(0,-1,-.7),parent=e)
    for a in(-1,1):
        for b in(-1,1):
            snake([(a*.25,b*.18,.03),(a*.62,b*.42,.14)],.045,m,.004,parent=e); lathe(a*.62,b*.42,.12,[(0,0),(.06,0),(.06,.1),(0,.1)],DK,0,parent=e); ball(a*.62,b*.42,.25,.27,'#c9ced6',(1,1,.07),.003,parent=e,sub=3)
    o=ball(.36,-.18,.03,.05,'#ff4a3a',lump=0,parent=e,sub=3); glow(o,'#ff4a3a',3)
    return e
def bombb(x,y,z,s,tilt=.2):
    e=empty(x,y,z,0,s,tilt); lathe(0,0,0,[(0,-.3),(.12,-.24),(.17,-.05),(.14,.16),(.07,.3),(0,.32)],'#39404c',.006,parent=e); snake([(.165*math.cos(a),.165*math.sin(a),-.04) for a in[k*math.pi/4 for k in range(8)]],.022,'#e8ad2a',0,parent=e,cyc=True)
    for q in range(4): a=q*math.pi/2+.4; box(.09*math.cos(a),.09*math.sin(a),.2,.16,.03,.18,'#c0322a',.01,0,rot=a,parent=e)
def boom(x,y,z,s):
    for k in range(16):
        a=k*2.4; q=R.uniform(.1,.42)*s; c=R.choice(['#f2601f','#ffb52e','#ffe07a','#f2601f']); o=ball(x+q*math.cos(a),y+R.uniform(-.1,.1)*s,z+abs(q*math.sin(a))+.05,R.uniform(.12,.24)*s,c,sub=3); glow(o,c,.5)
    for k in range(9): a=.25+k*.33; snake([(x+.4*s*math.cos(a),y,z+.4*s*math.sin(a)),(x+.85*s*math.cos(a),y,z+.85*s*math.sin(a))],.06*s,'#ffb52e',.004,taper=[1.2,.2])
def germ(x,y,z,r,c='#8aa83a',face=True):
    ball(x,y,z,r,c,sub=3)
    for k in range(13):
        zz=1-2*(k+.5)/13; a=k*2.4; q=math.sqrt(1-zz*zz); ball(x+q*math.cos(a)*r*1.28,y+q*math.sin(a)*r*1.28,z+zz*r*1.28,r*.22,'#8d4fae',lump=.002,sub=2)
    if face:
        for q in(-1,1): ball(x+q*r*.32,y-r*.86,z+r*.15,r*.24,'#ffffff',lump=0,sub=3); ball(x+q*r*.3,y-r*1.06,z+r*.13,r*.11,'#17131a',lump=0,sub=2)
        snake([(x-r*.3,y-r*.98,z-r*.25),(x,y-r*1.03,z-r*.36),(x+r*.3,y-r*.98,z-r*.25)],r*.05,'#2f3d12',0)
def sign(s,x,y,z,size,c,par=None):
    e=empty(x,y,z); e.rotation_euler=(math.pi/2,0,0); e.parent=par; num(0,0,0,s,size,c,e)
def pack(x,y,z,s,rz=0,c='#e0762a',parent=None):
    e=empty(x,y,z,rz,s); e.parent=parent; box(0,0,0,.6,.4,.72,c,.14,.02,parent=e); box(0,-.22,.06,.42,.14,.3,'#c9601c',.05,.01,parent=e); box(0,-.05,.55,.62,.44,.22,'#c9601c',.08,.01,parent=e); box(0,-.29,.46,.1,.05,.16,'#ffd45e',.02,0,parent=e); snake([(-.13,0,.76),(0,0,.92),(.13,0,.76)],.035,'#8a4a24',0,parent=e); return e
def tent(x,y,s,rz,c,torn=False):
    e=empty(x,y,.1,rz,s); o=mesh('t',[(-.8,-.7,0),(.8,-.7,0),(-.8,.8,0),(.8,.8,0),(0,-.62,1.15),(0,.75,1.1)],[(0,4,5,2),(1,3,5,4),(2,5,3),(0,2,3,1),(0,1,4)]); r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=.04; fin(o,c,0,0,.05,parent=e)
    o=mesh('d',[(-.34,-.78,0),(.34,-.78,0),(0,-.7,.86),(-.34,-.6,0),(.34,-.6,0),(0,-.55,.86)],[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)]); fin(o,'#3a2a30',0,0,.004,parent=e); snake([(0,-.68,1.1),(0,-.7,1.3)],.035,'#7a4a32',.004,parent=e); return e
def shout(e,z=.915): ball(0,-.265,z,.07,'#5a1f1c',(1.15,.45,1.15),0,parent=e,sub=3); box(0,-.295,z+.025,.09,.02,.03,WH,.008,0,parent=e)
def brows(e,q_=1,c='#241c20'):
    for q in(-1,1): snake([(q*.04,-.285,1.12-.0*q_),(q*.15,-.262,1.12+.05*q_)],.018,c,0,parent=e)
def log_(x,y,z,l,r,rz): snake([(x-l/2*math.cos(rz),y-l/2*math.sin(rz),z),(x+l/2*math.cos(rz),y+l/2*math.sin(rz),z)],r,'#94593a',.02)
def star(x,y,z,r,c):
    pts=[((r if k%2==0 else r*.45)*math.cos(math.pi/2+k*math.pi/5),(r if k%2==0 else r*.45)*math.sin(math.pi/2+k*math.pi/5)) for k in range(10)]; e=empty(x,y,z); e.rotation_euler=(math.pi/2,R.uniform(-.3,.3),0); flat(pts,0,r*.3,c,.004,max(.012,r*.08),e)
def shelf(x,y,w=2):
    box(x,y,0,w-.1,.4,.1,'#a5673f',.04,.02)
    for zz in(.62,1.22): box(x,y,zz,w,.42,.1,'#a5673f',.04,.02)
    for xx in(-w/2+.05,w/2-.05): box(x+xx,y,0,.12,.44,1.75,'#94593a',.04,.02)
def cube(x,y,z,c,s=.32,r=None): box(x,y,z,s,s,s,c,.05,.012,rot=R.uniform(-.25,.25) if r is None else r)
if which=='patrol':
    stage(); robot(0,-.55,1.2,0); robot(-1.35,.35,1.08,.28,arm='claw'); robot(1.35,.35,1.08,-.28)
    for x in(-2.2,2.2): bush(x,-.4,.1,1.1,'#5a7a40')
if which=='airstrike':
    stage(trees=False,at=(0,0,1.12),cz=1.9)
    for x,y,h in((-2.4,1.2,.9),(2.4,1.3,.85)): tree(x,y,0,h,'#3a5a48')
    e=hut(-.95,.25,1.5,1.2,.8,'#f6dfbe','#3f78cf',z=.12,rot=-1.0); e.scale=(.85,)*3
    boom(.95,.0,.12,.85); drone(0,.2,2.2,.95); drone(-1.55,.9,2.35,.62,.2,.1); drone(1.5,.9,2.45,.62,-.2,-.1)
    bombb(.05,-.1,1.55,.85,.12); bombb(-1.0,.0,1.75,.6,-.2); bombb(.95,.0,1.6,.6,.25)
    person(-.05,-1.0,.13,'#c8352e',SK[3],'cap',s=.62,rz=-.3,mood=9,arms='up'); person(1.45,-.95,.12,'#f0a52e',SK[2],'straw',s=.58,rz=.4,mood=9,arms='up')
if which=='hunterkiller':
    stage(at=(0,0,1.1)); e=empty(0,.3,0)
    ball(0,0,1.45,.72,MT,(1.2,1,.8),.04,parent=e); ball(0,.05,1.78,.55,DK,(1.1,1,.55),.02,parent=e); box(0,-.6,1.02,.9,.2,.2,DK,.06,.01,parent=e)
    for k in range(7): lathe(-.33+.11*k,-.72,1.1,[(0,.03),(.045,0),(.02,-.13),(0,-.19)],'#e9dfc9',0,parent=e,seg=12)
    eye((0,-.62,1.5),.36,(0,-1,-.25),parent=e)
    snake([(.42*math.cos(a),-.6,1.5+.42*math.sin(a)) for a in[k*math.pi/4 for k in range(8)]],.06,'#e8ad2a',.004,parent=e,cyc=True)
    for q in(-1,1):
        for (kx,ky,kz),(fx,fy) in(((1.15,-.55,1.75),(1.35,-1.15)),((1.45,.1,1.95),(1.95,-.35)),((1.35,.6,1.95),(1.8,.8))):
            snake([(q*.6,ky*.4,1.4),(q*kx,ky,kz),(q*fx,fy-.3,.12)],.13,m,.012,taper=[1.2,1,.45],parent=e); ball(q*kx,ky,kz,.17,DK,parent=e,sub=3)
        snake([(q*.55,-.3,1.85),(q*.95,-.45,1.7),(q*.7,-.4,1.15)],.05,('#c0322a','#3b6fb8')[q>0],.006,parent=e)
        snake([(q*.32,-.5,2.05),(q*.32,-1.0,2.02)],.1,DK,.004,parent=e); snake([(q*.32,-.98,2.02),(q*.32,-1.08,2.015)],.125,IK,0,parent=e)
    snake([(0,.1,2.05),(0,.1,2.35)],.035,m,0,parent=e); o=ball(0,.1,2.4,.08,'#ff4a3a',lump=0,parent=e); glow(o,'#ff4a3a',3)
    person(-.95,-1.45,.1,'#c8352e',SK[3],'cap',s=.5,rz=math.pi-.6,arms='up'); person(.9,-1.5,.1,'#2f8f7a',SK[1],'bun',hair='#cfc9c4',s=.5,rz=math.pi+.6,arms='up')
if which=='signal':
    stage(bg='#a8413a')
    box(0,-.55,.1,.95,.5,.62,'#e0a020',.1,.02); box(0,-.81,.2,.38,.04,.38,'#3a2a30',.03,.004); [snake([(-.15,-.84,.27+k*.08),(.15,-.84,.27+k*.08)],.015,'#8a8078',0) for k in range(4)]
    for x in(-.33,.33): ball(x,-.81,.55,.075,RED,(1,.5,1),0,sub=3); ball(x,-.81,.3,.05,WH,(1,.5,1),0,sub=3)
    snake([(.32,-.55,.7),(.42,-.55,1.75)],.03,'#c9ced6',.002); o=ball(.42,-.55,1.82,.1,'#ff4a3a',lump=0); glow(o,'#ff4a3a',4)
    for q in(-1,1): waves(.42,-.55,1.82,q,3,('#ffe07a','#ffc94a','#ffb52e'))
    for x,y,s,rz in((-1.5,.6,1.05,.45),(1.65,.65,1.05,-.45),(-.45,1.6,1.1,.1)): robot(x,y,s,rz,arm='claw')
    for x,y,h in((-1.0,-.05,.75),(-2.05,-.1,.85),(1.15,.05,.72),(2.1,-.05,.85),(-.1,.8,.7)): tree(x,y,.05,h,'#3a5a48')
if which=='voices':
    stage(bg='#3f5792',gr='#5a7a68',key=360,tc='#34566a')
    snake([(.95,.5,0),(.95,.5,1.75)],.09,'#7a4a32',.015); snake([(.95,.4,.4),(1.12,.35,.8),(.8,.4,1.2),(.95,.4,1.7)],.035,IK,.004)
    for q in(-1,1):
        e=aim((.95+q*.12,.4,1.85),(q*.9,-.75,.05)); lathe(0,0,0,[(0,0),(.09,0),(.11,.15),(.18,.35),(.34,.55),(.38,.58),(.34,.565),(.14,.36),(0,.3)],'#e0a020',.008,parent=e); ball(0,0,.38,.07,RED,parent=e,sub=3)
    eye((.95,.2,2.12),.17,(-.3,-1,-.3)); ball(.95,.42,2.1,.22,m)
    waves(.4,.0,1.8,-1,3,r0=.2,dr=.17)
    gm=clay('#cfe0f4',.6,.3)
    for x,y,s,mo in((-.25,.9,.95,1),(-1.35,.85,1.05,1),(-2.0,1.4,.9,1)):
        e=person(x,y,.35,'#cfe0f4','#dfeaf7','curl',hair='#bcd0ea',s=s,rz=.25,arms='carry' if x>-1 else 'hold')
        for o in e.children: 
            if o.data and o.data.materials and o.location.z<.3 and o.location.z>=0 and abs(o.location.x)>.1: o.hide_render=True
        cloud(x,y-.05,.32,.75,'#dfeaf7',9)
    e=person(-.35,-.95,.12,'#c8352e',SK[2],'curl',hair='#4a2a1c',s=.95,rz=math.pi-.75,arms=('hold','down'))
if which=='sickness':
    stage(trees=False,gr='#8fa27a',at=(0,0,.95))
    SG='#b9cf8a'
    for x,rz,c,h,hc,bl in((-.95,.12,'#c8352e','curl','#5a3524','#e8ad2a'),(.95,-.12,'#3f78cf','bun','#b5532a','#e2685f')):
        box(x,.35,.1,1.25,1.5,.3,'#8a5230',.06,.02); box(x,1.1,.1,1.3,.14,1.05,'#8a5230',.06,.02); box(x,.35,.38,1.15,1.4,.18,WH,.08,.02)
        e=person(x,.72,.2,c,SG,h,hair=hc,s=1.0,rz=rz,mood=-1); ball(x,.98,1.05,.42,WH,(1.15,.4,.75),.03)
        box(x,-.05,.45,1.28,.95,.3,bl,.12,.05,tilt=(-.12,0)); ball(x,.32,.62,.5,bl,(1.15,.5,.5),.04)
        for q in(-1,1): ball(q*.17,-.235,.965,.06,'#e2685f',(1,.35,.7),0,parent=e,sub=3)
        if x<0: snake([(.06,-.29,.92),(.3,-.42,.99)],.026,WH,0,parent=e); ball(.31,-.42,.995,.04,RED,lump=0,parent=e,sub=3)
        else: box(0,-.16,1.2,.44,.3,.12,'#8fd0e8',.05,.01,parent=e)
    for x,y,z,r in((0,.2,1.75,.24),(-1.75,.3,1.75,.17),(1.8,.3,1.7,.2),(-.62,.6,2.2,.13),(.75,.6,2.15,.15),(0,-.85,.42,.13)): germ(x,y,z,r)
    cube(0,-.9,.0,RED,.01)
if which=='hunger':
    stage(trees=False,gr='#a98a6a'); shelf(-.95,.9,2.1); cube(-1.45,.85,.72,GRN,.34); cube(-1.02,.85,.72,GRN,.34)
    for p in([(-.25,.85,1.32),(-.05,.85,1.5),(-.05,.85,1.72)],): 
        for a in range(6): d=a*math.pi/3; snake([(-.3,.72,1.6),(-.3+.26*math.cos(d),.72,1.6+.26*math.sin(d))],.009,WH,0)
        for r_ in(.1,.19): snake([(-.3+r_*math.cos(k*math.pi/3),.715,1.6+r_*math.sin(k*math.pi/3)) for k in range(6)],.008,WH,0,cyc=True)
    for x,y,c,sk,h,hc,s,rz,mo in((.65,-.05,'#f0a52e',SK[2],'straw','#8a4a24',1.12,-.1,-1),(1.6,.35,'#8d57c4',SK[1],'curl','#231a1c',.98,-.3,-1)):
        e=person(x,y,.1,c,sk,h,hair=hc,s=s,rz=rz,mood=mo,arms='carry'); lathe(0,-.42,.46,[(0,0),(.1,0),(.2,.1),(.24,.2),(.21,.2),(.15,.1),(0,.06)],'#3f78cf',.006,parent=e)
    for x,y,rz in((-.45,-.75,1.2),(-1.3,-.6,.3)): lathe(x,y,.24,[(0,-.16),(.15,-.16),(.15,.16),(.13,.16),(.13,-.1),(0,-.1)],'#c9ced6',.006,rot=(1.57,0,rz))
    e=empty(-.15,-1.05,.1,.4,1.3); ball(0,0,.1,.12,'#8d8791',(1.4,1,.9),.005,parent=e,sub=3); ball(.18,0,.12,.08,'#8d8791',parent=e,sub=3); snake([(-.15,0,.08),(-.35,.08,.05),(-.45,0,.08)],.014,'#d98a80',0,parent=e); [ball(.17,q*.06,.2,.045,'#d98a80',lump=0,parent=e,sub=3) for q in(-1,1)]
if which=='scorched':
    stage(gr='#3a2f30',trees=False,key=420); 
    def fl(x,y,s): 
        for r,h,c,dy in((.17,.62,'#f2601f',0),(.115,.42,'#ffb52e',-.09),(.06,.22,'#fff0a0',-.16)): glow(lathe(x,y+dy*s,.08,[(0,0),(r*s,.04*s),(r*1.05*s,.16*s),(r*.5*s,h*.65*s),(0,h*s)],c,.03),c,.6)
    for x,y,h in((-1.55,.6,1.7),(1.65,.9,1.9),(-.55,1.7,1.6),(.75,2.2,1.9),(-2.4,1.8,1.9),(2.6,2.2,2)):
        snake([(x,y,0),(x+.05,y,h*.5),(x-.04,y,h)],.13,'#2e2628',.03,taper=[1.4,1,.3])
        for q,z in((-1,.5),(1,.62),(-1,.78)): snake([(x,y,h*z),(x+q*.3,y-.05,h*z+.25),(x+q*.38,y-.05,h*z+.45)],.05,'#2e2628',.01,taper=[1.2,.8,.3])
    for x,y,s in((-1.3,.1,1.9),(-1.95,.4,1.5),(1.35,.3,2.1),(2.0,.2,1.5),(-.35,.95,2.2),(.45,1.2,2.5),(-.8,-.5,1.0),(1.0,-.75,1.0),(1.75,-.7,.7),(-1.9,-.75,.8)): fl(x,y,s)
    pt(0,-.3,.8,(1,.5,.15),70); drone(0,-.1,1.95,1.05)
    snake([(0,-.35,1.7),(0,-.4,1.5)],.08,IK,0); 
    for r_,c,y in((.13,'#f2601f',-.42),(.085,'#ffb52e',-.55),(.04,'#fff0a0',-.64)): glow(snake([(0,y,1.46),(.03,y,1.0),(-.02,y,.55),(.02,y,.2)],r_,c,.02,taper=[.5,1,1.7,2.6]),c,.6)
    for k in range(14): x,y=R.uniform(-1.9,1.9),R.uniform(-1.4,-.3); ball(x,y,.1,R.uniform(.05,.11),'#241c20',sub=3)
if which=='poisoned':
    stage(gr='#7a5a44',trees=False,bg='#c98a3a')
    for x,y,h in((-2.4,2.2,1.1),(2.5,2.3,1.1)): tree(x,y,0,h,'#8a7a3a')
    for k in range(4):
        y=1.0-k*.55; snake([(-2.1,y,.12),(0,y+.03,.15),(2.1,y,.12)],.14,'#5e4030',.03)
        for j in range(8):
            x=-1.85+j*.53
            if abs(x-1.15)<.55 and k in(1,2,3): continue
            z=.26; d=R.choice([-1,1]); c=R.choice(['#9a8a3a','#8a6a8e','#7a7a34']); snake([(x,y,z),(x+.02,y,z+.28),(x+d*.16,y-.03,z+.34),(x+d*.24,y-.05,z+.16)],.035,c,.004,taper=[1,1,1,.7]); ball(x+d*.25,y-.05,z+.12,.075,'#8d4fae',(1,1,1.2),sub=3)
            for q in(-1,1): snake([(x,y,z+.02),(x+q*.14,y-.05,z+.1),(x+q*.22,y-.07,z)],.035,c,.003,taper=[1,1,.4])
    e=empty(1.15,-.35,.12,-.15,1.25); e.rotation_euler=(0,.16,-.15)
    lathe(0,0,0,[(0,0),(.36,0),(.37,.05),(.36,.3),(.37,.33),(.36,.6),(.37,.86),(.34,.9),(0,.88)],'#e8ad2a',.012,parent=e)
    for z in(.06,.34,.62,.86): snake([(.375*math.cos(a),.375*math.sin(a),z) for a in[k*math.pi/4 for k in range(8)]],.028,'#b8831a',0,parent=e,cyc=True)
    ball(0,-.36,.52,.15,WH,(1,.4,.95),0,parent=e); box(0,-.38,.3,.15,.07,.13,WH,.03,0,parent=e)
    for q in(-1,1): ball(q*.055,-.42,.52,.042,IK,(1,.5,1.15),0,parent=e,sub=3); box(q*.03,-.42,.3,.012,.02,.09,IK,.003,0,parent=e)
    GO='#9be03a'
    for x,y,z,r in((.95,-.95,.14,.32),(1.3,-1.1,.13,.36),(.62,-1.1,.12,.22),(1.7,-1.0,.12,.2)): glow(ball(x,y,z,r,GO,(1.2,1,.18),.01),GO,.25)
    snake([(1.0,-.6,1.2),(.85,-.82,1.1),(.85,-.86,.6),(.88,-.9,.16)],.08,GO,.01,taper=[1.2,1,.8,1.3])
    drone(-.75,.2,1.95,.95,.15)
    for k in range(34): u=R.random(); ball(-.75+R.gauss(0,.22)*(.4+u*1.6),-.05+R.uniform(-.2,.2),1.65-u*1.1,R.uniform(.025,.055),GO,lump=0,sub=2)
def up(k,x,y,z,s,ry=0,bd=0):
    old=set(bpy.data.objects); weapon(k,0,0,0,s); g=empty(x,y,z); g.rotation_euler=(math.pi/2,0,0); g2=empty(0,0,0); g2.parent=g; g2.rotation_euler=(0,0,ry)
    for o in set(bpy.data.objects)-old:
        if o.parent is None and o not in(g,g2): o.parent=g2
        if not bd and o.type=='MESH' and o.parent and o.parent.parent==g2: o.hide_render=True
    if not bd:
        for E_ in g2.children:
            for o in E_.children:
                if o.type=='MESH': o.hide_render=True
    return g
def bubble(x,y,z,s,q,c=WH,ic=None):
    ball(x,y,z,.3*s,c,(1.35,.35,1),.01,sub=4); snake([(x+q*.15*s,y,z-.2*s),(x+q*.36*s,y-.02,z-.45*s)],.09*s,c,0,taper=[1.2,.15])
if which=='traitor':
    stage(bg='#4a3a80',key=330,tc='#3a3f68',gr='#8a7a78')
    e=person(-.5,-.55,.12,'#7a5a3a',SK[0],'scarf',hair='#4a2a1c',s=1.25,rz=.75,arms=('hold','down')); brows(e)
    # phone wired to the AI
    box(-.32,-.31,.64,.11,.08,.3,'#241c20',.035,.004,parent=e); snake([(-.32,-.3,.64),(-.42,-.35,.35),(-.2,-.5,.12)],.022,IK,.002,parent=e)
    snake([(-.35,-1.1,.16),(.35,-1.15,.13),(.6,-.6,.14),(1.05,.0,.4)],.045,IK,.004)
    ball(1.25,.45,1.25,.68,m,lump=.05)
    for k in range(34):
        ax=V((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized(); u=ax.orthogonal().normalized(); w=ax.cross(u); a0=R.uniform(0,6); snake([tuple(V((1.25,.45,1.25))+(u*math.cos(a0+j*.5)+w*math.sin(a0+j*.5))*.71) for j in range(8)],.055,{4:'#c0322a',11:'#3b6fb8',18:'#e0a020',25:'#c0322a'}.get(k,m),.008)
    eye((.92,-.17,1.38),.23,(-.6,-.9,-.05)); eye((1.42,-.22,1.42),.31,(-.75,-.9,-.05))
    for q in(-.4,0,.4): snake([(1.25+q,.4,.75),(1.25+q*2,.1,.35),(1.25+q*2.4,-.2,.1)],.07,m,.006,taper=[1.2,1,.5])
    waves(-.1,-1.0,1.15,1,3,r0=.18,dr=.16)
    lathe(-1.75,.1,.1,[(0,0),(.3,0),(.32,.5),(.3,.55),(0,.55)],'#8a5230',.02)
if which=='thief':
    stage(trees=False); shelf(-1.0,1.0,2.1); cube(-1.6,.95,.72,GRN,.32); cube(-1.45,.95,1.32,RED,.32)
    for x,c in((-.5,'#f0a52e'),(-.85,'#3f78cf')): lathe(x,.95,1.32,[(0,0),(.15,0),(.15,.3),(.13,.33),(0,.33)],c,.012)
    e=person(.62,-.3,.1,'#3a3450',SK[3],'curl',hair='#231a1c',s=1.3,rz=.3,mood=1,arms='carry')
    lathe(0,0,1.0,[(0,0),(.27,0),(.302,.05),(.3,.12),(.27,.16),(0,.16)],'#241c20',.004,parent=e)
    for q in(-1,1): ball(q*.105,-.285,1.085,.05,'#ffffff',(1,.5,.9),0,parent=e,sub=3); ball(q*.105+.02,-.312,1.085,.024,'#17131a',(1,.5,1),0,parent=e,sub=3)
    for x,z,c in((-.13,.42,GRN),(.13,.42,RED),(0,.65,BRN)): box(x,-.4,z,.24,.24,.24,c,.04,.008,rot=R.uniform(-.2,.2),parent=e)
    for x,y in((-.25,-.55),(-.75,-.2),(-1.2,.1)): 
        for q in(0,1): ball(x+q*.12,y-.12*q,.115,.075,'#7a5f48',(1.5,.8,.2),0,sub=3)
if which=='blows':
    stage()
    for x,c,sk,h,hc,q in((-.72,'#c8352e',SK[3],'cap','#4a2a1c',1),(.72,'#f4c542',SK[1],'hard','#231a1c',-1)):
        e=person(x,-.45,.12,c,sk,h,hair=hc,s=1.28,rz=q*.75,mood=9,arms=('up','hold') if q>0 else ('hold','up')); shout(e); brows(e)
    cloud(0,-.75,.2,.7,'#d8c0a0',12)
    for x,z,r,c in((0,1.75,.24,'#ffd84a'),(-.28,2.1,.12,'#ff8a3a'),(.33,2.08,.14,'#ff8a3a'),(0,1.32,.1,'#ffffff')): star(x,-.5,z,r,c)
    up('handgun',.1,-1.3,.42,.5,.12)
if which=='usthem':
    stage(trees=False)
    for x,y,z,c in((-1.3,-.75,.1,GRN),(-.95,-.8,.1,RED),(-.62,-.72,.1,GRN),(-1.12,-.75,.42,BRN),(-.78,-.76,.42,GRN),(-.95,-.75,.74,GRN)): cube(x,y,z,c,.31)
    for x,y,c,sk,h,hc,rz in((-1.6,.15,'#2f8f7a',SK[1],'bun','#cfc9c4',.55),(-.75,.25,'#c8352e',SK[3],'cap','#4a2a1c',.6)): brows(person(x,y,.1,c,sk,h,hair=hc,s=1.12,rz=rz,mood=-1))
    for x,y,c,sk,h,hc,rz,a in((.62,-.55,'#a89a80',SK[0],'curl','#b5532a',-.6,('hold','down')),(1.3,-.35,'#94a0a8',SK[2],'bun','#231a1c',-.6,('hold','down')),(1.0,.55,'#8f8a9a',SK[1],'curl','#231a1c',-.5,('up','down')),(1.85,.35,'#a08a78',SK[3],'curl','#8a4a24',-.55,('up','down'))): 
        e=person(x,y,.1,c,sk,h,hair=hc,s=1.0,rz=rz,mood=-1,arms=a); brows(e)
if which=='believer':
    stage(bg='#4f3f8c',key=330,trees=False)
    box(0,1.0,.1,1.75,.7,.35,'#6b6478',.06,.03); box(0,.95,.45,1.75,.45,1.6,IK,.1,.03); g=glow(box(0,.72,.58,1.46,.06,1.33,'#3fb0a8',.05,.004),'#3fd0c0',.45)
    eye((-.33,.66,1.55),.22,(0,-1,-.45)); eye((.32,.66,1.57),.3,(0,-1,-.45)); snake([(-.3,.66,1.16),(0,.66,1.1),(.3,.66,1.18)],.03,IK,0)
    for q in(-1,1):
        for k in range(4): snake([(q*.75,.95,.6+k*.28),(q*(1.1+.1*k),.7,.7+k*.33),(q*(1.35+.22*k),.6,.2)],.05,(m,'#c0322a',m,'#3b6fb8')[k],.006)
        for x,y,h in((1.15,-.15,.42),(1.55,.15,.6),(.8,.35,.3)): 
            lathe(q*x,y,.08,[(0,0),(.1,0),(.095,h),(0,h)],WH,.008); glow(ball(q*x,y,.16+h,.055,'#ffb52e',(1,1,1.7),0,sub=3),'#ffb52e',2)
    pt(0,-.1,1.0,(.4,1,.9),22)
    person(0,-.95,-.1,'#d9a566',SK[2],'curl',hair='#3a231a',s=.82,rz=math.pi,arms='up')
if which=='whispers':
    stage()
    a=person(-.95,-.45,.12,'#e2685f',SK[3],'bun',hair='#b5532a',s=1.22,rz=.95,arms=('down','hold')); b=person(-.12,-.45,.12,'#3f78cf',SK[1],'curl',hair='#231a1c',s=1.22,rz=.15,mood=9)
    e=person(1.05,-.2,.12,'#f0a52e',SK[2],'straw',s=1.2,rz=-.55,mood=-1); brows(e)
    for x,z,s,q in((-1.35,1.98,.85,1),(-.1,2.1,.85,1),(1.35,2.05,.8,-1)): bubble(x,-.2,z,s,q)
    eye((-1.35,-.3,1.98),.12); 
    e_=empty(-.1,-.34,2.1); lathe(0,0,-.13,[(0,0),(.07,0),(.09,.03),(.075,.17),(.08,.2),(0,.2)],GRN,0,parent=e_,seg=20)
    ball(1.35,-.32,2.07,.095,IK,(1,.5,1),0,sub=3); [ball(1.35+q*.035,-.375,2.08,.026,'#ffffff',lump=0,sub=2) for q in(-1,1)]; box(1.35,-.33,1.95,.08,.05,.05,IK,.01,0)
if which=='clear':
    stage(trees=False,bg='#6fbdea')
    glow(ball(-1.3,1.2,2.15,.4,'#ffb52e'),'#ffb52e',.4)
    for k in range(10): a=k*math.pi/5; snake([(-1.3+.52*math.cos(a),1.2,2.15+.52*math.sin(a)),(-1.3+.74*math.cos(a),1.2,2.15+.74*math.sin(a))],.06,'#ffb52e',.006)
    for k,c in enumerate(('#d2281f','#f2801f','#ffd23a','#4fb84f','#3b7fd0','#8d57c4')): r=2.15-k*.13; snake([(.55+r*math.cos(a),2.2,.0+r*math.sin(a)) for a in[j*math.pi/8 for j in range(9)]],.072,c,.008)
    cloud(1.55,1.3,2.25,.8); cloud(-.1,1.9,2.55,.6)
    for x,y,c,sk,h,hc,rz in((-1.25,-.2,'#c8352e',SK[3],'cap','#4a2a1c',.2),(-.42,-.5,'#2f8f7a',SK[1],'bun','#cfc9c4',.08),(.42,-.5,'#f0b02e',SK[0],'jester','#4a2a1c',-.08),(1.25,-.2,'#f0a52e',SK[2],'straw','#8a4a24',-.2)): person(x,y,.12,c,sk,h,hair=hc,s=1.02,rz=rz,arms='up',mood=9)
    for k in range(12): ball(R.uniform(-2,2),R.uniform(-1.6,-1.0),.13,.05,R.choice(['#ffffff','#ffd84a','#f59abb']),sub=3)
if which=='bunker':
    stage(); ball(0,.9,.1,1.45,'#6fae4c',(1.45,.8,1.05),.06)
    lathe(0,-.22,.86,[(0,-.1),(.78,-.1),(.8,.06),(.72,.16),(0,.16)],'#9aa0a8',.02,rot=(1.571,0,0)); glow(lathe(0,-.4,.86,[(0,0),(.6,0),(.6,.05),(0,.05)],'#ffcf6a',.004,rot=(1.571,0,0)),'#ffc04a',.35)
    # round door, swung open
    d=empty(1.02,-.62,.86,.95); lathe(0,0,0,[(0,-.1),(.66,-.1),(.7,0),(.66,.1),(0,.1)],'#6f7c8e',.015,rot=(1.571,0,0),parent=d); snake([(.3*math.cos(a),-.17,.3*math.sin(a)) for a in[k*math.pi/4 for k in range(8)]],.045,'#c0322a',.003,parent=d,cyc=True)
    for a in(0,2.09,4.19): snake([(0,-.17,0),(.3*math.cos(a+.5),-.17,.3*math.sin(a+.5))],.035,'#c0322a',0,parent=d)
    for k in range(6): a=k*math.pi/3; ball(.55*math.cos(a),-.12,.55*math.sin(a),.05,DK,parent=d,sub=3)
    for x,z,c in((-.3,.42,GRN),(.02,.42,GRN),(.32,.42,RED),(-.16,.74,BRN),(.16,.74,GRN)): cube(x,-.52,z,c,.29)
    box(0,-.62,.1,1.15,.5,.32,'#9aa0a8',.05,.02); pt(0,-.75,1.15,(1,.8,.4),18)
    person(-1.1,-.95,.12,'#c8352e',SK[3],'cap',s=1.0,rz=math.pi-.95,arms='up')
    for x,y in((-1.5,.3),(1.75,.2),(-.75,1.0)): bush(x,y,.5 if abs(x)<1.6 else .15,1.2,'#5fb84a')
if which=='friend':
    stage(tc='#3f9d5a')
    for q in(-1,1):
        box(q*1.0,.55,.05,.24,.24,1.95,'#8a5230',.06,.03)
        for k in range(4): x=q*(1.35+k*.36); lathe(x,.6,.05,[(0,0),(.18,0),(.175,.8),(.14,1.15),(.03,1.38),(0,1.39)],R.choice(['#a5673f','#94593a','#b2744a']),.03)
    box(0,.55,1.95,2.5,.28,.26,'#8a5230',.07,.03)
    e=person(0,-.45,.12,'#e2685f',SK[2],'curl',hair='#3a231a',s=1.32,rz=.1,arms=('down','up')); 
    box(0,.3,.3,.52,.28,.6,'#3f9d8a',.1,.02,parent=e); snake([(-.33,.3,.93),(.33,.3,.93)],.11,'#e8ad2a',.01,parent=e)
    for q in(-1,1): snake([(q*.14,-.12,.8),(q*.2,-.25,.55),(q*.24,-.1,.36)],.03,'#2f7a6a',0,parent=e)
    person(-1.3,-.55,.12,'#c8352e',SK[3],'cap',s=.95,rz=.85,arms=('up','down'),mood=9); person(1.3,-.55,.12,'#2f8f7a',SK[1],'bun',hair='#cfc9c4',s=.95,rz=-.85,arms=('down','up'),mood=9)
if which=='lucky':
    stage(tc='#3f9d5a'); pack(-.95,-.3,.1,1.35,.25)
    c1=V((.75,-.1,1.35)); snake([(.6,-.05,.1),(.85,-.02,.6),tuple(c1)],.07,'#2f8a3a',.01)
    for k in range(4):
        a=math.pi/4+k*math.pi/2; g=empty(*c1); g.rotation_euler=(0,-a+math.pi/2,0)
        for q in(-1,1): ball(q*.19,0,.5,.27,'#4fb84f',(1,.38,1),.012,parent=g)
        o=mesh('lf',[(-.42,-.08,.42),(.42,-.08,.42),(0,-.08,.02),(-.42,.08,.42),(.42,.08,.42),(0,.08,.02)],[(2,1,0),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)]); r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=.03; fin(o,'#4fb84f',0,0,.01,parent=g)
        snake([(0,-.11,.08),(0,-.12,.55)],.022,'#a6e07a',0,parent=g)
    ball(*(c1+V((0,-.08,0))),.08,'#2f8a3a')
    for x,z,r in((1.65,2.15,.12),(-.25,2.15,.14),(-1.7,1.75,.1),(1.75,.75,.09)): star(x,-.3,z,r,'#ffd84a')
    cube(-.25,-.95,.1,GRN,.26); cube(-1.65,-.9,.1,RED,.26)
if which=='trader':
    stage(trees=False)
    box(0,-.5,.1,2.4,.6,.62,'#a5673f',.06,.03); box(0,-.5,.72,2.6,.75,.1,'#c98a4e',.04,.02)
    for q in(-1,1): snake([(q*1.2,-.35,.1),(q*1.2,-.35,2.1)],.055,'#8a5230',.008)
    for k in range(8): x=-1.23+k*.352; box(x,-.45,1.98,.352,.95,.14,('#d2281f',WH)[k%2],.05,.008,tilt=(.28,0)); ball(x,-.93,1.93,.176,('#d2281f',WH)[k%2],(1,.35,.9),.005,sub=3)
    e=person(0,.15,.12,'#2f6f8a',SK[1],'curl',hair='#5a3a2a',s=1.32,rz=0,arms='up',mood=0)
    ball(0,-.265,.9,.1,'#5a3a2a',(1.5,.5,.55),0,parent=e,sub=3)
    for x,c in((-.95,GRN),(-.62,GRN),(.0,RED),(.62,BRN),(.95,BRN)): cube(x,-.62,.82,c,.27)
    lathe(-1.75,-.2,.1,[(0,0),(.27,0),(.33,.3),(.27,.6),(0,.6)],'#8a5230',.02); lathe(1.8,-.2,.1,[(0,0),(.3,0),(.34,.25),(.2,.5),(.1,.56),(0,.6)],'#d9b98a',.03)
if which=='campask':
    stage(tc='#3f9d5a'); tent(1.4,.9,1.35,-.35,'#e8ad2a')
    for x,y,c,sk,h,hc,rz,a in((-.6,-.4,'#94a0a8',SK[0],'curl','#b5532a',.35,('carry','carry')),(.3,-.55,'#a87a9a',SK[1],'bun','#231a1c',.1,('hold','hold'))):
        e=person(x,y,.12,c,sk,h,hair=hc,s=1.2,rz=rz,arms=a,mood=-1)
        if a[0]=='carry': lathe(0,-.42,.46,[(0,0),(.1,0),(.2,.1),(.24,.2),(.21,.2),(.15,.1),(0,.06)],'#3f78cf',.006,parent=e)
    snake([(-1.4,.05,.1),(-1.4,.05,1.8)],.05,'#8a5230',.008); box(-1.35,-.05,1.65,1.15,.08,.55,'#d9a566',.04,.008); sign('HELP',-1.35,-.14,1.92,.36,'#c0322a')
    fire(1.25,-1.0,.12,.75)
if which=='radio':
    stage(bg='#6fbdea',tc='#3f9d5a'); box(-.45,.0,.05,2.5,.9,.42,'#a5673f',.06,.03)
    box(-.55,0,.47,1.75,.55,1.05,'#c0322a',.14,.02); lathe(-.98,-.28,1.0,[(0,0),(.34,0),(.36,.04),(.3,.08),(0,.06)],'#3a2a30',.004,rot=(1.571,0,0))
    for r_ in(.1,.2,.29): snake([(-.98+r_*math.cos(k*math.pi/4),-.36,1.0+r_*math.sin(k*math.pi/4)) for k in range(8)],.018,'#c9a86a',0,cyc=True)
    glow(box(-.12,-.28,1.12,.72,.05,.24,'#ffe07a',.03,.003),'#ffd45e',.4); snake([(-.05,-.32,1.15),(-.05,-.32,1.33)],.016,RED,0); [snake([(-.4+k*.11,-.315,1.16),(-.4+k*.11,-.315,1.22)],.009,IK,0) for k in range(6)]
    for x in(-.35,-.02): ball(x,-.29,.82,.11,WH,(1,.5,1),.004,sub=3); snake([(x,-.35,.82),(x+.04,-.35,.9)],.014,IK,0)
    snake([(-.95,.1,1.5),(-1.15,.1,2.0)],.028,'#c9ced6',0); ball(-1.15,.1,2.03,.055,'#c9ced6'); waves(-1.15,.1,2.0,1,3,('#ffffff','#fff0b0','#ffe07a'),r0=.18,dr=.16); waves(-1.15,.1,2.0,-1,3,('#ffffff','#fff0b0','#ffe07a'),r0=.18,dr=.16)
    e=person(1.15,-.45,.12,'#3f9d8a',SK[2],'curl',hair='#4a2a1c',s=1.28,rz=-.5,arms=('hold','up'),mood=9)
    snake([(-.3,0,1.05),(-.24,.02,1.36),(0,.02,1.45),(.24,.02,1.36),(.3,0,1.05)],.035,IK,.002,parent=e); [ball(q*.31,-.01,1.03,.1,'#e8ad2a',(.6,1,1.15),.003,parent=e,sub=3) for q in(-1,1)]
if which=='armoury':
    stage(trees=False,bg='#8fcf9a',ground=False,gr=None); box(0,-.3,-.1,6.5,5,.16,'#c98a4e',.03,.02)
    box(0,1.35,.05,4.6,.12,2.6,'#e6cfa0',.03,.03); box(.55,1.2,.45,2.55,.14,1.65,'#3f352f',.05,.02)
    for z in(.42,2.08): box(.55,1.12,z,2.75,.18,.12,'#8a5230',.04,.015)
    for x in(-.77,1.87): box(x,1.12,.42,.12,.18,1.78,'#8a5230',.04,.015)
    up('m15',.85,1.02,1.42,.68,.0)
    # bookcase swung aside
    g=empty(-1.55,.62,.05,.55); 
    box(0,0,0,1.1,.4,2.1,'#7a4a32',.05,.02,parent=g)
    for r_ in range(3):
        box(0,-.17,.12+r_*.66,.95,.1,.56,'#4a2a20',.02,.005,parent=g)
        for k in range(6): box(-.37+k*.145,-.24,.13+r_*.66,.12,.16,R.uniform(.34,.48),R.choice(['#d2281f','#3b6fb8','#e0a020','#2f8f7a','#8d57c4',WH]),.02,.004,rot=0,parent=g)
    e=person(-.35,-.75,.02,'#c8352e',SK[3],'cap',s=.85,rz=math.pi+.5,arms='up'); 
    box(1.25,-.5,.0,.95,.5,.36,'#5c6b4a',.04,.015,rot=-.1); star(1.22,-.78,.2,.1,WH)
if which=='strangers':
    stage(bg='#2f7a80',key=340,tc='#2a5a58')
    for q in(-1,1):
        box(q*1.12,.2,.05,.28,.28,2.0,'#8a5230',.06,.03)
        for k in range(4): x=q*(1.47+k*.36); lathe(x,.25,.05,[(0,0),(.18,0),(.175,.95),(.14,1.35),(.03,1.6),(0,1.61)],R.choice(['#a5673f','#94593a','#b2744a']),.03)
        g=empty(q*1.0,.05,.12,-q*1.0); 
        for k in range(3): box(-q*(.16+k*.3),0,0,.28,.1,1.35-.0*k,R.choice(['#a5673f','#b2744a']),.04,.02,parent=g)
        for z in(.3,.95): box(-q*.46,-.07,z,.88,.06,.13,'#7a4a32',.03,.01,parent=g)
        lathe(q*1.12,.2,2.05,[(0,0),(.13,0),(.14,.22),(.08,.3),(0,.32)],'#ffcf6a',.005); pt(q*1.12,-.15,2.2,(1,.75,.35),14)
    SH='#20343c'
    for x,y,s,h in((0,.55,1.25,'straw'),(-.58,.85,1.12,'scarf'),(.58,.85,1.15,'curl'),(-.05,1.45,1.35,'cap')):
        e=person(x,y,.1,SH,SH,h,hair=SH,s=s,rz=0)
        for o in e.children:
            if o.type=='MESH': o.data.materials.clear(); o.data.materials.append(clay(SH))
        for q in(-1,1): glow(ball(q*.1,-.29,1.075,.05,'#fff6d8',(1,.5,1.1),0,parent=e,sub=3),'#fff6d8',.9)
    person(-.85,-1.15,.12,'#f0a52e',SK[2],'straw',hair='#8a4a24',s=.95,rz=math.pi-.5,arms=('down','up')); person(.85,-1.15,.12,'#2f8f7a',SK[1],'bun',hair='#cfc9c4',s=.95,rz=math.pi+.5)
if which=='fallen':
    stage(bg='#4a9298',gr='#8a8468',tc='#4a6a5a')
    e=hut(-1.05,.75,1.5,1.2,.8,'#d9c4a0','#7a6a78',z=.0,rot=-.9); e.scale=(.95,)*3; e.rotation_euler=(.1,.2,-.9)
    snake([(-1.75,.1,.1),(-.95,.0,1.05)],.06,'#5e3a28',.01); snake([(-.6,-.1,.1),(-1.35,.0,.8)],.06,'#5e3a28',.01)
    tent(1.35,.75,1.15,-.3,'#b5533a'); snake([(1.05,.0,.25),(1.35,-.12,.55),(1.75,.0,.85)],.03,IK,0)
    for a in(0,1.05,2.1): d=V((math.cos(a),math.sin(a),0))*.3; snake([(.1-d.x,-.55-d.y,.14),(.1+d.x,-.55+d.y,.2)],.06,'#2e2628',.012)
    for k in range(9): a=k*.698; ball(.1+.42*math.cos(a),-.55+.38*math.sin(a),.14,.085,'#a09a94',sub=3)
    for k in range(4): ball(.1+.05*math.sin(k*2),-.5,.5+.3*k,.08+.035*k,'#c4ccce',lump=.01,sub=3)
    pack(-.95,-.75,.1,.62,.3); cube(-.35,-1.15,.1,GRN,.22); cube(-1.45,-1.0,.1,RED,.22)
    # a lost toy
    e=empty(1.1,-.9,.1,-.35,.62); T='#a5673f'; ball(0,0,.25,.25,T,(1,.85,1),.012,parent=e); ball(0,-.03,.62,.22,T,lump=.01,parent=e); ball(0,-.22,.57,.09,'#d9b48a',parent=e,sub=3); ball(0,-.31,.6,.03,IK,lump=0,parent=e,sub=2)
    for q in(-1,1): ball(q*.17,0,.8,.08,T,parent=e,sub=3); ball(q*.08,-.23,.67,.028,IK,lump=0,parent=e,sub=2); snake([(q*.2,-.05,.36),(q*.34,-.15,.22)],.075,T,.006,parent=e); snake([(q*.13,-.12,.1),(q*.2,-.36,.08)],.09,T,.006,parent=e)
# ---------- screens and small pictures
def icon(bg,gr='#d9b98a',lens=150,at=(0,0,.62),cz=1.5):
    global SZ; SZ=(480,288); stage(bg=bg,gr=gr,trees=False,lens=lens,at=at,cz=cz,wld='#f2ece4',fst=2.4)
def die(x,y,z,s,rz=.5,c=WH):
    e=empty(x,y,z,rz,s); box(0,0,0,.6,.6,.6,c,.13,.008,parent=e)
    for a,b in((0,0),(-.15,-.15),(.15,.15),(-.15,.15),(.15,-.15)): ball(a,-.3,.3+b,.05,'#c8352e',(1,.35,1),0,parent=e,sub=3)
    for a,b in((-.13,-.13),(0,0),(.13,.13)): ball(.3,a,.3+b,.05,'#c8352e',(.35,1,1),0,parent=e,sub=3); ball(a,b,.6,.05,'#c8352e',(1,1,.35),0,parent=e,sub=3)
def evcard(x,y,z,s,rz=0,tilt=-.16):
    e=empty(x,y,z,rz,s); e.rotation_euler=(tilt,0,rz); box(0,.03,0,.86,.06,1.2,WH,.05,.008,parent=e); box(0,-.01,.05,.76,.06,1.1,'#6d3f9c',.05,.01,parent=e)
    snake([(0,-.06,.98),(0,-.06,.5)],.085,'#ffd84a',.006,taper=[1.25,.75],parent=e); ball(0,-.06,.27,.095,'#ffd84a',(1,.6,1),.004,parent=e,sub=3)
def face(x,y,z,r,c,mood):
    ball(x,y,z,r,c,(1,.32,1),.012); 
    for q in(-1,1): ball(x+q*r*.32,y-r*.31,z+r*.22,r*.1,IK,(1,.5,1.3),0,sub=3)
    s_=-1 if mood else 1; b=z-r*(.28 if mood else .42); snake([(x-r*.42,y-r*.27,b),(x,y-r*.32,b+s_*r*.2),(x+r*.42,y-r*.27,b)],r*.055,IK,0)
def hrt(x,y,z,s,c=RED,parent=None):
    pts=[]
    for k in range(40):
        t=k*2*math.pi/40; pts.append((16*math.sin(t)**3/17*s,(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/17*s))
    e=empty(x,y,z); e.rotation_euler=(math.pi/2,0,0); e.parent=parent; flat(pts,-.12*s,.34*s,c,.01,.03*s+.004,e)
def cap(x,y,z,s=1,rz=0,h='cap'):
    e=empty(x,y,z,rz,s)
    if h=='cap': lathe(0,0,0,[(0,0),(.3,-.01),(.305,.06),(.25,.2),(.12,.28),(0,.29)],'#c8352e',.02,parent=e); ball(0,-.25,.02,.2,'#a32822',(1.05,.95,.18),.01,parent=e); ball(0,0,.3,.05,'#a32822',parent=e,sub=3)
    if h=='straw': lathe(0,0,0,[(0,0),(.46,-.02),(.5,.02),(.44,.05),(.27,.05),(.25,.2),(.14,.27),(0,.28)],'#f0c04a',.03,parent=e); snake([(.27*math.cos(a),.27*math.sin(a),.08) for a in(0,1.05,2.1,3.14,4.2,5.24)],.03,'#c8352e',0,parent=e,cyc=True)
    if h=='hard': lathe(0,0,0,[(0,.0),(.33,-.01),(.35,.02),(.3,.05),(.27,.17),(.15,.27),(0,.28)],'#ff9a2e',.015,parent=e); snake([(0,-.3,.06),(0,-.17,.26),(0,0,.3),(0,.2,.24)],.035,'#e07d14',0,parent=e)
    if h=='jester':
        lathe(0,0,0,[(0,.27),(.16,.23),(.27,.14),(.31,.0),(.3,-.02),(0,-.02)][::-1],'#c23a8c',.015,parent=e)
        for (hx,hz),cc in(((-.52,.07),'#f0b02e'),((.52,.07),'#3f9d8a'),((.05,.59),'#c23a8c')): snake([(hx*.15,0,.07),(hx*.62,0,max(hz,.29)+.06),(hx,0,hz)],.12,cc,.012,taper=[1.35,1,.4],parent=e); ball(hx,0,hz,.062,'#ffd84a',parent=e,sub=3)
def post(x,y,s,h,rz=0):
    e=empty(x,y,.08,rz,s); snake([(0,0,0),(.01,0,.85)],.07,'#8a5230',.012,parent=e); snake([(-.27,-.03,.5),(.27,-.03,.53)],.06,'#8a5230',.012,parent=e); cap(x,y,.08+.8*s,s*.85,rz,h)
    ball(x,y-.12*s,.06,.3*s,'#7a5a44',(1.3,1,.35),.02)
    for q,c in((-.24,'#ffffff'),(0,'#ffd84a'),(.24,'#f59abb')): ball(x+q*s,y-.36*s,.17,.06*s,c,sub=3); snake([(x+q*s,y-.36*s,.06),(x+q*s,y-.36*s,.15)],.015,'#3f8a3a',0)
def cableball(cx,cy,cz,r,n=60,lids=None,look=(0,-1,-.2)):
    C=V((cx,cy,cz)); ball(cx,cy,cz,r*.93,m,lump=.06*r)
    for k in range(n):
        ax=V((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized(); u=ax.orthogonal().normalized(); w=ax.cross(u); a0=R.uniform(0,6); snake([tuple(C+(u*math.cos(a0+j*.5)+w*math.sin(a0+j*.5))*r*R.uniform(.97,1.04)) for j in range(8)],r*R.uniform(.05,.075),{4:'#c0322a',11:'#3b6fb8',18:'#e0a020',25:'#c0322a',33:'#3b6fb8',41:'#e0a020'}.get(k,m),.01)
    for q,rr in EY:
        p=V((cx+q*r,cy-r*.86,cz+.18*r))
        if lids: 
            ball(*p,rr*r,clay('#e9dfc9',.35,.4),lump=.01); 
            for d in(-1,1): snake([(p.x-.13*r,p.y-rr*r*.98,p.z-d*.13*r),(p.x+.13*r,p.y-rr*r*.98,p.z+d*.13*r)],.035*r,IK,0)
        else: eye(p,rr*r,look)
EY=((-.4,.33),(.4,.43))
H4=(('#c8352e',SK[3],'cap','#4a2a1c'),('#2f8f7a',SK[1],'bun','#cfc9c4'),('#f0b02e',SK[0],'jester','#4a2a1c'),('#f0a52e',SK[2],'straw','#8a4a24'))
def p4(k,x,y,s,rz=0,arms='down',mood=0,z=.1): a=H4[k]; return person(x,y,z,a[0],a[1],a[2],hair=a[3],s=s,rz=rz,arms=arms,mood=mood)
if which=='i_eat':
    icon('#7cc48a'); lathe(0,-.1,.1,[(0,0),(.22,0),(.5,.2),(.62,.44),(.56,.44),(.4,.24),(0,.2)],'#3f78cf',.012); ball(0,-.1,.46,.52,'#d98a3a',(1,1,.14),.01)
    for x,y in((-.2,-.25),(.18,-.2),(0,.05)): cube(x,y,.47,GRN,.2)
    snake([(.35,.0,.5),(.72,.05,.95),(.85,.05,1.1)],.04,'#c9ced6',.003); cube(-.95,-.2,.08,GRN,.3); cube(.98,-.3,.08,GRN,.3)
if which=='i_die':
    icon('#f0b84a'); die(-.35,0,.09,1.25,.45); 
    for x,z,c in((.55,.08,GRN),(.9,.08,RED),(.72,.39,GRN)): cube(x,-.1,z,c,.3)
if which=='i_event':
    icon('#8f78cc'); evcard(0,0,.1,.95); 
    for q in(-1,1): 
        for a in(-.4,0,.4): snake([(q*.62,.1,.68+a*.7),(q*.86,.1,.68+a*1.2)],.035,'#ffd84a',0)
if which=='i_choose':
    icon('#6fbdea','#7fc455',lens=120,at=(0,0,.72))
    for k in range(4): p4(k,-1.02+k*.68,0,.82,(1.5-k)*.12,mood=0)
if which=='i_act':
    icon('#e8905a','#7fc455'); pack(-.5,0,.1,1.05,.2); snake([(.35,-.1,.12),(.82,.0,.98)],.055,'#c98a4e',.006); e=empty(.82,0,.98,0); e.rotation_euler=(0,.5,0); box(0,0,-.12,.62,.24,.26,'#6b7380',.06,.008,parent=e)
if which=='i_night':
    icon('#2f3a70','#5a6a7a'); evcard(-.15,0,.1,.95,.15); glow(ball(.95,.6,1.12,.2,'#ffe9b0',(1,.4,1),.01),'#ffe9b0',.6); [glow(ball(x,.8,z,.025,'#fff6d8',lump=0,sub=2),'#fff6d8',1) for x,z in((-1.05,1.1),(-.8,.75),(.6,.75),(.62,1.3),(1.15,.7))]
if which=='i_end':
    icon('#d98a9a','#7fc455',lens=130,at=(0,0,.68)); e=hut(-.55,.35,1.5,1.2,.85,'#f6dfbe','#3f78cf',z=.08,rot=-.75); e.scale=(.62,)*3; e=p4(0,.4,-.25,.72,-1.1,mood=9); pack(.55,.06,.42,.5,-1.1); p4(3,.98,0,.72,-1.1)
if which=='i_it':
    icon('#27305e','#46506a',lens=130,at=(0,0,.7)); cableball(0,.5,.62,.72,40); 
    for x,h in((-1.15,.75),(1.15,.8)): tree(x,.3,.05,h,'#2f6e58')
if which=='i_actions':
    icon('#e8905a','#7fc455',lens=130,at=(0,0,.6)); pack(0,0,.1,.85); box(-.95,.1,.1,.7,.8,.16,'#8a5230',.04,.01,rot=.25); box(-.95,.05,.25,.62,.72,.13,WH,.05,.01,rot=.25); box(-.98,-.05,.34,.66,.5,.1,'#3f78cf',.05,.012,rot=.25); snake([(.75,-.1,.12),(1.1,.0,.72)],.045,'#c98a4e',.006); e=empty(1.1,0,.72); e.rotation_euler=(0,.5,0); box(0,0,-.1,.46,.2,.2,'#6b7380',.05,.008,parent=e)
if which=='i_coins':
    icon('#5fb0a8'); die(-.62,.05,.09,1.0,.4)
    for x,z,c in((.3,.48,'#ffd84a'),(.92,.48,'#ffd84a')): 
        lathe(x,0,z,[(0,-.05),(.3,-.05),(.33,0),(.3,.05),(0,.05)],'#e8b02a',.006,rot=(1.4,0,.0)); star(x,-.09,z,.17,'#fff0a0')
if which=='i_fight':
    icon('#c9503c','#7a8f45',lens=130,at=(0,0,.68)); robot(.72,.1,.72,-.45,arm='claw'); p4(0,-.72,-.05,.8,.8,arms=('down','hold')); up('knife',-.05,-.35,.72,.3,.35)
if which=='i_build':
    icon('#e8b45a','#7fc455',lens=130,at=(0,0,.68)); e=hut(.5,.35,1.5,1.2,.85,'#f6dfbe','#dc4a3c',z=.08,rot=-.75); e.scale=(.66,)*3; person(-.55,-.1,.1,'#f4c542',SK[3],'hard',s=.8,rz=.4,arms=('down','hold')); cube(-1.12,-.15,.08,BRN,.28); cube(-.05,-.42,.08,BRN,.26)
if which=='i_mood':
    icon('#e8b8c8'); face(-.55,0,.62,.46,'#ffd23a',1); face(.55,0,.62,.46,'#6fa8e8',0)
if which=='i_heal':
    icon('#8fd0b8'); hrt(-.28,0,.66,.52); cube(.72,-.1,.08,RED,.36)
if which=='i_dead':
    icon('#8f9ac0','#7a9a68'); post(-.45,.1,1.0,'cap',.1); pack(.75,-.1,.08,.6,-.3); up('handgun',.62,-.5,.24,.2,.1)
if which=='i_empty':
    icon('#a9a2b8','#a98a6a',lens=158,at=(0,0,.14),cz=5.5)
    for x,c in((-.8,GRN),(0,RED),(.8,BRN)):
        box(x,0,.09,.68,.5,.06,'#c98a4e',.02,.006); [box(x+a,b,.09,w,d,.2,'#8a5230',.03,.006) for a,b,w,d in((0,-.25,.72,.08),(0,.25,.72,.08),(-.33,0,.08,.5),(.33,0,.08,.5))]; ball(x,-.31,.2,.06,c,lump=0,sub=3)
if which=='basics':
    SZ=(640,900); stage(bg='#33457e',gr='#5f9a4a',trees=False,lens=92,at=(0,0,2.25),cz=2.6,key=420,wld='#8f9ad8'); cableball(0,1.7,3.35,1.35,80,look=(0,-1,-.75))
    for q in(-1,1):
        snake([(q*1.15,1.5,2.9),(q*2.0,1.0,2.5),(q*2.05,.5,1.5),(q*1.75,.2,.75)],.17,m,.02,taper=[1.1,1,.95,.8])
        for k in range(4): snake([(q*1.75,.2,.8),(q*(1.95-.22*k),-.15,.55),(q*(1.95-.24*k),-.25,.2)],.075,m,.008,taper=[1.1,1,.6])
        snake([(q*.7,1.4,4.45),(q*1.0,1.3,4.85)],.05,m,.004); lamp(V((q*1.0,1.3,4.85)),(q*.3,0,1),.09,('#ff4a3a','#4dff6e')[q>0])
    for x,y,h in((-1.35,1.0,1.0),(1.35,1.05,1.0),(-.6,1.35,.9),(.65,1.4,.95)): tree(x,y,.05,h,'#2f6e58')
    fire(0,-.75,.1,.95); pt(0,-1.0,.75,(1,.6,.25),50)
    for k,(x,y,rz) in enumerate(((-1.15,-.65,.5),(-.55,-.25,.2),(.55,-.25,-.2),(1.15,-.65,-.5))): p4(k,x,y,.88,rz,mood=0)
if which=='win1':
    SZ=(1440,900); stage(bg='#ffc46a',gr='#7fc455',trees=False,lens=84,at=(0,0,1.3),cz=1.9,key=560,wld='#fff0d0',fst=2.4)
    glow(ball(0,3.2,1.55,1.15,'#ffe07a',(1,.3,1),.02),'#ffd45e',.6)
    for k in range(11): a=k*math.pi/10; snake([(1.35*math.cos(a),3.3,1.55+1.35*math.sin(a)),(1.75*math.cos(a),3.3,1.55+1.75*math.sin(a))],.07,'#ffe9a0',.006)
    cableball(0,.35,.42,.95,64,lids=True)
    for q in(-1,1): snake([(q*.9,.2,.4),(q*1.4,-.2,.14),(q*1.8,-.5,.13),(q*2.05,-.35,.13)],.1,m,.01); 
    plug(V((1.5,-.95,.16)),(1,-.25,.0),.5); snake([(.7,-.4,.15),(1.1,-.75,.13),(1.45,-.93,.15)],.05,m,.004)
    p4(2,-.33,.35,.72,.1,'up',9,z=1.28); p4(0,.36,.35,.72,-.1,'up',9,z=1.27); p4(1,-1.38,-.25,.8,.3,'up',9); p4(3,1.35,-.15,.8,-.3,'up',9)
    for x,y,h in((-2.1,1.6,1.0),(2.15,1.6,1.0),(-1.6,2.2,1.1),(1.7,2.2,1.1)): tree(x,y,0,h,'#3f9d5a')
    for k in range(26): x=R.uniform(-2.1,2.1); ball(x,R.uniform(-.6,.6),R.uniform(1.7,2.6),.035,R.choice(['#d2281f','#3b6fb8','#4fb84f','#ffffff','#e2685f']),(1,.4,1),0,sub=2)
if which=='win2':
    SZ=(1440,900); stage(bg='#e8a08a',gr='#7a9a5a',trees=False,lens=84,at=(0,0,1.25),cz=1.9,key=460,wld='#ffd8c8',fst=2.4)
    glow(ball(.2,3.4,.95,.8,'#ffd890',(1,.3,1),.02),'#ffc870',.5); fire(.0,-.55,.1,.85); pt(0,-.9,.7,(1,.65,.3),22)
    p4(0,-.62,-.35,.86,.75,('down','down')); p4(3,.62,-.35,.86,-.75,('down','down'))
    post(-1.55,.25,.9,'jester',.15); post(1.55,.25,.9,'hard',-.15)
    e=hut(-.8,1.6,1.5,1.2,.85,'#f6dfbe','#dc4a3c',z=.0,rot=-.75); e.scale=(.75,)*3; e=hut(.95,1.7,1.5,1.2,.85,'#d9c4a0','#7a6a78',z=-.05,rot=-2.2); e.scale=(.72,)*3; e.rotation_euler=(.08,.13,-2.2)
    for x,y,h in((-2.1,1.5,.95),(2.2,1.5,.95)): tree(x,y,0,h,'#4a7a5a')
if which=='lose1':
    SZ=(1440,900); stage(bg='#4a5680',gr='#c8d0e4',trees=False,lens=84,at=(0,0,1.2),cz=1.9,key=260,wld='#8f9cd0',fst=2.4)
    for a in(0,1.05,2.1): d=V((math.cos(a),math.sin(a),0))*.32; snake([(-d.x,-.5-d.y,.12),(d.x,-.5+d.y,.19)],.065,'#2e2628',.012)
    for k in range(10): a=k*.628; ball(.46*math.cos(a),-.5+.42*math.sin(a),.12,.09,'#8d8f9c',sub=3)
    for k in range(5): ball(.07*math.sin(k*1.7),-.5,.45+.27*k,.07+.03*k,'#9aa4c4',lump=.01,sub=3)
    for (x,y),h in zip(((-1.45,-.35),(-.85,.25),(.85,.25),(1.45,-.35)),('cap','straw','jester','hard')):
        lathe(x,y,.06,[(0,0),(.27,0),(.28,.3),(.25,.36),(0,.36)],'#8a6248',.02); cap(x,y,.43,.85,R.uniform(-.3,.3),h)
    e=hut(-1.2,1.5,1.5,1.2,.8,'#a9a4b0','#5a5470',z=-.05,rot=-.9); e.rotation_euler=(.1,.2,-.9); e.scale=(.85,)*3; e=hut(1.25,1.6,1.5,1.2,.8,'#a9a4b0','#5a5470',z=-.1,rot=-2.3); e.rotation_euler=(-.12,.1,-2.3); e.scale=(.8,)*3
    for x,y,h in((-2.2,1.7,1.0),(2.25,1.7,1.0),(0,2.4,1.1)): tree(x,y,0,h,'#7f93b8')
    for k in range(60): ball(R.uniform(-2.2,2.2),R.uniform(-1.2,1.2),R.uniform(.3,2.6),R.uniform(.018,.034),'#ffffff',lump=0,sub=2)
if which=='lose2':
    SZ=(1440,900); stage(bg='#8a2a2e',gr='#4a3a40',trees=False,lens=84,at=(0,0,1.25),cz=1.7,key=380,wld='#c08090',fst=2.4)
    cableball(0,1.0,1.45,1.05,90,look=(0,-1,-.12)); snake([(-.5,-.02,1.05),(-.2,-.12,.88),(.2,-.12,.88),(.5,-.02,1.05)],.05,'#d2281f',.003)
    for k in range(6): a=-.4+k*.16; lathe(a,-.11,.95-.05*(1-abs(a)*2),[(0,.04),(.05,.03),(.025,-.08),(0,-.13)],'#e9dfc9',0,seg=12)
    for q in(-1,1):
        snake([(q*.9,.9,1.6),(q*1.65,.4,2.05),(q*1.85,-.2,1.3),(q*1.45,-.5,.72)],.17,m,.015,taper=[1.1,1,.95,.85])
        for k in range(4): b=(k-1.5)*.24; snake([(q*1.45,-.5,.78),(q*1.4+b*1.2,-.85,.72),(q*1.35+b*1.5,-.98,.32)],.075,m,.006,taper=[1.1,1,.55])
        snake([(q*.5,.9,2.35),(q*.75,.8,2.55)],.04,m,0); lamp(V((q*.75,.8,2.55)),(q*.3,0,1),.07,('#ff4a3a','#4dff6e')[q>0])
        e=hut(q*1.35,-.35,1.5,1.2,.7,'#d9c4a0',('#dc4a3c','#3f78cf')[q>0],z=.03,rot=-.8 if q<0 else -2.3); e.scale=(.5,)*3; e.rotation_euler=(.12*q,.16,e.rotation_euler.z)
    cap(-.3,-1.1,.09,.6,.3,'cap'); cap(.35,-1.0,.09,.6,-.2,'straw')
    for x,y,h in((-2.2,1.5,1.0),(2.25,1.5,1.0)): tree(x,y,0,h,'#3a2a30')
# ---------- the generic Survivor card
if which=='survivor':
    SZ=(600,540); C_=cam((0,-11,2.1),(0,0,.95),104,600,540,1.6); world('#f2ece4',.6); light((4,-6,7),500,3,(1,.94,.85),(0,0,.8)); light((-5,-4,3),150,4,(.8,.88,1),(0,0,.8)); light((-2,5,5),330,2,(1,.85,.7),(0,0,1))
    sweep('#8d93a8',z=0,fwd=V((0,-1,0)),back=5.5); ball(0,0,.04,2.0,'#b7b48a',(1,.95,.1),.03)
    e=person(0,0,.16,'#8a7d6e',SK[1],'',hair='#3a2a24',s=1.15,rz=0,arms=('down','hold'))
    H=1.03; lathe(0,.02,H+.13,[(0,-.03),(.33,-.03),(.35,.04),(.345,.15),(.27,.3),(.12,.385),(0,.4)],'#5f7f8c',.02,parent=e)
    snake([(.335*math.cos(a),.02+.33*math.sin(a),H+.16) for a in[k*math.pi/6 for k in range(12)]],.055,'#7c9ca8',.01,parent=e,cyc=True); ball(0,.02,H+.45,.085,'#e9dfc9',lump=.02,parent=e,sub=3)
    snake([(.2*math.cos(a),.02+.19*math.sin(a),.76) for a in[k*math.pi/5 for k in range(10)]],.075,'#c9803a',.012,parent=e,cyc=True); snake([(-.1,-.2,.74),(-.13,-.3,.58),(-.12,-.31,.42)],.06,'#c9803a',.012,parent=e)
    box(.12,-.285,.3,.13,.05,.13,'#c0564a',.02,.006,parent=e,rot=.1)
    up('knife',.52,-.42,1.0,.3,.42)
    tent(-1.15,.95,.72,.3,'#c9803a'); pack(1.1,-.25,.14,.62,-.3)
    snake([(-1.25,-.5,.2),(-.7,-.6,.2)],.09,'#8a5230',.012)

if which.startswith('icon'):
    bgs={'icon_a':('#4fa3ad','#cfe8ea'),'icon_b':('#e8a02c','#ffe6b8'),'icon_c':('#d9583c','#ffd8c0')}[which]
    SZ=(512,512); C_=cam((0,-11,1.0),(0,0,1.02),119,512,512,8); world(bgs[1],.6)
    light((4,-6,6),560,2.5,(1,.93,.82),(0,0,1)); light((-5,-5,2.5),260,4,(.75,.85,1),(0,0,1)); light((-2.5,4,4.5),420,2,(1,.85,.7),(0,0,1.2))
    sweep(bgs[0],z=-4,fwd=V((0,-1,0)),back=3.2)
    cableball(0,0,.93,.95,85,look=(0,-1,-.12))
    for q in(-1,1):
        snake([(q*.42,.0,1.72),(q*.56,0,1.93),(q*.62,0,2.02)],.05,m,.003); lamp(V((q*.62,0,2.02)),(q*.3,0,1),.1,('#ff4a3a','#4dff6e')[q>0])
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.03; sc.cycles.max_bounces=5
sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=float(sys.argv[5]) if len(sys.argv)>5 else -.35
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGB'; sc.render.filepath=out
bpy.ops.render.render(write_still=True)
