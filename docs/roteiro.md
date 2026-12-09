# Roteiro

## Objetivo

Um Gemma 4 E2B adaptado a português europeu e a tarefas práticas, a correr offline num OPPO Reno13 5G.

## Fases

1. **Base no telemóvel** — instalar o E2B no AI Edge Gallery, medir tokens/segundo e memória.
2. **Dataset v1** — 76 exemplos (teste do pipeline completo): resumos, listas de tarefas, explicações curtas, JSON, recusas honestas. A expansão para 500+ exemplos é a v1.1, depois de o treino v1 passar na avaliação pessoal.
3. **LoRA v1** — Unsloth, r=16 a 32, camadas lineares todas, 2–3 épocas. Avaliar antes/depois.
4. **Exportação** — merge + LiteRT-LM wi8; em paralelo, GGUF Q4_K_M para PocketPal. Comparar qualidade perdida na quantização.
5. **Iteração** — preference tuning (DPO/KTO) sobre pares bom/mau gerados a partir dos erros da v1.
6. **App (opcional)** — LiteRT-LM em Kotlin/Flutter com o modelo como router de ações fechadas.

## Decisões e notas

- Treino fora do telemóvel; o telemóvel só faz inferência.
- int4 pode apagar parte do sinal de um LoRA pequeno. wi8 é o ponto de partida seguro para LiteRT-LM.
- Factos mutáveis ficam fora dos pesos: retrieval local quando for preciso conhecimento.
- Cada experiência regista: dataset (versão), hiperparâmetros, métricas de eval e velocidade no Reno13.
