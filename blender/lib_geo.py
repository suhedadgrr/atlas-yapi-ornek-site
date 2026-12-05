# Ladin Tepe Evleri - geometri: kutu birleştirici, blok üretici, daire planı + mobilya, ağaç, arazi, GN dağıtım
import bpy, math, random
from mathutils import Vector, Matrix
import lib_mat as M

S = 0.105  # plan birimi -> metre

TYPES = {
  '1+1': dict(w=100, h=64, rooms=[('Salon + açık mutfak',0,0,58,40,'live'),('Yatak odası',58,0,42,40,'bed'),('Antre',0,40,30,24,'hall'),('Banyo',30,40,26,24,'wet'),('Balkon',56,40,44,24,'bal')]),
  '2+1a': dict(w=110, h=70, rooms=[('Salon',0,0,58,42,'live'),('Mutfak',0,42,30,28,'wet'),('Antre',30,42,28,28,'hall'),('Yatak odası 1',58,0,52,34,'bed'),('Yatak odası 2',58,34,30,36,'bed'),('Banyo',88,34,22,20,'wet'),('Balkon',88,54,22,16,'bal')]),
  '2+1b': dict(w=110, h=70, rooms=[('Salon',52,0,58,42,'live'),('Mutfak',80,42,30,28,'wet'),('Antre',52,42,28,28,'hall'),('Yatak odası 1',0,0,52,34,'bed'),('Yatak odası 2',22,34,30,36,'bed'),('Banyo',0,34,22,20,'wet'),('Balkon',0,54,22,16,'bal')]),
  '3+1': dict(w=120, h=76, rooms=[('Salon',0,0,62,44,'live'),('Mutfak',0,44,32,32,'wet'),('Antre',32,44,30,32,'hall'),('Ebeveyn yatak',62,0,58,30,'bed'),('Ebeveyn banyo',62,30,20,18,'wet'),('Yatak odası 2',82,30,38,24,'bed'),('Yatak odası 3',82,54,38,22,'bed'),('Banyo',62,48,20,28,'wet')]),
  '4+1': dict(w=130, h=94, rooms=[('Salon',0,0,70,46,'live'),('Mutfak',0,46,34,34,'wet'),('Antre',34,46,26,34,'hall'),('Ebeveyn yatak',70,0,60,32,'bed'),('Ebeveyn banyo',70,32,22,18,'wet'),('Yatak odası 2',92,32,38,24,'bed'),('Yatak odası 3',92,56,38,24,'bed'),('Yatak odası 4',60,50,32,30,'bed'),('Teras',0,80,130,14,'bal')]),
}

# ------------------------------------------------------------------ yardımcılar
def coll(name, parent=None, exclude=False):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    p = parent or bpy.context.scene.collection
    if c.name not in [x.name for x in p.children]:
        p.children.link(c)
    if exclude:
        lc = find_layer_coll(bpy.context.view_layer.layer_collection, c.name)
        if lc: lc.exclude = True
    return c

def find_layer_coll(lc, name):
    if lc.collection.name == name: return lc
    for ch in lc.children:
        r = find_layer_coll(ch, name)
        if r: return r

def link(obj, c):
    for uc in list(obj.users_collection): uc.objects.unlink(obj)
    c.objects.link(obj)

