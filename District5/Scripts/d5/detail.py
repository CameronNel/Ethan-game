"""Fine building detail: cut stone, brick arches, separate roof tiles, worn slabs, rooms behind windows, leaves. Facade space: x along the wall, -y outside, z up."""
import json
from .core import *
from mathutils import noise as _n

BLOCK = {'Ashlar': 'StoneBlock', 'AshlarWarm': 'StoneBlockWarm', 'AshlarDark': 'StoneBlockDark'}
SHAPES = json.load(open(os.path.join(os.path.dirname(__file__), 'leafshapes.json')))


def wob(b, x, y, z, amp, sc=.55):
    """gentle unevenness, continuous across the whole building"""
    p = b.stack[-1] @ Vector((x, y, z)); return amp * _n.noise(p * sc) + amp * .35 * _n.noise(p * sc * 3.1)


# ------------------------------------------------------------------ generic solids
def prism_x(b, prof, x0, x1, mat, tint=None, caps=True):
    """(y,z) outline pushed along x"""
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(prof, prof[1:] + prof[:1])); prof = prof if a > 0 else prof[::-1]; n = len(prof)
    v = [(x0, *p) for p in prof] + [(x1, *p) for p in prof]; f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    b.add(v, f + ([tuple(range(n))[::-1], tuple(range(n, 2 * n))] if caps else []), mat, tint=tint)


def loft(b, secs, mat, tint=None, smooth=False):
    """solid through equal-count outlines (each CCW seen from the far end)"""
    n = len(secs[0]); m = len(secs); v = [p for s in secs for p in s]
    b.add(v, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(m - 1) for i in range(n)] + [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))], mat, tint=tint, smooth=smooth)


def stone(b, x0, x1, z0, z1, mat, y=0.0, proj=.012, ch=.014, joint=.005, back=.02, rock=0.0, chip=.1):
    """one dressed block set in a wall"""
    r = b.rnd; x0 += joint; x1 -= joint; z0 += joint; z1 -= joint
    if x1 - x0 < .03 or z1 - z0 < .03: return
    c = min(ch, (x1 - x0) * .3, (z1 - z0) * .3); yf = y - proj - r.uniform(0, .006); yb = y + back; tl = [r.uniform(-.003, .003) for _ in range(4)]
    O = [(x0, yb, z0), (x1, yb, z0), (x1, yb, z1), (x0, yb, z1)]; I = [[x0 + c, yf + tl[0], z0 + c], [x1 - c, yf + tl[1], z0 + c], [x1 - c, yf + tl[2], z1 - c], [x0 + c, yf + tl[3], z1 - c]]
    if r.random() < chip:
        k = r.randrange(4); q = r.uniform(.03, .09); I[k][0] += q * (1 if k in (0, 3) else -1); I[k][2] += q * .8 * (1 if k < 2 else -1); I[k][1] = y + .004
    if rock <= 0: b.add(O + I, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat); return
    nx, nz = max(2, round((x1 - x0) / .16)), 3; G_ = []
    for j in range(nz + 1):
        for i in range(nx + 1):
            u, w = i / nx, j / nz; p = [(1 - u) * (1 - w) * I[0][q] + u * (1 - w) * I[1][q] + u * w * I[2][q] + (1 - u) * w * I[3][q] for q in range(3)]
            if 0 < i < nx and 0 < j < nz: p[1] -= r.uniform(.25, 1) * rock; p[0] += r.uniform(-.02, .02); p[2] += r.uniform(-.02, .02)
            G_.append(p)
    n = nx + 1; f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(nz) for i in range(nx)]; k = len(G_); e = [list(range(n)), [j * n + nx for j in range(nz + 1)], [nz * n + i for i in range(nx, -1, -1)], [j * n for j in range(nz, -1, -1)]]
    for s, q in enumerate(e): f += [(k + s, k + (s + 1) % 4, q[-1])] + [(k + s, q[a + 1], q[a]) for a in range(len(q) - 1)]
    b.add(G_ + O, f, mat)


