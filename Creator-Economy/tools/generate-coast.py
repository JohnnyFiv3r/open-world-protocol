#!/usr/bin/env python3
"""Build the proposed Meridian Head coast and check the serialized GLB.

Requires Python 3.8+ with only the standard library. Run from any directory.
The three outputs are written beside this script. No network or other input.
Primitive 0 is the solid brass bell. Rotate its vertices around PIVOT on AXIS.
"""
import hashlib
import json
from math import cos, pi, sin, sqrt
from pathlib import Path
from random import Random
from struct import pack, unpack_from, iter_unpack


OUTPUT = Path(__file__).resolve().parent
COAST = "https://coast.example/world.json"
HARBOR = "https://harbor.example/world.json"
NORTH = {"id": "north", "revision": 1, "origin_mm": [0, 0, 0], "outward": "+z"}
SOUTH = {"id": "south", "revision": 1, "origin_mm": [10000, 2000, 0], "outward": "-z"}
JOIN = "harbor-coast-1"
PIVOT = (3.25, 2.45, -12)
AXIS = (sqrt(.75), 0, .5)
USE = (2.4, 0, -10.7)
SPAWNS = [(4.7, 0, -10.4), (-2.8, 0, -10.2), (1.2, 0, -14.4)]

# Artist swatches are sRGB. The GLB stores linear RGB.
PALETTE = {
    "bell": "ffb22d", "sand": "dfc49c", "light": "ecd5ae", "beige": "d9bc94",
    "curb": "af9278", "slate": "426078", "dark": "20344a", "ink": "142636",
    "gold": "f5a737", "cream": "fff2d7", "white": "fffaf0", "mortar": "d8d8cf",
    "teal": "248d89", "patina": "39afa3", "deep": "15606b", "glass": "5ac7d3",
    "red": "de5036", "bark": "834834", "oak": "b56e43", "rock": "657280",
    "chalk": "91999b", "grass": "87b54d", "olive": "638d49", "lime": "b7cd58",
    "leaf": "287259", "pine": "174e48", "sea": "2687b0", "shoal": "38b6c2",
    "foam": "a7ede7", "mist": "96b8cc", "cloud": "f3fcff", "shadow": "bad3df"
}
GEO = {name: [] for name in PALETTE}
RNG = Random(1921)
TAU = 2*pi
UP = (0, 1, 0)
X = (1, 0, 0)
Z = (0, 0, 1)


def add(p, *others):
    x, y, z = p
    for a, b, c in others:
        x, y, z = x+a, y+b, z+c
    return x, y, z


def mul(p, k):
    x, y, z = p
    return x*k, y*k, z*k


def sub(p, q):
    return add(p, mul(q, -1))


def cross(p, q):
    x, y, z = p
    a, b, c = q
    return y*c-z*b, z*a-x*c, x*b-y*a


def dot(p, q):
    return sum(a*b for a, b in zip(p, q))


def unit(p):
    return mul(p, 1/sqrt(dot(p, p)))


def tri(color, a, b, c, normal=None):
    if normal and dot(cross(sub(b, a), sub(c, a)), normal) < 0:
        b, c = c, b
    GEO[color].extend([a, b, c])


def quad(color, a, b, c, d, normal=None):
    tri(color, a, b, c, normal)
    tri(color, a, c, d, normal)


def floor(color, x0, x1, z0, z1, y=0):
    quad(color, (x0,y,z0), (x0,y,z1), (x1,y,z1), (x1,y,z0), UP)


def box(color, center, xyz, right=X, up=UP, front=Z):
    # Right, up, front are a right-handed orthonormal frame.
    x, y, z = (mul(v, k/2) for v, k in zip((right, up, front), xyz))
    for a, b, n in ((x,y,z), (y,z,x), (z,x,y)):
        for sign in (-1, 1):
            mid = add(center, mul(n, sign))
            pts = [add(mid, mul(a,i), mul(b,j)) for i, j in ((-1,-1),(1,-1),(1,1),(-1,1))]
            quad(color, *pts, mul(n, sign))


