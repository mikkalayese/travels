"""Shared helpers for the painted-resin country magnets (Blender as a module)."""
import bpy, math, random
from mathutils import Vector, noise

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def paint(name, col, var=.18, rough=.42, scale=2.5, dark=.35, bump=.12):
    """Hand-painted resin: mottled colour, dark wash in the crevices, soft gloss."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = .25; b.inputs['Coat Roughness'].default_value = .3
    tc = n.new('ShaderNodeTexCoord')
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 6
    l.new(tc.outputs['Object'], nz.inputs['Vector'])
    r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    lin = [((c/12.92) if c <= .04045 else ((c+.055)/1.055)**2.4) for c in [int(col[i:i+2], 16)/255 for i in (1, 3, 5)]]
    e[0].position, e[1].position = .3, .7
    e[0].color = [c*(1-var*1.6) for c in lin]+[1]; e[1].color = [min(1, c*(1+var*1.6)) for c in lin]+[1]
    l.new(nz.outputs['Fac'], r.inputs['Fac'])
    ao = n.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .45; ao.samples = 8
    rr = n.new('ShaderNodeMapRange'); rr.inputs['From Min'].default_value = .25; rr.inputs['From Max'].default_value = .85
    rr.inputs['To Min'].default_value = dark; l.new(ao.outputs['AO'], rr.inputs['Value'])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    l.new(r.outputs['Color'], mx.inputs[6]); l.new(rr.outputs['Result'], mx.inputs[7]); l.new(mx.outputs[2], b.inputs['Base Color'])
    n2 = n.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 9; n2.inputs['Detail'].default_value = 5
    l.new(tc.outputs['Object'], n2.inputs['Vector'])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .1
    l.new(n2.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def mesh(verts, faces, mat, bevel=.03, smooth=False, loc=(0, 0, 0)):
    me = bpy.data.meshes.new('m'); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new('o', me); bpy.context.collection.objects.link(o); o.location = loc
    me.materials.append(mat)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return o

def box(x, y, z, w, d, h, mat, bevel=.03, taper=0):
    """Box standing on z, centred on x,y."""
    a, b, t = w/2, d/2, 1-taper
    v = [(-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0),(-a*t,-b*t,h),(a*t,-b*t,h),(a*t,b*t,h),(-a*t,b*t,h)]
    f = [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    return mesh(v, f, mat, bevel, loc=(x, y, z))

def prism(pts, y0, y1, mat, bevel=.03, loc=(0, 0, 0)):
    """Extrude an x,z outline from y0 (front) to y1 (back)."""
    n = len(pts)
    v = [(x, y0, z) for x, z in pts]+[(x, y1, z) for x, z in pts]
    f = [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, i+n, (i+1) % n+n, (i+1) % n) for i in range(n)]
    o = mesh(v, f, mat, bevel, loc=loc)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)
    return o

def arch(x, y, z, w, h, mat, horseshoe=.12, depth=.1):
    """Moorish arch panel; the top bulges slightly past the jambs."""
    r = w/2*(1+horseshoe); cz = z+h-r; a0 = math.acos(min(1, (w/2)/r))
    p = [(x-w/2, z), (x+w/2, z)]
    p += [(x+r*math.cos(a), cz+r*math.sin(a)) for a in [-a0+i*(math.pi+2*a0)/18 for i in range(19)]]
    return prism(p, y-depth, y+depth, mat, bevel=0)

def hiproof(x, y, z, w, d, h, mat, ridge=.45):
    a, b, r = w/2, d/2, w*ridge/2
    o = mesh([(-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0),(-r,0,h),(r,0,h)], [(3,2,1,0),(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)], mat, .02, loc=(x, y, z))
    n = max(3, int(w/.13))                      # tile ridges
    for i in range(n+1):
        t = i/n; x0 = -a+w*t; xt = max(-r, min(r, x0)); 
        frac = 1 if abs(x0) <= r else (a-abs(x0))/(a-r)
        if frac < .12: continue
        rod((x+x0, y-b, z), (x+x0, y-b+b*frac, z+h*frac), .028, mat)
    return o

def rod(a, b, r, mat):
    a, b = Vector(a), Vector(b); d = b-a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, location=(a+b)/2, vertices=10)
    o = bpy.context.object; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(mat)
    bpy.ops.object.shade_smooth(); return o

def blob(x, y, z, r, mat, squash=(1, 1, 1), amp=.28, freq=3.2, sub=4, seed=0):
    """Lumpy foliage."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1, location=(x, y, z))
    o = bpy.context.object
    for v in o.data.vertices:
        c = v.co.copy(); q = c*freq+Vector((seed*7.1, x*3, z*3))
        k = 1+amp*(noise.noise(q)+.5*noise.noise(q*2.3))
        v.co = Vector((c.x*squash[0], c.y*squash[1], c.z*squash[2]))*r*k
    o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o

def cypress(x, y, z, h, w, mat, seed=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=40, radius=1, location=(x, y, z))
    o = bpy.context.object
    for v in o.data.vertices:
        t = (v.co.z+1)/2; prof = (math.sin(math.pi*min(1, t**.62))**.8 if 0 < t < 1 else 0)
        a = math.atan2(v.co.y, v.co.x)
        k = 1+.22*noise.noise(Vector((math.cos(a)*2.4, math.sin(a)*2.4, t*h*2.6+seed*5)))+.09*math.sin(a*7+t*9)
        v.co = Vector((math.cos(a)*w*prof*k, math.sin(a)*w*prof*k, t*h))
    o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o

def shoot(path, size=900, span=11, tilt=9, center=(0, 0, 3), samples=96, aspect=1.0):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'
    s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.max_bounces = 5
    s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'
    s.render.resolution_x = size; s.render.resolution_y = int(size*aspect)
    s.render.image_settings.color_mode = 'RGBA'; s.render.filepath = path
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = span; co = bpy.data.objects.new('c', c)
    s.collection.objects.link(co); s.camera = co; t = math.radians(tilt); C = Vector(center)
    co.location = C+Vector((0, -30*math.cos(t), 30*math.sin(t))); co.rotation_euler = (math.pi/2-t, 0, 0)
    def area(loc, e, sz, col):
        L = bpy.data.lights.new('l', 'AREA'); L.energy = e; L.size = sz; L.color = col
        o = bpy.data.objects.new('l', L); s.collection.objects.link(o); o.location = loc
        o.rotation_euler = (C-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    area((-9, -10, 13), 2100, 3, (1, .95, .86)); area((10, -12, 4), 450, 8, (.8, .9, 1)); area((0, 2, 14), 500, 5, (1, 1, 1))
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.85, .9, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .42
    bpy.ops.render.render(write_still=True)
