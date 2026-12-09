# A app e as atualizações

## A ideia

Uma aplicação Android própria, instalada como qualquer outra, mas com o Gemma treinado por nós lá dentro. Evolui em dois ritmos independentes:

| O que muda | Como chega ao telemóvel | Reinstalar? |
|---|---|---|
| Modelo (novo fine-tuning) | A app descarrega o novo `.litertlm` e ativa-o | Não |
| Código e interface | Novo APK assinado, instalado por cima | Sim, mas mantém dados e modelo |

O modelo nunca vai dentro do APK: são vários GB, e prendê-lo ao binário obrigava a uma release da app por cada treino. A app é fina; o modelo é um ficheiro versionado que ela gere.

## Como funciona uma atualização de modelo

1. Treina-se um novo LoRA e exporta-se o modelo fundido para `.litertlm` (wi8).
2. Publica-se o ficheiro (Hugging Face ou GitHub Release pública) e atualiza-se `model-manifest.json` com `modelVersion`, `modelUrl`, `sha256` e `sizeBytes`.
3. A app lê o manifesto, compara versões e oferece a atualização.
4. Download com progresso → verificação SHA-256 → ativação atómica. O modelo anterior fica guardado; se o novo falhar a carregar, faz-se rollback.

Nota sobre alojamento: o repositório de código pode ficar privado, mas o manifesto e o ficheiro do modelo têm de estar acessíveis à app sem autenticação (repositório público de artefactos ou Hugging Face público). O Gemma 4 é Apache-2.0, por isso publicar os pesos derivados é viável; confirma sempre os termos do modelo base.

## Como funciona uma atualização da app

1. Criar uma tag `vX.Y.Z` no GitHub.
2. O workflow `release-apk.yml` compila e assina o APK e publica-o numa Release.
3. Instalar o APK novo por cima do antigo. O Android só aceita se a assinatura for a mesma — por isso a chave é sagrada.

### Chave de assinatura

Gerar uma vez, guardar em local seguro e nunca fazer commit:

```bash
keytool -genkeypair -v -keystore release.keystore -alias gemma-no-bolso \
  -keyalg RSA -keysize 2048 -validity 10000
```

Depois, nos segredos do GitHub: `KEYSTORE_BASE64` (o ficheiro em base64), `KEYSTORE_PASSWORD`, `KEY_ALIAS`, `KEY_PASSWORD`. Perder a chave significa não conseguir atualizar a app instalada; teria de ser desinstalada e reinstalada.

## Primeira instalação

1. Instalar o APK (release ou artefacto debug do CI).
2. Abrir a app: ela lê o manifesto e descarrega o modelo (vários GB — usar Wi-Fi).
3. A partir daí, funciona offline.

O manifesto inicial aponta para o modelo base da comunidade LiteRT só para testar o pipeline. Assim que o fine-tuning v1 estiver exportado, o manifesto passa a apontar para o nosso modelo treinado — é essa a versão que conta como "a app com o Gemma treinado".

## Limites e cuidados

- O LiteRT-LM ainda está abaixo da versão 1.0; a API pode mudar entre versões. Fixar a versão da dependência e atualizar com testes.
- Testar sempre no Reno13 real: velocidade, memória e aquecimento em conversas longas.
- Manter a avaliação pessoal como portão: nenhum modelo novo é publicado sem passar nela.
