# Ladin Tepe Evleri - dış sahne (tek bina seti: kuşbakışı, drone, cephe, gece, iç mekân, manzara)
# blender -b -P scene_ext.py -- <mod> <gece 0/1> [başka argümanlar]
#   mod: still <kare> <gen> <spp> <çıktı>  |  seq <başla> <bitir> <gen> <spp>  |  json  |  interior <gen> <spp>  |  manzara <gen> <spp>
import bpy, sys, os, json, math, random
sys.path.insert(0, os.path.dirname(__file__))
import lib_scene as LS, lib_mat as M, lib_geo as G, lib_block as BL
from mathutils import Vector

A = LS.args()
MODE = A[0] if A else 'still'
NIGHT = len(A) > 1 and A[1] == '1'
HERE = os.path.dirname(__file__)
OUT = os.path.join(HERE, '..', 'render')
NF = 96  # drone kare sayısı

LS.reset()
M.NIGHT = NIGHT
if NIGHT:
    M.HAZE.update(col=(.03, .04, .07), dist=3800)
else:
    M.HAZE.update(col=(.60, .68, .80), dist=4200)

# ------------------------------------------------------------------ yardımcı gürültü
def vnoise(x, y, seed=0):
    def h(i, j):
        n = (i * 374761393 + j * 668265263 + seed * 982451653) & 0xffffffff
        n = (n ^ (n >> 13)) * 1274126177 & 0xffffffff
        return (n & 0xffff) / 65535.0
    i, j = math.floor(x), math.floor(y); fx, fy = x - i, y - j
    sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = h(i, j), h(i + 1, j), h(i, j + 1), h(i + 1, j + 1)
    return a + (b - a) * sx + (c - a) * sy + (a - b - c + d) * sx * sy

def fbm(x, y, oct=5, seed=0):
    s, amp, f = 0, .5, 1
    for o in range(oct):
        s += amp * vnoise(x * f, y * f, seed + o); amp *= .5; f *= 2.03
    return s

def sstep(a, b, x):
    t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)

PAD = (-100, 100, -85, 90)
def terrain_z(x, y):
    # site düzlüğü
    dx = max(PAD[0] - x, 0, x - PAD[1]); dy = max(PAD[2] - y, 0, y - PAD[3])
    d = math.hypot(dx, dy)
    blend = sstep(0, 120, d)
    n = fbm(x / 420, y / 420, 5, 3)
    road = 1 - sstep(8, 60, abs(y + 71))
    blend = blend * (1 - road)
    z = 0
    # körfeze doğru iniş (-y)
    if y < PAD[2]:
        z -= 38 * sstep(PAD[2], -620, y)
    # dağlara yükseliş (+y)
    z += .07 * max(0, y - PAD[3])
    z += 720 * sstep(700, 3800, y) * (.65 + .7 * fbm(x / 900, y / 900, 4, 9))
    z += (n - .5) * 60 * sstep(60, 400, d)
    return z * blend + 0 * (1 - blend)

# ------------------------------------------------------------------ dünya
if NIGHT:
    LS.world_night()
else:
    LS.world_day(.55, 26, 212)

root = G.coll('SITE')
proto = G.coll('PROTO', exclude=True)
tw = G.twig(proto)

