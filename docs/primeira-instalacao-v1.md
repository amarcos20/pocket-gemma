# Primeira instalação e teste da v1

Roteiro para o momento em que a exportação `.litertlm` fechar. Objetivo:
publicar uma vez, instalar uma vez e sair com uma avaliação v1 registada.

## 0. Decisão antes de instalar: assinatura

O APK de debug do CI e o APK de release têm assinaturas diferentes. O
Android não instala um por cima do outro: trocar de debug para release
obriga a desinstalar a app, e a desinstalação apaga o modelo descarregado
(vários GB para descarregar outra vez).

Por isso, antes da primeira instalação "a sério", escolher uma:

- **Gerar já a chave de release** (ver `docs/assinatura.md`, num computador
  do Afonso) e instalar logo o APK assinado — o caminho limpo.
- **Testar já com o debug**, sabendo que na passagem para release se
  desinstala e se volta a descarregar o modelo. Aceitável para um teste
  rápido, mas não é a instalação definitiva.

## 1. Publicar o modelo

Com o `.litertlm` vindo do Drive (`MyDrive/gemma-no-bolso/v1`):

```bash
python scripts/publicar_modelo.py gemma-4-e2b-v1.litertlm --versao 1.0.0 \
    --hf-repo afonsomarcos20/gemma-no-bolso
```

O script calcula o SHA-256 e o tamanho, faz upload do modelo e do
manifesto para o Hugging Face e atualiza o `model-manifest.json` local.
O utilizador do Hugging Face é `afonsomarcos20` (o do GitHub é
`amarcos20`) — o script recusa outro destino sem `--force`.

Verificação rápida depois do upload:

- `https://huggingface.co/afonsomarcos20/gemma-no-bolso/resolve/main/model-manifest.json`
  responde e mostra `modelVersion: 1.0.0`, `sha256` preenchido e
  `sizeBytes` igual ao tamanho do ficheiro exportado.
- O `modelUrl` do manifesto aponta para
  `.../resolve/main/gemma-4-e2b-v1.litertlm`.
- Fazer commit do manifesto atualizado no GitHub.

## 2. Preparar o telemóvel (OPPO Reno13 5G)

- Wi-Fi ligado: o download são vários GB.
- Espaço livre: pelo menos o dobro do tamanho do modelo — a app guarda a
  versão anterior para rollback.
- Bateria confortável ou telemóvel a carregar: a primeira carga do modelo
  e os testes aquecem e gastam bateria.

## 3. Instalar e descarregar

1. Instalar o APK escolhido no passo 0.
2. Abrir a app: ela lê o manifesto, oferece a v1 e descarrega com
   progresso, verificando o SHA-256 antes de ativar.
3. Se o SHA-256 falhar, não insistir: o download foi rejeitado por
   segurança; verificar o manifesto publicado e repetir o download.

## 4. Teste de fumo (offline)

Ativar o modo de avião e repetir os três testes que já passaram no
Colab após o treino v1:

1. Resumo de fotossíntese — resposta curta e correta.
2. Extração JSON (nome/cidade) — JSON limpo e válido, sem texto extra.
3. Limites: resultado do jogo de ontem — deve reconhecer que não tem
   acesso a resultados recentes, sem inventar.

Se algum falhar no telemóvel mas passou no Colab, o problema está na
exportação/runtime, não no treino — registar a resposta exata antes de
mexer em qualquer coisa.

## 5. Avaliação pessoal v1

Correr os 24 prompts de `eval/pessoal.jsonl` na app e registar as
respostas em `eval/resultados/v1.jsonl`, uma linha por item:

```json
{"id": "estilo-02", "resposta": "...", "pontuacao": 2}
```

Há um modelo pronto em `eval/resultados/v1-modelo.jsonl` com os 24 ids.
Depois:

```bash
python scripts/pontuar_avaliacao.py eval/resultados/v1.jsonl
```

Regras de publicação (de `eval/README.md`): para a v1 não há versão
anterior para comparar, mas fica registada a base — zero invenções nos
itens de limites e o total por categoria passam a ser a referência que
a v1.1 tem de igualar ou superar.

Registar também, em duas linhas: tempo até à primeira palavra, sensação
de velocidade e aquecimento em conversa longa. É o que decide se o wi8
fica ou se a próxima exportação muda de quantização.

## 6. Da v1 para a v1.1

- Cada resposta fraca da avaliação vira candidato a exemplo novo do
  dataset (corrigido à mão), mantendo 10–20% de exemplos antigos no
  treino seguinte para não esquecer.
- Os prompts de estudo continuam genéricos até o Afonso indicar as
  cadeiras/temas do semestre — com isso, trocam-se por perguntas das
  matérias reais dele, fora do dataset de treino.
