"""Model 3 (2024+) desenhado de raiz (sem modelos de terceiros).

Medidas da Tesla: distância entre eixos 2875 mm, comprimento 4720 mm, altura 1441 mm, pneus 235/45R18. A carroçaria é uma superfície
matemática (model3_body.py) recortada pelas linhas medidas em fotografias do carro (model3_lines.py, model3_skin.py); aqui ficam os
espelhos, as rodas (tampas Prismata de 18") e o interior. As fotografias serviram só para medir; nada delas está no modelo.

Uso:  python models/tools/model3.py <saida.glb>
Depois: node models/tools/m3-prep.mjs <saida.glb> src/model3.glb "Tesla Model 3 (2024+)"

Eixos no Blender: +X = frente, +Y = esquerda, Z para cima. Peças da pintura com nome "Paint_<zona>": o cartão lê a zona pelo nome.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from kit import *
import kit, model3_skin
from surf import spline
from model3_body import Ys, YG, ZC
OUT = os.path.abspath(sys.argv[1])

for a in (('Paint', '#e8eaec', .3), ('Cladding', '#19191b', .55), ('Plastic', '#64686d', .60, 0, 1, True), ('Gap', '#141415', .9, 0, 1, True), ('Lens', '#c8ccd2', .03, 0, .10, True), ('Clear', '#d5d8dc', .15), ('Reflector', '#33363b', .30, .6, 1, True), ('Emblem', '#8b8e94', .25, .85), ('Gloss', '#060607', .12, 0, 1, True), ('Lamp', '#101114', .12, 0, 1, True), ('Under', '#0b0b0c', .9, 0, 1, True), ('Glass', '#0a0d0f', .04, 0, .30, True), ('GlassRoof', '#050607', .05, 0, .88, True),
          ('Tyre', '#2b2b2d', .72), ('Rim', '#4c4e52', .46, .25, 1, True), ('RimDark', '#34363a', .5, .2, 1, True), ('RimBlack', '#1c1d1f', .34, 0, 1, True), ('RimBarrel', '#1b1c1e', .8, .1, 1, True), ('RimFace', '#d3d6da', .30, .75), ('RimEdge', '#8d9096', .34, .55), ('Disc', '#a3a6aa', .42, .6), ('Caliper', '#c4141c', .3), ('CaliperGrey', '#a4a7ab', .4, .4), ('Chrome', '#c4c6c8', .2, 1), ('HeadLight', '#e6eaf4', .18), ('TailLight', '#b3121a', .14), ('RedLens', '#7d0b10', .15), ('Seats', '#d8d5ce', .55), ('SeatsInsert', '#c9c6bf', .85),
          ('interior', '#1f2022', .75, 0, 1, True), ('InteriorDecor', '#3a3b3e', .8), ('Yoke', '#161719', .5), ('Ambient', '#26272a', .4), ('Tampa', '#8b8d92', .40, .55, 1, True), ('Painel', '#d8d5ce', .6, 0, 1, True), ('Apoio', '#605e5d', .55, 0, 1, True), ('Tecido', '#aaa6a2', .95), ('Screen', '#07080a', .12), ('Strip', '#c9ccd0', .35)): mat(*a)
MATS['Piping'] = MATS['Seats']

# ---------------------------------------------------------------- chapa, vidros e luzes
SKIN = []
for (n, m), (V, T, N) in model3_skin.build().items():
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); T = T[np.linalg.norm(f, axis=1) > 1e-11]; f = f[np.linalg.norm(f, axis=1) > 1e-11]
    z = np.linalg.norm(N, axis=1) < .5                                               # peças sem normais (forros): as da face
    if z.any(): k = np.zeros_like(N); f_ = f / np.linalg.norm(f, axis=1, keepdims=True); [np.add.at(k, T[:, i], f_) for i in range(3)]; N = np.where(z[:, None], k, N)
    N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); me = bpy.data.meshes.new(n); me.from_pydata(V.tolist(), [], T.tolist()); me.update(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.normals_split_custom_set_from_vertices(N.tolist())
    me.materials.append(MATS[m]); o = bpy.data.objects.new(n, me); scn.collection.objects.link(o); SKIN.append(o)

# ---------------------------------------------------------------- espelhos: caixa pintada, espelho atrás, pé preto
PM = spline([(0, 0), (0, .050), (.001, .092), (.012, .109), (.040, .114), (.075, .106), (.108, .084), (.134, .051), (.151, .020), (.157, 0)], 4, corners=(0,))      # perfil em cunha, da traseira (0) para a frente
for s in (1, -1):
    R = []
    for k in range(25):
        t = k / 24; y = .866 + .179 * (t - .10 * math.sin(2 * math.pi * t) / (2 * math.pi) * 3); u = (y - .866) / .179; e = max(0, 1 - ((abs(u - .42) / (.42 if u < .42 else .58)) ** 3.2)) ** (1 / 2.4); sx, sz = .42 + .58 * e, .22 + .78 * e
        R.append([(.600 + .010 * (1 - e) + x * sx - .016 * u * (x > .02), s * y, .938 + z * sz) for x, z in PM])
    loft(R, 'Paint_body', 'Paint', ang=50)                                                   # da carroçaria e não da porta: com a porta aberta não fica laranja (Diogo, 23/12/2026)
    B = [(.795, .690, .815, .894, .913), (.835, .640, .792, .912, .930), (.880, .603, .768, .9225, .9385), (.950, .601, .760, .9250, .9385), (1.010, .604, .744, .9275, .9385), (1.036, .614, .715, .9315, .9380)]     # base preta, do pé até à ponta
    loft([[(a, s * y, z0 + .004), (a + .004, s * y, z0), (b - .010, s * y, z0), (b, s * y, z0 + .006), (b - .002, s * y, z1), (a, s * y, z1)] for y, a, b, z0, z1 in B], 'Gloss', 'Gloss', ang=50)
    g = [(.880, .944, 1.000), (.896, .942, 1.029), (.930, .942, 1.044), (.968, .942, 1.043), (1.000, .943, 1.030), (1.022, .946, 1.005)]
    for x, d, m in ((.5990, 0, 'Gloss'), (.5975, .006, 'Chrome')): pts = [(x, s * y, a + d) for y, a, b in g] + [(x, s * y, b - d) for y, a, b in g[::-1]]; solid(pts, [list(range(12))[::-s]], m, m)

# ---------------------------------------------------------------- rodas: quatro conjuntos (model3_wheels.py), o cartão mostra o escolhido
WB, TR = 1.4375, .334
import model3_wheels as W
WHEELS = W.build()

# ---------------------------------------------------------------- símbolo no capô e letras atrás
from surf import project
from model3_body import F
from model3_skin import nrm
def onskin(x, y, z): p = project(F, np.array([[x, y, z]], float), 6); return Vector(p[0]), Vector(nrm(p)[0])
def hood(u, v): return onskin(2.176 - v * .80, u * -1, .650 + v * .60)
# difusor: moldura em arco e lábio ondulado, ao longo das linhas medidas
from surf import spline
from model3_body import DB, DQ, LZ, FR
import model3_lines as K
def path(P, n):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); return np.stack([np.interp(t, d, P[:, i]) for i in range(3)], 1)
Q_ = spline([(-2.055, .735, .176), (-2.1464, .7021, .2084), (-2.1819, .694, .2335), (-2.2129, .6805, .2677), (-2.239, .6611, .3077), (-2.264, .6402, .3442), (-2.2864, .616, .3738), (-2.3077, .5795, .3928), (-2.3337, .5162, .4041), (-2.3677, .3959, .4081), (-2.4011, .1549, .4098), (-2.408, 0, .4105)], 8)
Q_ = path(project(F, Q_, 6), 64); Q_ = np.concatenate([Q_, Q_[-2::-1] * [1, -1, 1]]); N_ = nrm(Q_); T_ = np.gradient(Q_, axis=0); I_ = np.cross(N_, T_); I_ /= np.linalg.norm(I_, axis=1, keepdims=True); I_ *= np.sign(-I_[len(I_) // 2, 2])
rows = []
for a_, h_ in ((0, -.006), (0, .003), (.0035, .0062), (.0060, .0066), (FR - .004, .0052), (FR, .0020), (FR + .001, -.032)): p = Q_ + I_ * a_; p = project(F, p, 4) if a_ else p; rows.append([Vector(v) for v in p + nrm(p) * h_])
sheet(rows, 'Plastic', 'Plastic', (-1, 0, .1), 0, 0)
yl = np.linspace(-.672, .672, 97); Sx = project(F, np.stack([np.full_like(yl, -2.30), yl, LZ(np.abs(yl))], 1), 10); Sx = np.array([project(F, np.array([[p[0], y, z]]), 6)[0] for p, y, z in zip(Sx, yl, LZ(np.abs(yl)))]); Nh = nrm(Sx) * [1, 1, 0]; Nh /= np.linalg.norm(Nh, axis=1, keepdims=True)
fd = np.minimum(1, (.672 - np.abs(yl)) / .10)[:, None] * .7 + .3                                            # o lábio morre contra a moldura
rows = [[Vector(v) for v in Sx + Nh * (o if o < 0 else o * fd) + [0, 0, z]] for o, z in ((-.034, .0075), (-.022, .0045), (-.004, .0005), (.008, -.0035), (.0125, -.0075), (.0135, -.0125), (.0120, -.0185), (.0060, -.0225), (-.030, -.0260), (-.085, -.0230))]
sheet(rows, 'Plastic', 'Plastic', (-1, 0, .4), 0, 0)
W.emblem(hood, .074, 'Emblem', .0022, 14)
from lettering import glyphs
for k, ch in enumerate('TESLA'):
    yc, h, w = .236 - .118 * k, .0205, .0265
    for g in glyphs(.17)[ch]:
        q = [(g[1], g[2]), (g[3], g[2]), (g[3], g[4]), (g[1], g[4])] if g[0] == 'r' else list(g[1:]); lo, up = [], []
        for u, v in q: p, n = onskin(-2.31, yc + (.5 - u) * w, .894 + v * h); lo.append(tuple(p - n * .001)); up.append(tuple(p + n * .0022))
        solid(up + lo, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)], 'Emblem', 'Emblem')

# ---------------------------------------------------------------- fundo do carro
FL = .235
box(-1.02, 1.02, -.84, .84, .150, .19, 'Under', 'Under'); box(-2.12, 2.10, -.55, .55, .185, .22, 'Under', 'Under')
for s in (1, -1): box(-2.10, -1.80, *sorted((s * .50, s * .66)), .19, .21, 'Under', 'Under')
box(-2.24, -2.20, -.60, .60, .175, .33, 'Under', 'Under'); box(2.08, 2.12, -.52, .52, .20, .33, 'Under', 'Under')

# ---------------------------------------------------------------- interior
def wall(x, z): return float(Ys(np.array([x]), np.array([max(z, .46)]))[0]) - .060
BX, BZ = zip(*sorted([(-1.70, 1.150), (-1.604, 1.119), (-1.534, 1.086), (-1.443, 1.058), (-1.305, 1.030), (-1.185, 1.010), (-1.018, .991), (-.60, .966), (-.292, .950), (.10, .925), (.45, .902), (.75, .884), (.873, .878), (1.0, .874)]))      # linha de baixo dos vidros
XSI = (-1.12, -1.0, -.7, -.45, -.29, .1, .5, .70, .80, .88, .98)
def zw(x): return .925 - .04 * x if x > -.3 else .938 + .058 * (-.3 - x)
sheet([[Vector((x, y, FL)) for y in (-.84, 0, .84)] for x in (1.0, -.55)], 'interior', 'interior', (0, 0, 1), 0, 0)
for s in (1, -1): sheet([[Vector((x, s * y, z)) for y, z in ((.80, .185), (.80, FL), (wall(x, FL) + .004, FL))] for x in (1.02, *XSI[::-1], -1.16)], 'interior', 'interior', (0, 0, 1), 0, 0)      # soleira: fecha a fresta entre o chão e as portas
for s in (1, -1):                                                                         # e o que ainda deixava ver a rua: aos lados dos pés, atrás dos bancos e junto às cavas de trás
    sheet([[Vector((x, s * y, z)) for x, y in ((1.015, .55), (1.015, wall(1.0, z) + .015), (.970, wall(.97, z) + .004))] for z in (.185, .30, .46, .62, .80)], 'interior', 'interior', (-1, 0, 0), 0, 0)
    sheet([[Vector((-1.585, s * y, z)) for y in (0, .4, .68 if z < .74 else min(.80, wall(-1.585, z) + .03) - (.055 if z > .9 else .02 if z > .8 else 0))] for z in (.185, .46, .735, .745, .86, .975)], 'interior', 'interior', (1, 0, 0), 0, 0)
    sheet([[Vector((x, s * y, .1905)) for y in (.50, .69)] for x in (-1.0, -1.3, -1.59)], 'interior', 'interior', (0, 0, 1), 0, 0)
dl = lambda x: float(np.interp(x, [.50, .70, .88], [.021, .028, .033]))                    # quanto a linha sai da porta: mais à frente, onde o painel engrossa
def braco(xa, xb, s, z0, front, mat):
    """apoio de braço: almofada corrida que sobe e afina até ao puxador (z0: altura do meio)"""
    X = lambda f: lerp(xa, xb, f); SEC = []
    for f, dz, h, o0, o1 in ((.015, 0, .030, .010, .050), (.04, 0, .038, .006, .066), (.20, 0, .040, .004, .072), (.45, .001, .040, .004, .074), (.58, .005, .038, .008, .076), (.68, .019, .033, .018, .076), (.77, .045, .028, .030, .074), (.85, .075, .024, .034, .070), (.91, .098, .021, .026, .060), (.945, .110, .017, .010, .044), (.96, .114, .012, .006, .034)):
        z = z0 + dz; y0 = wall(X(f), z); c, r = (o0 + o1) / 2, (o1 - o0) / 2; SEC.append([(X(f) - .10 * h * math.sin(t), s * (y0 - c - r * math.copysign(abs(math.cos(t)) ** .55, math.cos(t))), z + h * math.copysign(abs(math.sin(t)) ** .55, math.sin(t))) for t in [2 * math.pi * k / 20 for k in range(20)]])
    loft(SEC, mat, mat, ss=1)
    fa, fb = (.50, .63) if front else (.56, .63); y0 = wall(X(fa), z0 + .04); solid([(X(f), s * (y0 - o), z0 + z) for z in (.0395, .0465) for f, o in ((fa, .018), (fb, .030), (fb, .062), (fa, .062))], [[0, 1, 2, 3], [7, 6, 5, 4]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)], 'Gloss', 'Gloss', .002)          # botões dos vidros
LX = .880                                                                                  # onde acaba a linha de luz da porta e começa a do tablier
for s in (1, -1):                                                                         # portas: painel escuro, tecido a meio, friso claro, apoio de braço
    up = lambda x: float(np.interp(x, BX, BZ)); iny = lambda x, z, d: s * (float(YG(np.array([x]), np.array([z]))[0]) - d)                          # cimo do painel: até ao friso do vidro
    sheet([[Vector((x, s * wall(x, z), z)) for x in XSI] for z in (FL, .46, .66)] + [[Vector((x, s * (wall(x, .86) - .006), .86)) for x in XSI], [Vector((x, s * (wall(x, .90) - .012), zw(x) - (.012 if x > -.5 else .035))) for x in XSI], [Vector((x, iny(x, up(x), .040), up(x) - .006)) for x in XSI], [Vector((x, iny(x, up(x) + .012, .028), up(x) + .012)) for x in XSI]], 'interior', 'interior', (0, -s, 0), 0, 0)
    XQ = (-1.16, -1.26, -1.38, -1.50, -1.58)                                             # canto atrás da porta: fecha contra o painel dela, forra a cava e abre para o friso do vidro de trás
    low = lambda z: [Vector((-1.09, s * (wall(-1.09, z) + .004), z)), Vector((-1.12, s * .652, z))] + [Vector((x, s * .652, z)) for x in XQ]
    mid = lambda z, d: [Vector((-1.09, s * (wall(-1.09, z) + .004), z)), Vector((-1.12, s * (wall(-1.12, z) - d), z))] + [Vector((x, s * (min(.80, wall(x, z)) - d), z)) for x in XQ]
    top = lambda e, d: [Vector((x, iny(x, up(x), d), up(x) + e)) if x > -1.62 else Vector((x, s * (.80 - .35 * (-1.6 - x) - d), up(-1.62) + e - .5 * (-1.62 - x))) for x in (-1.09, -1.12, *XQ)]
    sheet([low(FL), low(.55), low(.74), mid(.80, .06), mid(.88, .01), top(-.03, .046), top(.004, .028)], 'interior', 'interior', (0, -s, 0), 0, 0)
    for xa, xb, front in ((-.16, .80, True), (-1.02, -.36, False)):
        xs = [lerp(xa, xb, k / 6) for k in range(7)]; w = lambda x, z, d: Vector((x, s * (wall(x, z) - d), z))
        # painel do meio: branco com o interior branco (fotografia do configurador), do friso ao apoio de braço, cortado na diagonal à frente e com o
        # rebaixo em arco por trás do puxador; apoio de braço, cimo e bolsa escuros (Diogo, 26/12/2026)
        X = lambda f: lerp(xa, xb, f); it = lambda f, *q: float(np.interp(f, *zip(*q))); zb = lambda f: it(f, (0, .590), (.70, .590), (1.0, .852)); ff = [k / 40 for k in range(41)]
        def rec(f, z): a = min(1, max(0, (f - .46) / .42)); zc = .600 + .175 * math.sin(a * math.pi / 2); t = min(1, max(0, (zc - z) / .030)); return .0090 * t * t * (3 - 2 * t) * min(1, max(0, (f - .44) / .06))
        sheet([[w(X(f), lerp(.8685, zb(f), v), it(v, (0, .012), (.04, .021), (.3, .027), (1, .024)) - rec(f, lerp(.8685, zb(f), v))) for f in ff] for v in (0, .02, .04, .10, .18, .26, .34, .42, .50, .58, .66, .74, .82, .90, 1)], 'Painel', 'Painel', (0, -s, 0), .006, 0)
        xs = [X(f) for f in (0, .06, .12)]; sheet([[w(x, .8775, .0215) for x in xs], [w(x, .8705, .0215) for x in xs]], 'Strip', 'Strip', (0, -s, 0), .008, .001)          # ponta prateada do friso, antes da linha de luz
        xl = [lerp(X(.125), LX if front else xb, k / 12) for k in range(13)]; sheet([[w(x, .8765, dl(x)) for x in xl], [w(x, .8715, dl(x)) for x in xl]], 'Ambient', 'Ambient', (0, -s, 0), .008, 0)
        braco(xa, xb, s, .585, front, 'Apoio')

# ---- bancos: a mesma construção dos do Cybertruck (secções que mudam ao longo de uma linha), com as proporções do Model 3 (2024+)
def pad3(*a, **k): return pad(*a, piping=False, **k)
def head3(P, tilt, y, secs, e=.55):
    """encosto de cabeça liso: secções (altura, meia largura, meia espessura, avanço) de cantos redondos, alisadas"""
    c, s = math.cos(tilt), math.sin(tilt); R = []
    for h, w, d, f in secs:
        r = []
        for k in range(16): a = 2 * math.pi * k / 16; u, v = math.cos(a), math.sin(a); X = f + d * math.copysign(abs(u) ** e, u); r.append((P[0] + X * c - h * s, y + w * math.copysign(abs(v) ** e, v), P[1] + h * c + X * s))
        R.append(r)
    loft(R, 'Seats', 'Seats', ss=1)
def front_seat(x, y):
    z0 = .305
    pad3([(0, .250, .016, .140, .040, .180, .020, -.02), (.25, .262, .016, .160, .044, .176, .032, -.01), (.55, .264, .016, .168, .046, .172, .026, -.01), (.78, .260, .016, .166, .042, .180, .010, -.01), (.90, .254, .016, .150, .040, .180, .004, -.02), (.965, .248, .016, .125, .038, .178, .001, -.035), (1, .240, .016, .095, .036, .172, 0, -.05)],
         flat(x - .03, x + .53, z0), y, seams=(.42, .74), n=15)
    pad3([(0, .236, .018, .058, .050, .150, .032, .095), (.12, .256, .019, .076, .054, .150, .046, .11), (.32, .268, .020, .080, .056, .140, .050, .108), (.52, .254, .019, .068, .054, .110, .040, .100), (.68, .228, .018, .055, .050, .085, .026, .090), (.80, .200, .017, .045, .046, .080, .010, .082), (.90, .172, .016, .036, .040, .078, .003, .074), (.96, .150, .015, .027, .036, .072, .001, .066), (1, .130, .013, .012, .030, .064, 0, .052)],
         spine([(0, x - .06, z0 + .10), (.40, x - .13, z0 + .35), (.75, x - .19, z0 + .565), (1, x - .222, z0 + .70)]), y, seams=(.66,), n=17)
    # encosto de cabeça alto e facetado, encostado ao banco (fotografia do interior)
    head3((x - .222, z0 + .655), math.radians(6), y, [(-.02, .085, .022, 0), (-.012, .112, .036, 0), (.03, .130, .050, .002), (.09, .134, .056, .006), (.15, .124, .053, .008), (.205, .106, .046, .006), (.242, .088, .036, .002), (.258, .070, .022, -.002), (.262, .035, .010, -.002)])
    box(x + .0, x + .44, y - .19, y + .19, FL, z0 + .05, 'interior', 'interior', .015)
    so = 1 if y > 0 else -1
    prism([(x - .03, z0 + .05), (x + .48, z0 + .065), (x + .44, z0 - .045), (x + .01, z0 - .055)], y + so * .226, y + so * .252, 'interior', 'interior', .008)
for y in (.37, -.37): front_seat(-.10, y)

RX, RZ = -.990, .30                                                                         # banco de trás: três lugares, o do meio liso
rear_line = spine([(0, RX + .0, RZ + .10), (.5, RX - .045, RZ + .39), (1, RX - .080, RZ + .640)])
for y in (.405, -.405):
    pad3([(0, .240, .014, .138, .03, .180, .012, -.02), (.30, .247, .014, .160, .03, .186, .024, -.01), (.60, .247, .014, .168, .03, .196, .020, -.01), (.80, .244, .014, .158, .03, .200, .006, -.01), (.91, .240, .014, .142, .03, .196, .002, -.03), (.97, .236, .014, .117, .03, .190, 0, -.045), (1, .230, .014, .090, .03, .184, 0, -.06)], flat(RX - .02, RX + .465, RZ), y, seams=(.36, .70), n=14)
    pad3([(0, .234, .034, .050, .014, .176, .024, .06), (.14, .250, .038, .062, .014, .178, .034, .07), (.50, .252, .038, .058, .016, .160, .030, .075), (.72, .250, .036, .050, .020, .120, .018, .072), (.88, .244, .030, .041, .024, .100, .006, .066), (.96, .234, .026, .031, .024, .096, .001, .058), (1, .216, .022, .016, .022, .090, 0, .044)], rear_line, y, seams=(.62,), n=14)
    head3((RX - .088, RZ + .625), math.radians(3), y, [(-.03, .075, .022, 0), (-.02, .100, .036, 0), (.02, .128, .050, .004), (.07, .138, .054, .006), (.12, .132, .050, .006), (.155, .118, .042, .002), (.172, .100, .026, 0), (.177, .05, .012, 0)])
pad3([(0, .176, .012, .134, .02, .118, .008, -.02), (.30, .180, .012, .154, .02, .118, .018, -.01), (.60, .180, .012, .162, .02, .124, .014, -.01), (.80, .180, .012, .154, .02, .130, .004, -.01), (.91, .177, .012, .140, .02, .130, .002, -.03), (.97, .174, .012, .115, .02, .128, 0, -.045), (1, .170, .012, .090, .02, .124, 0, -.06)], flat(RX - .02, RX + .455, RZ), 0, seams=(.42,), n=14)
slabm = [(0, .168, .008, .036, .060, .070, .002, .06), (.5, .174, .008, .038, .060, .070, .002, .07), (.9, .174, .008, .034, .060, .070, .002, .065), (1, .164, .008, .024, .056, .066, .001, .055)]
pad3(slabm, rear_line, 0, n=10)
head3((RX - .088, RZ + .620), math.radians(3), 0, [(-.03, .06, .022, 0), (-.02, .078, .034, 0), (.02, .096, .046, .004), (.06, .100, .048, .004), (.09, .092, .042, .002), (.105, .076, .026, 0), (.109, .04, .012, 0)])
box(RX - .02, RX + .43, -.64, .64, FL, RZ + .06, 'interior', 'interior', .02)
sheet([[Vector((x, y * k, z - .045 * abs(y) ** 3)) for y in (-1, -.75, -.4, 0, .4, .75, 1)] for x, z, k in ((RX - .10, RZ + .655, .76), (-1.30, .975, .77), (-1.60, .995, .76), (-1.85, 1.012, .70), (-2.02, 1.040, .62), (-2.17, 1.083, .50))], 'interior', 'interior', (0, 0, 1), 0, 0)      # chapeleira, até ao vidro de trás
sheet([[Vector((RX - .10, y, z)) for y in (-.64, .64)] for z in (FL, RZ + .655)], 'interior', 'interior', (1, 0, 0), 0, 0)
sheet([[Vector((x, y, z)) for y in (-.64, .64)] for x, z in ((RX - .02, .35), (RX - .07, .93))], 'interior', 'interior', (1, 0, 0), 0, 0)

# ---- tablier: cimo escuro, prateleira de tecido com friso claro, parte de baixo
def bow(y): return .05 * (y / .78) ** 2                                                     # curva para os lados (abraça os lugares)
YD = [k / 10 for k in range(-8, 9)]
DX = -.070                                                                                 # frente do tablier: medida na fotografia do interior, a ~12 cm do ecrã e ~25 cm do volante (Diogo, 26/12/2026)
def dash(pts, g, m, bevel=.004, d=(-1, 0, .6)): sheet([[Vector((x + DX - bow(y), y * k, z - dp(y) * (z > .83))) for y in YD] for x, z, k in pts], g, m, d, .006, bevel)
YE, ZE = wall(LX, .8740) - dl(LX), .8740; YF = YE * np.sin(np.linspace(-1, 1, 57) * math.pi / 2)          # ponta da linha da porta: a do tablier dobra e acaba nela, só com um risco preto entre as duas (Diogo, 26/12/2026)
dp = lambda y: .026 * (abs(y) / .80) ** 5                                                  # os cantos do tablier descem para não taparem a linha das portas
XS = lambda y: 1.045 - .285 * y * y - (1.045 - .285 * YE * YE - LX - .007) * max(0, (abs(y) - .62) / (YE - .62)) ** 3; ZS = lambda y: .893 - (.893 - ZE) * (abs(y) / YE) ** 2.6             # linha de LED: junto ao para-brisas, a acompanhar-lhe a curva até às portas
def shelf(rows, g, m, d, depth=.006): sheet([[Vector((X(y), y, Z(y))) for y in YF] for X, Z in rows], g, m, d, depth, 0)
capw = lambda y: .018 + .110 * (1 - min(1, max(0, (abs(y) - .60) / .16)))
shelf([(lambda y: .905 + DX - bow(y), lambda y: .879 - dp(y)), (lambda y: .928 + DX - bow(y), lambda y: .8855 - dp(y)), (lambda y: lerp(.928 + DX - bow(y), XS(y), .6), lambda y: min(lerp(.8855, ZS(y) - .005, .6) - .5 * dp(y), ZS(y) - .005)), (lambda y: XS(y) + .001, lambda y: ZS(y) - .005)], 'interior', 'interior', (0, 0, 1))          # prateleira
shelf([(lambda y: XS(y) + .007, lambda y: ZS(y) + .001), (lambda y: XS(y) + .010, lambda y: ZS(y) + .005), (lambda y: XS(y) + capw(y), lambda y: ZS(y) + .003)], 'interior', 'interior', (0, 0, 1))      # remate até ao vidro
def tecto(x, y):
    """altura da chapa ou do vidro por cima do ponto"""
    lo, hi = .70, 1.40
    for _ in range(30): m = (lo + hi) / 2; lo, hi = (m, hi) if F(np.array([[x, y, m]]))[0] < 0 else (lo, m)
    return lo
sheet([[Vector((XS(y) + capw(y) + a, y, z(y))) for y in YF] for a, z in ((-.002, lambda y: ZS(y) - .02), (.002, lambda y: tecto(XS(y) + capw(y) + .002, y) - .005))], 'interior', 'interior', (-1, 0, 0), 0, 0)      # tapa a fresta entre o tablier e o capô
sheet([[Vector((XS(y) + .004, y, z)) for y in YF] for z in (.20, .60, .80)] + [[Vector((XS(y) + .004, y, ZS(y) - .001)) for y in YF]], 'interior', 'interior', (-1, 0, 0), 0, 0)      # parede escondida atrás do tablier
for s in (1, -1): sheet([[Vector((1.015, s * y, .785)) for y in (.74, .78, .82, .86)], [Vector((1.015, s * y, tecto(1.015, y) - .006)) for y in (.74, .78, .82, .86)]], 'interior', 'interior', (-1, 0, 0), 0, 0)
shelf([(lambda y: XS(y) - .003, lambda y: ZS(y) - .003), (lambda y: XS(y) - .001, lambda y: ZS(y) + .003), (lambda y: XS(y) + .008, lambda y: ZS(y) + .0065)], 'Ambient', 'Ambient', (-1, 0, 1), 0)
dash([(.911, .8785, .955), (.898, .874, .955), (.893, .851, .965), (.907, .839, .97)], 'Tecido', 'Tecido', .004)          # faixa de tecido: clara com o interior branco, escura com o preto (Diogo, 26/12/2026)
dash([(.914, .839, 1), (.940, .822, 1), (.930, .800, 1)], 'Gloss', 'Gloss', .002)
dash([(.925, .800, 1), (.870, .792, 1), (.852, .772, 1), (.862, .735, 1), (.930, .690, 1)], 'InteriorDecor', 'InteriorDecor', .004)
dash([(.925, .695, 1), (.955, .60, 1), (.985, .46, 1.03), (1.03, .30, 1.03), (1.035, FL, 1.03)], 'interior', 'interior', .004)
slab((.690, .700), (.742, .932), .368, .012, 0, 'Gloss', 'Gloss', .004); slab((.6825, .707), (.7335, .925), .352, .002, 0, 'Screen', 'Screen', 0)
box(.722, .86, -.042, .042, .755, .795, 'interior', 'interior', .012)

# ---- consola (console.py)
from console import consola
consola(FL, .555, .06, .145, .145, .90, 'interior', 'Tampa', 'InteriorDecor', False)

# ---- volante redondo de três raios, com a coluna
def steer():
    M = Matrix.Translation((.588, .37, .785)) @ Matrix.Rotation(math.radians(22), 4, 'Y'); n = 56; bm = bmesh.new(); rings = []
    for k in range(n):
        a = 2 * math.pi * k / n; p = Vector((0, .178 * math.cos(a), .174 * math.sin(a))); q = Vector((0, p.y, p.z)).normalized()
        rings.append([bm.verts.new(M @ (p + q * .0135 * math.cos(t) + Vector((.0165 * math.sin(t), 0, 0)))) for t in [2 * math.pi * i / 10 for i in range(10)]])
    for k in range(n):
        A, B = rings[k], rings[(k + 1) % n]
        for i in range(10): bm.faces.new((A[i], A[(i + 1) % 10], B[(i + 1) % 10], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); finish(bm, 'Yoke', 'Yoke')
    def plate(poly, x0, x1, g='Yoke', m='Yoke', b=.006):
        k = len(poly); solid([tuple(M @ Vector((x, *p))) for x in (x0, x1) for p in poly], [list(range(k)), list(range(2 * k - 1, k - 1, -1))] + [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)], g, m, b)
    plate([(-.046, -.062), (.046, -.062), (.070, -.02), (.072, .038), (.05, .052), (-.05, .052), (-.072, .038), (-.070, -.02)], -.014, .03)
    for q in (1, -1): plate([(q * .066, -.012), (q * .172, .004), (q * .172, .030), (q * .066, .036)], .002, .018); plate([(q * .078, -.004), (q * .118, .004), (q * .118, .028), (q * .078, .030)], -.003, .004, 'Gloss', 'Gloss', .002)
    plate([(-.026, -.055), (.026, -.055), (.018, -.168), (-.018, -.168)], .004, .018); plate([(-.012, -.075), (.012, -.075), (.009, -.155), (-.009, -.155)], .001, .005, 'Strip', 'Strip', .001)
    C = []                                                                                 # coluna: caixa curta, do volante ao tablier
    for t, w, h, dz in ((.022, .050, .038, 0), (.036, .064, .052, -.004), (.115, .066, .056, -.008), (.150, .056, .046, -.006), (.300, .052, .044, .010)): C.append([tuple(M @ Vector((t, w * math.copysign(abs(math.cos(a)) ** .5, math.cos(a)), dz + h * math.copysign(abs(math.sin(a)) ** .5, math.sin(a))))) for a in [2 * math.pi * k / 24 for k in range(24)]])
    loft(C, 'interior', 'interior', ang=35)
steer()
# espelho de dentro e palas
from model3_body import Zr
gz = lambda x, y: float(Zr(np.array([x]), np.array([y]))[0])                                 # altura do vidro
CAM = [(.245, .046, .054), (.280, .048, .062), (.325, .057, .061), (.375, .072, .048), (.420, .087, .028), (.448, .087, .011), (.462, .066, .001)]        # caixa das câmaras: x, meia largura, altura
cu = (-1, -.97, -.88, -.70, -.40, 0, .40, .70, .88, .97, 1)
sheet([[Vector((x, w * t, gz(x, w * t) - .006 - d * (1 - abs(t) ** 6))) for t in cu] for x, w, d in CAM], 'interior', 'interior', (0, 0, -1), 0, 0)
sheet([[Vector((x, w * t, gz(x, w * t) - .0045)) for t in cu] for x, w, d in CAM], 'Gloss', 'Gloss', (0, 0, 1), 0, 0)
sheet([[Vector((.245, .046 * t, gz(.245, .046 * t) - .006 - k * .054 * (1 - abs(t) ** 6))) for t in cu] for k in (0, 1)], 'interior', 'interior', (-1, 0, 0), 0, 0)
sheet([[Vector((x, w * t, gz(x, w * t) - .0032)) for t in (-1, 0, 1)] for x, w in ((.312, .017), (.358, .029))], 'Lamp', 'Lamp', (0, 0, 1), 0, 0)                                       # janela das câmaras e duas lentes
for yy in (-.012, .012): prism(ngon(.337, yy, .0080, 16, 0), gz(.337, yy) - .012, gz(.337, yy) - .0008, 'Reflector', 'Reflector', axis='z')
rod(Vector((.300, 0, 1.245)), Vector((.345, 0, 1.268)), .030, .024, 'interior', 'interior')
MR = [(-.118, .004), (-.112, .056), (-.104, .064), (.104, .064), (.112, .056), (.118, .004), (.110, -.002), (-.110, -.002)]; mp = lambda y, h, d: (.302 - h * .16 + d, y, 1.196 + h)
for dd, k, m in ((0, 1, 'Gloss'), (-.0012, .95, 'Chrome')): solid([mp(y * k, .031 + (h - .031) * k, dd) for y, h in MR] + [mp(y * k * (.93 if m == 'Gloss' else 1), .031 + (h - .031) * k * (.86 if m == 'Gloss' else 1), .018 if m == 'Gloss' else .0005) for y, h in MR], [list(range(8)), list(range(15, 7, -1))] + [[i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i] for i in range(8)], m, m, .002 if m == 'Gloss' else 0)

# ---------------------------------------------------------------- juntar, normais, exportar
def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name; o.data.name = name; return o
for name, objs in PARTS.items():
    o = join(objs, name if name.startswith('Paint_') else name + '_')
    m = o.modifiers.new('tri', 'TRIANGULATE'); m.keep_custom_normals = True
    if name not in ('Tyre', 'Under', 'Rim'): w = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.mode = 'FACE_AREA'; w.weight = 50; o.modifiers.move(1, 0)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_texcoords=False, export_animations=False)
