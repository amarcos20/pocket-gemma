# App Android — Gemma no Bolso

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

## Estado

Esqueleto funcional: ecrã de download com progresso, chat com streaming, deteção de atualizações do modelo e da app, rollback. Falta validar a compilação no CI e testar num aparelho real.
