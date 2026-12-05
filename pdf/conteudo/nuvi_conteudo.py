# Revisô · conteúdo de "Aprenda com a Nuvi" (Nuvi Leituras, Nuvi Livros, Nuvi Projetos).
# Gera public/app/nuvi.json. Textos originais da Revisô; passam pela revisão da professora antes de publicar.
import json, pathlib

L = 'Nuvi Leituras'; LV = 'Nuvi Livros'; P = 'Nuvi Projetos'
ALF = 'Alfabetização · 1º e 2º ano'
CONV = 'Vamos conversar?'
DES_HIST = {'t': 'desenho', 'enunciado': 'Desenhe a parte da história de que você mais gostou.', 'altura': 55}

def q(enunciado, alternativas=None, correta=None, resposta=None, **kw):
    d = {'t': 'questao', 'enunciado': enunciado}
    if alternativas: d.update(alternativas=alternativas, correta=correta)
    if resposta: d['resposta'] = resposta
    d.update(kw)
    return d

def familia(id_, letra, sil, palavras, frases, junta, separa, alt, desenho, dica):
    return {
        'id': id_, 'colecao': L, 'faixa': ALF, 'titulo': f'A família do {letra}',
        'resumo': f'Ler e juntar as sílabas com {letra}, formar palavras e ler frases curtas.',
        'blocos': [
            {'t': 'silabas', 'titulo': 'Leia em voz alta', 'itens': sil},
            {'t': 'palavras', 'titulo': 'Palavras para ler', 'itens': palavras},
            {'t': 'frases', 'titulo': 'Leia e marque quando conseguir', 'itens': frases},
            q(f'Junte as sílabas e escreva a palavra: {junta[0]}', linha=True, resposta=junta[1]),
            q(f'Separe as sílabas da palavra {separa[0]}:', linha=True, resposta=separa[1]),
            q(alt[0], alt[1], alt[2]),
            {'t': 'desenho', 'enunciado': desenho, 'altura': 45},
            {'t': 'dica', 'texto': dica},
        ],
    }

