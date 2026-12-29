"""Original 3D illustrations for the AIRTRIX site.
Usage: python render.py <scene|all> <out_dir> [width] [samples]   (needs: pip install bpy)"""
import bpy, sys, math, random
from math import sin, cos, pi, radians as rad
from mathutils import Vector
R = random.Random(4)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = 'CYCLES'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    b = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
    b.inputs[0].default_value = (.0022, .003, .0042, 1); b.inputs[1].default_value = 1
    return s

def mat(name, col, metal=.0, rough=.4, emit=0, bump=0, scale=30):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Metallic'].default_value = metal; p.inputs['Roughness'].default_value = rough
    if emit: p.inputs['Emission Color'].default_value = (*col, 1); p.inputs['Emission Strength'].default_value = emit
    if bump:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 6
        r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = rough - .1; r.inputs['To Max'].default_value = rough + .14
        nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], p.inputs['Roughness'])
        u = nt.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = .01
        nt.links.new(n.outputs[0], u.inputs['Height']); nt.links.new(u.outputs[0], p.inputs['Normal'])
    return m

def mats():
    return dict(skin=mat('skin', (.075, .083, .095), .75, .36, bump=.12, scale=9), dark=mat('dark', (.012, .013, .015), .3, .45),
        steel=mat('steel', (.32, .34, .37), 1, .3, bump=.1), gun=mat('gun', (.09, .095, .105), .9, .38, bump=.15),
        gold=mat('gold', (1, .58, .03), .6, .3, emit=.5), glow=mat('glow', (1, .6, .05), 0, .4, emit=5),
        glass=mat('glass', (.004, .006, .01), .2, .04), rubber=mat('rubber', (.012, .012, .013), 0, .75, bump=.3), wood=mat('wood', (.09, .04, .018), 0, .32, bump=.15, scale=6))

def add(o, m, smooth=False, bevel=0):
    o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    return o
def box(c, s, m, bevel=.02, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=rot); o = bpy.context.object; o.scale = s
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return add(o, m, bevel=bevel)
def cyl(c, r, d, m, rot=(0, 0, 0), v=64, bevel=.01):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=c, rotation=rot, vertices=v); o = add(bpy.context.object, m, bevel=bevel)
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    return o
def ball(c, r, m, sc=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=c, segments=64, ring_count=32); o = bpy.context.object; o.scale = sc; return add(o, m, True)
def ring(c, r, t, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=t, location=c, rotation=rot, major_segments=96, minor_segments=12); return add(bpy.context.object, m, True)
def wire(pts, r, m, cyclic=False, kind='POLY'):
    c = bpy.data.curves.new('c', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 3
    s = c.splines.new(kind); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    s.use_cyclic_u = cyclic
    if kind == 'NURBS': s.use_endpoint_u = True; s.order_u = 4; s.resolution_u = 16
    o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); c.materials.append(m); return o
def grid(rows, m, closed=False):
    v = [p for r in rows for p in r]; n = len(rows[0]); f = []
    for i in range(len(rows) - 1):
        for j in range(n if closed else n - 1): k = (j + 1) % n; f.append((i*n+j, i*n+k, (i+1)*n+k, (i+1)*n+j))
    me = bpy.data.meshes.new('g'); me.from_pydata(v, [], f); me.update(); o = bpy.data.objects.new('g', me); bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)
    return add(o, m, True)
def light(loc, tgt, size, power, col=(.86, .93, 1), sy=None):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = power; l.color = col; l.size = size
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = bpy.data.objects.new('l', l); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = False; bpy.context.collection.objects.link(o)
def cam(loc, tgt, lens=50, shift=(0, 0), roll=0):
    c = bpy.data.cameras.new('c'); c.lens = lens; c.shift_x, c.shift_y = shift; c.clip_end = 500
    o = bpy.data.objects.new('c', c); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if roll: o.rotation_euler.rotate_axis('Z', rad(roll))
    bpy.context.collection.objects.link(o); bpy.context.scene.camera = o

