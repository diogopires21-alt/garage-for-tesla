"""Rodas do Model Y (2025+), desenhadas de raiz: tampão Crossflow 19", jante Helix 2.0 20" (clara e escura: a mesma forma), Arachnid 2.0 21"
(Performance) e tampão Aperture 18" (Standard). Pneu, travões e tampa do centro vêm de model3_wheels.py, com as medidas do Model Y. Ângulos e
raios das pás lidos em fotografias endireitadas (raio em frações do raio da jante, 0° à direita); as pás são desenhadas aqui."""
from model3_wheels import *
from model3_wheels import P, turn, tyre, barrel, blade, cap
import model3_wheels as W
from surf import polygonize, project, grad, spline, dist, inside
W.TR, W.HW, W.Y0, W.WB = TR, HW, Y0, WB = .356, .1275, .812, 1.445
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def tab(*p):
    """valor por raio, em curva suave: pares (raio, valor)"""
    from scipy.interpolate import PchipInterpolator as C
    r, v = zip(*sorted(p)); f = C(r, v); return lambda x: float(f(min(max(x, r[0]), r[-1])))
def lip(ri, m='Rim', w=.0045): turn([(ri + .001, HW - .024), (ri - .0008, HW - .0110), (ri - w * .5, HW - .0092), (ri - w, HW - .0105), (ri - w - .0015, HW - .0150)], m, 120)
def travao(red):
    """disco e pinça. Pinça medida nas fotografias: atrás do eixo, com o meio ~4° acima dele e a ocupar ±37° (Diogo, 26/12/2026)"""
    turn([(.060, .034), (.090, .036), (.176, .036), (.178, .033), (.178, .014)], 'DiscDark', 56); turn([(0, .052), (.055, .052), (.075, .047), (.080, .033)], 'RimBlack', 32); m = 'Caliper' if red else 'CaliperGrey'
    a = [(.140, 38), (.172, 36), (.192, 24), (.200, 8), (.200, -8), (.192, -24), (.172, -36), (.140, -38), (.122, -28), (.116, -10), (.116, 10), (.122, 28)]; n = len(a); c = 4
    solid([tuple(P(r, t + c, y)) for y in (.005, .064) for r, t in a], [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], m, m, .006)
    for t0, t1 in ((-27, -6), (6, 27)): q = [(.136, t0), (.184, t0), (.190, (t0 + t1) / 2), (.184, t1), (.136, t1), (.130, (t0 + t1) / 2)]; solid([tuple(P(r, t + c, y)) for y in (.060, .0685) for r, t in q], [list(range(6)), list(range(11, 5, -1))] + [[i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i] for i in range(6)], m, m, .004)          # os dois pares de êmbolos
def malha(G, m, mats=None, merge=False):
    """quadrados entre linhas de pontos; mats(j): índice do material na coluna j"""
    bm = bmesh.new(); V = [[bm.verts.new(p) for p in r] for r in G]
    for a, b in zip(V, V[1:]):
        for j in range(len(a) - 1): f = bm.faces.new((a[j], a[j + 1], b[j + 1], b[j])); f.material_index = mats(j) if mats else 0
    orient(bm, Vector((0, 1, 0))); finish(bm, m if isinstance(m, str) else m[0], m, merge=merge)
def peca(D, r, y0, y1, m, h=.0026, n=22000):
    """uma peça só, por fórmula (D < 0 por dentro), com as normais exatas"""
    M = polygonize(D, (-r, y0, -r), (r, y1, r), h); V = project(D, M.V, 3); me = bpy.data.meshes.new('j'); me.from_pydata(V.tolist(), [], np.asarray(M.F).tolist()); o = bpy.data.objects.new('j', me); scn.collection.objects.link(o)
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, n / len(M.F)); bm = bmesh.new(); bm.from_object(o, bpy.context.evaluated_depsgraph_get()); bpy.data.objects.remove(o); bm.normal_update()
    q = finish(bm, m, m, merge=False); P_ = np.array([v.co for v in q.data.vertices]); N = grad(D, P_); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    if sum(p.normal.dot(Vector(N[p.vertices[0]])) for p in q.data.polygons) < 0: q.data.flip_normals()
    for e in q.data.edges: e.use_edge_sharp = False
    q.data.normals_split_custom_set_from_vertices(N.tolist())
