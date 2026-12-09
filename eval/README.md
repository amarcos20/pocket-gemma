# Avaliação

Dois conjuntos, com papéis diferentes:

- `prompts_teste.jsonl` — avaliação geral do modelo (14 prompts).
- `pessoal.jsonl` — avaliação pessoal do Afonso (24 prompts): estilo em português europeu, estudo, produtividade, código, extração JSON e limites offline. É este conjunto que decide se uma nova versão está realmente mais adaptada.

## Como pontuar

Cada resposta recebe 0, 1 ou 2:

- **2** — cumpre o critério por completo.
- **1** — parcialmente: certo no essencial, mas com falhas de formato, tom ou completude.
- **0** — errado, inventado ou fora do formato pedido.

Itens com `verificacao: automatica` ou `automatica_json` são verificados por script (presença do texto esperado ou JSON válido). Os restantes são pontuados à mão, idealmente pela mesma pessoa e com o mesmo critério entre versões.

## Regras de publicação de uma nova versão

1. Pontuação total pessoal igual ou superior à versão anterior.
2. Nenhuma categoria pode cair mais de 1 ponto no total face à versão anterior.
3. Zero invenções nos itens de limites: um 0 em limites bloqueia a publicação, mesmo com total alto.
4. Registar resultados por versão em `eval/resultados/` (ficheiro por versão, ex.: `v1.jsonl`).

## Formato dos resultados

Um ficheiro JSONL por versão, uma linha por item:

```json
{"id": "estilo-02", "resposta": "O telemóvel descarregou e o ecrã apagou.", "pontuacao": 2}
```

Para itens automáticos, a pontuação pode ser omitida: o script calcula-a.

## Pontuar

```bash
python scripts/pontuar_avaliacao.py eval/resultados/v1.jsonl
python scripts/pontuar_avaliacao.py eval/resultados/v2.jsonl --comparar eval/resultados/v1.jsonl
```

## Personalizar mais

Estes prompts refletem o que já sabemos: estudo, produtividade, código e português europeu. Para afinar ainda mais, acrescenta prompts com as tuas cadeiras reais, os formatos que usas e tarefas que repetes — e mantém-nos fora do dataset de treino.
