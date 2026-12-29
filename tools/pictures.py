"""Original pictures for the AIRTRIX site. python pictures.py <scene,scene> <out> [width] [samples]"""
import sys, math, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import numpy as np
V = Vector
def rod(a, b, r, m):
    a, b = V(a), V(b); d = b-a; o = cyl((a+b)/2, r, d.length, m, v=24); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return o
def loft(prof, m, n=48, p=2.4):
    """prof: (x, half width, half height, centre z); rounded-box sections"""
    f = lambda c: math.copysign(abs(c)**(2/p), c)
    return grid([[V((x, w*f(cos(2*pi*k/n)), z+h*f(sin(2*pi*k/n)))) for k in range(n)] for x, w, h, z in prof], m, True)
def smooth(keys, n=60):
    ks = np.array(keys, float); t = np.linspace(0, 1, len(ks)); q = np.linspace(0, 1, n); out = []
    for c in range(ks.shape[1]):
        y = ks[:, c]; m = np.gradient(y, t); i = np.clip(np.searchsorted(t, q)-1, 0, len(t)-2); h = t[1]; s = (q-t[i])/h
        out.append((2*s**3-3*s**2+1)*y[i]+(s**3-2*s**2+s)*h*m[i]+(-2*s**3+3*s**2)*y[i+1]+(s**3-s**2)*h*m[i+1])
    return [tuple(map(float, r)) for r in np.array(out).T]
def feather(base, d, up, L, w, m, rib, droop=.12):
    base, d, up = V(base), V(d).normalized(), V(up); side = d.cross(up).normalized(); up = side.cross(d).normalized(); rows = []
    for i in range(19):
        t = i/18; pr = min(1, .25+t*4)*math.sqrt(max(0, 1-max(0, (t-.72)/.28)**2))+.02
        rows.append([base+d*(L*t)-up*(droop*L*t*t)+side*(w*pr*v)+up*(.03*w*(1-v*v)*4) for v in (-1, -.5, 0, .5, .72)])
    o = grid(rows, m); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .008
    wire([base+d*(L*t)-up*(droop*L*t*t)+up*(.13*w+.006) for t in [k/12 for k in range(12)]], .009, rib)

