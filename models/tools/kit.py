"""Peças comuns aos carros desenhados de raiz no Blender (tiradas de cybertruck.py): materiais, chapas, sólidos, rodas, almofadas.
Usado por model3.py. O cybertruck.py continua com a sua cópia, porque já está publicado."""
import bpy, bmesh, math
from mathutils import Vector, Matrix

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
# ---------------------------------------------------------------- materiais
def srgb(c):
    c /= 255
    return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
MATS = {}
def mat(name, hexcol, rough, metal=0., alpha=1., two=False):
    m = bpy.data.materials.new(name); b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*[srgb(int(hexcol[i:i + 2], 16)) for i in (1, 3, 5)], 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        if hasattr(m, 'surface_render_method'): m.surface_render_method = 'BLENDED'
    m.use_backface_culling = not two
    MATS[name] = m
# ---------------------------------------------------------------- construção
PARTS = {}        # nome do nó -> lista de objetos a juntar
def finish(bm, group, material, bevel=0., ang=8, seg=2, side=0, merge=True, ss=0):
    """dá espessura às arestas, passa a objeto e guarda para juntar por grupo; ss: superfície suave (subdivisão, como os estofos)"""
    if merge: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    if bevel:
        bm.normal_update()
        es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(ang)]
        if es: bmesh.ops.bevel(bm, geom=es, offset=bevel, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    me = bpy.data.meshes.new(group); bm.to_mesh(me); bm.free()
    for mt in (material if isinstance(material, (list, tuple)) else [material]): me.materials.append(MATS[mt])
    for p in me.polygons: p.use_smooth = True
    if not ss: me.set_sharp_from_angle(angle=math.radians(36))
    o = bpy.data.objects.new(group, me); scn.collection.objects.link(o)
    if ss:   # Catmull-Clark: a malha de controlo vira uma superfície curva e lisa
        m = o.modifiers.new('ss', 'SUBSURF'); m.levels = m.render_levels = ss
        dg = bpy.context.evaluated_depsgraph_get(); me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me2
        for p in me2.polygons: p.use_smooth = True
    PARTS.setdefault(group, []).append(o)
    return o

def orient(bm, d):
    """normais coerentes, com a maior face virada para d"""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
    f = max(bm.faces, key=lambda f: f.calc_area() * abs(f.normal.dot(d)))
    if f.normal.dot(d) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)

def hem(bm, vec):
    """aba à volta da chapa: as arestas do contorno descem por vec (vetor, ou função do ponto)"""
    es = [e for e in bm.edges if e.is_boundary]
    r = bmesh.ops.extrude_edge_only(bm, edges=es)
    for v in [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]: v.co += vec(v.co) if callable(vec) else vec

def solid(verts, faces, group, material, bevel=0., both=False, ang=8, seg=2):
    for s in ((1, -1) if both else (1,)):
        bm = bmesh.new(); vs = [bm.verts.new((x, y * s, z)) for x, y, z in verts]
        for f in faces: bm.faces.new([vs[i] for i in f])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        finish(bm, group, material, bevel, ang, seg)

def prism(poly, a, b, group, material, bevel=0., both=False, axis='y', seg=2):
    """polígono 2D esticado entre a e b. axis y: poly em (x, z); x: em (y, z); z: em (x, y)"""
    f = {'y': lambda p, t: (p[0], t, p[1]), 'x': lambda p, t: (t, p[0], p[1]), 'z': lambda p, t: (p[0], p[1], t)}[axis]
    n = len(poly)
    solid([f(p, a) for p in poly] + [f(p, b) for p in poly],
          [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], group, material, bevel, both, seg=seg)