# ---- blended-wing aircraft: nose at +x, span on y ----
def le(y): a = abs(y); return 4.2 - 1.35*a if a < 1.5 else 2.175 - .62*(a-1.5)
def te(y): a = abs(y); return -2.7 + .75*min(a, 1.5) - .28*max(0, a-1.5)
def thick(y): a = abs(y); return .1 + .92*math.exp(-(a/.95)**2) + .2*max(0, 1-a/5.6)
def surf(y, u, top=True):
    x = le(y) + (te(y)-le(y))*u; h = thick(y)*(2.6*math.sqrt(max(u, 0))*(1-u)**1.15)*.78
    return Vector((x, y, h if top else -h*.42)) + Vector((0, 0, .015*abs(y)**1.6))
def aircraft(M):
    rows = []
    for i in range(181):
        y = -5.6 + 11.2*i/180; r = [surf(y, (1-cos(pi*j/60))/2) for j in range(61)]; r += [surf(y, (1-cos(pi*j/60))/2, False) for j in range(59, 0, -1)]; rows.append(r)
    grid(rows, M['skin'], True)
    up = Vector((0, 0, .004)); L = lambda pts, r, m: wire([surf(y, u)+up for y, u in pts], r, m)
    span = lambda u, a, b, n=50: [(a+(b-a)*i/n, u) for i in range(n+1)]; chord = lambda y, a, b, n=40: [(y, a+(b-a)*i/n) for i in range(n+1)]
    for s in (1, -1):
        L(span(.74, s*1.6, s*5.3), .007, M['dark']); L(span(.2, s*.9, s*5.4), .005, M['dark']); L(span(.09, s*1.2, s*5.5), .013, M['gold'])
        for y in (1.6, 2.9, 4.1, 5.3): L(chord(s*y, .04 if y == 1.6 else .2, .98), .006, M['dark'])
        L(chord(s*.85, .06, .7), .006, M['dark'])
        # canted fin
        fr = []
        for i in range(25):
            t = i/24; root = Vector((-.75-1.05*t, s*(1.15+.62*t), surf(1.15, .74).z-.1+1.65*t)); c = 1.55-.8*t; th = .075*(1-.55*t)
            sec = [(root.x-c*u, th*2*math.sqrt(u)*(1-u)) for u in [k/14 for k in range(15)]]
            fr.append([Vector((x, root.y+w, root.z)) for x, w in sec]+[Vector((x, root.y-w, root.z)) for x, w in sec[-2:0:-1]])
        grid(fr, M['skin'], True); a = fr[2][5]; b = fr[23][5]; wire([Vector(a)+Vector((0, s*.012, 0)), Vector(b)+Vector((0, s*.012, 0))], .011, M['gold'])
        wire([Vector(fr[23][k]) for k in range(15)], .02, M['skin'])
        # recessed side intakes
        q = [surf(s*.62, .20), surf(s*1.02, .30), surf(s*1.12, .42), surf(s*.60, .34)]
        me = bpy.data.meshes.new('i'); me.from_pydata([p+up*4 for p in q], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('i', me); bpy.context.collection.objects.link(o); me.materials.append(M['dark']); wire([p+up*4 for p in q], .013, M['steel'], True)
    # dorsal sensor fairing: smoked glass, gold rim (no cockpit, it is uncrewed)
    N = 72; loop = [(.40*sin(2*pi*k/N)*(1-.30*cos(2*pi*k/N)), .30-.155*cos(2*pi*k/N)) for k in range(N)]
    rows = []
    for j in range(15):
        t = j/14; rr = cos(t*pi/2); rows.append([surf(y*rr, .30+(u-.30)*rr)+Vector((0, 0, .17*sin(t*pi/2)+.003)) for y, u in loop])
    grid(rows, M['glass'], True); wire([surf(y, u)+up*2 for y, u in loop], .02, M['gold'], True)
    for s in (1, -1): cyl((te(.4*s)+.12, .42*s, .1), .2, .5, M['gun'], (0, pi/2, 0)); cyl((te(.4*s)-.12, .42*s, .1), .15, .08, M['dark'], (0, pi/2, 0))

def hero(M):
    aircraft(M); light((-3, 1, 7), (0, 0, 0), 5, 520, sy=1.6); light((3, 8, 3.5), (0, 1, .4), 5, 420, sy=1); light((7, -6, 2.5), (1.5, 0, .3), 3, 150, (1, .95, .88), 1); light((-9, 0, 3), (-1, 0, 1), 4, 420, (.6, .78, 1))
    cam((8.6, -5.6, 4.3), (.4, .2, .3), 39, (-.15, .05), -5)
def aerial(M):
    aircraft(M); light((-2, 5, 6), (0, 1, 0), 5, 560, sy=1.2); light((-8, -2, 3), (0, 0, .5), 4, 460, (.6, .78, 1), 1.5); light((6, 3, 2), (2, 0, .3), 2, 100)
    cam((-7.2, 5.6, 4.6), (0, .2, .3), 42, (0, -.06), 6)
def baaz(M):
    aircraft(M); light((-6, 0, 5), (0, 0, 0), 9, 620, (.65, .8, 1), 1); light((7, 0, 3.5), (2, 0, 0), 7, 260, sy=.8); light((0, 0, 8), (0, 0, 0), 3, 130)
    cam((5.6, 0, 11.5), (.5, 0, 0), 40, (0, -.02))
def vision(M):
    for dx, dy, dz in ((0, 0, 0), (-9, 10, -.8), (-9, -10, -.8)):
        old = set(bpy.data.objects); aircraft(M)
        for o in set(bpy.data.objects)-old: o.location += Vector((dx, dy, dz))
    light((-20, 0, 9), (-4, 0, 0), 26, 5200, (.62, .78, 1), 2); light((4, 14, 7), (-4, 0, 0), 10, 1500, (1, .85, .6), 1.5); light((14, -6, 8), (-2, 0, 0), 9, 900)
    cam((17, -7, 8.5), (-3.5, -.6, 0), 38, (0, .02))
def compute(M):
    box((0, 0, .45), (5, 3.2, .9), M['gun'], .08); box((0, 0, -.05), (5.4, 3.5, .16), M['skin'], .04)
    for s in (1, -1):
        for i in range(17): box((s*(.62+i*.112), 0, 1.12), (.045, 2.9, .62), M['gun'], .012)
        for y in (-1.05, 1.05): box((s*2.62, y, .4), (.34, .5, .42), M['steel'], .03); cyl((s*2.9, y, .4), .15, .4, M['dark'], (0, pi/2, 0))
        for k in range(5):
            y = -1.05+k*.03; wire([(s*3, y, .4), (s*3.6, y-.1*k, .42+.05*k), (s*4.2, y-.5-.2*k, .1), (s*5.2, y-.3*k, -.02+.03*k), (s*7.5, y+.5*k-1, 0)], .035, M['gold'] if k == 2 else M['rubber'], kind='NURBS')
    box((0, 0, 1.2), (.86, 3.1, .9), M['steel'], .05); box((0, 0, 1.66), (.36, 2.9, .06), M['dark'], .01); box((0, 0, 1.68), (.1, 2.7, .05), M['glow'], .01)
    box((0, -1.6, .95), (.6, .04, .3), M['dark'], .01); box((0, -1.625, .95), (.4, .03, .05), M['glow'], .005)
    for x in (-2.5, 2.5):
        for y in (-1.6, 1.6): cyl((x, y, .06), .09, .08, M['steel'], v=6)
    for i in range(9): box((-1.8+i*.42 if i < 4 else .1+(i-3)*.42, -1.62, .42), (.26, .05, .16), M['steel'] if i % 3 else M['dark'], .01)
    box((0, 0, -.2), (60, 60, .1), M['dark'], 0); light((-1, 5, 5), (0, 0, .8), 6, 520, sy=1); light((-6, -1, 3), (0, 0, .5), 2, 150, (.65, .8, 1)); light((5, -5, 4), (0, 0, .7), 2.5, 160)
    cam((3.1, -7.6, 4.0), (0, 0, .7), 47, (0, -.1))
def isr(M):
    box((0, 0, 3.1), (9, 3.4, .5), M['skin'], .2, (0, .04, .1)); cyl((0, 0, 2.7), .95, .5, M['gun']); ring((0, 0, 2.48), .93, .035, M['steel']); cyl((0, 0, 2.35), .72, .3, M['steel'])
    box((0, 0, 2.12), (2.55, .8, .28), M['gun'], .1)
    for s in (1, -1): box((s*1.24, 0, 1.2), (.24, .85, 1.95), M['gun'], .1); cyl((s*1.38, 0, .85), .36, .14, M['steel'], (0, pi/2, 0)); cyl((s*1.46, 0, .85), .2, .06, M['dark'], (0, pi/2, 0)); [cyl((s*1.46, .28*cos(a), .85+.28*sin(a)), .03, .04, M['dark'], (0, pi/2, 0), 6) for a in [k*pi/3 for k in range(6)]]
    ball((0, 0, .85), 1.1, M['gun']); 
    def lens(x, z, r):
        cyl((x, -.92, z), r*1.22, .5, M['steel'], (pi/2, 0, 0)); cyl((x, -1.16, z), r*1.08, .06, M['dark'], (pi/2, 0, 0)); ring((x, -1.18, z), r*1.12, .018, M['gold'], (pi/2, 0, 0)); ball((x, -1.1, z), r, M['glass'], (1, .3, 1)); [ring((x, -1.19, z), r*k, .008, M['steel'], (pi/2, 0, 0)) for k in (.95,)]
    lens(-.32, 1.02, .4); lens(.45, 1.2, .2); lens(.45, .68, .17); box((-.3, -.98, .38), (.5, .3, .16), M['dark'], .03)
    box((3.4, 0, 1.9), (1.5, 1.4, 2), M['skin'], .12); box((3.4, -.72, 1.9), (1.1, .05, 1.5), M['steel'], .04)
    for k in range(4): wire([(.5+.1*k, .3, 2.6), (1.4+.1*k, -.7-.1*k, 2.4), (1.9+.1*k, -.8, 1.6+.2*k), (2.7, -.5, 1.4+.25*k)], .035, M['gold'] if k == 1 else M['rubber'], kind='NURBS')
    light((-5, -4, 3), (0, 0, 1), 3, 330, sy=1.2); light((4, 3, 0), (0, 0, 1), 4, 380, (.62, .78, 1), 1); light((2, -6, .5), (.4, 0, 1), 2.2, 90); light((-3, 4, 1), (0, 0, 1), 3, 250)
    cam((-2.7, -7.3, .1), (.5, 0, 1.45), 45, (0, -.06))
def engine(M):
    X = (0, pi/2, 0); n = 22
    for i in range(n):
        a = 2*pi*i/n; rows = []
        for j in range(15):
            t = j/14; r = .72+1.72*t; tw = rad(28+36*t); c = .36+.24*sin(pi*(.15+.7*t)); row = []
            for k in range(9):
                u = (k/8-.5)*2; q = u*c; bow = .09*(1-u*u); x = q*cos(tw)+bow*sin(tw); d = q*sin(tw)-bow*cos(tw)
                an = a+d/r+.12*t*t; row.append(Vector((x, r*cos(an), r*sin(an))))
            rows.append(row)
        o = grid(rows, M['steel']); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .03
    prof = [(1.35, .01), (1.25, .16), (1, .37), (.65, .57), (.3, .7), (-.45, .76)]
    sp = grid([[Vector((x, r*cos(2*pi*k/64), r*sin(2*pi*k/64))) for k in range(64)] for x, r in prof], M['gun'], True); sp.modifiers.new('s', 'SUBSURF').render_levels = 2
    wire([Vector((1.3-1.0*t, (.02+.69*math.sqrt(t))*1.02*cos(5*t), (.02+.69*math.sqrt(t))*1.02*sin(5*t))) for t in [k/60 for k in range(61)]], .018, M['gold'])
    def shell(p, m): grid([[Vector((x, r*cos(2*pi*k/96), r*sin(2*pi*k/96))) for k in range(96)] for x, r in p], m, True)
    shell([(.25, 2.5), (.35, 2.53), (.38, 2.6), (.3, 2.68), (-.5, 2.74), (-.52, 2.5), (.25, 2.5)], M['gun']); ring((.38, 0, 0), 2.6, .02, M['gold'], X)
    shell([(-.5, 1.7), (-1.6, 1.55), (-3, 1.15), (-4.6, 1.05), (-5.4, .8)], M['gun'])
    for x, r in ((-.8, 1.72), (-1.5, 1.62), (-2.2, 1.44), (-3, 1.2), (-3.8, 1.14), (-4.6, 1.1)):
        ring((x, 0, 0), r, .06, M['steel'], X)
        for k in range(30): a = 2*pi*k/30; cyl((x+.07, r*cos(a), r*sin(a)), .03, .1, M['dark'], X, 6, 0)
    for k in range(16):
        a = 2*pi*k/16; b = a+.25; wire([(-.7, 1.82*cos(a), 1.82*sin(a)), (-1.8, 1.72*cos(a), 1.72*sin(a)), (-2.4, 1.5*cos(b), 1.5*sin(b)), (-4.5, 1.2*cos(b), 1.2*sin(b))], .035, M['gold'] if k % 8 == 3 else M['steel'], kind='NURBS')
    cyl((-.45, 0, 0), 2.45, .05, M['dark'], X); light((3, -5, 4), (0, 0, 0), 3, 430, sy=1.2); light((-4, -5, 4), (-2, 0, 0), 5, 430, (.62, .78, 1), 1); light((4, 5, 1), (0, 0, 0), 3, 260); light((-2, 0, 7), (-1, 0, 0), 5, 260, sy=1)
    cam((5.6, -6.6, 1.7), (-.9, 0, -.1), 43, (0, -.1))
def rover(M):
    box((0, 0, 1.15), (4.2, 1.9, .5), M['skin'], .12); box((-.2, 0, 1.5), (3.4, 1.6, .28), M['gun'], .08); box((1.95, 0, 1.2), (.7, 1.5, .34), M['gun'], .08, (0, .4, 0))
    for s in (1, -1):
        wire([(1.7, s*.98, 1.32), (-1.9, s*.98, 1.32)], .014, M['gold'])
        for x in (-1.55, 0, 1.55):
            a = (pi/2, 0, 0); cyl((x, s*1.35, .62), .62, .5, M['rubber'], a, bevel=.08); cyl((x, s*1.6, .62), .36, .06, M['steel'], a); cyl((x, s*1.63, .62), .14, .08, M['dark'], a); ring((x, s*1.62, .62), .37, .012, M['gold'], a)
            for k in range(26): t = 2*pi*k/26; box((x+.63*cos(t), s*1.35, .62+.63*sin(t)), (.06, .5, .085), M['rubber'], .01, (0, -t, 0))
            for k in range(5): t = 2*pi*k/5; cyl((x+.25*cos(t), s*1.64, .62+.25*sin(t)), .04, .04, M['dark'], a, 6)
            box((x, s*.98, .85), (.22, .4, .5), M['gun'], .04)
        box((2.12, s*.52, 1.35), (.1, .3, .09), M['glow'], .02); wire([(-1.7, s*.65, 1.6), (-1.75, s*.67, 3.3)], .014, M['dark'])
    cyl((.9, 0, 1.9), .12, .8, M['steel']); box((.95, 0, 2.42), (.42, .85, .34), M['gun'], .06)
    for y in (-.24, .16): cyl((1.18, y, 2.42), .11, .08, M['steel'], (0, pi/2, 0)); cyl((1.23, y, 2.42), .09, .02, M['glass'], (0, pi/2, 0))
    cyl((.3, 0, 1.75), .24, .26, M['dark']); ring((.3, 0, 1.8), .245, .012, M['gold']); box((-1.1, 0, 1.75), (1.3, 1.3, .24), M['skin'], .05)
    rows = [[Vector((-16+.2*i, -14+.2*j, .09*sin(i*.21+j*.13)*sin(j*.17)+.03*R.random()-.03)) for j in range(141)] for i in range(141)]; grid(rows, mat('soil', (.03, .029, .028), 0, .85, bump=.6, scale=12))
    for _ in range(90): x, y = R.uniform(-9, 6), R.uniform(-6, 8); r = R.uniform(.05, .22); abs(y) > 2 and ball((x, y, 0), r, M['rubber'], (1.2, .9, .7))
    light((-3, 6, 5), (0, 0, 1), 6, 700, (.7, .84, 1), 1.2); light((5, -5, 5), (0, 0, 1), 3, 340); light((-6, -4, 2.5), (0, 0, 1), 3, 170)
    cam((6.4, -6.1, 2.5), (0, 0, 1.25), 47, (0, -.06))
def boat(M):
    rows = []
    for i in range(61):
        t = i/60; x = -3.3+7*t; w = 1.12*(1-max(0, (t-.42)/.58)**2.3); d = .75+.55*t**3; k = -.55+.75*max(0, (t-.7)/.3)**2
        rows.append([Vector((x, -w, d)), Vector((x, -w*.93, .35+.3*t**3)), Vector((x, -w*.5, k*.4)), Vector((x, 0, k)), Vector((x, w*.5, k*.4)), Vector((x, w*.93, .35+.3*t**3)), Vector((x, w, d)), Vector((x, w*.6, d+.09)), Vector((x, 0, d+.12)), Vector((x, -w*.6, d+.09))])
    grid(rows, M['skin'], True); box((-3.29, 0, .4), (.06, 1.95, .7), M['gun'], .02)
    for s in (1, -1): wire([(r[0].x, s*(abs(r[0].y)+.01), r[0].z-.07) for r in rows], .017, M['gold'])
    box((-.5, 0, 1.12), (2.4, 1.15, .5), M['gun'], .14); box((.75, 0, 1.08), (.6, 1, .32), M['glass'], .08, (0, .5, 0)); cyl((-.7, 0, 1.9), .09, 1.3, M['steel'])
    box((-.7, 0, 2.3), (.18, 1.5, .09), M['gun'], .03); cyl((-.7, 0, 2.6), .3, .22, M['steel']); ring((-.7, 0, 2.6), .305, .012, M['gold']); ball((.1, 0, 1.55), .24, M['gun']); cyl((.31, 0, 1.55), .12, .08, M['glass'], (0, pi/2, 0))
    for s in (1, -1): wire([(-.8, s*.7, 2.3), (-.9, s*.72, 3.5)], .012, M['dark']); box((-2.5, s*.5, 1.0), (.9, .5, .22), M['gun'], .05); ball((3.0, s*.3, 1.32), .05, M['glow'])
    N = 260; wv = [[Vector((-34+.17*i, -22+.17*j, .07*sin(i*.17*1.1+j*.06)+.05*sin(j*.17*1.7-i*.1)+.03*sin(i*.17*3.1+j*.17*2.3)+.018*sin(j*.17*5-i*.17*4)-.03)) for j in range(N)] for i in range(N)]
    grid(wv, mat('sea', (.004, .009, .014), 0, .1, bump=.5, scale=3))
    light((-10, 7, 4), (0, 0, .6), 9, 1500, (.65, .8, 1), 1.5); light((5, -6, 5), (0, 0, .8), 4, 430, sy=1.3); light((-5, -6, 2), (0, 0, .7), 3, 170)
    cam((8.2, -6.2, 2.7), (0, 0, 1.1), 42, (0, -.05))
def iktara(M):
    ball((0, 0, 0), 1.05, M['wood'], (1, .92, .96)); cyl((0, -.7, 0), .8, .18, mat('hide', (.2, .17, .13), 0, .55, bump=.2), (pi/2, 0, 0)); ring((0, -.78, 0), .8, .035, M['steel'], (pi/2, 0, 0))
    [cyl((.8*cos(a), -.72, .8*sin(a)), .03, .16, M['steel'], (pi/2, 0, 0), 12) for a in [k*pi/12 for k in range(24)]]
    cyl((0, -.3, 2.6), .12, 7.4, M['wood']); ring((0, -.3, 5.2), .13, .03, M['gold']); ring((0, -.3, 1.15), .13, .03, M['gold']); cyl((.1, -.3, 5.75), .06, .9, M['wood'], (0, pi/2, 0)); ball((.6, -.3, 5.75), .12, M['wood'])
    box((0, -.87, .05), (.42, .1, .12), M['wood'], .02); wire([(0, -.95, -.7), (0, -.97, .05), (0, -.48, 5.75)], .014, M['glow'])
    light((-5, -3, 4), (0, 0, 2), 3, 480, sy=.8); light((4, 3, 2), (0, 0, 1.5), 5, 520, (.62, .78, 1), .8); light((3, -6, 0), (0, 0, .5), 2, 90)
    cam((-2.6, -8.2, 1.2), (.1, 0, 1.6), 44, (0, 0), -38)
def structure(M):
    ys = [-3.6+.8*i for i in range(12)]
    for y in ys:
        a = abs(y+3.6); c = 4.2-.24*a; x0 = 2-.32*a; T = .62-.035*a
        f = lambda u, t: Vector((x0-c*u, y, T*(1 if t else -.5)*2.4*math.sqrt(u)*(1-u)+.02)); us = [k/40 for k in range(41)]
        o = wire([f(u, 1) for u in us]+[f(u, 0) for u in us[::-1]], .035, M['steel'])
        for u in (.12, .3, .5, .68):
            zt, zb = f(u, 1), f(u, 0); wire([zt, zb], .025, M['gun']); wire([zb, f(u+.17, 1)], .02, M['gun'])
        m = f(.3, 1); h = (f(.4, 1).z+f(.4, 0).z)/2; ring((x0-c*.4, y, h), .2-.01*a, .022, M['gold'] if ys.index(y) % 4 == 1 else M['steel'], (pi/2, 0, 0))
    for u, m, r in ((.12, 'gun', .05), (.3, 'gun', .05), (.68, 'gun', .04), (.985, 'steel', .025), (.004, 'steel', .05)):
        for t in (1, 0):
            P = []
            for y in ys: a = abs(y+3.6); c = 4.2-.24*a; T = .62-.035*a; P.append(Vector((2-.32*a-c*u, y, T*(1 if t else -.5)*2.4*math.sqrt(u)*(1-u)+.02)))
            wire(P, r, M[m])
    wire([Vector((2-.32*(y+3.6)-(4.2-.24*(y+3.6))*.4, y, .1)) for y in ys], .03, M['gold'])
    light((-4, 3, 5), (0, 0, 0), 5, 600, (.65, .8, 1), 1); light((5, -4, 4), (0, 0, 0), 3, 420, sy=1); light((3, 6, 1), (0, 1, 0), 3, 240)
    cam((5.2, -6.4, 2.9), (-.4, -.4, .1), 42, (0, -.03))

S = dict(hero=hero, aerial=aerial, baaz=baaz, vision=vision, compute=compute, isr=isr, engine=engine, rover=rover, boat=boat, iktara=iktara, structure=structure)
if __name__ == '__main__':
    which, out = sys.argv[1], sys.argv[2]; W = int(sys.argv[3]) if len(sys.argv) > 3 else 1600; spp = int(sys.argv[4]) if len(sys.argv) > 4 else 96
    for n in (S if which == 'all' else which.split(',')):
        s = reset(); S[n](mats()); c = s.cycles; c.samples = spp; c.use_denoising = True; c.max_bounces = 5
        s.render.resolution_x = W; s.render.resolution_y = int(W*(.5625 if n in ('hero', 'vision') else .66)); s.render.resolution_percentage = 100
        s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .3
        s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 86; s.render.filepath = f'{out}/{n}.jpg'; bpy.ops.render.render(write_still=True)
