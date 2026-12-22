"""Blender scene: 1 Blender unit = 1 m, seat at true size.  scene.py out.blend  -> builds and saves;  render.py renders."""
import bpy,numpy as np,pickle,sys,math
MM=1e-3
def clear(): bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.unit_settings.system='METRIC'; s.unit_settings.length_unit='MILLIMETERS'; return s
class NT:
    def __init__(s,m): s.t=m.node_tree; s.n=s.t.nodes; s.l=s.t.links
    def __call__(s,typ,inp=None,**kw):
        n=s.n.new(typ)
        for k,v in kw.items(): setattr(n,k,v)
        for k,v in (inp or {}).items():
            if isinstance(v,bpy.types.NodeSocket): s.l.new(v,n.inputs[k])
            else: n.inputs[k].default_value=v
        return n
    def m(s,op,a,b=None,c=None,clamp=False):
        d={0:a}; 
        if b is not None: d[1]=b
        if c is not None: d[2]=c
        return s('ShaderNodeMath',d,operation=op,use_clamp=clamp).outputs[0]
    def vm(s,op,a,b=None,c=None):
        d={0:a}
        if b is not None: d[1]=b
        if c is not None: d[2]=c
        n=s('ShaderNodeVectorMath',d,operation=op); return n.outputs['Value'] if op in('LENGTH','DOT_PRODUCT','DISTANCE') else n.outputs[0]
    def ramp(s,x,a,b,c=0.,d=1.,smooth=True): return s('ShaderNodeMapRange',{0:x,1:a,2:b,3:c,4:d},interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR').outputs[0]
    def mix(s,f,a,b): n=s('ShaderNodeMix',data_type='RGBA'); s.inp(n.inputs[0],f); s.inp(n.inputs[6],a); s.inp(n.inputs[7],b); return n.outputs[2]
    def inp(s,sock,v):
        if isinstance(v,bpy.types.NodeSocket): s.l.new(v,sock)
        else: sock.default_value=v
def mat(name,**bs):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=NT(m); b=t.n.get('Principled BSDF') or t('ShaderNodeBsdfPrincipled')
    if not t.n.get('Material Output'): o=t('ShaderNodeOutputMaterial'); t.l.new(b.outputs[0],o.inputs[0])
    for k,v in bs.items(): t.inp(b.inputs[k.replace('_',' ')],v)
    return m,t,b
def G(v): return (v,v,v*1.0,1)
def bump(t,b,h,strength=1.,dist=MM,normal=None):
    n=t('ShaderNodeBump',{'Height':h,'Strength':strength,'Distance':dist}); 
    if normal is not None: t.l.new(normal,n.inputs['Normal'])
    if b is not None: t.l.new(n.outputs[0],b.inputs['Normal'])
    return n.outputs[0]
TEX='../out/textures/'
def tiled(name,base,size,normal=1.,rough=None,**bs):
    """material from baked real-scale tiles; size = tile size in mm on the 'mm' UV map (glTF-exportable)"""
    m,t,b=mat(name,**bs); uv=t('ShaderNodeUVMap',uv_map='mm').outputs[0]; mp=t('ShaderNodeMapping',{'Vector':uv,'Scale':(1/size[0],1/size[1],1)}).outputs[0]
    def img(f,raw): i=t('ShaderNodeTexImage',{'Vector':mp}); i.image=bpy.data.images.load(TEX+f,check_existing=True); i.image.colorspace_settings.name='Non-Color' if raw else 'sRGB'; return i.outputs[0]
    t.inp(b.inputs['Base Color'],img(base+'_basecolor.png',False)); n=t('ShaderNodeNormalMap',{'Strength':normal,'Color':img(base+'_normal.png',True)},uv_map='mm'); t.l.new(n.outputs[0],b.inputs['Normal'])
    if rough: t.inp(b.inputs['Roughness'],img(rough,True))
    return m
def leather(name,base,normal=1.): return tiled(name,base,(80,80),normal,base+'_roughness.png',Specular_IOR_Level=.5,Sheen_Weight=.03)
def alcantara(name,base='alcantara'): return tiled(name,base,(84,75),1.,None,Roughness=.92,Specular_IOR_Level=.18,Sheen_Weight=.24,Sheen_Roughness=.38,Sheen_Tint=(.62,.64,.68,1))
def plastic(name,col=(.0135,.0137,.0142,1),rough=.52,g=.55,amp=.05):
    m,t,b=mat(name,Base_Color=col,Roughness=rough); co=t('ShaderNodeTexCoord').outputs['Object']; v=t('ShaderNodeTexVoronoi',{'Vector':co,'Scale':1000/g/1.6},feature='SMOOTH_F1').outputs['Distance']; n=t('ShaderNodeTexNoise',{'Vector':co,'Scale':900.,'Detail':2.}).outputs[0]; bump(t,b,t.m('ADD',v,t.m('MULTIPLY',n,.5)),1.,amp*MM); b.inputs['Specular IOR Level'].default_value=.42; return m
def thread(name,col,rough=.5,sheen=.35):
    m,t,b=mat(name,Base_Color=col,Roughness=rough,Sheen_Weight=sheen); uv=t('ShaderNodeUVMap',uv_map='mm').outputs[0]; s=t('ShaderNodeSeparateXYZ',{0:uv}); w=t.m('SINE',t.m('MULTIPLY',t.m('ADD',s.outputs[0],t.m('MULTIPLY',s.outputs[1],1.2)),14.)); bump(t,b,w,1.,.05*MM); return m
def mats():
    M={}; M['leather']=leather('Leather black','leather',.75); M['leather_rear']=leather('Leatherette rear, coarse grain','leather_rear'); M['alcantara']=alcantara('Alcantara perforated'); M['alcantara_plain']=alcantara('Alcantara plain','alcantara_plain')
    M['thread_blue']=thread('Thread Performance Blue',(.27,.52,.80,1)); M['thread_dark']=thread('Thread charcoal',(.030,.031,.034,1),.6,.2)
    m,t,b=mat('Trim satin-chrome to gloss black'); a=t('ShaderNodeAttribute',attribute_name='satin').outputs['Fac']; t.inp(b.inputs['Metallic'],a); t.inp(b.inputs['Base Color'],t.mix(a,(.004,.004,.0045,1),(.27,.275,.29,1))); t.inp(b.inputs['Roughness'],t.ramp(a,0,1,.14,.33,False)); b.inputs['Coat Weight'].default_value=.0; b.inputs['Specular IOR Level'].default_value=.55; M['trim']=m
    m,t,b=mat('Trim gloss-black rear'); b.inputs['Base Color'].default_value=(.006,.006,.0065,1); b.inputs['Roughness'].default_value=.17; b.inputs['Specular IOR Level'].default_value=.55; M['trim_rear']=m
    m,t,b=mat('Gloss black',Base_Color=(.004,.004,.0045,1),Roughness=.07); b.inputs['Specular IOR Level'].default_value=.55; M['gloss']=m
    m,t,b=mat('Logo plate black',Base_Color=(.0075,.0075,.0085,1),Roughness=.20); b.inputs['Specular IOR Level'].default_value=.5; M['plate']=m
    for k,c,e in (('logo_white',(.86,.93,1,1),2.4),('logo_red',(1,.004,.008,1),.7)): m,t,b=mat('N logo lit '+k[5:],Base_Color=(.8,.8,.8,1) if k=='logo_white' else (.6,.01,.015,1),Roughness=.3,Emission_Color=c,Emission_Strength=e); M[k]=m
    m,t,b=mat('N logo black',Base_Color=(.004,.004,.007,1),Roughness=.18); M['logo_black']=m
    m,t,b=mat('Badge brushed aluminium',Base_Color=(.70,.71,.73,1),Metallic=1.,Roughness=.24); M['badge']=m; m,t,b=mat('Badge red',Base_Color=(.36,.003,.006,1),Roughness=.2); M['badge_red']=m
    M['plastic']=plastic('Grained plastic'); M['plastic_lt']=plastic('Embossed icon',(.022,.022,.024,1),.42)
    m,t,b=mat('Steel painted',Base_Color=(.028,.028,.030,1),Metallic=.35,Roughness=.34); M['steel']=m; m,t,b=mat('Steel dark',Base_Color=(.010,.010,.011,1),Metallic=.3,Roughness=.45); M['steel_dark']=m
    m,t,b=mat('Buckle release',Base_Color=(.80,.045,.018,1),Roughness=.36); M['press_red']=m
    m,t,b=mat('Felt',Base_Color=(.012,.012,.0125,1),Roughness=1.,Sheen_Weight=.4); co=t('ShaderNodeTexCoord').outputs['Object']; bump(t,b,t('ShaderNodeTexNoise',{'Vector':co,'Scale':1400.,'Detail':4.}).outputs[0],1.,.6*MM); M['felt']=m
    m,t,b=mat('Webbing',Base_Color=(.011,.011,.012,1),Roughness=.8,Sheen_Weight=.3); M['webbing']=m
    for k,m in M.items(): m['id']=k
    return M
COLL=dict(st_='Stitching',N_='N logo',trim='Cut-out trim',centre='Cut-out trim',cushion='Cushion',valance='Valance and levers',height='Valance and levers',lever='Valance and levers',icon='Valance and levers',recline='Valance and levers',rail='Rails and frame',bracket='Rails and frame',base='Rails and frame',cross='Rails and frame',buckle='Buckle',airbag='Airbag cover')
def build(MESH,M,scn):
    cs={}
    def col(n):
        k=next((v for p,v in COLL.items() if n.startswith(p)),'Backrest')
        if k not in cs: cs[k]=bpy.data.collections.new(k); scn.collection.children.link(cs[k])
        return cs[k]
    root=bpy.data.objects.new('IONIQ 5 N bucket seat (1:1)',None); scn.collection.objects.link(root); root.empty_display_size=.1
    for d in MESH:
        me=bpy.data.meshes.new(d['name']); V=np.asarray(d['v'])*MM; F=d['f']; me.from_pydata(V.tolist(),[],F.tolist() if hasattr(F,'tolist') else F); 
        uv=me.uv_layers.new(name='mm'); li=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',li); uv.data.foreach_set('uv',np.asarray(d['uv'],'f')[li].ravel())
        if d.get('attr') is not None: a=me.attributes.new('satin','FLOAT','POINT'); a.data.foreach_set('value',np.asarray(d['attr'],'f'))
        me.materials.append(M[d['mat']]); me.validate(); me.update()
        if not d.get('flat'): me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
        o=bpy.data.objects.new(d['name'],me); col(d['name']).objects.link(o); o.parent=root
        if d['name'].startswith(('N_',)): bv=o.modifiers.new('bevel','BEVEL'); bv.width=.35*MM; bv.segments=2; bv.limit_method='ANGLE'
        if d['name'].startswith('centre_block'): me.set_sharp_from_angle(angle=math.radians(50)) if hasattr(me,'set_sharp_from_angle') else None
    return root
def look(o,tgt): 
    from mathutils import Vector; d=Vector(tgt)-o.location; o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
def area(scn,name,loc,tgt,size,power,color=(1,1,1),sy=None):
    l=bpy.data.lights.new(name,'AREA'); l.energy=power; l.color=color; l.size=size; 
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new(name,l); scn.collection.objects.link(o); o.location=loc; look(o,tgt); return o
def studio(scn):
    w=bpy.data.worlds.new('Studio'); scn.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); out=nt.nodes.get('World Output') or nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0],out.inputs[0]); bg.inputs[0].default_value=(.75,.80,.88,1); bg.inputs[1].default_value=.22
    # seamless cyclorama turned round the seat: flat floor, large cove, wall; invisible to nothing, neutral grey
    m,t,b=mat('Studio cyclorama',Base_Color=(.36,.365,.375,1),Roughness=.7); n=96; prof=[(0,-.004),(1.2,-.004),(2.4,-.004),(4.2,-.004)]+[(4.2+2.2*math.sin(a_),2.2-2.2*math.cos(a_)-.004) for a_ in np.linspace(0,math.pi/2,14)[1:]]+[(6.4,6.)]
    vs=[(r_*math.cos(2*math.pi*k/n),r_*math.sin(2*math.pi*k/n),z_) for r_,z_ in prof[1:] for k in range(n)]+[(0,0,-.004)]; P_=len(prof)-1; fs=[(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for j in range(P_-1) for k in range(n)]+[(len(vs)-1,(k+1)%n,k) for k in range(n)]
    me=bpy.data.meshes.new('cyc'); me.from_pydata(vs,[],fs); me.polygons.foreach_set('use_smooth',np.ones(len(fs),bool)); me.materials.append(m); o=bpy.data.objects.new('Studio cyclorama',me); scn.collection.objects.link(o)
    t=(0,0,.55); area(scn,'Key softbox',(1.7,-2.3,2.5),t,1.6,150,(1,.985,.96),1.2); area(scn,'Fill',(-2.6,-1.7,1.5),t,1.8,55,(.92,.96,1)); area(scn,'Top strip',(0,.3,2.7),(0,0,.4),.5,70,(1,1,1),2.2); area(scn,'Rim left',(-1.7,2.1,1.9),t,.5,95,(.93,.97,1),1.8); area(scn,'Rim right',(2.0,1.9,1.6),t,.5,85,(1,.98,.95),1.8)
def cam(scn,name,loc,tgt,lens,sens=36.):
    c=bpy.data.cameras.new(name); c.lens=lens; c.sensor_width=sens; c.clip_start=.01; o=bpy.data.objects.new(name,c); scn.collection.objects.link(o); o.location=loc; look(o,tgt); return o
VIEWS=dict(fgap=((-.10,-1.9,.42),(-.19,-.45,.24),200),fgap2=((-1.2,-1.5,.55),(-.2,-.44,.25),180),shoulder=((.52,-.62,1.12),(.105,.13,.90),92),rbot=((1.0,1.6,.55),(.08,.12,.24),80),crown=((.12,.9,1.5),(0,.18,1.0),110),nub=((.10,.62,.95),(.0,.21,.762),260),hrear=((.25,1.2,1.25),(0,.2,.93),110),nose=((.9,-.95,.36),(.2,-.45,.22),95),cutR=((.30,.62,1.02),(.0,.21,.785),70),cutRL=((.36,.50,.96),(.115,.20,.782),90),cutF=((-.05,-.45,.80),(-.09,.16,.782),85),cutFR=((.30,-.22,.98),(-.09,.17,.785),85),front34=((1.75,-2.75,1.18),(0,-.07,.515),102),front=((0,-3.4,.80),(0,0,.52),104),side=((3.6,-.10,.72),(0,-.11,.52),110),rear34=((1.55,2.75,1.15),(0,-.03,.52),100),rear=((0,3.4,.85),(0,0,.52),104),front34in=((-1.75,-2.75,1.18),(0,-.07,.515),102),top=((.35,-1.75,2.65),(0,-.08,.48),78),
  corner=((.75,.75,.70),(.215,.14,.60),70),window=((.30,-.45,.90),(.13,.14,.785),75),gusset=((.65,-.95,.42),(.19,-.43,.25),75),cutout=((.34,-.62,1.02),(.0,.16,.79),58),cutout_rear=((.42,.98,.98),(.0,.24,.785),58),stitch=((.62,-.46,.74),(.235,.0,.56),85),cushion=((.72,-1.12,.80),(.04,-.22,.27),52),fabric=((.10,-.42,.74),(.055,.10,.60),90),leather=((.30,.70,1.12),(.03,.2,.95),80))
if __name__=='__main__':
    scn=clear(); M=mats(); build(pickle.load(open('../refs/mesh.pkl','rb')),M,scn); studio(scn)
    for k,(l,t,f) in VIEWS.items(): cam(scn,k,l,t,f)
    scn.camera=bpy.data.objects['front34']; scn.render.engine='CYCLES'; scn.cycles.device='CPU'; scn.view_settings.view_transform='AgX'; scn.view_settings.look='AgX - Medium High Contrast'; bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=sys.argv[1] if len(sys.argv)>1 else '../out/seat.blend',compress=True)
