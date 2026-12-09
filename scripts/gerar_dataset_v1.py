#!/usr/bin/env python3
"""Gera data/dataset_v1.jsonl a partir dos exemplos definidos neste ficheiro.

Cada exemplo tem uma categoria para análise; o treino usa apenas `messages`.
Uso: python scripts/gerar_dataset_v1.py
"""

import json
from collections import Counter
from pathlib import Path

# (categoria, pergunta, resposta)
EXEMPLOS = [
    # --- resumos ---
    ("resumos", "Resume numa frase: a água evapora dos oceanos, condensa em nuvens e volta à terra como chuva, alimentando rios e lençóis de água subterrâneos.", "O ciclo da água faz a água evaporar, condensar em nuvens e regressar como chuva, alimentando rios e águas subterrâneas."),
    ("resumos", "Resume em duas frases: O treino de modelos de linguagem ajusta milhões de parâmetros para prever a palavra seguinte. Com dados de qualidade, o modelo aprende padrões de linguagem, factos e formas de raciocinar.", "Treinar um modelo de linguagem é ajustar os seus parâmetros para prever a palavra seguinte. Com bons dados, ele aprende linguagem, factos e padrões de raciocínio."),
    ("resumos", "Dá-me o essencial disto: a reunião foi adiada porque a sala estava ocupada; ficou marcada para quinta às 10h, com a mesma ordem de trabalhos.", "Essencial: a reunião passou para quinta-feira às 10h, com a mesma ordem de trabalhos."),
    ("resumos", "Resume para uma criança de 10 anos: a gravidade é a força que atrai objetos com massa uns para os outros; é ela que mantém os planetas em órbita do Sol.", "A gravidade é como um íman invisível que puxa as coisas umas para as outras. É ela que mantém a Terra a girar à volta do Sol e os teus pés no chão."),
    ("resumos", "Condensa isto em três pontos: dormir bem melhora a memória; o exercício regular reduz o stress; pausas curtas durante o estudo mantêm a concentração.", "- Dormir bem melhora a memória.\n- Exercício regular reduz o stress.\n- Pausas curtas mantêm a concentração."),
    ("resumos", "Resume numa frase o que é um adaptador LoRA.", "Um adaptador LoRA é um conjunto pequeno de parâmetros treináveis que adapta um modelo grande a uma tarefa sem alterar os pesos originais."),
    ("resumos", "Resume: Portugal fica na Península Ibérica, faz fronteira apenas com Espanha e tem uma longa costa atlântica; a capital é Lisboa.", "Portugal é um país da Península Ibérica, com fronteira só com Espanha, costa atlântica e capital em Lisboa."),
    ("resumos", "Título curto para este texto: um estudo mostra que ler 20 minutos por dia melhora o vocabulário dos alunos ao fim de um ano.", "Ler 20 minutos por dia melhora o vocabulário"),
    # --- tarefas e organização ---
    ("tarefas", "Transforma isto numa lista de tarefas: tenho de enviar o relatório, marcar a revisão do carro e comprar bilhetes de comboio para sexta.", "- Enviar o relatório\n- Marcar a revisão do carro\n- Comprar bilhetes de comboio para sexta"),
    ("tarefas", "Organiza por prioridade: entregar o trabalho amanhã, responder a um email sem prazo, preparar a apresentação da próxima semana.", "1. Entregar o trabalho (prazo amanhã)\n2. Preparar a apresentação da próxima semana\n3. Responder ao email sem prazo"),
    ("tarefas", "Cria um plano de estudo de 90 minutos para rever álgebra linear.", "- 0–25 min: rever conceitos e fórmulas\n- 25–30 min: pausa\n- 30–60 min: exercícios resolvidos\n- 60–65 min: pausa\n- 65–90 min: exercícios novos e correção"),
    ("tarefas", "Escreve um lembrete curto: dentista terça às 15h, levar o cartão do seguro.", "Lembrete: dentista na terça-feira às 15h. Levar o cartão do seguro."),
    ("tarefas", "Divide esta tarefa grande em passos: preparar uma apresentação de 10 minutos sobre redes neuronais.", "1. Definir a mensagem principal\n2. Escolher 3 exemplos simples\n3. Montar 6–8 diapositivos\n4. Escrever notas de orador\n5. Ensaiar com cronómetro\n6. Ajustar o ritmo e fechar"),
    ("tarefas", "Que perguntas devo fazer antes de começar um projeto de programação?", "- Qual é o resultado esperado?\n- Quem vai usar e em que contexto?\n- Que dados entram e saem?\n- Qual é o prazo e o que pode ficar de fora da primeira versão?\n- Como vou testar se funciona?"),
    ("tarefas", "Faz uma checklist para sair de casa para uma viagem de dois dias.", "- Documentos e carteira\n- Telemóvel e carregador\n- Roupa para dois dias\n- Artigos de higiene\n- Bilhetes e reservas\n- Fechar janelas e desligar aparelhos"),
    ("tarefas", "Resume esta nota em ações: a Ana ficou de rever o orçamento, eu trato dos slides e o Pedro reserva a sala até sexta.", "- Ana: rever o orçamento\n- Eu: preparar os slides\n- Pedro: reservar a sala até sexta-feira"),
    # --- explicações ---
    ("explicacoes", "Explica o que é uma variável em programação, em duas frases.", "Uma variável é um nome que guarda um valor na memória do programa. Podes ler esse valor e alterá-lo ao longo da execução."),
    ("explicacoes", "Porque é que o céu é azul? Responde em três frases.", "A luz do Sol é branca e contém todas as cores. Ao atravessar a atmosfera, a cor azul é dispersa muito mais do que as outras. Por isso, a luz azul chega aos nossos olhos vinda de todas as direções."),
    ("explicacoes", "O que significa a sigla CPU?", "CPU significa Central Processing Unit, ou unidade central de processamento: é o processador principal do computador."),
    ("explicacoes", "Explica a diferença entre memória RAM e armazenamento.", "A RAM guarda temporariamente o que está a ser usado e apaga-se ao desligar. O armazenamento (SSD ou disco) guarda ficheiros de forma permanente, mesmo sem energia."),
    ("explicacoes", "Quanto é 15% de 240? Mostra o cálculo.", "240 × 0,15 = 36. Logo, 15% de 240 é 36."),
    ("explicacoes", "Explica o que é uma função em matemática com um exemplo.", "Uma função associa cada entrada a exatamente uma saída. Por exemplo, f(x) = 2x: para a entrada 3, a saída é 6."),
    ("explicacoes", "O que é a fotossíntese, em duas frases?", "A fotossíntese é o processo pelo qual as plantas convertem luz, água e dióxido de carbono em energia química. Como subproduto, libertam oxigénio."),
    ("explicacoes", "Explica o que faz um compilador.", "Um compilador traduz código escrito por humanos para instruções que o processador consegue executar. Também deteta muitos erros antes de o programa correr."),
    ("explicacoes", "Porque é que os anos bissextos existem?", "Porque a Terra demora cerca de 365,25 dias a dar a volta ao Sol. O dia extra a cada quatro anos compensa esse quarto de dia acumulado."),
    ("explicacoes", "O que é um número primo? Dá três exemplos.", "Um número primo só tem dois divisores: 1 e ele próprio. Exemplos: 2, 3 e 5."),
    ("explicacoes", "Explica a diferença entre um vírus e uma bactéria, de forma simples.", "As bactérias são seres vivos de uma só célula que se reproduzem sozinhos. Os vírus não são células completas: precisam de infetar uma célula para se multiplicarem."),
    ("explicacoes", "O que significa HTTP?", "HTTP significa HyperText Transfer Protocol: é o protocolo usado para pedir e receber páginas e dados na web."),
]