LEITURAS = [
    {
        'id': 'l01', 'colecao': L, 'faixa': ALF, 'titulo': 'As vogais com a Nuvi',
        'resumo': 'Reconhecer as cinco vogais, o som de cada uma e a letra que começa as palavras.',
        'blocos': [
            {'t': 'silabas', 'titulo': 'Leia em voz alta', 'itens': ['A', 'E', 'I', 'O', 'U']},
            {'t': 'palavras', 'titulo': 'Cada palavra começa com uma vogal', 'itens': ['ABACAXI', 'ELEFANTE', 'IGLU', 'OVO', 'UVA']},
            q('Qual vogal começa a palavra OVO?', ['A', 'O', 'U', 'E'], 1),
            q('Qual vogal começa a palavra UVA?', ['U', 'I', 'A', 'O'], 0),
            q('Escreva as vogais que aparecem na palavra NUVEM:', linha=True, resposta='U, E'),
            {'t': 'desenho', 'enunciado': 'Desenhe uma coisa que começa com A.', 'altura': 50},
            {'t': 'dica', 'texto': 'Leiam juntos, devagar, apontando cada letra. Diga o som da vogal (aaa, eee), não só o nome dela. Brinque de achar vogais nas embalagens da cozinha.'},
        ],
    },
    familia('l02', 'B', ['BA', 'BE', 'BI', 'BO', 'BU'], ['BOLA', 'BOCA', 'BOTA', 'BULE', 'BEBÊ'],
            ['O BEBÊ VÊ A BOLA.', 'A BOTA É BOA.', 'A BOCA DO BEBÊ.'], ('BO + LA', 'BOLA'), ('BOTA', 'BO-TA'),
            ('Qual palavra começa com BU?', ['BOLA', 'BULE', 'BOCA', 'BEBÊ'], 1), 'Desenhe uma BOLA bem colorida.',
            'Peça para a criança bater palmas a cada sílaba: BO-LA (duas palmas). Isso ajuda a perceber que as palavras são feitas de pedacinhos.'),
    familia('l03', 'P', ['PA', 'PE', 'PI', 'PO', 'PU'], ['PATO', 'PIPA', 'PIPOCA', 'PAPAI', 'POTE'],
            ['O PATO É DO PAPAI.', 'A PIPA VOA.', 'O POTE DE PIPOCA.'], ('PI + PA', 'PIPA'), ('PIPOCA', 'PI-PO-CA'),
            ('Qual palavra começa com PI?', ['PATO', 'PIPA', 'POTE', 'PAPAI'], 1), 'Desenhe uma PIPA no céu.',
            'Façam pipoca juntos e leiam a palavra no pacote. Mostre que PIPOCA tem três pedacinhos: PI-PO-CA.'),
    familia('l04', 'M', ['MA', 'ME', 'MI', 'MO', 'MU'], ['MALA', 'MAPA', 'MOLA', 'MOTO', 'MACACO'],
            ['A MALA É DA MAMÃE.', 'O MACACO COME.', 'A MOTO É AMARELA.'], ('MA + PA', 'MAPA'), ('MACACO', 'MA-CA-CO'),
            ('Qual palavra começa com MO?', ['MALA', 'MAPA', 'MOTO', 'MACACO'], 2), 'Desenhe um MACACO.',
            'Procurem juntos palavras com M nos nomes da família: MAMÃE, MARIA, MIGUEL... Cada palavra achada vale uma estrela.'),
    familia('l05', 'L', ['LA', 'LE', 'LI', 'LO', 'LU'], ['LUA', 'LOBO', 'LATA', 'LUVA', 'BOLO'],
            ['A LUA É BELA.', 'O LOBO VIU A LUA.', 'O BOLO É DA LILI.'], ('LU + VA', 'LUVA'), ('LATA', 'LA-TA'),
            ('Qual palavra começa com LU?', ['LATA', 'LOBO', 'LUA', 'BOLO'], 2), 'Desenhe a LUA e o LOBO.',
            'À noite, olhem a lua pela janela e leiam juntos a frase A LUA É BELA. Ler o que se vê deixa a leitura com sentido.'),
    familia('l06', 'T e do D', ['TA', 'TE', 'TI', 'TO', 'TU', 'DA', 'DE', 'DI', 'DO', 'DU'], ['TATU', 'TOMATE', 'DADO', 'DEDO', 'DOCE'],
            ['O TATU TEM UM DADO.', 'O TOMATE É VERMELHO.', 'O DOCE É DA DUDA.'], ('DA + DO', 'DADO'), ('TOMATE', 'TO-MA-TE'),
            ('Qual palavra começa com DE?', ['DEDO', 'TATU', 'DADO', 'TOMATE'], 0), 'Desenhe um TATU jogando DADO.',
            'T e D têm sons parecidos. Coloque a mão da criança na garganta: no D a garganta vibra, no T não. Façam o teste com TATU e DADO.'),
    {
        'id': 'l07', 'colecao': L, 'faixa': ALF, 'titulo': 'Rimas com a Nuvi',
        'resumo': 'Ouvir o som do final das palavras e descobrir quais rimam.',
        'blocos': [
            {'t': 'frases', 'titulo': 'Leia os versinhos', 'itens': ['A NUVI VIU UM GATO DORMINDO NO SAPATO.', 'A LUA ESTÁ BRILHANDO E O SAPO ESTÁ CANTANDO.', 'NA JANELA TEM UMA PANELA.']},
            {'t': 'palavras', 'titulo': 'Pares que rimam', 'itens': ['GATO · SAPATO', 'JANELA · PANELA', 'MÃO · PÃO', 'BOLA · COLA']},
            q('Qual palavra rima com GATO?', ['PATO', 'BOLA', 'UVA', 'MESA'], 0),
            q('Qual palavra rima com MÃO?', ['PÉ', 'PÃO', 'LUA', 'MEIA'], 1),
            q('Qual palavra rima com JANELA?', ['CASA', 'PANELA', 'SAPO', 'DEDO'], 1),
            q('Escreva uma palavra que rima com BOLA:', linha=True, resposta='Ex.: COLA, MOLA, SOLA'),
            {'t': 'dica', 'texto': 'Rimar é ótimo para a consciência dos sons. Inventem rimas com o nome da criança e com objetos da casa. Vale rima engraçada!'},
        ],
    },
    {
        'id': 'l08', 'colecao': L, 'faixa': ALF, 'titulo': 'Meu primeiro textinho',
        'resumo': 'Ler um texto curto do começo ao fim e responder sobre ele.',
        'blocos': [
            {'t': 'texto', 'titulo': 'A Nuvi e a planta', 'paragrafos': ['A Nuvi tem um balde.', 'No balde tem água.', 'A Nuvi molha a planta.', 'A planta fica feliz e cresce.']},
            q('O que a Nuvi tem?', ['Um balde', 'Uma bola', 'Um pato', 'Uma pipa'], 0),
            q('O que tem no balde?', ['Leite', 'Água', 'Areia', 'Suco'], 1),
            q('O que acontece com a planta?', ['Fica triste', 'Cai no chão', 'Fica feliz e cresce', 'Vira flor de papel'], 2),
            {'t': 'desenho', 'enunciado': 'Desenhe a Nuvi molhando a planta.', 'altura': 55},
            {'t': 'dica', 'texto': 'Primeiro a criança lê sozinha, depois vocês leem juntos. Ler o mesmo texto mais de uma vez dá segurança e deixa a leitura mais fluente.'},
        ],
    },
]

