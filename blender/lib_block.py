# Konut bloğu üretici: traverten ayaklar, beyaz döşeme bantları, boydan cam, bronz doğrama,
# ahşap kaplı balkon altları, cam korkuluk, ahşap düşey lameller, iç mekân kutuları (gece ışıkları)
import bpy, math, random
import lib_mat as M, lib_geo as G
from lib_geo import S, TYPES

GH = 4.4    # zemin kat yüksekliği
FH = 3.15   # kat yüksekliği
D = 13.0    # blok derinliği

def unit_w(key): return TYPES[key]['w'] * S

def live_span(key):
    """Plan verisinden: cepheye bakan salon(lar)ın x aralığı (balkon buraya)."""
    T = TYPES[key]; sp = []
    for (n, x, y, w, h, t) in T['rooms']:
        if y == 0 and t == 'live': sp.append((x * S, (x + w) * S))
    return sp

def bed_spans(key):
    T = TYPES[key]; sp = []
    for (n, x, y, w, h, t) in T['rooms']:
        if y == 0 and t == 'bed': sp.append((x * S, (x + w) * S))
    return sp

def layout(segs, pier=.5):
    """segs: ['3+1','2+1a','CORE',...] -> [(tip, x0, x1)] ve toplam uzunluk"""
    x = pier; out = []
    for s in segs:
        w = 5.0 if s == 'CORE' else unit_w(s)
        out.append((s, x, x + w)); x += w + pier
    return out, x

