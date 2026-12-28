"""Model Y (2025+) desenhado de raiz (sem modelos de terceiros).

Medidas da Tesla (manual, versão Premium): 4790 × 1920 × 1624 mm, 2890 mm entre eixos, pneus 255/45R19. A carroçaria é uma superfície
matemática (modely_body.py) ajustada a sete fotografias do carro e recortada pelas linhas medidas nelas (modely_lines.py, modely_skin.py);
as rodas estão em modely_wheels.py; aqui ficam os espelhos, as letras, o fundo e o interior. As fotografias serviram só para medir.

Uso:  python models/tools/modely.py <saida.glb>
Depois: node models/tools/m3-prep.mjs <saida.glb> src/modely_juniper.glb "Tesla Model Y (2025+)" '{"Cladding":0.00015,"Friso":0.0005,"Fumado":0.00005,"Paint":0.00002}'

Eixos no Blender: +X = frente, +Y = esquerda, Z para cima. Peças da pintura com nome "Paint_<zona>": o cartão lê a zona pelo nome.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from kit import *
import kit, modely_skin
from surf import spline, project
from modely_body import Ys, YG, F, Zr, WB, TR
from model3_skin import nrm
from modely_skin import sfx
OUT = os.path.abspath(sys.argv[1])

for a in (('Paint', '#e8eaec', .3), ('Cladding', '#484a4d', .60, 0, 1, True), ('Plastic', '#45474a', .62, 0, 1, True), ('Friso', '#1c1d1f', .38, 0, 1, True), ('Gap', '#141415', .9, 0, 1, True), ('Fumado', '#1b1c20', .45, 0, 1, True), ('Lens', '#c8ccd2', .03, 0, .10, True), ('Clear', '#8d9197', .16), ('Calha', '#85888e', .60), ('Reflector', '#4a4d52', .25, .7, 1, True), ('Emblem', '#8b8e94', .25, .85), ('EmblemDark', '#17181a', .35), ('Gloss', '#060607', .12, 0, 1, True), ('Lamp', '#101114', .12, 0, 1, True), ('Under', '#0b0b0c', .9, 0, 1, True), ('Glass', '#0a0d0f', .04, 0, .30, True), ('GlassRoof', '#050607', .05, 0, .88, True),
          ('Tyre', '#2b2b2d', .72), ('Rim', '#4c4e52', .46, .25, 1, True), ('RimDark', '#34363a', .5, .2, 1, True), ('RimBlack', '#1c1d1f', .34, 0, 1, True), ('RimBarrel', '#1b1c1e', .8, .1, 1, True), ('RimFace', '#b9bcc1', .34, .6, 1, True), ('RimEdge', '#8d9096', .34, .55), ('DiscDark', '#3b3d40', .5, .5), ('Disc', '#a3a6aa', .42, .6), ('Caliper', '#c4141c', .3), ('CaliperGrey', '#8c8f94', .45, .4), ('Chrome', '#c4c6c8', .2, 1), ('HeadLight', '#dfe3ea', .18), ('TailLight', '#2c2f33', .10), ('RedLens', '#7d0b10', .15), ('Seats', '#d8d5ce', .55), ('Pele', '#d8d5ce', .55, 0, 1, True), ('Tampa', '#2b2b2d', .42, 0, 1, True), ('Painel', '#d8d5ce', .6, 0, 1, True), ('SeatsInsert', '#c9c6bf', .85),
          ('interior', '#1f2022', .75, 0, 1, True), ('InteriorDecor', '#3a3b3e', .8), ('Tecido', '#968c83', .95), ('Yoke', '#161719', .5), ('Ambient', '#26272a', .4), ('Screen', '#07080a', .12), ('Strip', '#c9ccd0', .35)): mat(*a)
MATS['Piping'] = MATS['Seats']

# ---------------------------------------------------------------- chapa, vidros e luzes
for (n, m), (V, T, N) in modely_skin.build().items():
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

# ---------------------------------------------------------------- rodas: quatro conjuntos (modely_wheels.py), o cartão mostra o escolhido
import modely_wheels as W, model3_wheels
WHEELS = W.build()

# ---------------------------------------------------------------- letras: TESLA dentro da calha de trás
from lettering import glyphs
def onskin(x, y, z): p = project(F, np.array([[x, y, z]], float), 6); return Vector(p[0]), Vector(nrm(p)[0])
for k, ch in enumerate('TESLA'):
    yc, h, w = .252 - .1195 * k, .0165, .0265; dep = lambda z: float(np.interp((1.074 - z) / .084, [0, .22, .48, .72, 1], [.046, .060, .054, .034, .003]))
    for g in glyphs(.20)[ch]:
        q = [(g[1], g[2]), (g[3], g[2]), (g[3], g[4]), (g[1], g[4])] if g[0] == 'r' else list(g[1:]); lo, up = [], []
        for u, v in q: y, z = yc + (.5 - u) * w, 1.0165 + v * h; x = float(sfx(np.array([y]), np.array([z]), -1)[0]) + dep(z); lo.append((x + .001, y, z)); up.append((x - .0024, y, z))
        solid(up + lo, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)], 'EmblemDark', 'EmblemDark')

# ---------------------------------------------------------------- fundo do carro
FL = .335
box(-.99, .985, -.79, .79, .180, .23, 'Under', 'Under'); box(-1.98, 2.06, -.60, .60, .228, .27, 'Under', 'Under'); box(-2.22, -1.95, -.50, .50, .300, .33, 'Under', 'Under')
for s in (1, -1): box(-2.06, -1.90, *sorted((s * .55, s * .70)), .245, .275, 'Under', 'Under')
box(2.06, 2.14, -.58, .58, .245, .42, 'Under', 'Under')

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
LX = .884                                                                                  # onde acaba a linha de luz da porta e começa a do tablier
for s in (1, -1):                                                                         # portas: painel escuro, tecido, faixa clara, apoio de braço curvo, linha de luz
    up = lambda x: float(np.interp(x, BX, BZ)); iny = lambda x, z, d: s * (float(YG(np.array([x]), np.array([z]))[0]) - d); zl = lambda x: up(x) - float(np.interp(x, [-.744, -.36, .17, .45, .70, .885], [.058, .034, .058, .044, .027, .0125]))          # zl: linha de luz: aproxima-se do vidro para a frente, até encontrar a do tablier
    sheet([[Vector((x, s * wall(x, z), z)) for x in XSI] for z in (FL, .56, .78)] + [[Vector((x, s * (wall(x, .97) - .006), .97)) for x in XSI], [Vector((x, s * min(wall(x, zl(x)) - .012, abs(iny(x, zl(x), .034))), zl(x))) for x in XSI], [Vector((x, iny(x, up(x), .040), up(x) - .006)) for x in XSI], [Vector((x, iny(x, up(x) + .012, .028), up(x) + .012)) for x in XSI]], 'interior', 'interior', (0, -s, 0), 0, 0)
    XQ = (-1.11, -1.22, -1.36, -1.50, -1.61)                                             # canto atrás da porta: fecha contra o painel dela, forra a cava e abre para o friso do vidro de trás
    low = lambda z: [Vector((-1.04, s * (wall(-1.04, z) + .004), z)), Vector((-1.07, s * .650, z))] + [Vector((x, s * .650, z)) for x in XQ]
    mid = lambda z, d: [Vector((-1.04, s * (wall(-1.04, z) + .004), z)), Vector((-1.07, s * (wall(-1.07, z) - d), z))] + [Vector((x, s * (min(.80, wall(x, z)) - d), z)) for x in XQ]
    top = lambda e, d: [Vector((x, iny(x, up(x), d), up(x) + e)) for x in (-1.04, -1.07, *XQ)]
    sheet([low(FL), low(.62), low(.86), mid(.92, .06), mid(1.01, .03), top(-.05, .050), top(.004, .030)], 'interior', 'interior', (0, -s, 0), 0, 0)
    for xa, xb, front in ((-.16, .78, True), (-.96, -.36, False)):
        # Cinzento Zen, como nas fotografias: painel e apoio de braço claros, cunha de tecido só por baixo da linha de luz, o resto escuro (Diogo, 26/12/2026)
        X = lambda f: lerp(xa, xb, f); w = lambda x, z, d: Vector((x, s * (wall(x, z) - d), z)); it = lambda f, *q: float(np.interp(f, *zip(*q))); FP = .36          # FP: onde começam a luz e o tecido
        zt = lambda f: up(X(f)) - it(f, (0, .104), (.12, .092), (.26, .074), (FP, .066), (.50, .080), (.72, .094), (1, .100)); zb = lambda f: it(f, (0, .775), (.60, .775), (.80, .815), (1, .885)); ff = [k / 16 for k in range(17)]
        sheet([[w(X(f), lerp(zt(f), zb(f), v), d) for f in ff] for v, d in ((0, .014), (.05, .021), (.4, .026), (1, .022))], 'Painel', 'Painel', (0, -s, 0), .008, .001)
        fw = [FP + (1 - FP) * k / 12 for k in range(13)]; sheet([[w(X(f), max(zt(f), zl(X(f)) - .009), .0215) for f in fw], [w(X(f), zt(f) + .0015, .0215) for f in fw]], 'Tecido', 'Tecido', (0, -s, 0), .006, .0006)
        xl = [lerp(X(FP - .01), LX if front else xb, k / 12) for k in range(13)]; q = lambda x, d: Vector((x, s * (min(wall(x, zl(x)) - .012, abs(iny(x, zl(x), .034))) - .007), zl(x) + d)); sheet([[q(x, .003) for x in xl], [q(x, -.003) for x in xl]], 'Ambient', 'Ambient', (0, -s, 0), .006, 0)
        SEC = []                                                                           # apoio de braço: almofada corrida que sobe e afina até ao puxador
        for f, z, h, o0, o1 in ((.015, .770, .030, .010, .050), (.04, .770, .038, .006, .066), (.20, .770, .040, .004, .072), (.45, .771, .040, .004, .074), (.58, .775, .038, .008, .076), (.68, .789, .033, .018, .076), (.77, .815, .028, .030, .074), (.85, .845, .024, .034, .070), (.91, .868, .021, .026, .060), (.945, .880, .017, .010, .044), (.96, .884, .012, .006, .034)):
            y0 = wall(X(f), z); c, r = (o0 + o1) / 2, (o1 - o0) / 2; SEC.append([(X(f) - .10 * h * math.sin(t), s * (y0 - c - r * math.copysign(abs(math.cos(t)) ** .55, math.cos(t))), z + h * math.copysign(abs(math.sin(t)) ** .55, math.sin(t))) for t in [2 * math.pi * k / 20 for k in range(20)]])
        loft(SEC, 'Pele', 'Pele', ss=1)
        fa, fb = (.50, .63) if front else (.56, .63); y0 = wall(X(fa), .81); solid([(X(f), s * (y0 - o), z) for z in (.8095, .8165) for f, o in ((fa, .018), (fb, .030), (fb, .062), (fa, .062))], [[0, 1, 2, 3], [7, 6, 5, 4]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)], 'Gloss', 'Gloss', .002)          # botões dos vidros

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
sheet([[Vector((RX - .13, y, z)) for y in (-.64, .64)] for z in (FL, RZ + .655)], 'interior', 'interior', (1, 0, 0), 0, 0)
sheet([[Vector((x, y, z)) for y in (-.60, .60)] for x, z in ((RX - .03, .54), (RX - .115, 1.07))], 'interior', 'interior', (1, 0, 0), 0, 0)

# ---- tablier: prateleira até à linha de luz (que acompanha o para-brisas), régua de tecido, saída de ar, faixa clara e parte de baixo
XD = .690                                                                                  # frente do tablier, virada para os bancos
def bow(y): return .05 * (y / .78) ** 2                                                     # curva para os lados (abraça os lugares)
YD = [k / 10 for k in range(-8, 9)]; DZ = .158
dp = lambda y: .036 * (abs(y) / .76) ** 5                                                  # os cantos do tablier descem para não taparem a linha de luz das portas
def dash(pts, g, m, bevel=.004, d=(-1, 0, .6)): sheet([[Vector((XD + x - bow(y), y * k, z + DZ - dp(y) * (z > .83))) for y in YD] for x, z, k in pts], g, m, d, .006, bevel)
YE = float(YG(np.array([LX]), np.array([1.019]))[0]) - .044; YL = YE * np.sin(np.linspace(-1, 1, 57) * math.pi / 2); ZE = float(np.interp(LX, BX, BZ)) - .0125          # YE, ZE: ponta da linha da porta. A do tablier dobra ao chegar à porta e continua nela, só com um risco preto entre as duas (Diogo, 26/12/2026)
XL = lambda y: 1.105 - .315 * y * y - (1.105 - .315 * YE * YE - LX - .007) * max(0, (abs(y) - .60) / (YE - .60)) ** 3; ZL = lambda y: 1.057 - (1.057 - ZE) * (abs(y) / YE) ** 2.6             # linha de LED
def shelf(rows, g, m, d, depth=.006): sheet([[Vector((X(y), y, Z(y))) for y in YL] for X, Z in rows], g, m, d, depth, 0)
capw = lambda y: .018 + .100 * (1 - min(1, max(0, (abs(y) - .58) / .16))); XF = lambda y: XD - bow(y)
shelf([(lambda y: XF(y) + .005, lambda y: 1.037 - dp(y)), (lambda y: XF(y) + .028, lambda y: 1.0435 - dp(y)), (lambda y: lerp(XF(y) + .028, XL(y), .6), lambda y: min(lerp(1.0435, ZL(y) - .005, .6) - .5 * dp(y), ZL(y) - .005)), (lambda y: XL(y) + .001, lambda y: ZL(y) - .005)], 'interior', 'interior', (0, 0, 1))
shelf([(lambda y: XL(y) + .007, lambda y: ZL(y) + .001), (lambda y: XL(y) + .010, lambda y: ZL(y) + .005), (lambda y: XL(y) + capw(y), lambda y: ZL(y) + .003)], 'interior', 'interior', (0, 0, 1))      # remate até ao vidro
def tecto(x, y):
    """altura da chapa ou do vidro por cima do ponto"""
    lo, hi = .80, 1.60
    for _ in range(30): m = (lo + hi) / 2; lo, hi = (m, hi) if F(np.array([[x, y, m]]))[0] < 0 else (lo, m)
    return lo
sheet([[Vector((XL(y) + capw(y) + a, y, z(y))) for y in YL] for a, z in ((-.002, lambda y: ZL(y) - .02), (.002, lambda y: tecto(XL(y) + capw(y) + .002, y) - .005))], 'interior', 'interior', (-1, 0, 0), 0, 0)      # tapa a fresta entre o tablier e o capô
sheet([[Vector((XL(y) + .004, y, z)) for y in YL] for z in (.25, .70, .96)] + [[Vector((XL(y) + .004, y, ZL(y) - .001)) for y in YL]], 'interior', 'interior', (-1, 0, 0), 0, 0)      # parede escondida atrás do tablier
for s in (1, -1): sheet([[Vector((.965, s * y, .93)) for y in (.70, .73, .76, .785)], [Vector((.965, s * y, tecto(.965, y) - .012)) for y in (.70, .73, .76, .785)]], 'interior', 'interior', (-1, 0, 0), 0, 0)
shelf([(lambda y: XL(y) - .003, lambda y: ZL(y) - .003), (lambda y: XL(y) - .001, lambda y: ZL(y) + .003), (lambda y: XL(y) + .008, lambda y: ZL(y) + .0065)], 'Ambient', 'Ambient', (-1, 0, 1), 0)
dash([(.006, .879, .955), (-.006, .874, .955), (-.010, .850, .965), (.004, .838, .97)], 'Tecido', 'Tecido', .004)                                   # régua de tecido
dash([(.010, .838, 1), (.040, .820, 1), (.035, .795, 1)], 'Gloss', 'Gloss', .002)                                                  # saída de ar
dash([(.030, .797, 1), (-.028, .790, 1), (-.046, .770, 1), (-.036, .738, 1), (.030, .690, 1)], 'InteriorDecor', 'InteriorDecor', .004)
dash([(.025, .695, 1), (.055, .60, 1), (.085, .46, 1.03), (.130, .30, 1.03), (.135, FL - DZ, 1.03)], 'interior', 'interior', .004)
ca, cb = (.5445, .950), (.6015, 1.175); slab(ca, cb, .368, .012, 0, 'Gloss', 'Gloss', .004); slab((ca[0] - .0075, ca[1] + .007), (cb[0] - .0085, cb[1] - .007), .352, .002, 0, 'Screen', 'Screen', 0)      # ecrã
box(.582, XD + .02, -.042, .042, .985, 1.022, 'interior', 'interior', .010)          # braço do ecrã: curto, o ecrã fica quase encostado ao tablier

# ---- consola (console.py), com o corpo claro
from console import consola
consola(FL, .745, 0, 0, .121, .80, 'Pele')

# ---- volante redondo de três raios, com a coluna
def steer():
    M = Matrix.Translation((.425, .365, 1.045)) @ Matrix.Rotation(math.radians(23), 4, 'Y'); n = 56; bm = bmesh.new(); rings = []
    for k in range(n):
        a = 2 * math.pi * k / n; p = Vector((0, .178 * math.cos(a), .174 * math.sin(a) + .013 * max(0, (-math.sin(a) - .70) / .30) ** 1.5)); q = Vector((0, p.y, p.z)).normalized()
        rings.append([bm.verts.new(M @ (p + q * .0135 * math.cos(t) + Vector((.0165 * math.sin(t), 0, 0)))) for t in [2 * math.pi * i / 10 for i in range(10)]])
    for k in range(n):
        A, B = rings[k], rings[(k + 1) % n]
        for i in range(10): bm.faces.new((A[i], A[(i + 1) % 10], B[(i + 1) % 10], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); finish(bm, 'Yoke', 'Yoke')
    def plate(poly, x0, x1, g='Yoke', m='Yoke', b=.006):
        k = len(poly); solid([tuple(M @ Vector((x, *p))) for x in (x0, x1) for p in poly], [list(range(k)), list(range(2 * k - 1, k - 1, -1))] + [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)], g, m, b)
    plate([(-.046, -.062), (.046, -.062), (.070, -.02), (.072, .038), (.05, .052), (-.05, .052), (-.072, .038), (-.070, -.02)], -.014, .03)
    for q in (1, -1): plate([(q * .066, -.012), (q * .172, .004), (q * .172, .030), (q * .066, .036)], .002, .018); plate([(q * .078, -.004), (q * .130, .004), (q * .130, .028), (q * .078, .030)], -.003, .004, 'Gloss', 'Gloss', .002); plate([(q * .070, .0385), (q * .160, .0325), (q * .160, .0300), (q * .070, .0355)], -.002, .004, 'Strip', 'Strip', .0006)
    plate([(-.030, -.055), (.030, -.055), (.022, -.158), (-.022, -.158)], .004, .018); plate([(-.016, -.080), (.016, -.080), (.012, -.145), (-.012, -.145)], .001, .005, 'Gloss', 'Gloss', .001)
    for q in (1, -1): plate([(q * .0285, -.062), (q * .0255, -.062), (q * .0185, -.153), (q * .0215, -.153)], -.001, .005, 'Strip', 'Strip', .0006)
    C = []                                                                                 # coluna: caixa curta, do volante ao tablier (medida: menos de um palmo e meio)
    for t, w, h, dz in ((.022, .050, .038, 0), (.036, .064, .052, -.004), (.115, .066, .056, -.008), (.150, .056, .046, -.006), (.300, .052, .044, .010)): C.append([tuple(M @ Vector((t, w * math.copysign(abs(math.cos(a)) ** .5, math.cos(a)), dz + h * math.copysign(abs(math.sin(a)) ** .5, math.sin(a))))) for a in [2 * math.pi * k / 24 for k in range(24)]])
    loft(C, 'interior', 'interior', ang=35)
steer()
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
