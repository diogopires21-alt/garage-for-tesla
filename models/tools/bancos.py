"""Estofos do Model 3 (2024+), desenhados de raiz: cada almofada é um contorno visto de frente, com a altura dada por uma fórmula, as beiras
arredondadas e as costuras vincadas nos sítios medidos em fotografias (arco do meio, costura a direito, costura em diagonal nas abas,
painel do encosto de cabeça). As fotografias serviram só para ver e medir."""
import numpy as np, bpy
from kit import *
import kit
from surf import Mesh, split, refine, dist, inside, poly, spline, passo
from scipy.ndimage import map_coordinates, spline_filter, gaussian_filter
from mathutils import Vector

def lado_de(p, L, fechada):
    """distância com sinal à linha (o sinal diz de que lado se está); para lá das pontas de uma linha aberta não conta"""
    A, B = L, np.roll(L, -1, 0)
    if not fechada: A, B = A[:-1], B[:-1]
    best, sg, fim = np.full(len(p), 1e9), np.ones(len(p)), np.zeros(len(p), bool); n = len(A)
    for i in range(n):
        d = B[i] - A[i]; w = p - A[i]; q = (w @ d) / max(d @ d, 1e-14); t = np.clip(q, 0, 1); e = np.linalg.norm(w - d * t[:, None], axis=1); m = e < best - 1e-12
        best[m] = e[m]; sg[m] = np.sign(d[0] * w[m, 1] - d[1] * w[m, 0]); fim[m] = (not fechada) & (((i == 0) & (q[m] < 0)) | ((i == n - 1) & (q[m] > 1)))
    return np.where(fim, 9., best * np.where(sg == 0, 1, sg))
def solda(*M):
    V = np.concatenate([m.V for m in M]); o = np.cumsum([0] + [len(m.V) for m in M]); T = np.concatenate([m.F + a for m, a in zip(M, o)]); _, i, inv = np.unique(np.round(V, 7), axis=0, return_index=True, return_inverse=True); T = inv.ravel()[T]; return Mesh(V[i], T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]).clean()
RISCO = .0008                                      # meia largura do risco da costura
def grelha(L, g):
    """malha plana regular que cobre o contorno"""
    lo, hi = L.min(0) - g * .37, L.max(0) + g * .41; nx, ny = [max(2, int(np.ceil((b - a) / g))) for a, b in zip(lo, hi)]; X, Y = np.meshgrid(np.linspace(lo[0], hi[0], nx + 1), np.linspace(lo[1], hi[1], ny + 1), indexing='ij'); V = np.c_[X.ravel(), Y.ravel(), np.zeros(X.size)]; T = []
    for i in range(nx):
        for j in range(ny): a, b, c, d = i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1; T += [(a, b, c), (a, c, d)] if (i + j) % 2 else [(a, b, d), (b, c, d)]
    return Mesh(V, T)
def esp(L): return np.asarray(L, float) * [-1, 1]
def lados(L):
    """contorno fechado a partir da metade direita (de baixo ao meio até cima ao meio)"""
    L = np.asarray(L, float); return np.concatenate([L, esp(L)[::-1][1:-1]])
def beira(L, h=.0025, s=.009):
    """distância à beira (positiva por dentro) numa grelha fina: muito mais rápido, e alisada para dentro, para os cantos não fazerem pregas"""
    lo = L.min(0) - .03; n = [int((b - a) / h) + 2 for a, b in zip(lo, L.max(0) + .03)]; P = np.stack(np.meshgrid(*[a + h * np.arange(k) for a, k in zip(lo, n)], indexing='ij'), -1).reshape(-1, 2)
    D = (np.where(inside(P, L), 1, -1) * dist(P, L, True)).reshape(n); B = gaussian_filter(D, s / h); c = spline_filter(D + (B - D) * passo(.002, .020, D), 3)
    return lambda p: map_coordinates(c, ((p - lo) / h).T, order=3, prefilter=False, mode='nearest')