def box(x0, x1, y0, y1, z0, z1, group, material, bevel=0., both=False):
    prism([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, group, material, bevel, both)

def fecho_tras(chapa, x, y1, z0, folga=.014):
    """forro entre a tampa da bagageira e o vidro de trás, ao pé da chapa: sem ele via-se através do carro pelo para-brisas (Diogo, 31/12/2026: "Buraco atrás"). chapa: função da carroçaria"""
    import numpy as np
    ys = np.linspace(-y1, y1, 21); g = np.linspace(.9, 1.5, 1201); top = []
    for y in ys: f = chapa(np.c_[np.full(1201, x), np.full(1201, abs(y)), g]); top.append(g[np.flatnonzero(f < 0)[-1]] - folga)
    sheet([[Vector((x, y, min(z0, h - .004))) for y, h in zip(ys, top)], [Vector((x, y, h)) for y, h in zip(ys, top)]], 'interior', 'interior', (1, 0, 0), 0, 0)
def sheet(rows, group, material, d, depth=.015, bevel=.0025, both=False, ang=8):
    """chapa a partir de uma grelha de pontos; d = para onde está virada"""
    for s in ((1, -1) if both else (1,)):
        bm = bmesh.new(); g = [[bm.verts.new((p[0], p[1] * s, p[2])) for p in r] for r in rows]
        for r0, r1 in zip(g, g[1:]):
            for i in range(len(r0) - 1): bm.faces.new((r0[i], r0[i + 1], r1[i + 1], r1[i]))
        dd = Vector((d[0], d[1] * s, d[2])).normalized(); orient(bm, dd)
        if depth: hem(bm, -dd * depth); orient(bm, dd)
        finish(bm, group, material, bevel, ang)

def lathe(prof, cx, cy, cz, sgn, group, material, n=64):
    """perfil (raio, y para fora) à volta do eixo da roda"""
    bm = bmesh.new(); rings = []
    for k in range(n):
        a = 2 * math.pi * k / n; rings.append([bm.verts.new((cx + r * math.cos(a), cy + sgn * y, cz + r * math.sin(a))) for r, y in prof])
    for k in range(n):
        A, B = rings[k], rings[(k + 1) % n]
        for i in range(len(prof) - 1): bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(bm, group, material)

def lerp(a, b, t): return a + (b - a) * t
def line(p, q, x): return p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0])
def rod(p, q, w, h, group, material):
    d = (q - p).normalized(); s = d.cross(Vector((0, 0, 1))).normalized() * w / 2; t = s.cross(d).normalized() * h / 2
    c = [e + a * s + b * t for e in (p, q) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    solid([tuple(v) for v in c], [[0, 1, 2, 3], [7, 6, 5, 4]] + [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k] for k in range(4)], group, material, .003)
