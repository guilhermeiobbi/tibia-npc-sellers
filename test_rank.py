from rank import rota, dist

def npc(nome, pos, **compras): return {'name':nome,'pos':pos,'buys':compras}
ok=[]
def t(nome, cond):
    ok.append(cond); print(('  ok  ' if cond else '  XX  ')+nome)

DEPOT=[100,100,7]

r=rota([npc('Longe',[200,100,7], mace=30, axe=7),
        npc('Perto',[110,100,7], mace=30, axe=7)], ['mace','axe'], DEPOT)
t('empate de cobertura desempata pela distancia', r['paradas'][0]['npc']=='Perto')
t('  e conta os passos', r['paradas'][0]['passos']==10)

r=rota([npc('Perto',[101,100,7], mace=30),
        npc('Longe',[300,100,7], mace=30, axe=7, dagger=2, sword=25)],
       ['mace','axe','dagger','sword'], DEPOT)
t('cobertura vence proximidade', r['paradas'][0]['npc']=='Longe' and len(r['paradas'])==1)

r=rota([npc('Generoso',[300,100,7], mace=30),
        npc('Sovina',[101,100,7], mace=20)], ['mace'], DEPOT)
t('NPC que paga 33% a menos e descartado', r['paradas'][0]['npc']=='Generoso')
r=rota([npc('Generoso',[300,100,7], mace=30),
        npc('Quase',[101,100,7], mace=29)], ['mace'], DEPOT)
t('NPC dentro da tolerancia (97%) vale pela distancia', r['paradas'][0]['npc']=='Quase')
t('  e o custo aparece', r['paradas'][0]['perde']==1)

r=rota([npc('A',[101,100,7], mace=30)], ['mace','item fantasma'], DEPOT)
t('item sem comprador e reportado', r['ninguem_compra']==['item fantasma'])
t('  sem quebrar o resto', r['ouro']==30)

r=rota([npc('Tudo',[150,100,7], a=10,b=10,c=10,d=10),
        npc('Metade1',[101,100,7], a=10,b=10),
        npc('Metade2',[101,100,7], c=10,d=10)], list('abcd'), DEPOT)
t('prefere 1 parada longe a 2 paradas perto', len(r['paradas'])==1)

t('escada custa caro', dist([100,100,7],[100,100,6])==50)
t('diagonal e Chebyshev', dist([100,100,7],[110,105,7])==10)

r=rota([{'name':'X','buys':{'mace':30}}], ['mace'])
t('funciona sem coordenadas', r['paradas'][0]['passos'] is None and r['ouro']==30)

print('\n%d/%d' % (sum(ok), len(ok)))
raise SystemExit(0 if all(ok) else 1)