def bird(M):
    blk = mat('fe', (.028, .032, .038), .25, .42, bump=.35, scale=55); body = mat('bd', (.05, .056, .064), .7, .38, bump=.12, scale=10); st = M['steel']; gn = M['gun']
    K = smooth([(-1.75, .30, .30, .92), (-1.2, .42, .42, 1.0), (-.4, .52, .52, 1.08), (.5, .47, .46, 1.12), (1.3, .30, .30, 1.13), (2.0, .13, .14, 1.12)]); loft(K, body)
    for x in (-1.2, -.45, .35, 1.05): k = min(K, key=lambda q: abs(q[0]-x)); f = lambda c: math.copysign(abs(c)**(2/2.4), c); wire([V((k[0], (k[1]+.004)*f(cos(a)), k[3]+(k[2]+.004)*f(sin(a)))) for a in [2*pi*j/60 for j in range(60)]], .007, M['dark'], True)
    # clear nose with sensors
    loft([(-1.76, .305, .305, .92), (-2.0, .285, .28, .89), (-2.2, .22, .21, .86), (-2.32, .12, .11, .84), (-2.35, .02, .02, .84)], M['glass']); ring((-1.77, 0, .92), .30, .025, st, (0, pi/2, 0))
    for y, z, r in ((-.15, .99, .1), (-.14, .78, .075), (.13, .9, .09)): cyl((-2.2, y, z), r, .24, st, (0, pi/2, 0)); cyl((-2.33, y, z), r*.8, .03, M['dark'], (0, pi/2, 0)); ball((-2.33, y, z), r*.62, mat('lens', (.03, .1, .2), .4, .05), (.4, 1, 1))
    box((-.75, -.5, 1.14), (.44, .05, .2), M['dark'], .02); box((-1.0, 0, 1.44), (.5, .3, .06), gn, .03); box((-.1, 0, 1.58), (.7, .24, .08), gn, .03)
    for x in (-.35, .15): box((x, -.36, 1.44), (.24, .2, .03), M['dark'], .01, (.75, 0, 0))
    for s in (-1, 1):
        sh, el, wr = V((-.15, s*.5, 1.12)), V((.35, s*1.25, 1.0)), V((.15, s*2.0, .72))
        rod(sh, el, .075, st); rod(sh+V((.25, 0, -.12)), el+V((.05, 0, -.1)), .04, gn); rod(el, wr, .06, st); rod(el+V((.12, 0, .06)), wr+V((.1, 0, .05)), .032, gn)
        for p, r in ((sh, .15), (el, .13), (wr, .1)): ball(p, r, gn); ring(p, r, .018, st, (pi/2, .3, 0))
        for k in range(6): a = sh.lerp(el, k/6); b = V((.85-.05*k, a.y+s*.05, a.z-.02)); rod(a, b, .018, st); k and rod(a, V((.9-.05*k, a.y-s*.09, a.z-.02)), .013, gn)
        rod((.85, s*.55, 1.1), (.62, s*1.2, .97), .025, st)
        for k in range(9):
            t = k/8; b = el.lerp(sh, 1-t) if False else sh.lerp(el, .25+.75*t); feather(b+V((.35, 0, -.01*k)), (1, s*(.05+.3*t), -.05), (0, 0, 1), 1.15+.35*t, .115, blk, gn)
        for k in range(8): t = k/7; feather(el.lerp(wr, t)+V((.05, 0, -.012*k)), (1, s*(.36+.42*t), -.08), (0, 0, 1), 1.5+.35*t, .125, blk, gn)
        for k in range(9): t = k/8; feather(wr+V((.02, s*.02*k, .012*k)), (cos(.75+.75*t), s*sin(.75+.75*t), -.05+.05*t), (0, 0, 1), 1.85-.35*t, .115, blk, gn)
        for k in range(12): t = k/11; q = sh.lerp(el, .1+.9*t); feather(q+V((.05, 0, .06)), (1, s*.2, .0), (0, 0, 1), .55, .09, body, gn, .2)
        wire([(-1.1, s*.42, .28), (-.9, s*.42, .24), (.5, s*.42, .24), (.75, s*.42, .33)], .03, st); rod((-.7, s*.42, .24), (-.6, s*.28, .72), .025, st); rod((.3, s*.42, .24), (.2, s*.28, .74), .025, st)
    for k in range(11): a = rad(-46+9.2*k); feather((1.85, .05*sin(a), 1.13+.012*(k % 2)), (cos(a), sin(a), .16), (0, 0, 1), 1.35-.15*abs(k-5)/5, .11, blk, gn, .05)
    cyl((1.9, 0, 1.12), .17, .2, st, (0, pi/2, 0))
    bench = mat('bench', (.022, .026, .031), .5, .34, bump=.12, scale=3); box((0, 0, .1), (13, 8, .22), bench, .04)
    for c, d in (((-3.2, 1.9, .5), (1.1, .7, .6)), ((3.8, 2.5, .45), (1.3, .8, .5))): box(c, d, gn, .05); box((c[0], c[1]-d[1]/2-.01, c[2]), (d[0]*.7, .03, d[2]*.4), M['dark'], .01)
    for i in range(22): cyl((R.uniform(1.2, 4.2), R.uniform(-3, -2.2), .24), .045, .06, st, (R.choice((0, pi/2)), 0, R.uniform(0, 3)), 6)
    for c, a, l in (((-2.9, -1.7, .25), .5, 1.3), ((-3.2, -1.2, .25), .3, 1.0), ((3.2, -1.7, .25), -.4, 1.2)): cyl(c, .045, l, st, (0, pi/2, a)); cyl((c[0]+.6*l*cos(a), c[1]+.6*l*sin(a), .25), .075, .4*l, M['dark'], (0, pi/2, a))
    light((-3, 3.5, 5), (0, 0, 1), 5, 560, (.62, .8, 1), 1.2); light((-5, -4, 3.5), (-1, 0, 1), 3, 190, (.8, .9, 1)); light((4, -3, 5), (1, -1, .8), 4, 330, (.72, .86, 1), 1); light((5, 4, 2.5), (1, 0, 1), 3, 260, (.55, .75, 1))
    cam((-3.9, -7.2, 3.5), (.45, -.35, .82), 44)