def mesh_obj(name, verts, faces, mat, c, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    me.materials.append(mat)
    c.objects.link(ob)
    return ob

class MB:
    """Malzemeye göre kutu toplayıcı -> az sayıda nesne."""
    def __init__(self): self.d = {}
    def box(self, mat, x0, y0, z0, x1, y1, z1):
        if x0 > x1: x0, x1 = x1, x0
        if y0 > y1: y0, y1 = y1, y0
        if z0 > z1: z0, z1 = z1, z0
        v, f = self.d.setdefault(mat, ([], []))
        i = len(v)
        v += [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
        f += [(i,i+3,i+2,i+1),(i+4,i+5,i+6,i+7),(i,i+1,i+5,i+4),(i+1,i+2,i+6,i+5),(i+2,i+3,i+7,i+6),(i+3,i,i+4,i+7)]
    def finish(self, name, c, loc=(0,0,0), rot=0.0, bevel=0.012):
        obs = []
        for mat, (v, f) in self.d.items():
            ob = mesh_obj(f'{name}_{mat.name}', v, f, mat, c)
            ob.location = loc; ob.rotation_euler = (0, 0, math.radians(rot))
            if bevel and 'glass' not in mat.name and 'sheer' not in mat.name:
                bm = ob.modifiers.new('bev', 'BEVEL'); bm.width = bevel; bm.segments = 2; bm.limit_method = 'ANGLE'
                bm.harden_normals = False
            obs.append(ob)
        return obs

def furn1(name, parts, c, loc=(0, 0, 0), rot=0.0):
    """Çok malzemeli tek nesne (koleksiyon örneklemesi için)."""
    v, f, mi, mats = [], [], [], []
    for p in parts:
        mat = p[0]
        if mat not in mats: mats.append(mat)
        x0, y0, z0, x1, y1, z1 = p[1:]
        i = len(v)
        v += [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
        f += [(i,i+3,i+2,i+1),(i+4,i+5,i+6,i+7),(i,i+1,i+5,i+4),(i+1,i+2,i+6,i+5),(i+2,i+3,i+7,i+6),(i+3,i,i+4,i+7)]
        mi += [mats.index(mat)] * 6
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    for m in mats: me.materials.append(m)
    for k, p in enumerate(me.polygons): p.material_index = mi[k]
    ob = bpy.data.objects.new(name, me); c.objects.link(ob); ob.location = loc; ob.rotation_euler = (0, 0, math.radians(rot))
    return ob

def furn(name, parts, c, loc, rot=0.0, bevel=.015):
    """parts: [(mat, x0,y0,z0,x1,y1,z1)] yerel; tek nesne/malzeme başına."""
    mb = MB()
    for p in parts: mb.box(*p)
    return mb.finish(name, c, loc, rot, bevel)

def cyl(name, r, h, mat, c, loc, verts=24, r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r if r2 is None else r2, depth=h, location=(loc[0], loc[1], loc[2] + h / 2))
    ob = bpy.context.active_object; ob.name = name
    ob.data.materials.append(mat); link(ob, c)
    for p in ob.data.polygons: p.use_smooth = True
    return ob

# ------------------------------------------------------------------ GN dağıtıcı
def sk(socks, name, typ):
    for s in socks:
        if s.name == name and s.type == typ: return s
    raise KeyError((name, typ, [(s.name, s.type) for s in socks]))

def scatter(target, inst, density, smin, smax, seed=0, rot='z', mask=None, keep=True, collection=False):
    seed = int(seed) % 100000
    """target yüzeyine inst (nesne/koleksiyon) dağıt. mask: vertex group adı."""
    ng = bpy.data.node_groups.new(f'sc_{target.name}', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    n = ng.nodes; l = ng.links
    gi = n.new('NodeGroupInput'); go = n.new('NodeGroupOutput')
    ds = n.new('GeometryNodeDistributePointsOnFaces'); ds.distribute_method = 'RANDOM'
    ds.inputs['Density'].default_value = density; ds.inputs['Seed'].default_value = seed
    l.new(gi.outputs[0], ds.inputs['Mesh'])
    if mask:
        na = n.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT'; na.inputs['Name'].default_value = mask
        mm = n.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = density
        l.new([s for s in na.outputs if s.name == 'Attribute' and s.enabled][0], mm.inputs[0])
        l.new(mm.outputs[0], sk(ds.inputs, 'Density', 'VALUE'))
    io = n.new('GeometryNodeInstanceOnPoints')
    l.new(ds.outputs['Points'], io.inputs['Points'])
    if collection:
        ci = n.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = inst
        ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
        l.new(ci.outputs[0], io.inputs['Instance']); io.inputs['Pick Instance'].default_value = True
        ri = n.new('FunctionNodeRandomValue'); ri.data_type = 'INT'; sk(ri.inputs, 'Min', 'INT').default_value = 0; sk(ri.inputs, 'Max', 'INT').default_value = 99
        ri.inputs['Seed'].default_value = seed + 7
        l.new(sk(ri.outputs, 'Value', 'INT'), io.inputs['Instance Index'])
    else:
        oi = n.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = inst; oi.inputs['As Instance'].default_value = True
        l.new(oi.outputs['Geometry'], io.inputs['Instance'])
    rv = n.new('FunctionNodeRandomValue'); rv.data_type = 'FLOAT_VECTOR'; rv.inputs['Seed'].default_value = seed + 3
    if rot == 'z':
        sk(rv.inputs, 'Min', 'VECTOR').default_value = (0, 0, 0); sk(rv.inputs, 'Max', 'VECTOR').default_value = (0, 0, 6.283)
    else:
        sk(rv.inputs, 'Min', 'VECTOR').default_value = (0, 0, 0); sk(rv.inputs, 'Max', 'VECTOR').default_value = (6.283, 6.283, 6.283)
    l.new(sk(rv.outputs, 'Value', 'VECTOR'), io.inputs['Rotation'])
    rs = n.new('FunctionNodeRandomValue'); rs.data_type = 'FLOAT'; rs.inputs['Seed'].default_value = seed + 5
    sk(rs.inputs, 'Min', 'VALUE').default_value = smin; sk(rs.inputs, 'Max', 'VALUE').default_value = smax
    l.new(sk(rs.outputs, 'Value', 'VALUE'), io.inputs['Scale'])
    if keep:
        j = n.new('GeometryNodeJoinGeometry'); l.new(gi.outputs[0], j.inputs[0]); l.new(io.outputs[0], j.inputs[0]); l.new(j.outputs[0], go.inputs[0])
    else:
        l.new(io.outputs[0], go.inputs[0])
    md = target.modifiers.new('scatter', 'NODES'); md.node_group = ng
    return md

# ------------------------------------------------------------------ ağaçlar
def twig(c):
    """Yaprak dalı: 5 küçük yaprak düzlemi."""
    if bpy.data.objects.get('TWIG'): return bpy.data.objects['TWIG']
    v, f = [], []
    rnd = random.Random(4)
    for k in range(5):
        a = rnd.uniform(0, 6.28); e = rnd.uniform(-.6, .6)
        cx, cy, cz = rnd.uniform(-.08, .08), rnd.uniform(-.08, .08), rnd.uniform(-.06, .06)
        dx, dy = math.cos(a) * .09, math.sin(a) * .09
        px, py = -math.sin(a) * .045, math.cos(a) * .045
        i = len(v)
        v += [(cx - dx - px, cy - dy - py, cz - e * .05), (cx + dx - px, cy + dy - py, cz + e * .05),
              (cx + dx + px, cy + dy + py, cz + e * .05), (cx - dx + px, cy - dy + py, cz - e * .05)]
        f.append((i, i + 1, i + 2, i + 3))
    ob = mesh_obj('TWIG', v, f, M.leaf(), c)
    return ob

def crown_shells(name, r, sz, c, seed, clumps=True):
    """Düzensiz taç: ana küre + yan kümeler, iç içe kabuklar (yaprak dağıtım yüzeyi)."""
    obs = []
    rnd = random.Random(seed)
    spots = [(0, 0, 0, 1.0)]
    if clumps:
        for k in range(4):
            a = rnd.uniform(0, 6.28); d = r * rnd.uniform(.45, .7)
            spots.append((math.cos(a) * d, math.sin(a) * d, rnd.uniform(-.35, .45) * r, rnd.uniform(.5, .72)))
    shells = []
    for (ox, oy, oz, rf) in spots:
        for f in ((.6, 1.0) if rf < 1 else (.55, .8, 1.0)):
            shells.append((ox, oy, oz, r * rf * f))
    for k, (ox, oy, oz, rr) in enumerate(shells):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=rr, location=(ox, oy, oz))
        ob = bpy.context.active_object; ob.scale = (1, 1, sz)
        f = k
        tex = bpy.data.textures.new(f'cl{seed}{k}', 'CLOUDS'); tex.noise_scale = r * .45
        d = ob.modifiers.new('d', 'DISPLACE'); d.texture = tex; d.strength = r * .5; d.mid_level = .5
        bpy.ops.object.modifier_apply(modifier='d')
        obs.append(ob)
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    ob = bpy.context.active_object; ob.name = name
    bpy.ops.object.transform_apply(scale=True)
    link(ob, c)
    return ob

def make_tree(name, h, r, seed, c, leafdens=11, twig_ob=None, shrub=False, cypress=False):
    """Detaylı ağaç prototipi (koleksiyon). Gövde + dallar + yaprak kabuğu."""
    tc = coll(name, c)
    rnd = random.Random(seed)
    bark = M.simple('bark', (.16, .12, .09), .9, vary=.25, scale=20, bumpstr=.4)
    if cypress:
        t = cyl(name + '_trunk', .12, 1.2, bark, tc, (0, 0, 0), 8, .1)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=(0, 0, 0))
        cr = bpy.context.active_object; cr.scale = (r, r, h * .5)
        tex = bpy.data.textures.new(f'cy{seed}', 'CLOUDS'); tex.noise_scale = .5
        d = cr.modifiers.new('d', 'DISPLACE'); d.texture = tex; d.strength = .35
        bpy.ops.object.modifier_apply(modifier='d'); bpy.ops.object.transform_apply(scale=True)
        cr.name = name + '_crown'; link(cr, tc); cr.location = (0, 0, h * .5 + .6)
        cr.data.materials.append(M.leaf('cypleaf', (.02, .06, .025), (.05, .10, .04)))
        scatter(cr, twig_ob, leafdens * 2.2, .7, 1.2, seed=seed, rot='full', keep=False)
        return tc
    if not shrub:
        th = h * .5
        t = cyl(name + '_trunk', r * .085, th + r * .4, bark, tc, (0, 0, 0), 10, r * .05)
        for b in range(4):
            a = b * 1.57 + rnd.uniform(-.4, .4)
            bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=r * .045, radius2=r * .015, depth=r * .9,
                location=(math.cos(a) * r * .25, math.sin(a) * r * .25, th + r * .35))
            br = bpy.context.active_object; br.rotation_euler = (math.sin(a) * -.8, math.cos(a) * .8, 0)
            br.data.materials.append(bark); link(br, tc)
        cz = th + r * .75
    else:
        cz = r * .55
    cr = crown_shells(name + '_crown', r, .85 if not shrub else .7, tc, seed, clumps=not shrub)
    cr.location = (0, 0, cz)
    cr.data.materials.append(M.leaf())
    scatter(cr, twig_ob, leafdens, .8, 1.5, seed=seed, rot='full', keep=False)
    return tc

def make_forest_protos(c):
    """Uzak/yakın orman: ladin (katmanlı koni) ağırlıklı + birkaç yapraklı."""
    fc = coll('FOREST', c)
    fl = M.leaf('forestleaf', (.025, .06, .02), (.07, .12, .04))
    con = M.leaf('conifer', (.010, .030, .016), (.03, .065, .03))
    for k in range(2):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=3.0, location=(0, 0, 5.5))
        ob = bpy.context.active_object; ob.scale = (1, 1, 1.1)
        tex = bpy.data.textures.new(f'fo{k}', 'CLOUDS'); tex.noise_scale = 1.4
        d = ob.modifiers.new('d', 'DISPLACE'); d.texture = tex; d.strength = 1.5
        ob.data.materials.append(fl); ob.name = f'fb{k}'; link(ob, fc)
    for k in range(4):
        parts = []
        h = 13 + k * 2.5
        tiers = 5
        objs = []
        for t in range(tiers):
            r = 2.8 * (1 - t / (tiers + .5)) * (1 + .08 * k)
            z = 1.5 + t * h / (tiers + 1.2)
            bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=r, radius2=r * .15, depth=h / tiers * 1.7, location=(0, 0, z + h / tiers * .85))
            objs.append(bpy.context.active_object)
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join()
        ob = bpy.context.active_object; ob.data.materials.append(con); ob.name = f'fc{k}'
        tex = bpy.data.textures.new(f'fcn{k}', 'CLOUDS'); tex.noise_scale = .7
        d = ob.modifiers.new('d', 'DISPLACE'); d.texture = tex; d.strength = .6
        link(ob, fc)
    return fc

