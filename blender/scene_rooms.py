# Oda içi kamera render'ları (mobilyalı daire, tavanlı) -> AI "aynı oda" geçişi için iskelet
# blender -b --factory-startup -P scene_rooms.py -- <tip> <genişlik> <örnek> [oda_indeksi]
import bpy, sys, os, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(__file__))
import lib_scene as LS, lib_mat as M, lib_geo as G

a = LS.args()
key = a[0] if a else '3+1'
W_px = int(a[1]) if len(a) > 1 else 1200
spp = int(a[2]) if len(a) > 2 else 64
only = int(a[3]) if len(a) > 3 else None
OUT = os.path.join(os.path.dirname(__file__), '..', 'render', 'rooms')
os.makedirs(OUT, exist_ok=True)

LS.reset()
M.NIGHT = False
M.HAZE['dist'] = 1e9
LS.render_setup(W_px, int(W_px * .75), spp)
sun = LS.world_day(1.0, 30, 200); sun.data.energy = 4.0
bpy.context.scene.view_settings.exposure = -.5
c = G.coll('UNIT')
G.twig(G.coll('PROTO', exclude=True))
root, rooms, W, H = G.build_unit(key, c, loc=(0, 0, 0), mode='in', seed=3, wall_h=2.7, ceiling=2.7)
# dış zemin (cephe önü)
bpy.ops.mesh.primitive_plane_add(size=60, location=(W / 2, -30, -.02))
bpy.context.active_object.data.materials.append(M.simple('ground', (.35, .40, .30), .9))
# her odaya tavan ışığı (iç odalar penceresiz kalmasın)
for r in rooms:
    ld = bpy.data.lights.new('L_' + r['name'], 'AREA'); ld.energy = 30 * r['w'] * r['h'] ** .5
    ld.size = min(r['w'], r['h']) * .6; ld.color = (1, .92, .82)
    lo = bpy.data.objects.new('L_' + r['name'], ld); bpy.context.scene.collection.objects.link(lo)
    lo.location = (r['x'] + r['w'] / 2, r['y'] + r['h'] / 2, 2.62)

def slug(n):
    tr = str.maketrans('çğıöşüÇĞİÖŞÜ +', 'cgiosuCGIOSU--')
    return n.translate(tr).lower()

cam = LS.camera('cam', (0, 0, 1), (1, 0, 1), lens=16)
sc = bpy.context.scene
for i, r in enumerate(rooms):
    if only is not None and i != only: continue
    if r['t'] == 'bal': continue
    x, y, w, h = r['x'], r['y'], r['w'], r['h']
    m = .28
    # arka köşeden (cepheden uzak) cephe tarafındaki karşı köşeye bak
    if y < .01:  # cephe odası: camı görecek şekilde arka köşeden
        p = Vector((x + w - m, y + h - m, 1.45)); t = Vector((x + w * .25, y + h * .15, 1.0))
    else:        # iç oda: ön köşeden arka duvara (yatak başı, tezgâh, lavabo)
        if r['t'] in ('bath', 'hall'):
            p = Vector((x + m, y + m, 1.5)); t = Vector((x + w * .8, y + h, .95))
        else:  # mutfak/yatak: sol önde buzdolabı/gardırop var, sağ önden bak
            p = Vector((x + w - m, y + m, 1.5)); t = Vector((x + w * .2, y + h, .9))
    cam.location = p
    cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = 13 if w * h < 6 else 15
    sc.render.filepath = os.path.join(OUT, f'{key}-{i}-{slug(r["name"])}.png')
    bpy.ops.render.render(write_still=True)
    print('OK', i, r['name'])
print('ROOMSDONE')
