import bpy, math, sys, os, json
from mathutils import Vector
import lib_mat as M

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def render_setup(w, h, samples=96, transparent=False, gpu=True, persistent=False):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    if gpu:
        p = bpy.context.preferences.addons['cycles'].preferences
        try:
            p.compute_device_type = 'OPTIX'; p.get_devices()
            for d in p.devices: d.use = (d.type == 'OPTIX')
        except Exception:
            p.compute_device_type = 'CUDA'; p.get_devices()
            for d in p.devices: d.use = (d.type == 'CUDA')
        sc.cycles.device = 'GPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = .02
    sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPTIX'
    except Exception: pass
    sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3
    sc.cycles.transparent_max_bounces = 16; sc.cycles.transmission_bounces = 4
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.cycles.sample_clamp_indirect = 8
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    sc.render.film_transparent = transparent
    sc.render.use_persistent_data = persistent
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.exposure = -.35
        for lk in ('AgX - Punchy', 'Punchy', 'AgX - Medium High Contrast', 'Medium High Contrast'):
            try: sc.view_settings.look = lk; break
            except Exception: pass
    except Exception: pass

def world_day(strength=1.0, sun_el=24, sun_rot=200):
    sc = bpy.context.scene
    w = bpy.data.worlds.new('W'); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    nt = w.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputWorld')
    sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_elevation = math.radians(sun_el); sky.sun_rotation = math.radians(sun_rot)
    sky.sun_disc = False
    try: sky.air_density = 1.0; sky.aerosol_density = 2.2
    except Exception: pass
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = strength
    nt.links.new(sky.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], out.inputs[0])
    # güneş lambası (keskin gölge)
    sd = bpy.data.lights.new('Sun', 'SUN'); sd.energy = 5.0; sd.angle = math.radians(.8)
    sd.color = (1.0, .93, .84)
    so = bpy.data.objects.new('Sun', sd); sc.collection.objects.link(so)
    # sky sun_rotation: 0 = +Y yönünden; lamba ona hizalı
    el = math.radians(sun_el); az = math.radians(sun_rot)
    d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    so.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    return so

def world_night():
    sc = bpy.context.scene
    w = bpy.data.worlds.new('WN'); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    nt = w.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputWorld')
    # ufukta lacivert, tepede koyu gece gradyanı
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = .0; cr.color_ramp.elements[0].color = (.09, .12, .22, 1)
    cr.color_ramp.elements[1].position = .35; cr.color_ramp.elements[1].color = (.006, .009, .022, 1)
    e = cr.color_ramp.elements.new(.08); e.color = (.035, .05, .10, 1)
    nt.links.new(sep.outputs['Z'], cr.inputs[0])
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = 1.0
    nt.links.new(cr.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], out.inputs[0])
    md = bpy.data.lights.new('Moon', 'SUN'); md.energy = .06; md.color = (.6, .7, 1.0); md.angle = math.radians(1)
    mo = bpy.data.objects.new('Moon', md); sc.collection.objects.link(mo)
    mo.rotation_euler = (math.radians(50), 0, math.radians(150))
    return mo

def camera(name, loc, target, lens=35, ortho=None):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens; cd.clip_end = 20000; cd.clip_start = .05
    if ortho: cd.type = 'ORTHO'; cd.ortho_scale = ortho
    co = bpy.data.objects.new(name, cd); bpy.context.scene.collection.objects.link(co)
    co.location = loc
    d = Vector(target) - Vector(loc)
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = co
    return co

def project(cam, pts):
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for p in pts:
        v = world_to_camera_view(sc, cam, Vector(p))
        out.append((round(v.x, 5), round(1 - v.y, 5)))
    return out

def args():
    a = sys.argv
    return a[a.index('--') + 1:] if '--' in a else []
