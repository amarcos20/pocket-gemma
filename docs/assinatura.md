# Chave de assinatura e releases da app

## Porquê

O Android só instala uma atualização por cima de uma app existente se o APK novo estiver assinado com **a mesma chave**. A chave de assinatura é, por isso, a identidade da app: gera-se uma vez, guarda-se em segurança e usa-se para sempre. Se se perder, a app instalada deixa de poder ser atualizada — teria de ser desinstalada e reinstalada, perdendo dados locais.

O APK de debug que o CI gera serve para testar, mas não é a identidade definitiva. A release a sério é assinada com esta chave.

## Gerar a chave (uma vez)

Num computador com Java instalado:

```bash
bash scripts/gerar_chave.sh
```

O script pede as palavras-passe interativamente e cria `release.keystore` (alias `gemma-no-bolso`, validade de 10000 dias). Guarda o ficheiro e as palavras-passe num gestor de palavras-passe ou cópia de segurança cifrada. **Nunca** fazer commit do keystore nem das palavras-passe — o `.gitignore` já bloqueia `*.keystore` e `*.jks`.

## Ligar a chave ao GitHub Actions

No repositório: *Settings → Secrets and variables → Actions → New repository secret*, criar quatro segredos:

| Segredo | Valor |
|---|---|
| `KEYSTORE_BASE64` | resultado de `base64 -w0 release.keystore` |
| `KEYSTORE_PASSWORD` | palavra-passe do keystore |
| `KEY_ALIAS` | `gemma-no-bolso` |
| `KEY_PASSWORD` | palavra-passe da chave |

O workflow `release-apk.yml` reconstrói o keystore a partir destes segredos em cada execução e assina o APK. As palavras-passe nunca aparecem no código nem nos registos.

## Publicar uma versão da app

1. Atualizar `versionCode` e `versionName` em `android/app/build.gradle.kts`.
2. Criar e enviar uma tag: `git tag v0.1.0 && git push origin v0.1.0` (ou criar a tag na interface do GitHub).
3. O workflow compila o APK release assinado e publica-o numa GitHub Release.
4. No telemóvel, descarregar o APK da release e instalar por cima da versão anterior.

## Atualizar o manifesto quando sair app nova

Se a versão nova da app for necessária para um modelo novo, atualizar `minAppVersion`, `latestAppVersion` e `apkUrl` em `model-manifest.json` (o `scripts/publicar_modelo.py` trata da parte do modelo; os campos da app ajustam-se à mão ou com `--app-versao`).
