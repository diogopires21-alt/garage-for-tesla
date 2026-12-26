"""Consola central do Model 3 (2024+) e do Model Y (2025+), medida na fotografia do interior do configurador: corpo com a frente a subir para o
tablier, tampa escura corrida com uma ranhura prateada, base de carregamento inclinada por baixo do ecrã, apoio de braço e ecrã de trás."""
from kit import *
import kit
def consola(FL, CL, da, dr, subida, frente, corpo, tampa='Tampa', base='Tampa', moldura=True):
    """FL: chão; CL: altura da tampa; da: avanço do apoio de braço; dr: avanço da rampa; subida: quanto a rampa sobe; frente: fim, já dentro do tablier;
    tampa e base: materiais da tampa corrida e da base de carregamento; moldura: aro prateado à volta da base"""
    A, R, Z = lambda x: x + da, lambda x: x + dr, lambda z: CL + z; k = subida / .121; rz = lambda z: CL + (z - .745) * k
    prism([(A(-.27), FL), (frente, FL), (frente, rz(.80)), (R(.54), rz(.672)), (R(.44), Z(-.095)), (A(-.27), Z(-.105))], -.106, .106, 'interior', 'interior', .010)          # base escura
    prism([(A(-.300), Z(-.105)), (A(-.20), Z(-.093)), (R(.45), Z(-.081)), (R(.55), rz(.690)), (frente, rz(.806)), (frente, rz(.905)), (R(.705), rz(.866)), (R(.505), Z(.006)), (R(.485), CL), (A(-.300), CL)], -.118, .118, corpo, corpo, .012)
    prism([(A(-.196), Z(-.006)), (A(.090), Z(-.006)), (A(.126), Z(.052)), (A(.116), Z(.082)), (A(-.196), Z(.082))], -.121, .121, corpo, corpo, .016)          # apoio de braço, com a frente inclinada
    prism([(A(-.306), Z(-.006)), (A(-.201), Z(-.006)), (A(-.201), Z(.080)), (A(-.288), Z(.080))], -.119, .119, corpo, corpo, .010)          # parte de trás, onde está o ecrã
    top = lambda x0, x1, w, d, g: sheet([[Vector((x, y, CL + d)) for y in (-w, w)] for x in (x0, x1)], g, g, (0, 0, 1), 0, 0); m = (A(.126) + R(.485)) / 2
    top(A(.080), R(.486), .099, .0010, tampa); top(m - .003, m + .003, .099, .0018, 'Strip'); prism([(m - .006, -.030), (m + .007, -.030), (m + .007, -.098), (m - .002, -.098)], CL, CL + .0045, 'Strip', 'Strip', .0015, axis='z'); top(A(.170), A(.1715), .099, .0016, 'Gap')
    RA, RB = Vector((R(.508), 0, Z(.007))), Vector((R(.704), 0, rz(.8655))); rd = (RB - RA).normalized(); rn = Vector((-rd.z, 0, rd.x)); RL = (RB - RA).length; ram = lambda u, y, d: RA + rd * u + rn * d + Vector((0, y, 0))
    if moldura: sheet([[ram(u, y, .0012) for y in (-.0905, .0905)] for u in (.0185, RL)], 'Strip', 'Strip', rn, 0, 0)
    sheet([[ram(u, y, .0024) for y in (-.0880, -.0035, 0, .0035, .0880)] for u in (.0210, RL)], base, base, rn, 0, 0)
    sheet([[ram(u, y, d) for y, d in ((-.004, .0024), (0, .0062), (.004, .0024))] for u in (.055, RL)], base, base, rn, 0, 0)          # nervura que separa os dois telefones
    slab((A(-.314), Z(-.055)), (A(-.297), Z(.050)), .20, .02, 0, 'Gloss', 'Gloss', .005); slab((A(-.3255), Z(-.043)), (A(-.3105), Z(.040)), .17, .002, 0, 'Screen', 'Screen', 0)
