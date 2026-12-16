<p align="center"><img src="assets/logo.png" alt="Pocket Gemma" width="120"></p>

# Pocket Gemma

Fine-tuning local do **Gemma 4 E2B** para correr offline no Android — pensado para um OPPO Reno13 5G (Dimensity 8350).

A ideia é simples: treinar fora do telemóvel (PC ou Colab), exportar o modelo adaptado e correr tudo localmente, sem cloud e sem os dados saírem do bolso.

## Pipeline

1. **Dataset** — exemplos de conversa em português europeu, curados à mão ou gerados com um modelo professor e revistos.
2. **Treino** — adaptador LoRA com Unsloth sobre o Gemma 4 E2B-it.
3. **Merge** — fundir o adaptador no modelo base.
4. **Exportação** — LiteRT-LM (`.litertlm`, preferir wi8) para apps Android, ou GGUF Q4_K_M para o PocketPal AI / llama.cpp.
5. **Avaliação** — conjunto fixo de prompts de teste, antes e depois do fine-tuning.
6. **Telemóvel** — correr offline e medir velocidade, memória e aquecimento.

## Estrutura

- `ARCHITECTURE.pdf` — arquitetura a preto e branco e a justificação de cada etapa.

- `notebooks/01_finetune_gemma_lora.ipynb` — notebook de treino LoRA (modelo para adaptar).
- `notebooks/02_treino_colab.ipynb` — treino v1 pronto a correr no Colab (dataset embutido, exportação LiteRT-LM). Ver `docs/treino-colab.md`.
- `data/` — dataset v1 (76 exemplos em português europeu, 9 categorias) e o formato a seguir.
- `eval/` — avaliação geral e avaliação pessoal (24 prompts) para comparar versões.
- `scripts/` — preparação e validação do dataset.
- `docs/roteiro.md` — plano, decisões e notas de quantização.
- `docs/personalizacao.md` — como o modelo fica progressivamente mais adaptado ao utilizador.
- `android/` — a app Android própria (Kotlin + LiteRT-LM): APK fino, modelo descarregado e atualizável sem reinstalar.
- `model-manifest.json` — versão atual do modelo que a app descarrega.
- `docs/app.md` — como funcionam as atualizações da app e do modelo.
- `docs/assinatura.md` — chave de assinatura, segredos do GitHub e processo de release do APK.
- `scripts/publicar_modelo.py` — publica uma versão do modelo (SHA-256, manifesto, upload opcional para o Hugging Face).

## Começar

1. Instala o Gemma 4 E2B base no Google AI Edge Gallery e confirma que corre bem no telemóvel.
2. Prepara o dataset em `data/` no formato JSONL descrito em `data/README.md`.
3. Corre o notebook no Colab ou numa máquina com GPU NVIDIA.
4. Exporta, instala no telemóvel e avalia com `eval/prompts_teste.jsonl`.

## Notas

- Fine-tuning ensina **comportamento** (formato, tom, tarefas). Factos que mudam devem ir para retrieval/RAG, não para os pesos.
- O Gemma 4 E2B de base tolera int4 graças a quantization-aware training; um LoRA aplicado depois pode perder força em int4. Para deployment no telemóvel, testa wi8 antes de int4.
- Não faças commit de pesos de modelos, adaptadores grandes nem dados pessoais. Ver `.gitignore`.
- Modelo derivado do Gemma: respeita os termos de utilização do Gemma e a licença indicada no cartão do modelo base.
