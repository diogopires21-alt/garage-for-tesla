"""Rodas do Model 3 (2017–2023), desenhadas de raiz: tampões Aero 18" (2017–2020 e 2021–2023), a jante de 18" que está por baixo deles,
Sport 19" (2017–2020 e 2021–2023), Performance 20" (2018–2020) e Überturbine 20" (2021–2023). Pneu, travões, tampa do centro e pás vêm de
model3_wheels.py. Medidas (ângulos e raios) tiradas de fotografias de frente; as pás são desenhadas aqui."""
from model3_wheels import *
from model3_wheels import P, turn, tyre, barrel, blade, cap, brake, on
import model3_wheels as W
MM, C0 = .000684, (476, 470)                       # escala e centro das fotografias ampliadas
def q(x, y, c=C0): return MM * math.hypot(x - c[0], c[1] - y), math.degrees(math.atan2(c[1] - y, x - c[0])) % 360
def edge(*pts, c=C0, k=1.):
    """beira de uma pá: ângulo por raio, a partir de pontos lidos na fotografia"""
    T = sorted((q(x, y, c)[0] * k, q(x, y, c)[1]) for x, y in pts); r, a = zip(*T); return lambda x: float(np.interp(x, r, a))
def lip(ri, m='Rim', w=.0040): turn([(ri + .001, HW - .022), (ri - .0008, HW - .0105), (ri - w, HW - .0090), (ri - w - .0040, HW - .0125)], m, 112)

def travao(red):
    """disco e pinça, mais escuros do que no 2024+: aqui as jantes são abertas e o fundo vê-se mais"""
    turn([(.060, .030), (.090, .032), (.168, .032), (.170, .029), (.170, .012)], 'DiscDark', 56); turn([(0, .050), (.055, .050), (.075, .045), (.080, .031)], 'RimBlack', 32); a = [(.112, 28), (.176, 24), (.182, 0), (.176, -24), (.112, -28), (.104, 0)]; m = 'Caliper' if red else 'CaliperGrey'
    solid([tuple(P(r, t, y)) for y in (.005, .058) for r, t in a], [[0, 1, 2, 3, 4, 5], [11, 10, 9, 8, 7, 6]] + [[i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i] for i in range(6)], m, m, .008)
def reta(a, b): return lambda r: on(a, b, r) % 360
# ---- tampões Aero: medidos em fotografias de frente (0,456 mm por píxel, centro em 600, 600), na abertura de cima (2021) e na da uma hora (2017)
def pq(x, y): return .000456 * math.hypot(x - 600, 600 - y), math.degrees(math.atan2(600 - y, x - 600))
def beira(*pts):
    """beira da pá por raio, em curva suave; os pontos vão do cubo para fora"""
    from scipy.interpolate import PchipInterpolator as C
    T = sorted(pq(*t) for t in pts); r, a = zip(*T); f = C(r, a); return lambda x: float(f(min(max(x, r[0]), r[-1])))
def linha(L, n):
    """n pontos a passo igual numa curva suave por L (x, y, altura em mm)"""
    from scipy.interpolate import PchipInterpolator as C
    L = np.array(L, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(L[:, :2], axis=0).T))]; t = np.linspace(0, d[-1], n); return C(d, L)(t) if len(L) > 2 else np.stack([np.interp(t, d, L[:, i]) for i in range(3)], 1)
def concha(O, M, H, y, m, k0, n=(18, 8, 18, 8), fundo=.016):
    """cavidade à volta de uma abertura: O (por baixo das pás), M (beira de cima) e H (abertura), cada uma com quatro lados na mesma ordem;
    desce em curva de M para H e acaba numa parede. Alturas em mm abaixo da face y(r)"""
    R = [np.concatenate([linha(l, k)[:-1] for l, k in zip(L, n)]) for L in (O, M, H)]; o, mm, h = R; f = lambda t, u: np.c_[mm[:, :2] + (h - mm)[:, :2] * t, mm[:, 2] + (h - mm)[:, 2] * u]
    A = [o, mm, f(.22, .10), f(.48, .36), f(.75, .72), h, np.c_[h[:, :2], h[:, 2] - 2], np.c_[h[:, :2], h[:, 2] - fundo * 1000]]; bm = bmesh.new(); V = []
    for r in A: V.append([bm.verts.new(P(q[0], q[1] + k0, y(q[0]) + z * .001)) for q, z in ((pq(a, b), c) for a, b, c in r)])
    N = len(o)
    for j, (a, b) in enumerate(zip(V, V[1:])):
        for i in range(N): bm.faces.new((a[i], a[(i + 1) % N], b[(i + 1) % N], b[i])).material_index = j >= 5
    orient(bm, Vector((0, 1, 0))); finish(bm, m, [m, 'RimBlack'], merge=False)
