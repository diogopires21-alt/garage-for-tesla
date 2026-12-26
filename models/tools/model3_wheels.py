"""Rodas do Model 3 (2024+), desenhadas de raiz: tampões Prismata 18" e Photon 18", jantes Nova 19" (a Dark Nova é a mesma, noutra cor)
e Warp 20". Cada conjunto é feito uma vez, no centro da roda e virado para +Y, e repetido nas quatro rodas. O cartão mostra só o escolhido
(peças "Wheel_<conjunto>_…"). Medidas (ângulos e raios das pás) tiradas de fotografias; as pás são desenhadas aqui.
Ângulos: vistos de fora, 0° à direita, a subir no sentido contrário ao dos ponteiros."""
import numpy as np
from kit import *
import kit
TR, HW, Y0, WB = .334, .1175, .792, 1.4375
def P(r, a, y): a = math.radians(a); return Vector((-r * math.cos(a), y, r * math.sin(a)))
def px(x, y): return .0007 * math.hypot(x, y), math.degrees(math.atan2(y, x)) % 360          # ponto lido na fotografia endireitada (0,7 mm por píxel)

def turn(prof, m, n=72): lathe(prof, 0, 0, 0, 1, m, m, n)
def tyre(ri):
    """pneu com ombro, frisos no flanco e rasgos no piso; ri: raio onde começa a jante"""
    h = TR - ri; side = [(ri - .004, HW - .024), (ri + .002, HW - .011), (ri + .006, HW - .0065), (ri + .16 * h, HW - .0045), (ri + .20 * h, HW - .0065), (ri + .24 * h, HW - .0040), (ri + .52 * h, HW), (ri + .56 * h, HW - .0018), (ri + .60 * h, HW - .0006), (ri + .78 * h, HW - .0075), (ri + .82 * h, HW - .0110), (TR - .0085, HW - .0185), (TR - .0025, HW - .030)]
    tread = [(TR, .074), (TR, .055), (TR - .006, .053), (TR - .006, .047), (TR, .045), (TR, .021), (TR - .006, .019), (TR - .006, .012), (TR, .010)]
    prof = side + tread + [(r, -y) for r, y in tread[::-1]] + [(r, -y) for r, y in side[::-1]]
    n = 176; bm = bmesh.new(); R = []
    for k in range(n):
        row = []
        for r, y in prof:
            t = min(1, max(0, (abs(y) - .03) / .07)); a = 2 * math.pi * (k + 2.6 * t * (1 if y > 0 else -1)) / n                                # rasgos inclinados
            cutr = .0035 * (k % 4 == 0) * (abs(y) > .020) * (r > TR - .001); row.append(bm.verts.new((-(r - cutr) * math.cos(a), y, (r - cutr) * math.sin(a))))
        R.append(row)
    for k in range(n):
        A, B = R[k], R[(k + 1) % n]
        for i in range(len(prof) - 1): bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); finish(bm, 'Tyre', 'Tyre', merge=False)
def on(p0, p1, r):
    """ângulo onde a reta p0–p1 (raio, ângulo) passa no raio r"""
    a, b = [np.array([q[0] * math.cos(math.radians(q[1])), q[0] * math.sin(math.radians(q[1]))]) for q in (p0, p1)]; d = b - a; A, B, C = d @ d, 2 * a @ d, a @ a - r * r; D = max(0, B * B - 4 * A * C) ** .5; t = max(((-B + D) / 2 / A, (-B - D) / 2 / A), key=lambda t: -abs(t - .5)); q = a + d * t; return math.degrees(math.atan2(q[1], q[0]))
