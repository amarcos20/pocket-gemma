# Dataset

## dataset_v1.jsonl

Primeira versão do dataset de fine-tuning: exemplos de conversa em português europeu, gerados por `scripts/gerar_dataset_v1.py` e validados por `scripts/preparar_dataset.py`.

Categorias: resumos, tarefas, explicações, código, JSON estruturado, estudo, reescrita, limites offline e conversa geral.

É um ponto de partida pequeno e curado para testar o pipeline completo (treino → exportação → telemóvel → avaliação). A v1.1 deve crescer nas categorias que mais importarem no uso real.

## Formato

JSONL, um exemplo por linha, com mensagens de conversa e uma categoria para análise:

```json
{"categoria": "resumos", "messages": [{"role": "user", "content": "Pergunta"}, {"role": "assistant", "content": "Resposta"}]}
```

Regras práticas:

- Qualidade ganha a quantidade: respostas no tom e formato que queres no modelo final.
- Inclui exemplos de recusa e de "não sei" para não ensinar o modelo a inventar.
- Mantém um conjunto de teste separado em `eval/` e nunca treines com ele.
- Remove dados pessoais antes de qualquer commit. Dados brutos ficam em `data/raw/` (ignorado pelo Git).
- `data/exemplos.jsonl` guarda os quatro exemplos originais de arranque.