def aero():
    """tampão de 2017–2020 (arredondado): cinco pás largas com a beira direita viva e a esquerda a mergulhar na abertura; braços escuros até ao cubo"""
    ri = .2505; tyre(ri); barrel(ri); lip(ri); travao(False); y = lambda r: HW - .0125 - .010 * max(0, 1 - r / .22) ** 1.4; st = 72
    Rr = beira((611, 486), (640, 430), (690, 350), (760, 249), (855, 130)); Lf = beira((711, 561), (726, 520), (759, 481), (830, 410), (888, 334), (914, 283), (995, 246)); rs = [.0535, .058, .064, .072, .085, .10, .118, .138, .158, .178, .192, .2045, .212, .222, .232, .2425]
    prof = lambda r: .0165 * math.sin(math.pi * min(1, max(0, (r - .050) / .172)) ** 1.15) ** .8
    top = lambda r, u: y(r) - prof(r) * max(0, (u - (.62 - .52 * min(1, max(0, (.235 - r) / .14)))) / (.38 + .52 * min(1, max(0, (.235 - r) / .14)))) ** 2.0
    O = ([(846, 122, -2), (750, 246, -2), (680, 346, -2), (630, 427, -2), (602, 480, -2), (598, 508, -2)], [(598, 508, -2), (654, 526, -2), (688, 573, -2)], [(688, 573, -2), (708, 562, -3), (724, 528, -8), (766, 486, -15), (838, 416, -19), (898, 336, -16), (924, 288, -9), (1003, 251, -3)], [(1003, 251, -3), (934, 178, -3), (846, 122, -2)])
    M = ([(872, 158, -5), (800, 238, -4), (742, 318, -3.5), (712, 400, -3), (694, 494, -3)], [(694, 494, -3), (702, 512, -4), (708, 540, -5)], [(708, 540, -5), (724, 522, -10), (760, 482, -17), (831, 411, -21), (889, 334, -18), (916, 282, -11), (985, 247, -5)], [(985, 247, -5), (932, 194, -4), (872, 158, -5)])
    H = ([(866, 244, -17), (822, 290, -18), (780, 350, -19), (752, 410, -19), (738, 462, -17)], [(738, 462, -17), (744, 470, -17), (752, 472, -18)], [(752, 472, -18), (776, 456, -20), (826, 405, -23), (884, 332, -21), (908, 284, -18)], [(908, 284, -18), (888, 262, -17), (866, 244, -17)])
    for k in range(5):
        blade(rs, lambda r: Lf(r) + st, Rr, top, .010, 'Rim', .0016, .0010, cols=(.10, .22, .34, .46, .56, .66, .74, .82, .88, .94), k0=st * k, wm='RimBlack'); concha(O, M, H, y, 'RimDark', st * k)
    turn([(.031, y(.03) - .0005), (.036, y(.036) - .0005), (.0375, y(.037) - .0019), (.0425, y(.0425) - .0020), (.0560, y(.056) - .0050)], 'RimDark', 80); cap(.0305, y(.03) + .0035, 'RimBlack', 'Prata')
