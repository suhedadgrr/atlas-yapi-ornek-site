# İzometrik mobilyalı kesit daire planı + oda noktası koordinatları
# blender -b -P scene_plan.py -- <tip> <genişlik> <örnek>
import bpy, sys, os, json, math
sys.path.insert(0, os.path.dirname(__file__))
import lib_scene as LS, lib_mat as M, lib_geo as G

a = LS.args()
key = a[0] if a else '3+1'
W_px = int(a[1]) if len(a) > 1 else 1600
spp = int(a[2]) if len(a) > 2 else 96
OUT = os.path.join(os.path.dirname(__file__), '..', 'render')

LS.reset()
M.NIGHT = False
M.HAZE['dist'] = 1e9
LS.render_setup(W_px, int(W_px * .75), spp, transparent=True)
sun = LS.world_day(.7, 36, 215); sun.data.energy = 3.2
bpy.context.scene.view_settings.exposure = -.45
c = G.coll('UNIT')
tw = G.twig(G.coll('PROTO', exclude=True))
rooms, W, H = G.plan_rects(key)
root, rooms, W, H = G.build_unit(key, c, loc=(-W / 2, -H / 2, 0), mode='iso', seed=3, wall_h=2.3)
# zemin gölge yakalayıcı
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -.33))
gp = bpy.context.active_object
gp.is_shadow_catcher = True
# kamera: cephe tarafından, sol üstten
D = max(W, H)
cam = LS.camera('cam', (-D * .5, -D * .95, D * 1.55), (0, 0, 0), ortho=D * 1.5)
sc = bpy.context.scene
sc.render.filepath = os.path.join(OUT, f'plan-{key}.png')
bpy.ops.render.render(write_still=True)
# oda merkezleri
pts = []
for r in rooms:
    pts.append((r['x'] + r['w'] / 2 - W / 2, r['y'] + r['h'] / 2 - H / 2, .6))
pr = LS.project(cam, pts)
data = [{'name': r['name'], 't': r['t'], 'x': p[0], 'y': p[1]} for r, p in zip(rooms, pr)]
json.dump(data, open(os.path.join(OUT, f'plan-{key}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('OK', key)