def livro(id_, titulo, resumo, paragrafos, palavras=(), perguntas=()):
    return {
        'id': id_, 'colecao': LV, 'faixa': 'Leitura · 1º ao 3º ano', 'titulo': titulo, 'resumo': resumo,
        'blocos': [{'t': 'texto', 'paragrafos': paragrafos}, {'t': 'palavras', 'titulo': 'Palavras da história', 'itens': palavras}]
                  + [dict(p, **({'titulo': CONV} if i == 0 else {})) for i, p in enumerate(perguntas)] + [DES_HIST],
    }

LIVROS = [
    livro('h01', 'A Nuvi e a chuva que não vinha', 'Uma nuvem pequena descobre como ajudar um jardim com sede.', [
        'Era uma vez uma nuvem pequena chamada Nuvi.',
        'Lá embaixo, o jardim da dona Rosa estava seco. As flores estavam murchas, e a terra estava rachada.',
        'A Nuvi queria fazer chover, mas ela era pequena demais.',
        'Então ela chamou as amigas: — Nuvens, vamos nos juntar?',
        'As nuvens se abraçaram e ficaram grandes e cinzentas. E a chuva caiu, plic, plic, plic!',
        'No dia seguinte, as flores estavam abertas e coloridas. A Nuvi sorriu lá de cima.',
        'Ela aprendeu que, juntas, as nuvens conseguem muito mais.'],
        ['NUVEM', 'CHUVA', 'JARDIM', 'FLOR', 'JUNTAS'],
        [q('Por que a Nuvi não conseguia fazer chover sozinha?', ['Porque era pequena demais', 'Porque estava dormindo', 'Porque não gostava de chuva', 'Porque era noite'], 0),
         q('O que as nuvens fizeram para a chuva cair?', linhas=1, resposta='Elas se juntaram (se abraçaram).'),
         q('Conte uma coisa que você faz melhor junto com alguém.', linhas=2, resposta='Resposta pessoal.')]),
    livro('h02', 'O sapo que queria voar', 'Um sapinho sonha em voar e descobre o que sabe fazer de melhor.', [
        'Na beira da lagoa morava o sapo Tito.',
        'Todo dia ele olhava os passarinhos e suspirava: — Eu queria voar!',
        'Tito subiu numa pedra, abriu os braços e pulou. Tchibum! Caiu na água.',
        'A garça Lia riu baixinho e disse: — Tito, você não voa, mas pula como ninguém!',
        'Tito pensou e pulou de folha em folha, bem longe, bem alto.',
        'Os passarinhos pararam para olhar. — Que salto incrível! — disseram.',
        'Naquele dia, Tito ficou feliz sendo um sapo pulador.']),
    livro('h03', 'O guarda-chuva amarelo', 'Num dia de chuva, um guarda-chuva vira abrigo para muitos amigos.', [
        'Bia ganhou um guarda-chuva amarelo, grande e bonito.',
        'Quando começou a chover, ela abriu o guarda-chuva e saiu para a escola.',
        'No caminho, viu o Caio molhado. — Vem comigo! — disse Bia.',
        'Depois viram a Duda e o cachorrinho Pipoca. Todos entraram embaixo do guarda-chuva.',
        'Ficou apertado, mas ninguém se molhou.',
        'Na escola, a professora perguntou: — Quem trouxe esse guarda-chuva tão cheio de amigos?',
        'Bia riu. Dividir deixou o dia de chuva muito mais alegre.']),
    livro('h04', 'Lili e o dente mole', 'Lili tem medo do dente que está caindo, até entender o que está acontecendo.', [
        'O dente da frente da Lili estava mole. Mexia para lá e para cá.',
        'Lili ficou com medo. — E se doer? E se eu ficar sem dente para sempre?',
        'A vovó explicou: — Esse é um dente de leite. Ele cai para dar lugar a um dente novo e forte.',
        'Na hora do lanche, Lili mordeu uma maçã. E o dente saiu!',
        'Não doeu quase nada. Lili olhou no espelho e deu um sorriso janelinha.',
        'Alguns dias depois, um dentinho novo começou a aparecer.',
        'Lili descobriu que crescer às vezes dá medo, mas também é muito legal.']),
    livro('h05', 'O caracol apressado', 'Um caracol que quer chegar logo aprende a aproveitar o caminho.', [
        'O caracol Juca queria chegar primeiro na festa da floresta.',
        '— Rápido, rápido! — dizia ele, mas andava devagarinho.',
        'No caminho, a joaninha mostrou uma flor nova. O grilo tocou uma música. A formiga deu uma folha fresquinha.',
        'Juca parou para ver, ouvir e provar cada coisa.',
        'Quando chegou à festa, a festa já tinha começado.',
        'Mas Juca tinha tantas histórias para contar que todo mundo sentou para ouvir.',
        'Naquele dia, ele aprendeu que o caminho também é uma festa.']),
    livro('h06', 'A estrela que caiu no quintal', 'Duas crianças encontram uma luz no quintal e descobrem o que ela é.', [
        'Numa noite quente, Davi e Ana viram uma luz piscando no quintal.',
        '— Uma estrela caiu! — gritou Ana.',
        'Os dois foram bem devagar até a luz. Ela piscava, apagava e piscava de novo.',
        'Davi chegou bem pertinho e viu: era um vaga-lume!',
        'Logo apareceu outro, e mais outro. O quintal ficou cheio de luzinhas.',
        'Eles não pegaram os vaga-lumes. Só ficaram olhando, quietinhos.',
        'Naquela noite, o quintal virou um céu cheio de estrelas.']),
    livro('h07', 'Bento e a bicicleta', 'Bento cai, tenta de novo e aprende a andar de bicicleta.', [
        'Bento ganhou uma bicicleta azul, mas não sabia andar.',
        'Na primeira vez, ele caiu. Na segunda, caiu de novo.',
        'Bento ficou bravo e disse: — Eu nunca vou conseguir!',
        'O papai segurou o banco da bicicleta e falou: — Olhe para a frente e pedale devagar.',
        'Bento tentou mais uma vez. E mais uma. E mais uma.',
        'De repente, olhou para trás e viu: o papai já tinha soltado o banco havia tempo!',
        'Bento estava andando sozinho. Tentar de novo tinha valido a pena.']),
    livro('h08', 'A formiga que contava', 'Uma formiga organizada ajuda as amigas a contar de 1 a 10.', [
        'A formiga Fifi adorava contar.',
        'De manhã, ela contou as folhas do caminho: 1, 2, 3, 4, 5.',
        'À tarde, contou as amigas que voltaram para o formigueiro: 6, 7, 8, 9, 10!',
        'Mas faltava uma. Fifi contou de novo: só 10. Quem estava faltando?',
        'Era a formiga Nina, que tinha ficado presa numa pedrinha.',
        'Fifi chamou as outras, e todas juntas empurraram a pedra.',
        'Agora eram 11 formigas em casa. Fifi sorriu: contar também serve para cuidar dos amigos.']),
    livro('h09', 'O dia em que a Nuvi ficou cinza', 'A Nuvi fica triste e descobre que falar sobre o que sente ajuda.', [
        'Um dia, a Nuvi acordou cinza. Ela não sabia bem por quê.',
        'Não quis brincar e ficou paradinha num canto do céu.',
        'O Sol chegou perto e perguntou: — Nuvi, o que você está sentindo?',
        'A Nuvi pensou um pouco e respondeu: — Estou triste. Minha amiga foi morar longe.',
        'O Sol não disse que ia passar logo. Ele só ficou ali com ela.',
        'Pouco a pouco, a Nuvi foi ficando mais clarinha.',
        'Ela descobriu que contar o que sente para alguém deixa o coração mais leve.']),
    livro('h10', 'O piquenique das cores', 'Cada amigo leva uma comida de uma cor, e o piquenique vira um arco-íris.', [
        'A turma combinou um piquenique no parque. Cada um ia levar uma comida de uma cor.',
        'A Maria levou morangos vermelhos. O João levou bananas amarelas.',
        'A Laura levou uvas roxas, e o Pedro levou alface verde.',
        'O Téo levou laranjas cor de laranja, claro!',
        'Quando colocaram tudo na toalha, olharam e gritaram: — Um arco-íris de comida!',
        'Todos comeram um pouco de cada cor e ficaram com a barriga feliz.',
        'No fim, a Maria disse: — Quanto mais cores, mais gostoso fica.']),
]
# palavras e perguntas dos livros 2 a 10
EXTRAS = {
    'h02': (['SAPO', 'LAGOA', 'VOAR', 'PULO', 'GARÇA'],
            [q('O que o sapo Tito queria fazer?', ['Nadar', 'Voar', 'Cantar', 'Dormir'], 1),
             q('O que Tito descobriu que sabia fazer muito bem?', linhas=1, resposta='Pular (saltar) bem longe e bem alto.'),
             q('O que você sabe fazer muito bem?', linhas=2, resposta='Resposta pessoal.')]),
    'h03': (['CHUVA', 'AMARELO', 'ESCOLA', 'AMIGOS', 'DIVIDIR'],
            [q('De que cor era o guarda-chuva da Bia?', ['Azul', 'Vermelho', 'Amarelo', 'Verde'], 2),
             q('Quem ficou embaixo do guarda-chuva com a Bia?', linhas=1, resposta='Caio, Duda e o cachorrinho Pipoca.'),
             q('Conte uma vez em que você dividiu alguma coisa.', linhas=2, resposta='Resposta pessoal.')]),
    'h04': (['DENTE', 'VOVÓ', 'MAÇÃ', 'ESPELHO', 'SORRISO'],
            [q('Por que o dente de leite cai?', ['Porque a Lili comeu doce', 'Para dar lugar a um dente novo', 'Porque a vovó puxou', 'Porque estava doente'], 1),
             q('O que a Lili estava comendo quando o dente saiu?', linhas=1, resposta='Uma maçã.'),
             q('Você já perdeu um dente? Como foi?', linhas=2, resposta='Resposta pessoal.')]),
    'h05': (['CARACOL', 'FESTA', 'JOANINHA', 'GRILO', 'CAMINHO'],
            [q('Para onde o caracol Juca queria ir?', ['Para a escola', 'Para a festa da floresta', 'Para casa', 'Para o rio'], 1),
             q('Quem o Juca encontrou no caminho?', linhas=1, resposta='A joaninha, o grilo e a formiga.'),
             q('O que você gosta de ver no caminho de casa até a escola?', linhas=2, resposta='Resposta pessoal.')]),
    'h06': (['ESTRELA', 'QUINTAL', 'LUZ', 'NOITE', 'VAGA-LUME'],
            [q('O que era a luz que piscava no quintal?', ['Uma estrela', 'Uma lanterna', 'Um vaga-lume', 'A lua'], 2),
             q('Por que Davi e Ana não pegaram os vaga-lumes?', linhas=1, resposta='Para não machucar; preferiram só olhar.'),
             q('Que bicho você gostaria de ver de pertinho?', linhas=2, resposta='Resposta pessoal.')]),
    'h07': (['BICICLETA', 'AZUL', 'PEDALAR', 'PAPAI', 'TENTAR'],
            [q('De que cor era a bicicleta do Bento?', ['Azul', 'Vermelha', 'Verde', 'Amarela'], 0),
             q('O que o papai ensinou ao Bento?', linhas=1, resposta='Olhar para a frente e pedalar devagar.'),
             q('Conte algo que você aprendeu tentando várias vezes.', linhas=2, resposta='Resposta pessoal.')]),
    'h08': (['FORMIGA', 'CONTAR', 'FOLHA', 'PEDRA', 'AMIGAS'],
            [q('Quantas formigas ficaram em casa no fim da história?', ['9', '10', '11', '12'], 2),
             q('Quem estava faltando e por quê?', linhas=1, resposta='A formiga Nina, presa numa pedrinha.'),
             q('Conte quantas janelas tem na sua casa e escreva o número.', linhas=1, resposta='Resposta pessoal.')]),
    'h09': (['TRISTE', 'SOL', 'CÉU', 'AMIGA', 'CORAÇÃO'],
            [q('Como a Nuvi estava se sentindo?', ['Feliz', 'Com sono', 'Triste', 'Com fome'], 2),
             q('O que o Sol fez para ajudar a Nuvi?', linhas=1, resposta='Perguntou o que ela sentia e ficou com ela.'),
             q('Com quem você conversa quando está triste?', linhas=2, resposta='Resposta pessoal.')]),
    'h10': (['PIQUENIQUE', 'CORES', 'MORANGO', 'BANANA', 'UVA'],
            [q('Que cor tinham os morangos da Maria?', ['Amarela', 'Roxa', 'Vermelha', 'Verde'], 2),
             q('Por que disseram que era um arco-íris de comida?', linhas=1, resposta='Porque havia comidas de muitas cores.'),
             q('Que comida colorida você levaria ao piquenique?', linhas=2, resposta='Resposta pessoal.')]),
}
for liv in LIVROS:
    if liv['id'] in EXTRAS:
        pal, per = EXTRAS[liv['id']]
        liv['blocos'] = [b for b in liv['blocos'] if b['t'] == 'texto'] + [{'t': 'palavras', 'titulo': 'Palavras da história', 'itens': pal}] + \
                        [dict(p, **({'titulo': CONV} if i == 0 else {})) for i, p in enumerate(per)] + [DES_HIST]

