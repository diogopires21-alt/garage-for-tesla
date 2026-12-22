"""Cybertruck desenhado de raiz no Blender (sem modelos de terceiros).

Medidas do manual do proprietário (Tesla): distância entre eixos 3635 mm, vias 1772 mm, saliência à frente 878,3 mm e
atrás 1169,6 mm (5683 mm no total; a frente ficou 4 cm mais curta, como nas fotografias), altura ~1790 mm, 2200 mm de largura com os espelhos recolhidos, pneus 285/65R20.
As outras linhas (dobras, portas, vidros, cavas) foram medidas em fotografias de perfil, com a distância entre eixos
como escala. As fotografias serviram só para medir; nada delas está no modelo.

Uso:  python models/tools/cybertruck.py <saida.glb>
Depois: node models/tools/wc-prep.mjs <saida.glb> src/cybertruck.glb "Tesla Cybertruck"

Eixos no Blender: +X = frente, +Y = esquerda, Z para cima (no glTF: +X frente, −Z esquerda, como os outros carros).
Peças da pintura com nome "Paint_<zona>" (body, frunk, frontL, rearL, frontR, rearR): o cartão lê a zona pelo nome.
"""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix

OUT = os.path.abspath(sys.argv[1])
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
mat('Paint', '#a8a8a5', .34, 1.)
mat('Cladding', '#3a3c40', .6)          # plástico escuro (cavas, saias, para-choques)
mat('Gloss', '#060607', .12, two=True)             # preto brilhante (pilares, faixa de trás)
mat('Tonneau', '#26272a', .5, .2)
mat('Under', '#0b0b0c', .9, two=True)
mat('Glass', '#0a0d0f', .04, 0., .62, two=True)
mat('GlassRoof', '#050607', .05, 0., .86, two=True)
mat('Tyre', '#1d1d1e', .85)
mat('Rim', '#4b4c50', .45, .25)
mat('Disc', '#77797c', .35, 1.)
mat('Chrome', '#c4c6c8', .25, 1.)
mat('HeadLight', '#dfe3f2', .18)
mat('TailLight', '#7c0a10', .2)
mat('RedLens', '#5c0a0c', .25)
mat('Amber', '#a4520c', .25)
mat('Seats', '#d8d5ce', .55)
mat('SeatsInsert', '#c9c6bf', .85)   # meio dos bancos: tecido perfurado (o cartão muda a cor com o interior e desenha os furinhos)
mat('Piping', '#a9a9a5', .45)          # frisos brancos à volta das abas e à frente do assento
mat('interior', '#1f2022', .75, two=True)
mat('InteriorDecor', '#8f9092', .6)
mat('Yoke', '#161719', .5)
mat('Screen', '#07080a', .12)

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

# ---------------------------------------------------------------- linhas do carro (x, z) medidas de perfil
XF, XR = 1.8175, -1.8175                     # eixos
TR, RR = .436, .262                          # raio do pneu e da jante
APEX, REAR, FRONT, BREAK = (.30, 1.777), (-2.917, 1.292), (2.39, 1.055), (-.925, 1.64)
TILT, T1, T2 = .506, .033, .30               # inclinação por cima da dobra, por baixo dela e no fundo das portas

def lerp(a, b, t): return a + (b - a) * t
def line(p, q, x): return p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0])
def zc(x): return line(REAR, FRONT, x)                                  # dobra principal
def zl(x): return line((-1.18, .567), (1.17, .537), x)                  # dobra de baixo
def zr(x): return line(APEX, FRONT, x) if x > APEX[0] else line(BREAK, APEX, x) if x > BREAK[0] else line(REAR, BREAK, x)   # aresta de cima
def zs(x): return line((-.93, 1.314), (1.89, 1.163), x)                 # fundo dos vidros
def half(x): return 1.005 - (.030 * (-1. - x) / 1.917 if x < -1. else .022 * (x - 1.2) / 1.19 if x > 1.2 else 0)
def ys(x, z):
    w, c, l = half(x), zc(x), zl(x)
    if z >= c: return w - (z - c) * TILT
    if z >= l: return w - (c - z) * T1
    return w - (c - l) * T1 - (l - z) * T2
def yr(x): return ys(x, zr(x))

def side(outline, group, material, gap=.0028, off=0., depth=.02, bevel=.003, both=True):
    """chapa do lado: contorno em (x, z), cortado nas dobras e posto na superfície do carro. group: nome, ou (esquerda, direita)"""
    for s in ((1, -1) if both else (1,)):
        bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, 0, z)) for x, z in outline])
        if gap:
            r = bmesh.ops.inset_region(bm, faces=[f], thickness=gap, use_even_offset=True, use_boundary=True)
            bmesh.ops.delete(bm, geom=r['faces'], context='FACES')
        bmesh.ops.triangulate(bm, faces=bm.faces)
        def cut(p, q):
            n = Vector((q[1] - p[1], 0, -(q[0] - p[0]))).normalized()
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(p[0], 0, p[1]), plane_no=n, dist=1e-6)
        cut(REAR, FRONT); cut((-1.18, .567), (1.17, .537)); cut((-1., 0), (-1., 2)); cut((1.2, 0), (1.2, 2))
        for v in bm.verts: v.co.y = s * (ys(v.co.x, v.co.z) - off)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(.4), verts=bm.verts, edges=bm.edges)
        d = Vector((0, s, .2)).normalized(); orient(bm, d)
        if depth: hem(bm, Vector((0, -s * depth, 0))); orient(bm, d)
        finish(bm, group if isinstance(group, str) else group[0 if s > 0 else 1], material, bevel)

# ---------------------------------------------------------------- cavas das rodas (contorno de fora e de dentro da moldura)
FA_O = [(1.165, .30), (1.185, .55), (1.495, 1.012), (2.157, .99), (2.372, .64)]
FA_I = [(1.285, .29), (1.305, .525), (1.555, .928), (2.125, .912), (2.288, .62)]
RA_O = [(-1.160, .30), (-1.18, .568), (-1.486, 1.018), (-2.157, 1.035), (-2.435, .62)]
RA_I = [(-1.285, .29), (-1.315, .568), (-1.553, .938), (-2.112, .952), (-2.338, .58)]
mid = lambda o, i, t=.45: [(lerp(a[0], b[0], t), lerp(a[1], b[1], t)) for a, b in zip(o, i)]
fm, rm = mid(FA_O, FA_I), mid(RA_O, RA_I)

