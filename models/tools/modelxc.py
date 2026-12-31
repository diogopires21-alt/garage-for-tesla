"""Model X (2016–2020) desenhado de raiz (sem modelos de terceiros), com seis lugares.

Medidas da Tesla: 5037 × 1999 (2271 com espelhos) × 1684 mm, 2965 mm entre eixos. As portas, os vidros, o tejadilho, o capô e as luzes são os do
nosso Model X (2021+), porque no carro real também são os mesmos (confirmado em três imagens de estúdio); os para-choques, os cromados, as jantes e o
interior são próprios (modelxc_body.py, modelxc_skin.py, modelxc_lines.py, modelxc_wheels.py e este ficheiro). As imagens serviram só para medir.

Uso:  python models/tools/modelxc.py <saida.glb>
Depois: node models/tools/m3-prep.mjs <saida.glb> src/modelx_classic.glb "Tesla Model X (2016–2020)" (opções em models/work/mxc/go.sh)

Eixos no Blender: +X = frente, +Y = esquerda, Z para cima. Peças da pintura com nome "Paint_<zona>": o cartão lê a zona pelo nome.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from kit import *
import modelxc_skin                                                              # tem de vir primeiro: troca a forma e as peças do 2021+ pelas deste carro
import kit, modelx_skin, modelxc_lines as K
from surf import spline, project
from modelx_body import Ys, YG, F, Zr, WB, TR
from model3_skin import nrm
from modely_skin import sfx
OUT = os.path.abspath(sys.argv[1])

for a in (('Paint', '#e8eaec', .3), ('Cladding', '#484a4d', .60, 0, 1, True), ('Plastic', '#45474a', .62, 0, 1, True), ('Friso', '#1c1d1f', .38, 0, 1, True), ('Gap', '#141415', .9, 0, 1, True), ('Fumado', '#1b1c20', .45, 0, 1, True), ('Lens', '#c8ccd2', .03, 0, .10, True), ('Clear', '#a4a8ae', .16, .4, 1, True), ('Reflector', '#6a6d72', .22, .7, 1, True), ('Fundo', '#0b0b0d', .50, 0, 1, True), ('Boca', '#08080a', .24, 0, 1, True), ('Emblem', '#e2e4e7', .24, .45), ('EmblemDark', '#17181a', .35), ('Gloss', '#060607', .12, 0, 1, True), ('Lamp', '#101114', .12, 0, 1, True), ('Under', '#0b0b0c', .9, 0, 1, True), ('Cromado', '#ced1d5', .20, .68, 1, True), ('Glass', '#0a0d0f', .04, 0, .30, True), ('GlassRoof', '#050607', .05, 0, .88, True),
          ('Tyre', '#2b2b2d', .72), ('Rim', '#4c4e52', .46, .25, 1, True), ('RimDark', '#34363a', .5, .2, 1, True), ('RimCover', '#4b4e53', .40, .45, 1, True), ('RimCap', '#1d1e21', .44, 0, 1, True), ('RimBlack', '#1c1d1f', .34, 0, 1, True), ('RimBarrel', '#1b1c1e', .8, .1, 1, True), ('RimFace', '#6d7075', .34, .6, 1, True), ('RimEdge', '#8d9096', .34, .55), ('RimEdge2', '#7f8287', .30, .55, 1, True), ('DiscDark', '#3b3d40', .5, .5), ('Disc', '#a3a6aa', .42, .6), ('Caliper', '#232427', .42), ('CaliperGrey', '#2b2c2f', .45, .2), ('Chrome', '#c4c6c8', .2, 1), ('HeadLight', '#dfe3ea', .18), ('TailLight', '#7a1015', .14), ('RedLens', '#7d0b10', .15), ('Seats', '#d8d5ce', .55), ('Pele', '#d8d5ce', .55, 0, 1, True), ('Painel', '#d8d5ce', .6, 0, 1, True), ('SeatsInsert', '#c9c6bf', .85), ('Ceu', '#262628', .95, 0, 1, True), ('Nogueira', '#4a3226', .42, 0, 1, True),
          ('interior', '#1f2022', .75, 0, 1, True), ('InteriorDecor', '#3a3b3e', .8), ('Trama', '#2c2d30', .95, 0, 1, True), ('Yoke', '#161719', .5), ('Ambient', '#26272a', .4), ('Screen', '#07080a', .12), ('Strip', '#c9ccd0', .35)): mat(*a)
import camaras                                                                             # regista os materiais das câmaras, usados também pela chapa
MATS['Piping'] = MATS['Seats']

def pele():
    """peças da chapa; com MX_PELE=ficheiro guarda-as e só as refaz quando os ficheiros do desenho mudam"""
    import pickle; f = os.environ.get('MXC_PELE'); d = os.path.dirname(os.path.abspath(__file__)); src = [os.path.join(d, n) for n in ('modelxc_skin.py', 'modelxc_body.py', 'modelxc_lines.py', 'modelxc_tab.json', 'modelx_skin.py', 'modelx_body.py', 'modelx_arc.json', 'surf.py', 'model3_skin.py', 'modely_skin.py', 'models_skin.py')]
    if f and os.path.exists(f) and os.path.getmtime(f) > max(map(os.path.getmtime, src)): return pickle.load(open(f, 'rb'))
    R = modelxc_skin.build(); f and pickle.dump(R, open(f, 'wb')); return R
# ---------------------------------------------------------------- chapa, vidros e luzes
for (n, m), (V, T, N) in pele().items():
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); ok = np.linalg.norm(f, axis=1) > 1e-11; T, f = T[ok], f[ok]
    z = np.linalg.norm(N, axis=1) < .5                                               # peças sem normais (forros): as da face
    if z.any(): k = np.zeros_like(N); f_ = f / np.linalg.norm(f, axis=1, keepdims=True); [np.add.at(k, T[:, i], f_) for i in range(3)]; N = np.where(z[:, None], k, N)
    N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); me = bpy.data.meshes.new(n); me.from_pydata(V.tolist(), [], T.tolist()); me.update(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.normals_split_custom_set_from_vertices(N.tolist())
    me.materials.append(MATS[m]); o = bpy.data.objects.new(n, me); scn.collection.objects.link(o)

# ---------------------------------------------------------------- espelhos: caixa pintada, espelho atrás, pé preto (largura oficial com espelhos: 2271 mm)
PM = spline([(0, 0), (0, .050), (.001, .086), (.012, .101), (.044, .107), (.084, .100), (.122, .079), (.152, .047), (.171, .018), (.178, 0)], 4, corners=(0,))      # perfil em cunha, da traseira (0) para a frente
for s in (1, -1):
    R = []; ya, yl = .915, .2205
    for k in range(25):
        t = k / 24; y = ya + yl * (t - .10 * math.sin(2 * math.pi * t) / (2 * math.pi) * 3); u = (y - ya) / yl; e = max(0, 1 - ((abs(u - .34) / (.34 if u < .34 else .66)) ** 2.8)) ** (1 / 2.2); sx, sz = .42 + .58 * e, .20 + .80 * e
        R.append([(.692 - .070 * u + .012 * (1 - e) + x * sx - .012 * u * (x > .02), s * y, 1.058 + .010 * u + z * sz * 1.22) for x, z in PM])
    loft(R, 'Paint_body', 'Paint', ang=50)
    B = [(.810, .805, 1.000, 1.024, 1.052), (.845, .790, .985, 1.034, 1.058), (.885, .745, .940, 1.044, 1.063), (.930, .694, .880, 1.048, 1.067), (1.000, .672, .858, 1.052, 1.071), (1.080, .648, .812, 1.057, 1.074), (1.122, .650, .768, 1.064, 1.074)]     # base preta, do pé até à ponta
    loft([[(a, s * y, z0 + .004), (a + .004, s * y, z0), (b - .010, s * y, z0), (b, s * y, z0 + .006), (b - .002, s * y, z1), (a, s * y, z1)] for y, a, b, z0, z1 in B], 'Cromado', 'Cromado', ang=50)
    g = [(.886, .966, 1.016), (.904, .964, 1.045), (.944, .965, 1.058), (.995, .967, 1.057), (1.040, .969, 1.040), (1.072, .972, 1.008)]; g = [(ya + (y - .872) * .991, 1.058 + (a - .957) * 1.22, 1.058 + (b - .957) * 1.22) for y, a, b in g]
    for x, d, m in ((.6910, 0, 'Gloss'), (.6893, .006, 'Chrome')): pts = [(x - .070 * (y - ya) / yl, s * y, a + d) for y, a, b in g] + [(x - .070 * (y - ya) / yl, s * y, b - d) for y, a, b in g[::-1]]; solid(pts, [list(range(12))[::-s]], m, m)

# ---------------------------------------------------------------- aileron de trás: asa fina assente em dois pés, pintada por cima, com a terceira luz de travão
AY = np.array(sorted({round(s * v, 5) for s in (1, -1) for v in [*np.linspace(0, .48, 17), *(.48 + .068 * np.sin(np.linspace(0, math.pi / 2, 12))), .5478]})); fx_ = lambda y: -2.386 + .30 * y * y; tx_ = lambda y: -2.548 + .26 * y * y; az = lambda y: 1.3315 - .062 * y * y - .30 * max(0, abs(y) - .45) ** 2
def asa(y):
    e = math.sqrt(max(0, 1 - (max(0, abs(y) - .48) / .0682) ** 2)); c, t = fx_(y) - .034 * (1 - e), tx_(y) + .060 * (1 - e); z = az(y); h = .0095 * e
    top = [(c, z - .0100), (c - .010, z - .0100 + h * .9), (c - .045, z - .0020 + h * .5), (c - .095, z + .0020 + h * .10), (t + .006, z + .0045), (t, z + .0025)]; bot = [(t, z + .0025 - .0120 * e), (t + .018, z + .0020 - .0130 * e), (c - .080, z - .0125 * e), (c - .030, z - .0100 - .0035 * e), (c - .006, z - .0100 - .0025 * e)]; return top, bot
def pele_asa(k, g, m, d): G = [asa(y)[k] for y in AY]; sheet([[Vector((G[j][i][0], AY[j], G[j][i][1])) for j in range(len(AY))] for i in range(len(G[0]))], g, m, d, 0, 0)
loft([[(x, y, z - .0022) for x, z in asa(y)[0]] + [(x, y, z) for x, z in asa(y)[1]] for y in AY], 'Gloss', 'Gloss', ang=40); pele_asa(0, 'Paint_body', 'Paint', (0, 0, 1))
sheet([[Vector((tx_(y) - .0008, y, az(y) + d)) for y in np.linspace(-.26, .26, 21)] for d in (-.0005, -.0080)], 'RedLens', 'RedLens', (-1, 0, 0), 0, 0)
for s in (1, -1): loft([[(x + dx * (1 - .25 * k), s * (y + dy), z) for dx, dy in ((.036, -.006), (.036, .006), (-.030, .007), (-.034, 0), (-.030, -.007))] for k, (x, y, z) in enumerate(((-2.272, .500, 1.246), (-2.300, .498, 1.276), (-2.352, .492, 1.3055)))], 'Gloss', 'Gloss', ang=50)

# ---------------------------------------------------------------- rodas: três desenhos (modelxc_wheels.py), cinco opções; o cartão mostra a escolhida
import modelxc_wheels as W
WHEELS = W.build()

# ---------------------------------------------------------------- símbolo na boca do nariz e letras TESLA na barra de trás
from lettering import glyphs
from model3_wheels import emblem
def onx(y, z, s, d): x = float(sfx(np.array([y]), np.array([z]), s)[0]); q = nrm(np.array([[x, y, z]]))[0]; return Vector((x, y, z)) + Vector(q) * d, Vector(q)
ZE = (K.emblema[0][2] + K.emblema[1][2]) / 2; HE = K.emblema[0][2] - K.emblema[1][2]
import model3_wheels as MW
def simbolo(M, h, m, t):
    """o T da Tesla, com a haste em muitos pontos: a chapa curva ali e, a direito, a haste ficava enterrada"""
    H = [(.150 * (1 - k / 14), .235 - .735 * k / 14) for k in range(1, 14)]; bar = [(x, .50 - .36 * x * x) for x in np.linspace(-.5, .5, 15)] + [(x, .425 - .36 * x * x) for x in np.linspace(.475, -.475, 15)]
    L = [(-.455, .315), (-.33, .355), (-.18, .378), (-.075, .384), (0, .30), (.075, .384), (.18, .378), (.33, .355), (.455, .315), (.40, .235), (.30, .245), (.185, .262), (.150, .235)]
    def peca(q):
        n = len(q); lo = [tuple(M(x * h, y * h)[0] - M(x * h, y * h)[1] * .002) for x, y in q]; up = [tuple(M(x * h, y * h)[0] + M(x * h, y * h)[1] * t) for x, y in q]; return lo, up, n
    bm = bmesh.new()
    def tira(A, B):
        """faixa entre duas linhas com o mesmo número de pontos, com os lados"""
        V = [[[bm.verts.new(M(x * h, y * h)[0] + M(x * h, y * h)[1] * d) for x, y in l] for l in (A, B)] for d in (t, -.002)]
        for i in range(len(A) - 1):
            bm.faces.new((V[0][0][i], V[0][0][i + 1], V[0][1][i + 1], V[0][1][i]))
            for k in (0, 1): bm.faces.new((V[0][k][i], V[0][k][i + 1], V[1][k][i + 1], V[1][k][i]))
        for i in (0, -1): bm.faces.new((V[0][0][i], V[0][1][i], V[1][1][i], V[1][0][i]))
    tira(bar[:15], bar[15:][::-1]); X = np.linspace(-.455, .455, 27); topo = np.interp(X, *zip(*L[:9])); baixo = np.interp(X, [-.455, -.40, -.30, -.185, -.150, 0, .150, .185, .30, .40, .455], [.315, .235, .245, .262, .235, .235, .235, .262, .245, .235, .315]); tira(list(zip(X, topo)), list(zip(X, np.minimum(baixo, topo - .001))))
    tira([(-x, y) for x, y in [(.150, .236)] + H + [(.004, -.50)]], [(.150, .236)] + H + [(.004, -.50)]); MW.orient(bm, M(0, 0)[1]); MW.finish(bm, m, m, merge=False)
simbolo(lambda u, v: onx(u, ZE + v, 1, -.0072 - .0040 * min(1, max(0, .5 + v / HE))), HE * .98, 'Cromado', .0045)
ZT = .5 * (K.c_marca_t[0][2] + K.c_marca_t[1][2]); simbolo(lambda u, v: onx(u, ZT + v, -1, .0012), (K.c_marca_t[0][2] - K.c_marca_t[1][2]) * 1.02, 'Cromado', .0042)          # e na tampa da mala
def risco(poly, d, s, m, t=.0016):
    """sólido fino assente na chapa: poly em (y, z)"""
    n = len(poly); lo = [tuple(onx(y, z, s, d - .0015)[0]) for y, z in poly]; up = [tuple(onx(y, z, s, d + t)[0]) for y, z in poly]; solid(up + lo, [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], m, m)
def letra(poly):
    """letra em relevo na face da barra de trás: poly em (y, altura a partir do meio)"""
    def p(y, v, d): zt, zb, k = modelx_skin._bz(y); u = (zt - (LZC + v)) / (zt - zb); o = float(np.interp(u, *zip(*modelx_skin.BSEC[1:-1]))); return tuple(modelx_skin.barra_p(y, u, o + d))
    a, b, c, d = [np.array(q) for q in poly]; sheet([[Vector(p(*((a * (1 - s) + b * s) * (1 - t) + (d * (1 - s) + c * s) * t), .0014)) for s in np.linspace(0, 1, 7)] for t in np.linspace(0, 1, 7)], 'LetraX', 'EmblemDark', (-1, 0, 0), .0032, 0)
VM = .5; LZC = 1.0480                                                                                 # letras a meio da barra
for k, ch in enumerate('TESLA'):
    yc, h, w = .224 - .112 * k, .0205, .0270
    for g in glyphs(.17)[ch]: q = [(g[1], g[2]), (g[3], g[2]), (g[3], g[4]), (g[1], g[4])] if g[0] == 'r' else list(g[1:]); letra([(yc + (.5 - u) * w, (v - VM) * h) for u, v in q])
def palavra(t, y0, y1, z0, h, st=.24):
    """letras cromadas baixas e largas na tampa, da esquerda para a direita (traços direitos, desenhados aqui)"""
    S_ = st * .62; G = {'M': [(0, 0, S_, 1), (1 - S_, 0, 1, 1), [(0, 1), (S_ * 1.1, 1), (.5 + S_ * .45, .22), (.5 - S_ * .45, .22)], [(1 - S_ * 1.1, 1), (1, 1), (.5 + S_ * .45, .22), (.5 - S_ * .45, .22)]], 'O': [(0, .12, S_, .88), (1 - S_, .12, 1, .88), (.10, 1 - st, .90, 1), (.10, 0, .90, st)], 'D': [(0, 0, S_, 1), (1 - S_, .14, 1, .86), (0, 1 - st, .88, 1), (0, 0, .88, st)],
        'E': [(0, 0, S_, 1), (0, 1 - st, .92, 1), (0, .5 - st / 2, .78, .5 + st / 2), (0, 0, .96, st)], 'L': [(0, 0, S_, 1), (0, 0, .94, st)], 'X': [[(0, 1), (S_ * 1.3, 1), (1, 0), (1 - S_ * 1.3, 0)], [(1 - S_ * 1.3, 1), (1, 1), (S_ * 1.3, 0), (0, 0)]]}
    n = len(t); ks = np.cumsum([0] + [.45 if ch == ' ' else 1. for ch in t]); c = (y0 - y1) / (ks[-1] - .20); w = c * .80
    for k, ch in zip(ks, t):
        for g in G.get(ch, ()): q = [(g[0], g[1]), (g[2], g[1]), (g[2], g[3]), (g[0], g[3])] if isinstance(g, tuple) else g; risco([(y0 - k * c - u * w, z0 + v * h) for u, v in q], .0004, -1, 'Cromado', .0022)
palavra('MODEL X', .588, .386, .7735, .0185)

# ---------------------------------------------------------------- fundo do carro
DZ = .155                                                                                    # quanto o interior está mais alto do que no Model S
FL = .255 + DZ
box(-1.070, 1.02, -.82, .82, .178, .21, 'Under', 'Under'); box(-2.20, 2.12, -.60, .60, .235, .27, 'Under', 'Under'); box(-2.42, -2.15, -.52, .52, .300, .34, 'Under', 'Under'); [box(-2.350, -2.180, *sorted((s * .50, s * .735)), .262, .34, 'Under', 'Under') for s in (1, -1)]
for s in (1, -1): box(-2.16, -1.96, *sorted((s * .55, s * .74)), .270, .30, 'Under', 'Under'); box(1.95, 2.10, *sorted((s * .55, s * .74)), .245, .28, 'Under', 'Under')
box(2.12, 2.24, -.52, .52, .24, .48, 'Under', 'Under')

# ---------------------------------------------------------------- interior
from modely_skin import lado
_w = {}
def wall(x, z):
    """parede de dentro: 6 cm para dentro da chapa verdadeira"""
    k = (round(x, 3), round(min(max(z, .50), 1.12), 3))
    if k not in _w: _w[k] = float(lado(np.array([k[0]]), np.array([k[1]]))[0]) - .060
    return _w[k]
BL = sorted([(-2.10, 1.290), (-1.90, 1.262)] + [(p[0], p[2]) for p in K.dlo_b[1:] if p[0] > -1.80] + [(.80, 1.033), (1.10, 1.020)]); BX, BZ = zip(*BL)          # linha de baixo dos vidros
up = lambda x: float(np.interp(x, BX, BZ)); LZ = lambda x: up(x) - float(np.interp(x, [-1.4, -.45, .1, .52], [.062, .060, .058, .054]))          # LZ: linha cromada e de luz das portas, seguida da do tablier
XSI = (-1.40, -1.20, -1.02, -.75, -.50, -.30, .05, .25, .45, .58, .72, .84, .94)
sheet([[Vector((x, y, FL)) for y in (-.84, 0, .84)] for x in (.98, -1.10)], 'interior', 'interior', (0, 0, 1), 0, 0)
sheet([[Vector((x, y, z)) for y in (-.84, 0, .84)] for x, z in ((-1.08, FL), (-1.10, .47), (-2.05, .47))], 'interior', 'interior', (0, 0, 1), 0, 0)
for s in (1, -1):
    sheet([[Vector((x, s * y, z)) for y, z in ((.80, .24), (.80, FL), (wall(x, FL) + .004, FL))] for x in (1.000, *[q for q in XSI[::-1] if q > -1.05], -1.06)], 'interior', 'interior', (0, 0, 1), 0, 0)      # soleira
    sheet([[Vector((x, s * y, z)) for x, y in ((1.000, .56), (1.000, wall(1.00, z) - (.02 if z < .35 else -.004)), (.930, wall(.93, z) - (.02 if z < .35 else -.004)))] for z in (.24, .50, .70, .88, 1.00)], 'interior', 'interior', (-1, 0, 0), 0, 0)      # lados dos pés
    sheet([[Vector((-2.04, s * y, z)) for y in (0, .4, .60 if z < .95 else min(.78, wall(-2.04, z) + .01) - (.10 if z > 1.10 else .04 if z > 1.0 else 0))] for z in (.26, .70, .945, .955, 1.05, 1.14)], 'interior', 'interior', (1, 0, 0), 0, 0)      # atrás dos bancos
iny = lambda x, z, d: float(YG(np.array([x]), np.array([z]))[0]) - d
yl_ = lambda x: float(np.interp(x, YX, YV))          # linha de luz das portas, por dentro da chapa: uma curva só
YX = np.linspace(-2.0, 1.02, 44); YV = np.array([min(wall(x, z) for z in (.86, .93, LZ(x))) - .010 for x in YX]); YV = np.convolve(np.pad(YV, 3, mode='edge'), np.ones(7) / 7, 'valid')
for s in (1, -1):                                                                         # portas: cimo escuro, nogueira, linha cromada e de luz, faixa clara, tecido e apoio com a pega
    sheet([[Vector((x, s * wall(x, z), z)) for x in XSI] for z in (FL, .60, .80)] + [[Vector((x, s * (wall(x, .93) - .004), .93)) for x in XSI], [Vector((x, s * (yl_(x) + .008), LZ(x))) for x in XSI], [Vector((x, s * (yl_(x) + .004 if x > -1.30 else min(yl_(x) + .004, iny(x, up(x), .030))), LZ(x) + .043)) for x in XSI], [Vector((x, s * iny(x, up(x), .040), up(x) - .006)) for x in XSI], [Vector((x, s * iny(x, up(x) + .012, .028), up(x) + .012)) for x in XSI]], 'interior', 'interior', (0, -s, 0), 0, 0)
    XQ = (-1.46, -1.56, -1.70, -1.86, -2.03)                                             # canto atrás da porta
    low = lambda z: [Vector((-1.38, s * (wall(-1.38, z) + .004), z)), Vector((-1.40, s * .595, z))] + [Vector((x, s * .595, z)) for x in XQ]
    mid = lambda z, d: [Vector((-1.38, s * (wall(-1.38, z) + .004), z)), Vector((-1.40, s * (wall(-1.40, z) - d), z))] + [Vector((x, s * (min(.84, wall(x, z)) - d), z)) for x in XQ]
    top = lambda e, d: [Vector((x, s * iny(x, up(x), d), up(x) + e)) for x in (-1.38, -1.40, *XQ)]
    sheet([low(FL), low(.70), low(.96), mid(.99, .05), mid(1.06, .05), top(-.05, .050), top(.004, .030)], 'interior', 'interior', (0, -s, 0), 0, 0)
    XH = np.linspace(-1.000, -1.420, 15); zh = lambda x: .40 + math.sqrt(max(.03, .495 ** 2 - (x + 1.4825) ** 2))          # cava da roda ao lado dos bancos do meio: acompanha a roda (era uma caixa a direito, que entrava pelo banco; Diogo, 29/12/2026)
    sheet([[Vector((x, s * .612, FL)) for x in XH], [Vector((x, s * .612, max(FL + .01, zh(x) - .030))) for x in XH], [Vector((x, s * .622, max(FL + .02, zh(x) - .008))) for x in XH], [Vector((x, s * .645, zh(x))) for x in XH], [Vector((x, s * .74, zh(x) + .012)) for x in XH], [Vector((x, s * (wall(x, zh(x)) + .010), zh(x) + .020)) for x in XH]], 'interior', 'interior', (0, -s, .3), 0, 0)
    for xa, xb, front in ((-.20, .84, True), (-1.34, -.46, False)):
        X = lambda f: lerp(xa, xb, f); kz = lambda x, z: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (z - .78) / (LZ(x) - .78)))); w = lambda x, z, d: Vector((x, s * (lerp(wall(x, min(z, .85)), yl_(x) + .004, kz(x, z)) - d), z)); it = lambda f, *q: float(np.interp(f, *zip(*q))); ff = [k / 20 for k in range(21)]; xe = .515 if front else -.48          # do meio da porta para a linha de luz, numa curva só
        q = lambda x, dz, d: Vector((x, s * (yl_(x) - d), LZ(x) + dz)); xl = [lerp(xa, xe, k / 14) for k in range(15)]
        sheet([[q(x, .036, .004) for x in xl], [q(x, .008, .0075) for x in xl]], 'Nogueira', 'Nogueira', (0, -s, .2), .006, .0008)
        sheet([[q(x, .0075, .0085) for x in xl], [q(x, .0025, .0095) for x in xl]], 'Strip', 'Strip', (0, -s, 0), .006, 0)
        zb = lambda f: it(f, (0, .815), (.18, .815), (.40, .850), (.62, .895), (.85, .925), (1, .935)) if front else it(f, (0, .870), (.30, .860), (.60, .880), (.85, .925), (1, .945))          # faixa clara: larga atrás, a afinar para a frente
        fx = [f for f in ff if X(f) <= xe + .001]; sheet([[w(X(f), lerp(LZ(X(f)) - .006, zb(f), v), d) for f in fx] for v, d in ((0, .012), (.06, .020), (.25, .024), (.45, .026), (.70, .025), (.92, .022), (1, .014))], 'Painel', 'Painel', (0, -s, 0), .008, .001)
        sheet([[w(X(f), lerp(zb(f) - .004, .690, v), d) for f in ff] for v, d in ((0, .012), (.5, .015), (1, .012))], 'Trama', 'Trama', (0, -s, 0), .006, .0006)
        SEC = []                                                                           # apoio de braço, que sobe e afina até à pega
        for f, z, h, o0, o1 in ((.03, .590, .030, .010, .050), (.06, .590, .040, .006, .070), (.20, .592, .042, .004, .078), (.42, .596, .040, .004, .080), (.56, .606, .036, .010, .080), (.66, .632, .031, .024, .078), (.74, .668, .027, .034, .074), (.80, .702, .023, .036, .070), (.845, .726, .018, .026, .058), (.87, .738, .012, .012, .040)):
            y0 = wall(X(f), z + .165); c, r = (o0 + o1) / 2, (o1 - o0) / 2; SEC.append([(X(f) - .10 * h * math.sin(t), s * (y0 - c - r * math.copysign(abs(math.cos(t)) ** .55, math.cos(t))), z + .165 + h * math.copysign(abs(math.sin(t)) ** .55, math.sin(t))) for t in [2 * math.pi * k / 20 for k in range(20)]])
        loft(SEC, 'InteriorDecor', 'InteriorDecor', ss=1)
        fa, fb = .47, .60; y0 = wall(X(fa), .795); solid([(X(f), s * (y0 - o), z + (f - fa) * .10) for z in (.798, .805) for f, o in ((fa, .018), (fb, .030), (fb, .064), (fa, .064))], [[0, 1, 2, 3], [7, 6, 5, 4]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)], 'Gloss', 'Gloss', .002)          # botões dos vidros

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
    z0 = .462 + DZ
    pad3([(0, .240, .016, .125, .040, .180, .020, -.02), (.25, .256, .020, .148, .046, .170, .034, -.01), (.55, .260, .020, .158, .048, .166, .028, -.01), (.78, .254, .018, .154, .044, .176, .010, -.01), (.90, .246, .016, .138, .040, .178, .004, -.02), (.965, .240, .016, .113, .038, .174, .001, -.035), (1, .232, .016, .085, .036, .168, 0, -.05)], flat(x - .03, x + .50, z0), y, seams=(.36, .74), n=15)
    pad3([(0, .232, .018, .058, .050, .150, .034, .095), (.12, .254, .021, .080, .058, .146, .050, .11), (.32, .266, .022, .086, .060, .134, .054, .108), (.52, .256, .021, .074, .058, .106, .044, .100), (.68, .240, .019, .060, .054, .082, .028, .090), (.80, .216, .017, .049, .048, .076, .012, .082), (.90, .182, .016, .039, .042, .074, .004, .074), (.96, .150, .015, .030, .036, .070, .001, .066), (1, .122, .013, .014, .030, .062, 0, .052)], spine([(0, x - .05, z0 + .10), (.40, x - .115, z0 + .33), (.75, x - .165, z0 + .520), (1, x - .192, z0 + .645)]), y, seams=(.60,), n=17)
    head3((x - .190, z0 + .600), math.radians(4), y, [(-.02, .080, .022, 0), (-.012, .104, .038, 0), (.03, .120, .052, .003), (.09, .122, .057, .008), (.15, .108, .053, .010), (.195, .090, .045, .008), (.222, .074, .034, .004), (.234, .056, .020, -.001), (.238, .028, .010, -.002)])
    if x > -.6: box(x + .0, x + .42, y - .19, y + .19, FL, z0 + .05, 'interior', 'interior', .015)
    else: loft([[(x + .20 + a * k, y + b * k, z) for a, b in ((.16, .12), (.16, -.12), (-.16, -.12), (-.16, .12))] for k, z in ((1.05, FL), (1.0, FL + .025), (.50, FL + .06), (.46, z0 - .05), (1.0, z0 + .005), (1.05, z0 + .045))], 'interior', 'interior', ang=50)
    so = 1 if y > 0 else -1
    prism([(x - .03, z0 + .05), (x + .46, z0 + .060), (x + .43, z0 - .045), (x + .01, z0 - .055)], y + so * .222, y + so * .246, 'interior', 'interior', .008)
    # costas do banco: concha escura, como no carro
    q = [(0, .200, -.075), (.10, .222, -.118), (.30, .230, -.146), (.52, .220, -.176), (.68, .195, -.204), (.76, .170, -.214), (.80, .120, -.220)]; G = []
    for t, w, o in q: G.append([Vector((x + o - .020 * (1 - abs(u) ** 3) + .012 * abs(u) ** 6, y + u * w, z0 + .09 + t * .575)) for u in np.linspace(-1, 1, 15)])
    sheet(G, 'interior', 'interior', (-1, 0, 0), 0, 0)
SX = -.215
for y in (.385, -.385): front_seat(SX, y)
for y in (.372, -.372): front_seat(-1.105, y)          # segunda fila: dois bancos soltos, iguais aos da frente, cada um no seu pé

RX, RZ = -1.745, .625                                                                         # terceira fila: dois lugares
rear_line = spine([(0, RX + .0, RZ + .10), (.5, RX - .075, RZ + .330), (1, RX - .150, RZ + .580)])
for y in (.255, -.255):
    pad3([(0, .236, .014, .118, .03, .170, .012, -.02), (.30, .240, .016, .138, .032, .170, .022, -.01), (.60, .240, .016, .146, .032, .176, .018, -.01), (.80, .238, .014, .138, .03, .186, .006, -.01), (.91, .234, .014, .124, .03, .184, .002, -.03), (.97, .230, .014, .100, .03, .180, 0, -.045), (1, .224, .014, .076, .03, .174, 0, -.06)], flat(RX - .02, RX + .430, RZ), y, seams=(.32, .66), n=14)
    pad3([(0, .230, .034, .046, .014, .172, .020, .06), (.14, .238, .036, .056, .014, .172, .028, .07), (.50, .240, .036, .052, .016, .152, .026, .075), (.72, .232, .034, .046, .020, .118, .016, .072), (.88, .214, .028, .038, .024, .096, .006, .066), (.96, .190, .024, .029, .024, .088, .001, .058), (1, .165, .020, .016, .022, .080, 0, .044)], rear_line, y, seams=(.62,), n=14)
    head3((RX - .150, RZ + .545), math.radians(3), y, [(-.03, .078, .022, 0), (-.02, .100, .036, 0), (.025, .116, .048, .004), (.075, .117, .051, .006), (.125, .104, .047, .007), (.158, .088, .038, .004), (.175, .068, .024, 0), (.180, .036, .010, -.001)])
box(RX - .02, RX + .40, -.50, .50, .47, RZ + .06, 'interior', 'interior', .02)
CH = ((RX - .165, RZ + .515, .60), (-2.04, 1.110, .60), (-2.16, 1.115, .585), (-2.28, 1.120, .555), (-2.37, 1.120, .50))          # tapa a bagageira, dos bancos ao vidro de trás
sheet([[Vector((x, y * k, z - .045 * abs(y) ** 3)) for y in (-1, -.75, -.4, 0, .4, .75, 1)] for x, z, k in CH], 'interior', 'interior', (0, 0, 1), 0, 0)
for s in (1, -1): sheet([[Vector((x, s * k * .98, z - .045)), Vector((x, s * min(.80, float(YG(np.array([x]), np.array([z + d]))[0]) - .045), z + d))] for (x, z, k), d in zip(CH[:4], (.060, .070, .075, .060))], 'interior', 'interior', (0, 0, 1), 0, 0)
_VB = sorted((abs(q[1]), q[0]) for q in K.vidro_b)
def fundo_mala():
    """forro da ponta da bagageira: segue a traseira por dentro, do piso até ao vidro. Sem ele via-se a rua pela chapa, atrás da terceira fila (Diogo, 29/12/2026)"""
    from modely_skin import sfx as _s
    def cimo(x, y):
        z = np.linspace(1.45, 1.0, 226); f = F(np.stack([np.full(226, x), np.full(226, y), z], 1)); return float(z[int(np.argmax(f < 0))])
    G = []
    for y in np.r_[np.linspace(0, .60, 13), .65, .70, .74, .78]:
        x0 = float(_s(np.array([y]), np.array([1.13]), -1)[0]) + .035; xg = max(float(np.interp(y, *zip(*_VB))) + .030, x0 + .05); G.append([(x0 + .05, y, .97), (x0, y, 1.04)] + [(x, y, max(1.08, cimo(x, y) - .016)) for x in np.linspace(x0, xg, 7)])
    e = [(-2.262, lado(np.array([-2.262]), np.array([max(z, 1.06)]))[0] - .035, z) for z in (.97, 1.04, 1.10, 1.12, 1.14, 1.16, 1.18, 1.19, 1.20)]; G.append([(q[0], min(q[1], .87), q[2]) for q in e])
    for s_ in (1, -1): sheet([[Vector((q[0], s_ * q[1], q[2])) for q in col] for col in G], 'interior', 'interior', (1, 0, 0), 0, 0)
fundo_mala()
sheet([[Vector((RX - .155, y, z)) for y in (-.60, .60)] for z in (.47, RZ + .53)], 'interior', 'interior', (1, 0, 0), 0, 0)
sheet([[Vector((x, y, z)) for y in (-.47, .47)] for x, z in ((RX - .03, RZ + .04), (RX - .140, RZ + .47))], 'interior', 'interior', (1, 0, 0), 0, 0)

# ---- tablier: prateleira até ao para-brisas, nogueira, linha cromada com a luz, faixa clara, parte de baixo escura
def tecto(x, y):
    """altura da chapa ou do vidro por cima do ponto"""
    lo, hi = .80, 1.72
    for _ in range(30): m = (lo + hi) / 2; lo, hi = (m, hi) if F(np.array([[x, y, m]]))[0] < 0 else (lo, m)
    return lo
XD = .497; YE = yl_(.520); ZD = LZ(.520); YL = YE * np.sin(np.linspace(-1, 1, 45) * math.pi / 2); XF = lambda y: XD + .023 * (abs(y) / YE) ** 3          # frente do tablier; YE, ZD: onde a linha encontra a das portas
def shelf(rows, g, m, d, depth=.006, bevel=0, ys=YL): sheet([[Vector((XF(y) + x, y * k, ZD + z)) for y in ys] for x, z, k in rows], g, m, d, depth, bevel)
XW = lambda y: 1.300 - .150 * (abs(y) / .78) ** 2.2; ZW = lambda y: min(1.112 - .012 * (y / .78) ** 2, tecto(XW(y), y) - .014)          # beira da frente da prateleira, junto ao para-brisas
rows = []
for t, dz in ((0, -.012), (.06, .003), (.35, .006), (.75, .003), (1, 0)): rows.append([Vector((lerp(XF(y) + .055, XW(y), t), y, min(lerp(ZD + .078, ZW(y), min(1, t * 1.2)) + dz - (.040 if t < .1 and abs(y - .385) < .225 else 0), tecto(lerp(XF(y) + .055, XW(y), t), y) - .012))) for y in YL])
sheet(rows, 'interior', 'interior', (0, 0, 1), 0, 0)
sheet([[Vector((XW(y) + a, y, z)) for y in YL for z in [f(y)]] for a, f in ((-.002, lambda y: ZW(y) - .02), (.002, lambda y: tecto(XW(y) + .002, y) - .004))], 'interior', 'interior', (-1, 0, 0), 0, 0)          # tapa a fresta entre o tablier e o capô
sheet([[Vector((XW(y) + .004, y, z)) for y in YL] for z in (.24, .75, .97)] + [[Vector((XW(y) + .004, y, ZW(y) - .001)) for y in YL]], 'interior', 'interior', (-1, 0, 0), 0, 0)
for s in (1, -1): sheet([[Vector((1.000, s * y, .98)) for y in (.70, .75, .80, .845)], [Vector((1.000, s * y, tecto(1.000, y) - .012)) for y in (.70, .75, .80, .845)]], 'interior', 'interior', (-1, 0, 0), 0, 0)
baixa = lambda y: .031 * max(0., 1 - max(0., abs(y - .385) / .235 - .93) / .10) if abs(y - .385) < .245 else 0.          # em frente ao mostrador o rebordo baixa, para ele se ver inteiro
YR = np.array(sorted(set(YL.tolist() + np.linspace(.13, .64, 35).tolist()))); sheet([[Vector((XF(y) + x, y, ZD + z - baixa(y) * k)) for y in YR] for x, z, k in ((.053, .067, 1), (.034, .060, 1), (.030, .042, .35))], 'interior', 'interior', (-1, 0, .4), .004, 0)          # rebordo de cima, com a saída de ar por baixo
shelf([(.040, .044, 1), (.044, .034, 1)], 'Gloss', 'Gloss', (-1, 0, 0), .004)
shelf([(.030, .036, 1), (.004, .0085, 1)], 'Nogueira', 'Nogueira', (-1, 0, .6), .006, .0008)
shelf([(.0045, .0085, 1), (-.0005, .0070, 1), (-.0005, .0030, 1)], 'Strip', 'Strip', (-1, 0, .3), .006)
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
# ecrã ao alto, de 17", com o aro cromado: em cima fica encostado ao tablier, em baixo sai para a frente dele
SA, SB = (.402, .768), (.506, 1.114); pe_ = lambda z: SA[0] + (SB[0] - SA[0]) * (z - SA[1]) / (SB[1] - SA[1])
slab((SA[0] + .004, SA[1] - .005), (SB[0] + .004, SB[1] + .004), .268, .016, 0, 'Strip', 'Strip', .005); slab(SA, SB, .260, .016, 0, 'Gloss', 'Gloss', .004); slab((SA[0] - .0088 + .003, SA[1] + .010), (SB[0] - .0088 - .003, SB[1] - .010), .226, .002, 0, 'Screen', 'Screen', 0)
prism([(SA[0] + .012, SA[1]), (.600, .755), (.620, 1.070), (SB[0] + .012, SB[1] - .004)], -.126, .126, 'interior', 'interior', .006)
for s in (1, -1):                                                                         # a faixa do tablier desce em curva até à base do ecrã, dos dois lados
    I_ = spline([(.133, ZD - .003), (.133, ZD - .070), (.133, ZD - .140), (.133, .772)], 6); O_ = spline([(.420, ZD - .092), (.285, ZD - .108), (.190, ZD - .150), (.150, .772)], 6); n = len(I_)
    P_ = lambda u, k: (lambda a, b, t: Vector((lerp(pe_(a[1]) + .006, .492 - .034 * (k / (n - 1)) ** 1.5, t) - .016 * math.sin(math.pi * t), s * lerp(a[0], b[0], t), lerp(a[1], b[1], t))))(I_[k], O_[k], u)
    sheet([[P_(u, k) for u in np.linspace(0, 1, 9)] for k in range(n)], 'Painel', 'Painel', (-1, 0, 0), .012, .001)
    sheet([[Vector((p.x - .001, p.y + s * a, p.z - a * .5)) for a in (-.0005, .0050)] for p in [P_(1, k) for k in range(n)]], 'Strip', 'Strip', (-1, 0, 0), .010, 0)
def ventilacao(y0, y1):
    """saída de ar retangular na faixa de madeira: moldura escura e três lâminas"""
    z0, z1 = ZD + .0100, ZD + .0560; y = np.linspace(y0, y1, 7); X_ = lambda v, d: XF(v) + .020 + d
    sheet([[Vector((X_(v, 0), v, z)) for v in y] for z in (z0, z1)], 'Gloss', 'Gloss', (-1, 0, 0), .016, .002); m = np.linspace(y0 + .008, y1 - .008, 7); sheet([[Vector((X_(v, -.0010), v, z)) for v in m] for z in (z0 + .006, z1 - .006)], 'Under', 'Under', (-1, 0, 0), 0, 0)
    for z in np.linspace(z0 + .012, z1 - .012, 3): sheet([[Vector((X_(v, -.0022), v, z + d)) for v in m] for d in (-.0016, .0016)], 'InteriorDecor', 'InteriorDecor', (-1, 0, .3), .003, 0)
for a, b in ((.625, .745), (.139, .186), (-.262, -.139), (-.745, -.625)): ventilacao(a, b)

# ---- consola baixa: tampa de madeira que corre, dois porta-copos e apoio de braço
CZ = .600 + DZ
prism([(-.345, FL), (.560, FL), (.560, CZ - .004), (-.345, CZ - .008)], -.112, .112, 'interior', 'interior', .010)
for s in (1, -1): sheet([[Vector((x, s * .1160, z + d)) for x, z in ((-.040, CZ - .001), (.15, CZ - .002), (.430, CZ - .002))] for d in (.0050, -.0010)], 'Strip', 'Strip', (0, s, 0), .008, 0)
sheet([[Vector((x, y, CZ)) for y in (-.100, .100)] for x in (.060, .415)], 'Nogueira', 'Nogueira', (0, 0, 1), .010, .001); sheet([[Vector((x, y, CZ + .0012)) for y in (-.092, .092)] for x in (.176, .180)], 'Gap', 'Gap', (0, 0, 1), 0, 0)
loft([[(x, y, z) for x, y in [(-.340, -w), (.040 - .02 * k, -w), (.040 - .02 * k, w), (-.340, w)]] for k, (z, w) in enumerate(((CZ - .02, .104), (CZ + .050, .110), (CZ + .078, .112)))], 'interior', 'interior', ang=35)
sheet([[Vector((x, y, CZ + .0795)) for y in (-.106, .106)] for x in (-.118, -.004)], 'Gloss', 'Gloss', (0, 0, 1), .004, .001)
for y in (.050, -.050): turnz = [(.040, .0815), (.0385, .0830), (.0360, .0815), (.0345, .0800)]; sheet([[Vector((-.061 + rr * math.cos(t), y + rr * math.sin(t), CZ + zz)) for t in np.linspace(0, 2 * math.pi, 33)] for rr, zz in turnz], 'Strip', 'Strip', (0, 0, 1), 0, 0); sheet([[Vector((-.061 + rr * math.cos(t), y + rr * math.sin(t), CZ + .0802)) for t in np.linspace(0, 2 * math.pi, 33)] for rr in (.0350, .0001)], 'Under', 'Under', (0, 0, 1), 0, 0)
prism([(-.338, CZ + .070), (-.124, CZ + .070), (-.126, CZ + .100), (-.142, CZ + .108), (-.322, CZ + .108), (-.338, CZ + .098)], -.108, -.002, 'Pele', 'Pele', .010); prism([(-.338, CZ + .070), (-.124, CZ + .070), (-.126, CZ + .100), (-.142, CZ + .108), (-.322, CZ + .108), (-.338, CZ + .098)], .002, .108, 'Pele', 'Pele', .010)          # apoio de braço em duas tampas
slab((-.356, .500 + DZ), (-.347, CZ + .040), .180, .008, 0, 'Gloss', 'Gloss', .003)

# ---- volante redondo, com a base um pouco direita, e a coluna com as alavancas
def steer():
    M = Matrix.Translation((.322, .383, .812 + DZ)) @ Matrix.Rotation(math.radians(24), 4, 'Y'); n = 72; A = [2 * math.pi * k / n for k in range(n)]
    U = np.array([(.186 * math.cos(a), max(.184 * math.sin(a), -.166 - .010 * math.cos((a - 1.5 * math.pi) * 1.0) ** 2) if math.sin(a) < 0 else .184 * math.sin(a)) for a in A]); from scipy.ndimage import gaussian_filter1d as gf; U = gf(U, 1.6, axis=0, mode='wrap'); T = np.roll(U, -1, 0) - np.roll(U, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True); R = []
    for (y, z), (ty, tz) in zip(U, T): R.append([tuple(M @ Vector((.0165 * math.sin(t), y + .0150 * math.cos(t) * -tz, z + .0150 * math.cos(t) * ty))) for t in [2 * math.pi * k / 12 for k in range(12)]])
    loft(R + [R[0]], 'Yoke', 'Yoke', ang=60)
    def plate(poly, x0, x1, g='Yoke', m='Yoke', b=.006):
        k = len(poly); solid([tuple(M @ Vector((x, *p))) for x in (x0, x1) for p in poly], [list(range(k)), list(range(2 * k - 1, k - 1, -1))] + [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)], g, m, b)
    plate([(-.030, -.058), (.030, -.058), (.058, -.020), (.074, .030), (.066, .052), (.036, .062), (0, .065), (-.036, .062), (-.066, .052), (-.074, .030), (-.058, -.020)], -.020, .030, b=.011)          # almofada, em escudo
    simbolo(lambda u, v: (M @ Vector((-.0212, u, v + .012)), (M.to_3x3() @ Vector((-1, 0, 0))).normalized()), .046, 'Strip', .0012)
    for q in (1, -1):
        plate([(q * .066, .000), (q * .178, .022), (q * .178, .050), (q * .072, .050)], .002, .020); plate([(q * .070, .002), (q * .172, .0225), (q * .172, .0265), (q * .072, .0075)], -.001, .006, 'Strip', 'Strip', .0008); plate([(q * .086, .016), (q * .128, .024), (q * .128, .046), (q * .084, .046)], -.002, .006, 'InteriorDecor', 'InteriorDecor', .002)          # raios dos lados, friso e botões
        plate([(q * .014, -.050), (q * .040, -.050), (q * .034, -.170), (q * .016, -.170)], .000, .016, 'Strip', 'Strip', .003)          # os dois raios prateados de baixo
    plate([(-.015, -.056), (.015, -.056), (.017, -.168), (-.017, -.168)], .004, .014, 'InteriorDecor', 'InteriorDecor', .001)
    C = []                                                                                 # coluna curta, até ao tablier
    for t, w, h, dz in ((.026, .052, .044, 0), (.040, .070, .058, -.004), (.110, .074, .062, -.008), (.150, .062, .052, -.006), (.270, .056, .046, .010)): C.append([tuple(M @ Vector((t, w * math.copysign(abs(math.cos(a)) ** .5, math.cos(a)), dz + h * math.copysign(abs(math.sin(a)) ** .5, math.sin(a))))) for a in [2 * math.pi * k / 24 for k in range(24)]])
    loft(C, 'interior', 'interior', ang=35)
    for y0, y1, z0, z1 in ((.060, .150, -.004, .012), (.060, .135, -.034, -.046), (-.060, -.150, .004, .020)): rod(M @ Vector((.064, y0, z0)), M @ Vector((.058, y1, z1)), .012, .010, 'interior', 'interior'); rod(M @ Vector((.0585, y1 - .020 * (1 if y1 > 0 else -1), z1 - .003)), M @ Vector((.0575, y1 + .006 * (1 if y1 > 0 else -1), z1 + .001)), .0145, .0125, 'Strip', 'Strip')          # alavancas
steer()
# ---- câmaras: guarda-lamas, pilar do meio e trás (camaras.py; pedido do Diogo, 31/12/2026)
import model3_skin as _S
def onskin(x, y, z): p = project(F, np.array([[x, y, z]], float), 6); return Vector(p[0]), Vector(nrm(p)[0])
camaras.lateral(onskin, _S.Lateral(np.array(modelx_skin.xz(modelx_skin.K.camara)), modelx_skin.CANTOS_CAM)); camaras.pilar(onskin, -0.284, -0.3426, 1.434, 0.78); camaras.tras(onskin, -2.55, .090, 1.0240)
# ---- caixa das câmaras e espelho de dentro
gz = lambda x, y: float(Zr(np.array([x]), np.array([y]))[0]); C_ = .150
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
for o in list(scn.objects):                                                       # a carroçaria está 15 mm mais alta em relação às rodas do que no 2021+ (medido nas três vistas de estúdio)
    if o.type == 'MESH' and not o.name.startswith('Wheel_'): o.location.z += .015
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_texcoords=False, export_animations=False)