def rad(angle):
    return sin(angle), 0, cos(angle)


def side(angle):
    return cos(angle), 0, -sin(angle)


def plane(direction):
    forward = unit(direction)
    right = unit(cross(X if abs(forward[1]) > .9 else UP, forward))
    return right, cross(forward, right), forward


def lathe(color, base, profile, n=12, axis=UP, phase=0, capped=True):
    """Each (height, radius) pair traces the outside from bottom to top."""
    right, up, forward = plane(axis)
    rays = [add(mul(right, cos(phase+i*TAU/n)), mul(up, sin(phase+i*TAU/n))) for i in range(n)]
    rings = []
    for h, r in profile:
        center = add(base, mul(forward, h))
        rings.append([add(center, mul(ray, r)) for ray in rays])
    for level, (lower, upper) in enumerate(zip(rings, rings[1:])):
        for i in range(n):
            j = (i+1) % n
            mat = color if isinstance(color, str) else color[i % len(color)]
            if profile[level][1] > 0:
                tri(mat, lower[i], lower[j], upper[j])
            if profile[level+1][1] > 0:
                tri(mat, lower[i], upper[j], upper[i])
    if capped:
        for k, sign in ((0, -1), (-1, 1)):
            h, r = profile[k]
            if r > 0:
                for i in range(1, n-1):
                    tri(color if isinstance(color, str) else color[0],
                        rings[k][0], rings[k][i], rings[k][i+1], mul(forward,sign))


def pole(color, start, end, r, n=7, top=None):
    axis = sub(end, start)
    lathe(color, start, [(0,r), (sqrt(dot(axis,axis)), r if top is None else top)], n, axis)


def boulder(color, p, size, n=6):
    """An irregular stone, shrub or cloud with triangulated shoulders."""
    x,y,z = p
    w,h,d = size
    phase = RNG.random()
    ring = []
    for i in range(n):
        angle = phase+i*TAU/n
        k = RNG.uniform(.82,1.14)
        ring.append((x+w*sin(angle)*k, y+h*RNG.uniform(-.3,.35), z+d*cos(angle)*k))
    for a, b in zip(ring, ring[1:]+ring[:1]):
        tri(color, a,b,(x+.11*w,y+h,z), UP)
        tri(color, b,a,(x,y-h,z-.18*d), (0,-1,0))


def avenue():
    # The pad is a single indivisible quad, and the foreground is left empty.
    floor("sand", -2, 2, -4, -2)
    # Cut limestone with darker margins and a flush compass rose.
    for i in range(8):
        z = -4-i
        for s in (-1,1):
            floor("curb", s*1.82, s*2, z-1, z)
            floor("light", s*1.75, s*1.82, z-1, z)
        cuts = [-1.75, -.5, .7, 1.75] if i%2 else [-1.75, -1.05, .18, 1.2, 1.75]
        for x0,x1 in zip(cuts, cuts[1:]):
            floor(RNG.choice(["sand","sand","light","beige"]), x0,x1,z-1,z)
    center = (0,0,-14)
    rings = [[] for _ in range(5)]
    for i in range(16):
        r = rad(TAU*i/16)
        for row, length in enumerate((1.47 if i%4 == 0 else .99 if i%2 == 0 else .48,
                                      1.5, 1.57, 1.7, 2/max(abs(r[0]), abs(r[2])))):
            p = add(center, mul(r, length))
            rings[row].append(tuple(round(v, 7) for v in p))
    for i in range(16):
        j = (i+1)%16
        tri("gold" if i%2 else "cream", center, rings[0][i], rings[0][j], UP)
        for k, color in enumerate(("slate","cream","deep","sand")):
            quad(color, rings[k][i], rings[k][j], rings[k+1][j], rings[k+1][i], UP)
    for s in (-1,1):
        for a,b in ((-16,-15),(-9,0)):
            floor("grass", s*2.24, s*10, a,b)
            floor("curb", s*2, s*2.24, a,b)
        floor("grass", s*6.6, s*10, -15,-9)
        floor("curb", s*6.4, s*6.6, -15,-9)
        for i in range(6):
            for j in range(3):
                x = 2+j*4.4/3
                floor(["sand","light","beige","sand"][(i+j)%4], s*x, s*(x+4.4/3), -15+i,-14+i)
    for i in range(10):
        for j in range(10):
            floor(RNG.choice(["sand","light","beige","sand"]), -8+i*1.6,-8+(i+1)*1.6,
                  -31+j*1.5,-31+(j+1)*1.5)
    floor("grass", -10,-8,-31,-16)
    floor("grass", 8,10,-31,-16)
    floor("grass", -10,10,-32,-31)