# ---------------------------------------------------------------- chapa dos lados
DB = .385                                                              # fundo das portas
side([REAR, BREAK, (-.92, 1.553), (-.948, zs(-.948)), (-.952, zc(-.952)), (-.905, DB), (rm[0][0], DB), *rm[1:4], (-2.41, .655), (-2.852, .684)], 'Paint_body', 'Paint')
side([BREAK, APEX, (1.935, zr(1.935)), (1.905, zs(1.905)), (.283, 1.707), (-.92, 1.553)], 'Paint_body', 'Paint', gap=.0015)
side([(1.935, zr(1.935)), FRONT, (2.383, .657), (2.345, .657), *fm[1:4][::-1], (fm[0][0], DB), (1.176, DB), (1.190, zc(1.19)), (1.158, zs(1.158)), (1.905, zs(1.905))], 'Paint_body', 'Paint')
side([(-.948, zs(-.948)), (.047, zs(.047)), (.072, zc(.072)), (.072, DB), (-.905, DB), (-.952, zc(-.952))], ('Paint_rearL', 'Paint_rearR'), 'Paint')
side([(.047, zs(.047)), (1.158, zs(1.158)), (1.190, zc(1.19)), (1.176, DB), (.072, DB), (.072, zc(.072))], ('Paint_frontL', 'Paint_frontR'), 'Paint')
# fundo escuro por trás das juntas
for a, b in (((-.95, 1.30), (-.905, DB)), ((.06, 1.25), (.072, DB)), ((1.172, 1.19), (1.176, DB))):
    side([(a[0] - .03, a[1]), (a[0] + .03, a[1]), (b[0] + .03, b[1]), (b[0] - .03, b[1])], 'Under', 'Under', gap=0, off=.016, depth=0, bevel=0)

# ---------------------------------------------------------------- vidros dos lados (uma faixa preta contínua, com os vidros nela)
def top_w(x): return line((-.92, 1.556), (.283, 1.710), x) if x < .283 else line((.283, 1.710), (1.905, 1.166), x)
def win(x0t, x0b, x1t, x1b, m, off=.007, g=.0012):
    pts = [(x0b, zs(x0b) - .008), (x0t, top_w(x0t))]
    if x0t < .283 < x1t: pts.append((.283, 1.710))
    pts += [(x1t, top_w(x1t)), (x1b, zs(x1b) - .008)]
    side(pts, m, m, gap=g, off=off, depth=.006, bevel=.0012)
win(-.918, -.946, -.845, -.862, 'Gloss')
win(-.845, -.862, -.062, -.052, 'Glass', .009)
win(-.062, -.052, .085, .122, 'Gloss')
win(.085, .122, .94, .985, 'Glass', .009)
win(.94, .985, 1.165, 1.205, 'Gloss')
win(1.165, 1.205, 1.66, 1.70, 'Glass', .009)
side([(1.70, zs(1.70) - .008), (1.66, top_w(1.66)), (1.90, 1.166), (1.90, 1.155)], 'Gloss', 'Gloss', gap=.001, off=.007, depth=.006, bevel=0)

# por dentro: forro dos pilares e da moldura de cima
side([(-.95, zr(-.95)), APEX, (1.88, zr(1.88)), (1.88, 1.150), (.283, 1.690), (-.95, 1.535)], 'interior', 'interior', gap=0, off=.045, depth=0, bevel=0)
side([(-.075, zs(-.075)), (-.085, 1.68), (.105, 1.70), (.145, zs(.145))], 'interior', 'interior', gap=0, off=.045, depth=0, bevel=0)

# ---------------------------------------------------------------- cimo: capô, para-brisas, tejadilho, caixa
US = [-1, -.985, -.955, -.85, -.69, -.52, -.35, -.17, 0, .17, .35, .52, .69, .85, .955, .985, 1]
XN = [(0, 2.606), (.35, 2.598), (.69, 2.568), (1, 2.39)]                  # frente vista de cima, por |u|
def xn(u):
    u = abs(u)
    for (a, p), (b, q) in zip(XN, XN[1:]):
        if u <= b: return lerp(p, q, (u - a) / (b - a))
    return XN[-1][1]
def crown(x): return .004 if x < -.9 else .010 if x < 1.93 else .010 * max(0, (2.7 - x) / .77)
def top(x, u, dz=0., ed=.004): return Vector((x, u * (yr(min(x, 2.39)) - ed), zr(x) + crown(x) * (1 - u * u) + dz))
def xb(u): return 1.925 + .035 * (1 - u * u)                               # fundo do para-brisas
N = 10
hood = [[top(lerp(xb(u) + .004, xn(u) - .002, t / N), u) for u in US] for t in range(N + 1)]
sheet(hood, 'Paint_frunk', 'Paint', (.35, 0, 1), .02)
def band(xa, xz, us, g, m, n=8, dz=0., both=False, bevel=.0015):
    fa = xa if callable(xa) else (lambda u: xa); fz = xz if callable(xz) else (lambda u: xz)
    sheet([[top(lerp(fa(u), fz(u), t / n), u, dz) for u in us] for t in range(n + 1)], g, m, (0, 0, 1), .008, bevel, both)
IN, SIDE_ = [u for u in US if abs(u) <= .956], [.955, .985, 1]
band(APEX[0] + .004, lambda u: xb(u) - .09, IN, 'Glass', 'Glass', 12)      # para-brisas
band(lambda u: xb(u) - .09, lambda u: xb(u) - .002, IN, 'Gloss', 'Gloss', 1)
band(APEX[0] + .004, lambda u: xb(u) - .002, SIDE_, 'Gloss', 'Gloss', 12, both=True)
band(-.80, APEX[0] - .004, IN, 'GlassRoof', 'GlassRoof', 6)
band(-.80, APEX[0] - .004, SIDE_, 'Gloss', 'Gloss', 6, both=True)
band(-.90, -.80, US, 'Gloss', 'Gloss', 1)
TW = .74                                                                    # meia largura da tampa da caixa (igual em todo o comprimento)
def bed(x, y, dz): return Vector((x, y, zr(x) + .004 + dz))
sheet([[bed(x, y, -.004) for y in (TW + .004, lerp(TW, yr(x), .5), yr(x) - .005)] for x in [lerp(-.906, -2.905, i / 6) for i in range(7)]], 'Cladding', 'Cladding', (0, 0, 1), .03, .003, True)
n = 38
for i in range(n):                                                          # ripas da tampa
    a, b = lerp(-.91, -2.90, i / n), lerp(-.91, -2.90, (i + 1) / n)
    sheet([[bed(a - .0025, -TW, -.012), bed(a - .0025, 0, -.009), bed(a - .0025, TW, -.012)], [bed(b + .0025, -TW, -.012), bed(b + .0025, 0, -.009), bed(b + .0025, TW, -.012)]], 'Tonneau', 'Tonneau', (0, 0, 1), .006, .0018)
