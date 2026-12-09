# Treino v1 no Colab

## O treino exige GPU?

Na prática, sim — uma GPU NVIDIA (CUDA). Em CPU, treinar um modelo desta dimensão seria impraticável: cada passo demoraria ordens de grandeza mais e o QLoRA (base em 4-bit) depende de bibliotecas CUDA. O telemóvel também não treina: só faz inferência com o modelo já exportado.

A boa notícia: não é preciso comprar nada. O Gemma 4 E2B em LoRA precisa de cerca de 8–10 GB de VRAM, e a T4 gratuita do Google Colab tem 15–16 GB. Com o dataset v1 (76 exemplos, 3 épocas, batch efetivo 8), o treino são cerca de 30 passos — minutos, não horas.

Alternativas equivalentes: Kaggle (GPU gratuita), um PC com GPU NVIDIA de 8+ GB, ou aluguer pontual de GPU. Para as próximas iterações, o Colab chega.

## Como correr

1. Abrir `notebooks/02_treino_colab.ipynb` no Colab (upload do ficheiro ou a partir do GitHub).
2. *Runtime → Change runtime type → T4 GPU*.
3. *Runtime → Run all* e acompanhar: confirmação da GPU, instalação, treino, teste de geração, gravação do adaptador no Drive, fusão do adaptador e exportação para `.litertlm`.
4. No fim, a célula do manifesto imprime o SHA-256 e o tamanho do modelo exportado; a última célula guarda o modelo no Google Drive (a sessão do Colab apaga-se). O adaptador LoRA é guardado no Drive antes da exportação, por isso um falhanço na exportação não obriga a retreinar.

O notebook é autónomo: o dataset v1 vai embutido, por isso não é preciso carregar ficheiros à mão.

## Depois do treino

1. Publicar o `.litertlm` num alojamento público (Hugging Face) — a app descarrega sem autenticação.
2. Atualizar `model-manifest.json` com `modelVersion: 1.0.0`, a URL pública, o `sha256` e o `sizeBytes` impressos pelo notebook.
3. Instalar a app, descarregar o modelo e correr a avaliação pessoal (`eval/pessoal.jsonl`), pontuando com `scripts/pontuar_avaliacao.py`.
4. Publicar como versão oficial apenas se passar nas regras de `eval/README.md`.

## Se algo correr mal

- **Sem GPU na sessão**: o Colab gratuito nem sempre atribui GPU de imediato; tenta outra vez mais tarde ou usa o Kaggle.
- **Falta de memória (OOM)**: reduzir `MAX_SEQ_LENGTH` para 1024 ou o batch para 1.
- **Exportação LiteRT falha**: o adaptador já está em `MyDrive/gemma-no-bolso/v1/lora-adapter`; a conversão pode ser repetida depois (fundir outra vez a partir do adaptador), sem retreinar. A exportação do Gemma 4 E2B precisa das flags `--externalize_embedder` e `--jinja_chat_template_override=litert-community/gemma-4-E2B-it-litert-lm` (já estão no notebook); sem o override, o template de chat pode não ser aceite pelo runtime no telemóvel.