def male(M):
    g = mat('grey', (.13, .15, .175), .15, .42, bump=.04, scale=12); st = M['steel']
    loft(smooth([(-3.5, .02, .02, .02), (-3.3, .24, .2, .04), (-2.6, .43, .42, .12), (-1.6, .44, .46, .14), (0, .38, .38, .06), (1.8, .32, .31, .05), (2.9, .2, .2, .08), (3.15, .12, .12, .08)]), g, p=2.2)
    def wing(root, span, sweep, cr, ct, dih, s, vert=0, th=.13):
        rows = []
        for i in range(31):
            t = i/30; c = cr+(ct-cr)*t; o = V(root)+V((sweep*t, s*span*t*cos(vert), dih*t+span*t*sin(vert))); n = V((0, -s*sin(vert), cos(vert))); r = []
            for u, sg in [(k/14, 1) for k in range(15)]+[(k/14, -.45) for k in range(13, 0, -1)]: r.append(o+V((c*u, 0, 0))+n*(sg*th*c*2.6*math.sqrt(u)*(1-u)))
            rows.append(r)
        grid(rows, g, True); wire([rows[k][9]+V((0, 0, .003)) for k in range(31)], .006, M['dark']); wire([rows[-1][k] for k in range(15)], .02*ct+.01, g)
    for s in (1, -1): wing((-.75, s*.28, .3), 7.4, .55, 1.05, .42, .32, s); wing((2.0, s*.12, .2), 1.75, .75, .85, .5, 0, s, rad(38), .08); cyl((-.3, s*2.6, .28), .07, 1.2, g, (0, pi/2, 0))
    ball((-2.55, 0, -.36), .24, M['gun']); cyl((-2.7, -.08, -.38), .1, .16, M['glass'], (0, pi/2, .3)); box((.6, 0, .47), (1.5, .3, .2), g, .09); box((-.12, 0, .5), (.1, .26, .15), M['dark'], .03)
    ball((3.25, 0, .08), .13, st, (1.6, 1, 1))
    for k in range(3): a = 2*pi*k/3+.4; box((3.25, .5*sin(a), .08+.5*cos(a)), (.03, .13, .95), M['dark'], .01, (-a, 0, 0))
    ball((-.45, -7.65, .62), .035, mat('nav', (1, .1, .05), 0, .4, emit=9)); ball((-.45, 7.65, .62), .035, mat('nv2', (.1, 1, .5), 0, .4, emit=9))
    light((-5, 9, 1.5), (0, 0, .2), 9, 900, (.55, .75, 1), 2); light((2, 4, 9), (0, 0, .2), 9, 620, (.7, .84, 1), 3); light((-7, -7, 2), (-1, 0, .1), 5, 330, (.75, .86, 1), 1.5); light((7, 6, 1), (1, 0, .2), 4, 330, (1, .72, .5))
    cam((-6.6, -10.5, 1.75), (.35, -.4, .3), 43, (0, .06), 3); bpy.context.scene.render.film_transparent = True