def bell():
    front = cross(AXIS, UP)
    origin = (PIVOT[0],0,PIVOT[2])

    def p(x,y,z=0):
        return add(origin, mul(AXIS,x), mul(UP,y), mul(front,z))

    def beam(color,x,y,z,w,h,d):
        box(color,p(x,y,z),(w,h,d),AXIS,UP,front)

    for s in (-1,1):
        a = s*.88
        beam("slate",a,.11,0,.42,.22,.69)
        beam("cream",a,.28,0,.33,.14,.37)
        beam("deep",a,1.54,0,.21,2.5,.24)
        beam("gold",a,.47,0,.24,.075,.27)
        beam("gold",a,2.58,0,.24,.075,.27)
        beam("teal",a,2.86,0,.24,.19,.26)
        lathe("gold",p(a,2.94),[(0,.16),(.08,.16),(.26,0)],6)
        pole("gold",p(a,2.45,-.15),p(a,2.45,.15),.072,8)
    beam("deep",0,2.76,0,2.36,.22,.32)
    beam("patina",0,2.895,0,2.42,.065,.36)
    beam("gold",0,2.69,.167,2.35,.034,.018)
    pole("dark",p(-1,2.45),p(1,2.45),.072,10)
    # Hollow casting with a rolled lip, ribbed shoulder, hanging clapper and ring.
    profile = [(-.82,.22),(-1.04,.46),(-1.10,.54),(-1.075,.59),(-1.01,.59),
               (-.98,.52),(-.88,.445),(-.82,.46),(-.795,.426),(-.52,.352),
               (-.36,.34),(-.32,.36),(-.29,.342),(-.215,.27),(-.165,.14),(-.145,.09)]
    lathe("bell",PIVOT,profile,16)
    lathe("bell",PIVOT,[(-.16,.085),(.03,.085),(.115,.05)],9)
    lathe("bell",PIVOT,[(-1.30,0),(-1.26,.083),(-1.18,.12),(-1.10,.083),
                         (-1.08,.04),(-.74,.04)],10)


