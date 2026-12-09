# Dataset

Formato: JSONL, um exemplo por linha, com mensagens de conversa.

```json
{"messages": [{"role": "user", "content": "Pergunta"}, {"role": "assistant", "content": "Resposta"}]}
```

Regras práticas:

- Começa com 500 a 2 000 exemplos de qualidade. Qualidade ganha a quantidade.
- Escreve as respostas no tom e formato que queres no modelo final.
- Inclui exemplos de recusa e de "não sei" para não ensinar o modelo a inventar.
- Mantém um conjunto de teste separado em `eval/` e nunca treines com ele.
- Remove dados pessoais antes de qualquer commit. Dados brutos ficam em `data/raw/` (ignorado pelo Git).