# ------------------------------------------------------------------ daire planı (mobilyalı)
def room_type(name, t):
    if t == 'wet':
        return 'kitchen' if 'Mutfak' in name else 'bath'
    return t

def plan_rects(key, mirror=False):
    T = TYPES[key]
    rooms = []
    for (n, x, y, w, h, t) in T['rooms']:
        rooms.append(dict(name=n, x=x * S, y=y * S, w=w * S, h=h * S, t=room_type(n, t)))
    return rooms, T['w'] * S, T['h'] * S

def _shared(a, b):
    """İki oda arasındaki ortak kenar: (yön, koordinat, a0, a1)"""
    e = 1e-4
    out = []
    for (c1, c2) in ((a['x'] + a['w'], b['x']), (b['x'] + b['w'], a['x'])):
        if abs(c1 - c2) < e:
            lo = max(a['y'], b['y']); hi = min(a['y'] + a['h'], b['y'] + b['h'])
            if hi - lo > .5: out.append(('v', c1, lo, hi))
    for (c1, c2) in ((a['y'] + a['h'], b['y']), (b['y'] + b['h'], a['y'])):
        if abs(c1 - c2) < e:
            lo = max(a['x'], b['x']); hi = min(a['x'] + a['w'], b['x'] + b['w'])
            if hi - lo > .5: out.append(('h', c1, lo, hi))
    return out

