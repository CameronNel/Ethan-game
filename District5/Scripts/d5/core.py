"""Geometry builder used by every District 5 model. Runs inside Blender (bpy)."""
import bpy, math, random, os
import numpy as np
from contextlib import contextmanager
from mathutils import Matrix, Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
TEX = os.path.join(ROOT, 'Textures')
BLEND = os.path.join(ROOT, 'Blender')
MATLIB = os.path.join(BLEND, 'D5_Materials.blend')
PI = math.pi

# metres covered by one texture repeat, per material (default 2)
TILE = {}
# materials whose grain should follow the long side of a part
GRAIN = {'WoodDark', 'WoodPlank', 'WoodPainted_Green', 'WoodPainted_Red', 'WoodPainted_Blue', 'WoodPale'}


# separate stones and tiles: each takes its own piece of the scan
JIT = {'StoneBlock', 'StoneBlockWarm', 'StoneBlockDark', 'Trim', 'TrimDark', 'SlateTile', 'ClayTile', 'RoofSlab', 'Iron', 'Brass', 'Copper', 'BrickRed'}


def T(x=0, y=0, z=0):
    return Matrix.Translation((x, y, z))


def R(deg, axis='Z'):
    return Matrix.Rotation(math.radians(deg), 4, axis)


def S(x, y=None, z=None):
    y = x if y is None else y
    z = x if z is None else z
    return Matrix.Diagonal((x, y, z, 1))


