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
    f=bpy.data.fonts.load('/home/user/w/clay/gochi.ttf'); M=camo.matrix_world; xs=[];x=0; objs=[]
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

c=cam((0,-17.9,23.2),(0,1.15,.35),48,2040,1320,None,(0,-.12255)); world('#efe6da',.62)
light((-9,-7,13),2300,4,(1,.9,.76),(0,0,0)); light((9,-4,9),520,7,(.74,.84,1),(0,0,0)); light((2,10,9),500,4,(1,.8,.62),(0,0,0))
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5
sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=-.35; sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
sc.render.use_border=True; sc.render.use_crop_to_border=True
from bpy_extras.object_utils import world_to_camera_view as wc
def shot(name,make,at,top,half,sc2):
    O=set(bpy.data.objects); make(); 
    new=set(bpy.data.objects)-O
    sc.render.resolution_x=int(2040*sc2); sc.render.resolution_y=int(1320*sc2); bpy.context.view_layer.update()
    q=wc(sc,c,V(at)); r=half/2040; b=half/1320
    sc.render.border_min_x=q.x-r; sc.render.border_max_x=q.x+r; sc.render.border_min_y=q.y-b*top[0]; sc.render.border_max_y=q.y+b*top[1]
    sc.render.filepath=out+'/'+name+'.png'; bpy.ops.render.render(write_still=True)
    for o in new: bpy.data.objects.remove(o,do_unlink=True)
PX,PY=-1.0,-2.6
PE={'hunter':(('#c8352e',SK[3],'cap'),'#8a5a3a','down'),'teacher':(('#2f8f7a',SK[1],'bun'),'#cfc9c4','down'),'joker':(('#c23a8c',SK[0],'jester'),'#4a2a1c','up'),'farmer':(('#f0a52e',SK[2],'straw'),'#8a4a24','down'),'healer':(('#f4efe4','#8a5638','scarf'),'#1f1719','down'),'builder':(('#f4c542',SK[3],'hard'),'#4a2a1c','down'),
 's0':(('#cbb592',SK[0],'curl'),'#5a3a2a','down'),'s1':(('#a9b7a0',SK[1],'bun'),'#2a1c18','down'),'s2':(('#c4a9a0',SK[3],'curl'),'#b5652e','down'),'s3':(('#b7aec2',SK[2],'bun'),'#d8b05a','down')}
for n,(k,hc,am) in PE.items(): shot(n,lambda:person(PX,PY,.08,k[0],k[1],k[2],hair=hc,s=.86,rz=.12,arms=am),(PX,PY,.0),(.32,1.75),62,2.2)
for n,cc in(('green','#5fc04a'),('red','#d2281f'),('brown','#7a3f20')): shot(n,lambda:box(PX,PY,.05,.29,.29,.29,cc,.05,.012,rot=.15),(PX,PY,.2),(1,1),19,4)
shot('ring',lambda:snake([(PX+.52*math.cos(t*math.pi/4),6.5+.52*math.sin(t*math.pi/4),.24) for t in range(8)],.075,'#d0261f',.006,cyc=True),(PX,6.5,.2),(1,1),56,2.2)
# dice and coins, seen from above
d=bpy.data.cameras.new('c2'); d.lens=70; c=bpy.data.objects.new('c2',d); col.objects.link(c); c.location=(40,-2.2,7.5); c.rotation_euler=(V((40,0,.3))-V(c.location)).to_track_quat('-Z','Y').to_euler(); sc.camera=c
light((37,-3,6),420,2.5,(1,.93,.82),(40,0,0)); light((43,-1,4),120,3,(.8,.88,1),(40,0,0))
sc.render.use_border=False; sc.render.resolution_x=sc.render.resolution_y=260
def pic(name,make):
    O=set(bpy.data.objects); make(); sc.render.filepath=out+'/'+name+'.png'; bpy.ops.render.render(write_still=True)
    for o in set(bpy.data.objects)-O: bpy.data.objects.remove(o,do_unlink=True)
PP={1:[(0,0)],2:[(-1,-1),(1,1)],3:[(-1,-1),(0,0),(1,1)],4:[(-1,-1),(1,1),(-1,1),(1,-1)],5:[(-1,-1),(1,1),(-1,1),(1,-1),(0,0)],6:[(-1,-1),(1,1),(-1,1),(1,-1),(-1,0),(1,0)]}
def die(n):
    box(40,0,-.75,1.5,1.5,1.5,'#fff4e0',.22,.012,rot=.12)
    for a,b in PP[n]: x,y=a*.42,b*.42; ball(40+x*.993-y*.12,x*.12+y*.993,.76,.17 if n>1 else .24,'#c8352e' if n==1 else '#3a2a30',(1,1,.35),0,sub=3)
for n in PP: pic(f'die{n}',lambda:die(n))
def coin(h):
    lathe(40,0,0,[(0,0),(1.0,0),(1.08,.08),(1.08,.18),(1.0,.26),(.88,.26),(.86,.2),(0,.2)],'#f2b632',.01)
    if h:
        for q in(-1,1): ball(40+q*.3,.22,.24,.13,'#5a3a1a',(1,1,.5),0,sub=3)
        snake([(39.55,-.12,.24),(39.75,-.38,.24),(40,-.47,.24),(40.25,-.38,.24),(40.45,-.12,.24)],.065,'#5a3a1a',0)
    else:
        for q in(-1,1): snake([(40+q*.22,.62,.24),(40+q*.22,.25,.24)],.075,'#5a3a1a',0)
        box(40,-.05,.2,.8,.45,.12,'#5a3a1a',.06,.004); snake([(40,-.25,.24),(40.02,-.45,.24),(39.85,-.62,.24),(39.95,-.8,.24)],.06,'#5a3a1a',0)
pic('heads',lambda:coin(1)); pic('tails',lambda:coin(0))