def valvula(r, a, y): v = P(r, a, 0); lathe([(0, 0), (.0045, 0), (.0045, -.012)], v.x, y, v.z, 1, 'RimBlack', 'RimBlack', 10)

def crossflow():
    """tampão de 19": cinco painéis largos; entre eles uma rampa que sobe até uma aresta fina e, do outro lado dela, uma ranhura funda"""
    ri = .2690; tyre(ri); turn([(0, HW - .062), (.2640, HW - .062), (ri, HW - .024)], 'RimBarrel', 48); lip(ri); R = ri - .0050; Y = lambda r: HW - .0145 - .0085 * max(0, 1 - r / .9) ** 1.4
    E1 = tab((1, 70.2), (.86, 74), (.74, 78.6), (.58, 81.2), (.45, 82.6), (.30, 83.5), (.20, 85)); E2 = tab((1, 90.4), (.78, 92.4), (.56, 95.4), (.38, 98.6), (.25, 102.5), (.17, 108)); E3 = tab((1, 101), (.90, 105.6), (.72, 107.6), (.5, 111), (.37, 115), (.25, 120), (.17, 124))
    rs = np.r_[np.linspace(.155, .26, 6), np.linspace(.31, .84, 12), np.linspace(.88, 1, 8)]; G = []
    for r in rs:
        e1, e2, e3 = E1(r), E2(r), max(E3(r), E2(r) + 1.2); f = float(sm(.165, .25, r)); g = f * float(sm(1.0, .965, r)); s = f * float(sm(.965, .90, r)); w = math.degrees(.0016 / R) / r; y = Y(r); fac = lambda t: .0050 * (1 - abs(t - .5) / .5) * r                      # painel dobrado ao meio, em duas facetas
        L = [(e3 - 72, 0), *[(e3 - 72 + (e1 - e3 + 72) * t, fac(t)) for t in (.12, .3, .5, .7, .9)], (e1 - w, 0), (e1, -.0015 * g), (e1 + w * 1.6, -.0260 * g), (lerp(e1, e2, .40), -.0250 * g), (lerp(e1, e2, .74), -.0170 * g), (e2 - w * 2.6, -.0070 * g), (e2 - w * 1.2, .0004 * g), (e2, .0004 * g), (e2 + w * 1.4, -.0330 * s), (lerp(e2, e3, .55), -.0320 * s), (e3 - w * 1.4, -.0300 * s), (e3 - w * .4, -.0020 * s), (e3, 0)]
        G.append([(r * R, a, y + d) for a, d in L])
    for k in range(5): malha([[P(q[0], q[1] + 72 * k, q[2]) for q in l] for l in G], ['Rim', 'RimBlack', 'RimDark'], lambda j: 1 if j in (14, 15) else 2 if j in (7, 8, 9, 10, 16) else 0)
    turn([(0, Y(.1) - .0005), (.155 * R, Y(.155))], 'Rim', 40); turn([(R, Y(1)), (R + .0005, Y(1) - .006)], 'Rim', 80); emblem(lambda u, v: (Vector((-u, Y(.05), v)), Vector((0, 1, 0))), .034, 'RimEdge', .0011); valvula(.232, 27, HW - .030)