def aero21():
    """tampão de 2021–2023 (plano): cinco pás lisas, um friso escuro junto à beira direita e aberturas ao fundo de uma cavidade"""
    ri = .2505; tyre(ri); barrel(ri); lip(ri); travao(False); y = lambda r: HW - .0130 - .008 * max(0, 1 - r / .22) ** 1.4; st = 72
    Rr = beira((636, 477), (660, 485), (690, 480), (800, 441), (930, 394), (1066, 342)); Lf = beira((634, 477), (616, 461), (611, 440), (626, 385), (642, 310), (655, 240), (665, 182), (694, 138), (730, 91)); rs = [.0585, .060, .063, .067, .073, .083, .098, .118, .140, .162, .180, .1935, .204, .216, .227, .236, .2425]
    fim = lambda r: min(1, max(0, (.2445 - r) / .045)) * min(1, max(0, (r - .058) / .022))
    larg = lambda r: .30 if r > .13 else .30 + (.13 - r) * 3
    top = lambda r, u: y(r) - .0095 * fim(r) * max(0, (u - 1 + larg(r)) / larg(r)) ** 2.2 - .0022 * max(0, (r - .230) / .0125) ** 2
    O = ([(488, 74, -2.6), (498, 300, -2.4), (505, 468, -2.4), (535, 519, -2.4)], [(535, 519, -2.4), (600, 497, -2.4), (662, 518, -2.4)], [(662, 518, -2.4), (636, 478, -2.6), (621, 440, -5), (636, 385, -10), (652, 310, -13), (665, 240, -13), (675, 186, -11), (746, 82, -4)], [(746, 82, -4), (619, 62, -4), (488, 74, -2.6)])
    M = ([(521, 96, -3.4), (526, 300, -3.0), (533, 430, -3.0), (532, 464, -3.0), (541, 478, -3.0)], [(541, 478, -3.0), (572, 468, -3.4), (609, 464, -4)], [(609, 464, -4), (612, 440, -7), (626, 385, -12), (642, 310, -15), (655, 240, -15), (666, 184, -13), (722, 100, -5)], [(722, 100, -5), (620, 88, -4), (521, 96, -3.4)])
    H = ([(553, 192, -20), (552, 290, -21), (555, 382, -20), (558, 398, -19)], [(558, 398, -19), (580, 406, -18), (604, 404, -18)], [(604, 404, -18), (620, 372, -19), (636, 300, -20), (654, 200, -19)], [(654, 200, -19), (604, 188, -18), (553, 192, -20)])
    for k in range(5):
        blade(rs, Lf, Rr, top, .010, 'Rim', .0018, .0012, cols=(.15, .3, .45, .58, .68, .76, .83, .89, .945), k0=st * k, wm='RimBlack')
        concha(O, M, H, y, 'RimBlack', st * k)
    turn([(.0275, y(.03) - .002), (.040, y(.04) - .0022), (.0455, y(.0455) - .0024), (.0640, y(.064) - .0060)], 'RimBlack', 80); cap(.0285, y(.03) + .0025, 'RimDark', 'Prata')