def observatory():
    c = (-1,0,-24)
    n = 24
    def ring(mat, profile):
        lathe(mat,c,profile,n,phase=pi/n)
    ring("slate", [(-.06,5.45),(.38,5.45),(.52,5.18)])
    ring(["white","cream","white","white"],[(.49,5.1),(5.3,5.1)])
    ring("mortar",[(.5,5.22),(.72,5.22),(.76,5.1)])
    ring("teal",[(4.54,5.12),(4.75,5.12)])
    ring("gold",[(4.79,5.11),(4.88,5.11)])
    ring("slate",[(5.1,5.13),(5.37,5.72),(5.50,5.72)])
    ring("cream",[(5.5,5.74),(5.65,5.74)])
    # Gallery with continuous handrail.
    lathe("deep",c,[(6.45,5.51),(6.54,5.51),(6.54,5.41),(6.45,5.41),(6.45,5.51)],n,phase=pi/n,capped=False)
    for i in range(n):
        a = i*TAU/n
        direction, right = rad(a), side(a)
        def p(x,y,d):
            return add(c,mul(right,x),mul(UP,y),mul(direction,d))
        def relief(mat,x,y,d,w,h,t):
            box(mat,p(x,y,d),(w,h,t),right,UP,direction)
        pole("slate",p(0,5.64,5.43),p(0,6.47,5.43),.047,5)
        if i%2:
            relief("mortar",0,2.95,5.058,.34,4.35,.21)
            relief("cream",0,2.95,5.17,.18,4.35,.04)
            relief("cream",0,4.94,5.12,.58,.29,.22)
            continue
        if i == 0:
            # Double door set into a tall stone arch with a fanlight.
            for color,r,d in (("slate",1.23,5.08),("gold",1.105,5.104),
                              ("deep",1.035,5.13),("glass",.89,5.16)):
                for k in range(12):
                    a,b = pi*k/12,pi*(k+1)/12
                    tri(color, p(0,2.74,d),p(r*cos(a),2.74+r*sin(a),d),
                        p(r*cos(b),2.74+r*sin(b),d),direction)
            for s in (-1,1):
                relief("slate",s*1.14,1.37,5.16,.18,2.74,.42)
                relief("deep",s*.51,1.37,5.37,1.01,2.74,.18)
                relief("teal",s*.51,1.33,5.47,.76,2.22,.04)
                relief("gold",s*.137,1.19,5.505,.05,.36,.075)
                relief("cream",s*1.16,2.64,5.16,.36,.17,.45)
            relief("dark",0,2.745,5.28,2.22,.16,.48)
            for k in range(1,6):
                pole("deep",p(0,2.76,5.188),p(.91*cos(k*pi/6),2.76+.91*sin(k*pi/6),5.188),.028,5)
            continue
        # Brass-tipped windows with recessed blue glass.
        relief("slate",0,2.77,5.095,1.13,2.24,.13)
        relief("glass",0,2.77,5.17,.95,2.06,.04)
        relief("deep",0,2.77,5.235,.08,2.09,.1)
        relief("deep",0,2.93,5.235,1.02,.075,.1)
        relief("mortar",0,1.56,5.16,1.44,.18,.34)
        relief("gold",0,3.95,5.1,1.23,.12,.22)
    ring("dark",[(5.54,4.79),(6.18,4.79)])
    ring("gold",[(6.13,4.85),(6.31,4.85)])
    dome = [(6.28,4.74),(7.1,4.66),(8.07,4.35),(9.12,3.71),(10,2.74),
            (10.56,1.62),(10.8,.67),(10.83,0)]
    ring(["teal","teal","patina","teal","patina","patina"], dome)
    for i in range(12):
        a = i*TAU/12+pi/n
        for (h,r),(j,t) in zip(dome,dome[1:]):
            for s in [-1,1]:
                r0 = add(c,mul(rad(a),r+.025),mul(UP,h))
                r1 = add(c,mul(rad(a),t+.025),mul(UP,j))
                quad("deep", r0,r1,add(r1,mul(side(a),s*.045)),add(r0,mul(side(a),s*.045)),rad(a))
    ring("gold",[(10.76,.72),(10.92,.62),(11,.35)])
    ring("deep",[(10.97,.19),(11.48,0)])

    # Telescope emerges from an open housing on the seaward side.
    base = add(c,(0,6.38,0))
    scope = unit((.77,.56,.4))
    for mat,profile in [
        ("ink",[(4.10,1.34),(4.90,1.34),(5.18,1.13)]),
        ("gold",[(5.16,1.14),(5.40,1.14)]),
        ("dark",[(5.3,1.03),(9.8,.88)]),
        ("teal",[(5.72,1.04),(7.22,.975)]),
        ("gold",[(7.22,1.01),(7.44,1.01)]),
        ("gold",[(9.35,1.01),(9.52,1.01)]),
        ("deep",[(9.51,1.08),(10.19,1.08)]),
        ("gold",[(10.16,1.09),(10.28,1.09)]),
        ("ink",[(10.27,.93),(10.30,.93)]),
        ("glass",[(10.29,.81),(10.35,.78),(10.46,0)])]:
        lathe(mat,base,profile,14,scope)


