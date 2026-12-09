# Personalização ao longo do tempo

Objetivo: tornar o Gemma progressivamente mais adaptado ao utilizador — estilo, tarefas, vocabulário e conhecimento pessoal — sem perder capacidades gerais nem privacidade.

## Arquitetura em três camadas

1. **Pesos (LoRA)** — comportamento estável: português europeu, formatos preferidos, tom, tarefas recorrentes. Treina-se fora do telemóvel, em lotes, com avaliação antes de publicar cada versão.
2. **Memória recuperável (RAG local)** — factos pessoais e mutáveis: notas, apontamentos, projetos, prazos. Vive numa base vetorial local no telemóvel; atualiza-se instantaneamente e pode ser apagada ou corrigida sem retreinar.
3. **Preferências (feedback)** — correções do utilizador viram pares "resposta preferida / resposta rejeitada" para preference tuning (DPO/KTO) em lotes periódicos.

Regra de ouro: **comportamento vai para os pesos, factos vão para a memória recuperável.** Factos sensíveis nunca vão para os pesos, porque pesos memorizam e são difíceis de apagar seletivamente.

## Ciclo de aprendizagem

1. Usar o modelo e registar (localmente, com consentimento) perguntas, respostas e correções.
2. Curar: transformar correções e bons exemplos em novos dados de treino; descartar ruído.
3. Treinar um novo LoRA misturando dados novos com uma amostra dos dados antigos (replay, 10–20%) para evitar esquecimento catastrófico.
4. Avaliar com o conjunto fixo de `eval/` mais um conjunto pessoal de perguntas reais. Só publicar se não regredir.
5. Versionar adaptadores (v1, v2, …) e manter a versão anterior para rollback.

## Adaptadores por contexto

Em vez de um único adaptador gigante, manter adaptadores pequenos por contexto — por exemplo estudo, tarefas e código — e escolher o certo por tarefa. Adaptadores separados evitam que aprender uma coisa apague outra.

## Limites honestos

- Um modelo de 2B–4B não ganha raciocínio de fronteira com personalização; ganha relevância, estilo e fluidez nas tuas tarefas.
- Aprendizagem contínua verdadeira no telemóvel (treinar em tempo real) é impraticável por bateria, calor e risco de esquecimento. O ciclo em lotes fora do telemóvel é o caminho realista.
- Sem avaliação pessoal contínua, a personalização pode degradar o modelo silenciosamente. O conjunto de avaliação pessoal é tão importante como o dataset de treino.

## Privacidade

- Dados brutos pessoais ficam fora do Git (`data/raw/`, `data/private/`).
- Só entram no repositório exemplos curados e anonimizados.
- A memória recuperável vive no telemóvel; apagar um facto é apagar um registo, não retreinar o modelo.
