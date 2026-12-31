"""Câmaras do Autopilot, comuns a todos os modelos nossos: lente com aro, janela oval do pilar do meio e câmara de trás. A do guarda-lamas
(cunha saliente) corta-se na chapa, em model3_skin.camara. Formas vistas em fotografias e desenhadas aqui (pedido do Diogo, 31/12/2026)."""
from kit import *
import kit
for _a in (('CamPreto', '#2b2d31', .46, 0, 1, True), ('CamAro', '#8a8d92', .35, .4, 1, True), ('CamVidro', '#2b2e33', .14, .2, 1, True), ('Gloss', '#060607', .12, 0, 1, True), ('Reflector', '#33363b', .30, .6, 1, True)):
    if _a[0] not in MATS: mat(*_a)
def do_lado(onskin, x, z, y=.80):
    """ponto da chapa com aquele x e aquele z (a projeção sozinha escorrega)"""
    for _ in range(8): p, n = onskin(x, y, z); y = p.y
    return Vector((x, y, z)), n
def de_tras(onskin, x, y, z):
    for _ in range(8): p, n = onskin(x, y, z); x = p.x
    return Vector((x, y, z)), n
def lente(p, n, r):
    """lente de câmara: aro, rebaixo e vidro abaulado; p: centro, n: para onde olha, r: raio de fora"""
    R = Vector((0, 1, 0)).rotation_difference(Vector(n).normalized()).to_matrix().to_4x4()
    for pf, m in (([(1.0, -.9), (1.0, .14), (.92, .24), (.80, .24)], 'CamPreto'), ([(.80, .24), (.76, .27), (.70, .25), (.64, .06)], 'CamAro'), ([(.64, .06), (.52, .14), (.30, .22), (0, .25)], 'Gloss'), ([(.30, .235), (.18, .262), (0, .268)], 'CamVidro')):
        o = lathe([(q * r, h * r) for q, h in pf], 0, 0, 0, 1, m, m, 28); o.data.transform(Matrix.Translation(Vector(p)) @ R)
def lateral(onskin, L):
    """lente na parede da cova da peça do guarda-lamas; L: model3_skin.Lateral do carro"""
    import numpy as np
    for s in (1, -1):
        x, z = L.para_carro([(1.0560, .7015)])[0]; p, n = do_lado(onskin, x, z, .93); q = p + n * (float(L.alto(np.array([p]))[0]) + .0030 * L.k); lente((q.x - .0010, s * q.y, q.z), (-.50, s * .86, -.05), .0092 * L.k)
def pilar(onskin, p1, p2, z, y=.80, alto=.0015):
    """janela oval no preto brilhante do pilar, com a lente no canto de cima e de trás; p1, p2: x da beira da frente e da de trás do pilar àquela altura"""
    w = p1 - p2; a, b = .30 * w, .17 * w; C = (p2 + .70 * w, z); e1, e2 = Vector((-.74, .67)).normalized(), Vector((.67, .74)).normalized(); P = lambda u, v: do_lado(onskin, C[0] + e1.x * u + e2.x * v, C[1] + e1.y * u + e2.y * v, y)
    for s in (1, -1):
        def oval(k, h): return [(lambda p, n: Vector((p.x + n.x * h, s * (p.y + n.y * h), p.z + n.z * h)))(*P(a * k * math.cos(t), b * k * math.sin(t))) for t in [2 * math.pi * i / 36 for i in range(37)]]
        sheet([oval(k, h) for k, h in ((1, alto), (.85, alto + .0001), (.65, alto + .0002), (.45, alto + .0002), (.25, alto + .0002), (.02, alto + .0002))], 'CamVidro', 'CamVidro', (0, s, .3), 0, 0)
        p, n = P(.57 * a, 0); h = alto + .0001; lente((p.x + n.x * h, s * (p.y + n.y * h), p.z + n.z * h), (n.x, s * n.y, n.z), .070 * w)
def tras(onskin, x, y, z, fora=0., baixo=-.28):
    """câmara pequena pendurada na aresta da tampa; z: altura da aresta; fora: quanto a chapa recua por baixo dela, a mais do que no Model 3 (2024+)"""
    S = lambda yy, zz, h: (lambda p, n: p + n * h)(*de_tras(onskin, x, yy, zz))
    sheet([[S(y + w * k, z + dz, (h + fora * (dz < 0)) * (1 - .35 * abs(k) ** 3)) for k in (-1, -.8, -.4, 0, .4, .8, 1)] for dz, h, w in ((.0005, .0030, .0195), (-.0015, .0125, .0195), (-.0140, .0135, .0180), (-.0215, .0115, .0150), (-.0245, .0060, .0120))], 'CamPreto', 'CamPreto', (-1, 0, 0), .012 + fora, 0)
    lente(S(y, z - .0135, .0135 + fora), (-1, .02, baixo), .0098)