def cliff_edge():
    # Wall of basalt with separate top cap triangles on the rocky lip.
    edge = [(10,0,-i*2) for i in range(16)]
    edge += [(10-i*2,0,-32) for i in range(10)]
    edge += [(-10,0,-32+i*2) for i in range(17)]
    outer, lower, foot = [], [], []
    for x,y,z in edge:
        dx,dz = (1 if x==10 else -1 if x==-10 else 0),(-1 if z==-32 else 0)
        pt = (x+dx*RNG.uniform(.35,1.8),-.16,z+dz*RNG.uniform(.7,1.9))
        outer.append(pt)
        lower.append(add(pt, (dx*RNG.uniform(-.4,.7), RNG.uniform(-3,-1.3), dz*.34)))
        foot.append(add(pt, (1.55*dx,-6,1.75*dz)))
    for i in range(len(edge)-1):
        j = i+1
        quad(RNG.choice(["olive","grass"]),edge[i],edge[j],outer[j],outer[i],UP)
        quad(RNG.choice(["rock","chalk"]),outer[i],outer[j],lower[j],lower[i],unit((edge[i][0],0,edge[i][2]+16)))
        quad(RNG.choice(["slate","rock"]),lower[i],lower[j],foot[j],foot[i],unit((edge[i][0],0,edge[i][2]+16)))
    # The water ends below the cliff, well below the level of the port.
    floor("sea",-240,240,-240,0,-5.5)
    for i in range(132):
        x,z = RNG.uniform(-75,75), RNG.uniform(-89,-.7)
        if abs(x) < 11 and z > -34:
            continue
        dx = RNG.uniform(.3,2.3)
        dz = RNG.uniform(.045,.29)
        y = RNG.uniform(-5.48,-5.42)
        quad(RNG.choice(["shoal","shoal","foam"]), (x-dx,y,z),(x,y,z+dz),
             (x+dx,y,z),(x,y,z-dz),UP)
    for s in (-1,1):
        for i in range(15):
            x,z = s*RNG.uniform(12,15),RNG.uniform(-34,-2.5)
            boulder(RNG.choice(["slate","rock","chalk"]),(x,-5,z),(1.5,1.9,1.2))
            floor("shoal",x-1.7,x+1.7,z-1.42,z+1.42,-5.47+i*.001)
    for i in range(14):
        x = (1 if i%2 else -1)*RNG.uniform(39,102)
        z = RNG.uniform(-116,-15)
        w = RNG.uniform(8,20)
        boulder("mist",(x,-6,z),(w,RNG.uniform(7,26),11),8)
    for x,z,height in [(-23,-15,7),(-33,-38,11),(-20,-34,5),(31,-17,4),(37,-19,6),(19,-47,6)]:
        b = (x,-5.48,z)
        lathe(["slate","rock","rock","chalk"],b,[(0,3.42),(height*.6,2.11),(height,1.62)],7)
        lathe("olive",b,[(height-.1,1.67),(height+.28,1.27)],7)
    # A daymark on a low islet.
    p = (27,-5.44,-42)
    for mat, profile in [
        ("rock", [(0,6.4),(3,4.7),(4.2,3.75)]),("grass",[(4.17,3.8),(4.4,3.6)]),
        ("white", [(4.38,1.52),(11,1.07)]), ("red",[(6.3,1.42),(7.89,1.31)]),
        ("red", [(9.22,1.25),(10.54,1.14)]), ("dark",[(11,1.46),(11.4,1.46)]),
        ("gold", [(11.4,.89),(12.82,.89)]), ("red",[(12.8,1.24),(13.9,0)])]:
        lathe(mat,p,profile,9)