sheet([[bed(x, y, -.022) for y in (-TW, TW)] for x in (-.90, -2.9)], 'Under', 'Under', (0, 0, 1), 0, 0)

# ---------------------------------------------------------------- frente: barra de luz, chapa, faróis de baixo
def fr(u, z, inset=0.):
    y = u * (ys(2.39, min(z, 1.05)) - .004); return Vector((xn(u) - inset - .02 * max(0, (.95 - z)) * .5, y, z))
def zlt(u): return top(xn(u), u).z - .004
def zlb(u): return zlt(u) - lerp(.050, .072, max(0, (abs(u) - .69) / .31))
UF = [u for u in US if abs(u) not in (.985, .955)]
sheet([[fr(u, zlt(u), .004) for u in UF], [fr(u, lerp(zlt(u), zlb(u), .5), .001) for u in UF], [fr(u, zlb(u), .004) for u in UF]], 'HeadLight', 'HeadLight', (1, 0, 0), .02, .002)
sheet([[fr(u, zlb(u) - .001, .016) for u in UF], [fr(u, zlb(u) - .011, .016) for u in UF]], 'Gloss', 'Gloss', (1, 0, 0), 0, 0)
sheet([[fr(u, lerp(zlb(u) - .010, .660, t / 4), .001) for u in UF] for t in range(5)], 'Paint_body', 'Paint', (1, 0, 0), .02)
sheet([[fr(u, .672, .035) for u in UF], [fr(u, .602, .035) for u in UF]], 'Gloss', 'Gloss', (1, 0, 0), 0, 0)
for a, b in ((.40, .665), (.70, .955)):
    us = [lerp(a, b, k / 4) for k in range(5)]
    sheet([[fr(u, .650, .026) for u in us], [fr(u, .618, .024) for u in us]], 'HeadLight', 'HeadLight', (1, 0, 0), .012, .002, True)
prism([(2.352, .652), (2.385, .652), (2.385, .618), (2.352, .618)], .925, .972, 'Amber', 'Amber', .003, True)

# ---------------------------------------------------------------- para-choques: caminho em planta com várias alturas
def ring(path, prof, group, material, d, bevel=.004, skip=None, ang=12):
    """path: [(x, y)] do lado esquerdo até ao centro (espelhado); prof(i) = [(recuo, z)] em cada ponto; skip(i, j) deixa um buraco"""
    full = path + [(x, -y) for x, y in path[::-1] if y > 1e-6]; m = len(full); rows = []
    for i, p in enumerate(full):
        a, b = Vector(full[max(i - 1, 0)]), Vector(full[min(i + 1, m - 1)]); c = Vector(p)
        n1 = Vector((-(c - a).y, (c - a).x)) if i else None; n2 = Vector((-(b - c).y, (b - c).x)) if i < m - 1 else None
        n1 = n1.normalized() if n1 else n2.normalized(); n2 = n2.normalized() if n2 else n1
        nn = (n1 + n2).normalized(); nn /= max(nn.dot(n1), .4)
        if nn.dot(Vector((p[0] - (1.7 if d > 0 else -1.7), p[1]))) < 0: nn = -nn
        k = i if i < len(path) else m - 1 - i
        rows.append([Vector((*(c - nn * q), z)) for q, z in prof(k)])
    bm = bmesh.new(); g = [[bm.verts.new(v) for v in r] for r in rows]
    for i in range(m - 1):
        for j in range(len(rows[0]) - 1):
            k = min(i, m - 2 - i)
            if skip and skip(k, j): continue
            bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
    orient(bm, Vector((d, 0, 0))); finish(bm, group, material, bevel, ang)
# frente
FP = [(2.265, 1.035), (2.425, 1.018), (2.598, .752), (2.613, .735), (2.646, .36), (2.655, 0)]
def fprof(i):
    lo = [.235, .235, .30, .352, .352, .352][i]; t = [.10, .10, .085, .05, .05, .05][i]
    return [(.16, .612), (.014, .612), (0, .600), (.004, .512), (.022, .402), (.034, .372), (t, lo), (.16, lo + .01)]
ring(FP, fprof, 'Cladding', 'Cladding', 1, skip=lambda i, j: j == 3 and i >= 3)
OP = FP[3:]                                                                 # entrada de ar: paredes, fundo, grelha e ganchos
def path_y(y):
    for (x0, y0), (x1, y1) in zip(OP, OP[1:]):
        if y1 <= abs(y) <= y0: return lerp(x1, x0, (abs(y) - y1) / (y0 - y1))
    return OP[0][0]
ysG = [-.735, -.36, 0, .36, .735]
for z, zi, up in ((.512, .504, -1), (.402, .410, 1)):
    sheet([[Vector((path_y(y) - (.004 if up < 0 else .021), y, z)) for y in ysG], [Vector((path_y(y) - .09, y, zi)) for y in ysG]], 'Cladding', 'Cladding', (0, 0, up), 0, 0)
for y in (.735, -.735): sheet([[Vector((2.609, y, .512)), Vector((2.525, y, .504))], [Vector((2.592, y, .402)), Vector((2.525, y, .410))]], 'Cladding', 'Cladding', (0, -y, 0), 0, 0)
sheet([[Vector((path_y(y) - .09, y, .52)) for y in ysG], [Vector((path_y(y) - .09, y, .39)) for y in ysG]], 'Under', 'Under', (1, 0, 0), 0, 0)
for z in (.425, .447, .469, .491):
    sheet([[Vector((path_y(y) - .035, y, z + .003)) for y in ysG], [Vector((path_y(y) - .035, y, z - .003)) for y in ysG]], 'Cladding', 'Cladding', (1, 0, 0), .03, 0)
for k in range(-4, 5):
    y = k * .125; box(path_y(y) - .05, path_y(y) - .034, y - .003, y + .003, .402, .512, 'Cladding', 'Cladding')
