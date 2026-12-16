# App Android — Pocket Gemma

App nativa em Kotlin (Jetpack Compose) que corre o Gemma treinado localmente com o LiteRT-LM.

## Princípio

O APK é fino e **não contém o modelo**. Na primeira abertura, a app descarrega o ficheiro `.litertlm` indicado pelo manifesto, verifica o SHA-256, guarda-o no armazenamento interno e passa a funcionar offline.

## Atualizações

- **Modelo novo** (novo fine-tuning): publicar o `.litertlm` e atualizar `model-manifest.json`. A app deteta a versão nova, descarrega, verifica e ativa sem reinstalar. Se algo falhar, volta ao modelo anterior (rollback).
- **App nova** (código/UI): publicar APK assinado com a mesma chave numa GitHub Release. Instalar por cima mantém dados e modelo.

Ver `docs/app.md` para o processo completo, incluindo a chave de assinatura.

## Compilar

Sem Android Studio local, o caminho é o GitHub Actions:

- Push em `android/` gera um APK debug como artefacto (`build-apk.yml`).
- Tag `v*` gera um APK release assinado e publica a release (`release-apk.yml`), usando os segredos `KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS` e `KEY_PASSWORD`.

Com Android Studio: abrir a pasta `android/`, sincronizar o Gradle e correr no telemóvel.

## Interface

Tema claro e escuro (segue o sistema) com as cores do logo. Ecrãs: boas-vindas com o que a app faz e o botão de descarregar; progresso do download com percentagem; preparação do modelo; erro com mensagem e nova tentativa; conversa com balões, texto selecionável, "A pensar…" enquanto o modelo responde, sugestões no ecrã vazio e "Nova conversa", que reinicia o contexto do modelo. Um aviso no topo oferece o modelo novo quando o manifesto muda.

O logo (uma gema a sair de um bolso) está em `assets/logo.svg`; o ícone adaptativo (com versão monocromática para o Android 13+) está em `app/src/main/res/`.

## Estado

A interface foi escrita sem compilar localmente (não há Android SDK nesta máquina): a compilação é validada pelo GitHub Actions (`build-apk.yml`) e falta testar num aparelho real.