def blade(rs, L, R, top, wall, m, edge=.0022, drop=.0016, cols=(.25, .5, .75), k0=0, wm=None):
    """pá: para cada raio, da beira direita R(r) à esquerda L(r) em graus; top(r, u): altura da face; wall: profundidade das paredes"""
    bm = bmesh.new(); G = []
    for i, r in enumerate(rs):
        a, b = R(r), L(r); w = (b - a) % 360; e = min(.3, math.degrees(edge / r) / max(w, .01)); us = [0, e, *cols, 1 - e, 1]; end = i in (0, len(rs) - 1); row = [bm.verts.new(P(r, a + k0, top(r, 0) - wall))]
        for u in us: row.append(bm.verts.new(P(r, a + w * u + k0, top(r, u) - (drop if u in (0, 1) or end else 0))))
        row.append(bm.verts.new(P(r, b + k0, top(r, 1) - wall))); G.append(row)
    for A, B in zip(G, G[1:]):
        for i in range(len(A) - 1): f = bm.faces.new((A[i], A[i + 1], B[i + 1], B[i])); f.material_index = 1 if wm and i in (0, len(A) - 2) else 0
    for row, r in ((G[0], rs[0]), (G[-1], rs[-1])):                                                # topos
        lo = [row[0]] + [bm.verts.new(v.co + Vector((0, -wall + drop, 0))) for v in row[2:-2]] + [row[-1]]
        up = [row[1]] + row[2:-2] + [row[-2]]
        for i in range(len(up) - 1): f = bm.faces.new((up[i], up[i + 1], lo[i + 1], lo[i])); f.material_index = 1 if wm else 0
    orient(bm, Vector((0, 1, 0))); finish(bm, m, [m, wm] if wm else m)
def emblem(M, h, m, t=.0012, n=10):
    """o T da Tesla em relevo, com altura h; M(u, v) -> ponto na superfície e normal"""
    arc = lambda a, w, y, c: [(a + (w - a) * k / n, y - c * (a + (w - a) * k / n) ** 2) for k in range(n + 1)]
    bar = arc(-.50, .50, .50, .36) + arc(.475, -.475, .425, .36)
    L = [(-.455, .315), (-.33, .355), (-.18, .378), (-.075, .384), (0, .30), (.075, .384), (.18, .378), (.33, .355), (.455, .315), (.40, .235), (.30, .245), (.185, .262), (.150, .235), (0, -.50), (-.150, .235), (-.185, .262), (-.30, .245), (-.40, .235)]
    from mathutils.geometry import tessellate_polygon
    for poly in (bar, L):
        T = tessellate_polygon([[Vector((x, y, 0)) for x, y in poly]]); bm = bmesh.new(); lo, up = [], []
        for x, y in poly: p, q = M(x * h, y * h); lo.append(bm.verts.new(p - q * .002)); up.append(bm.verts.new(p + q * t))
        for a, b, c in T:
            try: bm.faces.new((up[a], up[b], up[c]))
            except ValueError: pass
        for i in range(len(poly)): j = (i + 1) % len(poly); bm.faces.new((lo[i], lo[j], up[j], up[i]))
        orient(bm, M(0, 0)[1]); finish(bm, m, m, merge=False)
def cap(r, y, m='Rim', em='RimDark'):
    turn([(0, y), (r * .72, y), (r * .76, y - .0012), (r * .80, y), (r * .93, y - .0004), (r, y - .003), (r, y - .016)], m, 36)
    emblem(lambda u, v: (Vector((-u, y, v)), Vector((0, 1, 0))), r * 1.0, em, .0011)
def brake(red):
    turn([(.060, .035), (.090, .037), (.168, .037), (.170, .034), (.170, .012)], 'Disc', 56); turn([(0, .055), (.055, .055), (.075, .050), (.080, .036)], 'RimDark', 32)
    a = [(.112, 28), (.176, 24), (.182, 0), (.176, -24), (.112, -28), (.104, 0)]; m = 'Caliper' if red else 'CaliperGrey'
    solid([tuple(P(r, t, y)) for y in (.005, .062) for r, t in a], [[0, 1, 2, 3, 4, 5], [11, 10, 9, 8, 7, 6]] + [[i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i] for i in range(6)], m, m, .008)
def barrel(ri):
    turn([(0, -.03), (ri - .020, -.03), (ri - .020, HW - .050), (ri - .006, HW - .030)], 'RimBarrel', 48)

