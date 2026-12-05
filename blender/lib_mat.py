# Ladin Tepe Evleri - malzemeler (prosedürel, dosya dokusu yok)
import bpy, math

NIGHT = False          # sahne kurulurken ayarlanır
HAZE = {'col': (0.62, 0.70, 0.80), 'dist': 2600.0}

def _new(name):
    m = bpy.data.materials.get(name)
    if m:
        return m, None, None
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    return m, nt, out

def N(nt, t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items():
        if k in n.inputs: n.inputs[k].default_value = v
        else: setattr(n, k, v)
    return n

def L(nt, a, b):
    nt.links.new(a, b)

def haze(nt, shader_out, out, strength=1.0):
    """Kameraya uzaklıkla sise karışma (havai perspektif)."""
    cam = N(nt, 'ShaderNodeCameraData')
    div = N(nt, 'ShaderNodeMath', operation='DIVIDE')
    L(nt, cam.outputs['View Distance'], div.inputs[0]); div.inputs[1].default_value = HAZE['dist']
    neg = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L(nt, div.outputs[0], neg.inputs[0]); neg.inputs[1].default_value = -1
    ex = N(nt, 'ShaderNodeMath', operation='EXPONENT'); L(nt, neg.outputs[0], ex.inputs[0])
    inv = N(nt, 'ShaderNodeMath', operation='SUBTRACT'); inv.inputs[0].default_value = 1; L(nt, ex.outputs[0], inv.inputs[1])
    mul = N(nt, 'ShaderNodeMath', operation='MULTIPLY', use_clamp=True); L(nt, inv.outputs[0], mul.inputs[0]); mul.inputs[1].default_value = strength
    em = N(nt, 'ShaderNodeEmission'); em.inputs['Color'].default_value = (*HAZE['col'], 1)
    em.inputs['Strength'].default_value = 0.02 if NIGHT else 1.0
    mix = N(nt, 'ShaderNodeMixShader')
    L(nt, mul.outputs[0], mix.inputs[0]); L(nt, shader_out, mix.inputs[1]); L(nt, em.outputs[0], mix.inputs[2])
    L(nt, mix.outputs[0], out.inputs['Surface'])

def principled(nt, **kw):
    p = N(nt, 'ShaderNodeBsdfPrincipled')
    for k, v in kw.items():
        p.inputs[k].default_value = v
    return p

def noise_ramp(nt, p, c1, c2, scale=3.0, detail=6, coord='Object', socket='Base Color', lo=.3, hi=.7):
    tc = N(nt, 'ShaderNodeTexCoord')
    nz = N(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = detail
    L(nt, tc.outputs[coord], nz.inputs['Vector'])
    cr = N(nt, 'ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = lo; cr.color_ramp.elements[0].color = (*c1, 1)
    cr.color_ramp.elements[1].position = hi; cr.color_ramp.elements[1].color = (*c2, 1)
    L(nt, nz.outputs['Fac'], cr.inputs['Fac']); L(nt, cr.outputs['Color'], p.inputs[socket])
    return nz

def bump(nt, p, src, strength=.2, dist=.02):
    b = N(nt, 'ShaderNodeBump'); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = dist
    L(nt, src, b.inputs['Height']); L(nt, b.outputs['Normal'], p.inputs['Normal'])

def simple(name, col, rough=.6, metal=0., h=0.0, vary=0.06, scale=4.0, bumpstr=0.0):
    m, nt, out = _new(name)
    if nt is None: return m
    p = principled(nt, **{'Base Color': (*col, 1), 'Roughness': rough, 'Metallic': metal})
    if vary > 0:
        c1 = tuple(max(0, c * (1 - vary)) for c in col); c2 = tuple(min(1, c * (1 + vary)) for c in col)
        nz = noise_ramp(nt, p, c1, c2, scale=scale)
        if bumpstr: bump(nt, p, nz.outputs['Fac'], bumpstr)
    haze(nt, p.outputs[0], out, h) if h else L(nt, p.outputs[0], out.inputs['Surface'])
    return m

def stone():
    """Traverten kaplama: büyük plaka derzli."""
    m, nt, out = _new('stone')
    if nt is None: return m
    p = principled(nt, **{'Roughness': .62})
    tc = N(nt, 'ShaderNodeTexCoord')
    br = N(nt, 'ShaderNodeTexBrick', offset=.5, squash=1.0)
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = .006
    br.inputs['Brick Width'].default_value = 1.2
    br.inputs['Row Height'].default_value = .6
    br.inputs['Color1'].default_value = (.80, .75, .66, 1)
    br.inputs['Color2'].default_value = (.74, .69, .60, 1)
    br.inputs['Mortar'].default_value = (.52, .49, .44, 1)
    L(nt, tc.outputs['Object'], br.inputs['Vector'])
    nz = N(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9; nz.inputs['Detail'].default_value = 8
    L(nt, tc.outputs['Object'], nz.inputs['Vector'])
    mx = N(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY')
    mx.inputs[0].default_value = .35
    L(nt, br.outputs['Color'], mx.inputs[6])
    cr = N(nt, 'ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (.85, .82, .78, 1); cr.color_ramp.elements[1].color = (1, 1, 1, 1)
    L(nt, nz.outputs['Fac'], cr.inputs['Fac']); L(nt, cr.outputs['Color'], mx.inputs[7])
    L(nt, mx.outputs[2], p.inputs['Base Color'])
    bump(nt, p, br.outputs['Fac'], .25, .01)
    haze(nt, p.outputs[0], out, 1)
    return m

def timber(name='timber', col=(.42, .25, .13)):
    m, nt, out = _new(name)
    if nt is None: return m
    p = principled(nt, **{'Roughness': .55})
    tc = N(nt, 'ShaderNodeTexCoord')
    mp = N(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 14)
    L(nt, tc.outputs['Object'], mp.inputs['Vector'])
    wv = N(nt, 'ShaderNodeTexWave', wave_type='BANDS', bands_direction='Z')
    wv.inputs['Scale'].default_value = 1.2; wv.inputs['Distortion'].default_value = 6; wv.inputs['Detail'].default_value = 4
    L(nt, mp.outputs[0], wv.inputs['Vector'])
    cr = N(nt, 'ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (col[0] * .7, col[1] * .7, col[2] * .7, 1)
    cr.color_ramp.elements[1].color = (min(1, col[0] * 1.25), min(1, col[1] * 1.25), min(1, col[2] * 1.25), 1)
    L(nt, wv.outputs['Fac'], cr.inputs['Fac']); L(nt, cr.outputs['Color'], p.inputs['Base Color'])
    bump(nt, p, wv.outputs['Fac'], .08, .005)
    haze(nt, p.outputs[0], out, 1)
    return m

def glass(name='glass', tint=(.75, .82, .85), refl=1.0, dark=.04):
    """İnce cam: Fresnel'e göre yansıma + geçirgenlik (gölgeye şeffaf)."""
    m, nt, out = _new(name)
    if nt is None: return m
    lw = N(nt, 'ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .22
    tr = N(nt, 'ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (*tint, 1)
    gl = N(nt, 'ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .02
    gl.inputs['Color'].default_value = (refl, refl, refl, 1)
    mx = N(nt, 'ShaderNodeMixShader')
    add = N(nt, 'ShaderNodeMath', operation='ADD', use_clamp=True); add.inputs[1].default_value = .2
    L(nt, lw.outputs['Fresnel'], add.inputs[0])
    L(nt, add.outputs[0], mx.inputs[0]); L(nt, tr.outputs[0], mx.inputs[1]); L(nt, gl.outputs[0], mx.inputs[2])
    # gölge ışınları için tam şeffaf
    lp = N(nt, 'ShaderNodeLightPath')
    mx2 = N(nt, 'ShaderNodeMixShader'); tr2 = N(nt, 'ShaderNodeBsdfTransparent')
    L(nt, lp.outputs['Is Shadow Ray'], mx2.inputs[0]); L(nt, mx.outputs[0], mx2.inputs[1]); L(nt, tr2.outputs[0], mx2.inputs[2])
    haze(nt, mx2.outputs[0], out, 1)
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    return m

def emissive(name, col, strength):
    m, nt, out = _new(name)
    if nt is None: return m
    e = N(nt, 'ShaderNodeEmission'); e.inputs['Color'].default_value = (*col, 1); e.inputs['Strength'].default_value = strength
    L(nt, e.outputs[0], out.inputs['Surface'])
    return m

def interior_light(name, col, strength):
    """Gece: tavan ışığı; gündüz: sıcak beyaz tavan (yansımasız)."""
    if NIGHT:
        return emissive(name, col, strength)
    return simple(name + '_day', (.82, .80, .76), .9, vary=0)

def leaf(name='leaf', c1=(.06, .16, .04), c2=(.16, .26, .07)):
    m, nt, out = _new(name)
    if nt is None: return m
    oi = N(nt, 'ShaderNodeObjectInfo')
    cr = N(nt, 'ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    L(nt, oi.outputs['Random'], cr.inputs['Fac'])
    p = principled(nt, **{'Roughness': .5, 'Subsurface Weight': 0.0})
    L(nt, cr.outputs['Color'], p.inputs['Base Color'])
    tl = N(nt, 'ShaderNodeBsdfTranslucent'); L(nt, cr.outputs['Color'], tl.inputs['Color'])
    mx = N(nt, 'ShaderNodeMixShader'); mx.inputs[0].default_value = .25
    L(nt, p.outputs[0], mx.inputs[1]); L(nt, tl.outputs[0], mx.inputs[2])
    haze(nt, mx.outputs[0], out, 1)
    return m

def grass(name='grass'):
    m, nt, out = _new(name)
    if nt is None: return m
    p = principled(nt, **{'Roughness': .85})
    nz = noise_ramp(nt, p, (.035, .085, .02), (.10, .15, .04), scale=.25, detail=10)
    nz2 = N(nt, 'ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 60
    bump(nt, p, nz2.outputs['Fac'], .4, .05)
    haze(nt, p.outputs[0], out, 1)
    return m

def terrain(name='terrain', forest_attr=None):
    """Yamaç: çayır + (maske varsa) koyu orman örtüsü dokusu."""
    m, nt, out = _new(name)
    if nt is None: return m
    p = principled(nt, **{'Roughness': .9})
    tc = N(nt, 'ShaderNodeTexCoord')
    nz = N(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .012; nz.inputs['Detail'].default_value = 12
    L(nt, tc.outputs['Object'], nz.inputs['Vector'])
    meadow = N(nt, 'ShaderNodeValToRGB')
    meadow.color_ramp.elements[0].position = .38; meadow.color_ramp.elements[0].color = (.045, .085, .022, 1)
    meadow.color_ramp.elements[1].position = .65; meadow.color_ramp.elements[1].color = (.14, .16, .06, 1)
    L(nt, nz.outputs['Fac'], meadow.inputs['Fac'])
    col = meadow.outputs['Color']
    if forest_attr:
        at = N(nt, 'ShaderNodeAttribute'); at.attribute_name = forest_attr
        cn = N(nt, 'ShaderNodeTexVoronoi'); cn.inputs['Scale'].default_value = .35
        L(nt, tc.outputs['Object'], cn.inputs['Vector'])
        can = N(nt, 'ShaderNodeValToRGB')
        can.color_ramp.elements[0].position = 0; can.color_ramp.elements[0].color = (.035, .06, .03, 1)
        can.color_ramp.elements[1].position = 1; can.color_ramp.elements[1].color = (.006, .016, .008, 1)
        L(nt, cn.outputs['Distance'], can.inputs['Fac'])
        mx = N(nt, 'ShaderNodeMix', data_type='RGBA')
        L(nt, at.outputs['Fac'], mx.inputs[0]); L(nt, col, mx.inputs[6]); L(nt, can.outputs['Color'], mx.inputs[7])
        col = mx.outputs[2]
        bump(nt, p, cn.outputs['Distance'], .6, 2.0)
    L(nt, col, p.inputs['Base Color'])
    haze(nt, p.outputs[0], out, 1)
    return m

def paving(name='paving', c=(.62, .60, .55)):
    m, nt, out = _new(name)
    if nt is None: return m
    p = principled(nt, **{'Roughness': .7})
    tc = N(nt, 'ShaderNodeTexCoord')
    br = N(nt, 'ShaderNodeTexBrick', offset=.5)
    br.inputs['Scale'].default_value = 1.0; br.inputs['Brick Width'].default_value = .8; br.inputs['Row Height'].default_value = .4
    br.inputs['Mortar Size'].default_value = .008
    br.inputs['Color1'].default_value = (*c, 1); br.inputs['Color2'].default_value = (c[0] * .9, c[1] * .9, c[2] * .9, 1)
    br.inputs['Mortar'].default_value = (c[0] * .6, c[1] * .6, c[2] * .6, 1)
    L(nt, tc.outputs['Object'], br.inputs['Vector']); L(nt, br.outputs['Color'], p.inputs['Base Color'])
    bump(nt, p, br.outputs['Fac'], .2, .01)
    haze(nt, p.outputs[0], out, 1)
    return m

def water(name='water', deep=(.02, .07, .09)):
    m, nt, out = _new(name)
    if nt is None: return m
    p = principled(nt, **{'Base Color': (*deep, 1), 'Roughness': .04, 'IOR': 1.33, 'Specular IOR Level': .6})
    tc = N(nt, 'ShaderNodeTexCoord')
    nz = N(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .9; nz.inputs['Detail'].default_value = 6
    mp = N(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 3, 1)
    L(nt, tc.outputs['Object'], mp.inputs['Vector']); L(nt, mp.outputs[0], nz.inputs['Vector'])
    bump(nt, p, nz.outputs['Fac'], .12, .2)
    haze(nt, p.outputs[0], out, 1)
    return m

def sea(name='sea'):
    m, nt, out = _new(name)
    if nt is None: return m
    p = principled(nt, **{'Base Color': (.015, .05, .07, 1), 'Roughness': .06})
    tc = N(nt, 'ShaderNodeTexCoord')
    nz = N(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .08; nz.inputs['Detail'].default_value = 8
    mp = N(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 4, 1)
    L(nt, tc.outputs['Object'], mp.inputs['Vector']); L(nt, mp.outputs[0], nz.inputs['Vector'])
    bump(nt, p, nz.outputs['Fac'], .15, 1.0)
    haze(nt, p.outputs[0], out, 1)
    return m

def city_windows(name='cityblock'):
    """Komşu bloklar: beyaz sıva + pencere ızgarası; gece rastgele yanan pencereler."""
    m, nt, out = _new(name)
    if nt is None: return m
    tc = N(nt, 'ShaderNodeTexCoord')
    br = N(nt, 'ShaderNodeTexBrick', offset=0.0)
    br.inputs['Scale'].default_value = 1.0; br.inputs['Brick Width'].default_value = 3.2; br.inputs['Row Height'].default_value = 3.0
    br.inputs['Mortar Size'].default_value = .9; br.inputs['Bias'].default_value = 0
    br.inputs['Color1'].default_value = (0, 0, 0, 1); br.inputs['Color2'].default_value = (1, 1, 1, 1)
    br.inputs['Mortar'].default_value = (-1, -1, -1, 1)
    L(nt, tc.outputs['Object'], br.inputs['Vector'])
    win = N(nt, 'ShaderNodeMath', operation='LESS_THAN'); L(nt, br.outputs['Fac'], win.inputs[0]); win.inputs[1].default_value = .5
    wall = principled(nt, **{'Base Color': (.78, .77, .74, 1), 'Roughness': .8})
    glassy = principled(nt, **{'Base Color': (.05, .06, .07, 1), 'Roughness': .12})
    mx = N(nt, 'ShaderNodeMixShader')
    L(nt, win.outputs[0], mx.inputs[0]); L(nt, wall.outputs[0], mx.inputs[1])
    if NIGHT:
        # pencere hücresinin rastgele değeri (brick color) > .55 ise yanar
        sep = N(nt, 'ShaderNodeSeparateColor'); L(nt, br.outputs['Color'], sep.inputs[0])
        on = N(nt, 'ShaderNodeMath', operation='GREATER_THAN'); L(nt, sep.outputs[0], on.inputs[0]); on.inputs[1].default_value = .55
        em = N(nt, 'ShaderNodeEmission'); em.inputs['Color'].default_value = (1, .62, .3, 1); em.inputs['Strength'].default_value = 6
        mxw = N(nt, 'ShaderNodeMixShader'); L(nt, on.outputs[0], mxw.inputs[0]); L(nt, glassy.outputs[0], mxw.inputs[1]); L(nt, em.outputs[0], mxw.inputs[2])
        L(nt, mxw.outputs[0], mx.inputs[2])
    else:
        L(nt, glassy.outputs[0], mx.inputs[2])
    haze(nt, mx.outputs[0], out, 1)
    return m

def fabric(name, col, rough=.95):
    m, nt, out = _new(name)
    if nt is None: return m
    p = principled(nt, **{'Base Color': (*col, 1), 'Roughness': rough, 'Sheen Weight': .4})
    nz = N(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 120
    bump(nt, p, nz.outputs['Fac'], .15, .002)
    L(nt, p.outputs[0], out.inputs['Surface'])
    return m

def sheer(name='sheer'):
    m, nt, out = _new(name)
    if nt is None: return m
    tl = N(nt, 'ShaderNodeBsdfTranslucent'); tl.inputs['Color'].default_value = (.9, .88, .84, 1)
    tr = N(nt, 'ShaderNodeBsdfTransparent')
    mx = N(nt, 'ShaderNodeMixShader'); mx.inputs[0].default_value = .45
    L(nt, tr.outputs[0], mx.inputs[1]); L(nt, tl.outputs[0], mx.inputs[2])
    L(nt, mx.outputs[0], out.inputs['Surface'])
    return m

def wood_floor(name='parquet'):
    m, nt, out = _new(name)
    if nt is None: return m
    p = principled(nt, **{'Roughness': .35})
    tc = N(nt, 'ShaderNodeTexCoord')
    br = N(nt, 'ShaderNodeTexBrick', offset=.37)
    br.inputs['Scale'].default_value = 1; br.inputs['Brick Width'].default_value = 1.4; br.inputs['Row Height'].default_value = .19
    br.inputs['Mortar Size'].default_value = .002; br.inputs['Bias'].default_value = 0
    br.inputs['Color1'].default_value = (.50, .33, .19, 1); br.inputs['Color2'].default_value = (.62, .43, .26, 1)
    br.inputs['Mortar'].default_value = (.25, .16, .09, 1)
    L(nt, tc.outputs['Object'], br.inputs['Vector'])
    wv = N(nt, 'ShaderNodeTexWave', bands_direction='X'); wv.inputs['Scale'].default_value = 3; wv.inputs['Distortion'].default_value = 8
    L(nt, tc.outputs['Object'], wv.inputs['Vector'])
    mx = N(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = .25
    L(nt, br.outputs['Color'], mx.inputs[6]); L(nt, wv.outputs['Color'], mx.inputs[7])
    L(nt, mx.outputs[2], p.inputs['Base Color'])
    bump(nt, p, br.outputs['Fac'], .1, .003)
    L(nt, p.outputs[0], out.inputs['Surface'])
    return m

def tiles(name='tiles', c=(.78, .77, .74), size=.6):
    m, nt, out = _new(name)
    if nt is None: return m
    p = principled(nt, **{'Roughness': .25})
    tc = N(nt, 'ShaderNodeTexCoord')
    br = N(nt, 'ShaderNodeTexBrick', offset=0.0)
    br.inputs['Scale'].default_value = 1; br.inputs['Brick Width'].default_value = size; br.inputs['Row Height'].default_value = size
    br.inputs['Mortar Size'].default_value = .003
    br.inputs['Color1'].default_value = (*c, 1); br.inputs['Color2'].default_value = (c[0] * .96, c[1] * .96, c[2] * .96, 1)
    br.inputs['Mortar'].default_value = (c[0] * .7, c[1] * .7, c[2] * .7, 1)
    L(nt, tc.outputs['Object'], br.inputs['Vector']); L(nt, br.outputs['Color'], p.inputs['Base Color'])
    bump(nt, p, br.outputs['Fac'], .1, .003)
    L(nt, p.outputs[0], out.inputs['Surface'])
    return m