def sailboat(x,z,angle,size):
    base = (x,-5.46,z)
    def local(dx,dy,dz=0):
        return add(base, mul(side(angle),dx*size),mul(UP,dy*size),mul(rad(angle),dz*size))
    pole("oak",local(0,0),local(0,5.6),size*.046,5)
    box("red",local(0,.22),(3.92*size,.4*size,1.1*size),side(angle),UP,rad(angle))
    box("cream",local(0,.47),(4.05*size,.1*size,1.12*size),side(angle),UP,rad(angle))
    tri("cream",local(-.1,5.37),local(-.1,1),local(-1.82,1.2))
    tri("white",local(.1,4.48),local(2.1,.78),local(.1,.85))
    tri("red",local(0,5.64),local(0,5.31),local(-1,5.52))
    tri("foam",local(-2,-.01,.44),local(-2,-.01,-.44),local(-6,-.01),UP)


def scenery():
    for x,z,a,size in ((17,-24,1,1.17), (32,-28,1,.81), (-20,-25,-.5,1), (-32,-14,0,.85)):
        sailboat(x,z,a,size)
    for x,y,z,k in [(-35,13,-60,1.4),(33,15,-91,1.8),(50,12,-37,1.2),(-60,10,-22,1.45),
                    (14,18,-60,.9),(5,13,-108,1),(-37,16,-107,1.6)]:
        for dx,dy,w,h in ((0,0,10,1.65),(-3,1.4,4.1,2.4),(1,2,4.3,3.1),(5,.6,3.3,2)):
            boulder("cloud", (x+dx*k,y+dy*k,z),(w*k,h*k,2.25*k))
    for x,y,z,w in [(-7,6,-15,.8),(-10,6.3,-16,.55),(12,7.3,-21,.7),
                    (14,7.85,-24,1),(14,8,-19,.75),(21,6.2,-37,.62)]:
        for s in (-1,1):
            a,b = (x,y,z),(x+s*w*.6,y+.34*w,z-.08)
            tri("white",a,b,(x+.58*s*w,y+.28*w,z+.25))
            tri("dark",b,(x+s*w,y+.14*w,z+.15),(x+.58*s*w,y+.28*w,z+.25))


def railing(a,b,n):
    v = sub(b,a)
    for i in range(n+1):
        p = add(a, mul(v,i/n))
        pole("oak",p,add(p,(0,1.06,0)),.112,6)
        pole("gold",add(p,(0,.96,0)),add(p,(0,1.03,0)),.119,6)
        if i == n:
            continue
        q = add(a, mul(v,(i+1)/n))
        m = mul(add(p,q),.5)
        pole("cream",add(p,(0,.88,0)),add(m,(0,.71,0)),.033,5)
        pole("cream",add(m,(0,.71,0)),add(q,(0,.88,0)),.033,5)


def cypress(x,z,h):
    p = (x,0,z)
    pole("bark",p,add(p,(0,h*.67,0)),.135,6,.089)
    for i,(y,s) in enumerate(((.18,.164),(.4,.133),(.62,.098))):
        lathe(["pine","leaf","leaf"] if i != 2 else ["leaf","olive"],p,
              [(h*y,h*s*.65),(h*(y+.11),h*s),(h*(y+.39),0)],7,phase=i*.43)


def garden():
    for s in (-1,1):
        railing((9.55*s,0,-1),(9.55*s,0,-16.2),6)
        for x,z,h in [(6.9,-3.46,4.5),(8.15,-6.1,3.5),(7.86,-14.88,4.92)]:
            cypress(x*s,z,h*.93 if s==1 else h)
        for j in range(22):
            x = s*RNG.uniform(3.3,8.66)
            z = RNG.uniform(-8.3,-.98)
            if j > 14:
                x = s*RNG.uniform(7.52,8.62)
                z = RNG.uniform(-15.5,-9)
            if j%5 == 0:
                boulder(RNG.choice(["chalk","rock"]),(x,.06,z),(.78,.55,.8))
            else:
                boulder(RNG.choice(["lime","leaf","olive"]),(x,.13,z),(.52,.43,.43))
                for k in range(3):
                    q = (x+.22*cos(k*2),RNG.uniform(.46,.62),z+.19*sin(k*2))
                    boulder(RNG.choice(["cream","gold","red"]),q,(.112,.1,.11),4)
        for z in (-3,-8.45):
            p = (s*2.71,0,z)
            for mat, profile in [
                    ("slate", [(0,.28),(.15,.28),(.29,.16),(.98,.16)]),
                    ("gold", [(.98,.17),(1.03,.17)]),("cream", [(1.03,.14),(1.38,.14)]),
                    ("deep", [(1.38,.22),(1.49,.09)])]:
                lathe(mat,p,profile,8)
    # Small stone waiting bench opposite the bell.
    for z in (-11.1,-12.9):
        box("slate",(-4.95,.21,z),(.53,.42,.18))
    for x in (-5.18,-4.93,-4.68):
        box("oak",(x,.49,-12),(.225,.14,2.87))
    for z in (-11.03,-12.97):
        box("slate",(-5.25,.77,z),(.13,.72,.11))
    box("oak",(-5.19,.93,-12),(.11,.27,2.85))