for s in (1, -1): box(2.53, 2.620, s * .60, s * .69, .445, .463, 'Cladding', 'Cladding', .006); box(2.51, 2.565, s * .585, s * .61, .435, .475, 'Cladding', 'Cladding', .004)
prism([(-.20, .598), (.20, .598), (.20, .528), (-.20, .528)], 2.58, 2.6575, 'Cladding', 'Cladding', .003, axis='x')
# trás: degrau de cima (com o recorte ao meio) e degrau de baixo
RP = [(-2.33, 1.035), (-2.66, 1.022), (-2.955, .80), (-2.987, .74), (-2.987, .335), (-2.985, .325), (-2.985, 0)]
def rprof(i):
    if i >= 5: return [(.16, .535), (.125, .533), (.120, .528), (.118, .50), (.118, .47), (.16, .465)]
    lo = [.47, .47, .47, .47, .47][i]
    return [(.16, .640), (.012, .638), (0, .626), (.004, .545), (.012, lo), (.30, lo - .003)]
ring(RP, rprof, 'Cladding', 'Cladding', -1)
RL = [(-2.33, .99), (-2.60, .955), (-2.83, .72), (-2.865, .66), (-2.865, 0)]
ring(RL, lambda i: [(-.01, .478), (0, .47), (.05, .345), (.10, .295), (.2, .29)], 'Cladding', 'Cladding', -1)

# ---------------------------------------------------------------- trás: tampa, faixa preta com a linha de luz
def rx(z): return line((1.292, -2.915), (.684, -2.852), z)
def rear(y, z, inset=0.): return Vector((rx(z) + inset, y, z))
yb = lambda z: ys(rx(z), z) - .004
sheet([[rear(k * yb(z), z) for k in (-1, -.5, 0, .5, 1)] for z in (1.166, .92, .688)], 'Paint_body', 'Paint', (-1, 0, 0), .025)
def strip(y0, y1): sheet([[rear(lerp(y0, y1, k / 3), z, i) for k in range(4)] for z, i in ((1.286, .010), (1.281, .003), (1.172, .003))], 'Gloss', 'Gloss', (-1, 0, .1), .03, .002)
E = yb(1.23)
strip(-.835, .835); strip(.840, E - .002); strip(-E + .002, -.840)
for a, b in ((-.825, .825), (.85, E - .012), (-E + .012, -.85)):
    sheet([[rear(a, 1.249, .001), rear(b, 1.249, .001)], [rear(a, 1.236, .001), rear(b, 1.236, .001)]], 'TailLight', 'TailLight', (-1, 0, 0), .006, .0012)
for s in (1, -1): sheet([[Vector((rx(.7) + .010, s * a, .674)) for a in (.70, .935)], [Vector((rx(.7) + .010, s * a, .640)) for a in (.70, .935)]], 'RedLens', 'RedLens', (-1, 0, 0), .03, .003)
box(-2.70, -2.37, -.945, .945, .44, .70, 'Under', 'Under'); box(-2.84, -2.6, -.74, .74, .44, .70, 'Under', 'Under'); box(2.33, 2.44, -.90, .90, .36, .655, 'Under', 'Under')
sheet([[Vector((-2.80, y, .70)) for y in (-.84, .84)], [Vector((-2.80, y, .50)) for y in (-.84, .84)]], 'Under', 'Under', (-1, 0, 0), 0, 0)

# ---------------------------------------------------------------- molduras das cavas, guarda-lamas e saias
def flare(o, i, xs):
    """xs: roda da frente ou de trás. Faixa inclinada junto à chapa + face + parede para dentro"""
    for s in (1, -1):
        rows = [[Vector((x, s * (ys(x, z) - .012), z)) for x, z in o],
                [Vector((x, s * (max(ys(x, z), .985) + .006), z)) for x, z in mid(o, i, .02)],
                [Vector((x, s * 1.050, z)) for x, z in mid(o, i, .42)],
                [Vector((x, s * 1.056, z)) for x, z in mid(o, i, .98)],
                [Vector((x, s * 1.030, z)) for x, z in i],
                [Vector((x, s * .90, z)) for x, z in mid(o, i, .92)]]
        bm = bmesh.new(); g = [[bm.verts.new(p) for p in r] for r in rows]
        for a, b in zip(g, g[1:]):
            for k in range(len(a) - 1): bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
        orient(bm, Vector((0, s, 0))); finish(bm, 'Cladding', 'Cladding', .004, 10)
        lin = mid(o, i, .85)                                                # forro da cava
        sheet([[Vector((x, s * .97, z)) for x, z in lin], [Vector((x, s * .60, z)) for x, z in lin]], 'Under', 'Under', (0, 0, -1), 0, 0)
        c = (lin[0][0] + lin[-1][0]) / 2
        bm = bmesh.new(); bm.faces.new([bm.verts.new((x, s * .60, z)) for x, z in lin]); finish(bm, 'Under', 'Under')
flare(FA_O, FA_I, XF); flare(RA_O, RA_I, XR)
prism([(-1.285, .29), (-1.17, .29), (-1.17, .20), (-1.215, .175)], .86, 1.045, 'Cladding', 'Cladding', .004, True)
prism([(1.17, .30), (1.285, .29), (1.262, .235), (1.17, .25)], .86, 1.045, 'Cladding', 'Cladding', .004, True)
solid([(x, y, z) for x in (-1.175, 1.175) for y, z in ((.90, .384), (.952, .381), (.985, .352), (.972, .258), (.90, .243))],
      [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[k, (k + 1) % 5, 5 + (k + 1) % 5, 5 + k] for k in range(5)], 'Cladding', 'Cladding', .005, True)
# fundo do carro
box(-1.2, 1.2, -.90, .90, .245, .40, 'Under', 'Under'); box(-2.80, 2.50, -.59, .59, .30, .42, 'Under', 'Under')
for y in (.6, -.6): sheet([[Vector((x, y, z)) for x in (1.2, 2.45)] for z in (.35, .95)] , 'Under', 'Under', (0, y, 0), 0, 0)

# ---------------------------------------------------------------- porta de carga: na moldura de cima da cava de trás, do lado esquerdo
prism([(-2.125, 1.012), (-1.985, 1.008), (-1.985, .966), (-2.115, .969)], 1.040, 1.0585, 'PortDoor', 'Cladding', .003)

# ---------------------------------------------------------------- espelhos (cunha facetada) e escova
solid([(.905, 1.005, 1.262), (.905, 1.200, 1.275), (.905, 1.200, 1.335), (.925, 1.150, 1.405), (.925, 1.02, 1.372),
       (1.215, 1.03, 1.268), (1.185, 1.135, 1.275), (1.185, 1.130, 1.292)],
      [[0, 1, 2, 3, 4], [0, 5, 6, 1], [1, 6, 7, 2], [2, 7, 3], [3, 7, 5, 4], [4, 5, 0], [5, 7, 6]], 'Gloss', 'Gloss', .006, True)
