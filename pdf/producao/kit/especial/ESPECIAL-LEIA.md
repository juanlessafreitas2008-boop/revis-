# Especial de fim de ano e férias · guia de produção

São **50 atividades dinâmicas por ano**, do 1º ano do Fundamental à 3ª série do Ensino Médio (600 no total), para usar de dezembro a fevereiro: Natal, Ano Novo, férias, volta às aulas e Carnaval.
Servem para a família fazer em casa e para o professor usar em sala. O app monta a tela e o PDF sozinho, com gabarito no fim.
Você só escreve o **conteúdo**. Não mexa em nenhum outro arquivo do projeto.

Leia antes o guia do Kit (`pdf/producao/kit/KIT-LEIA.md`): **todas as regras de conteúdo, blocos, questões e BNCC de lá valem aqui**. Este guia só diz o que muda.

## Onde salvar
`pdf/producao/kit/especial/entrada/<pasta-da-série>/<id>.json` (pastas iguais às do Kit: `1-ano` … `9-ano`, `1-serie-em` … `3-serie-em`).

Id = `e<série>-<tema>-<n>`, com série `01` a `12` (como no Kit) e tema:

| tema | código | quantas por ano |
|---|---|---|
| Natal e fim de ano | `natal` | 15 (`-01` a `-15`) |
| Ano Novo | `anonovo` | 8 |
| Férias | `ferias` | 15 |
| Volta às aulas | `voltaaulas` | 7 |
| Carnaval | `carnaval` | 5 |

Número sempre com 2 algarismos. Ex.: `e04-natal-02` = 4º ano, 2ª atividade de Natal.

## Formato
```json
{
 "id": "e04-natal-02",
 "colecao": "Especial de fim de ano e férias",
 "tema": "Natal e fim de ano",
 "serie": "4º ano",
 "materia": "Matemática",
 "faixa": "Matemática · 4º ano",
 "titulo": "Até 8 palavras, claro e convidativo",
 "resumo": "Uma frase dizendo o que a turma vai fazer e treinar.",
 "tipo": "explicacao",
 "duracao": "40 min",
 "bncc": ["EF04MA..."],
 "blocos": [ ... ]
}
```
- `tema` é exatamente um destes: "Natal e fim de ano", "Ano Novo", "Férias", "Volta às aulas", "Carnaval".
- `materia`: uma matéria do Kit daquela série (no 1º ao 5º ano não há Inglês). **Varie as matérias**: nas 50 do ano use todas as matérias da série, com pelo menos 10 de Português e 10 de Matemática, e varie também dentro de cada tema. Não repita a mesma dinâmica (bingo, caça-palavras, amigo secreto...) mais de 2 vezes no ano, e espalhe as habilidades BNCC.
- `tipo` é sempre `"explicacao"`. `duracao` é o tempo da dinâmica ("30 min", "50 min", "2 aulas").

## Blocos (nesta ordem)
1. `{"t":"dica","titulo":"Vamos entender", "texto": ...}`: o conteúdo da matéria ligado ao tema, com um exemplo (40 a 110 palavras).
2. **A dinâmica**: `{"t":"passos","titulo":"Dinâmica: <nome da brincadeira, jogo, experimento ou desafio>","itens":[4 a 7 passos]}`. Precisa dar para fazer em casa **ou** em sala, com material simples e barato (papel, lápis, tampinhas, caixa, barbante, dado, sucata). Diga nos passos como fazer em grupo e como fazer sozinho ou em família, quando mudar.
3. `{"t":"lista","titulo":"Materiais","itens":[...]}`.
4. Opcional: mais 1 ou 2 blocos de apoio (`texto`, `tabela`, `subtitulo`).
5. **8 a 12 questões** (as regras de questão do Kit valem: múltipla escolha com `correta`, ou `linha`/`linhas` com `resposta`), ligadas à dinâmica e ao conteúdo. Pode haver até 3 de "Resposta pessoal." (registro, opinião, criação).

## Cuidados com os temas
- **Natal**: trate como festa cultural celebrada por muitas famílias no Brasil (presentes, solidariedade, ceia, enfeites, cartões, receitas, tradições de outros países). Respeite quem não comemora: nada de pregação religiosa, e nunca diga que toda criança ganha presente. Nada de "Papai Noel não existe".
- **Ano Novo**: metas, calendário, contagem regressiva, tradições, fusos horários (anos finais e EM).
- **Férias**: brincadeiras, leitura, natureza, organização do tempo, cuidados no sol e na água, viagem (sem supor que a família viaja ou tem dinheiro).
- **Volta às aulas**: organização do material, rotina, apresentação da turma, revisão leve.
- **Carnaval**: marchinhas, frevo, samba, maracatu, blocos, fantasias de sucata, máscaras, ritmo e matemática de padrões. Nada de bebida alcoólica.
- **Fato não se inventa**: datas e origens só as certas e conhecidas. Não escreva a data do Carnaval de um ano específico. Receita só com medidas comuns e sem forno ou fogo para crianças pequenas (diga "com ajuda de um adulto" quando houver faca ou fogão).
- Contas: confira **rodando Python** antes de salvar.

## Conferir
```
python3 pdf/producao/kit/especial/validar_especial.py 4-ano
```
Corrija todo ERRO. O validador também mostra quantas faltam por tema e quantas matérias diferentes o ano tem.