def loft(rings, group, material, bevel=.0, ang=30, seg=2, ss=0, mati=None):
    """anéis com o mesmo número de pontos, ligados um ao seguinte, com tampas nas pontas; mati(j, i): material da face entre o anel j
    e o j + 1, na coluna i (índice na lista de materiais)"""
    bm = bmesh.new(); R = [[bm.verts.new(tuple(p)) for p in r] for r in rings]; n = len(R[0])
    for j, (a, b) in enumerate(zip(R, R[1:])):
        for i in range(n):
            fc = bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
            if mati: fc.material_index = mati(j, i)
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); finish(bm, group, material, bevel, ang, seg, merge=False, ss=ss)
def ngon(cx, cy, r, n=8, a0=math.pi / 8): return [(cx + r * math.cos(a0 + 2 * math.pi * k / n), cy + r * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]

def curve(tab, t):
    """valores da tabela (posição, v1, v2, …) em t, por curvas suaves que não passam dos valores dados"""
    n = len(tab); i = max(0, min(n - 2, sum(1 for r in tab if r[0] <= t) - 1)); a, b = tab[i], tab[i + 1]; h = b[0] - a[0]; s = min(1, max(0, (t - a[0]) / h)); out = []
    def sl(k, c):
        d = lambda j: (tab[j + 1][c] - tab[j][c]) / (tab[j + 1][0] - tab[j][0])
        if k == 0: return d(0)
        if k == n - 1: return d(n - 2)
        p, q = d(k - 1), d(k); return 0 if p * q <= 0 else 2 * p * q / (p + q)
    for c in range(1, len(a)):
        m0, m1 = sl(i, c) * h, sl(i + 1, c) * h
        out.append((2 * s ** 3 - 3 * s * s + 1) * a[c] + (s ** 3 - 2 * s * s + s) * m0 + (3 * s * s - 2 * s ** 3) * b[c] + (s ** 3 - s * s) * m1)
    return out
def pad_section(hw, o, fr, bw, wp, rec, d, sink=0.):
    """hw: meia largura; o: do lado até ao friso; fr: altura da crista; bw: banda de pele junto ao friso; wp: meia largura do tecido;
    rec: tecido abaixo da crista; d: espessura para trás"""
    hp = hw - o; e = hp - bw; wp = min(wp, e - .016); fs = fr - .003 - rec * .10; fp = fr - rec
    R = [(hw * .55, -d - .004), (hw - .04, -d), (hw - .010, -d + .014), (hw, lerp(-d, fr, .45)), (hp + o * .55 + .003, fr - .026 - o * .2), (hp + .0055, fr - .006),
         (hp + .0019, fr), (hp - .0019, fr + .0006), (hp - bw * .5, fr), (e + .006, fs), (e, fs - .0045), (e - .006, fs - .002),
         ((e + wp) / 2, lerp(fs, fp, .5) + .003), (wp + .007, fp + .003), (wp, fp - .004), (wp - .007, fp - sink), (wp * .5, fp + .004 - sink)]
    return [(0, -d - .006)] + R + [(0, fp + .005 - sink)] + [(-y, f) for y, f in R[::-1]]
def pad(tab, frame, y, seams=(), n=14, piping=True, cap=(.012, .010), ss=1):
    """almofada: tab = (t, hw, o, fr, bw, wp, rec, d); frame(t) → (ponto da linha, direção da linha, direção da frente); seams: costuras
    de lado a lado no tecido (t)"""
    L = (frame(1)[0] - frame(0)[0]).length; g = .006 / L
    ts = [(k / n, 0) for k in range(n + 1) if all(abs(k / n - s) > 2.2 * g for s in seams)] + [(s + q * g, z) for s in seams for q, z in ((-1, 0), (0, .005), (1, 0))]
    rings = []
    def ring(t, sink=0., k=1., push=0.):
        P, u, f = frame(t); S = pad_section(*curve(tab, t), sink); mf = (max(q[1] for q in S) + min(q[1] for q in S)) / 2; hw = S[4][0]
        return [P + u * push + Vector((0, y + yy * (1 - (1 - k) * .10 / hw), 0)) + f * (mf + (ff - mf) * k) for yy, ff in S]
    a, b = cap
    rings += [ring(0, 0, .45, -a), ring(0, 0, .82, -a * .75)] + [ring(t, z) for t, z in sorted(ts)] + [ring(1, 0, .82, b * .75), ring(1, 0, .45, b)]
    mati = lambda j, i: 2 if piping and i in (7, 28) and 1 <= j < len(rings) - 2 else 1 if 15 <= i <= 20 else 0
    loft(rings, 'Seats', ['Seats', 'SeatsInsert', 'Piping'], ss=ss, mati=mati)
def spine(pts):
    """linha do encosto por pontos (t, x, z)"""
    def fr(t):
        p, q0, q1 = curve(pts, t), curve(pts, max(0, t - .02)), curve(pts, min(1, t + .02)); u = Vector((q1[0] - q0[0], 0, q1[1] - q0[1])).normalized()
        return Vector((p[0], 0, p[1])), u, Vector((u.z, 0, -u.x))
    return fr
def flat(x0, x1, z): return lambda t: (Vector((lerp(x0, x1, t), 0, z)), Vector((1, 0, 0)), Vector((0, 0, 1)))
def head_rest(P, tilt, y, H, wt, wm, wc, wb, dp=.085, out=.052):
    """encosto de cabeça facetado (fotos): largo em baixo (wm), estreito em cima (wt); a frente dobra numa linha a um terço da altura (wc) e
    recolhe por baixo (wb); facetas dos lados. P: meio da base; dp: espessura; out: quanto sai a dobra"""
    c, s = math.cos(tilt), math.sin(tilt)
    def p(yy, f, h): return (P[0] + f * c - h * s, y + yy, P[1] + h * c + f * s)
    half = [(wt, .006, H), (wc, out, H * .34), (wb, .020, 0), (wm, -.012, H * .27), (wm * .80, -.012, -.005), (wt * .94, -dp + .012, H - .008), (wm * .95, -dp, H * .27), (wm * .76, -dp + .01, -.005)]
    V = [p(a, f, h) for a, f, h in half] + [p(-a, f, h) for a, f, h in half]
    F = [(0, 8, 9, 1), (1, 9, 10, 2), (0, 5, 13, 8), (5, 6, 14, 13), (6, 7, 15, 14), (2, 10, 12, 15, 7, 4)]
    for k in (0, 8): F += [(k, k + 1, k + 3), (k + 1, k + 2, k + 4, k + 3), (k, k + 3, k + 6, k + 5), (k + 3, k + 4, k + 7, k + 6)]
    solid(V, F, 'Seats', 'Seats', .010, seg=3, ang=5)
def slab(p, q, w, th, y, group, material, bevel=.01):                                                              # placa entre dois pontos (x, z)
    a, b = Vector(p), Vector(q); d = (b - a).normalized(); nn = Vector((-d.y, d.x)) * th / 2
    prism([tuple(a - nn), tuple(b - nn), tuple(b + nn), tuple(a + nn)], y - w / 2, y + w / 2, group, material, bevel)