def doors_for(rooms, W, H):
    gaps = []  # (yön, koordinat, merkez, genişlik)
    pref = {'hall': 0, 'live': 1, 'kitchen': 2, 'bed': 3, 'bath': 4, 'bal': 5}
    for r in rooms:
        if r['t'] == 'hall': continue
        cands = []
        for o in rooms:
            if o is r: continue
            for sh in _shared(r, o):
                cands.append((pref.get(o['t'], 9), o, sh))
        if not cands: continue
        cands.sort(key=lambda c: c[0])
        _, o, (d, c, lo, hi) = cands[0]
        span = hi - lo
        if {r['t'], o['t']} <= {'live', 'hall', 'kitchen'}:
            w = max(.9, span - .5)            # geniş açıklık
        elif r['t'] == 'bal' or o['t'] == 'bal':
            w = min(1.8, span - .4)
        else:
            w = .9
        gaps.append((d, c, (lo + hi) / 2, w))
    # giriş kapısı: antrenin dış kenarı
    for r in rooms:
        if r['t'] == 'hall':
            gaps.append(('h', r['y'] + r['h'], r['x'] + r['w'] / 2, 1.0))
    return gaps

def wall_runs(a, b, gaps_here):
    runs = [(a, b)]
    for (c, w) in gaps_here:
        g0, g1 = c - w / 2, c + w / 2
        nr = []
        for (s, e) in runs:
            if g1 <= s or g0 >= e: nr.append((s, e)); continue
            if g0 > s: nr.append((s, g0))
            if g1 < e: nr.append((g1, e))
        runs = nr
    return [(s, e) for (s, e) in runs if e - s > .02]