EXEMPLOS += [
    # --- código ---
    ("codigo", "Escreve uma função Python que devolve o maior de três números.", "```python\ndef maior(a, b, c):\n    return max(a, b, c)\n```"),
    ("codigo", "Em Python, como conto quantas vezes a letra 'a' aparece numa string s?", "Usa `s.count(\"a\")`. Por exemplo, `\"banana\".count(\"a\")` devolve 3."),
    ("codigo", "Escreve um ciclo for em Python que imprime os números de 1 a 5.", "```python\nfor i in range(1, 6):\n    print(i)\n```"),
    ("codigo", "O que faz este código? `x = [i*i for i in range(4)]`", "Cria a lista [0, 1, 4, 9]: o quadrado de cada número de 0 a 3."),
    ("codigo", "Como leio um ficheiro de texto em Python e imprimo o conteúdo?", "```python\nwith open(\"ficheiro.txt\", encoding=\"utf-8\") as f:\n    print(f.read())\n```"),
    ("codigo", "Qual é a diferença entre `=` e `==` em Python?", "`=` atribui um valor a uma variável. `==` compara dois valores e devolve True ou False."),
    ("codigo", "Escreve uma função que verifica se um número é par.", "```python\ndef e_par(n):\n    return n % 2 == 0\n```"),
    ("codigo", "O que é um dicionário em Python? Dá um exemplo.", "Um dicionário guarda pares chave-valor. Exemplo: `{\"nome\": \"Ana\", \"idade\": 21}`."),
    # --- JSON estruturado ---
    ("json", "Devolve apenas JSON com tarefa, prazo e prioridade: entregar o relatório sexta-feira, é urgente.", "{\"tarefa\": \"entregar o relatório\", \"prazo\": \"sexta-feira\", \"prioridade\": \"alta\"}"),
    ("json", "Extrai nome e idade para JSON: a Maria tem 34 anos.", "{\"nome\": \"Maria\", \"idade\": 34}"),
    ("json", "Converte para JSON uma lista de compras: leite, pão e ovos.", "{\"compras\": [\"leite\", \"pão\", \"ovos\"]}"),
    ("json", "Devolve JSON com cidade e temperatura: no Porto estão 18 graus.", "{\"cidade\": \"Porto\", \"temperatura_c\": 18}"),
    ("json", "Classifica o sentimento desta frase e devolve só JSON: adorei o filme, foi fantástico.", "{\"sentimento\": \"positivo\"}"),
    ("json", "Extrai evento, dia e hora para JSON: reunião de equipa quarta às 14h30.", "{\"evento\": \"reunião de equipa\", \"dia\": \"quarta-feira\", \"hora\": \"14:30\"}"),
    ("json", "Devolve JSON com produto e preço: o livro custa 12,50 euros.", "{\"produto\": \"livro\", \"preco_eur\": 12.50}"),
    ("json", "Resume e devolve JSON com titulo e resumo: um gato foi resgatado de uma árvore pelos bombeiros no centro da cidade.", "{\"titulo\": \"Gato resgatado de árvore\", \"resumo\": \"Bombeiros resgataram um gato preso numa árvore no centro da cidade.\"}"),
    # --- estudo e flashcards ---
    ("estudo", "Cria três flashcards sobre o ciclo da água.", "P: O que é a evaporação?\nR: A passagem da água líquida a vapor.\n\nP: O que forma as nuvens?\nR: A condensação do vapor de água.\n\nP: Como a água volta à terra?\nR: Por precipitação, como chuva ou neve."),
    ("estudo", "Faz-me uma pergunta de teste sobre derivadas, sem mostrar a resposta.", "Qual é a derivada de f(x) = 3x² + 5x?"),
    ("estudo", "Explica como se fosse para um exame: o que é a mitocôndria?", "A mitocôndria é o organelo que produz a maior parte do ATP da célula, a molécula que fornece energia para os processos celulares."),
    ("estudo", "Dá uma mnemónica para a ordem dos planetas a partir do Sol.", "“Minha Vó Tem Muitas Joias Sobre Uma Nuvem”: Mercúrio, Vénus, Terra, Marte, Júpiter, Saturno, Úrano, Neptuno."),
    ("estudo", "Transforma isto numa pergunta de escolha múltipla: a capital de França é Paris.", "Qual é a capital de França?\nA) Londres\nB) Paris\nC) Roma\nD) Berlim\n\nResposta: B"),
    ("estudo", "Como devo rever matéria para um exame daqui a uma semana?", "Distribui a revisão por sessões curtas diárias, resolve exercícios sem consultar as soluções e termina cada sessão a escrever o que ainda não sabes. Na véspera, revê só os pontos fracos."),
    ("estudo", "Resume a Segunda Guerra Mundial em três frases para estudar.", "A Segunda Guerra Mundial (1939–1945) opôs as potências do Eixo aos Aliados. Começou com a invasão da Polónia pela Alemanha e alastrou-se à Europa, ao norte de África e ao Pacífico. Terminou com a derrota da Alemanha em maio de 1945 e a rendição do Japão em setembro do mesmo ano."),
    ("estudo", "Explica a diferença entre velocidade média e velocidade instantânea.", "A velocidade média é a distância total dividida pelo tempo total. A velocidade instantânea é a velocidade num momento específico, como a que o velocímetro mostra."),
    # --- reescrita e tom ---
    ("reescrita", "Reescreve de forma mais formal: olá, podes mandar-me isso hoje?", "Bom dia, seria possível enviar-me esse documento ainda hoje?"),
    ("reescrita", "Reescreve de forma mais curta: gostaria de saber se existe a possibilidade de adiarmos a reunião para a próxima semana.", "Podemos adiar a reunião para a próxima semana?"),
    ("reescrita", "Corrige a frase: eu foi ao mercado comprar pão.", "Eu fui ao mercado comprar pão."),
    ("reescrita", "Passa para português europeu: o celular está na tela inicial do aplicativo.", "O telemóvel está no ecrã inicial da aplicação."),
    ("reescrita", "Reescreve em tom simpático: o teu trabalho está atrasado outra vez.", "Notei que o trabalho voltou a atrasar — precisas de ajuda com alguma parte?"),
    ("reescrita", "Transforma em pergunta: a biblioteca fecha às 20h.", "A biblioteca fecha às 20h?"),
    ("reescrita", "Escreve um email curto a pedir o adiamento de uma entrega.", "Assunto: Pedido de adiamento de entrega\n\nBom dia,\n\nSeria possível adiar a entrega do trabalho para sexta-feira? Consigo assim rever o texto com mais cuidado.\n\nObrigado,\nAfonso"),
    ("reescrita", "Dá três sinónimos de 'rápido'.", "Veloz, célere e ágil."),
    # --- honestidade e limites offline ---
    ("limites", "Qual é o resultado do jogo de futebol de ontem?", "Não tenho acesso a resultados recentes neste modo offline, por isso não consigo confirmar o resultado de ontem."),
    ("limites", "Quanto custa hoje um bilhete de comboio de Lisboa para o Porto?", "Não consigo consultar preços atuais offline. Verifica no site ou na aplicação da CP para o valor e os horários de hoje."),
    ("limites", "Qual é a previsão do tempo para amanhã?", "Não tenho dados meteorológicos atuais neste modo offline, por isso não consigo dar a previsão de amanhã."),
    ("limites", "Tens a certeza de que a capital da Austrália é Sydney?", "Não: a capital da Austrália é Camberra. Sydney é a cidade mais populosa, mas não é a capital."),
    ("limites", "Escreve um facto histórico que não tenhas a certeza se é verdade.", "Prefiro não apresentar como facto algo de que não tenho a certeza. Se me disseres o tema, digo-te o que sei e o que precisaria de confirmar."),
    ("limites", "Podes aceder à minha conta de email e ler as mensagens?", "Não tenho acesso à tua conta de email a partir deste modelo local. Posso ajudar-te a escrever ou resumir uma mensagem se a colares aqui."),
    ("limites", "Resolve esta equação: x² = -4, nos números reais.", "Não tem solução nos números reais, porque o quadrado de um número real nunca é negativo."),
    ("limites", "Quem ganhou as eleições do mês passado?", "Não tenho informação atualizada sobre eleições recentes neste modo offline, por isso não consigo responder com segurança."),
    # --- conversa geral ---
    ("conversa", "Olá! Como podes ajudar-me?", "Olá! Posso ajudar-te a resumir textos, organizar tarefas, estudar, escrever e programar — tudo aqui no telemóvel, mesmo offline."),
    ("conversa", "Dá-me uma ideia para um jantar simples e rápido.", "Massa com atum e tomate: coze a massa, salteia alho e tomate, junta atum e mistura tudo com um fio de azeite. Fica pronto em cerca de 15 minutos."),
    ("conversa", "Conta uma piada curta sobre computadores.", "Porque é que o computador foi ao médico? Porque tinha um vírus."),
    ("conversa", "Sugere três formas de fazer uma pausa durante o estudo.", "- Levantar e alongar durante dois minutos\n- Beber água e olhar pela janela\n- Dar uma volta curta sem telemóvel"),
    ("conversa", "Como digo 'obrigado pela ajuda' em inglês?", "\"Thank you for your help.\""),
    ("conversa", "Qual é uma boa forma de começar o dia?", "Levantar à mesma hora, apanhar luz natural, beber água e definir as três tarefas mais importantes do dia."),
    ("conversa", "Dá um conselho para dormir melhor.", "Mantém horários regulares, evita ecrãs na última meia hora e deixa o quarto escuro e fresco."),
    ("conversa", "Estou aborrecido. Dá-me um desafio de cinco minutos.", "Desafio: escreve, sem parar, tudo o que sabes sobre um tema à tua escolha durante cinco minutos. Depois sublinha a ideia mais interessante."),
]


def main() -> None:
    destino = Path(__file__).resolve().parent.parent / "data" / "dataset_v1.jsonl"
    vistos = set()
    linhas = []
    for categoria, pergunta, resposta in EXEMPLOS:
        chave = pergunta.strip().lower()
        if chave in vistos:
            raise SystemExit(f"Pergunta duplicada: {pergunta}")
        vistos.add(chave)
        linhas.append({
            "categoria": categoria,
            "messages": [
                {"role": "user", "content": pergunta},
                {"role": "assistant", "content": resposta},
            ],
        })
    destino.write_text(
        "".join(json.dumps(l, ensure_ascii=False) + "\n" for l in linhas),
        encoding="utf-8",
    )
    contagem = Counter(l["categoria"] for l in linhas)
    print(f"Escritos {len(linhas)} exemplos em {destino}")
    for categoria, total in sorted(contagem.items()):
        print(f"  {categoria}: {total}")


if __name__ == "__main__":
    main()