def aerobare():
    """a jante por baixo dos tampões: dez raios em cinco pares, que alargam para o cubo e se juntam num Y arredondado; uma peça só, com
    flancos inclinados e a copa funda. Medida numa fotografia de frente (centro 602, 594; aro de fora a 555 píxeis; eixo de cada par a 82°)"""
    from surf import polygonize, project, grad
    ri = .2505; tyre(ri); barrel(ri); travao(False); px, eixo = ri / 555, math.radians(82); Y = lambda r: HW - .0125 - .021 * np.maximum(0, 1 - r / .225) ** 1.15
    turn([(ri + .001, HW - .022), (ri - .0005, HW - .010), (ri - .004, HW - .0085), (ri - .0080, HW - .0110), (ri - .0092, HW - .0190)], 'Rim', 112)
    liga = lambda a, b, k: np.minimum(a, b) - np.maximum(k - np.abs(a - b), 0) ** 2 / (4 * k)
    def D(Q):
        x, y, z = Q.T; r = np.hypot(x, z); a = np.arctan2(z, -x) - eixo; w = 2 * np.pi / 5; f = a - w * np.round(a / w); t, s = r * np.cos(f), r * np.sin(f); top = Y(r); h = top - y          # h: profundidade abaixo da face
        c = 26 * px + (t - 165 * px) * .411; hw = np.interp(t, [.050, .080, .115, .150, .190, .232], [.0165, .0135, .0108, .0098, .0092, .0088]); co = 1 / math.hypot(1, .411)
        raio = lambda q: liga(np.maximum(np.abs(q - c) * co - hw - .17 * np.maximum(h, 0), .050 - t), 9., .001)                                                                              # flancos a abrir para o fundo
        k = liga(raio(s), raio(-s), .020); esp = np.interp(r, [.05, .23], [.034, .046]); k = np.maximum(k, h - esp)
        g = np.abs(f) - w / 2; tl, sl = r * np.cos(g), r * np.sin(g)                                                                                                                     # assentos dos parafusos, entre os pares
        cubo = np.maximum(r - .0500, h - .045); ab = np.maximum(np.maximum(np.abs(sl) - .0165 - .10 * np.maximum(h, 0), np.abs(tl - .052) - .0215), np.maximum(.0045 - h, h - .045)); k = liga(liga(k, cubo, .012), ab, .006)
        dentro = np.interp(HW - y, [.012, .020, .058, .080], [.2335, .2290, .2080, .2065]); aro = np.maximum(dentro - r, np.maximum(r - .2440, (HW - .078) - y)); k = np.maximum(liga(k, aro, .012), r - .2440)
        tp = top + .0010 * np.minimum(1, r / .2) ; k = -liga(-k, -(y - tp), .0035)                                                                                                       # face, com a aresta quebrada
        for m in range(5): b = eixo + w * (m + .5); q = np.hypot(x + .0560 * math.cos(b), z - .0560 * math.sin(b)); k = np.maximum(k, -np.maximum(q - .0128 - .25 * np.maximum(.012 - h, 0), h - .020))
        return np.maximum(k, -np.maximum(np.maximum(r - .0270, h - .030), -.05 - y))
    M = polygonize(D, (-.248, HW - .082, -.248), (.248, HW - .004, .248), .0026); V = project(D, M.V, 3); me = bpy.data.meshes.new('j'); me.from_pydata(V.tolist(), [], np.asarray(M.F).tolist()); o = bpy.data.objects.new('j', me); scn.collection.objects.link(o)
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, 22000 / len(M.F)); bm = bmesh.new(); bm.from_object(o, bpy.context.evaluated_depsgraph_get()); bpy.data.objects.remove(o); bm.normal_update()
    q = finish(bm, 'Rim', 'Rim', merge=False); P_ = np.array([v.co for v in q.data.vertices]); N = grad(D, P_); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    if sum(p.normal.dot(Vector(N[p.vertices[0]])) for p in q.data.polygons) < 0: q.data.flip_normals()
    for e in q.data.edges: e.use_edge_sharp = False
    q.data.normals_split_custom_set_from_vertices(N.tolist())
    for m in range(5): c = P(.0560, 82 + 36 + 72 * m, 0); yb = float(Y(.056)); lathe([(0, yb - .0075), (.0080, yb - .0075), (.0100, yb - .0095), (.0100, yb - .022)], c.x, 0, c.z, 1, 'RimEdge', 'RimEdge', 6)
    turn([(.0275, float(Y(.03)) - .006), (.0275, float(Y(.03)) - .035)], 'RimBlack', 40); cap(.0268, float(Y(.03)) + .0005, 'RimDark', 'Prata')
    v = P(.2130, -90, 0); lathe([(0, 0), (.0042, 0), (.0042, -.030)], v.x, HW - .020, v.z, 1, 'RimBlack', 'RimBlack', 10)
