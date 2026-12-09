#!/usr/bin/env bash
# Gera a chave de assinatura (keystore) da app Gemma no Bolso.
#
# Requer Java (keytool). Corre uma única vez, num computador teu.
# As palavras-passe são pedidas interativamente e nunca são escritas
# em ficheiros por este script. Guarda o release.keystore e as
# palavras-passe num local seguro (gestor de palavras-passe):
# perder a chave impede atualizar a app instalada.
set -euo pipefail

if ! command -v keytool >/dev/null 2>&1; then
  echo "keytool não encontrado. Instala um JDK (ex.: OpenJDK 17) e tenta outra vez."
  exit 1
fi

SAIDA="${1:-release.keystore}"
ALIAS="gemma-no-bolso"

if [ -e "$SAIDA" ]; then
  echo "Já existe $SAIDA. Não vou sobrescrever uma chave existente."
  exit 1
fi

keytool -genkeypair -v \
  -keystore "$SAIDA" \
  -alias "$ALIAS" \
  -keyalg RSA -keysize 2048 -validity 10000 || true

# O keytool pode terminar com código 0 mesmo após falhar (ex.: palavra-passe
# curta demais), por isso confirmamos que o ficheiro existe.
if [ ! -s "$SAIDA" ]; then
  echo
  echo "Erro: o keystore não foi criado. As palavras-passe precisam de ter pelo menos 6 caracteres."
  exit 1
fi

echo
echo "Keystore criado: $SAIDA (alias: $ALIAS)"
echo
echo "Próximo passo: adicionar os segredos no GitHub"
echo "(Settings -> Secrets and variables -> Actions):"
echo "  KEYSTORE_BASE64    <- conteúdo de: base64 -w0 $SAIDA"
echo "  KEYSTORE_PASSWORD  <- palavra-passe do keystore"
echo "  KEY_ALIAS          <- $ALIAS"
echo "  KEY_PASSWORD       <- palavra-passe da chave"
echo
echo "Nunca faças commit do keystore nem das palavras-passe."