def build_unit(key, c, loc=(0, 0, 0), rot=0.0, mode='iso', wall_h=2.55, ceiling=None, mirror=False, seed=1):
    """mode: 'iso' (kesit maket) | 'in' (bina içi, ön cephe duvarı yok)."""
    rooms, W, H = plan_rects(key)
    gaps = doors_for(rooms, W, H)
    mb = MB()
    plaster = M.simple('plaster', (.80, .78, .74), .85, vary=.03, scale=6)
    cut = M.simple('wallcut', (.16, .16, .15), .7, vary=0)
    floor_m = {'live': M.wood_floor(), 'bed': M.wood_floor(), 'hall': M.wood_floor(),
               'kitchen': M.tiles('tiles_k', (.80, .79, .76), .6), 'bath': M.tiles('tiles_b', (.72, .71, .69), .3),
               'bal': M.timber('deck', (.40, .30, .22))}
    t2 = .06  # yarım duvar kalınlığı
    # döşeme tabanı (kesit plak)
    if mode == 'iso':
        slab = M.simple('slabcut', (.93, .92, .89), .8, vary=0)
        mb.box(slab, -.25, -.25, -.32, W + .25, H + .25, 0)
    for r in rooms:
        mb.box(floor_m[r['t']], r['x'], r['y'], 0, r['x'] + r['w'], r['y'] + r['h'], .012)
    wh = wall_h
    def wall(d, c0, a, b, ext):
        gh = [(g[2], g[3]) for g in gaps if g[0] == d and abs(g[1] - c0) < 1e-3]
        th = .13 if ext else t2
        for (s, e) in wall_runs(a, b, gh):
            if d == 'h':
                mb.box(plaster, s, c0 - th, 0, e, c0 + th, wh)
                if mode == 'iso': mb.box(cut, s, c0 - th, wh, e, c0 + th, wh + .005)
            else:
                mb.box(plaster, c0 - th, s, 0, c0 + th, e, wh)
                if mode == 'iso': mb.box(cut, c0 - th, s, wh, c0 + th, e, wh + .005)
        # kapı üstü lento
        for (cc, w) in gh:
            if mode == 'in' or True:
                if d == 'h': mb.box(plaster, cc - w / 2, c0 - th, 2.15, cc + w / 2, c0 + th, wh)
                else: mb.box(plaster, c0 - th, cc - w / 2, 2.15, c0 + th, cc + w / 2, wh)
    # kenarları topla (tekrarsız)
    edges = {}
    for r in rooms:
        x0, y0, x1, y1 = r['x'], r['y'], r['x'] + r['w'], r['y'] + r['h']
        for (d, c0, a, b) in (('h', y0, x0, x1), ('h', y1, x0, x1), ('v', x0, y0, y1), ('v', x1, y0, y1)):
            k = (d, round(c0, 3))
            edges.setdefault(k, []).append((a, b, r))
    glass_iso = M.glass('glass_iso', (.85, .9, .9), .35)
    bronze = M.simple('bronze', (.12, .10, .08), .35, .85, vary=0)
    rail = M.glass('railglass', (.8, .88, .88), .6)
    for (d, c0), segs in edges.items():
        # birleşik aralıklar
        segs.sort(key=lambda s: s[0])
        merged = []
        for a, b, r in segs:
            if merged and a <= merged[-1][1] + 1e-3: merged[-1][1] = max(merged[-1][1], b); merged[-1][2].append(r)
            else: merged.append([a, b, [r]])
        for a, b, rs in merged:
            ext = (d == 'h' and (abs(c0) < 1e-3 or abs(c0 - H) < 1e-3)) or (d == 'v' and (abs(c0) < 1e-3 or abs(c0 - W) < 1e-3))
            front = d == 'h' and abs(c0) < 1e-3
            if front:
                # cephe: boydan cam + bronz kayıt
                if mode == 'in': continue
                if mode == 'iso':
                    # kesit: ön cephe denizlik hizasında kesilir, içerisi görünür
                    mb.box(plaster, a, -.13, 0, b, 0, .42); mb.box(cut, a, -.13, .42, b, 0, .425)
                    continue
                n = max(2, round((b - a) / 1.35))
                mb.box(plaster, a, -.13, 0, b, .0, .1)
                mb.box(glass_iso, a, -.07, .1, b, -.05, wh - .1)
                mb.box(plaster, a, -.13, wh - .12, b, 0, wh)
                if mode == 'iso': mb.box(cut, a, -.13, wh, b, 0, wh + .005)
                for i in range(n + 1):
                    xx = a + (b - a) * i / n
                    mb.box(bronze, xx - .025, -.09, .1, xx + .025, -.03, wh - .1)
                continue
            # balkon dış kenarları: korkuluk
            if all(r['t'] == 'bal' for r in rs) and ext:
                if d == 'h':
                    mb.box(rail, a, c0 - .02, 0, b, c0 + .02, 1.0); mb.box(bronze, a, c0 - .03, 1.0, b, c0 + .03, 1.05)
                else:
                    mb.box(rail, c0 - .02, a, 0, c0 + .02, b, 1.0); mb.box(bronze, c0 - .03, a, 1.0, c0 + .03, b, 1.05)
                continue
            wall(d, c0, a, b, ext)
    for r in rooms:
        if r['t'] == 'hall':
            cx = r['x'] + r['w'] / 2; yy = r['y'] + r['h']
            mb.box(M.timber('walnut', (.30, .19, .11)), cx - .5, yy - .03, 0, cx + .5, yy + .03, 2.12)
    if ceiling is not None:
        mb.box(plaster, -.2, -.2, ceiling, W + .2, H + .2, ceiling + .25)
    obs = mb.finish(f'unit_{key}_{seed}', c, loc, rot, bevel=.004)
    # mobilya
    fobs = []
    rnd = random.Random(seed)
    for r in rooms:
        fobs += furnish(r, c, rnd)
    # mobilyaları birim dönüşümüne bağla
    root = bpy.data.objects.new(f'U_{key}_{seed}', None); c.objects.link(root)
    root.location = loc; root.rotation_euler = (0, 0, math.radians(rot))
    if mirror: root.scale = (-1, 1, 1)
    for o in fobs:
        o.parent = root
    for o in obs:
        o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); o.parent = root
    return root, rooms, W, H