def prismata():
    ri = .2505; tyre(ri); y0 = HW - .013; dish = lambda r: y0 - .016 * max(0, 1 - r / .20) ** 1.5
    turn([(0, HW - .06), (.2455, HW - .06), (ri, HW - .024)], 'RimBarrel', 40); turn([(ri + .001, HW - .022), (ri - .001, HW - .011), (.2465, HW - .0095), (.2425, HW - .0130)], 'Rim', 96)
    # dez faixas quase radiais: cada uma desce do painel da direita até uma aresta; do outro lado, uma faceta triangular que abre para o cubo
    q_ = lambda x, y: (.0006 * math.hypot(x, y), math.degrees(math.atan2(y, x))); at = lambda p, r: on(*p, r) % 360                                        # linhas direitas
    S_, V_, L_ = (q_(-10, 80), q_(20, 420)), (q_(-18.5, 95), q_(-35, 413)), (q_(-85, 78), q_(-35.5, 415))
    RS = [.050, .060, .072, .076, .090, .115, .145, .175, .205, .230, .2435]; dp = lambda r: .0032 + .0088 * max(0, min(1, (.225 - r) / .15))
    def strip(cols, k):
        bm = bmesh.new(); G = [[bm.verts.new(P(r, a(r) + 36 * k, dish(r) - h(r))) for a, h in cols] for r in RS]
        for A, B in zip(G, G[1:]):
            for i in range(len(A) - 1): bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
        orient(bm, Vector((0, 1, 0))); finish(bm, 'Rim', 'Rim', merge=False)
    z0, sa, va, la = lambda r: 0, lambda r: at(S_, r), lambda r: at(V_, r), lambda r: max(at(L_, r), at(V_, r) + .2); lip = lambda r: dp(r) - .0022
    for k in range(10):
        strip([(sa, z0), (va, dp)], k); strip([(va, dp), (lambda r: va(r) + .10 / r * .0573, lip)], k); strip([(lambda r: va(r) + .10 / r * .0573, lip), (lambda r: max(la(r), va(r) + .2 + .0057 / r), z0)], k)
        strip([(lambda r: max(la(r), va(r) + .2 + .0057 / r), z0), (lambda r: lerp(la(r), sa(r) + 36, .35), z0), (lambda r: lerp(la(r), sa(r) + 36, .7), z0), (lambda r: sa(r) + 36, z0)], k)
        q = [(.041, sa(.05) - 9), (.0755, va(.0755)), (.050, la(.05) + 2), (.041, sa(.05) + 27)]                          # ponta da estrela do cubo
        solid([tuple(P(r, a + 36 * k, dish(r) - d)) for d in (.0030, .020) for r, a in q], [[0, 1, 2, 3], [7, 6, 5, 4]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)], 'Rim', 'Rim', .0010)
    turn([(.030, dish(.03) + .004), (.034, dish(.03) + .005), (.042, dish(.03) - .001), (.058, dish(.05) - .010)], 'Rim', 40); cap(.031, dish(.03) + .006, 'Rim', 'Rim')
    a = -.215; prism([(-.0115, a - .017), (.0115, a - .017), (.0115, a + .015), (-.0115, a + .015)], HW - .040, HW - .0145, 'RimDark', 'RimDark', .002); lathe([(0, 0), (.0045, 0), (.0045, -.01)], 0, HW - .0125, a, 1, 'Rim', 'Rim', 10)