solid([(.9035, 1.02, 1.275), (.9035, 1.188, 1.286), (.9035, 1.188, 1.332), (.9225, 1.145, 1.392), (.9225, 1.032, 1.362)], [[0, 1, 2, 3, 4]], 'Chrome', 'Chrome', 0, True)
prism([(.985, 1.232), (1.17, 1.222), (1.14, 1.262), (1.0, 1.268)], .93, 1.09, 'Gloss', 'Gloss', .005, True)
# escova: encostada ao pilar esquerdo
def wp(x, u, h): return top(x, u, h)
def rod(p, q, w, h, group, material):
    d = (q - p).normalized(); s = d.cross(Vector((0, 0, 1))).normalized() * w / 2; t = s.cross(d).normalized() * h / 2
    c = [e + a * s + b * t for e in (p, q) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    solid([tuple(v) for v in c], [[0, 1, 2, 3], [7, 6, 5, 4]] + [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k] for k in range(4)], group, material, .003)
rod(wp(1.875, .80, .03), wp(1.30, .925, .035), .036, .022, 'Cladding', 'Cladding')
rod(wp(1.30, .925, .035), wp(.95, .93, .026), .024, .016, 'Cladding', 'Cladding')
rod(wp(1.70, .905, .012), wp(.42, .925, .012), .020, .018, 'Gloss', 'Gloss')
box(1.84, 1.915, yr(1.88) * .80 - .035, yr(1.88) * .80 + .035, zr(1.88) - .01, zr(1.88) + .050, 'Cladding', 'Cladding', .01)

# ---------------------------------------------------------------- rodas
def spoke_poly(): return [(.087, -.038), (.135, -.055), (.258, -.097), (.258, -.069), (.178, -.032), (.178, .032), (.258, .069), (.258, .097), (.135, .055), (.087, .038)]
for cx in (XF, XR):
    for s in (1, -1):
        y0, cz = s * .886, TR; hw = .1425
        o = [(RR + .002, hw - .034), (RR + .014, hw - .016), (.300, hw - .003), (.330, hw), (.375, hw - .004), (.405, hw - .014), (.424, hw - .030), (TR - .002, hw - .055)]
        tread = []
        for y in (.072, .066, .026, .020, -.020, -.026, -.066, -.072): tread.append((TR, y))
        g = [(TR, .076), (TR - .009, .071), (TR - .009, .067), (TR, .062), (TR, .028), (TR - .009, .024), (TR - .009, .018), (TR, .014), (TR, -.014), (TR - .009, -.018), (TR - .009, -.024), (TR, -.028), (TR, -.062), (TR - .009, -.067), (TR - .009, -.071), (TR, -.076)]
        lathe(o + g + [(r, -y) for r, y in o[::-1]], cx, y0, cz, s, 'Tyre', 'Tyre', 96)
        # blocos do ombro e relevo do flanco (pneu todo-o-terreno)
        for k in range(34):
            a = 2 * math.pi * k / 34; M = Matrix.Translation((cx, y0, cz)) @ Matrix.Rotation(-a, 4, 'Y')
            c = [(r, s * y, w) for r, y in ((.385, hw - .001), (.440, .083), (.420, .083), (.380, .120)) for w in (-.024, .024)]
            solid([tuple(M @ Vector(v)) for v in c], [[0, 2, 4, 6], [7, 5, 3, 1], [0, 1, 3, 2], [2, 3, 5, 4], [4, 5, 7, 6], [6, 7, 1, 0]], 'Tyre', 'Tyre', .003)
        for k in range(8):
            for r0, r1, w0, w1 in ((.318, .374, .085, .105),):
                a = 2 * math.pi * (k + .5) / 8; pts = [(r0, -w0), (r1, -w1), (r1, w1), (r0, w0)]
                M = Matrix.Translation((cx, y0, cz)) @ Matrix.Rotation(-a, 4, 'Y')
                c = [tuple(M @ Vector((math.sqrt(max(r * r - t * t, 0)) if False else r * math.cos(t / r), s * y, r * math.sin(t / r)))) for y in (hw - .012, hw + .0035) for r, t in pts]
                solid(c, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[q, (q + 1) % 4, 4 + (q + 1) % 4, 4 + q] for q in range(4)], 'Tyre', 'Tyre', .003)
        # jante: aro + 7 raios em Y + centro + 6 porcas
        lathe([(RR + .004, hw - .026), (RR + .002, hw - .020), (RR - .006, hw - .020), (RR - .012, hw - .030), (RR - .016, hw - .060), (RR - .022, hw - .110), (RR - .022, -hw + .02)], cx, y0, cz, s, 'Rim', 'Rim', 72)
        lathe([(.0, .02), (RR - .022, .02)], cx, y0, cz, s, 'Under', 'Under', 32)
        lathe([(.0, .036), (.175, .036), (.178, .032), (.178, .02)], cx, y0, cz, s, 'Disc', 'Disc', 48)
        a0 = math.pi / 2 + math.pi / 7
        for k in range(7):
            M = Matrix.Translation((cx, y0, cz)) @ Matrix.Rotation(-(a0 + 2 * math.pi * k / 7), 4, 'Y'); P = spoke_poly(); m = len(P)
            dish = lambda r: .100 - .012 * max(0, min(1, (r - .10) / .16)) * -1
            v = [tuple(M @ Vector((r, s * dish(r), t))) for r, t in P] + [tuple(M @ Vector((r, s * (dish(r) - .034), t * .92))) for r, t in P]
            solid(v, [list(range(m)), list(range(2 * m - 1, m - 1, -1))] + [[i, (i + 1) % m, m + (i + 1) % m, m + i] for i in range(m)], 'Rim', 'Rim', .0045, ang=25)
        lathe([(0, .090), (.088, .090), (.092, .086), (.092, .06)], cx, y0, cz, s, 'Rim', 'Rim', 7 * 6)
        lathe([(0, .112), (.022, .112), (.027, .107), (.029, .088)], cx, y0, cz, s, 'Rim', 'Rim', 24)
        for k in range(6):
            a = 2 * math.pi * k / 6 + .2; lathe([(0, .108), (.008, .108), (.0105, .105), (.0105, .088)], cx + .056 * math.cos(a), y0, cz + .056 * math.sin(a), s, 'Chrome', 'Chrome', 6)
        # pinça do travão
        a1, a2 = (2.4, 3.3) if cx > 0 else (-.2, .6); arc = [lerp(a1, a2, k / 6) for k in range(7)]
        pts = [(cx + r * math.cos(a), cz + r * math.sin(a)) for r, q in ((.205, arc), (.135, arc[::-1])) for a in q]
        prism(pts, y0 + s * .034, y0 + s * .064, 'Cladding', 'Cladding', .004)