def _turbina(ri, k, red):
    """Sport 19" e Performance 20" até 2020: cinco pares de pás torcidas em V, cubo escuro em estrela"""
    tyre(ri); barrel(ri); travao(red); y = lambda r: HW - .0110 - .024 * max(0, 1 - r / .25) ** 1.3; E = lambda *p: edge(*p, k=k); R0 = ri - .0135
    turn([(ri + .001, HW - .022), (ri - .0005, HW - .010), (ri - .0035, HW - .0085), (ri - .0085, HW - .0100), (ri - .0140, HW - .0175), (ri - .0240, HW - .0240), (ri - .0270, HW - .060)], 'RimFace', 120)
    aL, aR = E((452, 392), (455, 385), (425, 300), (385, 228), (345, 155), (338, 143)), E((488, 392), (480, 385), (455, 320), (430, 200), (410, 105)); bL, bR = E((480, 392), (490, 385), (525, 330), (545, 250), (558, 130), (560, 118)), E((505, 392), (512, 385), (560, 320), (600, 230), (650, 125))
    rs = [.0600, .068, .080, .100, .130, .165, .200, .225, R0]; lo = lambda r: .0135 * min(1, max(0, (r - .07) / .10))
    for i in range(5):
        k0 = 72 * i
        blade(rs, aL, aR, lambda r, u: y(r) - lo(r) * (max(0, (u - .30) / .70) ** 1.1) - .0025 * (1 - u) * (u < .3), .030, 'RimFace', .0022, .0014, cols=(.14, .30, .5, .7, .86), k0=k0, wm='RimEdge')         # a beira direita fica alta, a esquerda mergulha
        blade(rs, bL, bR, lambda r, u: y(r) - lo(r) * (max(0, (u - .45) / .55) ** 1.1), .030, 'RimFace', .0022, .0014, cols=(.15, .30, .45, .62, .82), k0=k0, wm='RimEdge')
        blade([.0465, .050, .0545, .0590, .0640, .0690], lambda r: float(np.interp(r, [.0465, .050, .0545, .059], [97, 103, 106.5, 106])) if r < .06 else aL(r), lambda r: float(np.interp(r, [.0465, .050, .0545, .059], [87, 79, 71, 67.5])) if r < .06 else bR(r), lambda r, u: y(r) - .0002 - .0012 * (r > .066), .026, 'RimFace', .0022, .0012, cols=(.15, .35, .5, .65, .85), k0=k0, wm='RimEdge')
        blade([.026, .045, .065, .080, .087], lambda r: 54 + float(np.interp(r, [.03, .055, .080, .087], [36, 24, 17, 13])), lambda r: 54 - float(np.interp(r, [.03, .055, .080, .087], [36, 24, 17, 13])), lambda r, u: y(r) - .012 - .004 * (r > .08), .024, 'RimDark', .003, .002, k0=k0)
    turn([(.026, y(.03) - .006), (.0340, y(.03) - .005), (.0365, y(.03) - .012)], 'RimDark', 40); cap(.0300, y(.03) - .002, 'RimBlack', 'Prata'); v = P(ri - .034, 263, 0); lathe([(0, 0), (.0050, 0), (.0050, -.014)], v.x, HW - .016, v.z, 1, 'RimDark', 'RimDark', 12)
def sport(): _turbina(.2640, 1., False)
def perf(): _turbina(.2765, 1.047, True)
def sport21():
    """Sport 19" de 2021–2023: dez pás facetadas que se prolongam num aro largo"""
    ri = .2640; tyre(ri); barrel(ri); travao(False); c = (472, 472); E = lambda *p: edge(*p, c=c); y = lambda r: HW - .0105 - .024 * max(0, 1 - r / .24) ** 1.3
    turn([(ri + .001, HW - .022), (ri - .0005, HW - .010), (ri - .0035, HW - .0085), (.246, HW - .0094), (.2165, HW - .0135), (.2140, HW - .0170), (.2140, HW - .055)], 'RimFace', 120)
    aL, aR = E((442, 392), (440, 380), (410, 280), (372, 175), (355, 118)), E((470, 398), (462, 385), (455, 300), (440, 180), (432, 98)); bL, bR = E((474, 396), (482, 385), (510, 330), (540, 230), (565, 112)), E((498, 388), (545, 345), (600, 250), (655, 150))
    rs = [.0600, .070, .090, .115, .145, .180, .2050, .2200, .2350, .2520]; ar = lambda r: HW + float(np.interp(r, [.2165, .246, .2605], [-.0135, -.0094, -.0087])); y0 = y; y = lambda r: max(y0(r), ar(r) + .0030 * max(0, .2505 - r) / .034 - .0002) if r > .2165 else y0(r) + (max(y0(.2165), ar(.2165) + .0028) - y0(.2165)) * max(0, (r - .12) / .0965); rel = lambda r: 0
    for i in range(5):
        k0 = 72 * i
        blade(rs, aL, aR, lambda r, u: y(r) + rel(r) - (.0075 * max(0, (u - .25) / .75) ** 1.2 + .003 * max(0, .25 - u) * 4) * min(1, max(0, .2505 - r) / .06), .030, 'RimFace', .0020, .0008, cols=(.15, .28, .5, .75), k0=k0, wm='RimEdge')
        blade(rs, bL, bR, lambda r, u: y(r) + rel(r) - .0085 * max(0, (.78 - u) / .78) ** 1.3 * min(1, max(0, .2505 - r) / .06), .030, 'RimFace', .0020, .0008, cols=(.2, .45, .66, .80), k0=k0, wm='RimEdge')
        blade([.0465, .050, .0545, .0590, .0650, .0700], lambda r: float(np.interp(r, [.0465, .050, .0545, .059], [98, 105, 111, 111.5])) if r < .06 else aL(r), lambda r: float(np.interp(r, [.0465, .050, .0545, .059], [90, 82, 76, 73])) if r < .06 else bR(r), lambda r, u: y(r) - .0002 - .0012 * (r > .066), .026, 'RimFace', .0022, .0012, cols=(.15, .35, .5, .65, .85), k0=k0, wm='RimEdge')
        blade([.026, .045, .065, .083, .090], lambda r: 54 + float(np.interp(r, [.03, .055, .083, .090], [36, 26, 20, 16])), lambda r: 54 - float(np.interp(r, [.03, .055, .083, .090], [36, 26, 20, 16])), lambda r, u: y(r) - .010 - .005 * (r > .085), .024, 'RimDark', .003, .002, k0=k0)
    turn([(.026, y(.03) - .003), (.0300, y(.03) - .003), (.036, y(.03) - .010)], 'RimDark', 40); cap(.0285, y(.03) - .0005, 'RimDark', 'Prata')
