"""Model S (2021+, versão de 2025, tração integral) desenhado de raiz (sem modelos de terceiros).

Medidas da Tesla (manual do proprietário): 5021 × 1987 × 1431 mm, 2960 mm entre eixos, pneus 255/45R19. A carroçaria é uma superfície matemática
(models_body.py) ajustada a seis imagens do carro e recortada pelas linhas medidas nelas (models_lines.py, models_skin.py); as rodas estão em
models_wheels.py; aqui ficam os espelhos, as letras, o fundo e o interior (medido na vista de cima e na fotografia do tablier). As imagens
serviram só para medir.

Uso:  python models/tools/models.py <saida.glb>
Depois: node models/tools/m3-prep.mjs <saida.glb> src/models_palladium.glb "Tesla Model S (2021+)" '{"RimCover":0.00001,"RimCap":0.00002,"Gloss":0.0003,"Friso":0.0005,"Plastic":0.00025,"Cladding":0.0004,"Fumado":0.00005,"Lens":0.00006,"Paint":0.00002}'

Eixos no Blender: +X = frente, +Y = esquerda, Z para cima. Peças da pintura com nome "Paint_<zona>": o cartão lê a zona pelo nome.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from kit import *
import kit, models_skin, models_lines as K
from surf import spline, project
from models_body import Ys, YG, F, Zr, WB, TR
from model3_skin import nrm
from modely_skin import sfx
OUT = os.path.abspath(sys.argv[1])

for a in (('Paint', '#e8eaec', .3), ('Cladding', '#484a4d', .60, 0, 1, True), ('Plastic', '#45474a', .62, 0, 1, True), ('Friso', '#1c1d1f', .38, 0, 1, True), ('Gap', '#141415', .9, 0, 1, True), ('Fumado', '#1b1c20', .45, 0, 1, True), ('Lens', '#c8ccd2', .03, 0, .10, True), ('Clear', '#a4a8ae', .16, .4, 1, True), ('Reflector', '#6a6d72', .22, .7, 1, True), ('Emblem', '#c9ccd0', .22, .9), ('EmblemDark', '#17181a', .35), ('Gloss', '#060607', .12, 0, 1, True), ('Lamp', '#101114', .12, 0, 1, True), ('Under', '#0b0b0c', .9, 0, 1, True), ('Glass', '#0a0d0f', .04, 0, .30, True), ('GlassRoof', '#050607', .05, 0, .88, True),
          ('Tyre', '#2b2b2d', .72), ('Rim', '#4c4e52', .46, .25, 1, True), ('RimDark', '#34363a', .5, .2, 1, True), ('RimCover', '#4b4e53', .40, .45, 1, True), ('RimCap', '#1d1e21', .44, 0, 1, True), ('RimBlack', '#1c1d1f', .34, 0, 1, True), ('RimBarrel', '#1b1c1e', .8, .1, 1, True), ('RimFace', '#6d7075', .34, .6, 1, True), ('RimEdge', '#8d9096', .34, .55), ('DiscDark', '#3b3d40', .5, .5), ('Disc', '#a3a6aa', .42, .6), ('Caliper', '#c4141c', .3), ('CaliperGrey', '#8c8f94', .45, .4), ('Chrome', '#c4c6c8', .2, 1), ('HeadLight', '#dfe3ea', .18), ('TailLight', '#7a1015', .14), ('RedLens', '#7d0b10', .15), ('Seats', '#d8d5ce', .55), ('Pele', '#d8d5ce', .55, 0, 1, True), ('Painel', '#d8d5ce', .6, 0, 1, True), ('SeatsInsert', '#c9c6bf', .85), ('Ceu', '#4a4a4c', .95, 0, 1, True), ('Nogueira', '#4b3022', .55, 0, 1, True),
          ('interior', '#1f2022', .75, 0, 1, True), ('InteriorDecor', '#3a3b3e', .8), ('Trama', '#2c2d30', .95, 0, 1, True), ('Yoke', '#161719', .5), ('Ambient', '#26272a', .4), ('Screen', '#07080a', .12), ('Strip', '#c9ccd0', .35)): mat(*a)
import camaras                                                                             # regista os materiais das câmaras, usados também pela chapa
MATS['Piping'] = MATS['Seats']

def pele():
    """peças da chapa; com MS_PELE=ficheiro guarda-as e só as refaz quando os ficheiros do desenho mudam"""
    import pickle; f = os.environ.get('MS_PELE'); d = os.path.dirname(os.path.abspath(__file__)); src = [os.path.join(d, n) for n in ('models_skin.py', 'models_body.py', 'models_lines.py', 'models_tab.json', 'models_arc.json', 'surf.py', 'model3_skin.py', 'modely_skin.py')]
    if f and os.path.exists(f) and os.path.getmtime(f) > max(map(os.path.getmtime, src)): return pickle.load(open(f, 'rb'))
    R = models_skin.build(); f and pickle.dump(R, open(f, 'wb')); return R
# ---------------------------------------------------------------- chapa, vidros e luzes
for (n, m), (V, T, N) in pele().items():
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); ok = np.linalg.norm(f, axis=1) > 1e-11; T, f = T[ok], f[ok]
    z = np.linalg.norm(N, axis=1) < .5                                               # peças sem normais (forros): as da face
    if z.any(): k = np.zeros_like(N); f_ = f / np.linalg.norm(f, axis=1, keepdims=True); [np.add.at(k, T[:, i], f_) for i in range(3)]; N = np.where(z[:, None], k, N)
    N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); me = bpy.data.meshes.new(n); me.from_pydata(V.tolist(), [], T.tolist()); me.update(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.normals_split_custom_set_from_vertices(N.tolist())
    me.materials.append(MATS[m]); o = bpy.data.objects.new(n, me); scn.collection.objects.link(o)

# ---------------------------------------------------------------- espelhos: caixa pintada, espelho atrás, pé preto (largura oficial com espelhos: 2189 mm)
PM = spline([(0, 0), (0, .050), (.001, .086), (.012, .101), (.044, .107), (.084, .100), (.122, .079), (.152, .047), (.171, .018), (.178, 0)], 4, corners=(0,))      # perfil em cunha, da traseira (0) para a frente
for s in (1, -1):
    R = []; ya, yl = .872, .2225
    for k in range(25):
        t = k / 24; y = ya + yl * (t - .10 * math.sin(2 * math.pi * t) / (2 * math.pi) * 3); u = (y - ya) / yl; e = max(0, 1 - ((abs(u - .34) / (.34 if u < .34 else .66)) ** 2.8)) ** (1 / 2.2); sx, sz = .42 + .58 * e, .20 + .80 * e
        R.append([(.372 + .012 * (1 - e) + x * sx - .040 * u * (x > .02), s * y, .957 + .010 * u + z * sz) for x, z in PM])
    loft(R, 'Paint_body', 'Paint', ang=50)
    B = [(.770, .505, .706, .912, .944), (.800, .488, .688, .922, .950), (.842, .440, .640, .934, .955), (.885, .384, .574, .940, .959), (.960, .374, .560, .944, .963), (1.040, .374, .538, .949, .966), (1.082, .386, .500, .956, .966)]     # base preta, do pé até à ponta
    loft([[(a, s * y, z0 + .004), (a + .004, s * y, z0), (b - .010, s * y, z0), (b, s * y, z0 + .006), (b - .002, s * y, z1), (a, s * y, z1)] for y, a, b, z0, z1 in B], 'Friso', 'Friso', ang=50)
    g = [(.886, .966, 1.016), (.904, .964, 1.045), (.944, .965, 1.058), (.995, .967, 1.057), (1.040, .969, 1.040), (1.072, .972, 1.008)]
    for x, d, m in ((.3710, 0, 'Gloss'), (.3695, .006, 'Chrome')): pts = [(x, s * y, a + d) for y, a, b in g] + [(x, s * y, b - d) for y, a, b in g[::-1]]; solid(pts, [list(range(12))[::-s]], m, m)

# ---------------------------------------------------------------- rodas: quatro conjuntos (models_wheels.py), o cartão mostra o escolhido
import models_wheels as W
WHEELS = W.build()

# ---------------------------------------------------------------- símbolo na boca do nariz e letras TESLA na barra de trás
from lettering import glyphs
from model3_wheels import emblem
def onx(y, z, s, d): x = float(sfx(np.array([y]), np.array([z]), s)[0]); q = nrm(np.array([[x, y, z]]))[0]; return Vector((x, y, z)) + Vector(q) * d, Vector(q)
ZE = (K.emblema[0][2] + K.emblema[1][2]) / 2; HE = K.emblema[0][2] - K.emblema[1][2]
emblem(lambda u, v: onx(u, ZE + v, 1, -.0105), HE * .98, 'Emblem', .0050)
def risco(poly, d, s, m, t=.0016):
    """sólido fino assente na chapa: poly em (y, z)"""
    n = len(poly); lo = [tuple(onx(y, z, s, d - .0015)[0]) for y, z in poly]; up = [tuple(onx(y, z, s, d + t)[0]) for y, z in poly]; solid(up + lo, [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], m, m)
for k, ch in enumerate('TESLA'):
    yc, h, w = .196 - .098 * k, .0200, .0285; zc = .8500
    for g in glyphs(.17)[ch]: q = [(g[1], g[2]), (g[3], g[2]), (g[3], g[4]), (g[1], g[4])] if g[0] == 'r' else list(g[1:]); risco([(yc + (.5 - u) * w, zc + v * h) for u, v in q], .0012, -1, 'Strip')

# ---------------------------------------------------------------- fundo do carro
FL = .255
box(-1.03, 1.02, -.80, .80, .172, .20, 'Under', 'Under'); box(-2.16, 2.12, -.60, .60, .215, .245, 'Under', 'Under'); box(-2.40, -2.10, -.48, .48, .262, .30, 'Under', 'Under')
for s in (1, -1): box(-2.12, -1.93, *sorted((s * .55, s * .72)), .235, .265, 'Under', 'Under'); box(1.93, 2.08, *sorted((s * .55, s * .72)), .21, .24, 'Under', 'Under')
box(2.10, 2.20, -.50, .50, .225, .42, 'Under', 'Under')

# ---------------------------------------------------------------- interior
def wall(x, z): return float(Ys(np.array([x]), np.array([min(max(z, .40), .86)]))[0]) - .060
BL = sorted([(-1.80, 1.185), (-1.70, 1.175)] + [(p[0], p[2]) for p in K.dlo_b[1:]] + [(.80, .926), (.95, .930)]); BX, BZ = zip(*BL)          # linha de baixo dos vidros
up = lambda x: float(np.interp(x, BX, BZ)); LZ = lambda x: up(x) - float(np.interp(x, [-1.1, -.45, .1, .52], [.080, .086, .088, .080]))          # LZ: linha cromada e de luz das portas, seguida da do tablier
XSI = (-1.12, -.98, -.75, -.50, -.30, .05, .25, .45, .58, .72, .84, .90)
sheet([[Vector((x, y, FL)) for y in (-.84, 0, .84)] for x in (.98, -.70)], 'interior', 'interior', (0, 0, 1), 0, 0)
sheet([[Vector((x, y, z)) for y in (-.84, 0, .84)] for x, z in ((-.68, FL), (-.70, .33), (-1.70, .33))], 'interior', 'interior', (0, 0, 1), 0, 0)
for s in (1, -1):
    sheet([[Vector((x, s * y, z)) for y, z in ((.80, .19), (.80, FL), (wall(x, FL) + .004, FL))] for x in (.965, *XSI[::-1], -1.14)], 'interior', 'interior', (0, 0, 1), 0, 0)      # soleira
    sheet([[Vector((x, s * y, z)) for x, y in ((.968, .56), (.968, wall(.96, z) - (.02 if z < .3 else -.004)), (.900, wall(.90, z) - (.02 if z < .3 else -.004)))] for z in (.19, .40, .58, .74, .86)], 'interior', 'interior', (-1, 0, 0), 0, 0)      # lados dos pés
    sheet([[Vector((-1.64, s * y, z)) for y in (0, .4, .64 if z < .84 else min(.80, wall(-1.64, z) + .02) - (.09 if z > 1.0 else .03 if z > .9 else 0))] for z in (.19, .55, .835, .845, .95, 1.03)], 'interior', 'interior', (1, 0, 0), 0, 0)      # atrás dos bancos
iny = lambda x, z, d: float(YG(np.array([x]), np.array([z]))[0]) - d
yl_ = lambda x: float(np.interp(x, YX, YV))          # linha de luz das portas, por dentro da chapa: uma curva só
YX = np.linspace(-1.7, .95, 40); YV = np.array([min(wall(x, z) for z in (.72, .78, LZ(x))) - .010 for x in YX]); YV = np.convolve(np.pad(YV, 3, mode='edge'), np.ones(7) / 7, 'valid')
for s in (1, -1):                                                                         # portas: cimo escuro, nogueira, linha cromada e de luz, faixa clara, tecido e apoio com a pega
    sheet([[Vector((x, s * wall(x, z), z)) for x in XSI] for z in (FL, .46, .66)] + [[Vector((x, s * (wall(x, .80) - .004), .80)) for x in XSI], [Vector((x, s * (yl_(x) + .008), LZ(x))) for x in XSI], [Vector((x, s * (yl_(x) + .004 if x > -1.05 else min(yl_(x) + .004, iny(x, up(x), .030))), LZ(x) + .043)) for x in XSI], [Vector((x, s * iny(x, up(x), .040), up(x) - .006)) for x in XSI], [Vector((x, s * iny(x, up(x) + .012, .028), up(x) + .012)) for x in XSI]], 'interior', 'interior', (0, -s, 0), 0, 0)
    XQ = (-1.16, -1.26, -1.38, -1.52, -1.63)                                             # canto atrás da porta
    low = lambda z: [Vector((-1.09, s * (wall(-1.09, z) + .004), z)), Vector((-1.12, s * .640, z))] + [Vector((x, s * .640, z)) for x in XQ]
    mid = lambda z, d: [Vector((-1.09, s * (wall(-1.09, z) + .004), z)), Vector((-1.12, s * (wall(-1.12, z) - d), z))] + [Vector((x, s * (min(.80, wall(x, z)) - d), z)) for x in XQ]
    top = lambda e, d: [Vector((x, s * iny(x, up(x), d), up(x) + e)) for x in (-1.09, -1.12, *XQ)]
    sheet([low(FL), low(.55), low(.84), mid(.88, .07), mid(.95, .06), top(-.05, .050), top(.004, .030)], 'interior', 'interior', (0, -s, 0), 0, 0)
    for xa, xb, front in ((-.20, .74, True), (-1.03, -.38, False)):
        X = lambda f: lerp(xa, xb, f); kz = lambda x, z: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (z - .60) / (LZ(x) - .60)))); w = lambda x, z, d: Vector((x, s * (lerp(wall(x, min(z, .70)), yl_(x) + .004, kz(x, z)) - d), z)); it = lambda f, *q: float(np.interp(f, *zip(*q))); ff = [k / 20 for k in range(21)]; xe = .515 if front else xb          # do meio da porta para a linha de luz, numa curva só
        q = lambda x, dz, d: Vector((x, s * (yl_(x) - d), LZ(x) + dz)); xl = [lerp(xa, xe, k / 14) for k in range(15)]
        sheet([[q(x, .036, .004) for x in xl], [q(x, .008, .0075) for x in xl]], 'Nogueira', 'Nogueira', (0, -s, .2), .006, .0008)
        sheet([[q(x, .0075, .0085) for x in xl], [q(x, .0025, .0095) for x in xl]], 'Strip', 'Strip', (0, -s, 0), .006, 0)
        sheet([[q(x, .0020, .0090) for x in xl], [q(x, -.0030, .0090) for x in xl]], 'Ambient', 'Ambient', (0, -s, 0), .006, 0)
        zb = lambda f: it(f, (0, .640), (.18, .640), (.40, .675), (.62, .725), (.85, .765), (1, .775)) if front else it(f, (0, .640), (.30, .645), (.60, .690), (.85, .755), (1, .775))          # faixa clara: larga atrás, a afinar para a frente
        fx = [f for f in ff if X(f) <= xe + .001]; sheet([[w(X(f), lerp(LZ(X(f)) - .006, zb(f), v), d) for f in fx] for v, d in ((0, .012), (.06, .020), (.25, .024), (.45, .026), (.70, .025), (.92, .022), (1, .014))], 'Painel', 'Painel', (0, -s, 0), .008, .001)
        sheet([[w(X(f), lerp(zb(f) - .004, .520, v), d) for f in ff] for v, d in ((0, .012), (.5, .015), (1, .012))], 'Trama', 'Trama', (0, -s, 0), .006, .0006)
        SEC = []                                                                           # apoio de braço, que sobe e afina até à pega
        for f, z, h, o0, o1 in ((.03, .590, .030, .010, .050), (.06, .590, .040, .006, .070), (.20, .592, .042, .004, .078), (.42, .596, .040, .004, .080), (.56, .606, .036, .010, .080), (.66, .632, .031, .024, .078), (.74, .668, .027, .034, .074), (.80, .702, .023, .036, .070), (.845, .726, .018, .026, .058), (.87, .738, .012, .012, .040)):
            y0 = wall(X(f), z); c, r = (o0 + o1) / 2, (o1 - o0) / 2; SEC.append([(X(f) - .10 * h * math.sin(t), s * (y0 - c - r * math.copysign(abs(math.cos(t)) ** .55, math.cos(t))), z + h * math.copysign(abs(math.sin(t)) ** .55, math.sin(t))) for t in [2 * math.pi * k / 20 for k in range(20)]])
        loft(SEC, 'InteriorDecor', 'InteriorDecor', ss=1)
        fa, fb = .47, .60; y0 = wall(X(fa), .63); solid([(X(f), s * (y0 - o), z + (f - fa) * .10) for z in (.633, .640) for f, o in ((fa, .018), (fb, .030), (fb, .064), (fa, .064))], [[0, 1, 2, 3], [7, 6, 5, 4]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)], 'Gloss', 'Gloss', .002)          # botões dos vidros

# ---- bancos: a construção dos nossos Model 3 e Model Y, com as costas altas e afuniladas do Model S (posições lidas na vista de cima)
def pad3(*a, **k): return pad(*a, piping=False, **k)
def head3(P, tilt, y, secs, e=.55, g='Seats'):
    """encosto de cabeça liso: secções (altura, meia largura, meia espessura, avanço) de cantos redondos, alisadas"""
    c, s = math.cos(tilt), math.sin(tilt); R = []
    for h, w, d, f in secs:
        r = []
        for k in range(16): a = 2 * math.pi * k / 16; u, v = math.cos(a), math.sin(a); X = f + d * math.copysign(abs(u) ** e, u); r.append((P[0] + X * c - h * s, y + w * math.copysign(abs(v) ** e, v), P[1] + h * c + X * s))
        R.append(r)
    loft(R, g, g, ss=1)
def front_seat(x, y):
    z0 = .462
    pad3([(0, .240, .016, .125, .040, .180, .020, -.02), (.25, .256, .020, .148, .046, .170, .034, -.01), (.55, .260, .020, .158, .048, .166, .028, -.01), (.78, .254, .018, .154, .044, .176, .010, -.01), (.90, .246, .016, .138, .040, .178, .004, -.02), (.965, .240, .016, .113, .038, .174, .001, -.035), (1, .232, .016, .085, .036, .168, 0, -.05)], flat(x - .03, x + .50, z0), y, seams=(.36, .74), n=15)
    pad3([(0, .232, .018, .058, .050, .150, .034, .095), (.12, .254, .021, .080, .058, .146, .050, .11), (.32, .266, .022, .086, .060, .134, .054, .108), (.52, .256, .021, .074, .058, .106, .044, .100), (.68, .240, .019, .060, .054, .082, .028, .090), (.80, .216, .017, .049, .048, .076, .012, .082), (.90, .182, .016, .039, .042, .074, .004, .074), (.96, .150, .015, .030, .036, .070, .001, .066), (1, .122, .013, .014, .030, .062, 0, .052)], spine([(0, x - .05, z0 + .10), (.40, x - .115, z0 + .33), (.75, x - .165, z0 + .520), (1, x - .192, z0 + .645)]), y, seams=(.60,), n=17)
    head3((x - .190, z0 + .600), math.radians(4), y, [(-.02, .080, .022, 0), (-.012, .104, .038, 0), (.03, .120, .052, .003), (.09, .122, .057, .008), (.15, .108, .053, .010), (.195, .090, .045, .008), (.222, .074, .034, .004), (.234, .056, .020, -.001), (.238, .028, .010, -.002)])
    box(x + .0, x + .42, y - .19, y + .19, FL, z0 + .05, 'interior', 'interior', .015); so = 1 if y > 0 else -1
    prism([(x - .03, z0 + .05), (x + .46, z0 + .060), (x + .43, z0 - .045), (x + .01, z0 - .055)], y + so * .222, y + so * .246, 'interior', 'interior', .008)
SX = -.230
for y in (.385, -.385): front_seat(SX, y)

RX, RZ = -1.125, .462                                                                         # banco de trás: três lugares, o do meio liso
rear_line = spine([(0, RX + .0, RZ + .10), (.5, RX - .080, RZ + .355), (1, RX - .150, RZ + .580)])
for y in (.390, -.390):
    pad3([(0, .236, .014, .128, .03, .180, .012, -.02), (.30, .244, .016, .150, .032, .180, .026, -.01), (.60, .244, .016, .158, .032, .186, .022, -.01), (.80, .240, .014, .148, .03, .196, .006, -.01), (.91, .236, .014, .132, .03, .192, .002, -.03), (.97, .232, .014, .107, .03, .186, 0, -.045), (1, .226, .014, .080, .03, .180, 0, -.06)], flat(RX - .02, RX + .480, RZ), y, seams=(.32, .66), n=14)
    pad3([(0, .230, .034, .050, .014, .172, .024, .06), (.14, .244, .038, .062, .014, .174, .034, .07), (.50, .246, .038, .058, .016, .156, .030, .075), (.72, .242, .036, .050, .020, .118, .018, .072), (.88, .232, .030, .041, .024, .098, .006, .066), (.96, .216, .026, .031, .024, .092, .001, .058), (1, .196, .022, .016, .022, .086, 0, .044)], rear_line, y, seams=(.62,), n=14)
    head3((RX - .152, RZ + .560), math.radians(3), y, [(-.03, .075, .022, 0), (-.02, .098, .036, 0), (.02, .118, .048, .004), (.07, .122, .050, .006), (.115, .112, .045, .006), (.145, .096, .036, .002), (.160, .076, .022, 0), (.164, .04, .010, 0)])
pad3([(0, .150, .012, .124, .02, .112, .008, -.02), (.30, .154, .012, .144, .02, .112, .018, -.01), (.60, .154, .012, .152, .02, .116, .014, -.01), (.80, .154, .012, .144, .02, .120, .004, -.01), (.91, .151, .012, .130, .02, .120, .002, -.03), (.97, .148, .012, .105, .02, .118, 0, -.045), (1, .144, .012, .080, .02, .114, 0, -.06)], flat(RX - .02, RX + .465, RZ), 0, seams=(.42,), n=14)
pad3([(0, .150, .008, .036, .050, .070, .002, .06), (.5, .156, .008, .038, .050, .070, .002, .07), (.9, .156, .008, .034, .050, .070, .002, .065), (1, .146, .008, .024, .046, .066, .001, .055)], rear_line, 0, n=10)
head3((RX - .150, RZ + .550), math.radians(3), 0, [(-.03, .06, .022, 0), (-.02, .078, .034, 0), (.02, .096, .044, .004), (.05, .100, .045, .004), (.075, .092, .038, .002), (.088, .076, .024, 0), (.092, .04, .011, 0)])
box(RX - .02, RX + .45, -.64, .64, FL, RZ + .06, 'interior', 'interior', .02)
CH = ((RX - .175, RZ + .570, .66), (-1.42, 1.020, .665), (-1.62, 1.012, .660), (-1.85, 1.004, .640), (-2.02, .985, .56), (-2.18, .975, .47))          # chapeleira, até ao vidro de trás
sheet([[Vector((x, y * k, z - .045 * abs(y) ** 3)) for y in (-1, -.75, -.4, 0, .4, .75, 1)] for x, z, k in CH], 'interior', 'interior', (0, 0, 1), 0, 0)
for s in (1, -1): sheet([[Vector((x, s * k * .98, z - .045)), Vector((x, s * min(.80, float(YG(np.array([x]), np.array([z + d]))[0]) - .040 - .02 * (x < -1.9)), z + d))] for (x, z, k), d in zip(CH[:5], (.050, .070, .075, .062, .030))], 'interior', 'interior', (0, 0, 1), 0, 0)
fecho_tras(F, -2.170, 0.64, 0.915)
sheet([[Vector((RX - .17, y, z)) for y in (-.64, .64)] for z in (FL, RZ + .585)], 'interior', 'interior', (1, 0, 0), 0, 0)
sheet([[Vector((x, y, z)) for y in (-.60, .60)] for x, z in ((RX - .03, .50), (RX - .150, .99))], 'interior', 'interior', (1, 0, 0), 0, 0)

# ---- tablier: prateleira até ao para-brisas, nogueira, linha cromada com a luz, faixa clara, parte de baixo escura
def tecto(x, y):
    """altura da chapa ou do vidro por cima do ponto"""
    lo, hi = .70, 1.50
    for _ in range(30): m = (lo + hi) / 2; lo, hi = (m, hi) if F(np.array([[x, y, m]]))[0] < 0 else (lo, m)
    return lo
XD = .497; YE = yl_(.520); ZD = LZ(.520); YL = YE * np.sin(np.linspace(-1, 1, 45) * math.pi / 2); XF = lambda y: XD + .023 * (abs(y) / YE) ** 3          # frente do tablier; YE, ZD: onde a linha encontra a das portas
def shelf(rows, g, m, d, depth=.006, bevel=0, ys=YL): sheet([[Vector((XF(y) + x, y * k, ZD + z)) for y in ys] for x, z, k in rows], g, m, d, depth, bevel)
XW = lambda y: 1.115 - .235 * (abs(y) / .74) ** 2.2; ZW = lambda y: min(.948 - .012 * (y / .74) ** 2, tecto(XW(y), y) - .012)          # beira da frente da prateleira, junto ao para-brisas
rows = []
for t, dz in ((0, -.012), (.06, .003), (.35, .006), (.75, .003), (1, 0)): rows.append([Vector((lerp(XF(y) + .055, XW(y), t), y, min(lerp(ZD + .078, ZW(y), min(1, t * 1.2)) + dz - (.040 if t < .1 and abs(y - .385) < .225 else 0), tecto(lerp(XF(y) + .055, XW(y), t), y) - .012))) for y in YL])
sheet(rows, 'interior', 'interior', (0, 0, 1), 0, 0)
sheet([[Vector((XW(y) + a, y, z)) for y in YL for z in [f(y)]] for a, f in ((-.002, lambda y: ZW(y) - .02), (.002, lambda y: tecto(XW(y) + .002, y) - .004))], 'interior', 'interior', (-1, 0, 0), 0, 0)          # tapa a fresta entre o tablier e o capô
sheet([[Vector((XW(y) + .004, y, z)) for y in YL] for z in (.21, .60, .82)] + [[Vector((XW(y) + .004, y, ZW(y) - .001)) for y in YL]], 'interior', 'interior', (-1, 0, 0), 0, 0)
for s in (1, -1): sheet([[Vector((.905, s * y, .84)) for y in (.66, .70, .74, .775)], [Vector((.905, s * y, tecto(.905, y) - .012)) for y in (.66, .70, .74, .775)]], 'interior', 'interior', (-1, 0, 0), 0, 0)
baixa = lambda y: .031 * max(0., 1 - max(0., abs(y - .385) / .235 - .93) / .10) if abs(y - .385) < .245 else 0.          # em frente ao mostrador o rebordo baixa, para ele se ver inteiro
YR = np.array(sorted(set(YL.tolist() + np.linspace(.13, .64, 35).tolist()))); sheet([[Vector((XF(y) + x, y, ZD + z - baixa(y) * k)) for y in YR] for x, z, k in ((.053, .067, 1), (.034, .060, 1), (.030, .042, .35))], 'interior', 'interior', (-1, 0, .4), .004, 0)          # rebordo de cima, com a saída de ar por baixo
shelf([(.040, .044, 1), (.044, .034, 1)], 'Gloss', 'Gloss', (-1, 0, 0), .004)
shelf([(.030, .036, 1), (.004, .0085, 1)], 'Nogueira', 'Nogueira', (-1, 0, .6), .006, .0008)
shelf([(.0045, .0085, 1), (-.0005, .0070, 1), (-.0005, .0030, 1)], 'Strip', 'Strip', (-1, 0, .3), .006)
shelf([(-.0008, .0026, 1), (-.0008, -.0026, 1)], 'Ambient', 'Ambient', (-1, 0, 0), .006)
shelf([(.000, -.0030, 1), (-.010, -.012, 1), (-.014, -.050, 1), (-.006, -.085, 1), (.020, -.100, 1)], 'Painel', 'Painel', (-1, 0, 0), .006, .001)
shelf([(.018, -.098, 1), (.050, -.130, 1), (.085, -.240, 1.01), (.130, -.420, 1.02), (.150, FL - ZD, 1.02)], 'interior', 'interior', (-1, 0, 0), .004)
# mostrador do condutor, dentro da pala
def pala(yc=.385):
    P = [(-.258, .058), (-.232, .078), (-.190, .118), (-.150, .136), (-.095, .143), (0, .146), (.095, .143), (.150, .136), (.190, .118), (.225, .080), (.250, .058)]; L = spline(P, 4); n = len(L)
    sheet([[Vector((XF(yc) + x, yc + u * k, ZD + z0 + (v - .058) * h + .058 - z0 * 0)) for u, v in L] for x, k, h, z0 in ((.030, 1, .97, 0), (.024, 1, 1, 0), (.060, .99, 1.0, 0), (.150, .97, .93, -.002), (.260, .92, .68, -.006), (.360, .86, .34, -.012))], 'interior', 'interior', (0, 0, 1), .004, 0)
    I = L * [.955, 1] - [0, .007]; sheet([[Vector((XF(yc) + x, yc + u, ZD + v)) for u, v in I] for x in (.031, .112)], 'interior', 'interior', (0, 0, -1), 0, 0)
    q = [(u, v) for u, v in I] + [(I[-1][0], .020), (I[0][0], .020)]; solid([(XF(yc) + .112 - .05 * (v - .08), yc + u, ZD + v) for u, v in q], [list(range(len(q)))], 'Gloss', 'Gloss')
    slab((XF(yc) + .1115, ZD + .040), (XF(yc) + .1080, ZD + .126), .300, .002, yc, 'Screen', 'Screen', 0)
pala()
ca, cb = (.470, .742), (.505, .996); slab(ca, cb, .412, .014, 0, 'Gloss', 'Gloss', .004); slab((ca[0] - .0088, ca[1] + .008), (cb[0] - .0072, cb[1] - .008), .396, .002, 0, 'Screen', 'Screen', 0)      # ecrã deitado
slab((.474, .728), (.482, .790), .424, .012, 0, 'Painel', 'Painel', .003); box(.500, .560, -.060, .060, .80, .90, 'interior', 'interior', .010)          # moldura clara por baixo e braço

# ---- consola: base escura, tampo de nogueira com frisos prateados, apoio de braço, nicho dos telefones por baixo do ecrã, ecrã de trás
CZ = .600
prism([(-.345, FL), (.560, FL), (.560, .660), (.455, .640), (.340, CZ - .008), (-.345, CZ - .008)], -.108, .108, 'interior', 'interior', .010)
for s in (1, -1): sheet([[Vector((x, s * .1125, z + d)) for x, z in ((-.300, CZ - .002), (.05, CZ - .003), (.300, CZ - .002), (.390, CZ + .012), (.500, CZ + .052))] for d in (.0045, -.0010)], 'Strip', 'Strip', (0, s, 0), .008, 0)
sheet([[Vector((x, y, CZ)) for y in (-.112, .112)] for x in (-.30, .335)], 'Nogueira', 'Nogueira', (0, 0, 1), .010, .001)
sheet([[Vector((x, y, CZ + .0012)) for y in (-.086, .086)] for x in (.128, .322)], 'Nogueira', 'Nogueira', (0, 0, 1), 0, 0); sheet([[Vector((x, y, CZ + .0022)) for y in (-.086, .086)] for x in (.130, .136)], 'Strip', 'Strip', (0, 0, 1), 0, 0)
for y in (-.0865, .0865): sheet([[Vector((x, y + a, CZ + .0020)) for a in (-.0010, .0010)] for x in (.128, .325)], 'Gap', 'Gap', (0, 0, 1), 0, 0)
prism([(-.290, CZ), (.092, CZ), (.112, CZ + .036), (.104, CZ + .066), (.080, CZ + .074), (-.290, CZ + .074)], -.112, .112, 'Pele', 'Pele', .016)          # apoio de braço
prism([(-.352, CZ - .020), (-.296, CZ - .020), (-.296, CZ + .074), (-.334, CZ + .074)], -.112, .112, 'Pele', 'Pele', .010); prism([(-.2955, CZ + .002), (-.2905, CZ + .002), (-.2905, CZ + .0755), (-.2955, CZ + .0755)], -.1125, .1125, 'Strip', 'Strip')
NA, NB = Vector((.338, 0, CZ + .004)), Vector((.455, 0, CZ + .118))          # nicho: tabuleiro inclinado com moldura
nd = (NB - NA).normalized(); nn = Vector((-nd.z, 0, nd.x)); NL = (NB - NA).length; ram = lambda u, y, d: NA + nd * u + nn * d + Vector((0, y * (1 + .22 * u / NL), 0))
sheet([[ram(u, y, .000) for y in (-.112, .112)] for u in (-.004, NL)], 'interior', 'interior', nn, .02, .002); sheet([[ram(u, y, .0022) for y in (-.096, -.003, 0, .003, .096)] for u in (.022, NL)], 'Gloss', 'Gloss', nn, 0, 0)
for s in (1, -1): solid([tuple(ram(u, s * y, d)) for d in (0, .012) for u, y in ((.0, .099), (NL - .006, .099), (NL - .006, .113), (.0, .113))], [[0, 1, 2, 3], [7, 6, 5, 4]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)], 'interior', 'interior', .004)
sheet([[ram(u, y, d) for y, d in ((-.004, .0024), (0, .0062), (.004, .0024))] for u in (.045, NL)], 'interior', 'interior', nn, 0, 0)
slab((-.362, .425), (-.350, CZ - .012), .205, .020, 0, 'Gloss', 'Gloss', .005); slab((-.3745, .438), (-.3632, CZ - .026), .178, .002, 0, 'Screen', 'Screen', 0)

# ---- volante yoke, com a coluna
def steer():
    M = Matrix.Translation((.322, .383, .800)) @ Matrix.Rotation(math.radians(24), 4, 'Y'); n = 60
    # aro em U: duas pegas e a barra de baixo (y, z); as pontas de cima dobram para dentro
    U = spline([(.118, .092), (.146, .102), (.170, .098), (.184, .074), (.189, .030), (.187, -.020), (.176, -.064), (.150, -.098), (.105, -.110), (.050, -.112), (0, -.112)], 6); U = np.concatenate([U, (U * [-1, 1])[::-1][1:]]); T = np.gradient(U, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); R = []
    for i, ((y, z), (ty, tz)) in enumerate(zip(U, T)):
        e = min(i, len(U) - 1 - i) / 8; g = min(1, .55 + .45 * e); a_, b_ = .0165 * g, .0205 * g; R.append([tuple(M @ Vector((b_ * math.sin(t) + .006 * abs(z), y + a_ * math.cos(t) * -tz, z + a_ * math.cos(t) * ty))) for t in [2 * math.pi * k / 12 for k in range(12)]])
    loft(R, 'Yoke', 'Yoke', ang=60)
    def plate(poly, x0, x1, g='Yoke', m='Yoke', b=.006):
        k = len(poly); solid([tuple(M @ Vector((x, *p))) for x in (x0, x1) for p in poly], [list(range(k)), list(range(2 * k - 1, k - 1, -1))] + [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)], g, m, b)
    plate([(-.046, -.036), (.046, -.036), (.062, -.010), (.071, .062), (.060, .082), (0, .087), (-.060, .082), (-.071, .062), (-.062, -.010)], -.022, .030, b=.010)          # almofada
    for q in (1, -1):
        plate([(q * .058, .006), (q * .180, .030), (q * .180, .084), (q * .120, .092), (q * .062, .080)], .000, .022, 'InteriorDecor', 'InteriorDecor', .005); plate([(q * .066, .003), (q * .178, .0255), (q * .178, .0230), (q * .066, .0005)], -.001, .004, 'Strip', 'Strip', .0006)
        plate(ngon(q * .117, .056, .0105, 20, 0), -.0035, .004, 'Gloss', 'Gloss', .0015); plate([(q * .117 - .0035, .049), (q * .117 + .0035, .049), (q * .117 + .0035, .063), (q * .117 - .0035, .063)], -.0062, -.001, 'Strip', 'Strip', .0012)
    plate([(-.056, -.030), (.056, -.030), (.026, -.108), (-.026, -.108)], .000, .020); plate([(-.034, -.052), (.034, -.052), (.019, -.098), (-.019, -.098)], -.002, .004, 'InteriorDecor', 'InteriorDecor', .001)
    for q in (1, -1): plate([(q * .0565, -.030), (q * .0535, -.030), (q * .0240, -.108), (q * .0270, -.108)], -.002, .004, 'Strip', 'Strip', .0006)
    plate([(-.026, -.1075), (.026, -.1075), (.026, -.1100), (-.026, -.1100)], -.002, .004, 'Strip', 'Strip', .0006)
    C = []                                                                                 # coluna curta, até ao tablier
    for t, w, h, dz in ((.026, .052, .040, 0), (.040, .072, .054, -.004), (.110, .074, .058, -.008), (.150, .062, .050, -.006), (.270, .056, .046, .010)): C.append([tuple(M @ Vector((t, w * math.copysign(abs(math.cos(a)) ** .5, math.cos(a)), dz + h * math.copysign(abs(math.sin(a)) ** .5, math.sin(a))))) for a in [2 * math.pi * k / 24 for k in range(24)]])
    loft(C, 'interior', 'interior', ang=35)
steer()
# ---- câmaras: guarda-lamas, pilar do meio e trás (camaras.py; pedido do Diogo, 31/12/2026)
import model3_skin as _S
def onskin(x, y, z): p = project(F, np.array([[x, y, z]], float), 6); return Vector(p[0]), Vector(nrm(p)[0])
camaras.lateral(onskin, _S.Lateral(models_skin.sp(models_skin.xz(models_skin.K.camara), closed=True, corners=(0, 2, 4)), models_skin.CANTOS_CAM)); camaras.pilar(onskin, -0.3509, -0.4736, 1.228, 0.72); camaras.tras(onskin, -2.45, .090, .8465)
# ---- caixa das câmaras e espelho de dentro
gz = lambda x, y: float(Zr(np.array([x]), np.array([y]))[0]); C_ = .010
CAM = [(.245, .046, .050), (.280, .048, .058), (.325, .057, .057), (.375, .072, .044), (.420, .087, .026), (.448, .087, .010), (.462, .066, .001)]        # x, meia largura, altura
cu = (-1, -.97, -.88, -.70, -.40, 0, .40, .70, .88, .97, 1)
sheet([[Vector((x + C_, w * t, gz(x + C_, w * t) - .006 - d * (1 - abs(t) ** 6))) for t in cu] for x, w, d in CAM], 'interior', 'interior', (0, 0, -1), 0, 0)
sheet([[Vector((x + C_, w * t, gz(x + C_, w * t) - .0045)) for t in cu] for x, w, d in CAM], 'Gloss', 'Gloss', (0, 0, 1), 0, 0)
sheet([[Vector((.245 + C_, .046 * t, gz(.245 + C_, .046 * t) - .006 - k * .050 * (1 - abs(t) ** 6))) for t in cu] for k in (0, 1)], 'interior', 'interior', (-1, 0, 0), 0, 0)
sheet([[Vector((x + C_, w * t, gz(x + C_, w * t) - .0032)) for t in (-1, 0, 1)] for x, w in ((.312, .017), (.358, .029))], 'Lamp', 'Lamp', (0, 0, 1), 0, 0)
ZM = gz(.302 + C_, 0) - .122; rod(Vector((.300 + C_, 0, ZM + .046)), Vector((.345 + C_, 0, ZM + .070)), .030, .024, 'interior', 'interior')
MR = [(-.118, .004), (-.112, .052), (-.104, .060), (.104, .060), (.112, .052), (.118, .004), (.110, -.002), (-.110, -.002)]; mp = lambda y, h, d: (.302 + C_ - h * .16 + d, y, ZM + h)
for dd, k, m in ((0, 1, 'Gloss'), (-.0012, .95, 'Chrome')): solid([mp(y * k, .029 + (h - .029) * k, dd) for y, h in MR] + [mp(y * k * (.93 if m == 'Gloss' else 1), .029 + (h - .029) * k * (.86 if m == 'Gloss' else 1), .018 if m == 'Gloss' else .0005) for y, h in MR], [list(range(8)), list(range(15, 7, -1))] + [[i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i] for i in range(8)], m, m, .002 if m == 'Gloss' else 0)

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
