"""Etapa 1b — em que cidade fica cada NPC.

O Canary não diz a cidade de um NPC, mas diz onde ele nasce: o arquivo de
spawn (otservbr-npc.xml) tem as coordenadas. E o arquivo de casas
(otservbr-house.xml) tem a porta de cada casa com o id da cidade a que ela
pertence. Juntando os dois: a cidade de um NPC é a da casa mais próxima.

Cidades sem casa (Rookgaard, Feyrist…) entram como pontos de referência
fixos em ANCHORS. Um NPC longe demais de qualquer casa ou ponto fica sem
cidade — melhor nada do que um palpite errado. Exceções e correções vão à
mão no npc_meta.json, no campo "loc", que sempre ganha deste arquivo.

Saída: work/npc_locations.json  {nome do NPC: "Thais"}
"""
import json
import math
import re
from collections import defaultdict

import config

NEAR = 60      # até aqui (em sqm), o NPC está na cidade
AROUND = 150   # até aqui, está nos arredores; além disso, sem cidade

# id de cidade do Canary -> nome exibido. Os ids 29-31 não estão no
# town.lua, mas as casas deles ficam em Candia e Marapur.
TOWN_NAMES = {
    5: "Ab'Dendriel", 6: 'Carlin', 7: 'Kazordoon', 8: 'Thais', 9: 'Venore',
    10: 'Ankrahmun', 11: 'Edron', 12: 'Farmine', 13: 'Darashia',
    14: 'Liberty Bay', 15: 'Port Hope', 16: 'Svargrond', 17: 'Yalahar',
    18: 'Gray Beach', 20: 'Rathleton', 22: 'Issavi',
    29: 'Candia', 30: 'Marapur', 31: 'Marapur',
}

# Lugares sem casa: (cidade, x, y). Rookgaard é grande, por isso três pontos.
ANCHORS = [
    ('Rookgaard', 32097, 32219), ('Rookgaard', 32060, 32190), ('Rookgaard', 32130, 32180),
    ('Feyrist', 33574, 32224),
    ('Roshamuul', 33494, 32567),
    ('Gnomprona', 33516, 32856),
]

HOUSE = re.compile(r'<house\b[^>]*?entryx="(\d+)"[^>]*?entryy="(\d+)"[^>]*?townid="(\d+)"')
SPAWN = re.compile(r'<npc centerx="(\d+)" centery="(\d+)" centerz="\d+"[^>]*>(.*?)</npc>', re.S)
NAME = re.compile(r'name="([^"]+)"')


def load_points(houses_xml):
    """Pontos de referência (cidade, x, y): portas das casas + ANCHORS."""
    pts = [(TOWN_NAMES[int(t)], int(x), int(y))
           for x, y, t in HOUSE.findall(houses_xml) if int(t) in TOWN_NAMES]
    return pts + ANCHORS


def load_spawns(npc_xml):
    """{nome em minúsculas: [(x, y), ...]} — um NPC pode nascer em vários lugares."""
    spawns = defaultdict(list)
    for x, y, body in SPAWN.findall(npc_xml):
        for name in NAME.findall(body):
            spawns[name.lower()].append((int(x), int(y)))
    return spawns


def locate(positions, points):
    """Cidade do ponto mais próximo, do spawn mais perto de alguma cidade."""
    best = None
    for x, y in positions:
        for town, px, py in points:
            d = math.hypot(x - px, y - py)
            if best is None or d < best[0]:
                best = (d, town)
    if best is None or best[0] > AROUND:
        return None
    return best[1] if best[0] <= NEAR else 'arredores de ' + best[1]


if __name__ == '__main__':
    config.require(config.NPC_SPAWNS, 'o arquivo de spawn de NPCs do Canary')
    config.require(config.HOUSES, 'o arquivo de casas do Canary')
    config.require(config.NPCS_RAW, 'o npcs_raw.json (rode parse.py antes)')
    points = load_points(open(config.HOUSES, encoding='utf-8').read())
    spawns = load_spawns(open(config.NPC_SPAWNS, encoding='utf-8').read())
    npcs = json.load(open(config.NPCS_RAW, encoding='utf-8'))

    out, missing = {}, []
    for name in sorted({v['name'] for v in npcs.values()}):
        loc = locate(spawns.get(name.lower(), []), points)
        if loc:
            out[name] = loc
        else:
            missing.append(name)
    json.dump(out, open(config.LOCATIONS, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=0, sort_keys=True)
    print('%d NPCs com cidade; %d sem (spawn ausente ou longe de tudo):'
          % (len(out), len(missing)))
    print('  ' + ', '.join(missing))