# ---- arazi
def make_terrain():
    nx, ny = 208, 172
    x0, x1, y0, y1 = -2600, 2600, -760, 4400
    verts, faces, wf, wv = [], [], [], []
    for j in range(ny + 1):
        y = y0 + (y1 - y0) * j / ny
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            z = terrain_z(x, y)
            verts.append((x, y, z))
            dsite = math.hypot(max(abs(x) - 104, 0), max(PAD[2] - 2 - y, 0, y - PAD[3] - 4))
            nearroad = 1 - sstep(10, 22, abs(y + 71))
            camlane = 1 if (abs(x) < 90 and -260 < y < -60) else 0   # drone/cephe kamerası koridoru
            f = sstep(18, 60, dsite) * (1 if z > -30 else 0) * (1 - nearroad) * (1 - camlane)
            patch = fbm(x / 260, y / 260, 3, 21)
            fw = f * min(1, sstep(.30, .42, patch) + sstep(1500, 600, math.hypot(x, y)) * .8)
            wf.append(fw)
            vill = sstep(.6, .72, fbm(x / 500 + 9, y / 500, 3, 5)) * sstep(700, 1000, dsite) * (1 if -30 < z < 300 else 0) * (1 - fw)
            wv.append(vill)
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    ob = G.mesh_obj('terrain', verts, faces, M.terrain(forest_attr='forest'), root)
    for p in ob.data.polygons: p.use_smooth = True
    vg = ob.vertex_groups.new(name='forest'); vh = ob.vertex_groups.new(name='village')
    for i, w in enumerate(wf):
        if w > 0: vg.add([i], w, 'REPLACE')
    for i, w in enumerate(wv):
        if w > 0: vh.add([i], w, 'REPLACE')
    return ob

terr = make_terrain()
fc = G.make_forest_protos(proto)
G.scatter(terr, fc, .010, .85, 1.5, seed=11, rot='z', mask='forest', keep=True, collection=True)

# ---- yerleşim protoları (uzak evler / gece ışıkları)
hc = G.coll('HOUSES', proto)
cw = M.city_windows()
roofm = M.simple('roofclay', (.45, .18, .10), .8, vary=.15)
for k, (w, d, h) in enumerate(((9, 11, 6.5), (12, 9, 9.5), (10, 14, 8), (8, 10, 6))):
    G.furn1(f'h{k}', [(cw, -w / 2, -d / 2, -3, w / 2, d / 2, h)] + ([(roofm, -w / 2 - .4, -d / 2 - .4, h, w / 2 + .4, d / 2 + .4, h + 1.6)] if h < 12 else []), hc)
G.scatter(terr, hc, .0016, .8, 1.3, seed=31, rot='z', mask='village', keep=False, collection=True) if False else None
# ikinci GN değiştirici yerine ayrı kopya nesneye dağıt
tv = terr.copy(); tv.data = terr.data; tv.modifiers.clear(); tv.name = 'terrain_vill'; root.objects.link(tv)
G.scatter(tv, hc, .0006, .8, 1.3, seed=31, rot='z', mask='village', keep=False, collection=True)
if NIGHT:
    lc = G.coll('LAMPS', proto)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.1, location=(0, 0, 4))
    lp = bpy.context.active_object; lp.data.materials.append(M.emissive('farlamp', (1, .6, .28), 40)); G.link(lp, lc)
    tl = terr.copy(); tl.data = terr.data; tl.modifiers.clear(); tl.name = 'terrain_lamps'; root.objects.link(tl)
    G.scatter(tl, lc, .0012, .7, 1.2, seed=41, rot='z', mask='village', keep=False, collection=True)

