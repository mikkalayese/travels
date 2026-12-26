import sys, random, math; sys.path.insert(0, '/tmp/w/art')
from magnet import *
reset(); R = random.Random(4)
wall = paint('wall', '#c9804f', .16); wall2 = paint('wall2', '#d99a63', .14); trim = paint('trim', '#ecc08c', .1)
roof = paint('roof', '#a8442a', .22); hole = paint('hole', '#3a1d18', .1, .6, dark=.6)
green = paint('green', '#3f6b34', .35, .5, 4, .22); green2 = paint('green2', '#6a8c3a', .32, .5, 4, .25); cyp = paint('cyp', '#24482f', .3, .5, 5, .25)
rock = paint('rock', '#8a6a48', .3); snow = paint('snow', '#d3dbe4', .05, .5, dark=.5); mount = paint('mount', '#5f86a8', .25)

def crenel(x, y, z, w, d, n, mat, s=.2, h=.24):
    for i in range(n):
        px = x-w/2+s/2+(w-s)*i/(n-1)
        for py in (y-d/2+s/2, y+d/2-s/2):
            box(px, py, z, s, s, h, mat, .015); hiproof(px, py, z+h, s*1.1, s*1.1, .12, trim, 0) if False else mesh([(-s/2,-s/2,0),(s/2,-s/2,0),(s/2,s/2,0),(-s/2,s/2,0),(0,0,.13)],[(3,2,1,0),(0,1,4),(1,2,4),(2,3,4),(3,0,4)],mat,.01,loc=(px,py,z+h))
def tower(x, y, z, w, d, h, mat, n=5):
    box(x, y, z, w, d, h, mat, .035, .02)
    box(x, y, z+h-.13, w*1.05, d*1.05, .16, trim, .03); crenel(x, y, z+h, w*1.03, d*1.03, n, mat)

# Sierra Nevada: a relief ridge, blue rock below a ragged snow line
peaks = [(-3.7,4.7,1.6),(-2.7,5.9,1.5),(-1.4,5.2,1.3),(.5,6.6,1.9),(2.3,5.8,1.5),(3.6,4.9,1.5)]
N, M = 420, 170; vs, fs = [], []
def top(x): return max([p[1]-abs(x-p[0])*(1.0+2.5*(abs(x)>abs(p[0]) and abs(p[0])>3)) for p in peaks]+[1.6])
for j in range(M+1):
    for i in range(N+1):
        x = -4.6+9.3*i/N; T = top(x)+.13*noise.noise(Vector((x*3, 1, 0))); t = j/M; z = 1.2+(T-1.2)*t
        ridge = min(abs(x-p[0]) for p in peaks)
        y = 2.1-1.0*(1-t)-.5*max(0, .8-ridge)*(1-t*.6)-(.55*abs(noise.noise(Vector((x*1.7+z*.5, z*.9, 3))))+.22*abs(noise.noise(Vector((x*4-z, z*2.2, 8)))))*min(1,(1-t)*5)-.1*(1-min(1,(1-t)*14))
        vs.append((x, y+1.1, z))
for j in range(M):
    for i in range(N):
        a = j*(N+1)+i; fs.append((a, a+1, a+N+2, a+N+1))
o = mesh(vs, fs, mount, 0); o.data.materials.append(snow)
for p in o.data.polygons:
    c = p.center
    if c.z > 4.15+.75*noise.noise(Vector((c.x*1.7, 5, 0)))+.35*noise.noise(Vector((c.x*6, c.z*2, 0))): p.material_index = 1
    p.use_smooth = True

# hill the palace sits on
prism([(-4.7,.2),(-3.6,-.35),(-1.5,-.6),(1.6,-.6),(3.7,-.3),(4.75,.3),(4.8,1.5),(3.5,1.9),(-3.6,1.9),(-4.8,1.4)], -.9, 2.2, rock, .3)

# palace, left to right
tower(-3.55, .1, 1.5, 1.35, 1.3, 2.35, wall, 4)                           # Torre de la Vela
box(-3.55, .1, 4.05, .5, .3, .55, wall2); arch(-3.55, -.08, 4.12, .22, .34, hole); hiproof(-3.55, .1, 4.6, .62, .42, .2, roof, .5)
for dx in (-.3, .3): arch(-3.55+dx, -.56, 2.9, .22, .48, hole)
box(-2.2, .35, 1.4, 1.9, .9, 1.35, wall2); crenel(-2.2, .35, 2.75, 1.9, .9, 7, wall2, .16, .18)
for i in range(3): arch(-2.75+i*.55, -.12, 1.95, .2, .42, hole)
box(-1.35, .9, 1.6, 1.5, 1, 1.9, wall); hiproof(-1.35, .9, 3.5, 1.75, 1.3, .5, roof)
for i in range(3): arch(-1.75+i*.42, .38, 2.95, .2, .38, hole)
tower(.55, -.1, 1.2, 2.05, 1.7, 3.55, wall2, 7)                           # Torre de Comares
for i in range(3):
    X = -.05+i*.6; box(X, -.97, 2.62, .5, .08, .98, trim, .02); arch(X, -1.0, 2.68, .34, .8, hole); rod((X, -1.12, 2.68), (X, -1.12, 3.2), .025, trim)
for i in range(5): arch(-.19+i*.37, -.95, 3.9, .15, .32, hole)
box(2.35, .3, 1.4, 1.75, 1.1, 1.75, wall); hiproof(2.35, .3, 3.15, 2.0, 1.4, .55, roof)
box(2.35, -.28, 2.0, 1.5, .08, .72, trim, .02)
for i in range(4): arch(1.8+i*.37, -.3, 2.04, .27, .6, hole)
for i in range(3): arch(1.95+i*.4, -.27, 2.82, .15, .24, hole)
tower(3.85, .3, 1.4, 1.15, 1.1, 2.15, wall2, 4)
for dx in (-.22, .22): arch(3.85+dx, -.27, 2.65, .2, .46, hole)
# lower ramparts
for x0, x1, zz in ((-4.3, -.6, 1.45), (-.6, 1.8, 1.2), (1.8, 4.5, 1.4)):
    w = x1-x0; box((x0+x1)/2, -1.0, .5, w, .4, zz-.5+.15, wall); crenel((x0+x1)/2, -1.0, zz+.15, w, .4, int(w/.36), wall, .17, .16)

# woods
for i in range(80):
    x = R.uniform(-4.55, 4.55); e = 1-(abs(x)/4.9)**3; z = R.uniform(-.55, .8)*e+.3*(1-e)
    blob(x, -1.35-R.random()*.35+z*.25, z, R.uniform(.3, .5), R.choice([green, green, green2]), amp=.55, freq=3.6, seed=i)
for x, h, w in ((-4.55,2.5,.26),(-2.75,1.9,.22),(-2.3,2.3,.24),(-.95,2.6,.26),(1.75,2.4,.25),(3.05,2.0,.22),(4.45,2.7,.27),(4.85,1.9,.22)):
    cypress(x, -1.45, .3, h, w, cyp, x)
shoot(sys.argv[1], int(sys.argv[2]), 10.8, 9, (0, 0, 3), int(sys.argv[3]), .82)