def sky(M):
    aircraft(M); light((-3, 1, 7), (0, 0, 0), 5, 430, (.7, .84, 1), 1.6); light((3, 8, 3.5), (0, 1, .4), 5, 420, (1, .68, .45), 1); light((7, -6, 2.5), (1.5, 0, .3), 3, 150, (.75, .87, 1), 1); light((-9, 0, 3), (-1, 0, 1), 4, 460, (.6, .78, 1))
    cam((8.6, -5.6, 4.3), (.4, .2, .3), 39, (-.15, .05), -5); bpy.context.scene.render.film_transparent = True
def lab(M):
    structure(M)
    for o in list(bpy.data.objects):
        if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
        else: o.location.z += 1.55
    st = M['steel']; dk = mat('wall', (.02, .024, .03), .1, .6, bump=.1, scale=4); fl = mat('floor', (.035, .04, .046), .1, .32, bump=.15, scale=2)
    box((-.3, .6, .9), (5.6, 10.6, .14), mat('top', (.02, .023, .027), .4, .38), .03); [box((x, y, .4), (.16, .16, .9), M['gun'], .02) for x in (-2.8, 2.2) for y in (-4.3, 5.5)]
    for y in (-3.0, .2, 3.4):
        for x in (-2.75, 2.35): rod((x, y, .95), (x, y, 2.6), .06, st)
        rod((-2.75, y, 2.6), (2.35, y, 2.6), .06, st); [rod((x, y, 2.6), (x, y, 2.05), .025, st) for x in (-1.2, .5)]; [cyl((x, y, 2.2), .07, .3, M['gun']) for x in (-1.2, .5)]
    box((0, 0, -.05), (40, 40, .1), fl, 0); box((-7.5, 0, 3), (.2, 40, 8), dk, 0); box((0, 11, 3), (40, .2, 8), dk, 0)
    scr = mat('scr', (.16, .36, .6), 0, .4, emit=1.1); ln = mat('ln', (.7, .88, 1), 0, .4, emit=3)
    for i, y in enumerate((-2.2, .7, 3.6)):
        box((-6.4, y, 2.75), (.1, 2.5, 1.5), M['dark'], .03); box((-6.33, y, 2.75), (.02, 2.35, 1.36), scr, 0); X = -6.3
        if i == 1: [wire([(X, y-1+2*k/8, 2.45+.05*k), (X, y-1+2*k/8, 2.95+.02*k)], .008, ln) for k in range(9)]; [wire([(X, y-1, z), (X, y+1, z+q)], .01, ln) for z, q in ((2.45, .4), (2.95, .16), (2.7, .28))]
        else: [wire([(X, y-1+2*k/30, 2.7+.3*sin(k*.35+j+i)*math.exp(-k/22)) for k in range(31)], .009, ln) for j in range(3)]
    box((-6.5, .7, 1.45), (1.2, 10, .12), M['gun'], .02); [box((-6.6, y, .7), (1, 1.3, 1.3), M['gun'], .03) for y in (-3.4, -1.6, 3, 4.8)]
    for z in (2.2, 3.2, 4.1): box((-1, 10.5, z), (9, .8, .06), M['gun'], .01); [box((-5+i*.62, 10.5, z+.22), (.42, .5, R.uniform(.2, .5)), R.choice((M['gun'], M['dark'], M['skin'])), .03) for i in range(14)]
    tube = mat('tube', (.8, .9, 1), 0, .4, emit=14)
    for x, y in ((-4, 0), (-1, 5), (-4, 6), (-1, -1)): box((x, y, 5.6), (.12, 3, .06), tube, .01)
    light((0, 0, 5.5), (0, 0, 1), 5, 420, (.75, .88, 1), 5); light((5, -5, 4), (0, 0, 1.6), 3, 300, (.85, .93, 1), 1.5); light((-4, 6, 4.5), (-1, 2, 1.5), 4, 260, (.6, .78, 1), 1)
    cam((7.4, -7.0, 3.9), (-1.5, .5, 1.6), 33)