# ---------------------------------------------------------------- interior
# Formas copiadas dos desenhos do manual do proprietário da Tesla (bancos, tablier, volante, consolas); as alturas foram acertadas
# pela fotografia de perfil (o topo do volante vê-se pela janela; o tablier fica à altura do fundo dos vidros). 22/12/2026.
mat('DashBand', '#b4b5b3', .55)                                                          # faixa clara do tablier
FL = .56
box(-1.0, 1.85, -.90, .90, .40, FL, 'interior', 'interior')
def wall(x, z): return ys(x, max(z, zl(x))) - .055
for s in (1, -1): sheet([[Vector((x, s * wall(x, z), z)) for x in (-.98, -.4, .3, 1.0, 1.85)] for z in (FL, .75, 1.0)] + [[Vector((x, s * (ys(x, zs(x)) - .045), zs(x) - .01)) for x in (-.98, -.4, .3, 1.0, 1.85)]], 'interior', 'interior', (0, -s, 0), 0, 0)
sheet([[Vector((-.975, y, z)) for y in (-w, w)] for z, w in ((FL, .93), (1.2, .93), (1.60, .79))], 'interior', 'interior', (1, 0, 0), 0, 0)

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

# ---- bancos
# Pelas fotos do carro de série enviadas pelo Diogo (22/12/2026, "são praticamente iguais aos dos outros modelos… parece que são
# afundados"): bancos cheios, com a frente quase plana. Abas largas e pouco salientes, separadas do painel do meio por um friso; o painel
# do meio fica só 1 cm abaixo das abas e é ligeiramente abaulado; ombros com o topo quase direito e o encosto de cabeça em bloco por cima,
# mais estreito e um pouco saliente. Malhas de controlo alisadas por subdivisão (os pontos muito juntos fazem os frisos e as costuras).
def groove_rows(rows, at, key, vat=()):
    """junta três secções à volta de cada costura (a do meio afunda); key(row) devolve a posição da secção.
    vat: costuras em V (posição, quanto desce ao meio)"""
    out = [(r, 0, 0) for r in rows]
    for g, drop in [(g, 0) for g in at] + list(vat):
        i = max(k for k in range(len(rows) - 1) if key(rows[k]) <= g); a, b = rows[i], rows[i + 1]
        n = min(len(a), len(b)); mix = lambda t: tuple(lerp(p, q, t) for p, q in zip(a[:n], b[:n])); ka, kb = key(a), key(b)
        for dg, sink in ((-.008, 0), (0, 1), (.008, 0)): out.append((mix((g + dg - ka) / (kb - ka)), sink, drop))
    return sorted(out, key=lambda rs: key(rs[0]))
def panel(hw, top, rec, bw, side, slope=0.):
    """meia secção da frente (de fora para o meio): aba de largura bw (slope: quanto desce para dentro, como as asas dos bancos Tesla),
    friso, painel do meio rec abaixo da aba e abaulado"""
    bw = min(bw, hw * .55); i = top - slope
    return [(hw + .002, side), (hw - .006, top - .004), (hw - .02, top), (hw - bw + .010, i - .002), (hw - bw + .0025, i - .009),   # aba e friso
            (hw - bw - .0025, i - rec - .004), (hw - bw - .012, i - rec), ((hw - bw) * .5, i - rec + .004)]
def cushion(x, y, w, z0, rows, group='Seats', grooves=()):
    """assento: secções de trás para a frente (dx, topo das abas, painel abaixo das abas, escala da largura, fundo, largura das abas)"""
    hw0 = w / 2 - .005; rings = []; meta = []
    for (dx, bt, rec, k, b, bw), sink, _ in groove_rows([r if len(r) > 5 else (*r, .085) for r in rows], grooves, lambda r: r[0]):
        hw = hw0 * k; P = panel(hw, bt, rec + .007 * sink, bw, bt - .035)
        R = [(hw, b)] + P
        sec = R + [(0, bt - rec - .007 * sink + .006)] + [(-yy, zz) for yy, zz in R[::-1]] + [(0, b - .004)]
        rings.append([Vector((x + dx, y + yy, z0 + zz)) for yy, zz in sec]); meta.append((dx, sink))
    # zonas (fotos do carro de série): pele nas abas e no rebordo da frente, tecido perfurado no meio até à costura, frisos brancos a
    # separar as abas do meio. Colunas da secção: friso 5 e 12, meio 6 a 11
    g0 = grooves[0] if grooves else rows[-3][0]; last = len(rings) - 2
    def mati(j, i):
        if j >= last: return 0
        mid = 6 <= i <= 11; inside = meta[j + 1][0] <= g0 - .008 + 1e-6
        if i in (5, 12): return 2
        return 1 if mid and inside else 0
    loft(rings, group, ['Seats', 'SeatsInsert', 'Piping'], ss=2, mati=mati)
def backrest(x0, z0, x1, z1, y, rows, group='Seats', grooves=(), vseams=()):
    """encosto: secções de baixo para cima ao longo da linha (x0, z0) → (x1, z1); cada uma (fração, meia largura, frente das abas,
    espessura, painel abaixo das abas, largura das abas). A espessura conta da linha para trás."""
    u = Vector((x1 - x0, 0, z1 - z0)); H = u.length; u.normalize(); f = Vector((u.z, 0, -u.x))
    if f.x < 0: f = -f
    rings = []; meta = []
    for row, sink, drop in groove_rows([(*r, *(.01, .085)[len(r) - 4:]) for r in rows], grooves, lambda r: r[0], vseams):
        t, hw, fr, d, rec, bw = row; P = panel(hw, fr, rec + .006 * sink, bw, fr - .03, .026 if bw >= .06 else 0)
        R = [(hw * .5, -d - .006), (hw - .015, -d), (hw + .002, -d * .45)] + P
        sec = R + [(0, fr - (.026 if bw >= .06 else 0) - rec - .006 * sink + .005)] + [(-yy, ff) for yy, ff in R[::-1]] + [(0, -d - .008)]
        inner = hw - min(bw, hw * .55) - .003
        def at(yy, ff):   # costura em V: desce para o meio, só no painel do meio
            k = t - (drop * (1 - abs(yy) / inner) if drop and ff > fr - .03 and abs(yy) < inner else 0)
            return Vector((x0, 0, z0)) + u * (k * H) + f * ff + Vector((0, y + yy, 0))
        rings.append([at(yy, ff) for yy, ff in sec]); meta.append((t, bw))
    # zonas: tecido perfurado no painel de baixo (até à costura em V, ou até aos ombros), pele no resto; frisos entre as abas e o meio
    # (colunas da secção: friso 7 e 14, meio 8 a 13), só onde há abas
    top = (vseams[0][0] - .008 + 1e-6) if vseams else min(m[0] for m in meta if m[1] < .06) - .02
    def mati(j, i):
        a, b = meta[j], meta[j + 1]
        if i in (7, 14) and a[1] >= .05 and b[1] >= .05: return 2
        return 1 if 8 <= i <= 13 and b[0] <= top else 0
    loft(rings, group, ['Seats', 'SeatsInsert', 'Piping'], ss=2, mati=mati)