def helix():
    """jante de 20": dez pás torcidas em cinco pares, cada par nascido do mesmo bico junto ao cubo; estrela escura no centro"""
    ri = .2840; tyre(ri); barrel(ri); travao(False); R = ri; Y = lambda r: HW - .0125 - .034 * max(0, 1 - r / R / .98) ** 1.25
    turn([(ri + .001, HW - .023), (ri - .0006, HW - .0105), (ri - .0040, HW - .0088), (ri - .0062, HW - .0105), (ri - .0105, HW - .0225), (ri - .0480, HW - .0400), (ri - .0540, HW - .0450), (ri - .0580, HW - .0760)], 'RimFace', 128)
    rs = [.185, .205, .235, .28, .34, .42, .52, .62, .72, .82, .90, .962]; c = 39.5
    # beiras (viva e recuada) das duas pás do par, em graus a partir do meio do bico
    A = tab((.96, 28.5), (.80, 29.2), (.62, 30.4), (.45, 32.5), (.34, 34), (.28, 32.5), (.235, 28), (.205, 22), (.185, 17.5)), tab((.96, 11), (.8, 11), (.6, 11.6), (.45, 12.4), (.30, 14), (.24, 15), (.185, 16.5))
    B = tab((.96, -10.3), (.80, -8.9), (.567, -6), (.45, -3.5), (.34, .8), (.28, 5), (.235, 10), (.205, 14), (.185, 16.5)), tab((.96, -26), (.8, -26), (.61, -25.8), (.45, -24.5), (.35, -22.5), (.28, -18), (.235, -11), (.205, -3), (.185, 6))
    for k in range(5):
        for V, T in (A, B):
            G = []
            for r in rs:
                a, b = V(r), T(r); n = math.degrees(.0042 / R) / r; f = sm(1.0, .80, r); q = Y(r * R); fade = float(sm(.185, .30, r)); w = min(n, (a - b) * .25)
                t0 = (.10 + .20 * float(sm(.92, .40, r))) * (a - b); f = float(f)                                    # a crista: junto à beira viva no aro, mais para dentro perto do cubo
                L = [(a, -.036 + .012 * (1 - fade)), (a, -.0085 * f * fade - .0012), (a - n * .4, -.0070 * f * fade), (a - t0 * .55, -.0026 * f * fade), (a - t0, 0)] + [(a - t0 - (a - b - t0) * t, -(.0030 + .0290 * f * fade) * t ** 1.12) for t in (.10, .28, .46, .64, .82, 1)] + [(b, -.040)]
                G.append([P(r * R, g + c + 72 * k, q + d) for g, d in L])
            malha(G, 'RimFace')
    yb = Y(.12 * R); q = [x for k in range(5) for x in ((.185, c + 72 * k), (.215, c + 72 * k + 17), (.315, c + 72 * k + 33), (.325, c + 72 * k + 40), (.300, c + 72 * k + 49), (.190, c + 72 * k + 57))]; n = len(q)          # estrela do centro, com as pontas entre os pares
    solid([tuple(P(r * R * e, a, yb - d - .010 * max(0, r - .18) / .14)) for d, e in ((0, 1), (.034, 1.02)) for r, a in q], [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'RimDark', 'RimDark', .0030)
    turn([(0, yb + .0015), (.100 * R, yb + .0015), (.115 * R, yb - .001)], 'RimDark', 40); emblem(lambda u, v: (Vector((-u, yb + .0015, v)), Vector((0, 1, 0))), .034, 'RimEdge', .0011); valvula(.236, 292, HW - .030)

def arachnid():
    """jante de 21" do Performance: cinco raios em Y, com a perna larga até ao cubo, de faces arredondadas, com placas escuras dentro do Y e junto ao aro"""
    ri = .2980; tyre(ri); barrel(ri); travao(True); R = ri; Y = lambda r: HW - .0125 - .021 * np.maximum(0, 1 - r / (.96 * R)) ** 1.35
    turn([(ri + .001, HW - .022), (ri - .0005, HW - .010), (ri - .0035, HW - .0085), (ri - .0055, HW - .0100), (ri - .0062, HW - .0150)], 'Rim', 128)
    ho = [(.10, 9), (.13, 12.2), (.18, 15.4), (.235, 16.8), (.32, 16.4), (.41, 16.4), (.50, 17.8), (.58, 20.0), (.68, 22.2), (.80, 24.0), (.90, 25.1), (1.0, 25.8)]; hi = [(.548, 0), (.572, 5.2), (.63, 9.0), (.72, 12.2), (.80, 14.2), (.90, 15.1), (1.0, 15.3)]
    pt = lambda L, s=1: [(r * math.cos(math.radians(s * a)), r * math.sin(math.radians(s * a))) for r, a in L]; O = spline(pt(ho), 6); I = spline(pt(hi[::-1]) + pt(hi[1:], -1), 6, corners=()); OP = np.concatenate([O, spline(pt(ho[::-1], -1), 6)]); IP = np.concatenate([I, [(1.10, -.30), (1.10, .30)]]); OP = np.concatenate([O, [(1.10, .54), (1.10, -.54)], spline(pt(ho[::-1], -1), 6)])
    from modely_body import Grid
    sd = lambda L, b=2.2: Grid(lambda q: np.where(inside(q, L), -1, 1) * dist(q, L, True), (0, -.62), (1.12, .62), .005, blur=b); so, si, so2, si2 = sd(OP), sd(IP), sd(OP, 6), sd(IP, 6)          # os segundos, mais alisados, dão a aresta das pernas sem serrilha
    def plano(x, z): r = np.hypot(x, z); a = np.arctan2(z, -x) - math.radians(90); w = 2 * np.pi / 5; f = a - w * np.round(a / w); return r, np.stack([r * np.cos(f), r * np.sin(f)], 1) / R
    liga = lambda a, b, k: np.minimum(a, b) - np.maximum(k - np.abs(a - b), 0) ** 2 / (4 * k)
    def D(Q):
        x, y, z = Q.T; r, q = plano(x, z); o = so(q) * R; i = -si(q) * R; s = np.maximum(o, i); h = Y(r) - y          # s < 0 dentro do raio
        t_ = np.clip(-np.maximum(so2(q), -si2(q)) * R / np.interp(r / R, [.1, .2, .3, .42, .55, .8, 1], [.012, .017, .026, .035, .030, .024, .024]), 0, 1); top = np.interp(r / R, [.1, .3, .55, .8], [.0125, .0125, .0095, .0085]) * (1.25 * t_ - .25 * t_ ** 2) * sm(1.04, .78, r / R)          # perna do Y larga e com uma aresta ao meio, como nas fotografias (Diogo, 26/12/2026)
        k = np.maximum(s - .10 * np.maximum(h, 0), h - .042); k = -liga(-k, h + top, .0050); return np.maximum(k, r - .984 * R)
    peca(D, .2960, HW - .082, HW + .001, 'RimFace', .0021, 44000)
    for k in range(5):
        c = 90 + 72 * k; V = [(.985, 14.2), (.90, 14.0), (.80, 12.6), (.72, 10.2), (.655, 6.6), (.632, 0), (.655, -6.6), (.72, -10.2), (.80, -12.6), (.90, -14.0), (.985, -14.2), (.990, 0)]; n = len(V)          # placa dentro do Y
        solid([tuple(P(r * R, a + c, float(Y(r * R)) - d - .010 * (1 - r))) for d in (.0065, .016) for r, a in V], [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'RimBlack', 'RimBlack', .0014)
        b = c + 36; V = [(.985, 9.3), (.775, 10.9), (.775, 0), (.775, -10.9), (.985, -9.3), (.990, 0)]; n = len(V)          # placa junto ao aro, entre raios
        solid([tuple(P(r * R, a + b, float(Y(r * R)) - d)) for d in (.0055, .030) for r, a in V], [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'RimBlack', 'RimBlack', .0016)
    turn([(0, float(Y(.02)) - .0035), (.112 * R, float(Y(.02)) - .0045), (.135 * R, float(Y(.02)) - .012), (.15 * R, float(Y(.02)) - .040)], 'RimDark', 40); emblem(lambda u, v: (Vector((-u, float(Y(.02)) - .0035, v)), Vector((0, 1, 0))), .034, 'RimEdge', .0011); valvula(.246, 270, HW - .022)

def aperture():
    """tampão de 18": prato fechado, sem furos. O meio é uma estrela rebaixada com sete braços, e o resto é mais saliente: sete almofadas com uma
    aresta que as parte em duas facetas. Os braços são a mesma concavidade do meio, com os lados inclinados (Diogo, 26/12/2026)"""
    from mathutils.geometry import delaunay_2d_cdt
    ri = .2540; tyre(ri); turn([(0, HW - .062), (.2490, HW - .062), (ri, HW - .024)], 'RimBarrel', 48); lip(ri); R = ri - .0050; Y0_ = HW - .0085; w = 360 / 7
    V, H, E_ = [], [], []; pl = lambda r, a: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a))); FD = -.0200          # FD: fundo da estrela
    # contorno do rebaixo em cada braço (raio, ângulo, altura): canto de dentro, dobra larga, ponta, ponta, dobra larga, canto de dentro
    A = [(.355, 106.0, -.0125), (.720, 119.4, 0), (.960, 116.8, -.0050), (.960, 107.3, -.0050), (.818, 103.8, 0), (.395, 91.8, -.0115)]
    B = [(.330, 102.0, FD), (.700, 112.2, FD), (.870, 114.4, FD + .0030), (.868, 108.0, FD + .0030), (.712, 106.7, FD), (.352, 95.2, FD)]
    n = 98; cu = lambda r: -.0085 * max(0, (r - .80) / .20) ** 1.6
    for k in range(n): V.append(pl(1, 360 * k / n)); H.append(-.0090); E_.append((k, (k + 1) % n))
    ia, ib = [], []
    for k in range(7):
        for L, I in ((A, ia), (B, ib)):
            for r, a, h in L: I.append(len(V)); V.append(pl(r, a - w * k)); H.append(h)
        i = 12 * k + n; E_ += [(i + 7, i + 10), (i + 1, i + 7), (i + 4, i + 10), (i + 2, i + 8), (i + 3, i + 9), (i, i + 6), (i + 5, i + 11)]
    for I in (ia, ib): E_ += [(I[k], I[(k + 1) % len(I)]) for k in range(len(I))]
    for k in range(7):                                                                    # aresta de cada almofada, da dobra de um braço à do seguinte, e a face de fora em curva até ao aro
        a, b = V[ia[6 * k + 4]], V[ia[6 * ((k + 1) % 7) + 1]]; L = [ia[6 * k + 4]]
        for t in (.2, .4, .6, .8): x, y = lerp(a[0], b[0], t), lerp(a[1], b[1], t); f = 1 + .05 * 4 * t * (1 - t); L.append(len(V)); V.append((x * f, y * f)); H.append(0)
        L.append(ia[6 * ((k + 1) % 7) + 1]); E_ += list(zip(L, L[1:])); g0, g1 = 103.8 - w * k, 119.4 - w * (k + 1)
        for r in (.90, .955, .985):
            Q = []
            for t in np.linspace(.0, 1, 9): q = pl(r, lerp(107.3 - w * k - 1.6, 116.8 - w * (k + 1) + 1.6, t)); Q.append(len(V)); V.append(q); H.append(float(np.interp(r, [.80, .90, .955, .985, 1], [0, -.0018, -.0045, -.0068, -.0090])))
            E_ += list(zip(Q, Q[1:]))
    he = lambda r, h: ([V.append(pl(r, 91 + w * k)) or H.append(h) for k in range(7)], [E_.append((len(V) - 7 + k, len(V) - 7 + (k + 1) % 7)) for k in range(7)])
    he(.226, FD); he(.196, FD - .0040)                                                       # heptágono do centro, ainda mais fundo
    P2, _, T, ov, _, _ = delaunay_2d_cdt([Vector(p) for p in V], E_, [], 0, 1e-6); bm = bmesh.new(); vs = [bm.verts.new((-p.x * R, Y0_ + H[o[0]], p.y * R)) for p, o in zip(P2, ov)]
    for t in T: bm.faces.new([vs[i] for i in t])
    orient(bm, Vector((0, 1, 0))); q = finish(bm, 'Rim', 'Rim', merge=False); q.data.set_sharp_from_angle(angle=math.radians(9))
    turn([(R, Y0_ - .0090), (R + .0005, Y0_ - .019)], 'Rim', 98); emblem(lambda u, v: (Vector((-u, Y0_ + FD - .0040, v)), Vector((0, 1, 0))), .036, 'RimEdge', .0011)

def build():
    """as pinças de trás são mais pequenas e um pouco mais acima"""
    out = W.build((crossflow, helix, arachnid, aperture))
    for o in out:
        if '_Caliper' not in o.name: continue
        o.data = o.data.copy(); fr = o.location.x > 0; a = 0 if fr else math.radians(6 if o.location.y > 0 else -6); k = 1 if fr else .86; m = Matrix.Rotation(a, 4, 'Y') @ Matrix.Diagonal((k, 1, k, 1)); o.data.transform(m)
    return out