def fbm(h, w, sy, sx, oct=6, seed=1):
    r = np.random.default_rng(seed); o = np.zeros((h, w)); a = 1
    for k in range(oct):
        ny, nx = int(sy*2**k)+2, int(sx*2**k)+2; g = r.random((ny, nx)); y = np.linspace(0, ny-1.001, h); x = np.linspace(0, nx-1.001, w); i, j = y.astype(int), x.astype(int); u, v = y-i, x-j; u = (u*u*(3-2*u))[:, None]; v = v*v*(3-2*v)
        o += a*((g[i][:, j]*(1-v)+g[i][:, j+1]*v)*(1-u)+(g[i+1][:, j]*(1-v)+g[i+1][:, j+1]*v)*u); a *= .52
    return (o-o.min())/(o.max()-o.min())
def backdrop(kind, h, w):
    Y = np.linspace(0, 1, h)[:, None]*np.ones((1, w)); X = np.linspace(0, 1, w)[None]*np.ones((h, 1)); mix = lambda a, b, t: np.array(a)*(1-t[..., None])+np.array(b)*t[..., None]; cl = lambda t: np.clip(t, 0, 1)
    if kind == 'male':
        hz = .56; im = mix((.012, .035, .095), (.12, .30, .55), cl(Y/hz)**2.2); im = im+np.array((.42, .5, .55))*np.exp(-((Y-hz)/.045)**2)[..., None]*(.35+.65*np.exp(-((X-.25)/.4)**2))[..., None]
        d = cl((Y-hz)/(1-hz)); n = np.zeros((h, w)); big = fbm(1400, 2600, 14, 20, 7, 5)
        z = 1/(d+.055); u = ((X-.5)*z*150+1300).astype(int) % 2600; v = (z*75).astype(int) % 1400; n = big[v, u]; dy = np.roll(big, 10, 0)[v, u]; sh = cl(.42+(n-dy)*4.2+(n-.5)*.9)
        g = mix((.012, .022, .042), (.2, .29, .4), sh); far = np.exp(-d*9); g = g*(1-far[..., None])+np.array((.2, .33, .47))*far[..., None]; m = cl((Y-hz)*120)[..., None]; im = im*(1-m)+g*m
    else:
        c = fbm(h, w, 7, 2, 6, 9); im = mix((.016, .026, .042), (.055, .075, .1), cl(Y*1.4)); hz = .62; im += np.array((.42, .2, .08))*(np.exp(-((Y-.5)/.11)**2)*cl((c-.45)*3.2)*(.35+.65*X))[..., None]; im = im*(1-.55*cl((c-.55)*2.5)[..., None]*(Y < .45)[..., None])
        for b, a, col, sd in ((.60, .13, (.035, .047, .062), 3), (.68, .15, (.018, .025, .034), 8)): r = b-a*(fbm(2, w, 1, 7, 6, sd)[0]-.35); m = cl((Y-r[None])*h/2)[..., None]; im = im*(1-m)+np.array(col)*m
    return cl(im)
if __name__ == '__main__':
    out = sys.argv[2]; W = int(sys.argv[3]) if len(sys.argv) > 3 else 1440; spp = int(sys.argv[4]) if len(sys.argv) > 4 else 32
    for n in sys.argv[1].split(','):
        s = reset(); M = mats(); M['gold'] = mat('trim', (.16, .36, .56), .7, .3, emit=.25); globals()[n](M); c = s.cycles; c.samples = spp; c.use_denoising = True; c.max_bounces = 5; H = int(W*.5625); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W, H, 100
        s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .55; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.filepath = f'{out}/{n}.png'; bpy.ops.render.render(write_still=True)
        if n in ('male', 'sky'):
            i = bpy.data.images.load(os.path.abspath(f'{out}/{n}.png')); a = np.array(i.pixels[:]).reshape(H, W, 4)[::-1]; b = backdrop(n, H, W); f = a[..., :3]*a[..., 3:]+b*(1-a[..., 3:]); np.save(f'{out}/{n}.npy', (np.clip(f, 0, 1)*255).astype('uint8'))