def front_seat(x, y, w=.53):
    """banco da frente: assento cheio com rebordo à frente, encosto alto com ombros direitos e encosto de cabeça em bloco, base em caixa"""
    z0 = .70
    cushion(x, y, w, z0, [(-.02, .158, .012, 1, .0), (.10, .165, .012, 1, .0), (.30, .168, .012, 1, .0), (.42, .168, .010, .99, .0),
                          (.48, .158, .008, .98, .015), (.515, .135, .004, .96, .04), (.535, .095, .0, .93, .07)], grooves=(.40,))
    # encosto (da anca ao cimo): abas largas, painel dos ombros com a costura em V, topo dos ombros quase direito, encosto de cabeça
    backrest(x - .06, z0 + .10, x - .27, z0 + .93, y, [
        (0, .252, .05, .10), (.12, .262, .058, .11), (.40, .268, .055, .105), (.60, .266, .048, .10), (.66, .262, .044, .098),
        (.71, .236, .038, .094, .008, .07), (.745, .19, .034, .09, .006, .05), (.772, .142, .034, .085, .002, .03),         # ombros a descer em diagonal
        (.79, .115, .048, .082, .002, .03), (.87, .148, .052, .08, .002, .03), (.95, .154, .052, .08, .002, .03),          # encosto de cabeça em escudo
        (.975, .15, .05, .078, .002, .03), (.992, .14, .042, .068, .002, .03), (1.0, .12, .028, .05, .0, .025)],
        vseams=((.60, .07),))
    box(x + .0, x + .44, y - .19, y + .19, FL, z0 + .025, 'interior', 'interior', .015)                             # base
    so = 1 if y > 0 else -1                                                                                       # tampa do lado de fora, com os comandos
    prism([(x - .03, z0 + .03), (x + .50, z0 + .03), (x + .45, z0 - .075), (x + .01, z0 - .085)], y + so * (w / 2 - .035), y + so * (w / 2 - .005), 'interior', 'interior', .008)
    for cx, cz, r in ((x + .30, z0 - .022, .022), (x + .385, z0 - .02, .013), (x + .425, z0 - .02, .013)):
        prism(ngon(cx, cz, r), y + so * (w / 2 - .006), y + so * (w / 2 + .004), 'Gloss', 'Gloss', .002)
    for k in (-.15, .15): box(x - .12, x + .62, y + k - .012, y + k + .012, FL, FL + .022, 'Gloss', 'Gloss')        # calhas
for y in (.42, -.42): front_seat(-.04, y)

# banco corrido de trás (fotos): três lugares com o encosto de cabeça em escudo preso ao encosto (sem hastes); o do meio tem o apoio
# de braço em baixo, com dois porta-copos
RX, RZ = -.84, .70                                                                          # frente do assento em RX + .45
def rear_back(y, hw, hr, lower=0.):
    """encosto de trás quase direito; hr: meia largura do encosto de cabeça (escudo: estreito em baixo, largo em cima)"""
    rows = [(.0, hw, .03, .08, .008, .06), (.45, hw, .034, .078, .008, .06), (.69, hw - .004, .03, .075, .008, .06), (.718, hw - .014, .024, .07, .004, .05),
            (.728, hr * .74, .018, .058, .002, .03), (.75, hr * .76, .036, .064, .002, .03), (.86, hr, .04, .065, .002, .03), (.965, hr, .038, .062, .002, .03), (.988, hr * .98, .034, .058, .002, .03), (1.0, hr * .9, .02, .04, 0, .02)]   # topo direito e escudo por cima
    backrest(RX + .0, RZ + .12, RX - .075, RZ + .86, y, [r for r in rows if r[0] >= lower], grooves=(.30,) if lower < .3 else ())
for y, w in ((.46, .50), (-.46, .50)):
    cushion(RX, y, w, RZ, [(-.02, .148, .01, 1, .02, .07), (.10, .152, .01, 1, .02, .07), (.36, .154, .01, 1, .02, .07), (.41, .146, .006, .98, .03, .07),
                           (.435, .125, .003, .96, .05, .07), (.45, .09, 0, .93, .08, .07)], grooves=(.33,))
    rear_back(y, .245, .15)
cushion(RX, 0, .40, RZ, [(-.02, .145, .006, 1, .02, .05), (.36, .15, .006, 1, .02, .05), (.41, .142, .004, .98, .03, .05), (.45, .09, 0, .93, .08, .05)])
rear_back(0, .195, .125, lower=.5)                                                         # lugar do meio: só a parte de cima (o resto é o apoio de braço)
sheet([[Vector((RX - .045 + .006 * t, yy, RZ + .14 + .30 * t)) for yy in (-.15, .15)] for t in (0, 1)], 'interior', 'interior', (1, 0, .1), 0, 0)
box(RX + .02, RX + .40, -.15, .15, RZ + .145, RZ + .30, 'interior', 'interior', .025)                              # apoio de braço
for yy in (-.064, .064): prism(ngon(RX + .30, yy, .041), RZ + .297, RZ + .302, 'Under', 'Under', axis='z')         # porta-copos
box(RX - .09, RX + .43, -.80, .80, FL, RZ + .03, 'interior', 'interior', .02)