def photon():
    ri = .2505; tyre(ri); barrel(ri); turn([(.05, .034), (.225, .034)], 'Disc', 48); y = lambda r: HW - .0125 - .010 * max(0, 1 - r / .22) ** 1.4
    turn([(ri + .001, HW - .022), (ri - .001, HW - .010), (.2475, HW - .0085), (.2445, HW - .0115), (.2380, HW - .0125), (.2350, HW - .020), (.2330, HW - .052)], 'Rim', 112)
    # sete pás largas; entre elas a tampa continua, preta e funda, só com uma ranhura estreita
    L0, L1, R0, R1 = px(10, 92), px(30, 344), px(18, 80), px(216, 274); L, R = lambda r: on(L0, L1, r), lambda r: on(R0, R1, r); st = 360 / 7
    rg = [.046, .070, .100, .108, .118, .150, .185, .198, .206, .216, .230, .2405]; ug = [0, .10, .24, .32, .42, .58, .68, .76, .90, 1]
    def floor(r, u):
        e = min(1, u / .24, (1 - u) / .24); e = e * e * (3 - 2 * e); f = min(1, max(0, (.2405 - r) / .022)); g = min(1, max(0, (r - .046) / .05)); return .002 + .020 * e * f * (.35 + .65 * g)
    for k in range(7):
        k0 = k * st
        blade([.064, .072, .085, .110, .150, .200, .2405], L, R, lambda r, u: y(r) + .0030 * math.sin(math.pi * u), .006, 'Rim', .0022, .0012, k0=k0, wm='RimDark')
        a0, a1 = lambda r: L(max(r, .064)) - .3, lambda r: R(max(r, .064)) + st + .3; bm = bmesh.new(); G = [[bm.verts.new(P(r, lerp(a0(r), a1(r), u) + k0, y(r) - floor(r, u))) for u in ug] for r in rg]; hole = set()
        for i in range(len(rg) - 1):
            for j in range(len(ug) - 1):
                if 3 <= i <= 6 and 3 <= j <= 5: hole.add((i, j)); continue
                bm.faces.new((G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]))
        W = {}; low = lambda i, j: W.setdefault((i, j), bm.verts.new(G[i][j].co + Vector((0, -.016, 0))))                    # paredes da ranhura
        for i, j in hole:
            for (a, b), nb in ((((i, j), (i, j + 1)), (i - 1, j)), (((i + 1, j), (i + 1, j + 1)), (i + 1, j)), (((i, j), (i + 1, j)), (i, j - 1)), (((i, j + 1), (i + 1, j + 1)), (i, j + 1))):
                if nb not in hole: bm.faces.new((G[a[0]][a[1]], G[b[0]][b[1]], low(*b), low(*a)))
        orient(bm, Vector((0, 1, 0))); finish(bm, 'RimBlack', 'RimBlack')
        blade([.034, .050, .070, .092], lambda r: 97 + .10 / r, lambda r: 97 - .10 / r, lambda r, u: y(r) - .003 - .10 * max(0, r - .05), .012, 'RimBlack', k0=k0, cols=(.5,))                       # nervura do cubo
    turn([(.033, y(.04) + .001), (.044, y(.04) - .002), (.058, y(.05) - .008), (.072, y(.06) - .014)], 'RimBlack', 42); cap(.036, y(.04) + .005, 'RimBlack', 'Rim')

def photonbare():
    """a jante que está por baixo do tampão Photon: 14 raios em sete pares em Y, com os parafusos à vista"""
    ri = .2505; tyre(ri); barrel(ri); brake(False); U = .2245; y = lambda r: HW - .0132 - .016 * max(0, 1 - r / .20) ** 1.2; I = lambda T: (lambda r: float(np.interp(r / U, *zip(*T))))
    turn([(ri + .001, HW - .022), (ri - .0005, HW - .010), (ri - .0040, HW - .0085), (ri - .0075, HW - .0115), (.2405, HW - .0132), (.2375, HW - .0195), (.2270, HW - .0260), (.2235, HW - .060)], 'Rim', 112)
    AL, AR = I([(.42, 116.5), (.44, 113), (.47, 109), (.53, 104.6), (.62, 102.2), (.73, 101.6), (1.07, 101.9)]), I([(.567, 89.8), (.60, 91.8), (.66, 93.8), (.73, 94.9), (1.07, 95.0)])
    BL, BR = I([(.567, 89.2), (.60, 86.2), (.66, 82.2), (.75, 77.9), (1.07, 70.6)]), I([(.42, 68.0), (.44, 74.5), (.47, 77.8), (.55, 75.0), (.71, 70.4), (1.07, 65.2)])
    crown = lambda r, u: y(r) - .0022 * (2 * u - 1) ** 2
    for k in range(7):
        k0 = 360 / 7 * k; tr = [U * q for q in (.315, .42, .43, .44, .47, .52, .567)]; sp = [U * q for q in (.567, .60, .66, .75, .87, 1.0, 1.068)]
        blade(tr, lambda r: AL(r) if r > .421 * U else 117.7, lambda r: BR(r) if r > .421 * U else 66.3, lambda r, u: y(r), .034, 'Rim', .0030, .0016, k0=k0)
        blade(sp, AL, AR, crown, .034, 'Rim', .0030, .0016, k0=k0); blade(sp, BL, BR, crown, .034, 'Rim', .0030, .0016, k0=k0)
    yh = y(.071); turn([(0, yh - .012), (.034, yh - .012), (.034, yh - .009), (.0685, yh - .009), (.0725, yh - .001), (.0750, yh + .0002)], 'RimDark', 56); turn([(0, yh - .001), (.024, yh - .001), (.0285, yh - .003), (.0295, yh - .012)], 'RimBlack', 40)
    for k in range(5):
        c = P(.0572, 90 + 72 * k, 0); lathe([(0, yh + .003), (.0085, yh + .003), (.0105, yh + .001), (.0105, yh - .010)], c.x, 0, c.z, 1, 'RimEdge', 'RimEdge', 6)
    v = P(.2265, 58, 0); lathe([(0, 0), (.0045, 0), (.0045, -.016)], v.x, HW - .012, v.z, 1, 'RimBlack', 'RimBlack', 10)