class MB:
    """Mesh builder: collects parts, then writes one Blender mesh."""

    def __init__(s, seed=0):
        s.rnd = random.Random(seed)
        s.V = []; s.nv = 0
        s.F = []; s.FM = []; s.FS = []; s.FT = []; s.FG = []
        s.UV = []            # per face: None or list of (u,v) metres
        s.mats = []
        s.stack = [Matrix.Identity(4)]

    # -- transforms
    @contextmanager
    def at(s, *ms):
        m = s.stack[-1]
        for k in ms:
            m = m @ k
        s.stack.append(m)
        try:
            yield s
        finally:
            s.stack.pop()

    def mi(s, name):
        if name not in s.mats:
            s.mats.append(name)
        return s.mats.index(name)

    def add(s, verts, faces, mat, uvs=None, smooth=False, tint=None, grain=None):
        m = np.array(s.stack[-1])
        v = np.asarray(verts, dtype=float).reshape(-1, 3)
        v = v @ m[:3, :3].T + m[:3, 3]
        o = s.nv
        s.V.append(v); s.nv += len(v)
        flip = np.linalg.det(m[:3, :3]) < 0
        k = s.mi(mat)
        t = s.rnd.random() if tint is None else tint
        g = None
        if grain is not None:
            g = m[:3, :3] @ np.asarray(grain, float)
        for i, f in enumerate(faces):
            f = [a + o for a in f]
            u = uvs[i] if uvs is not None else None
            if flip:
                f = f[::-1]
                if u is not None:
                    u = u[::-1]
            s.F.append(f); s.FM.append(k); s.FS.append(smooth); s.FT.append(t); s.FG.append(g); s.UV.append(u)

    # -- primitives
    def quad(s, a, b, c, d, mat, **k):
        s.add([a, b, c, d], [(0, 1, 2, 3)], mat, **k)

    def sheet(s, pts, mat, t=.012):
        """Thin two-sided panel (real back face, so it never vanishes)."""
        a, b_, c = (np.array(p, float) for p in pts[:3]); n = np.cross(b_ - a, c - a); n = n / np.linalg.norm(n) * t / 2
        s.poly([tuple(np.array(p) + n) for p in pts], mat); s.poly([tuple(np.array(p) - n) for p in pts][::-1], mat)

    def poly(s, pts, mat, **k):
        s.add(pts, [tuple(range(len(pts)))], mat, **k)

    def box(s, c, d, mat, bev=0.0, grain=None, tint=None, skip=()):
        """c centre, d full size. skip: subset of 'x-','x+','y-','y+','z-','z+' (sharp boxes only)."""
        hx, hy, hz = d[0] / 2, d[1] / 2, d[2] / 2
        if grain is None and mat in GRAIN:
            i = max(range(3), key=lambda i: d[i])
            grain = [0, 0, 0]; grain[i] = 1
        cx, cy, cz = c
        if bev <= 0 or min(hx, hy, hz) <= bev * 1.05:
            v = [(cx + sx * hx, cy + sy * hy, cz + sz * hz) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
            fs = {'z-': (0, 2, 3, 1), 'z+': (4, 5, 7, 6), 'y-': (0, 1, 5, 4), 'y+': (2, 6, 7, 3), 'x-': (0, 4, 6, 2), 'x+': (1, 3, 7, 5)}
            s.add(v, [f for n, f in fs.items() if n not in skip], mat, grain=grain, tint=tint)
            return
        b = bev
        v = []; ix = {}
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    for ax in range(3):
                        p = [sx * (hx - b), sy * (hy - b), sz * (hz - b)]
                        p[ax] = (sx * hx, sy * hy, sz * hz)[ax]
                        ix[sx, sy, sz, ax] = len(v)
                        v.append((cx + p[0], cy + p[1], cz + p[2]))
        f = []
        for a in (-1, 1):
            q = [ix[a, -1, -1, 0], ix[a, 1, -1, 0], ix[a, 1, 1, 0], ix[a, -1, 1, 0]]; f.append(q if a > 0 else q[::-1])
            q = [ix[-1, a, -1, 1], ix[-1, a, 1, 1], ix[1, a, 1, 1], ix[1, a, -1, 1]]; f.append(q if a > 0 else q[::-1])
            q = [ix[-1, -1, a, 2], ix[1, -1, a, 2], ix[1, 1, a, 2], ix[-1, 1, a, 2]]; f.append(q if a > 0 else q[::-1])
        for a in (-1, 1):
            for e in (-1, 1):
                q = [ix[a, e, -1, 0], ix[a, e, -1, 1], ix[a, e, 1, 1], ix[a, e, 1, 0]]; f.append(q if a * e > 0 else q[::-1])
                q = [ix[a, -1, e, 0], ix[a, 1, e, 0], ix[a, 1, e, 2], ix[a, -1, e, 2]]; f.append(q if a * e > 0 else q[::-1])
                q = [ix[-1, a, e, 1], ix[-1, a, e, 2], ix[1, a, e, 2], ix[1, a, e, 1]]; f.append(q if a * e > 0 else q[::-1])
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    q = [ix[sx, sy, sz, 0], ix[sx, sy, sz, 1], ix[sx, sy, sz, 2]]
                    f.append(q if sx * sy * sz > 0 else q[::-1])
        s.add(v, f, mat, grain=grain, tint=tint)

    def bar(s, p0, p1, w, h, mat, bev=0.0, up=(0, 0, 1)):
        """Rectangular beam from p0 to p1 (w across, h along up)."""
        p0 = Vector(p0); p1 = Vector(p1); d = p1 - p0; L = d.length
        if L < 1e-5:
            return
        x = d.normalized(); u = Vector(up)
        if abs(x.dot(u)) > 0.99:
            u = Vector((0, 1, 0))
        y = u.cross(x).normalized(); z = x.cross(y)
        m = Matrix((x, y, z)).transposed().to_4x4(); m.translation = (p0 + p1) / 2
        with s.at(m):
            s.box((0, 0, 0), (L, w, h), mat, bev)

    def lathe(s, prof, n, mat, smooth=True, a0=0, a1=360, cap=False, tint=None):
        """Revolve [(r,z)...] about local Z."""
        full = abs(a1 - a0) >= 360
        cols = n if full else n + 1
        v = []; L = [0]
        for i in range(1, len(prof)):
            L.append(L[-1] + math.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]))
        rm = max(p[0] for p in prof)
        for i in range(cols):
            a = math.radians(a0 + (a1 - a0) * i / n)
            for r, z in prof:
                v.append((r * math.cos(a), r * math.sin(a), z))
        k = len(prof); f = []; uv = []
        arc = math.radians(a1 - a0) * rm / n
        for i in range(n):
            j = (i + 1) % cols
            for q in range(k - 1):
                a, b, c, d = i * k + q, j * k + q, j * k + q + 1, i * k + q + 1
                u0, u1 = i * arc, (i + 1) * arc
                ff = [(a, (u0, L[q])), (b, (u1, L[q])), (c, (u1, L[q + 1])), (d, (u0, L[q + 1]))]
                if prof[q][0] < 1e-6:
                    ff = [ff[0], ff[2], ff[3]]
                elif prof[q + 1][0] < 1e-6:
                    ff = [ff[0], ff[1], ff[2]]
                f.append([x[0] for x in ff]); uv.append([x[1] for x in ff])
        s.add(v, f, mat, uvs=uv, smooth=smooth, tint=tint)
        if cap:
            for e, rev in ((0, True), (k - 1, False)):
                if prof[e][0] > 1e-6:
                    q = [v[i * k + e] for i in range(cols)]
                    s.poly(q[::-1] if rev else q, mat)

    def cyl(s, p0, p1, r, mat, n=12, r1=None, cap=True, smooth=True):
        r1 = r if r1 is None else r1
        p0 = Vector(p0); p1 = Vector(p1); d = p1 - p0
        q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); q.translation = p0
        with s.at(q):
            s.lathe([(r, 0), (r1, d.length)], n, mat, smooth, cap=cap)

    def tube(s, pts, r, mat, n=10, cap=True, closed=False):
        P = [Vector(p) for p in pts]
        m = len(P)
        up = None; v = []; dist = 0; D = []
        for i, p in enumerate(P):
            a = P[(i - 1) % m] if (i > 0 or closed) else P[i]
            b = P[(i + 1) % m] if (i < m - 1 or closed) else P[i]
            t = (b - a).normalized()
            if up is None:
                up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            x = up.cross(t)
            if x.length < 1e-4:
                x = Vector((1, 0, 0)).cross(t)
            x.normalize(); up = t.cross(x)
            if i:
                dist += (p - P[i - 1]).length
            D.append(dist)
            rr = r[i] if isinstance(r, (list, tuple)) else r
            for k in range(n):
                an = 2 * PI * k / n
                w = p + x * (math.cos(an) * rr) + up * (math.sin(an) * rr)
                v.append(tuple(w))
        f = []; uv = []; rr = r[0] if isinstance(r, (list, tuple)) else r
        arc = 2 * PI * rr / n
        for i in range(m if closed else m - 1):
            j = (i + 1) % m
            d1 = D[j] if j else D[-1] + 0.1
            for k in range(n):
                k2 = (k + 1) % n
                f.append((i * n + k, i * n + k2, j * n + k2, j * n + k))
                uv.append([(k * arc, D[i]), ((k + 1) * arc, D[i]), ((k + 1) * arc, d1), (k * arc, d1)])
        s.add(v, f, mat, uvs=uv, smooth=True)
        if cap and not closed:
            s.poly(v[:n][::-1], mat); s.poly(v[-n:], mat)

    def pipe(s, pts, r, mat, bend=None, n=12, flange=True, fmat=None, seg=6):
        """Pipe with rounded bends and flanged joints."""
        bend = bend or r * 2.2
        P = [Vector(p) for p in pts]; out = [P[0]]; joints = []
        for i in range(1, len(P) - 1):
            a = (P[i - 1] - P[i]); b = (P[i + 1] - P[i])
            la, lb = a.length, b.length
            a.normalize(); b.normalize()
            ang = a.angle(b)
            if ang > 3.1:
                out.append(P[i]); continue
            t = min(bend / math.tan(ang / 2), la * 0.48, lb * 0.48)
            rad = t * math.tan(ang / 2)
            A = P[i] + a * t; B = P[i] + b * t
            c = P[i] + (a + b).normalized() * (rad / math.sin(ang / 2))
            va = A - c; vb = B - c; tot = va.angle(vb)
            for k in range(seg + 1):
                q = k / seg
                w = (va * math.sin((1 - q) * tot) + vb * math.sin(q * tot)) / math.sin(tot)
                out.append(c + w)
            joints += [(A, a), (B, b)]
        out.append(P[-1])
        s.tube(out, r, mat, n)
        if flange:
            joints += [(P[0], (P[0] - P[1]).normalized()), (P[-1], (P[-1] - P[-2]).normalized())]
            for p, d in joints:
                s.cyl(p - d * r * 0.22, p + d * r * 0.22, r * 1.32, fmat or mat, n)

    def ring(s, prof, poly, mat, closed=True, smooth=False, tint=None):
        """Sweep moulding profile [(out,z)...] around a CCW 2D outline with mitred corners."""
        n = len(poly); k = len(prof)
        P = [Vector((p[0], p[1])) for p in poly]
        off = []
        for i in range(n):
            a, b, c = P[i - 1], P[i], P[(i + 1) % n]
            if not closed and i == 0: a = b - (c - b)
            if not closed and i == n - 1: c = b + (b - a)
            d0 = (b - a).normalized(); d1 = (c - b).normalized()
            n0 = Vector((d0.y, -d0.x)); n1 = Vector((d1.y, -d1.x))
            m = n0 + n1
            m = m / max(0.25, m.dot(n0)) if m.length > 1e-6 else n0
            off.append(m)
        v = []
        for i in range(n):
            for o, z in prof:
                q = P[i] + off[i] * o
                v.append((q.x, q.y, z))
        L = [0]
        for i in range(1, k):
            L.append(L[-1] + math.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]))
        f = []; uv = []; d = 0
        for i in range(n if closed else n - 1):
            j = (i + 1) % n; e = (P[j] - P[i]).length
            for q in range(k - 1):
                f.append((i * k + q, j * k + q, j * k + q + 1, i * k + q + 1))
                uv.append([(d, L[q]), (d + e, L[q]), (d + e, L[q + 1]), (d, L[q + 1])])
            d += e
        s.add(v, f, mat, uvs=uv, smooth=smooth, tint=tint)
        if not closed:
            s.add([v[q] for q in range(k)], [tuple(range(k))], mat)
            s.add([v[(n - 1) * k + q] for q in range(k)], [tuple(range(k))[::-1]], mat)

    def extrude(s, pts, z0, z1, mat, cap=None, smooth=False, bottom=True):
        """Extrude CCW 2D outline from z0 to z1."""
        n = len(pts)
        v = [(p[0], p[1], z0) for p in pts] + [(p[0], p[1], z1) for p in pts]
        s.add(v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat, smooth=smooth)
        s.poly(v[n:], cap or mat)
        if bottom:
            s.poly(v[:n][::-1], cap or mat)

    def ringplate(s, outer, inner, z0, z1, mat):
        """Flat ring between two equal-count outlines."""
        n = len(outer)
        v = [(*p, z0) for p in outer] + [(*p, z1) for p in outer] + [(*p, z0) for p in inner] + [(*p, z1) for p in inner]
        f = []
        for i in range(n):
            j = (i + 1) % n
            f += [(i, j, n + j, n + i), (2 * n + j, 2 * n + i, 3 * n + i, 3 * n + j),
                  (n + i, n + j, 3 * n + j, 3 * n + i), (j, i, 2 * n + i, 2 * n + j)]
        s.add(v, f, mat)

    def gear(s, r, teeth, th, mat, spokes=5, hub=0.16, rim=0.2, hubmat=None):
        """Spoked gear in local XY plane, centred, thickness th."""
        td = 2 * PI * r / teeth * 0.42
        out = []; inn = []; ri = min(r * (1 - rim), (r - td) * .86)
        for i in range(teeth):
            a = 2 * PI * i / teeth; w = 2 * PI / teeth
            for fa, fr in ((0.0, 0), (0.26, 0), (0.36, 1), (0.64, 1), (0.74, 0)):
                rr = r - td + td * fr * 1.0
                an = a + fa * w
                out.append((rr * math.cos(an), rr * math.sin(an)))
                inn.append((ri * math.cos(an), ri * math.sin(an)))
        s.ringplate(out, inn, -th / 2, th / 2, mat)
        hr = r * hub
        for i in range(spokes):
            a = 360 * i / spokes
            with s.at(R(a)):
                v = []
                for x, w in ((hr * 0.7, r * 0.09), (ri * 1.02, r * 0.055)):
                    v += [(x, -w, -th * 0.3), (x, w, -th * 0.3), (x, w, th * 0.3), (x, -w, th * 0.3)]
                s.add(v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)
        s.cyl((0, 0, -th * 0.8), (0, 0, th * 0.8), hr, hubmat or mat, 14)
        s.cyl((0, 0, -th * 1.1), (0, 0, th * 1.1), hr * 0.45, hubmat or mat, 10)

    def sphere(s, c, r, mat, n=14, m=8, sz=1.0, z0=-1.0, z1=1.0):
        prof = []
        for i in range(m + 1):
            a = -PI / 2 + PI * i / m
            z = math.sin(a)
            if z < z0 - 1e-6 or z > z1 + 1e-6:
                continue
            prof.append((r * math.cos(a) if abs(z) < 0.9999 else 0, r * z * sz))
        with s.at(T(*c)):
            s.lathe(prof, n, mat)

    def rivets(s, p0, p1, n, r, mat, nrm):
        p0 = Vector(p0); p1 = Vector(p1); q = Vector(nrm).to_track_quat('Z', 'Y').to_matrix().to_4x4()
        for i in range(n):
            q.translation = p0.lerp(p1, (i + 0.5) / n)
            with s.at(q):
                s.lathe([(r, 0), (r * 0.75, r * 0.55), (0, r * 0.75)], 6, mat, tint=0.5)

    def railing(s, p0, p1, h, mat, style=0, post=1.6, r=0.018):
        p0 = Vector(p0); p1 = Vector(p1); d = p1 - p0; L = d.length
        n = max(1, round(L / post)); up = Vector((0, 0, h))
        for i in range(n + 1):
            p = p0.lerp(p1, i / n)
            s.cyl(p, p + up * 1.05, r * 1.5, mat, 6)
            s.sphere(p + up * 1.09, r * 2.3, mat, 8, 4)
        s.bar(p0 + up, p1 + up, r * 2.6, r * 1.7, mat)
        s.bar(p0 + up * 0.12, p1 + up * 0.12, r * 1.6, r * 1.6, mat)
        if style == 0:
            k = max(2, round(L / 0.14))
            for i in range(1, k):
                p = p0.lerp(p1, i / k)
                s.cyl(p + up * 0.12, p + up, r * 0.6, mat, 4, cap=False)
        elif style == 1:
            k = max(1, round(L / 0.55)); x = d.normalized()
            for i in range(k):
                c = p0 + d * ((i + 0.5) / k) + up * 0.55
                w = L / k / 2 * 0.8; hh = h * 0.36
                s.tube([c + x * (w * math.cos(a)) + Vector((0, 0, hh * math.sin(a))) for a in np.linspace(0, 2 * PI, 13)[:-1]], r * 0.7, mat, 5, closed=True)
            s.bar(p0 + up * 0.94, p1 + up * 0.94, r * 1.2, r * 1.2, mat)
        else:
            for q in (0.4, 0.7):
                s.bar(p0 + up * q, p1 + up * q, r * 1.4, r * 1.4, mat)

    _tc = {}

    def text(s, body, size, depth, mat, font='LiberationSerif-Bold'):
        """Raised lettering in local XZ plane facing -Y, centred."""
        key = (body, font)
        if key not in MB._tc:
            c = bpy.data.curves.new('t', 'FONT'); c.body = body
            p = f'/usr/share/fonts/truetype/liberation/{font}.ttf'
            if os.path.exists(p):
                c.font = bpy.data.fonts.load(p, check_existing=True)
            c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = 0.5; c.resolution_u = 2
            o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o)
            me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
            MB._tc[key] = ([tuple(v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
            bpy.data.objects.remove(o); bpy.data.curves.remove(c)
        v, f = MB._tc[key]
        s.add([(x * size, -(z) * depth, y * size) for x, y, z in v], [q for q in f], mat, tint=0.5)

    # -- output
    def mesh(s, name, grime=1.0):
        me = bpy.data.meshes.new(name)
        V = np.concatenate(s.V) if s.V else np.zeros((0, 3))
        nf = len(s.F)
        cnt = np.array([len(f) for f in s.F], dtype=np.int32)
        start = np.concatenate([[0], np.cumsum(cnt)[:-1]]).astype(np.int32)
        idx = np.fromiter((a for f in s.F for a in f), dtype=np.int32, count=int(cnt.sum()))
        me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel())
        me.loops.add(len(idx)); me.loops.foreach_set('vertex_index', idx)
        me.polygons.add(nf); me.polygons.foreach_set('loop_start', start)
        me.polygons.foreach_set('material_index', np.array(s.FM, dtype=np.int32))
        me.update(calc_edges=True)
        for m in s.mats:
            me.materials.append(material(m))
        # normals per face (Newell-free: use Blender's)
        N = np.zeros(nf * 3, dtype=np.float32); me.polygons.foreach_get('normal', N); N = N.reshape(-1, 3).astype(float)
        up = np.array([0, 0, 1.0])
        t = np.cross(up, N); ln = np.linalg.norm(t, axis=1); flat = ln < 0.05
        t[flat] = (1, 0, 0); ln[flat] = 1; t /= ln[:, None]
        b = np.cross(N, t)
        for i, g in enumerate(s.FG):
            if g is not None:
                q = g - N[i] * np.dot(g, N[i]); l = np.linalg.norm(q)
                if l > 0.05 * np.linalg.norm(g):
                    b[i] = q / l; t[i] = np.cross(b[i], N[i])
        fi = np.repeat(np.arange(nf), cnt)
        P = V[idx]
        uv = np.stack([(P * t[fi]).sum(1), (P * b[fi]).sum(1)], 1)
        # small random offset per part so repeats never line up on grain / trim pieces
        for i, u in enumerate(s.UV):
            if u is not None:
                uv[start[i]:start[i] + cnt[i]] = u
        jit = np.array([m in JIT for m in s.mats])[np.array(s.FM)]
        off = np.array([(ft * 7.31 % 1, ft * 3.77 % 1) if g is not None or j else (0, 0) for ft, g, j in zip(s.FT, s.FG, jit)]).reshape(-1, 2)
        ts = np.array([TILE.get(m, 2.0) for m in s.mats])[np.array(s.FM)]
        uv = uv / ts[fi][:, None] + off[fi]
        l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', uv.astype(np.float32).ravel())
        # vertex colour: R grime near ground, G per-part variation, B spare
        c = me.color_attributes.new('Wear', 'BYTE_COLOR', 'CORNER')
        z = P[:, 2]
        g = np.clip(np.exp(-np.clip(z, 0, None) / 1.1) * grime, 0, 1)
        col = np.stack([g, np.array(s.FT)[fi], np.zeros(len(fi)), np.ones(len(fi))], 1)
        c.data.foreach_set('color', col.astype(np.float32).ravel())
        me.polygons.foreach_set('use_smooth', np.array(s.FS, dtype=bool))
        me.validate(clean_customdata=False)
        if any(s.FS):
            me.set_sharp_from_angle(angle=math.radians(40))
        me.update()
        return me


def rect(w, d, cx=0, cy=0):
    return [(cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2), (cx + w / 2, cy + d / 2), (cx - w / 2, cy + d / 2)]


def circle(r, n, cx=0, cy=0, a0=0):
    return [(cx + r * math.cos(a0 + 2 * PI * i / n), cy + r * math.sin(a0 + 2 * PI * i / n)) for i in range(n)]


def material(name):
    """Material from the shared library (linked), so every model shares one copy."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    if os.path.exists(MATLIB):
        with bpy.data.libraries.load(MATLIB, link=True, relative=False) as (a, b):
            if name in a.materials:
                b.materials = [name]
        m = bpy.data.materials.get(name)
        if m:
            return m
    print('!! missing material', name)
    m = bpy.data.materials.new(name)
    return m


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MB._tc.clear()
