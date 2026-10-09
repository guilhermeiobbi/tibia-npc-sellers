"""Monta a rota de venda de um bag de loot: menos paradas, menos caminhada.

Entrada normalizada (seja qual for a fonte — Canary, datapack de OT, site):

    {"towns": {"Thais": [x, y, z], ...},
     "npcs":  [{"name": "Baltim", "town": "Thais", "pos": [x, y, z],
                "buys": {"mace": 30, "brass shield": 25}}]}

`pos` e `towns` são opcionais: sem eles a distância sai do ranking e o
desempate cai pro ouro.

O problema é cobertura de conjunto (set cover): achar o menor número de NPCs
que compra o bag inteiro. É NP-difícil, então usamos o guloso — a cada passo
pega quem leva mais itens do que ainda sobrou. Para cestas desse tamanho o
guloso acerta o ótimo quase sempre, e erra por uma parada no pior caso.
"""

TOLERANCIA = 0.95   # aceita quem paga >= 95% do melhor preço do item


def dist(a, b):
    """Distância em passos: Tibia anda na diagonal, então é Chebyshev."""
    if a is None or b is None:
        return None
    if a[2] != b[2]:                      # andar diferente: penaliza a escada
        return max(abs(a[0] - b[0]), abs(a[1] - b[1])) + 50 * abs(a[2] - b[2])
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def melhores_precos(npcs, cesta):
    """Melhor preço de cada item da cesta entre os NPCs considerados."""
    top = {}
    for n in npcs:
        for item, preco in n['buys'].items():
            if item in cesta and preco > top.get(item, 0):
                top[item] = preco
    return top


def rota(npcs, cesta, origem=None, tolerancia=TOLERANCIA):
    """Sequência de paradas para vender a cesta inteira.

    Critérios, em ordem: nunca aceitar menos que `tolerancia` do melhor preço;
    cobrir o máximo de itens por parada; e, entre empates, o NPC mais perto.
    """
    cesta = set(cesta)
    top = melhores_precos(npcs, cesta)

    # o que cada NPC compra a preço aceitável
    oferta = {}
    for n in npcs:
        ok = {i: p for i, p in n['buys'].items()
              if i in cesta and p >= top[i] * tolerancia}
        if ok:
            oferta[n['name']] = (n, ok)

    paradas, faltando = [], set(top)        # itens que alguém compra
    while faltando:
        def chave(par):
            n, ok = par
            cobre = faltando & set(ok)
            d = dist(n.get('pos'), origem)
            return (-len(cobre),                       # mais itens primeiro
                    d if d is not None else 0,         # depois mais perto
                    -sum(ok[i] for i in cobre))        # depois mais ouro
        n, ok = min(oferta.values(), key=chave)
        cobre = faltando & set(ok)
        if not cobre:
            break
        paradas.append({
            'npc': n['name'],
            'passos': dist(n.get('pos'), origem),
            'itens': sorted((i, ok[i]) for i in cobre),
            'ouro': sum(ok[i] for i in cobre),
            'perde': sum(top[i] - ok[i] for i in cobre),
        })
        faltando -= cobre
        del oferta[n['name']]

    return {
        'paradas': paradas,
        'ouro': sum(p['ouro'] for p in paradas),
        'ninguem_compra': sorted(cesta - set(top)),
    }


def formata(r, cesta):
    out = []
    vendidos = sum(len(p['itens']) for p in r['paradas'])
    out.append('%d de %d itens vendidos em %d parada(s) — %s gp'
               % (vendidos, len(cesta), len(r['paradas']), f"{r['ouro']:,}".replace(',', '.')))
    for k, p in enumerate(r['paradas'], 1):
        passos = ' (%d passos)' % p['passos'] if p['passos'] is not None else ''
        out.append('\n  %d. %s%s — %d itens, %s gp%s'
                   % (k, p['npc'], passos, len(p['itens']),
                      f"{p['ouro']:,}".replace(',', '.'),
                      '  [perde %d gp vs. melhor preço]' % p['perde'] if p['perde'] else ''))
        for item, preco in p['itens']:
            out.append('       %-18s %5d' % (item, preco))
    if r['ninguem_compra']:
        out.append('\n  ninguém compra: ' + ', '.join(r['ninguem_compra']))
    return '\n'.join(out)