def nova():
    ri = .2660; tyre(ri); barrel(ri); brake(False); y = lambda r: HW - .0095 - .030 * max(0, 1 - r / .25) ** 1.25
    turn([(ri + .001, HW - .022), (ri - .0005, HW - .010), (ri - .0035, HW - .0085), (ri - .0065, HW - .0105)], 'RimFace', 120); turn([(ri - .0065, HW - .0105), (ri - .010, HW - .0170), (.232, HW - .0230), (.226, HW - .028), (.224, HW - .060)], 'Rim', 96)
    rr = [.072, .095, .125, .160, .200, .235, .2610]
    A, B = (px(5, -97), px(90, -372)), (px(22, -88), px(184, -338)); C, D = (px(-52, -112), px(-145, -346)), (px(-37, -122), px(-74, -373))
    f = lambda r, u: y(r) - .006 * (1 - u) * (1 - .5 * r / .26); g = lambda r, u: y(r) - .006 * u * (1 - .5 * r / .26)
    for k in range(5):
        k0 = 72 * k
        blade(rr, lambda r: on(*B, r), lambda r: on(*A, r), g, .034, 'RimFace', k0=k0, wm='Rim'); blade([.0885] + rr[2:], lambda r: on(*D, r), lambda r: on(*C, r), f, .034, 'RimFace', k0=k0, wm='Rim')
        # a pá da esquerda dobra junto ao cubo e nasce do vértice do V
        rb = [.058, .064, .070, .077, .0835, .0895]; Lb, Rb = [257, 256.5, 255, 252, 249.5, on(*C, .0895) % 360], [277, 275, 271, 264, 258, on(*D, .0895) % 360]
        blade(rb, lambda r: float(np.interp(r, rb, Rb)), lambda r: float(np.interp(r, rb, Lb)), f, .034, 'RimFace', k0=k0, wm='Rim')
        for c, w in ((262, 9), (286, 9)): blade([.030, .060, .090, .120], lambda r: c + w * .06 / r, lambda r: c - w * .06 / r, lambda r, u: y(r) - .020 - .006 * (r > .1), .022, 'Rim', k0=k0)
    turn([(.028, y(.05) - .001), (.050, y(.05) - .003), (.062, y(.05) - .012), (.070, y(.05) - .032)], 'Rim', 10); cap(.031, y(.05) + .003, 'Rim', 'RimDark')
    v = P(.236, 238, 0); lathe([(0, 0), (.0055, 0), (.0055, -.012)], v.x, HW - .012, v.z, 1, 'RimDark', 'RimDark', 12)