def uber():
    """Überturbine 20" (Performance, 2021–2023): onze pás curvas e cubo de roda dentada"""
    ri = .2765; tyre(ri); barrel(ri); travao(True); n = 11; st = 360 / n; c = (471, 473); y = lambda r: HW - .0105 - .020 * max(0, 1 - r / .26) ** 1.5
    turn([(ri + .001, HW - .022), (ri - .0005, HW - .010), (ri - .0035, HW - .0082), (.2610, HW - .0098), (.2590, HW - .0104)], 'Rim', 132); turn([(.2615, HW - .0100), (.236, HW - .0190), (.214, HW - .0300), (.2125, HW - .060)], 'RimDark', 110)
    R0 = edge((400, 85), (408, 130), (420, 180), (440, 260), (458, 330), (466, 345), c=c); L0 = edge((345, 97), (326, 112), (320, 130), (328, 210), (360, 285), (405, 350), (414, 356), c=c)
    rs = [.0765, .083, .092, .108, .130, .155, .180, .205, .228, .246, .2560, .2640]
    for i in range(n):                                                                                       # a pá vai da beira esquerda de uma abertura à beira direita da seguinte
        a = lambda r: L0(min(r, .2545)) - (max(0, r - .2475) / .0140) ** 2 * 11 + (max(0, .086 - r) / .0095) ** 2 * -9; b = lambda r: R0(min(r, .267)) + st + (max(0, .086 - r) / .0095) ** 2 * 9
        blade(rs, b, a, lambda r, u: y(r) - .0100 * max(0, (u - .45) / .55) ** 1.5 * math.sin(math.pi * min(1, max(0, (r - .07) / .19))) ** .7, .026, 'Rim', .0022, .0016, cols=(.18, .4, .6, .78, .9), k0=st * i, wm='RimDark')
    z = y(.075); turn([(.0660, z - .010), (.0690, z + .0008), (.0785, z + .0008), (.0820, z - .006), (.0820, z - .030)], 'Rim', 66)
    turn([(0, z + .0035), (.0270, z + .0035), (.0290, z + .0015), (.0410, z + .0015), (.0425, z), (.0640, z - .001), (.0655, z - .003), (.0655, z - .012)], 'Rim', 66)
    for i in range(14): blade([.0480, .0530, .0615], lambda r: 5 + .22 / r, lambda r: 5 - .22 / r, lambda r, u: z + .0004, .003, 'RimBlack', .0004, .0002, cols=(.5,), k0=360 / 14 * i)
    W.emblem(lambda u, v: (Vector((-u, z + .0035, v)), Vector((0, 1, 0))), .036, 'RimEdge', .0011)
aero21.id, sport21.id = 'aerob', 'sportb'          # no nome do conjunto só cabem letras
SETS = (aero, aero21, aerobare, sport, sport21, perf, uber)