def lookout():
    # Timber extension on the right, a viewing instrument and a forked pennant.
    for i in range(18):
        floor(["oak","bark","oak","oak","oak"][i%5],7.8,12.9,-24.8+i*.41,-24.8+(i+1)*.41,.034)
    box("bark",(10.35,-.13,-21.11),(5.1,.28,7.38))
    for z in (-24.65,-17.58):
        pole("bark",(12.7,-5.69,z),(12.7,0,z),.26,7)
        railing((8.6,.034,z),(12.51,.034,z),2)
    railing((12.68,.034,-24.65),(12.68,.034,-17.58),3)
    p=(11.22,.04,-21.3)
    lathe("deep",p,[(0,.48),(.12,.38),(.14,.14),(1.53,.12)],8)
    lathe("gold",p,[(1.24,.15),(1.43,.15)],8)
    scope = unit((.95,.14,-.26))
    lathe("dark",add(p,(0,1.53,0)),[(-.61,.115),(.68,.222)],9,scope)
    lathe("gold",add(p,(0,1.53,0)),[(.58,.24),(.81,.24)],9,scope)
    p = (8.7,0,-25.73)
    pole("cream",p,add(p,(0,5.08,0)),.073,7,.048)
    lathe("gold",p,[(5.01,.12),(5.2,0)],6)
    for i,mat in enumerate(("red","white","red","white","red")):
        q = add(p,(.45*i,4.64-.023*i*i,0))
        end = add(p,(.45*(i+1),4.64-.023*(i+1)**2,0))
        pole(mat,q,end,.42-.05*i,7,.37-.05*i)


def linear(swatch):
    def convert(i):
        v = int(swatch[i:i+2],16)/255
        return round(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4, 6)
    return [convert(i) for i in (0,2,4)] + [1]


def build():
    RNG.seed(1921)
    for vertices in GEO.values():
        vertices.clear()
    avenue()
    bell()
    observatory()
    cliff_edge()
    scenery()
    garden()
    lookout()
    primitives, materials, views, accessors = [], [], [], []
    data = bytearray()
    for i,(name,vertices) in enumerate(GEO.items()):
        if not vertices:
            continue
        i = len(primitives)
        raw = b"".join(pack("<fff",*v) for v in vertices)
        coords = list(zip(*iter_unpack("<fff",raw)))
        primitives.append({"attributes":{"POSITION":i},"material":i,"mode":4})
        materials.append({"doubleSided":True,"pbrMetallicRoughness":{
            "baseColorFactor":linear(PALETTE[name]), "metallicFactor":0,"roughnessFactor":1}})
        views.append({"buffer":0,"byteOffset":len(data),"byteLength":len(raw),"target":34962})
        accessors.append({"bufferView":i,"componentType":5126,"count":len(vertices),"type":"VEC3",
                          "min":list(map(min,coords)),"max":list(map(max,coords))})
        data.extend(raw)
    doc = {"asset":{"version":"2.0"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0}],
           "meshes":[{"primitives":primitives}],"materials":materials,"buffers":[{"byteLength":len(data)}],
           "bufferViews":views,"accessors":accessors}
    js = json.dumps(doc,separators=(",",":"),allow_nan=False).encode()
    js += b" " * (-len(js)%4)
    return (pack("<4sIII4s",b"glTF",2,28+len(js)+len(data),len(js),b"JSON")+js+
            pack("<I4s",len(data),b"BIN\0")+data)


