"""Model Y (2020–2024) desenhado de raiz (sem modelos de terceiros).

Medidas da Tesla: 4751 × 1921 × 1624 mm, 2890 mm entre eixos, pneus 255/45R19. A carroçaria está em modelyc_body.py e modelyc_skin.py (o
habitáculo e as portas são os do nosso Model Y 2025+, tal como no carro real; frente e traseira são outras), as rodas em modelyc_wheels.py;
aqui ficam os espelhos, os símbolos, o fundo e o interior (o de 2021–2024). As fotografias serviram só para medir.

Uso:  python models/tools/modelyc.py <saida.glb>
Depois: node models/tools/m3-prep.mjs <saida.glb> src/modely_classic.glb "Tesla Model Y (2020-2024)" '{print $5}'

Eixos no Blender: +X = frente, +Y = esquerda, Z para cima. Peças da pintura com nome "Paint_<zona>": o cartão lê a zona pelo nome.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from kit import *
import kit, modelyc_skin
from surf import spline, project
from modelyc_body import Ys, YG, F, Zr, WB, TR
from model3_skin import nrm
from modelyc_skin import sfx
OUT = os.path.abspath(sys.argv[1])

for a in (('Paint', '#e8eaec', .3), ('Cladding', '#484a4d', .60, 0, 1, True), ('Plastic', '#3f4144', .60, 0, 1, True), ('Friso', '#1c1d1f', .38, 0, 1, True), ('Gap', '#141415', .9, 0, 1, True), ('Lens', '#c8ccd2', .03, 0, .10, True), ('Reflector', '#33363b', .30, .6, 1, True), ('Prata', '#c4c6c9', .25, .85, 1, True), ('Emblem', '#c4c6c9', .25, .85, 1, True), ('Gloss', '#060607', .12, 0, 1, True), ('Lamp', '#101114', .12, 0, 1, True), ('Fumado', '#1b1c20', .45, 0, 1, True), ('Under', '#0b0b0c', .9, 0, 1, True), ('Glass', '#0a0d0f', .04, 0, .30, True), ('GlassRoof', '#050607', .05, 0, .88, True),
          ('Tyre', '#2b2b2d', .72), ('Rim', '#4c4e52', .46, .25, 1, True), ('RimDark', '#34363a', .5, .2, 1, True), ('RimBlack', '#1c1d1f', .34, 0, 1, True), ('RimBarrel', '#1b1c1e', .8, .1, 1, True), ('RimFace', '#b9bcc1', .34, .45, 1, True), ('RimEdge', '#8d9096', .34, .55, 1, True), ('DiscDark', '#3b3d40', .5, .5), ('Caliper', '#c4141c', .3), ('CaliperGrey', '#a4a7ab', .4, .4), ('Chrome', '#c4c6c8', .2, 1), ('HeadLight', '#e6eaf4', .18), ('TailLight', '#b3121a', .14), ('RedLens', '#7d0b10', .15), ('Seats', '#d8d5ce', .55),
          ('interior', '#1f2022', .75, 0, 1, True), ('Ceu', '#7d7e81', .9, 0, 1, True), ('InteriorDecor', '#3a3b3e', .8), ('Decor', '#8a6a4b', .62, 0, 1, True), ('Yoke', '#161719', .5), ('Screen', '#07080a', .12), ('Strip', '#a9acb0', .32, .4, 1, True)): mat(*a)
import camaras                                                                             # regista os materiais das câmaras, usados também pela chapa
MATS['Piping'] = MATS['SeatsInsert'] = MATS['Seats']

# ---------------------------------------------------------------- chapa, vidros e luzes
for (n, m), (V, T, N) in modelyc_skin.cached().items():
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); ok = np.linalg.norm(f, axis=1) > 1e-11; T, f = T[ok], f[ok]
    z = np.linalg.norm(N, axis=1) < .5                                               # peças sem normais (forros): as da face
    if z.any(): k = np.zeros_like(N); f_ = f / np.linalg.norm(f, axis=1, keepdims=True); [np.add.at(k, T[:, i], f_) for i in range(3)]; N = np.where(z[:, None], k, N)
    N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); me = bpy.data.meshes.new(n); me.from_pydata(V.tolist(), [], T.tolist()); me.update(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.normals_split_custom_set_from_vertices(N.tolist())
    me.materials.append(MATS[m]); o = bpy.data.objects.new(n, me); scn.collection.objects.link(o)

# ---------------------------------------------------------------- espelhos: caixa pintada, espelho atrás, pé preto (largura oficial com espelhos: 2129 mm)
PM = spline([(0, 0), (0, .060), (.001, .112), (.013, .132), (.045, .138), (.084, .129), (.121, .103), (.150, .063), (.169, .025), (.176, 0)], 4, corners=(0,))      # perfil em cunha, da traseira (0) para a frente
for s in (1, -1):
    R = []; ya, yl = .872, .1925
    for k in range(25):
        t = k / 24; y = ya + yl * (t - .10 * math.sin(2 * math.pi * t) / (2 * math.pi) * 3); u = (y - ya) / yl; e = max(0, 1 - ((abs(u - .36) / (.36 if u < .36 else .64)) ** 3.0)) ** (1 / 2.3); sx, sz = .42 + .58 * e, .22 + .78 * e
        R.append([(.560 + .010 * (1 - e) + x * sx - .022 * u * (x > .02), s * y, 1.050 + z * sz) for x, z in PM])
    loft(R, 'Paint_body', 'Paint', ang=50)                                                   # da carroçaria e não da porta: com a porta aberta não fica laranja (Diogo, 23/12/2026)
    B = [(.778, .674, .896, 1.0014, 1.0372), (.800, .655, .872, 1.008, 1.041), (.842, .615, .800, 1.021, 1.046), (.885, .568, .752, 1.030, 1.051), (.960, .562, .742, 1.034, 1.051), (1.030, .564, .722, 1.037, 1.051), (1.058, .576, .690, 1.042, 1.050)]     # base preta, do pé até à ponta
    loft([[(a, s * y, z0 + .004), (a + .004, s * y, z0), (b - .010, s * y, z0), (b, s * y, z0 + .006), (b - .002, s * y, z1), (a, s * y, z1)] for y, a, b, z0, z1 in B], 'Friso', 'Friso', ang=50)
    g = [(.884, 1.056, 1.110), (.900, 1.054, 1.152), (.934, 1.054, 1.174), (.975, 1.054, 1.172), (1.010, 1.055, 1.150), (1.040, 1.058, 1.112)]
    for x, d, m in ((.5590, 0, 'Gloss'), (.5575, .006, 'Chrome')): pts = [(x, s * y, a + d) for y, a, b in g] + [(x, s * y, b - d) for y, a, b in g[::-1]]; solid(pts, [list(range(12))[::-s]], m, m)

# ---------------------------------------------------------------- rodas (modelyc_wheels.py): o cartão mostra o conjunto escolhido
import modelyc_wheels as W
WHEELS = W.build()

# ---------------------------------------------------------------- símbolos: capô e tampa da mala
def onskin(x, y, z): p = project(F, np.array([[x, y, z]], float), 6); return Vector(p[0]), Vector(nrm(p)[0])
W.W.emblem(lambda u, v: onskin(2.174 - v * .86, -u, .800 + v * .50), .078, 'Emblem', .0022, 14)
W.W.emblem(lambda u, v: onskin(-2.366, u, 1.108 + v), .084, 'Emblem', .0024, 14)

# ---------------------------------------------------------------- fundo do carro
FL = .335
box(-.99, .985, -.79, .79, .180, .23, 'Under', 'Under'); box(-1.98, 1.96, -.60, .60, .228, .27, 'Under', 'Under'); box(-2.20, -1.95, -.52, .52, .333, .36, 'Under', 'Under')
for s in (1, -1): box(-2.08, -1.90, *sorted((s * .55, s * .70)), .250, .290, 'Under', 'Under')
box(1.96, 2.10, -.58, .58, .245, .42, 'Under', 'Under')

# ---------------------------------------------------------------- interior
def wall(x, z): return float(Ys(np.array([x]), np.array([max(z, .46)]))[0]) - .060
BX, BZ = zip(*sorted([(-1.80, 1.345), (-1.6885, 1.3315), (-1.615, 1.276), (-1.536, 1.233), (-1.459, 1.203), (-1.368, 1.181), (-1.279, 1.169), (-1.19, 1.162), (-1.012, 1.146), (-.719, 1.125), (-.326, 1.099), (.006, 1.078), (.228, 1.066), (.444, 1.054), (.60, 1.0475), (.76, 1.040), (.885, 1.031), (1.0, 1.02)]))      # linha de baixo dos vidros
XSI = (-1.07, -.96, -.7, -.45, -.29, .1, .3, .5, .65, .80, .88, .93)
sheet([[Vector((x, y, FL)) for y in (-.84, 0, .84)] for x in (.98, -.62)], 'interior', 'interior', (0, 0, 1), 0, 0)
for s in (1, -1):
    sheet([[Vector((x, s * y, z)) for y, z in ((.80, .215), (.80, FL), (wall(x, FL) + .004, FL))] for x in (.965, *XSI[::-1], -1.10)], 'interior', 'interior', (0, 0, 1), 0, 0)      # soleira: fecha a fresta entre o chão e as portas
    sheet([[Vector((x, s * y, z)) for x, y in ((.968, .58), (.968, wall(.96, z) - (.02 if z < .3 else -.004)), (.925, wall(.925, z) - (.02 if z < .3 else -.004)))] for z in (.215, .40, .58, .76, .93)], 'interior', 'interior', (-1, 0, 0), 0, 0)      # lados dos pés
    sheet([[Vector((-1.62, s * y, z)) for y in (0, .4, .66 if z < .86 else min(.82, wall(-1.62, z) + .03) - (.075 if z > 1.05 else .02 if z > .95 else 0))] for z in (.215, .55, .855, .865, .98, 1.10)], 'interior', 'interior', (1, 0, 0), 0, 0)      # atrás dos bancos
    sheet([[Vector((x, s * y, .2355)) for y in (.50, .70)] for x in (-.95, -1.3, -1.62)], 'interior', 'interior', (0, 0, 1), 0, 0)
for s in (1, -1):                                                                         # portas: cimo escuro, faixa a afinar desde o tablier, camurça a meio, apoio de braço com pega
    up = lambda x: float(np.interp(x, BX, BZ)); iny = lambda x, z, d: s * (float(YG(np.array([x]), np.array([z]))[0]) - d); zl = lambda x: up(x) - .052
    sheet([[Vector((x, s * wall(x, z), z)) for x in XSI] for z in (FL, .56, .78)] + [[Vector((x, s * (wall(x, .97) - .006), .97)) for x in XSI], [Vector((x, s * min(wall(x, zl(x)) - .012, abs(iny(x, zl(x), .034))), zl(x))) for x in XSI], [Vector((x, iny(x, up(x), .040), up(x) - .006)) for x in XSI], [Vector((x, iny(x, up(x) + .012, .028), up(x) + .012)) for x in XSI]], 'interior', 'interior', (0, -s, 0), 0, 0)
    XQ = (-1.11, -1.22, -1.36, -1.50, -1.61)                                             # canto atrás da porta: fecha contra o painel dela, forra a cava e abre para o friso do vidro de trás
    low = lambda z: [Vector((-1.04, s * (wall(-1.04, z) + .004), z)), Vector((-1.07, s * .663, z))] + [Vector((x, s * .663, z)) for x in XQ]
    mid = lambda z, d: [Vector((-1.04, s * (wall(-1.04, z) + .004), z)), Vector((-1.07, s * (wall(-1.07, z) - d), z))] + [Vector((x, s * (min(.80, wall(x, z)) - d), z)) for x in XQ]
    top = lambda e, d: [Vector((x, iny(x, up(x), d), up(x) + e)) for x in (-1.04, -1.07, *XQ)]
    sheet([low(FL), low(.62), low(.86), mid(.92, .06), mid(1.01, .03), top(-.05, .050), top(.004, .030)], 'interior', 'interior', (0, -s, 0), 0, 0)
    w = lambda x, z, d: Vector((x, s * (wall(x, z) - d), z))
    for xa, xb, front in ((-.16, .78, True), (-.96, -.36, False)):
        X = lambda f: lerp(xa, xb, f); it = lambda f, *q: float(np.interp(f, *zip(*q))); ff = [k / 16 for k in range(17)]
        zt = lambda f: (.974 - .010 * f) if front else up(X(f)) - .110; zb = lambda f: it(f, (0, .815), (.62, .815), (.82, .850), (1, .915))
        sheet([[w(X(f), lerp(zt(f), zb(f), v), d) for f in ff] for v, d in ((0, .014), (.05, .021), (.4, .026), (1, .022))], 'InteriorDecor', 'InteriorDecor', (0, -s, 0), .008, .001)
        SEC = []                                                                           # apoio de braço: almofada corrida que sobe e afina até ao puxador
        for f, z, h, o0, o1 in ((.015, .795, .030, .010, .050), (.04, .795, .038, .006, .066), (.20, .795, .041, .004, .072), (.45, .796, .041, .004, .074), (.58, .800, .039, .008, .076), (.68, .814, .034, .018, .076), (.77, .840, .029, .030, .074), (.85, .870, .025, .034, .070), (.91, .893, .021, .026, .060), (.945, .905, .017, .010, .044), (.96, .909, .012, .006, .034)):
            y0 = wall(X(f), z); c, r = (o0 + o1) / 2, (o1 - o0) / 2; SEC.append([(X(f) - .10 * h * math.sin(t), s * (y0 - c - r * math.copysign(abs(math.cos(t)) ** .55, math.cos(t))), z + h * math.copysign(abs(math.sin(t)) ** .55, math.sin(t))) for t in [2 * math.pi * k / 20 for k in range(20)]])
        loft(SEC, 'interior', 'interior', ss=1)
        fa, fb = (.50, .63) if front else (.56, .63); y0 = wall(X(fa), .81); solid([(X(f), s * (y0 - o), z) for z in (.8355, .8425) for f, o in ((fa, .018), (fb, .030), (fb, .062), (fa, .062))], [[0, 1, 2, 3], [7, 6, 5, 4]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)], 'Gloss', 'Gloss', .002)          # botões dos vidros
    xt = [.13 + (.815 - .13) * k / 10 for k in range(11)]; h = lambda x: .0375 * ((x - .13) / .685) ** .8; zd = lambda x: .990 + .005 * (x - .13) / .685          # a faixa do tablier continua na porta da frente e acaba em bico
    sheet([[w(x, zd(x), .017) for x in xt], [w(x, zd(x) - h(x) * .5, .026) for x in xt], [w(x, zd(x) - h(x), .023) for x in xt]], 'Decor', 'Decor', (0, -s, .2), .006, 0)
    sheet([[w(x, zd(x) - h(x) - .0005, .025) for x in xt], [w(x, zd(x) - h(x) - .0065, .024) for x in xt]], 'Strip', 'Strip', (0, -s, 0), .006, 0)

# ---- bancos: a mesma construção dos nossos Model 3, à altura do Model Y (medida pelos encostos de cabeça nas fotografias)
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
    z0 = .505
    pad3([(0, .250, .016, .140, .040, .180, .020, -.02), (.25, .262, .016, .160, .044, .176, .032, -.01), (.55, .264, .016, .168, .046, .172, .026, -.01), (.78, .260, .016, .166, .042, .180, .010, -.01), (.90, .254, .016, .150, .040, .180, .004, -.02), (.965, .248, .016, .125, .038, .178, .001, -.035), (1, .240, .016, .095, .036, .172, 0, -.05)],
         flat(x - .03, x + .53, z0), y, seams=(.42, .74), n=15)
    pad3([(0, .236, .018, .058, .050, .150, .032, .095), (.12, .256, .019, .076, .054, .150, .046, .11), (.32, .268, .020, .080, .056, .140, .050, .108), (.52, .254, .019, .068, .054, .110, .040, .100), (.68, .228, .018, .055, .050, .085, .026, .090), (.80, .200, .017, .045, .046, .080, .010, .082), (.90, .172, .016, .036, .040, .078, .003, .074), (.96, .150, .015, .027, .036, .072, .001, .066), (1, .130, .013, .012, .030, .064, 0, .052)],
         spine([(0, x - .06, z0 + .10), (.40, x - .13, z0 + .35), (.75, x - .19, z0 + .565), (1, x - .222, z0 + .70)]), y, seams=(.66,), n=17)
    head3((x - .222, z0 + .660), math.radians(6), y, [(-.02, .085, .022, 0), (-.012, .112, .036, 0), (.03, .130, .050, .002), (.09, .134, .056, .006), (.15, .124, .053, .008), (.205, .106, .046, .006), (.242, .088, .036, .002), (.258, .070, .022, -.002), (.262, .035, .010, -.002)])
    box(x + .0, x + .44, y - .19, y + .19, FL, z0 + .05, 'interior', 'interior', .015)
    so = 1 if y > 0 else -1
    prism([(x - .03, z0 + .05), (x + .48, z0 + .065), (x + .44, z0 - .045), (x + .01, z0 - .055)], y + so * .226, y + so * .252, 'interior', 'interior', .008)
SX = -.115
for y in (.37, -.37): front_seat(SX, y)

RX, RZ = -1.045, .495                                                                         # banco de trás: três lugares, o do meio liso
rear_line = spine([(0, RX + .0, RZ + .10), (.5, RX - .055, RZ + .39), (1, RX - .100, RZ + .640)])
for y in (.405, -.405):
    pad3([(0, .240, .014, .138, .03, .180, .012, -.02), (.30, .247, .014, .160, .03, .186, .024, -.01), (.60, .247, .014, .168, .03, .196, .020, -.01), (.80, .244, .014, .158, .03, .200, .006, -.01), (.91, .240, .014, .142, .03, .196, .002, -.03), (.97, .236, .014, .117, .03, .190, 0, -.045), (1, .230, .014, .090, .03, .184, 0, -.06)], flat(RX - .02, RX + .485, RZ), y, seams=(.36, .70), n=14)
    pad3([(0, .234, .034, .050, .014, .176, .024, .06), (.14, .250, .038, .062, .014, .178, .034, .07), (.50, .252, .038, .058, .016, .160, .030, .075), (.72, .250, .036, .050, .020, .120, .018, .072), (.88, .244, .030, .041, .024, .100, .006, .066), (.96, .234, .026, .031, .024, .096, .001, .058), (1, .216, .022, .016, .022, .090, 0, .044)], rear_line, y, seams=(.62,), n=14)
    head3((RX - .108, RZ + .625), math.radians(3), y, [(-.03, .075, .022, 0), (-.02, .100, .036, 0), (.02, .128, .050, .004), (.07, .138, .054, .006), (.12, .132, .050, .006), (.155, .118, .042, .002), (.172, .100, .026, 0), (.177, .05, .012, 0)])
pad3([(0, .176, .012, .134, .02, .118, .008, -.02), (.30, .180, .012, .154, .02, .118, .018, -.01), (.60, .180, .012, .162, .02, .124, .014, -.01), (.80, .180, .012, .154, .02, .130, .004, -.01), (.91, .177, .012, .140, .02, .130, .002, -.03), (.97, .174, .012, .115, .02, .128, 0, -.045), (1, .170, .012, .090, .02, .124, 0, -.06)], flat(RX - .02, RX + .475, RZ), 0, seams=(.42,), n=14)
pad3([(0, .168, .008, .036, .060, .070, .002, .06), (.5, .174, .008, .038, .060, .070, .002, .07), (.9, .174, .008, .034, .060, .070, .002, .065), (1, .164, .008, .024, .056, .066, .001, .055)], rear_line, 0, n=10)
head3((RX - .108, RZ + .620), math.radians(3), 0, [(-.03, .06, .022, 0), (-.02, .078, .034, 0), (.02, .096, .046, .004), (.06, .100, .048, .004), (.09, .092, .042, .002), (.105, .076, .026, 0), (.109, .04, .012, 0)])
box(RX - .02, RX + .45, -.64, .64, FL, RZ + .06, 'interior', 'interior', .02)
sheet([[Vector((x, y * k, z - .045 * abs(y) ** 3)) for y in (-1, -.75, -.4, 0, .4, .75, 1)] for x, z, k in ((RX - .13, RZ + .630, .70), (-1.40, 1.115, .70), (-1.62, 1.105, .68), (-1.85, 1.100, .645), (-2.02, 1.110, .58), (-2.17, 1.150, .50))], 'interior', 'interior', (0, 0, 1), 0, 0)      # tampa da bagageira, até ao vidro de trás
for s in (1, -1): sheet([[Vector((x, s * k * (1 - .02), z - .045)), Vector((x, s * min(.84, float(YG(np.array([x]), np.array([z + d]))[0]) - .035), z + d))] for x, z, k, d in ((RX - .13, RZ + .630, .70, .055), (-1.40, 1.115, .70, .070), (-1.62, 1.105, .68, .10), (-1.85, 1.100, .645, .10), (-2.02, 1.110, .58, .09))], 'interior', 'interior', (0, 0, 1), 0, 0)      # e dos lados, até ao forro
fecho_tras(F, -2.150, 0.64, 1.112)
sheet([[Vector((RX - .13, y, z)) for y in (-.64, .64)] for z in (FL, RZ + .655)], 'interior', 'interior', (1, 0, 0), 0, 0)
sheet([[Vector((x, y, z)) for y in (-.60, .60)] for x, z in ((RX - .03, .54), (RX - .115, 1.07))], 'interior', 'interior', (1, 0, 0), 0, 0)

def tecto(x, y):
    """altura da chapa ou do vidro por cima do ponto"""
    lo, hi = .80, 1.60
    for _ in range(30): m = (lo + hi) / 2; lo, hi = (m, hi) if F(np.array([[x, y, m]]))[0] < 0 else (lo, m)
    return lo
# ---- tablier (o do nosso Model 3 2017–2023, na posição medida no Model Y): almofada escura, saída de ar em fenda, régua entre dois frisos prateados
DX, DZ = -.055, .135
YD = np.linspace(-.783, .783, 33)
def bow(y): return .030 * (y / .80) ** 2
def dash(rows, g, d=(-1, 0, .8), depth=.006, bevel=0): sheet([[Vector((x + DX + bow(y) * q, y * k, z + DZ - .010 * (abs(y) / .8) ** 4 * (z > .87))) for y in YD] for x, z, k, q in rows], g, g, d, depth, bevel)
dash([(.753, .8315, 1, 1), (.790, .8435, 1, 1), (.835, .8535, 1, 1), (.878, .8595, 1, 1)], 'Decor', (-.3, 0, 1), .008)
dash([(.7525, .8310, 1, 1), (.7490, .8270, 1, 1), (.7540, .8205, 1, 1)], 'Strip', (-1, 0, .1), .008)
dash([(.878, .8600, 1, 1), (.880, .8635, 1, 1), (.908, .8690, 1, 1)], 'Strip', (-.3, 0, 1), .008)
dash([(.904, .8680, 1, 1), (.935, .8640, 1, 1), (.950, .8800, 1, 1)], 'Gloss', (-1, 0, 1), 0)
XE = lambda y: 1.196 - .345 * y * y                                                         # fim da almofada: junto ao vidro, a acompanhar-lhe a curva
def padr(f, z): return [Vector((lerp(.893 + DX + bow(y), XE(y), f), y, z + DZ - .012 * (abs(y) / .8) ** 4 - .014 * (abs(y) > .74) * (abs(y) - .74) / .06)) for y in YD]
sheet([padr(.10, .8800), padr(.01, .8815), padr(-.015, .8865), padr(-.010, .8935), padr(.03, .8990), padr(.16, .9045), padr(.45, .9060), padr(.78, .9020), padr(1., .8980)], 'interior', 'interior', (-.2, 0, 1), 0, 0)
YL = [y_ for y_ in YD if abs(y_) < .765]
sheet([[Vector((XE(y) - .004, y, 1.005)) for y in YL], [Vector((XE(y) + .002, y, tecto(XE(y) + .002, y) - .005)) for y in YL]], 'interior', 'interior', (-1, 0, 0), 0, 0)      # tapa a fresta entre o tablier e o capô
sheet([[Vector((XE(y) - .06, y, z)) for y in YL] for z in (.25, .70, 1.03)], 'interior', 'interior', (-1, 0, 0), 0, 0)      # parede escondida atrás do tablier
for s in (1, -1): sheet([[Vector((.965, s * y, .93)) for y in (.70, .73, .76, .785)], [Vector((.965, s * y, tecto(.965, y) - .012)) for y in (.70, .73, .76, .785)]], 'interior', 'interior', (-1, 0, 0), 0, 0)
dash([(.757, .8215, 1, 1), (.772, .795, 1, 1), (.800, .725, 1, 1), (.850, .640, 1, 1), (.915, .560, 1.02, .6), (.985, .44, 1.03, .3), (1.03, .30, 1.03, 0), (1.035, FL - DZ, 1.03, 0)], 'interior', (-1, 0, 0), 0)
box(.745, .747, -.72, -.14, .850, .8515, 'Gloss', 'Gloss')
slab((.557, .923), (.591, 1.157), .374, .013, 0, 'Prata', 'Prata', .004); slab((.5495, .9275), (.5835, 1.1535), .368, .0035, 0, 'Screen', 'Screen', .0012)       # ecrã deitado, com aro prateado
prism([(.590, 1.012), (.745, .955), (.745, 1.000), (.597, 1.052)], -.055, .055, 'interior', 'interior', .008)

# ---- consola (2021–2024): apoio de braço, porta-copos, tampa com aro prateado em U e base dos telefones inclinada, a subir para o tablier
CL = .757
prism([(-.30, FL), (.90, FL), (.90, .935), (.80, .905), (.700, .848), (.545, .770), (.480, CL - .002), (-.22, CL - .002), (-.30, CL - .030)], -.118, .118, 'interior', 'interior', .014)
box(-.27, .105, -.114, .114, CL - .010, CL + .062, 'interior', 'interior', .018)
sheet([[Vector((x, y, z)) for y in (-.092, .092)] for x, z in ((.115, CL), (.482, CL + .0015))], 'Gloss', 'Gloss', (0, 0, 1), 0, 0)
prism([(.222, -.0905), (.474, -.0905), (.474, .0905), (.222, .0905)], CL + .001, CL + .0042, 'InteriorDecor', 'InteriorDecor', axis='z')
for q_ in (1, -1): prism([(.225, q_ * .0865), (.480, q_ * .0865), (.480, q_ * .0925), (.225, q_ * .0925)][::q_], CL + .001, CL + .0062, 'Strip', 'Strip', axis='z')          # friso em U: dois lados e a frente
prism([(.474, -.0925), (.480, -.0925), (.480, .0925), (.474, .0925)], CL + .001, CL + .0062, 'Strip', 'Strip', axis='z')
box(.246, .252, -.045, .045, CL + .0042, CL + .0070, 'Strip', 'Strip')
for yy_ in (-.043, .043): prism(ngon(.168, yy_, .037, 20, 0), CL + .0005, CL + .0035, 'Under', 'Under', axis='z')
RA, RB = Vector((.532, 0, .7685)), Vector((.712, 0, .8590)); rd = (RB - RA).normalized(); rn = Vector((-rd.z, 0, rd.x)); ram = lambda u, y, d: RA + rd * u + rn * d + Vector((0, y, 0)); RL = (RB - RA).length
sheet([[ram(u, y, .0050) for y in (-.0915, -.0035, 0, .0035, .0915)] for u in (0, RL)], 'InteriorDecor', 'InteriorDecor', rn, .004, .001)
sheet([[ram(u, y, d) for y, d in ((-.004, .0052), (0, .0095), (.004, .0052))] for u in (.03, RL)], 'interior', 'interior', rn, 0, 0)          # nervura que separa os dois telefones
slab((-.322, .60), (-.306, .72), .17, .02, 0, 'Gloss', 'Gloss', .005)

# ---- volante redondo de três raios (o de baixo largo, com moldura prateada), símbolo no meio e as duas hastes
def steer():
    M = Matrix.Translation((.445, .365, 1.035)) @ Matrix.Rotation(math.radians(23), 4, 'Y'); n = 60; bm = bmesh.new(); rings = []
    for k in range(n):
        a = 2 * math.pi * k / n; p = Vector((0, .180 * math.cos(a), .176 * math.sin(a))); u = p.normalized(); rings.append([bm.verts.new(M @ (p + u * .0140 * math.cos(t) + Vector((.0170 * math.sin(t), 0, 0)))) for t in [2 * math.pi * i / 10 for i in range(10)]])
    for k in range(n):
        A, B = rings[k], rings[(k + 1) % n]
        for i in range(10): bm.faces.new((A[i], A[(i + 1) % 10], B[(i + 1) % 10], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); finish(bm, 'Yoke', 'Yoke')
    def plate(poly, x0, x1, g='Yoke', m='Yoke', b=.006):
        k = len(poly); solid([tuple(M @ Vector((x, *p))) for x in (x0, x1) for p in poly], [list(range(k)), list(range(2 * k - 1, k - 1, -1))] + [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)], g, m, b)
    plate([(-.036, -.066), (.036, -.066), (.064, -.036), (.076, .020), (.066, .046), (.030, .056), (-.030, .056), (-.066, .046), (-.076, .020), (-.064, -.036)], -.020, .030, b=.012)
    for q in (1, -1):
        plate([(q * .060, -.022), (q * .172, -.020), (q * .172, .026), (q * .060, .036)], .000, .018); plate([(q * .074, -.012), (q * .128, -.012), (q * .128, .022), (q * .078, .026)], -.006, .004, 'Gloss', 'Gloss', .003); plate([(q * .058, -.0215), (q * .172, -.0205), (q * .172, -.0265), (q * .058, -.0275)], -.003, .008, 'Strip', 'Strip', .0015)
        plate([(q * .034, -.060), (q * .041, -.060), (q * .029, -.166), (q * .022, -.166)], -.004, .010, 'Strip', 'Strip', .0015)
        rod(M @ Vector((.055, q * .06, .030)), M @ Vector((.050, q * .185, .052)), .022, .012, 'Yoke', 'Yoke')
    plate([(-.036, -.058), (.036, -.058), (.024, -.166), (-.024, -.166)], .000, .016)
    W.W.emblem(lambda u, v: (M @ Vector((-.0200, -u, v + .004)), (M.to_3x3() @ Vector((-1, 0, 0))).normalized()), .044, 'Prata', .0014, 8)
    a, b = M @ Vector((.02, 0, 0)), M @ Vector((.27, 0, .02)); rod(a, b, .105, .090, 'interior', 'interior')
steer()
# ---- câmaras: guarda-lamas, pilar do meio e trás (camaras.py; pedido do Diogo, 31/12/2026)
from modelyc_body import LIP
import model3_skin as _S
camaras.lateral(onskin, _S.Lateral(*modelyc_skin.LATERAL)); camaras.pilar(onskin, -.3337, -.4512, 1.4100, .70); camaras.tras(onskin, -2.34, .050, float(LIP(.05)), .008)
# ---- caixa das câmaras e espelho de dentro
gz = lambda x, y: float(Zr(np.array([x]), np.array([y]))[0]); C_ = -.012                                 # altura do vidro
CAM = [(.245, .046, .054), (.280, .048, .062), (.325, .057, .061), (.375, .072, .048), (.420, .087, .028), (.448, .087, .011), (.462, .066, .001)]        # x, meia largura, altura
cu = (-1, -.97, -.88, -.70, -.40, 0, .40, .70, .88, .97, 1)
sheet([[Vector((x + C_, w * t, gz(x + C_, w * t) - .006 - d * (1 - abs(t) ** 6))) for t in cu] for x, w, d in CAM], 'interior', 'interior', (0, 0, -1), 0, 0)
sheet([[Vector((x + C_, w * t, gz(x + C_, w * t) - .0045)) for t in cu] for x, w, d in CAM], 'Gloss', 'Gloss', (0, 0, 1), 0, 0)
sheet([[Vector((.245 + C_, .046 * t, gz(.245 + C_, .046 * t) - .006 - k * .054 * (1 - abs(t) ** 6))) for t in cu] for k in (0, 1)], 'interior', 'interior', (-1, 0, 0), 0, 0)
sheet([[Vector((x + C_, w * t, gz(x + C_, w * t) - .0032)) for t in (-1, 0, 1)] for x, w in ((.312, .017), (.358, .029))], 'Lamp', 'Lamp', (0, 0, 1), 0, 0)
for yy in (-.012, .012): prism(ngon(.337 + C_, yy, .0080, 16, 0), gz(.337 + C_, yy) - .012, gz(.337 + C_, yy) - .0008, 'Reflector', 'Reflector', axis='z')
ZM = gz(.302 + C_, 0) - .130; rod(Vector((.300 + C_, 0, ZM + .049)), Vector((.345 + C_, 0, ZM + .072)), .030, .024, 'interior', 'interior')
MR = [(-.118, .004), (-.112, .056), (-.104, .064), (.104, .064), (.112, .056), (.118, .004), (.110, -.002), (-.110, -.002)]; mp = lambda y, h, d: (.302 + C_ - h * .16 + d, y, ZM + h)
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