def almofada(L, r, base, frame, costuras=(), miolos=(), atras=None, cortes=(), g=.016, ga=None, w=.0034, y0=0., mats=('Seats', 'SeatsInsert')):
    """L: contorno fechado (y, h); r: raio da beira; base(y, h): altura da face; frame(h): ponto da linha, direção da frente;
    costuras: (linha, fechada, fundura); miolos: contornos do tecido do meio; atras(y, h): altura das costas; cortes: y onde a almofada se
    divide em peças (lugares de trás), para cada banco poder acender sozinho"""
    L = np.asarray(L, float); S = beira(L); Q = [(np.asarray(l, float), c, f) for l, c, f in costuras]
    def pos(p, alt, seams):
        D = S(p); e = 5e-4; G = np.stack([S(p + [e, 0]) - S(p - [e, 0]), S(p + [0, e]) - S(p - [0, e])], 1); G /= np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-9)
        t = np.clip(D / r, -.2, 1) * np.pi / 2; m = np.where(D < r, r * (1 - np.cos(t)) - np.maximum(D, 0) * (D > 0), 0); q = p + G * m[:, None]; f = alt(q[:, 0], q[:, 1]) * np.sin(t); f = f if len(seams) or alt is base else f + .006 * (1 - np.sin(t))          # as costas entram 6 mm por dentro da frente: sem frincha entre as duas
        for (l, c, k), m in zip(Q, seams): d = dist(p[m], l, c); f[m] -= k * np.exp(-(d / w) ** 2)
        C, N = frame(q[:, 1]); return np.c_[C[:, 0] + N[:, 0] * f, y0 + q[:, 0], C[:, 1] + N[:, 1] * f]
    def peca(M, alt, seams, mat, s, alto=0):
        if not len(M.F): return
        p, T = M.V[:, :2], M.F; e = 4e-4; seams = [np.flatnonzero(dist(p, l, c) < w * 3.2) for l, c, _ in Q] if seams else []; X = pos(p, alt, seams); N = np.cross(pos(p + [e, 0], alt, seams) - pos(p - [e, 0], alt, seams), pos(p + [0, e], alt, seams) - pos(p - [0, e], alt, seams)); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
        _, nf = frame(p[:, 1]); i = np.argmax(S(p)); sg = np.sign((N[i, 0] * nf[i, 0] + N[i, 2] * nf[i, 1]) * s); N *= sg; f = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]); T = np.where(((f * N[T].mean(1)).sum(1) < 0)[:, None], T[:, ::-1], T); X = X + N * alto
        me = bpy.data.meshes.new('banco'); me.from_pydata(X.tolist(), [], T.tolist()); me.update(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.normals_split_custom_set_from_vertices(N.tolist()); me.materials.append(MATS[mat]); o = bpy.data.objects.new('banco', me); kit.scn.collection.objects.link(o); PARTS.setdefault(mat, []).append(o)
    def partes(M):
        out = [M]
        for c in cortes: a, b = split(out.pop(), lambda V, c=c: V[:, 0] - c); out += [a, b]
        return out
    d3 = lambda V: S(V[:, :2]); M = grelha(L, g); _, M = split(M, d3); M = refine(M, lambda V: np.maximum(d3(V) - r * .9, 0), None, 1, .010)
    for l, c, _ in Q:
        M = refine(M, lambda V, l=l, c=c: np.maximum(dist(V[:, :2], l, c) - w * 1.6, 0), None, 2, .0080)
        for o in (0, .0022, -.0022, .0058, -.0058): M = solda(*split(M, lambda V, l=l, c=c, o=o: lado_de(V[:, :2], l, c) - o))          # linhas de pontos ao longo do vinco: sai limpo, sem dentes
    for c in cortes: M = refine(M, lambda V, c=c: V[:, 0] - c, None, 1, .006)
    for l, c, _ in Q: a, _r = split(M, lambda V, l=l, c=c: np.abs(lado_de(V[:, :2], l, c)) - RISCO); [peca(q, base, True, 'Costura', 1, .0010) for q in partes(a)]          # o risco assenta por cima: assim cada peça alivia à parte sem abrir falhas
    for q in partes(M):
        for m in miolos: a, q = split(q, poly(m, (0, 1))); peca(a, base, True, mats[1], 1)
        peca(q, base, True, mats[0], 1)
    if atras:
        M = grelha(L, ga or g * 1.7); _, M = split(M, d3); M = refine(M, lambda V: np.maximum(d3(V) - r * .6, 0), None, 1, .012)
        for q in partes(M): peca(q, lambda y, h: -atras(y, h), False, mats[0], -1)
def linha(pts):
    """linha do encosto (x, z) por comprimento; frente = para a proa e para cima"""
    q = spline(pts, 16); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    def fr(h):
        h = np.asarray(h, float); P = lambda t: np.stack([np.interp(t, d, q[:, i]) + (t - np.clip(t, 0, d[-1])) * ((q[-1] - q[-3]) / (d[-1] - d[-3]))[i] for i in (0, 1)], 1); u = P(h + .02) - P(h - .02); u /= np.linalg.norm(u, axis=1, keepdims=True); return P(h), np.stack([u[:, 1], -u[:, 0]], 1)
    return fr, d[-1]
def assento(x0, z): return lambda h: (np.stack([x0 + h, np.full_like(h, z)], 1), np.tile([0., 1.], (len(h), 1)))
def sino(a, b, x, k=2): return np.exp(-np.abs((x - a) / b) ** k)

def cabeca(P, tilt, y, W0, W1, H, E=.050):
    """encosto de cabeça em trapézio, com o painel da frente marcado por duas costuras que se juntam em baixo"""
    c, s = math.cos(tilt), math.sin(tilt); fr = lambda h: (np.stack([P[0] - h * s, P[1] + h * c], 1), np.tile([c, s], (len(h), 1)))
    out = lados(spline([(0, 0), (W0 * .55, .001), (W0 * .84, H * .037), (W0 * .98, H * .134), (W0, H * .28), (lerp(W0, W1, .55), H * .62), (W1 * 1.01, H * .80), (W1 * .90, H * .925), (W1 * .62, H * .985), (W1 * .30, H * .999), (0, H)], 6))
    b0, b1 = W0 * .665, min(W1 * .66, W1 - .031); pain = np.array([(-b1, H * 1.01), (-lerp(b0, b1, .15), H * .215), (-b0 * .74, H * .105), (b0 * .74, H * .105), (lerp(b0, b1, .15), H * .215), (b1, H * 1.01)])          # costuras a direito, do cimo até aos dois cantos cortados em baixo (fotografia do Diogo, 31/12/2026)
    lado = lambda u, h: np.clip(np.abs(u) / np.maximum(lerp(W0, W1, np.clip(h / H, 0, 1)), .02), 0, 1.1)
    base = lambda u, h: E * (1 - .10 * h / H) * (.62 + .46 * np.maximum(1 - lado(u, h) ** 2, 0) + .40 * sino(.46, .44, h / H))          # cheio, como uma almofada: ~2 cm mais alto ao meio do que nas beiras (Diogo, 31/12/2026)
    almofada(out, .031, base, fr, [(pain, False, .0028)], atras=lambda u, h: .046 * (1 - .10 * h / H) * (.70 + .30 * np.maximum(1 - lado(u, h) ** 2, 0) + .14 * sino(.46, .44, h / H)), g=.018, ga=.013, y0=y)

def banco_frente(x, y, z0):
    """banco da frente: assento, encosto com ombros que afunilam para o encosto de cabeça"""
    # encosto
    fr, C = linha([(x - .060, z0 + .085), (x - .130, z0 + .350), (x - .190, z0 + .565), (x - .224, z0 + .722)]); k = C / .655
    L = lados(spline([(0, 0), (.170, .0), (.214, .012), (.242, .060), (.258, .150), (.266, .240), (.260, .325), (.243, .400), (.228, .455), (.218, .505), (.203, .555), (.176, .600), (.138, .632), (.095, .648), (0, .652)], 6) * [1, k])
    M = lados(spline([(0, .006), (.128, .006), (.138, .050), (.152, .200), (.164, .330), (.166, .372), (.150, .415), (.118, .485), (.100, .512), (.070, .522), (0, .524)], 6, corners=(1,)) * [1, k])
    bol = lambda h: passo(-.02, .10, h) * (1 - .62 * passo(.33, .52, h))
    base = lambda u, h: .056 + .014 * sino(.17, .15, h) - .010 * passo(.52, .64, h) + .058 * bol(h) * passo(.110, .212, np.abs(u)) + .006 * passo(.10, .17, np.abs(u))
    s = [(M, True, .0040), (np.array([(-.164, .340 * k), (-.06, .334 * k), (.06, .334 * k), (.164, .340 * k)]), False, .0034)]
    for q in (1, -1): s += [(np.array([(q * .166, .372 * k), (q * .205, .418 * k), (q * .252, .452 * k)]), False, .0032), (spline([(q * .222, .030 * k), (q * .236, .150 * k), (q * .238, .250 * k), (q * .226, .340 * k), (q * .205, .418 * k), (q * .192, .490 * k), (q * .166, .560 * k), (q * .118, .606 * k)], 5), False, .0026)]
    almofada(L, .052, base, fr, s, [M], lambda u, h: .056 + .016 * sino(.30, .25, h) + 0 * u, y0=y)
    cabeca((x - .214, z0 + .640), math.radians(-6), y, .128, .094, .262)          # ligeiramente inclinado para a frente
    # assento
    L = lados(spline([(0, 0), (.205, 0), (.238, .020), (.254, .100), (.263, .240), (.264, .370), (.254, .455), (.222, .512), (.160, .538), (.080, .546), (0, .548)], 6)); A = lados(spline([(0, .086), (.152, .086), (.158, .150), (.166, .260), (.172, .350), (.188, .430), (.196, .468), (.150, .496), (.080, .506), (0, .508)], 6, corners=(1, 6)))
    b2 = lambda u, h: .098 + .012 * passo(.05, .40, h) - .016 * passo(.44, .56, h) - .010 * sino(.10, .13, h) + .034 * passo(.130, .212, np.abs(u)) * (1 - .75 * passo(.30, .47, h))
    s = [(A, True, .0038)] + [(spline([(-w_, h_ - .010), (-w_ * .5, h_ - .002), (0, h_), (w_ * .5, h_ - .002), (w_, h_ - .010)], 5), False, .0036) for w_, h_ in ((.162, .215), (.180, .392))] + [(spline([(q * .204, .470), (q * .226, .400), (q * .234, .290), (q * .226, .170), (q * .200, .085), (q * .160, .050)], 6), False, .0024) for q in (1, -1)]
    almofada(L, .055, b2, assento(x - .035, z0 + .050), s, [A], lambda u, h: .050 + 0 * u, y0=y)

def frente_par(x, z0, FL):
    """os dois bancos da frente (o do passageiro é cópia), com a base escura e o resguardo dos botões; FL: altura do chão"""
    n = {m: len(o) for m, o in PARTS.items()}; banco_frente(x, .37, z0)
    for m, L in list(PARTS.items()):
        for o in L[n.get(m, 0):]: c = o.copy(); c.data = o.data.copy(); c.data.transform(Matrix.Translation((0, -.74, 0))); kit.scn.collection.objects.link(c); L.append(c)
    for y in (.37, -.37):
        so = 1 if y > 0 else -1; box(x - .02, x + .44, y - .215, y + .215, FL, z0 + .030, 'interior', 'interior', .015)
        prism([(x - .06, z0 + .075), (x + .47, z0 + .045), (x + .44, z0 - .045), (x + .0, z0 - .055)], y + so * .236, y + so * .262, 'interior', 'interior', .008)          # resguardo de lado, com os botões
        for u, z, l in ((.215, .012, .030), (.275, .016, .012)): box(x + u, x + u + l * 2, *sorted((y + so * .262, y + so * .266)), z0 + z - .010, z0 + z + .002, 'Gloss', 'Gloss', .002)

def bancos_tras(RX, RZ):
    """banco corrido de três lugares, com o do meio liso; cada lugar é uma peça"""
    m = .165; fr, C = linha([(RX, RZ + .085), (RX - .045, RZ + .37), (RX - .082, RZ + .640)]); k = C / .560; Y = .405
    L = lados(spline([(0, 0), (.570, 0), (.622, .014), (.648, .070), (.652, .220), (.646, .360), (.630, .450), (.596, .512), (.545, .545), (.470, .557), (.30, .560), (0, .560)], 6) * [1, k])
    arco = lambda q: np.concatenate([a := spline([(0, .006), (.140, .006), (.148, .060), (.158, .200), (.162, .278), (.146, .325), (.112, .392), (.092, .414), (.060, .422), (0, .424)], 6, corners=(1,)) * [1, k], (a * [-1, 1])[::-1][1:-1]]) + [q * Y, 0]
    al = lambda u: np.abs(np.abs(u) - Y)
    base = lambda u, h: .052 + .010 * sino(.16, .16, h) + .024 * passo(.120, .215, al(u)) * (np.abs(u) > m - .06) * (1 - .55 * passo(.28, .46, h)) * passo(.115, .20, np.abs(u)) + .012 * (1 - passo(.10, .19, np.abs(u))) - .006 * passo(.44, .54, h)
    A = [arco(q) for q in (1, -1)]; s = [(a, True, .0040) for a in A]
    for q in (1, -1): s += [(np.array([(q * Y - .162, .276 * k), (q * Y, .270 * k), (q * Y + .162, .276 * k)]), False, .0032), (np.array([(q * m, -.02), (q * m, .62)]), False, .0095), (np.array([(q * (Y + .162), .278 * k), (q * (Y + .205), .318 * k), (q * .650, .345 * k)]), False, .0030), (np.array([(q * (Y - .162), .278 * k), (q * (Y - .200), .318 * k), (q * m, .345 * k)]), False, .0030)]
    almofada(L, .042, base, fr, s, A, lambda u, h: .040 + 0 * u, cortes=(-m, m), g=.018)
    for y in (Y, -Y): cabeca((RX - .070, RZ + .606), math.radians(1), y, .130, .098, .205, .050)
    cabeca((RX - .072, RZ + .602), math.radians(1), 0, .098, .076, .142, .044)
    L = lados(spline([(0, 0), (.590, 0), (.628, .014), (.648, .070), (.655, .250), (.650, .370), (.622, .435), (.560, .466), (.440, .480), (.20, .484), (0, .484)], 6)); ins = lambda q: np.stack([(a := spline([(-.200, .012), (.150, .012), (.160, .120), (.176, .280), (.196, .372), (.176, .420), (.080, .440), (-.150, .444), (-.205, .400), (-.196, .200)], 6, closed=True, corners=(0, 1, 5, 7)))[:, 0] * q + q * Y, a[:, 1]], 1)
    I = [ins(q) for q in (1, -1)]; b2 = lambda u, h: .100 + .012 * passo(.05, .36, h) - .014 * passo(.40, .50, h) - .012 * sino(.12, .14, h) * passo(.15, .25, np.abs(u)) + .018 * passo(.555, .625, np.abs(u)) * (1 - .8 * passo(.24, .42, h)) + .008 * (1 - passo(.12, .20, np.abs(u)))
    s = [(i, True, .0036) for i in I]
    for q in (1, -1): s += [*[(spline([(q * (Y - .20), h_ - .012), (q * (Y - .10), h_ - .003), (q * Y, h_), (q * (Y + .10), h_ - .003), (q * (Y + w_), h_ - .012)], 5), False, .0034) for h_, w_ in ((.180, .164), (.325, .184))], (np.array([(q * m, -.02), (q * m, .52)]), False, .0070)]
    almofada(L, .050, b2, assento(RX - .022, RZ + .050), s, I, lambda u, h: .050 + 0 * u, cortes=(-m, m), g=.018)
def cinto(s, x, y0, z0, x1, y1, z1, larg=.046):
    """cinto de segurança: fita da coluna ao lado do banco"""
    P = [Vector((x, s * y0, z0)), Vector((lerp(x, x1, .5) - .004, s * (lerp(y0, y1, .5) - .006), lerp(z0, z1, .5))), Vector((x1, s * y1, z1))]
    sheet([[p + Vector((k * larg / 2, 0, 0)) for k in (-1, 0, 1)] for p in P], 'Cinto', 'Cinto', (0, -s, 0), .0016, 0)