# ------------------------------------------------------------------ mobilya
def furnish(r, c, rnd):
    x, y, w, h, t = r['x'], r['y'], r['w'], r['h'], r['t']
    out = []
    oak = M.timber('oak', (.55, .38, .22)); walnut = M.timber('walnut', (.30, .19, .11))
    sofa = M.fabric('sofa', (.46, .43, .39)); cush = M.fabric('cushion', (.36, .40, .34))
    rugm = M.fabric('rug', (.58, .52, .44)); linen = M.fabric('linen', (.92, .91, .88))
    throw = M.fabric('throw', (.55, .42, .30)); blk = M.simple('matblack', (.03, .03, .03), .4, vary=0)
    white = M.simple('lacquer', (.88, .87, .84), .3, vary=0); marble = M.simple('marble', (.90, .89, .86), .15, vary=.04, scale=2)
    steel = M.simple('steel', (.6, .6, .6), .25, 1.0, vary=0); ceramic = M.simple('ceramic', (.95, .95, .94), .1, vary=0)
    lampm = M.interior_light('lampshade', (1, .75, .45), 18) if M.NIGHT else M.fabric('shade', (.93, .90, .84))
    plantpot = M.simple('pot', (.55, .52, .48), .8, vary=.1)
    def F(name, parts, lx, ly, rot=0): out.extend(furn(name, parts, c, (lx, ly, 0), rot))
    def plant(px, py, s=1.0):
        out.append(cyl('pot', .18 * s, .38 * s, plantpot, c, (px, py, 0)))
        tw = bpy.data.objects.get('TWIG')
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=.35 * s, location=(px, py, .38 * s + .45 * s))
        b = bpy.context.active_object; b.scale = (1, 1, 1.5); link(b, c); b.data.materials.append(M.leaf())
        scatter(b, tw, 140, .6, 1.0, seed=int(px * 100 + py * 10), rot='full', keep=False)
        out.append(b)
    if t == 'live':
        kitchen_open = 'mutfak' in r['name'].lower()
        lw = w * (.62 if not kitchen_open else .6)
        cx = x + lw / 2; cy = y + h * .52
        # halı
        F('rug', [(rugm, -1.5, -1.1, 0, 1.5, 1.1, .015)], cx, cy)
        # L koltuk (sırtı arka duvara)
        sw = min(2.8, lw - .8)
        sy = cy + 1.15
        F('sofa', [(sofa, -sw / 2, 0, .1, sw / 2, .95, .42), (sofa, -sw / 2, .72, .42, sw / 2, .95, .85),
                   (sofa, -sw / 2 - .02, 0, .1, -sw / 2 + .18, .95, .62), (sofa, sw / 2 - .18, 0, .1, sw / 2 + .02, .95, .62),
                   (blk, -sw / 2 + .05, .05, 0, -sw / 2 + .1, .1, .1), (blk, sw / 2 - .1, .05, 0, sw / 2 - .05, .1, .1)], cx, sy - .1)
        F('cush', [(cush, -sw / 2 + .25, .55, .42, -sw / 2 + .75, .72, .78), (throw, sw / 2 - .8, .5, .42, sw / 2 - .3, .7, .76)], cx, sy - .1)
        # sehpa
        out.append(cyl('ctable', .45, .38, walnut, c, (cx, cy - .05, 0), 32))
        F('ctop', [(marble, -.3, -.2, .38, .3, .2, .40)], cx, cy - .05)
        # berjer
        F('arm', [(throw, -.4, -.4, .1, .4, .4, .42), (throw, -.4, -.4, .42, .4, -.22, .82)], cx + sw / 2 - .2, cy - 1.25, 0)
        # lambader
        out.append(cyl('lpole', .015, 1.55, blk, c, (x + .45, sy + .25, 0), 8))
        out.append(cyl('lshade', .22, .3, lampm, c, (x + .45, sy + .25, 1.45), 24, .17))
        plant(x + .4, y + .45)
        # yemek masası (pencere tarafı)
        dx = x + lw + (w - lw) / 2 if not kitchen_open else x + lw * .5
        dy = y + 1.35 if not kitchen_open else y + h * .52
        if not kitchen_open and w - lw > 1.6:
            F('dtable', [(oak, -.9, -.45, .72, .9, .45, .76), (oak, -.8, -.38, 0, -.74, .38, .72), (oak, .74, -.38, 0, .8, .38, .72)], dx, dy, 90)
            for (ox, oy, rr) in ((-.62, -.55, 0), (0, -.55, 0), (.62, -.55, 0), (-.62, .55, 180), (0, .55, 180), (.62, .55, 180)):
                ch = [(walnut, -.2, -.2, .44, .2, .2, .48), (walnut, -.2, -.24, .48, .2, -.2, .9)] + \
                     [(blk, sx - .015, sy2 - .015, 0, sx + .015, sy2 + .015, .44) for sx in (-.17, .17) for sy2 in (-.17, .17)]
                rad = math.radians(90)
                px = dx + (ox * math.cos(rad) - oy * math.sin(rad)); py = dy + (ox * math.sin(rad) + oy * math.cos(rad))
                F('chair', ch, px, py, rr + 90)
            # sarkıt lamba
            out.append(cyl('pend', .25, .18, lampm, c, (dx, dy, 1.75), 24, .05))
        if kitchen_open:
            kx0 = x + lw + .2; kx1 = x + w - .1
            F('kit', [(white, 0, 0, 0, kx1 - kx0, .62, .86), (marble, 0, -.02, .86, kx1 - kx0, .64, .9),
                      (white, 0, .27, 1.5, kx1 - kx0, .62, 2.3)], kx0, y + h - .65)
    elif t == 'bed':
        small = w * h < 8.5
        bw = 1.0 if small else 1.7
        bx = x + w / 2 if not small else x + .7
        by = y + h - .08
        F('bed', [(walnut, -bw / 2 - .05, -2.15, 0, bw / 2 + .05, 0, .3), (linen, -bw / 2, -2.08, .3, bw / 2, -.05, .52),
                  (throw, -bw / 2 - .02, -2.1, .52, bw / 2 + .02, -.9, .56), (cush, -bw / 2 - .08, -.1, 0, bw / 2 + .08, 0, 1.15)], bx, by, 0)
        F('pil', [(linen, -bw / 2 + .08, -.55, .52, -.05 if not small else bw / 2 - .08, -.15, .66)] + ([(linen, .05, -.55, .52, bw / 2 - .08, -.15, .66)] if not small else []), bx, by)
        if not small:
            for sx in (-1, 1):
                F('ns', [(oak, -.25, -.4, 0, .25, 0, .5)], bx + sx * (bw / 2 + .35), by)
                out.append(cyl('bl', .12, .22, lampm, c, (bx + sx * (bw / 2 + .35), by - .2, .5), 20, .09))
            if w > 3.2:
                F('ward', [(white, 0, 0, 0, .6, min(2.4, h - 1.2), 2.3)], x + .08, y + .6)
        else:
            F('desk', [(oak, 0, 0, .72, 1.2, .6, .76), (blk, .02, .02, 0, .06, .58, .72), (blk, 1.14, .02, 0, 1.18, .58, .72)], x + w - 1.3, y + .25)
            F('dchair', [(cush, -.22, -.22, .44, .22, .22, .5), (cush, -.22, .18, .5, .22, .24, .9), (blk, -.02, -.02, 0, .02, .02, .44)], x + w - .7, y + 1.15)
        if w * h > 6: plant(x + .35, y + .35, .8)
    elif t == 'kitchen':
        run = w - .2
        F('kit', [(walnut, 0, 0, 0, run, .62, .86), (marble, 0, -.02, .86, run, .64, .9), (white, 0, .3, 1.45, run, .64, 2.3),
                  (steel, run * .35, .1, .9, run * .35 + .6, .5, .91)], x + .1, y + h - .7)
        F('fridge', [(steel, 0, 0, 0, .7, .65, 2.1)], x + .1, y + .2) if h > 2.6 else None
        if w * h > 9 and h > 3:
            F('island', [(white, -.9, -.45, 0, .9, .45, .88), (marble, -.95, -.5, .88, .95, .5, .92)], x + w / 2 + .2, y + h / 2 - .2)
    elif t == 'bath':
        F('van', [(oak, 0, 0, .25, 1.0, .5, .82), (ceramic, .2, .08, .82, .8, .42, .92)], x + .1, y + h - .55)
        F('wc', [(ceramic, -.19, -.3, 0, .19, .3, .42), (ceramic, -.2, .2, .42, .2, .32, .8)], x + w - .35, y + h - .45)
        if w > 2.2 and h > 1.9:
            F('tub', [(ceramic, 0, 0, 0, .78, 1.7, .55)], x + .1, y + .1)
        else:
            F('shw', [(ceramic, 0, -.9, 0, .9, 0, .05), (M.tiles('tiles_b', (.72, .71, .69), .3), 0, -.02, 0, .9, 0, 1.1)], x + w - 1.0, y + 1.0)
    elif t == 'hall':
        F('console', [(walnut, 0, 0, .7, .3, 1.1, .76), (walnut, 0, 0, 0, .3, .05, .7), (walnut, 0, 1.05, 0, .3, 1.1, .7)], x + .08, y + h / 2 - .55)
        plant(x + w - .35, y + .35, .7)
    elif t == 'bal':
        F('lounge', [(oak, -.35, -.35, .2, .35, .35, .38), (oak, -.35, .2, .38, .35, .35, .8), (cush, -.32, -.32, .38, .32, .2, .46)], x + .6, y + h / 2, 90)
        out.append(cyl('btable', .25, .45, oak, c, (x + 1.35, y + h / 2, 0), 20))
        if w > 3: plant(x + w - .4, y + h / 2, .8)
    return [o for o in out if o]