def projeto(id_, titulo, faixa, resumo, materiais, passos, registro, seguranca, extra=None):
    blocos = [{'t': 'lista', 'titulo': 'Você vai precisar de', 'itens': materiais},
              {'t': 'passos', 'itens': passos}]
    blocos += extra or []
    blocos += [registro, {'t': 'dica', 'titulo': 'Para o adulto', 'texto': seguranca}]
    return {'id': id_, 'colecao': P, 'faixa': faixa, 'titulo': titulo, 'resumo': resumo, 'blocos': blocos}

PROJETOS = [
    projeto('p01', 'Horta na garrafa', 'Férias · 1º ao 5º ano', 'Plantar uma semente, cuidar todo dia e registrar como ela cresce.',
            ['1 garrafa PET cortada ao meio', 'Terra', 'Sementes de feijão ou alpiste', 'Água', 'Um lugar com sol'],
            ['Peça a um adulto para cortar a garrafa ao meio e fazer furinhos no fundo.', 'Coloque terra até quase a borda.', 'Faça buraquinhos com o dedo e coloque 3 sementes.', 'Cubra com um pouco de terra e regue devagar.', 'Deixe num lugar com sol e regue um pouco todo dia.', 'Observe e anote o que mudou a cada dia.'],
            {'t': 'desenho', 'enunciado': 'Desenhe como a sua planta está no 1º dia e no 7º dia.', 'altura': 60},
            'O corte da garrafa deve ser feito por um adulto. O feijão costuma brotar em poucos dias, o que mantém a criança animada.',
            [q('Quantos dias a semente levou para brotar?', linha=True, resposta='Resposta pessoal.')]),
    projeto('p02', 'Diário das nuvens', 'Férias · 1º ao 5º ano', 'Olhar o céu durante uma semana e descobrir formas e tipos de nuvem.',
            ['Este diário', 'Lápis de cor', 'Um lugar para olhar o céu'],
            ['Escolha um horário do dia para olhar o céu.', 'Observe: tem muitas nuvens, poucas ou nenhuma?', 'Procure formas: um bicho, um rosto, um objeto.', 'Desenhe o céu do dia no quadro abaixo.', 'Repita por 7 dias e compare.'],
            {'t': 'desenho', 'enunciado': 'O céu de hoje (desenhe e escreva o dia):', 'altura': 60},
            'Nunca olhar diretamente para o sol. Aproveite para conversar sobre chuva, calor e vento.',
            [q('Que forma você viu numa nuvem?', linha=True, resposta='Resposta pessoal.')]),
    projeto('p03', 'Teatro de fantoches de meia', 'Férias · 1º ao 5º ano', 'Criar personagens com meias velhas e apresentar uma história para a família.',
            ['Meias velhas', 'Botões, retalhos ou papel colorido', 'Cola branca', 'Canetinhas', 'Uma caixa de papelão para o palco'],
            ['Escolha uma meia para cada personagem.', 'Cole olhos, boca e cabelo com o que tiver em casa.', 'Corte uma janela na caixa para virar o palco.', 'Invente uma história curta com começo, meio e fim.', 'Ensaie e apresente para a família.'],
            {'t': 'desenho', 'enunciado': 'Desenhe os personagens do seu teatro.', 'altura': 50},
            'Ajude com a tesoura e a cola. Se a criança travar na história, use um conto conhecido ou uma das histórias da Nuvi Livros.',
            [q('Qual é o nome da sua história?', linha=True, resposta='Resposta pessoal.')]),
    projeto('p04', 'Caça ao tesouro em casa', 'Férias · 1º ao 5º ano', 'Ler pistas, seguir um mapa e encontrar o tesouro escondido.',
            ['Papel para as pistas', 'Lápis', 'Um "tesouro" (uma fruta, um desenho, um brinquedo)'],
            ['O adulto esconde o tesouro e escreve 4 ou 5 pistas curtas.', 'Cada pista leva até a próxima. Ex.: "Onde a gente guarda o leite?"', 'A criança lê cada pista em voz alta antes de procurar.', 'Desenhe um mapa da casa marcando onde estavam as pistas.', 'Depois, troquem: a criança esconde e escreve as pistas.'],
            {'t': 'desenho', 'enunciado': 'Desenhe o mapa da sua casa com o caminho do tesouro.', 'altura': 60},
            'Escreva as pistas em letra de forma e com frases curtas. Ler para achar o tesouro é uma leitura com motivo de verdade.'),
    projeto('p05', 'Jornal da família', 'Férias · 2º ao 5º ano', 'Entrevistar alguém da família e escrever uma notícia de verdade.',
            ['Papel', 'Lápis e canetinhas', 'Alguém para entrevistar'],
            ['Escolha quem vai entrevistar: avó, tio, vizinho.', 'Escreva 3 perguntas. Ex.: "Como era a sua escola?"', 'Faça a entrevista e anote as respostas.', 'Escreva uma manchete bem chamativa.', 'Monte a página do jornal com texto e desenho.'],
            {'t': 'desenho', 'enunciado': 'Faça aqui o desenho da sua notícia.', 'altura': 45},
            'Ajude a transformar as respostas em frases. Vale ler o jornal pronto em voz alta no jantar.',
            [q('Escreva a manchete do seu jornal:', linhas=2, resposta='Resposta pessoal.')]),
    projeto('p06', 'Cores escondidas na canetinha', 'Férias · 2º ao 5º ano', 'Um experimento simples para descobrir que uma cor pode ser feita de outras cores.',
            ['Papel-toalha ou filtro de café', 'Canetinhas que não sejam permanentes', 'Um copo com um pouco de água'],
            ['Corte uma tira de papel-toalha.', 'Faça uma bolinha de canetinha a 2 dedos da ponta da tira.', 'Coloque a ponta da tira na água, sem molhar a bolinha.', 'Espere 10 minutos e observe a água subir.', 'Veja as cores que aparecem e anote.', 'Repita com outras cores e compare.'],
            {'t': 'desenho', 'enunciado': 'Desenhe e pinte o que apareceu na sua tira.', 'altura': 45},
            'Use canetinha comum (lavável): a permanente não funciona. A cor preta e a marrom costumam mostrar mais cores escondidas.',
            [q('Qual cor de canetinha mostrou mais cores escondidas?', linha=True, resposta='Resposta pessoal (costuma ser a preta ou a marrom).')]),
    projeto('p07', 'Massinha caseira', 'Férias · 1º ao 5º ano', 'Fazer massinha de modelar em casa e treinar medidas numa receita.',
            ['2 xícaras de farinha de trigo', '1 xícara de sal', '1 xícara de água', '1 colher de óleo', 'Corante alimentício (opcional)'],
            ['Leia a receita inteira com um adulto antes de começar.', 'Misture a farinha e o sal numa tigela.', 'Junte a água aos poucos, mexendo.', 'Coloque o óleo e o corante e amasse bem.', 'Se grudar, ponha mais farinha. Se esfarelar, um pouco de água.', 'Modele bichos, letras e o seu nome!'],
            {'t': 'desenho', 'enunciado': 'Desenhe o que você modelou com a massinha.', 'altura': 45},
            'A massinha não é para comer. Guarde em pote fechado. Medir xícaras e colheres é matemática de verdade: conte junto com a criança.'),
    projeto('p08', 'O livro da minha história', 'Férias · 1º ao 5º ano', 'Criar um livrinho sobre a própria vida, com desenhos e frases.',
            ['Folhas de papel', 'Lápis de cor', 'Grampeador ou barbante', 'Fotos da família (opcional)'],
            ['Dobre 3 folhas ao meio para formar um livrinho.', 'Na capa, escreva o título: "A história de (seu nome)".', 'Em cada página, desenhe e escreva uma frase: quando nasci, minha família, do que gosto, o que quero ser.', 'Peça ajuda para lembrar fatos da sua vida.', 'Grampeie ou costure com barbante e leia para alguém.'],
            {'t': 'desenho', 'enunciado': 'Desenhe aqui a capa do seu livro.', 'altura': 55},
            'Ajude a lembrar histórias da família. Escrever sobre si mesma dá vontade de ler e escrever mais.',
            [q('Escreva uma frase que vai estar no seu livro:', linhas=2, resposta='Resposta pessoal.')]),
]