def pstone(b, pts, mat, y=0.0, proj=.03, ch=.012, back=.02, tint=None):
    """block with any convex outline (CCW seen from outside)"""
    n = len(pts); cx, cz = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n; I = []
    for p in pts: d = math.hypot(p[0] - cx, p[1] - cz); k = max(.3, 1 - ch * 1.3 / max(d, .02)); I.append((cx + (p[0] - cx) * k, cz + (p[1] - cz) * k))
    b.add([(p[0], y + back, p[1]) for p in pts] + [(p[0], y - proj, p[1]) for p in I], [tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat, tint=tint)


def half_at(o, z):
    """half width of an opening at height z (0 outside it)"""
    if z < o.z - 1e-6 or z > o.z + o.h + 1e-6: return 0.0
    if o.kind == 'rect' or (z <= o.zs and o.kind != 'circ'): return o.w / 2
    if o.kind in ('round', 'circ'): return math.sqrt(max(0, o.w ** 2 / 4 - (z - o.zs) ** 2))
    r = .13 * o.w; R_ = (r * r + o.w ** 2 / 4) / (2 * r); return math.sqrt(max(0, R_ ** 2 - (z - (o.z + o.h - R_)) ** 2))


def spans(L, x0, za, zb, ops, pad=0.0):
    """free stretches of a course between openings"""
    out = [(x0, L)]
    for o in ops:
        if zb <= o.z + .01 or za >= o.z + o.h - .01: continue
        h = max(half_at(o, min(max(za, o.z), o.z + o.h)), half_at(o, min(max(zb, o.z), o.z + o.h)), half_at(o, o.zs) if za < o.zs < zb else 0) + pad; out = [q for a, c in out for q in ((a, min(c, o.x - h)), (max(a, o.x + h), c)) if q[1] - q[0] > .02]
    return out


def blockwork(b, L, z0, z1, ops, mat, x0=0.0, course=.4, rock=0.0, y=0.0, lo=.5, hi=1.05, pad=0.0):
    r = b.rnd; n = max(1, round((z1 - z0) / course)); h = (z1 - z0) / n; prev = []
    for k in range(n):
        za, zb = z0 + k * h, z0 + (k + 1) * h; cur = []
        for a, c in spans(L, x0, za, zb, ops, pad):
            x = a
            while x < c - 1e-3:
                w = r.uniform(lo, hi)
                for _ in range(5):
                    if any(abs(x + w - q) < .1 for q in prev): w = r.uniform(lo, hi)
                if c - (x + w) < .28: w = c - x
                stone(b, x, min(c, x + w), za, zb, mat, y, rock=rock * r.uniform(.6, 1.2)); x += w; cur.append(x)
        prev = cur


def arch_of(o):
    if o.kind == 'seg': r = .13 * o.w; R_ = (r * r + o.w ** 2 / 4) / (2 * r); a = math.asin(o.w / 2 / R_); return o.x, o.z + o.h - R_, R_, PI / 2 + a, PI / 2 - a
    return o.x, o.zs, o.w / 2, PI, 0.0


def voussoirs(b, o, d, mat, proj=.03, sz=.24, key=True, y=0.0, full=False):
    """wedge stones round an arch, with a taller keystone"""
    cx, cz, r, a0, a1 = arch_of(o); a1 = a1 - PI if full else a1; n = max(5, round(abs(a0 - a1) * (r + d / 2) / sz)); n += (n + 1) % 2 if not full else 0; g = .004 / r
    for i in range(n):
        p, q = a0 + (a1 - a0) * i / n - g, a0 + (a1 - a0) * (i + 1) / n + g; k = key and i == n // 2 and not full; dd = d * (1.28 if k else 1); m = (p + q) / 2; ri = r - (.03 if k else 0)
        pt = lambda a, s: (cx + s * math.cos(a), cz + s * math.sin(a)); pts = [pt(p, ri), pt(m, ri), pt(q, ri), pt(q, r + dd), pt(m, r + dd), pt(p, r + dd)]
        pstone(b, pts, mat, y, proj + (.045 if k else b.rnd.uniform(-.003, .003)), min(.014, sz * .12))


def jack_arch(b, o, mat, h=.3, proj=.025, n=None, key=True, y=0.0, over=.14):
    """flat arch of splayed stones over a square opening"""
    x0, x1, z = o.x - o.w / 2, o.x + o.w / 2, o.z + o.h; n = n or max(5, round(o.w / .22) // 2 * 2 + 1); t = over
    for i in range(n):
        a, c = i / n, (i + 1) / n; k = key and i == n // 2; hh = h * (1.22 if k else 1); lo, hi = lambda q: x0 + (x1 - x0) * q, lambda q: x0 - t + (x1 - x0 + 2 * t) * q
        pstone(b, [(lo(a) + .003, z - (.02 if k else 0)), (lo(c) - .003, z - (.02 if k else 0)), (hi(c) - .003, z + hh), (hi(a) + .003, z + hh)], mat, y, proj + (.04 if k else 0), .01)


def jambs(b, o, mat, z1=None, w=(.2, .34), h=.3, proj=.02, y=0.0):
    """long-and-short stones up both sides of an opening"""
    z1 = z1 or (o.zs if o.kind != 'rect' else o.z + o.h); n = max(1, round((z1 - o.z) / h)); hh = (z1 - o.z) / n
    for s in (-1, 1):
        for i in range(n):
            q = w[(i + (s > 0)) % 2]; a, c = sorted((o.x + s * o.w / 2, o.x + s * (o.w / 2 + q))); stone(b, a, c, o.z + i * hh, o.z + (i + 1) * hh, mat, y, proj=proj, joint=.003)


def sill(b, o, mat, ov=.16, out=.12, h=.11, y=0.0):
    p = [(y + .14, 0), (y - out, -.02), (y - out - .004, -.05), (y - out + .012, -.062), (y - out + .02, -h), (y - out + .04, -h), (y - out + .045, -h + .02), (y - out + .06, -h), (y + .14, -h)]
    prism_x(b, [(a, o.z + c) for a, c in p], o.x - o.w / 2 - ov, o.x + o.w / 2 + ov, mat)


def moulding(b, pts, prof, mat, y=0.0, closed=False, side=1, tint=None):
    """sweep [(outward, projection)...] along a path in the wall plane"""
    n = len(pts); P = [Vector(p) for p in pts]; off = []; k = len(prof)
    for i in range(n):
        a = P[i - 1] if (i or closed) else P[0] - (P[1] - P[0]); c = P[(i + 1) % n] if (i < n - 1 or closed) else P[-1] + (P[-1] - P[-2]); d0 = (P[i] - a).normalized(); d1 = (c - P[i]).normalized()
        n0 = Vector((-d0.y, d0.x)) * side; n1 = Vector((-d1.y, d1.x)) * side; m = n0 + n1; off.append(m / max(.3, m.dot(n0)))
    v = [(p.x + o.x * u, y - q, p.y + o.y * u) for p, o in zip(P, off) for u, q in prof]; f = []
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for a in range(k - 1): q = (i * k + a, i * k + a + 1, j * k + a + 1, j * k + a); f.append(q[::-1] if side > 0 else q)
    if not closed: e0, e1 = tuple(range(k)), tuple(range((n - 1) * k, n * k)); f += [e0 if side > 0 else e0[::-1], e1[::-1] if side > 0 else e1]
    b.add(v, f, mat, tint=tint)


def ARCHI(w, p): return [(0, 0), (0, p * .7), (w * .1, p * .82), (w * .1, p), (w * .34, p), (w * .4, p * .74), (w * .74, p * .74), (w * .8, p * 1.05), (w, p * 1.05), (w, 0)]


def stone_ring(b, prof, poly, mat, seg=1.05, closed=True, sides=None):
    """moulded course made of separate lengths of stone"""
    n = len(poly); k = len(prof); P = [Vector((p[0], p[1])) for p in poly]; off = []; r = b.rnd
    for i in range(n):
        a, c, d = P[i - 1], P[i], P[(i + 1) % n]
        if not closed and i == 0: a = c - (d - c)
        if not closed and i == n - 1: d = c + (c - a)
        d0 = (c - a).normalized(); d1 = (d - c).normalized(); n0 = Vector((d0.y, -d0.x)); n1 = Vector((d1.y, -d1.x)); m = n0 + n1; off.append(m / max(.25, m.dot(n0)) if m.length > 1e-6 else n0)
    b.ring([(o - .012, z) for o, z in prof], poly, 'TrimDark', closed=closed)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n; L = (P[j] - P[i]).length; q = max(1, round(L / seg)); cut = [0] + [(s + r.uniform(-.18, .18)) / q for s in range(1, q)] + [1]; e = (P[j] - P[i]).normalized(); nn = Vector((e.y, -e.x))
        for a, c in zip(cut, cut[1:]):
            ga, gc = (.004 / L if a > 0 else 0), (.004 / L if c < 1 else 0); jo, jz = r.uniform(-.003, .004), r.uniform(-.002, .002); v = []
            for t in (a + ga, c - gc):
                for o, z in prof: p = (P[i] + off[i] * o).lerp(P[j] + off[j] * o, t) + nn * jo; v.append((p.x, p.y, z + jz))
            b.add(v, [(s, k + s, k + s + 1, s + 1) for s in range(k - 1)] + [tuple(range(k)), tuple(range(k, 2 * k))[::-1]], mat)


def slabs(b, x0, y0, x1, y1, z, mat='RoofSlab', w=.8, d=.62, holes=(), ang=0):
    """paved deck: separate slabs, some settled, some chipped; tops stay within 5 mm of z"""
    r = b.rnd; b.quad((x0, y0, z - .02), (x1, y0, z - .02), (x1, y1, z - .02), (x0, y1, z - .02), 'Soil'); ny = max(1, round((y1 - y0) / d)); h = (y1 - y0) / ny
    for j in range(ny):
        x = x0; ya, yb = y0 + j * h + .005, y0 + (j + 1) * h - .005; first = w * r.uniform(.4, 1)
        while x < x1 - 1e-3:
            q = first if first else w * r.uniform(.8, 1.25); first = 0
            if x1 - x - q < w * .4: q = x1 - x
            a, c = x + .005, x + q - .005; x += q; t = [z + r.uniform(-.005, .003) for _ in range(4)]; k = .012; O = [(a, ya, z - .02), (c, ya, z - .02), (c, yb, z - .02), (a, yb, z - .02)]; I = [[a + k, ya + k, t[0]], [c - k, ya + k, t[1]], [c - k, yb - k, t[2]], [a + k, yb - k, t[3]]]
            if r.random() < .12: i = r.randrange(4); e = r.uniform(.05, .16); I[i][0] += e * (1 if i in (0, 3) else -1); I[i][1] += e * (1 if i < 2 else -1); I[i][2] -= .012
            b.add(O + I, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)


def bricks(b, w, d, z0, z1, mat='BrickRed', bw=.215, bh=.07, tint=None):
    """free-standing brick shaft with every brick modelled"""
    r = b.rnd; b.box((0, 0, (z0 + z1) / 2), (w - .02, d - .02, z1 - z0), 'TrimDark'); n = round((z1 - z0) / bh); h = (z1 - z0) / n
    for t, ro, L in ((T(-w / 2, -d / 2), R(0), w), (T(w / 2, -d / 2), R(90), d), (T(w / 2, d / 2), R(180), w), (T(-w / 2, d / 2), R(270), d)):
        with b.at(t, ro):
            for k in range(n):
                x = 0; q = bw * (.5 if k % 2 else 1)
                while x < L - .01:
                    if L - x - q < .06: q = L - x
                    if r.random() > .012: stone(b, x, min(L, x + q), z0 + k * h, z0 + (k + 1) * h, mat, 0, proj=.0 + r.uniform(0, .004), ch=.005, joint=.005, back=.012, chip=.06)
                    x += q; q = bw


# ------------------------------------------------------------------ roofs of separate tiles
def tiles(b, a, c, e, d, mat='SlateTile', w=.26, exp=.21, t=.016, curve=0.0, miss=.006, slip=.02):
    """a,c = eave left/right, e,d = top right/left (seen from outside). Each slate is its own wedge; curve > 0 gives rolled clay tiles."""
    a, c, e, d = (Vector(q) for q in (a, c, e, d)); r = b.rnd; ux = (c - a).normalized(); nr = ux.cross(d - a).normalized(); uy = nr.cross(ux); L = (d - a).dot(uy); n = max(1, round(L / exp)); h = L / n
    X = lambda p: (p - a).dot(ux); W = X(c); dl, dr = X(d), X(e); lo, hi = lambda q: dl * q / L, lambda q: W + (dr - W) * q / L; b.poly([a, c, e, d], 'Soot'); P = lambda x, y, z: a + ux * x + uy * y + nr * z
    for k in range(n):
        y0, y1 = k * h - (.03 if k == 0 else .012), (k + 1) * h + .03; ya, yb = max(0, y0), min(L, y1); l0, h0, l1, h1 = lo(ya), hi(ya), lo(yb), hi(yb); s = min(l0, l1) - (w / 2 if k % 2 else 0) - .001
        while s < max(h0, h1):
            u = w * r.uniform(.94, 1.06); x0, x1 = s + .003, s + u - .003; s += u; m = r.random()
            if m < miss: continue
            f0, f1, g0, g1 = max(x0, l0), min(x1, h0), max(x0, l1), min(x1, h1)
            if f1 - f0 < .02 and g1 - g0 < .02: continue
            f1, g1 = max(f1, f0 + .001), max(g1, g0 + .001); sl = -r.uniform(.02, .06) if m > 1 - slip else r.uniform(-.004, .004); z = t + r.uniform(-.002, .005) + (.012 if m > 1 - slip else 0); y0_ = y0 + sl; y1_ = min(L, y1 + sl)
            if curve:
                K = 5; pr = [(q / K, curve * math.sin(PI * min(1, q / K / .62)) if q / K < .62 else -curve * .25 * math.sin(PI * (q / K - .62) / .38)) for q in range(K + 1)]
                A = [P(f0 + (f1 - f0) * p, y0_, z + q + curve * .3) for p, q in pr]; B = [P(g0 + (g1 - g0) * p, y1_, .002 + q + curve * .3) for p, q in pr]; C = [q - nr * .016 for q in A]
                b.add(A + B + C, [(q, q + 1, K + 2 + q, K + 1 + q) for q in range(K)] + [(2 * K + 2 + q, 2 * K + 3 + q, q + 1, q) for q in range(K)], mat, smooth=True)
                if f0 <= l0 + .03 or f1 >= h0 - .03 or m < .02:             # verge or gap: close the open side of the roll
                    for p0, p1, q in ((A[0], B[0], 1), (A[-1], B[-1], -1)): g_ = [p0, p1, p1 - nr * (p1 - a).dot(nr), p0 - nr * (p0 - a).dot(nr)]; b.poly(g_ if q > 0 else g_[::-1], mat)
            else: b.add([P(f0, y0_, z), P(f1, y0_, z), P(g1, y1_, .003), P(g0, y1_, .003), P(f0, y0_, 0), P(f1, y0_, 0), P(g1, y1_, 0), P(g0, y1_, 0)], [(0, 1, 2, 3), (4, 5, 1, 0), (5, 6, 2, 1), (7, 4, 0, 3)], mat)


ROOF = {'Slate': dict(mat='SlateTile', w=.25, exp=.2), 'StoneTile': dict(mat='StoneBlock', w=.38, exp=.28, t=.026), 'StoneTileRust': dict(mat='ClayTile', w=.24, exp=.33, t=.02, curve=.035)}


def ridge(b, p, q, mat='ClayTile', r=.13, L=.42):
    """half-round ridge or hip tiles, each lapping the next"""
    p, q = Vector(p), Vector(q); d = q - p; n = max(1, round(d.length / L)); u = d.normalized(); s = Vector((0, 0, 1)).cross(u); s = s.normalized() if s.length > 1e-3 else Vector((1, 0, 0)); up = u.cross(s); A = np.linspace(-.18, PI + .18, 8)
    for i in range(n):
        o = p + d * (i / n) - u * .02; e = p + d * ((i + 1) / n) + u * .03; j = b.rnd.uniform(-.006, .006); rr = r * 1.06
        v = [o + s * (rr * math.cos(a)) + up * (rr * math.sin(a) * .85 + j) for a in A] + [e + s * (r * .96 * math.cos(a)) + up * (r * .96 * math.sin(a) * .85 + j) for a in A] + [o + s * (rr * .86 * math.cos(a)) + up * (rr * .7 * math.sin(a) + j) for a in A]; k = len(A)
        b.add(v, [(k + m + 1, k + m, m, m + 1) for m in range(k - 1)] + [(2 * k + m, 2 * k + m + 1, m + 1, m) for m in range(k - 1)], mat, smooth=True)
        if i == 0: b.poly(v[2 * k:][::-1], mat)                              # mortar closes both ends
        if i == n - 1: b.poly(v[k:2 * k], mat)


def gutter(b, p, q, mat='Iron', r=.075):
    """half-round gutter on brackets"""
    p, q = Vector(p), Vector(q); u = (q - p).normalized(); s = Vector((0, 0, 1)).cross(u); A = np.linspace(PI, 2 * PI, 8); k = len(A); v = [w + s * (rr * math.cos(a)) + Vector((0, 0, rr * math.sin(a))) for w in (p, q) for rr in (r, r - .009) for a in A]
    b.add(v, [f[::-1] for f in [(m, 2 * k + m, 2 * k + m + 1, m + 1) for m in range(k - 1)] + [(k + m + 1, 3 * k + m + 1, 3 * k + m, k + m) for m in range(k - 1)] + [(m, m + 1, k + m + 1, k + m) for m in range(k - 1)] + [(3 * k + m, 3 * k + m + 1, 2 * k + m + 1, 2 * k + m) for m in range(k - 1)] + [(k, 3 * k, 2 * k, 0), (k - 1, 3 * k - 1, 4 * k - 1, 2 * k - 1)]], mat)
    L = (q - p).length
    for i in range(max(2, round(L / .9))): c = p + u * (L * (i + .5) / max(2, round(L / .9))); b.tube([c + s * ((r + .006) * math.cos(a)) + Vector((0, 0, (r + .006) * math.sin(a))) for a in np.linspace(PI, 2 * PI, 6)], .008, mat, 4)


# ------------------------------------------------------------------ behind the glass
def room(b, o, y, t, side=.3, deep=1.15):
    """small modelled room behind a window; t is this window's own random number, shared by everything that lights up together"""
    r = b.rnd; x0, x1, z0, z1 = o.x - o.w / 2 - side, o.x + o.w / 2 + side, o.z - .45, o.z + o.h + .22; y1 = y + deep; lamp = Vector((o.x + r.uniform(-.3, .3) * o.w, y + deep * r.uniform(.45, .8), o.z + o.h * r.uniform(.5, .85)))
    def face(p, u, v, n=3):
        V = [Vector(p) + Vector(u) * (i / n) + Vector(v) * (j / n) for j in range(n + 1) for i in range(n + 1)]; g = [max(0, 1 - (q - lamp).length / 1.9) for q in V]; F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
        b.add(V, F, 'Room', uvs=[[(g[a], V[a].x + V[a].z) for a in f] for f in F], tint=t)
    W, H, D = x1 - x0, z1 - z0, y1 - y; face((x0, y1, z0), (W, 0, 0), (0, 0, H)); face((x0, y, z0), (0, D, 0), (0, 0, H)); face((x1, y1, z0), (0, -D, 0), (0, 0, H)); face((x0, y, z0), (W, 0, 0), (0, D, 0)); face((x0, y1, z1), (W, 0, 0), (0, -D, 0))
    dark = lambda c, d: b.box(c, d, 'WoodDark')
    if r.random() < .6: dark((o.x + r.uniform(-.25, .25) * o.w, y1 - .15, z0 + .8), (o.w * r.uniform(.5, .9), .28, 1.6))
    if r.random() < .6: q = (o.x + r.uniform(-.3, .3) * o.w, o.z + o.h * r.uniform(.45, .8)); dark((q[0], y1 - .03, q[1]), (.42, .04, .34)); b.box((q[0], y1 - .055, q[1]), (.34, .02, .26), 'Paper')
    with b.at(T(*lamp)): b.add([(.09 * math.cos(a) * s, .09 * math.sin(a) * s, z) for s, z in ((1.25, -.08), (.7, .09)) for a in np.linspace(0, 2 * PI, 9)[:-1]], [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)], 'Room', uvs=[[(1.15, 0)] * 4] * 8, tint=t); b.cyl((0, 0, -.32), (0, 0, -.06), .02, 'Brass', 6)


def drape(b, x0, x1, z0, z1, y, t, folds=5, amp=.028, mat='Curtain'):
    n = max(4, folds * 4); X = np.linspace(0, 1, n + 1); ph = b.rnd.uniform(0, 6); v = []
    for z, k in ((z0, 1.0), ((z0 + z1) / 2, .8), (z1, .55)): v += [(x0 + (x1 - x0) * u, y + amp * k * math.sin(u * folds * 2 * PI + ph) + amp * .4 * math.sin(u * folds * 4.4 * PI), z + (.012 * math.sin(u * 9 + ph) if z == z0 else 0)) for u in X]
    m = n + 1; b.add(v, [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(2) for i in range(n)], mat, smooth=True, tint=t)


def dressing(b, o, y, t):
    """curtains, blinds and things on the inner sill"""
    r = b.rnd; k = r.random(); x0, x1, z0, z1 = o.x - o.w / 2, o.x + o.w / 2, o.z, o.z + o.h
    if k < .42:
        w = o.w * r.uniform(.16, .34)
        for s, a in ((-1, x0 - .05), (1, x1 + .05)): drape(b, *sorted((a, a - s * w * r.uniform(.8, 1.2))), z0 + .02, z1 + .04, y + .07, t, 3)
    elif k < .56: drape(b, x0 - .04, x1 + .04, z0 + .02, z1 + .04, y + .07, t, max(5, round(o.w * 8)))
    elif k < .7: drape(b, x0 - .02, x1 + .02, z0, z0 + o.h * r.uniform(.42, .55), y + .06, t, max(5, round(o.w * 9)), .014)
    elif k < .84: h = o.h * r.uniform(.2, .6); drape(b, x0 - .02, x1 + .02, z1 - h, z1 + .03, y + .05, t, 1, .004); b.cyl((x0, y + .05, z1 - h), (x1, y + .05, z1 - h), .012, 'WoodPale', 6)
    for _ in range(r.choice((0, 0, 1, 2, 3))):
        with b.at(T(r.uniform(x0 + .12, x1 - .12), y + .13, z0 + .01)):
            q = r.uniform(.6, 1.1); b.lathe([(.05 * q, 0), (.075 * q, .06 * q), (.07 * q, .16 * q), (.035 * q, .2 * q), (.04 * q, .25 * q)], 8, r.choice(('Terracotta', 'Bottle_Green', 'Ceramic', 'Bottle_Amber', 'Brass')))


def glazing(b, o, y, nx, nz, mat='Glass_Window', lim=None):
    """panes set a touch crooked, as in old sashes, so each catches the sky differently"""
    r = b.rnd; x0 = o.x - o.w / 2; lim = lim or (o.zs if o.kind != 'rect' else o.z + o.h)
    if o.kind == 'circ' or nx < 1 or lim - o.z < .05: lp = o.loop(); b.add([(p[0], y, p[1]) for p in lp], [tuple(range(len(lp)))], mat, uvs=[[((p[0] - x0) / o.w, (p[1] - o.z) / o.h) for p in lp]]); return
    for i in range(nx):
        for j in range(nz):
            a, c, e, f = x0 + o.w * i / nx, x0 + o.w * (i + 1) / nx, o.z + (lim - o.z) * j / nz, o.z + (lim - o.z) * (j + 1) / nz; k = (c - a) * .012; q = [r.uniform(-k, k) for _ in range(3)]
            b.quad((a, y + q[0] + q[1], e), (c, y - q[0] + q[1], e), (c, y - q[0] - q[1], f), (a, y + q[0] - q[1], f), mat, uvs=[[(0, 0), (1, 0), (1, 1), (0, 1)]])
    if o.kind != 'rect': pts = [(x0, lim), (x0 + o.w, lim)] + [p for p in o.top[::-1]][1:-1]; b.add([(p[0], y, p[1]) for p in pts], [tuple(range(len(pts)))], mat, uvs=[[((p[0] - x0) / o.w, .5 + .4 * (p[1] - lim) / o.w) for p in pts]])


# ------------------------------------------------------------------ weather marks
def streak(b, x, z, w, h, kind='Stain_Drip', y=-.02):
    """rain and soot marks hanging below a ledge"""
    u = b.rnd.random(); k = w / 1.7
    uv = [(u, 0), (u + k, 0), (u + k, 1), (u, 1)] if kind != 'Stain_Rust' else [(.18, 0), (.82, 0), (.82, 1), (.18, 1)]
    b.quad((x - w / 2, y, z - h), (x + w / 2, y, z - h), (x + w / 2, y, z), (x - w / 2, y, z), kind, uvs=[uv])


def foot(b, x0, x1, z, h, kind='Stain_Foot', y=-.02):
    u = b.rnd.random(); k = (x1 - x0) / 1.8
    if x1 - x0 > .1: b.quad((x0, y, z), (x1, y, z), (x1, y, z + h), (x0, y, z + h), kind, uvs=[[(u, 0), (u + k, 0), (u + k, 1), (u, 1)]])


# ------------------------------------------------------------------ leaves
def foliage(b, P, D, N, size, kind='LeafBeech', bend=.18, batch=40):
    """P base points, D growth directions, N upper-face directions, size lengths. Real leaf outlines, slightly curled."""
    P, D, N = (np.asarray(q, float).reshape(-1, 3) for q in (P, D, N)); n = len(P); size = np.broadcast_to(np.asarray(size, float), (n,)); D = D / np.linalg.norm(D, axis=1)[:, None]; N = N - D * (N * D).sum(1)[:, None]; N /= np.maximum(np.linalg.norm(N, axis=1), 1e-6)[:, None]; S_ = np.cross(D, N)
    r = np.random.default_rng(b.rnd.randrange(1 << 30)); sh = SHAPES[kind]; pick = r.integers(0, len(sh), n)
    for k, st in enumerate(sh):
        idx = np.nonzero(pick == k)[0]; st = np.array(st); v0, v1 = st[0, 0], st[-1, 0]; H = v1 - v0; uc = (st[0, 1] + st[0, 2]) / 2 if kind != 'Grass' else st[:, 1:].mean(); K = len(st); t = (st[:, 0] - v0) / H; L_, R_ = (st[:, 1] - uc) / H, (st[:, 2] - uc) / H
        for q in range(0, len(idx), batch):
            j = idx[q:q + batch]; m = len(j); s = size[j][:, None, None]; bd = (bend * r.uniform(.3, 1.6, m))[:, None]; pos = lambda X, cup: P[j][:, None] + s * (D[j][:, None] * t[None, :, None] + S_[j][:, None] * X[None, :, None] - N[j][:, None] * ((bd * t ** 2) - cup * np.abs(X))[..., None])
            V = np.stack([pos(L_, .18), pos(R_, .18)], 2).reshape(-1, 3); F = []; U = []
            for i in range(m):
                o = i * 2 * K
                for a in range(K - 1): F.append((o + 2 * a + 1, o + 2 * a, o + 2 * a + 2, o + 2 * a + 3)); U.append([(st[a, 2], st[a, 0]), (st[a, 1], st[a, 0]), (st[a + 1, 1], st[a + 1, 0]), (st[a + 1, 2], st[a + 1, 0])])
            b.add(V, F, kind, uvs=U, smooth=True)


def bush(b, c, rad, n, size, kind='LeafBeech'):
    """leaves filling an ellipsoid, thicker toward the outside"""
    r = np.random.default_rng(b.rnd.randrange(1 << 30)); u = r.normal(size=(n, 3)); u /= np.linalg.norm(u, axis=1)[:, None]; k = r.uniform(.35, 1, n) ** .5; P = np.array(c) + u * k[:, None] * np.array(rad); D = u + r.normal(size=(n, 3)) * .6 + np.array([0, 0, .1]); N = u * .4 + np.array([0, 0, 1.0]) + r.normal(size=(n, 3)) * .5
    foliage(b, P, D, N, size * r.uniform(.6, 1.3, n), kind)


def ivy(b, x, z0, L, z1, ops, n=5, spread=2.2, size=.11, dens=26):
    """climber that starts at (x,z0), forks upward over a wall and keeps clear of openings"""
    r = b.rnd; free = lambda px, pz: .1 < px < L - .1 and pz < z1 and not any(abs(px - o.x) < half_at(o, min(max(pz, o.z), o.z + o.h)) + .1 and o.z - .12 < pz < o.z + o.h + .12 for o in ops); P, D, N = [], [], []; tips = [(x + r.uniform(-.25, .25), z0, r.uniform(-.35, .35), .022, r.uniform(.5, 1) * (z1 - z0) * 1.25) for _ in range(n)]
    while tips:
        px, pz, a, rad, left = tips.pop(); pts = [(px, -.02, pz)]
        while left > 0 and len(pts) < 90:
            a += r.uniform(-.28, .28); a *= .94; s = .13; qx, qz = px + math.sin(a) * s, pz + math.cos(a) * s
            if not free(qx, qz):
                for da in (.7, -.7, 1.25, -1.25, 1.8, -1.8):
                    qx, qz = px + math.sin(a + da) * s, pz + math.cos(a + da) * s
                    if free(qx, qz): a += da; break
                else: break
            px, pz = qx, qz; left -= s; pts.append((px, -.025 - r.uniform(0, .02), pz))
            for _ in range(max(1, round(dens * s * (1.0 if left > .4 else .6)))):
                e = r.uniform(-1, 1); P.append((px + e * .2, -.03 - r.random() * .1, pz + r.uniform(-.2, .16))); q = r.uniform(-1.1, 1.1); D.append((math.sin(q), -.45 - r.random() * .4, -math.cos(q) * .75)); N.append((r.uniform(-.35, .35), -1, .75 + r.uniform(-.3, .4)))
            if rad > .009 and r.random() < .17 and abs(px - x) < spread: tips.append((px, pz, a + r.choice((-1, 1)) * r.uniform(.6, 1.2), rad * .7, left * r.uniform(.4, .85)))
        if len(pts) > 2: b.tube(pts, [rad * (1 - .75 * i / len(pts)) for i in range(len(pts))], 'Bark', 5, cap=False)
    if P: foliage(b, P, D, N, [size * r.uniform(.55, 1.35) for _ in P], 'LeafIvy')
