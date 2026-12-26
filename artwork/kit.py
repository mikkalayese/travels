"""More shapes for the magnets, on top of magnet.py. Front is -y, up is z."""
from magnet import *
import math, random, bpy
from mathutils import Vector, noise
S, C, PI = math.sin, math.cos, math.pi

def grid(rows, mat, closed=False, smooth=True, bevel=0, cap=False):
    n = len(rows[0]); v = [p for r in rows for p in r]; f = []
    for j in range(len(rows)-1):
        for i in range(n if closed else n-1):
            k = (i+1) % n; f.append((j*n+i, j*n+k, (j+1)*n+k, (j+1)*n+i))
    if cap: f += [tuple(range(n-1, -1, -1)), tuple(range((len(rows)-1)*n, len(rows)*n))]
    return mesh(v, f, mat, bevel, smooth)

def lathe(prof, mat, loc=(0, 0, 0), seg=64, fold=None, sy=1, smooth=True):
    x, y, z = loc; rows = []
    for r, h in prof:
        row = []
        for i in range(seg):
            a = 2*PI*i/seg; k = r*(fold(a, h) if fold else 1); row.append((x+k*C(a), y+k*S(a)*sy, z+h))
        rows.append(row)
    return grid(rows, mat, True, smooth, 0, True)

def ell(x, y, z, rx, ry, rz, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, location=(x, y, z), rotation=rot)
    o = bpy.context.object; o.scale = (rx, ry, rz); o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o

def tube(pts, r, mat, res=6):
    """Smooth tube through pts; r is one radius or one per point."""
    c = bpy.data.curves.new('t', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = 1; c.bevel_resolution = 4; c.resolution_u = res; c.use_fill_caps = True
    s = c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1); rs = r if isinstance(r, (list, tuple)) else [r]*len(pts)
    for b, p, q in zip(s.bezier_points, pts, rs):
        b.co = p; b.radius = q; b.handle_left_type = b.handle_right_type = 'AUTO'
    o = bpy.data.objects.new('t', c); bpy.context.collection.objects.link(o); c.materials.append(mat); return o