def warp():
    ri = .2850; tyre(ri); barrel(ri); brake(True); y = lambda r: HW - .0125 - .026 * max(0, 1 - r / .26) ** 1.3
    turn([(ri + .001, HW - .020), (ri - .0005, HW - .010), (ri - .004, HW - .0085), (.2725, HW - .0090), (.2705, HW - .0115), (.2705, HW - .018)], 'RimEdge', 128); turn([(.2705, HW - .0165), (.232, HW - .0225), (.224, HW - .030), (.222, HW - .065)], 'RimDark', 96)
    Lc = [px(2, 97), px(-20, 118), px(-28, 170), px(-18, 250), px(-5, 330), px(0, 390)]; Rc = [px(6, 97), px(226, 292)]
    lr, la = [p[0] for p in Lc], [p[1] for p in Lc]; L = lambda r: float(np.interp(r, lr, la)); R = lambda r: on(*Rc, r) % 360; rs = [.0695, .080, .100, .130, .170, .210, .245, .2715]
    for k in range(5):
        k0 = 72 * k; w = lambda r, d: math.degrees(d / r)
        blade(rs, L, lambda r: L(r) - w(r, .0088), lambda r, u: y(r), .022, 'RimEdge', .002, .0012, cols=(.5,), k0=k0); blade(rs, lambda r: R(r) + w(r, .0088), R, lambda r, u: y(r), .022, 'RimEdge', .002, .0012, cols=(.5,), k0=k0)
        c = [px(p, q) for p, q in ((-20, 118), (-6, 98), (4, 92), (17, 97), (24, 114), (8, 112), (0, 113), (-7, 122))]; n = len(c)
        solid([tuple(P(r, a + k0, y(r) - d)) for d in (0, .020) for r, a in c], [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'RimEdge', 'RimEdge', .0014)
        # painel escuro dentro da pá: raso junto à beira, a afundar numa concha para o cubo
        blade([.084, .105, .135, .170, .205, .235, .2710], lambda r: L(r) - w(r, .0078), lambda r: R(r) + w(r, .0078), lambda r, u: y(r) - .006 - .030 * max(0, (.235 - r) / .15) * math.sin(math.pi * min(1, u * .9 + .1)) ** .8, .006, 'RimDark', k0=k0)
        blade([.028, .050, .076], lambda r: 92 + .75 / r, lambda r: 84 - .75 / r, lambda r, u: y(.075) - .004, .02, 'Rim', k0=k0)
    turn([(.028, y(.06) - .001), (.046, y(.06) - .005), (.062, y(.06) - .020)], 'Rim', 40); cap(.031, y(.06) + .003, 'Rim', 'RimDark')
    v = P(.248, 246, 0); lathe([(0, 0), (.0055, 0), (.0055, -.012)], v.x, HW - .018, v.z, 1, 'Rim', 'Rim', 12)

def build(sets=None):
    """faz os conjuntos (por omissão, os do 2024+) e devolve os objetos já repetidos nas quatro rodas"""
    out = []; keep = dict(PARTS); PARTS.clear()
    for f in sets or (prismata, photon, photonbare, nova, warp):
        f()
        for m, objs in PARTS.items():
            bpy.ops.object.select_all(action='DESELECT')
            for o in objs: o.select_set(True)
            bpy.context.view_layer.objects.active = objs[0]
            if len(objs) > 1: bpy.ops.object.join()
            o = bpy.context.view_layer.objects.active; o.name = o.data.name = f'Wheel_{getattr(f, "id", f.__name__)}_{m}'
            t = o.modifiers.new('tri', 'TRIANGULATE'); t.keep_custom_normals = True; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
            for cx in (WB, -WB):
                for s in (1, -1):
                    c = o if (cx, s) == (WB, 1) else o.copy()
                    if c is not o: scn.collection.objects.link(c)
                    if '_Caliper' in o.name and s < 0: c.data = o.data.copy(); c.data.transform(Matrix.Diagonal((-1, 1, 1, 1))); c.data.flip_normals()          # a pinça fica atrás do eixo nos dois lados do carro
                    c.location = (cx, s * Y0, TR); c.rotation_euler = (0, 0, 0 if s > 0 else math.pi); out.append(c)
        PARTS.clear()
    PARTS.update(keep); return out
