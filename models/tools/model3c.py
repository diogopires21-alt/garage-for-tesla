"""Model 3 (2017–2023) desenhado de raiz (sem modelos de terceiros).

Medidas da Tesla: distância entre eixos 2875 mm, comprimento 4694 mm, altura 1443 mm. A chapa (model3c_body.py, model3c_skin.py) segue linhas
medidas em oito fotografias calculadas em conjunto; o habitáculo, as portas, os espelhos e os bancos vêm do Model 3 (2024+) nosso, porque no
carro real são as mesmas peças ou quase. Aqui ficam os símbolos, o difusor, o fundo e o interior (tablier com madeira, volante com hastes).
As fotografias serviram só para medir; nada delas está no modelo.

Uso:  python models/tools/model3c.py <saida.glb>
Depois: node models/tools/m3-prep.mjs <saida.glb> src/model3_classic.glb "Tesla Model 3 (2017-2023)"

Eixos no Blender: +X = frente, +Y = esquerda, Z para cima. Peças da pintura com nome "Paint_<zona>": o cartão lê a zona pelo nome.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from kit import *
import kit, model3c_skin
from surf import spline, project
from model3c_body import Ys, YG, ZC, F
from model3_skin import nrm
from model3c_skin import sfx
OUT = os.path.abspath(sys.argv[1])

for a in (('Paint', '#e8eaec', .3), ('Cladding', '#19191b', .55), ('Plastic', '#3c3e42', .60, 0, 1, True), ('Gap', '#141415', .9, 0, 1, True), ('Lens', '#c8ccd2', .03, 0, .10, True), ('Clear', '#d5d8dc', .15, 0, 1, True), ('Reflector', '#33363b', .30, .6, 1, True), ('Prata', '#c4c6c9', .25, .85, 1, True), ('Emblem', '#c4c6c9', .25, .85, 1, True), ('Friso', '#111214', .22, .2, 1, True), ('Gloss', '#060607', .12, 0, 1, True), ('Fenda', '#08080a', .4, 0, 1, True), ('Lamp', '#101114', .12, 0, 1, True), ('Fumado', '#1b1c20', .45, 0, 1, True), ('Under', '#0b0b0c', .9, 0, 1, True), ('Glass', '#0a0d0f', .04, 0, .30, True), ('GlassRoof', '#050607', .05, 0, .88, True),
          ('Tyre', '#2b2b2d', .72), ('Rim', '#4c4e52', .46, .25, 1, True), ('RimDark', '#34363a', .5, .2, 1, True), ('RimBlack', '#1c1d1f', .34, 0, 1, True), ('RimBarrel', '#1b1c1e', .8, .1, 1, True), ('RimFace', '#d3d6da', .30, .75, 1, True), ('RimEdge', '#8d9096', .34, .55, 1, True), ('DiscDark', '#5d6064', .45, .5), ('Caliper', '#c4141c', .3), ('CaliperGrey', '#a4a7ab', .4, .4), ('Chrome', '#c4c6c8', .2, 1), ('HeadLight', '#e6eaf4', .18), ('TailLight', '#b3121a', .14), ('RedLens', '#7d0b10', .15), ('Seats', '#d8d5ce', .55),
          ('interior', '#1f2022', .75, 0, 1, True), ('Ceu', '#7d7e81', .9, 0, 1, True), ('InteriorDecor', '#3a3b3e', .8), ('Decor', '#8a6a4b', .62, 0, 1, True), ('Yoke', '#161719', .5), ('Screen', '#07080a', .12), ('Strip', '#a9acb0', .32, .4, 1, True)): mat(*a)
import camaras                                                                             # regista os materiais das câmaras, usados também pela chapa
MATS['Piping'] = MATS['SeatsInsert'] = MATS['Seats']

# ---------------------------------------------------------------- chapa, vidros e luzes
SKIN = []
for (n, m), (V, T, N) in model3c_skin.cached().items():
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

# ---------------------------------------------------------------- rodas (model3c_wheels.py): o cartão mostra o conjunto escolhido
WB, TR = 1.4375, .334
import model3c_wheels as W
import model3_wheels
WHEELS = model3_wheels.build(W.SETS)

# ---------------------------------------------------------------- símbolos: capô e tampa da mala
def onskin(x, y, z): p = project(F, np.array([[x, y, z]], float), 6); return Vector(p[0]), Vector(nrm(p)[0])
W.W.emblem(lambda u, v: onskin(2.108 - v * .86, -u, .690 + v * .38), .080, 'Emblem', .0022, 14)
W.W.emblem(lambda u, v: onskin(-2.338, u, .917 + v), .079, 'Emblem', .0024, 14)
# difusor: lábio ao longo da beira de baixo
yl = np.linspace(-.655, .655, 81); zL = .262 - .030 * np.clip((np.abs(yl) - .46) / .195, 0, 1) ** 2; Sx = np.stack([sfx(np.abs(yl), zL, -1), yl, zL], 1); Nh = nrm(Sx) * [1, 1, 0]; Nh /= np.linalg.norm(Nh, axis=1, keepdims=True); fd = np.clip((.655 - np.abs(yl)) / .10, 0, 1)[:, None]
sheet([[Vector(v) for v in Sx + Nh * (o if o < -.012 else -.012 + (o + .012) * fd) + np.stack([0 * yl, 0 * yl, z * (.25 + .75 * fd[:, 0])], 1)] for o, z in ((-.016, .0100), (.0010, .0070), (.0075, .0025), (.0095, -.0030), (.0080, -.0090), (.0010, -.0140), (-.030, -.0160))], 'Plastic', 'Plastic', (-1, 0, .3), 0, 0)

# ---------------------------------------------------------------- fundo do carro
FL = .235
box(-1.02, 1.02, -.84, .84, .150, .19, 'Under', 'Under'); box(-2.05, 1.98, -.55, .55, .165, .20, 'Under', 'Under')
yy = np.linspace(-.80, .80, 33)
sheet([[Vector((x if x < 1.9 else float(sfx(abs(y), .150)) - .010, y, .1505)) for y in yy] for x in (1.80, 2.)], 'Under', 'Under', (0, 0, -1), 0, 0)
sheet([[Vector((-1.86 if k else float(sfx(abs(y), .235, -1)) + .012, y, .235 if not k else .19)) for y in yy * .86] for k in (0, 1)], 'Under', 'Under', (0, 0, -1), 0, 0)
for s in (1, -1): prism([(-1.90, .21), (-1.915, .158), (-2.00, .154), (-2.08, .176), (-2.13, .206), (-2.13, .22)], *sorted((s * .46, s * .62)), 'Under', 'Under', .012)       # defletores por baixo dos cantos de trás

# ---------------------------------------------------------------- interior
def wall(x, z): return float(Ys(np.array([x]), np.array([max(z, .46)]))[0]) - .060
BX, BZ = zip(*sorted([(-1.70, 1.150), (-1.604, 1.119), (-1.534, 1.086), (-1.443, 1.058), (-1.305, 1.030), (-1.185, 1.010), (-1.018, .991), (-.60, .966), (-.292, .950), (.10, .925), (.45, .902), (.75, .884), (.873, .878), (1.0, .874)]))
XSI = (-1.12, -1.0, -.7, -.45, -.29, .1, .5, .85, .98)
def zw(x): return .925 - .04 * x if x > -.3 else .938 + .058 * (-.3 - x)
sheet([[Vector((x, y, FL)) for y in (-.84, 0, .84)] for x in (1.0, -.55)], 'interior', 'interior', (0, 0, 1), 0, 0)
for s in (1, -1): sheet([[Vector((x, s * y, z)) for y, z in ((.80, .185), (.80, FL), (wall(x, FL) + .004, FL))] for x in (1.02, *XSI[::-1], -1.16)], 'interior', 'interior', (0, 0, 1), 0, 0)      # soleira: fecha a fresta entre o chão e as portas
for s in (1, -1):                                                                         # e o que ainda deixava ver a rua: aos lados dos pés, atrás dos bancos e junto às cavas de trás
    sheet([[Vector((x, s * y, z)) for x, y in ((1.015, .55), (1.015, wall(1.0, z) + .015), (.970, wall(.97, z) + .004))] for z in (.185, .30, .46, .62, .80)], 'interior', 'interior', (-1, 0, 0), 0, 0)
    sheet([[Vector((-1.585, s * y, z)) for y in (0, .4, .68 if z < .74 else min(.80, wall(-1.585, z) + .03) - (.055 if z > .9 else .02 if z > .8 else 0))] for z in (.185, .46, .735, .745, .86, .975)], 'interior', 'interior', (1, 0, 0), 0, 0)
    sheet([[Vector((x, s * y, .1905)) for y in (.50, .69)] for x in (-1.0, -1.3, -1.59)], 'interior', 'interior', (0, 0, 1), 0, 0)
for s in (1, -1):                                                                         # portas: cimo escuro, madeira a afinar desde o tablier, tecido a meio, apoio de braço com pega
    up = lambda x: float(np.interp(x, BX, BZ)); iny = lambda x, z, d: s * (float(YG(np.array([x]), np.array([z]))[0]) - d)
    sheet([[Vector((x, s * wall(x, z), z)) for x in XSI] for z in (FL, .46, .66)] + [[Vector((x, s * (wall(x, .86) - .006), .86)) for x in XSI], [Vector((x, s * (wall(x, .90) - .012), zw(x) - (.012 if x > -.5 else .035))) for x in XSI], [Vector((x, iny(x, up(x), .040), up(x) - .006)) for x in XSI], [Vector((x, iny(x, up(x) + .012, .028), up(x) + .012)) for x in XSI]], 'interior', 'interior', (0, -s, 0), 0, 0)
    XQ = (-1.16, -1.26, -1.38, -1.50, -1.58)
    low = lambda z: [Vector((-1.09, s * (wall(-1.09, z) + .004), z)), Vector((-1.12, s * .652, z))] + [Vector((x, s * .652, z)) for x in XQ]
    mid = lambda z, d: [Vector((-1.09, s * (wall(-1.09, z) + .004), z)), Vector((-1.12, s * (wall(-1.12, z) - d), z))] + [Vector((x, s * (min(.80, wall(x, z)) - d), z)) for x in XQ]
    top = lambda e, d: [Vector((x, iny(x, up(x), d), up(x) + e)) if x > -1.62 else Vector((x, s * (.80 - .35 * (-1.6 - x) - d), up(-1.62) + e - .5 * (-1.62 - x))) for x in (-1.09, -1.12, *XQ)]
    sheet([low(FL), low(.55), low(.74), mid(.80, .06), mid(.88, .01), top(-.03, .046), top(.004, .028)], 'interior', 'interior', (0, -s, 0), 0, 0)
    w = lambda x, z, d: Vector((x, s * (wall(x, z) - d), z))
    for xa, xb, front in ((-.16, .66, True), (-1.02, -.36, False)):
        xs = [lerp(xa, xb, k / 6) for k in range(7)]
        sheet([[w(x, .800, .012) for x in xs], [w(x, .72, .014) for x in xs], [w(lerp(xa, xb, .02 + .96 * k / 6), .625, .012) for k in range(7)]], 'InteriorDecor', 'InteriorDecor', (0, -s, 0), .008, .002)
        yb = wall((xa + xb) / 2, .6)
        solid([(x, s * (yb + a), z + dz) for x, dz in ((xa + .03, 0), (lerp(xa, xb, .72), 0), (xb - .05, .055 if front else .10)) for a, z in ((.03, .545), (-.055, .565), (-.062, .600), (.03, .615))], [[0, 1, 2, 3], [11, 10, 9, 8]] + [[4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i] for j in (0, 1) for i in range(4)], 'interior', 'interior', .010)
        if front: box(xa + .40, xa + .52, *sorted((s * (yb - .050), s * (yb - .012))), .602, .612, 'Gloss', 'Gloss', .003); rod(Vector((.52, s * (yb - .045), .625)), Vector((.70, s * (yb - .030), .755)), .026, .024, 'interior', 'interior')
    xt = [.12 + (.86 - .12) * k / 10 for k in range(11)]; h = lambda x: .0365 * ((x - .12) / .74) ** .8; zt = lambda x: .8515 + .006 * (x - .12) / .74
    sheet([[w(x, zt(x), .015) for x in xt], [w(x, zt(x) - h(x) * .5, .022) for x in xt], [w(x, zt(x) - h(x), .019) for x in xt]], 'Decor', 'Decor', (0, -s, .2), .006, 0)
    sheet([[w(x, zt(x) - h(x) - .0005, .021) for x in xt], [w(x, zt(x) - h(x) - .0065, .020) for x in xt]], 'Strip', 'Strip', (0, -s, 0), .006, 0)

# ---- bancos: os do 2024+, em pele lisa (sem o tecido perfurado)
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
sheet([[Vector((x, y * k, z - .045 * abs(y) ** 3)) for y in (-1, -.75, -.4, 0, .4, .75, 1)] for x, z, k in ((RX - .10, RZ + .655, .76), (-1.30, .975, .77), (-1.60, .995, .76), (-1.85, 1.012, .70), (-2.00, 1.028, .60), (-2.085, 1.074, .42))], 'interior', 'interior', (0, 0, 1), 0, 0)      # chapeleira, até ao vidro de trás
fecho_tras(F, -2.070, .68, .950)
sheet([[Vector((RX - .10, y, z)) for y in (-.64, .64)] for z in (FL, RZ + .655)], 'interior', 'interior', (1, 0, 0), 0, 0)
sheet([[Vector((x, y, z)) for y in (-.64, .64)] for x, z in ((RX - .02, .35), (RX - .07, .93))], 'interior', 'interior', (1, 0, 0), 0, 0)

from model3c_body import F as _F
def tecto(x, y):
    """altura da chapa ou do vidro por cima do ponto"""
    lo, hi = .70, 1.40
    for _ in range(30): m = (lo + hi) / 2; lo, hi = (m, hi) if _F(np.array([[x, y, m]]))[0] < 0 else (lo, m)
    return lo
for s in (1, -1): sheet([[Vector((1.015, s * y, .785)) for y in (.72, .76, .80, .86)], [Vector((1.015, s * y, tecto(1.015, y) - .006)) for y in (.72, .76, .80, .86)]], 'interior', 'interior', (-1, 0, 0), 0, 0)      # canto entre o tablier e o para-brisas
# ---- tablier: almofada escura por cima, saída de ar em fenda, régua de madeira quase deitada entre dois frisos prateados
YD = np.linspace(-.80, .80, 33)
def bow(y): return .030 * (y / .80) ** 2
def dash(rows, g, d=(-1, 0, .8), depth=.006, bevel=0): sheet([[Vector((x + bow(y) * q, y * k, z - .010 * (abs(y) / .8) ** 4 * (z > .87))) for y in YD] for x, z, k, q in rows], g, g, d, depth, bevel)
dash([(.753, .8315, 1, 1), (.790, .8435, 1, 1), (.835, .8535, 1, 1), (.878, .8595, 1, 1)], 'Decor', (-.3, 0, 1), .008)
dash([(.7525, .8310, 1, 1), (.7490, .8270, 1, 1), (.7540, .8205, 1, 1)], 'Strip', (-1, 0, .1), .008)
dash([(.878, .8600, 1, 1), (.880, .8635, 1, 1), (.908, .8690, 1, 1)], 'Strip', (-.3, 0, 1), .008)
dash([(.904, .8680, 1, 1), (.935, .8640, 1, 1), (.950, .8800, 1, 1)], 'Gloss', (-1, 0, 1), 0)
XE = lambda y: 1.150 - .285 * y * y                                                         # fim da almofada: junto ao vidro, a acompanhar-lhe a curva
def padr(f, z): return [Vector((lerp(.893 + bow(y), XE(y), f), y, z - .012 * (abs(y) / .8) ** 4 - .014 * (abs(y) > .74) * (abs(y) - .74) / .06)) for y in YD]
sheet([padr(.10, .8800), padr(.01, .8815), padr(-.015, .8865), padr(-.010, .8935), padr(.03, .8990), padr(.16, .9045), padr(.45, .9060), padr(.78, .9010), padr(1., .8960)], 'interior', 'interior', (-.2, 0, 1), 0, 0)
dash([(.757, .8215, 1, 1), (.772, .795, 1, 1), (.800, .725, 1, 1), (.850, .640, 1, 1), (.915, .560, 1.02, .6), (.985, .44, 1.03, .3), (1.03, .30, 1.03, 0), (1.035, FL, 1.03, 0)], 'interior', (-1, 0, 0), 0)
box(.80, .802, -.72, -.14, .715, .7165, 'Gloss', 'Gloss')
slab((.640, .672), (.672, .906), .374, .013, 0, 'Prata', 'Prata', .004); slab((.6325, .6765), (.6645, .9025), .368, .0035, 0, 'Screen', 'Screen', .0012)       # ecrã deitado, com aro prateado
prism([(.665, .775), (.80, .745), (.80, .800), (.672, .815)], -.055, .055, 'interior', 'interior', .008)

# ---- consola (2021–2023): apoio de braço, porta-copos, tampa com aro prateado e base dos telefones inclinada
prism([(-.30, FL), (.93, FL), (.93, .62), (.84, .600), (.58, .490), (.50, .478), (-.22, .478), (-.30, .45)], -.118, .118, 'interior', 'interior', .014)
box(-.27, .125, -.112, .112, .466, .548, 'interior', 'interior', .018)
sheet([[Vector((x, y, z)) for y in (-.088, .088)] for x, z in ((.135, .4800), (.505, .4825))], 'Gloss', 'Gloss', (0, 0, 1), 0, 0)
for q_, m in ((.0905, 'Strip'), (.0865, 'InteriorDecor')): prism([(.243 if m == 'Strip' else .247, -q_), (.500 if m == 'Strip' else .496, -q_), (.500 if m == 'Strip' else .496, q_), (.243 if m == 'Strip' else .247, q_)], .4790 if m == 'Strip' else .4800, .4845 if m == 'Strip' else .4858, m, m, axis='z')
box(.262, .268, -.045, .045, .4855, .4880, 'Strip', 'Strip')
for yy_ in (-.043, .043): prism(ngon(.190, yy_, .036, 18, 0), .4805, .4835, 'Under', 'Under', axis='z')
slab((.610, .507), (.835, .602), .180, .006, 0, 'InteriorDecor', 'InteriorDecor', .003); box(.62, .83, -.002, .002, .50, .505, 'Under', 'Under')
slab((-.322, .36), (-.306, .47), .17, .02, 0, 'Gloss', 'Gloss', .005)

# ---- volante redondo de três raios (o de baixo largo, com moldura prateada), símbolo no meio e as duas hastes
def steer():
    M = Matrix.Translation((.560, .37, .800)) @ Matrix.Rotation(math.radians(23), 4, 'Y'); n = 60; bm = bmesh.new(); rings = []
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
    a, b = M @ Vector((.02, 0, 0)), M @ Vector((.22, 0, -.02)); rod(a, b, .105, .090, 'interior', 'interior')
steer()
# ---- câmaras: guarda-lamas, pilar do meio e trás (camaras.py; pedido do Diogo, 31/12/2026)
from model3c_body import LIP
camaras.lateral(onskin, model3c_skin.LATERAL); camaras.pilar(onskin, -.3160, -.4073, 1.2250); camaras.tras(onskin, -2.31, .050, float(LIP(.05)))
# espelho de dentro e palas
from model3c_body import Zr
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