def ring(x, y, z, R, r, mat, rot=(PI/2, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(location=(x, y, z), rotation=rot, major_radius=R, minor_radius=r, major_segments=48, minor_segments=14)
    o = bpy.context.object; o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o

def disc(x, y, z, r, d, mat, bevel=.03):
    """Round plate facing the viewer."""
    return prism([(x+r*C(a), z+r*S(a)) for a in [2*PI*i/48 for i in range(48)]], y-d/2, y+d/2, mat, bevel)

def roof(x, y, z, w, d, h, mat, ridge=.5, lift=.25, sag=1.7, tiles=9, n=28, depthr=.04):
    """Four-sided roof with sagging slopes and lifted corners."""
    rows = []
    for j in range(15):
        v = j/14; hw = w/2*(1-v)+w*ridge/2*v; hd = d/2*(1-v)+d*depthr*v; row = []
        per = [(-1+2*i/n, -1) for i in range(n)]+[(1, -1+2*i/n) for i in range(n)]+[(1-2*i/n, 1) for i in range(n)]+[(-1, 1-2*i/n) for i in range(n)]
        for a, b in per:
            corner = min(abs(a), abs(b)); t = a if abs(b) == 1 else b
            row.append((x+a*hw, y+b*hd, z+h*v**sag+lift*corner**4*(1-v)**2+.045*abs(S(t*tiles*PI/2*(1 if abs(b) == 1 else d/w)))*(1-v*.5)))
        rows.append(row)
    under = [(px, py, pz-.12) for px, py, pz in rows[0]]; inner = [(x+(px-x)*.8, y+(py-y)*.8, z-.1) for px, py, pz in rows[0]]
    return grid([inner, under]+rows, mat, True, False, 0, True)

def ridge(peaks, x0, x1, zb, y, lo, hi, line=4, slope=1.0, rough=1, ragged=.75, N=300, M=130, floor=None):
    """Mountain relief; hi is painted above the ragged line."""
    fl = zb+.3 if floor is None else floor; vs = []; fs = []
    def top(x): return max([p[1]-abs(x-p[0])*slope*(p[2] if len(p) > 2 else 1) for p in peaks]+[fl])
    for j in range(M+1):
        for i in range(N+1):
            x = x0+(x1-x0)*i/N; T = top(x)+.13*noise.noise(Vector((x*3, 1, 0)))*rough; t = j/M; u = min(1, min(i, N-i)/(N*.13)); T = zb+(T-zb)*(.45+.55*S(u*PI/2)); z = zb+(T-zb)*t
            q = (.55*abs(noise.noise(Vector((x*1.7+z*.5, z*.9, 3))))+.22*abs(noise.noise(Vector((x*4-z, z*2.2, 8)))))*min(1, (1-t)*5)
            vs.append((x, y-1.0*(1-t)-.5*max(0, .8-min(abs(x-p[0]) for p in peaks))*(1-t*.6)-q*rough, z))
    for j in range(M):
        for i in range(N): a = j*(N+1)+i; fs.append((a, a+1, a+N+2, a+N+1))
    o = mesh(vs, fs, lo, 0); o.data.materials.append(hi)
    for p in o.data.polygons:
        c = p.center; p.use_smooth = True
        if c.z > line+ragged*noise.noise(Vector((c.x*1.7, 5, 0)))+ragged*.45*noise.noise(Vector((c.x*6, c.z*2, 0))): p.material_index = 1
    return o

def base(w, h, d, mat, z=0, bevel=.18, wob=.0, seed=0):
    """Rounded slab, optionally with a hand-cut outline."""
    p = []
    for i in range(56):
        a = 2*PI*i/56; k = 1+wob*noise.noise(Vector((C(a)*2, S(a)*2, seed)))
        q = lambda s: math.copysign(abs(s)**.55, s)
        p.append((w/2*q(C(a))*k, z+h/2+h/2*q(S(a))*k))
    return prism(p, -d/2, d/2, mat, bevel)

def water(w, d, z, mat, foam, y=0, h=.7):
    rows = []
    for j in range(41):
        yy = y-d/2+d*j/40; rows.append([(x*C((yy-y)/d*1.2), yy, z+.09*S(x*3+yy*4)+.06*S(x*7-yy*3)) for x in [-w/2+w*i/120 for i in range(121)]])
    grid(rows, mat); f = rows[0]; grid([[(p[0], p[1], z-h*(1-.25*(2*i/120-1)**2)) for i, p in enumerate(f)], f], mat)
    for k in range(7):
        x = -w*.34+w*.68*k/6; tube([(x-.35, y-d/2-.02, z-.22-.12*(k % 3)), (x, y-d/2-.05, z-.12-.12*(k % 3)), (x+.35, y-d/2-.02, z-.22-.12*(k % 3))], .035, foam)

def bushes(R, x0, x1, z, y, mats, n=30, r=(.3, .5), spread=.4):
    for i in range(n): blob(R.uniform(x0, x1), y-R.random()*.35, z+R.uniform(-spread, spread)*.6, R.uniform(*r), R.choice(mats), amp=.55, freq=3.6, sub=3, seed=i)

def palm(x, y, z, h, lean, trunk, leaf, R, n=9, L=1.5):
    pts = [(x+lean*(t**1.7), y, z+h*t) for t in (0, .33, .66, 1)]; tube(pts, [.17, .13, .11, .1], trunk)
    for i in range(12): t = i/12; ring(x+lean*t**1.7, y, z+h*t, .13-.04*t, .025, trunk, (0, 0, 0))
    tx, tz = x+lean, z+h
    for i in range(n):
        a = -.35+(PI+.7)*i/(n-1); dy = -.5+R.random()*.8; l = L*R.uniform(.85, 1.1); rows = []
        for j in range(12):
            t = j/11; cx = tx+C(a)*l*t; cz = tz+S(a)*l*.75*t-1.15*l*t*t*.8; cy = y+dy*t; w = .26*S(PI*min(1, t*.93+.07))**.7*(1 if j % 2 else .72)
            nx, nz = -S(a)*.5, .9; rows.append([(cx+nx*w, cy, cz+nz*w*.7), (cx, cy-.1, cz+.05), (cx-nx*w, cy, cz-nz*w)])
        grid(rows, leaf, smooth=False)
    for i in range(3): ell(tx-.15+i*.15, y-.15, tz-.1, .11, .11, .12, trunk)

def fit(path, size, samples, tilt=9, pad=1.04):
    """Frame everything in the scene, then render."""
    bpy.context.view_layer.update(); t = math.radians(tilt); X = []; Z = []; dg = bpy.context.evaluated_depsgraph_get()
    for o in bpy.context.scene.objects:
        if o.type not in ('MESH', 'CURVE'): continue
        e = o.evaluated_get(dg)
        for c in e.bound_box:
            p = o.matrix_world @ Vector(c); X.append(p.x); Z.append(p.z*C(t)+p.y*S(t))
    w, h = max(X)-min(X), max(Z)-min(Z); cz = (max(Z)+min(Z))/2/C(t); asp = h/w
    # ortho_scale spans the longer image side
    W, H = (size, int(size*asp)) if asp < 1 else (int(size/asp), size)
    k = max(w, h)/9.5
    shoot(path, W, max(w, h)*pad, tilt, ((max(X)+min(X))/2, 0, cz), samples, H/W)