COLECOES = [
    {'id': 'leituras', 'nome': L, 'descricao': 'Fichas para aprender a ler: vogais, famílias silábicas, rimas e primeiros textinhos.'},
    {'id': 'livros', 'nome': LV, 'descricao': '10 historinhas para ler junto, com perguntas e um espaço para desenhar.'},
    {'id': 'projetos', 'nome': P, 'descricao': 'Atividades dinâmicas para as férias: experimentos, teatro, horta e muito mais.'},
]
for col, itens in [('leituras', LEITURAS), ('livros', LIVROS), ('projetos', PROJETOS)]:
    for i in itens: i['grupo'] = col

# turmas de cada material (a aba LER separa por turma)
A = 'Alfabetização'
TURMAS = {
    **{k: [A, '1º ano'] for k in ['l01', 'l02', 'l03', 'l04', 'l05']},
    **{k: [A, '1º ano', '2º ano'] for k in ['l06', 'l07', 'l08']},
    **{k: ['1º ano', '2º ano'] for k in ['h01', 'h02', 'h03', 'h04', 'h05']},
    **{k: ['2º ano', '3º ano'] for k in ['h06', 'h07', 'h08', 'h09', 'h10']},
    **{k: ['1º ano', '2º ano', '3º ano', '4º ano', '5º ano'] for k in ['p01', 'p02', 'p03', 'p04', 'p07', 'p08']},
    **{k: ['2º ano', '3º ano', '4º ano', '5º ano'] for k in ['p05', 'p06']},
}
for i in LEITURAS + LIVROS + PROJETOS:
    i['turmas'] = TURMAS[i['id']]

saida = {'versao': '2026-12-04', 'aviso': 'Materiais da Revisô. Conteúdo inicial: passa pela revisão da professora antes da publicação.',
         'colecoes': COLECOES, 'itens': LEITURAS + LIVROS + PROJETOS}
destino = pathlib.Path(__file__).resolve().parents[2] / 'public' / 'app' / 'nuvi.json'
destino.write_text(json.dumps(saida, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
print(len(LEITURAS), len(LIVROS), len(PROJETOS), destino, destino.stat().st_size)