# ---- körfez + karşı kıyı
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -5200, -36))
sea = bpy.context.active_object; sea.scale = (40000, 9600, 1); sea.data.materials.append(M.sea()); G.link(sea, root)
def far_shore():
    nx, ny = 160, 40
    x0, x1, y0, y1 = -14000, 14000, -10500, -4300
    verts, faces, wv = [], [], []
    for j in range(ny + 1):
        y = y0 + (y1 - y0) * j / ny
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            edge = sstep(-4300, -5200, y)
            z = -40 + edge * (30 + 320 * sstep(-5000, -9500, y) * fbm(x / 1800, y / 1800, 4, 77))
            verts.append((x, y, z))
            wv.append(sstep(-4500, -4900, y) * (1 - sstep(-7200, -8800, y)) * sstep(.35, .5, fbm(x / 1500, y / 1500, 3, 8)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    ob = G.mesh_obj('farshore', verts, faces, M.terrain('farterrain'), root)
    for p in ob.data.polygons: p.use_smooth = True
    vg = ob.vertex_groups.new(name='village')
    for i, w in enumerate(wv):
        if w > 0: vg.add([i], w, 'REPLACE')
    G.scatter(ob, hc, .0011, 1.0, 1.6, seed=51, rot='z', mask='village', keep=True, collection=True)
    if NIGHT:
        o2 = ob.copy(); o2.data = ob.data; o2.modifiers.clear(); root.objects.link(o2)
        G.scatter(o2, bpy.data.collections['LAMPS'], .0016, 1.2, 2.0, seed=61, rot='z', mask='village', keep=False, collection=True)
far_shore()

# ---- site zemini, yollar, avlu
grass = M.grass(); pav = M.paving(); asph = M.simple('asphalt', (.11, .11, .115), .85, vary=.15, scale=1.5, bumpstr=.2)
curb = M.simple('curb', (.62, .61, .58), .7, vary=.05)
site = G.MB()
site.box(grass, -100, -85, -.3, 100, 90, 0)
site.box(asph, -2600, -76, -.6, 2600, -66, .03)            # ön yol (körfez tarafı)
site.box(curb, -2600, -66, -.6, 2600, -63.5, .12)           # kaldırım
site.box(curb, -2600, -78.5, -.6, 2600, -76, .12)
site.box(grass, -2600, -96, -.8, 2600, -78.5, .0)
site.box(grass, -2600, -63.5, -.8, -100, -48, .0); site.box(grass, 100, -63.5, -.8, 2600, -48, .0)
site.box(asph, -96, -63.5, -.28, 96, -52, .02)            # misafir otoparkı
for i in range(-46, 47, 3):
    site.box(curb, i * 2 - .06, -63.4, .02, i * 2 + .06, -58, .03)
site.box(pav, -70, -52, -.28, 70, -32, .04)               # B önü meydan
site.box(pav, -6, -32, -.28, 6, -30, .04)
# avlu
site.box(pav, -46, -17, -.28, 46, -12, .04)
site.box(pav, -46, -12, -.28, -40, 70, .04); site.box(pav, 40, -12, -.28, 46, 70, .04)
site.box(pav, -40, 64, -.28, 40, 70, .04)
site.box(pav, -3, -12, -.28, 3, 64, .04)                   # orta aks
site.box(pav, -40, 24, -.28, 40, 30, .04)                 # çapraz aks
pool = M.water()
site.box(curb, -15.5, 3.5, -.28, 15.5, 12.5, .25)
site.box(pool, -15, 4, -.28, 15, 12, .2)
# oyun alanı (kauçuk zemin)
site.box(M.simple('rubber', (.55, .28, .2), .9, vary=.1), 16, 34, -.28, 34, 52, .05)
site.box(M.simple('rubber2', (.25, .42, .38), .9, vary=.1), 22, 40, .05, 30, 46, .07)
# pergola
tim = M.timber('timber', (.46, .28, .15))
for i in range(9):
    site.box(tim, -34 + i * 2.2, 40, 2.6, -33.8 + i * 2.2, 52, 2.8)
for (px, py) in ((-34, 40), (-34, 52), (-16.4, 40), (-16.4, 52)):
    site.box(tim, px - .12, py - .12, 0, px + .12, py + .12, 2.6)
site.box(pav, -36, 38, -.28, -14, 54, .05)
# banklar
for (bx, by) in ((-10, 18), (10, 18), (-10, -2), (10, -2), (-20, 27), (20, 27)):
    site.box(tim, bx - 1.0, by - .25, .42, bx + 1.0, by + .25, .48)
    site.box(curb, bx - .9, by - .2, 0, bx - .6, by + .2, .42); site.box(curb, bx + .6, by - .2, 0, bx + .9, by + .2, .42)
site.finish('site', root, bevel=.02)

# lambalar
lampmat = M.emissive('lampglow', (1, .72, .42), 30) if NIGHT else M.simple('lampoff', (.85, .84, .8), .3, vary=0)
blk = M.simple('matblack', (.03, .03, .03), .4, vary=0)
lpos = [(x, y) for x in (-43, 43) for y in (-5, 15, 35, 55)] + [(x, -14.5) for x in (-30, -10, 10, 30)] + [(x, 27) for x in (-25, 25)] + \
       [(x, -64.5) for x in range(-120, 121, 24)]
for (x, y) in lpos:
    G.cyl('lp', .06, 4.2, blk, root, (x, y, 0), 8)
    G.cyl('lh', .22, .25, lampmat, root, (x, y, 4.2), 16, .12)
if NIGHT:
    # lamba altı ışığı (az sayıda gerçek ışık)
    for (x, y) in lpos[::2]:
        ld = bpy.data.lights.new('pl', 'POINT'); ld.energy = 350; ld.color = (1, .72, .42); ld.shadow_soft_size = .3
        lo = bpy.data.objects.new('pl', ld); lo.location = (x, y, 4.0); root.objects.link(lo)

# ---- ağaçlar
tp = [G.make_tree(f'TREE{k}', h, r, 100 + k, proto, 11, tw) for k, (h, r) in enumerate(((10, 3.0), (12, 3.4), (8.5, 2.6)))]
cyp = [G.make_tree(f'CYP{k}', 8, .9, 300 + k, proto, 16, tw, cypress=True) for k in range(2)]
sh = [G.make_tree(f'SHRUB{k}', 1.5, 1.1, 200 + k, proto, 18, tw, shrub=True) for k in range(2)]
rnd = random.Random(5)
def place(colls, x, y, s=1.0):
    e = bpy.data.objects.new('t', None); e.instance_type = 'COLLECTION'; e.instance_collection = rnd.choice(colls)
    e.location = (x, y, 0); e.rotation_euler = (0, 0, rnd.uniform(0, 6.28)); e.scale = (s, s, s)
    root.objects.link(e)
tpos = [(-30, -6), (-20, 58), (30, -6), (20, 58), (-33, 20), (33, 20), (-24, 8), (24, 8), (-28, 46), (8, 52), (-8, 38), (36, 60), (-36, 62), (0, 58)]
tpos += [(x, -55.5) for x in (-92, -80, -68, 68, 80, 92)]              # otopark kenarı (cepheyi kapatmadan)
tpos += [(x, -81) for x in range(-400, 401, 16) if abs(x) > 36] + [(x, -58) for x in list(range(-400, -110, 18)) + list(range(110, 401, 18))]                        # yol ağaçları
tpos += [(x, y) for x in (-90, -78) for y in range(-40, 80, 14)] + [(x, y) for x in (78, 90) for y in range(-40, 80, 14)]
tpos += [(x, 82) for x in range(-90, 91, 12)]
for (x, y) in tpos:
    place(tp, x + rnd.uniform(-1, 1), y + rnd.uniform(-1, 1), rnd.uniform(.85, 1.15))
for k in range(90):
    ang = rnd.uniform(0, 6.28)
    x, y = rnd.uniform(-38, 38), rnd.uniform(-10, 62)
    if abs(x) < 4 or (-16 < x < 16 and 2 < y < 14) or (24 < y < 31) or (14 < x < 36 and 32 < y < 54) or (-37 < x < -13 and 37 < y < 55): continue
    place(sh, x, y, rnd.uniform(.7, 1.4))
for x in (-64, -58, -52, -46, -40, 40, 46, 52, 58, 64):
    place(cyp, x, -50.5, rnd.uniform(.85, 1.1))
for x in range(-66, 67, 4):                                             # B önü çit
    if abs(x) > 8: place(sh, x, -50.8, rnd.uniform(.6, .9))

# ---- arabalar
paint = [M.simple(f'paint{k}', c, .25, .6, vary=0) for k, c in enumerate(((.85, .85, .84), (.05, .05, .06), (.35, .36, .38), (.08, .14, .3), (.55, .08, .06), (.7, .7, .7)))]
cglass = M.simple('carglass', (.02, .02, .025), .05, vary=0); tyre = M.simple('tyre', (.02, .02, .02), .8, vary=0)
cars = G.coll('CARS', proto)
for k in range(6):
    G.furn1(f'car{k}', [(paint[k], -2.25, -.9, .3, 2.25, .9, .85), (cglass, -1.2, -.82, .85, 1.0, .82, 1.32), (paint[k], -1.0, -.75, 1.32, .85, .75, 1.38),
                        (tyre, -1.6, -.92, 0, -1.0, .92, .6), (tyre, 1.0, -.92, 0, 1.6, .92, .6)], cars)
carobs = [o for o in cars.objects]
for o in carobs:
    bm = o.modifiers.new('b', 'BEVEL'); bm.width = .09; bm.segments = 3; bm.limit_method = 'ANGLE'
for k, x in enumerate(range(-90, 91, 6)):
    if rnd.random() < .62 and abs(x) > 4:
        src = rnd.choice(carobs)
        cpy = src.copy(); cpy.location = (x + rnd.uniform(-.2, .2), -60.8, 0); cpy.rotation_euler = (0, 0, math.radians(90 + rnd.choice((0, 180))))
        root.objects.link(cpy)


# ---- bloklar
blocks = G.coll('BLOCKS')
segB = ['3+1', '2+1a', 'CORE', '2+1b', '1+1']
_, LB = BL.layout(segB)
SPECIAL = {(4, 0)}
B = BL.build_block('B', blocks, (-LB / 2, -30, 0), 0, segB, 6, top=['4+1', 'CORE', '4+1'], seed=7, special=SPECIAL, rear_bal=True)
segA = ['2+1a', '2+1b', 'CORE', '2+1a', '1+1']
_, LA = BL.layout(segA)
A_ = BL.build_block('A', blocks, (-46, -6, 0), 90, segA, 8, seed=8, rear_bal=True)
segC = ['1+1', '2+1a', 'CORE', '2+1b', '1+1']
_, LC = BL.layout(segC)
C_ = BL.build_block('C', blocks, (46, -6 + LC, 0), -90, segC, 6, seed=9, rear_bal=True)

# ---- mobilyalı örnek daire (B-41, 4. kat, salon)
f4z = BL.GH + 3 * BL.FH
sx0 = B['segs'][0][1]
uroot, urooms, UW, UH = G.build_unit('3+1', blocks, loc=BL.world_pt(B, sx0, .15, f4z), rot=0, mode='in', wall_h=BL.FH - .36, seed=4)

# ---- komşu yapılar
nb = random.Random(12)
for (x, y, w, d, h, r) in () and ((-190, 40, 16, 34, 24, 10), (-230, -20, 14, 28, 18, 0), (-175, 140, 30, 14, 30, 5), (200, 30, 18, 30, 21, -8),
                           (240, 110, 14, 26, 27, 0), (170, 160, 26, 14, 18, 15), (-60, 190, 34, 14, 15, 0), (60, 200, 34, 14, 21, 0),
                           (-300, 90, 14, 30, 15, 0), (310, -30, 14, 30, 24, 0), (0, 260, 40, 15, 18, 0), (-140, -140, 24, 12, 12, 0), (150, -150, 24, 12, 15, 0)):
    G.furn('nb', [(cw, -w / 2, -d / 2, -2, w / 2, d / 2, h), (M.simple('slab', (.9, .89, .86), .55, vary=.02), -w / 2 - .3, -d / 2 - .3, h, w / 2 + .3, d / 2 + .3, h + .9)],
           root, (x, y, terrain_z(x, y)), r, .05)

# ------------------------------------------------------------------ kameralar
mid_z = (BL.GH + 7 * BL.FH) / 2
P_START = Vector((-135, -300, 150)); T_START = Vector((0, 150, 0))
P_MID = Vector((-70, -215, 70)); T_MID = Vector((0, -20, 12))
P_END = Vector((0, -142, mid_z - 1.0)); T_END = Vector((0, -30, mid_z - 1.0))
cam = LS.camera('cam', tuple(P_START), tuple(T_START), lens=30)
tgt = bpy.data.objects.new('tgt', None); bpy.context.scene.collection.objects.link(tgt)
con = cam.constraints.new('TRACK_TO'); con.target = tgt; con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, NF
def key(f, p, t, lens, shift):
    cam.location = p; tgt.location = t; cam.data.lens = lens; cam.data.shift_x = shift
    cam.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f)
    cam.data.keyframe_insert('lens', frame=f); cam.data.keyframe_insert('shift_x', frame=f)
key(1, P_START, T_START, 26, 0)
key(int(NF * .55), P_MID, T_MID, 33, .03)
key(NF, P_END, T_END, 40, .085)

def floor_polys():
    """Son karede B Blok kat bantları (ekran oranı 0-1)."""
    sc.frame_set(NF)
    res = []
    lay = B['segs']; xa = lay[0][1]; xb = lay[-1][2]
    for (f, z0, zt) in B['floors']:
        if f == 7:
            xa2 = B['top'][0][1]; xb2 = B['top'][-1][2]
        else:
            xa2, xb2 = xa, xb
        pts = [BL.world_pt(B, xa2, .1, z0 - .1), BL.world_pt(B, xb2, .1, z0 - .1), BL.world_pt(B, xb2, .1, zt + .2), BL.world_pt(B, xa2, .1, zt + .2)]
        res.append({'f': f, 'pts': LS.project(cam, pts)})
    return res

def pins_track():
    pts = {
        'A': BL.world_pt(A_, LA / 2, 6.5, A_['top_z'] + 2),
        'B': BL.world_pt(B, LB / 2, 6.5, B['top_z'] + 2),
        'C': BL.world_pt(C_, LC / 2, 6.5, C_['top_z'] + 2),
        'avlu': (0, 30, 3),
    }
    tr = {k: [] for k in pts}
    for f in range(1, NF + 1):
        sc.frame_set(f)
        for k, p in pts.items():
            tr[k].append(LS.project(cam, [p])[0])
    return tr

if MODE == 'json':
    LS.render_setup(1600, 900, 8)
    data = {'nf': NF, 'floors': floor_polys(), 'pins': pins_track()}
    json.dump(data, open(os.path.join(OUT, 'journey.json'), 'w'), separators=(',', ':'))
    print('OK json')
elif MODE == 'still':
    f = int(A[2]); w = int(A[3]); spp = int(A[4]); name = A[5]
    LS.render_setup(w, int(w * 9 / 16), spp)
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, name)
    bpy.ops.render.render(write_still=True)
    print('OK still')
