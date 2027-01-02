"""3D US map: every state is a block as tall as its number (Bekir, Dec 29, 2026: "I value the graphics"). Free: Blender in Python (pip install bpy shapely), no AI credits, no stock art.
  python paymap.py spec.json out.jpg [width] [samples]        (spec = a listpost.js spec with a "map" block, or the block alone)
map block: {"w":1080,"h":1350,"tilt":40,"scale":1.05,"cx":487,"cy":305,"sx":520,"sy":700,"full":128,"max":155,"values":{"PA":154.4,...},"breaks":[60,70,80,100],"colors":["#..",...],"blank":"#2A3347"}
Height starts at zero, so a state that pays double is double as tall. Screen spot of a state's top: x = sx + scale*(X-cx), y = sy + scale*((Y-cy)*cos(tilt) - height*sin(tilt)). place.py uses the same line to find where the logos fit.
Shapes: states.json, U.S. Census Bureau outlines (public domain) via us-atlas (ISC), Albers projection, simplified."""
import bpy,sys,json,math,os
S=json.load(open(sys.argv[1])); S=S.get('map',S); out=sys.argv[2]; W=int(sys.argv[3]) if len(sys.argv)>3 else S['w']; SPP=int(sys.argv[4]) if len(sys.argv)>4 else 160
G=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'states.json'))); U=.01
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
lin=lambda c:c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
rgb=lambda h:tuple(lin(int(h[i:i+2],16)/255) for i in (1,3,5))+(1,)
def mat(name,hexc,rough=.42,metal=0,emit=0,spec=.5):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=rgb(hexc); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Specular IOR Level'].default_value=spec
    if emit: b.inputs['Emission Color'].default_value=rgb(hexc); b.inputs['Emission Strength'].default_value=emit
    return m
gold=S.get('gold',len(S['colors'])-1)
M=[mat(f'c{i}',c,.3 if i==gold else .38,.25 if i==gold else 0,.06 if i==gold else .02) for i,c in enumerate(S['colors'])]; MB=mat('blank',S['blank'],.6)
from shapely.geometry import Polygon; from shapely import get_parts
BV=.9                                                        # rounded edge, in map units
def block(k,rings,h,m):
    small=Polygon(rings[0]).buffer(0).area<900; bv=.35 if small else BV; gap=.15 if small else .55
    P=[]                                                     # shrink a little (the groove between states), then round the corners; broken outlines get repaired here
    for r in rings:
        for q in get_parts(Polygon(r).buffer(0).buffer(-(gap+bv+.5)).buffer(.5,quad_segs=3).simplify(.12)):
            if not q.is_empty and q.area>.6: P.append(q)
    if not P: P=[Polygon(rings[0]).buffer(0)]
    me=bpy.data.meshes.new(k); V=[];F=[]; n=4
    from mathutils.geometry import tessellate_polygon
    for q in P:
        c=list(q.exterior.coords)[:-1]
        if not q.exterior.is_ccw: c=c[::-1]
        def add(pts,z): i=len(V); V.extend([((x-S['cx'])*U,-(y-S['cy'])*U,z*U) for x,y in pts]); return list(range(i,i+len(pts)))
        # wall: straight up, then a quarter-round lip made by pushing every point out along its own normal
        N=len(c); nm=[]
        for i in range(N):
            (x0,y0),(x1,y1),(x2,y2)=c[i-1],c[i],c[(i+1)%N]; ax,ay=x2-x0,y2-y0; L=math.hypot(ax,ay) or 1; nm.append((ay/L,-ax/L))
        lv=[(bv,0),(bv,h-bv)]+[(bv*math.cos(j*math.pi/2/n),h-bv+bv*math.sin(j*math.pi/2/n)) for j in range(1,n+1)]
        R=[add([(x+nx*e,y+ny*e) for (x,y),(nx,ny) in zip(c,nm)],z) for e,z in lv]
        for A,B in zip(R,R[1:]):
            for i in range(N): j=(i+1)%N; F.append((A[j],A[i],B[i],B[j]))
        top=add(c,h)                                         # the flat top has its own points, so light never streaks across it
        for tri in tessellate_polygon([[(x,y,0) for x,y in c]]): F.append(tuple(top[i] for i in tri))
    me.from_pydata(V,[],F); me.validate(); me.update()
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth=len(f.vertices)==4
    me.set_sharp_from_angle(angle=math.radians(40)); me.materials.append(m); o=bpy.data.objects.new(k,me); sc.collection.objects.link(o)
for k,r in G.items():
    v=S['values'].get(k)
    if v is None: block(k,r,9,MB)
    else: block(k,r,S['full']*v/S['max'],M[sum(v>=b for b in S['breaks'])])
# floor: dark water that catches the towers' reflection
bpy.ops.mesh.primitive_plane_add(size=200); fl=bpy.context.object; f=mat('floor',S.get('floor','#071226'),.42,0,0,.22); fl.data.materials.append(f)
n=f.node_tree; no=n.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.4; no.inputs['Detail'].default_value=5; bu=n.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.05; n.links.new(no.outputs[0],bu.inputs['Height']); n.links.new(bu.outputs[0],n.nodes['Principled BSDF'].inputs['Normal'])
t=math.radians(S['tilt'])
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.sensor_fit='HORIZONTAL'; cam.data.ortho_scale=S['w']/S['scale']*U; cam.data.clip_end=500
# map point (cx,cy,0) must land on screen (sx,sy)
ox=(S['w']/2-S['sx'])/S['scale']*U; oy=-(S['h']/2-S['sy'])/S['scale']*U; D=60
up=(0,math.cos(t),math.sin(t)); fw=(0,math.sin(t),-math.cos(t))
cam.location=(ox,up[1]*oy-fw[1]*D,up[2]*oy-fw[2]*D); cam.rotation_euler=(t,0,0)
def area(loc,size,e,c,aim=(0,0,0)):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=size; l.color=c; o=bpy.data.objects.new('a',l); o.location=loc; sc.collection.objects.link(o)
    import mathutils; o.rotation_euler=(mathutils.Vector(aim)-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-9,-4,5),2.6,1350,(1,.64,.34)); area((3,3,12),6,1050,(.80,.88,1)); area((2,-9,5),7,420,(.78,.86,1))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.16,.24,.44,1); w.node_tree.nodes['Background'].inputs[1].default_value=.6
sc.render.engine='CYCLES'; sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.cycles.max_bounces=6; sc.render.resolution_x=W; sc.render.resolution_y=round(W*S['h']/S['w']); sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=S.get('exposure',.2)
sc.render.image_settings.file_format='JPEG' if out.endswith('.jpg') else 'PNG'; sc.render.image_settings.quality=95; sc.render.filepath=os.path.abspath(out); bpy.ops.render.render(write_still=True)