def check(glb):
    magic,v,size,length,kind = unpack_from("<4sIII4s",glb)
    assert magic == b"glTF" and v == 2 and size == len(glb) <= 4194304
    assert kind == b"JSON" and length%4 == 0 and length <= 65536
    obj = json.loads(glb[20:20+length])
    binary_length, kind = unpack_from("<I4s",glb,20+length)
    data = glb[28+length:]
    assert kind == b"BIN\0" and len(data) == binary_length == obj["buffers"][0]["byteLength"]
    prims = obj["meshes"][0]["primitives"]
    assert len(prims) == len(obj["accessors"]) == len(obj["materials"]) == len(obj["bufferViews"]) <= 32
    cursor = 0
    pad = []
    for i,prim in enumerate(prims):
        assert prim == {"attributes":{"POSITION":i},"material":i,"mode":4}
        acc,view = obj["accessors"][i],obj["bufferViews"][i]
        assert acc["bufferView"] == i and view["byteOffset"] == cursor
        size = view["byteLength"]
        assert acc["count"]*12 == size and size%36 == 0
        vertices = list(iter_unpack("<fff", data[cursor:cursor+size]))
        cursor += size
        assert acc["min"] == list(map(min,zip(*vertices))) and acc["max"] == list(map(max,zip(*vertices)))
        assert max(acc["max"]) <= 1000 and min(acc["min"]) >= -1000 and acc["max"][2] <= 0
        for a,b,c in zip(vertices[::3],vertices[1::3],vertices[2::3]):
            x,y,z = zip(a,b,c)
            normal = cross(sub(b,a),sub(c,a))
            assert dot(normal,normal) > 1e-14, (i,a,b,c)
            if min(x) < 2 and max(x) > -2 and max(z)>-16 and max(y)>=-.05 and min(y)<3:
                assert max(y) == min(y) == 0 and normal[1] > 0
                if max(z)>-4:
                    pad.append({a,b,c})
                    assert normal[1] == 8
            for px,_,pz in [USE]+SPAWNS:
                if min(y) < 2 and max(y) > .02:
                    assert (min(x)-px >= .35 or px-max(x)>=.35 or
                            min(z)-pz >= .35 or pz-max(z)>=.35), (px,pz,i,a,b,c)
    assert cursor == len(data) and cursor//36 <= 50000
    assert len(pad) == 2 and pad[0] | pad[1] == {(x,0,z) for x in (-2,2) for z in (-4,-2)}
    diagonal = list(pad[0] & pad[1])
    assert len(diagonal) == 2 and diagonal[0][0] != diagonal[1][0] and diagonal[0][2] != diagonal[1][2]
    print(f"{len(prims)} primitives, {cursor//36} triangles, {length} JSON bytes, {len(glb)} GLB bytes")
    print(f"Bell primitive 0, pivot {PIVOT}, axis {AXIS}, use point {USE}, spawns {SPAWNS}")


def main():
    glb = build()
    check(glb)
    sha = hashlib.sha256(glb).hexdigest()
    manifest = {"profile":"walk/0.1","world":COAST,"release":1,"scene":{"path":"coast.glb","sha256":sha},
                "ports":[{"edge":NORTH,"join":{"id":JOIN,"world":HARBOR,"edge":SOUTH}}]}
    reciprocal = {"id":JOIN,"world":COAST,"edge":NORTH}
    (OUTPUT/"coast.glb").write_bytes(glb)
    for name,value in (("world.json",manifest), ("reciprocal.json",reciprocal)):
        (OUTPUT/name).write_text(json.dumps(value,indent=2)+"\n",encoding="utf-8")
    print(f"{COAST} / {NORTH['id']} / {sha}")


if __name__ == "__main__":
    main()