# ---- tablier (cimo escuro, faixa clara de lado a lado, parte de baixo escura) e ecrã à frente dele
sheet([[Vector((x, y, z)) for y in (-.86, 0, .86)] for x, z in ((.98, 1.175), (1.06, 1.195), (1.88, 1.218))], 'interior', 'interior', (0, 0, 1), 0, 0)
prism([(.98, 1.17), (.955, 1.15), (.96, 1.105), (1.03, 1.09), (1.10, .72), (1.45, FL), (1.6, FL), (1.6, 1.17)], -.90, .90, 'interior', 'interior', .008)
prism([(.951, 1.170), (.942, 1.158), (.944, 1.036), (.964, 1.028), (.98, 1.028), (.98, 1.170)], -.885, .885, 'DashBand', 'DashBand', .005)
box(.975, 1.06, -.30, .30, .80, 1.03, 'interior', 'interior', .02)                                                  # zona dos pés, ao meio
def slab(p, q, w, th, y, group, material, bevel=.01):                                                              # placa entre dois pontos (x, z)
    a, b = Vector(p), Vector(q); d = (b - a).normalized(); nn = Vector((-d.y, d.x)) * th / 2
    prism([tuple(a - nn), tuple(b - nn), tuple(b + nn), tuple(a + nn)], y - w / 2, y + w / 2, group, material, bevel)
slab((.902, 1.03), (.922, 1.30), .43, .018, 0, 'Gloss', 'Gloss', .004); slab((.8925, 1.036), (.9125, 1.294), .41, .002, 0, 'Screen', 'Screen', 0)
box(.92, .96, -.07, .07, 1.07, 1.19, 'Gloss', 'Gloss', .008)

# ---- consola da frente: caixa com tampa (apoio de braço), base de carregamento e dois porta-copos; ecrã de trás com moldura
prism([(-.20, FL), (.96, FL), (1.0, .93), (.62, .90), (-.14, .92), (-.20, .87)], -.125, .125, 'interior', 'interior', .015)
box(-.17, .33, -.13, .13, .912, .962, 'interior', 'interior', .016)
sheet([[Vector((x, y, line((.62, .90), (1.0, .93), x) + .002)) for y in (-.095, .095)] for x in (.42, .60)], 'Gloss', 'Gloss', (0, 0, 1), 0, 0)
for yy in (-.056, .056):
    c = line((.62, .90), (1.0, .93), .82); prism(ngon(.82, yy, .04), c + .001, c + .004, 'Under', 'Under', axis='z')
slab((-.214, .735), (-.196, .905), .26, .022, 0, 'Gloss', 'Gloss', .005); slab((-.2255, .745), (-.2085, .895), .235, .002, 0, 'Screen', 'Screen', 0)

# ---- portas por dentro: apoio de braço com friso claro e comandos dos vidros à frente
for xa, xb, sw in ((-.88, -.03, False), (.13, 1.08, True)):
    yw = wall((xa + xb) / 2, .9)
    prism([(yw + .01, .835), (yw - .075, .885), (yw - .078, .915), (yw + .01, .945)], xa, xb, 'interior', 'interior', .012, True, axis='x')
    prism([(yw - .002, .944), (yw - .074, .914), (yw - .074, .919), (yw - .002, .949)], xa + .03, xb - .03, 'DashBand', 'DashBand', .002, True, axis='x')
    if sw: box(xa + .40, xa + .55, yw - .062, yw - .02, .918, .928, 'Gloss', 'Gloss', .003, True)

# ---- volante (quase retangular, com os dois botões redondos) e coluna
def steer():
    # centro à altura do tablier (na foto de perfil o topo do volante vê-se 13 cm acima do fundo do vidro); o cimo inclina para a frente
    M = Matrix.Translation((.66, .42, 1.23)) @ Matrix.Rotation(math.radians(24), 4, 'Y'); n = 48; bm = bmesh.new(); rings = []
    for k in range(n):
        a = 2 * math.pi * k / n; c, s = math.cos(a), math.sin(a); e = 2 / 3.6
        p = Vector((0, .178 * math.copysign(abs(c) ** e, c), .150 * math.copysign(abs(s) ** e, s))); q = Vector((0, p.y, p.z)).normalized()
        rings.append([bm.verts.new(M @ (p + q * .013 * math.cos(t) + Vector((.017 * math.sin(t), 0, 0)))) for t in [2 * math.pi * i / 10 for i in range(10)]])
    for k in range(n):
        A, B = rings[k], rings[(k + 1) % n]
        for i in range(10): bm.faces.new((A[i], A[(i + 1) % 10], B[(i + 1) % 10], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); finish(bm, 'Yoke', 'Yoke')
    def plate(poly, x0, x1, g='Yoke', m='Yoke', b=.006):
        k = len(poly); solid([tuple(M @ Vector((x, *p))) for x in (x0, x1) for p in poly], [list(range(k)), list(range(2 * k - 1, k - 1, -1))] + [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)], g, m, b)
    plate([(-.075, -.055), (.075, -.055), (.085, .02), (.06, .05), (-.06, .05), (-.085, .02)], -.012, .03)         # centro
    plate([(.07, -.03), (.172, -.018), (.172, .022), (.07, .034)], .002, .018); plate([(-.07, -.03), (-.172, -.018), (-.172, .022), (-.07, .034)], .002, .018)
    for yy in (-.118, .118): plate(ngon(yy, .002, .017, 12, 0), -.004, .004, 'Gloss', 'Gloss', .002)                # botões redondos
    plate([(-.028, -.036), (.028, -.036), (.028, -.024), (-.028, -.024)], -.016, -.010, 'Gloss', 'Gloss', .001)
    a, b = M @ Vector((.03, 0, 0)), M @ Vector((.30, 0, 0)); rod(a, b, .07, .07, 'interior', 'interior')
steer()

# ---------------------------------------------------------------- juntar, normais, exportar
MATS['Cladding'].name = 'Cladding'
for name, objs in PARTS.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name; o.data.name = name
    m = o.modifiers.new('tri', 'TRIANGULATE'); m.keep_custom_normals = True
    if name not in ('Tyre', 'Under'):
        w = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.mode = 'FACE_AREA'; w.weight = 50
        o.modifiers.move(1, 0)
port = bpy.data.objects.get('PortDoor')
if port: pm = MATS['Cladding'].copy(); pm.name = 'PortDoor'; port.data.materials[0] = pm
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_texcoords=False, export_animations=False)
dg = bpy.context.evaluated_depsgraph_get(); tot = 0; lo, hi = Vector((9, 9, 9)), Vector((-9, -9, -9))
for o in scn.objects:
    me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); tot += len(me.loop_triangles)
    for v in me.vertices: lo = Vector(map(min, lo, v.co)); hi = Vector(map(max, hi, v.co))
print('triângulos', tot, 'caixa', [round(v, 3) for v in lo], [round(v, 3) for v in hi])