elif MODE == 'seq':
    a, b, w, spp = int(A[2]), int(A[3]), int(A[4]), int(A[5])
    LS.render_setup(w, int(w * 9 / 16), spp, persistent=True)
    sc.frame_start, sc.frame_end = a, b
    sc.render.filepath = os.path.join(OUT, 'seq_night' if NIGHT else 'seq_day', '####')
    bpy.ops.render.render(animation=True)
    print('OK seq')
elif MODE in ('interior', 'manzara'):
    w, spp = int(A[2]), int(A[3])
    LS.render_setup(w, int(w * 3 / 4) if MODE == 'interior' else int(w * 3 / 4), spp)
    cam.constraints.clear(); cam.animation_data_clear(); cam.data.animation_data_clear(); cam.data.shift_x = 0
    if MODE == 'interior':
        p = BL.world_pt(B, sx0 + 6.0, .15 + 4.45, f4z + 1.32)
        t = BL.world_pt(B, sx0 + 1.2, .15 - 5.0, f4z + 1.05)
        cam.data.lens = 17
        name = 'interior-night.png' if NIGHT else 'interior.png'
    else:
        x1 = B['segs'][1][1]; z5 = BL.GH + 4 * BL.FH
        p = BL.world_pt(B, x1 + 2.2, -.6, z5 + 1.55)
        t = BL.world_pt(B, x1 - 1.0, -30, z5 - 2.5)
        cam.data.lens = 22
        name = 'manzara-night.png' if NIGHT else 'manzara.png'
    cam.location = p
    cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, name)
    bpy.ops.render.render(write_still=True)
    print('OK', MODE)
elif MODE == 'save':
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'ladin-tepe.blend'))