def build_block(name, c, loc, rot, segs, floors, top=None, seed=1, special=None, rear_bal=False):
    """special: {(kat, segment_index)} -> iç mekânı boş bırak (mobilyalı daire oraya kurulur)
    Dönüş: bilgi sözlüğü (kat z aralıkları, segment x'leri, uzunluk)."""
    rnd = random.Random(seed)
    stone = M.stone(); white = M.simple('slab', (.90, .89, .86), .55, vary=.02, scale=2)
    bronze = M.simple('bronze', (.12, .10, .08), .35, .85, vary=0)
    timber = M.timber('timber', (.46, .28, .15))
    glass = M.glass('glass', (.42, .50, .52), 1.0)
    rail = M.glass('railglass', (.82, .9, .9), .7)
    inwall = M.simple('inwall', (.78, .74, .68), .9, vary=.04, scale=3)
    infloor = M.wood_floor()
    sheer = M.sheer()
    dark = M.simple('roofgrey', (.32, .32, .31), .9, vary=.1, scale=1)
    lights = [M.interior_light('ilA', (1, .72, .42), 5.5), M.interior_light('ilB', (1, .80, .55), 3.5),
              M.interior_light('ilC', (1, .66, .36), 7.0), M.interior_light('ilD', (.95, .85, .75), 2.5)]
    soffit_led = M.emissive('soffitled', (1, .78, .5), 25) if M.NIGHT else M.simple('ledoff', (.7, .7, .68), .3, vary=0)
    lobbyl = M.interior_light('lobby', (1, .76, .48), 6.0)
    mb = G.MB()
    lay, L = layout(segs)
    top_z = GH + floors * FH
    info = {'L': L, 'segs': lay, 'floors': [], 'loc': loc, 'rot': rot}

    # ---- zemin kat: geri çekilmiş lobi camı, taş kolonlar
    mb.box(white, -.3, -.3, -.4, L + .3, D + .3, 0)                       # zemin plak
    mb.box(stone, 0, 0, 0, L, .02, .05)
    mb.box(lobbyl, .3, 3.2, GH - .45, L - .3, D - 3.2, GH - .4)          # lobi tavanı
    mb.box(inwall, .3, 3.0, 0, L - .3, D - 3.0, .01)
    for (s, x0, x1) in lay:
        n = max(2, round((x1 - x0) / 1.6))
        for i in range(n):
            a = x0 + (x1 - x0) * i / n; b = x0 + (x1 - x0) * (i + 1) / n
            mb.box(glass, a + .03, 2.0, .05, b - .03, 2.02, GH - .4)
            mb.box(bronze, b - .03, 1.96, 0, b + .03, 2.08, GH - .4)
        mb.box(bronze, x0, 1.96, GH - .5, x1, 2.08, GH - .4)
        # arka (avlu) tarafı da camlı
        for i in range(n):
            a = x0 + (x1 - x0) * i / n; b = x0 + (x1 - x0) * (i + 1) / n
            mb.box(glass, a + .03, D - 2.02, .05, b - .03, D - 2.0, GH - .4)
    # kolonlar (ayak hizasında)
    xs = [0] + [x1 + .25 for (_, _, x1) in lay[:-1]] + [L]
    for i, xx in enumerate(xs):
        x0 = xx - (.0 if i == 0 else .25); x1 = xx + (.5 if i == 0 else .25)
        if i == len(xs) - 1: x0, x1 = L - .5, L
        mb.box(stone, x0, -.15, 0, x1, .55, GH)
        mb.box(stone, x0, D - .55, 0, x1, D + .15, GH)
    # giriş saçağı (çekirdek önünde)
    for (s, x0, x1) in lay:
        if s == 'CORE':
            mb.box(timber, x0 - 1.2, -3.2, GH - .55, x1 + 1.2, 1.0, GH - .5)
            mb.box(white, x0 - 1.25, -3.25, GH - .5, x1 + 1.25, 1.0, GH - .25)
            mb.box(soffit_led, x0 - .9, -2.9, GH - .56, x0 - .6, -2.6, GH - .55)
            mb.box(soffit_led, x1 + .6, -2.9, GH - .56, x1 + .9, -2.6, GH - .55)

    # ---- konut katları
    def floor_band(z0, xa, xb):
        mb.box(white, xa - .2, -.18, z0 - .36, xb + .2, D + .18, z0)

    def facade_side(f, z0, segs_here, front=True):
        """front: y=0 yüzü dışa (-y). arka: y=D yüzü (+y)."""
        sgn = 1 if front else -1
        y0 = 0 if front else D
        def Y(a, b): return (y0 + sgn * a, y0 + sgn * b)
        zt = z0 + FH - .36
        for si, (s, x0, x1) in enumerate(segs_here):
            if s == 'CORE':
                mb.box(stone, x0, *Y(-.02, .3), z0, x1, zt + .36 if True else zt, 0) if False else None
                ya, yb = Y(-.25, .05)
                mb.box(stone, x0, ya, z0, x0 + 1.8, yb, zt)
                mb.box(stone, x1 - 1.8, ya, z0, x1, yb, zt)
                ga, gb = Y(.1, .12)
                mb.box(glass, x0 + 1.8, ga, z0 + .05, x1 - 1.8, gb, zt - .02)
                mb.box(lights[3] if rnd.random() < .7 else inwall, x0 + 1.8, *Y(1.2, 1.21), z0, x1 - 1.8, zt, 0) if False else None
                ia, ib = Y(1.6, 1.62); mb.box(lights[3], x0 + 1.8, ia, z0, x1 - 1.8, ib, zt)
                continue
            W = x1 - x0
            key = s
            n = max(3, round(W / 1.45))
            # cam modülleri + kayıtlar
            ga, gb = Y(.10, .12)
            for i in range(n):
                a = x0 + W * i / n; b = x0 + W * (i + 1) / n
                mb.box(glass, a + .03, ga, z0 + .03, b - .03, gb, zt - .02)
                ma, mb_ = Y(.02, .17)
                mb.box(bronze, b - .03, ma, z0, b + .03, mb_, zt)
                # tül perde
                if rnd.random() < (.35 if front else .5):
                    pa, pb = Y(.38, .39)
                    mb.box(sheer, a, pa, z0 + .02, b, pb, zt - .05)
            ma, mb_ = Y(.02, .17)
            mb.box(bronze, x0, ma, z0, x1, mb_, z0 + .06)
            mb.box(bronze, x0, ma, zt - .06, x1, mb_, zt)
            # iç mekân kutusu
            if not (special and (f, si) in special and front):
                ba, bb = Y(4.4, 4.5)
                mb.box(inwall, x0 + .05, ba, z0, x1 - .05, bb, zt)
                fa, fb = Y(.15, 4.45)
                mb.box(infloor, x0, fa, z0, x1, fb, z0 + .01)
                # tavan ışığı (gece bazı daireler karanlık)
                on = rnd.random()
                lm = lights[rnd.randrange(3)] if on < .72 else inwall
                ca, cb = Y(.4, 4.3)
                mb.box(lm, x0 + .2, ca, zt - .01, x1 - .2, cb, zt)
                # bölme duvarı
                mb.box(inwall, x0 + W * .52, *Y(.5, 4.45), z0, x0 + W * .52 + .1, zt, 0) if False else None
                pa, pb = Y(.6, 4.45)
                mb.box(inwall, x0 + W * .5, pa, z0, x0 + W * .5 + .12, pb, zt)
            if front:
                # balkon: salon önü
                for (a, b) in live_span(key):
                    a += x0; b += x0
                    a = max(a, x0 + .1); b = min(b, x1 - .1)
                    mb.box(white, a, -2.0, z0 - .3, b, -.1, z0)               # balkon plağı
                    mb.box(timber, a + .04, -1.96, z0 - .31, b - .04, -.12, z0 - .30)  # alt ahşap
                    mb.box(rail, a + .06, -1.95, z0, b - .06, -1.93, z0 + 1.05)
                    mb.box(bronze, a + .04, -1.97, z0 + 1.03, b - .04, -1.91, z0 + 1.08)
                    # balkon tavanında LED spotlar (bir üst kat balkonu)
                    for k in range(2):
                        xx = a + (b - a) * (.3 + .4 * k)
                        mb.box(soffit_led, xx - .08, -1.1, zt + .0, xx + .08, -.94, zt + .01) if False else None
                    # saksı
                    if rnd.random() < .5:
                        mb.box(M.simple('pot', (.55, .52, .48), .8, vary=.1), b - .7, -1.6, z0, b - .2, -1.1, z0 + .5)
                # yatak odası önü ahşap lameller
                for (a, b) in bed_spans(key):
                    a += x0 + .2; b += x0 - .2
                    k = int((b - a) / .42)
                    for i in range(k + 1):
                        xx = a + (b - a) * i / max(1, k)
                        mb.box(timber, xx - .04, -.5, z0, xx + .04, -.18, zt + .36)
            else:
                # arka cephe: küçük fransız balkonlar
                if rear_bal:
                    a, b = x0 + W * .15, x0 + W * .55
                    mb.box(white, a, D + .1, z0 - .3, b, D + 1.5, z0)
                    mb.box(rail, a + .05, D + 1.45, z0, b - .05, D + 1.47, z0 + 1.05)
                    mb.box(timber, a + .04, D + .12, z0 - .31, b - .04, D + 1.46, z0 - .30)
        # LED: balkon plağının altına (alt kattan görünür)
        if front and M.NIGHT:
            for (s, x0, x1) in segs_here:
                if s == 'CORE': continue
                for (a, b) in live_span(s):
                    a += x0; b += x0
                    for k in range(3):
                        xx = a + (b - a) * (.2 + .3 * k)
                        mb.box(soffit_led, xx - .07, -1.15, z0 - .315, xx + .07, -1.0, z0 - .305)

    for f in range(1, floors + 1):
        z0 = GH + (f - 1) * FH
        floor_band(z0, 0, L)
        facade_side(f, z0, lay, True)
        facade_side(f, z0, lay, False)
        # taş ayaklar (birim aralarında) + uç duvarlar
        for i, xx in enumerate(xs):
            if i == 0: a, b = -.05, .5
            elif i == len(xs) - 1: a, b = L - .5, L + .05
            else: a, b = xx - .25, xx + .25
            mb.box(stone, a, -.3, z0, b, .4, z0 + FH - .36)
            mb.box(stone, a, D - .4, z0, b, D + .3, z0 + FH - .36)
        info['floors'].append((f, z0, z0 + FH - .36))
    # uç duvarlar (yan cepheler) taş + dar pencere
    for xa, xb in ((-.25, 0), (L, L + .25)):
        mb.box(stone, xa, -.3, GH, xb, D + .3, top_z)
    # çatı
    mb.box(white, -.25, -.25, top_z - .36, L + .25, D + .25, top_z)
    pz = top_z
    if top:
        # çekme kat (teras katı)
        tl, TL = layout(top)
        off = (L - TL) / 2
        tl = [(s, a + off, b + off) for (s, a, b) in tl]
        z0 = top_z
        facade_side(floors + 1, z0, tl, True)
        facade_side(floors + 1, z0, tl, False)
        mb.box(stone, off - .25, -.2, z0, off + .25, D + .2, z0 + FH - .36)
        mb.box(stone, off + TL - .25, -.2, z0, off + TL + .25, D + .2, z0 + FH - .36)
        for (s, a, b) in tl[1:]:
            mb.box(stone, a - .5, -.3, z0, a, .4, z0 + FH - .36)
        # teras korkulukları (alt kat çatısında)
        mb.box(rail, -.2, -.22, top_z, L + .2, -.2, top_z + 1.05); mb.box(bronze, -.2, -.24, top_z + 1.03, L + .2, -.18, top_z + 1.08)
        mb.box(rail, -.2, D + .2, top_z, L + .2, D + .22, top_z + 1.05)
        mb.box(timber, 0, 0, top_z, L, D, top_z + .05)                  # ahşap teras döşemesi
        pz = z0 + FH
        mb.box(white, off - .4, -.4, pz - .36, off + TL + .4, D + .4, pz)
        info['floors'].append((floors + 1, z0, z0 + FH - .36))
        info['top'] = tl
        mb.box(white, off - .4, -.4, pz, off + TL + .4, -.15, pz + .9)
        mb.box(white, off - .4, D + .15, pz, off + TL + .4, D + .4, pz + .9)
        roof_x0, roof_x1 = off, off + TL
    else:
        mb.box(white, -.25, -.25, pz, L + .25, .05, pz + 1.0)
        mb.box(white, -.25, D - .05, pz, L + .25, D + .25, pz + 1.0)
        mb.box(white, -.25, -.25, pz, .05, D + .25, pz + 1.0)
        mb.box(white, L - .05, -.25, pz, L + .25, D + .25, pz + 1.0)
        roof_x0, roof_x1 = 0, L
    # çatı ekipmanı / güneş panelleri
    mb.box(dark, roof_x0 + 1, 1, pz, roof_x1 - 1, D - 1, pz + .05)
    pv = M.simple('pv', (.03, .05, .09), .15, .3, vary=0)
    for i in range(int((roof_x1 - roof_x0 - 6) / 2.2)):
        xx = roof_x0 + 3 + i * 2.2
        mb.box(pv, xx, 2.5, pz + .3, xx + 1.9, 5.5, pz + .6)
    for (s, x0, x1) in lay:
        if s == 'CORE' and x0 >= roof_x0 and x1 <= roof_x1:
            mb.box(white, x0, 4, pz, x1, 9, pz + 2.6)
    info['top_z'] = pz
    obs = mb.finish(name, c, loc, rot, bevel=.012)
    info['objects'] = obs
    return info

def world_pt(info, x, y, z):
    """blok yerel -> dünya"""
    a = math.radians(info['rot'])
    lx, ly = info['loc'][0], info['loc'][1]
    return (lx + x * math.cos(a) - y * math.sin(a), ly + x * math.sin(a) + y * math.cos(a), info['loc'][2] + z)
