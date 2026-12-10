#!/usr/bin/env bash
# Prepara TODOS os segredos do Gemma no Bolso numa só corrida:
#   1. gera uma chave de assinatura NOVA (a anterior ficou inutilizável:
#      as palavras-passe guardadas não abrem o keystore; nenhum APK
#      assinado foi ainda distribuído, por isso trocar é seguro);
#   2. prova a integridade do base64 (SHA-256 igual + keytool abre a cópia);
#   3. atualiza os 4 segredos de assinatura no GitHub via `gh`;
#   4. pede o token do Hugging Face (entrada escondida) e cria HF_TOKEN.
#
# Requer: Java (keytool) e GitHub CLI (`gh auth login` já feito).
# Corre a partir da raiz do repositório amarcos20/pocket-gemma:
#   bash scripts/preparar_segredos.sh
#
# Segurança: nenhuma palavra-passe nem token é impresso, guardado em
# ficheiro ou passado como argumento visível. A mesma palavra-passe é
# usada para o keystore e para a chave (como o workflow espera).
set -euo pipefail

REPO="amarcos20/pocket-gemma"
ALIAS="gemma-no-bolso"
KEYSTORE="release.keystore"

for cmd in keytool gh; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "Falta '$cmd'. Instala o JDK (keytool) e o GitHub CLI (gh) e tenta outra vez."
    exit 1
  fi
done
gh auth status >/dev/null 2>&1 || { echo "Corre primeiro: gh auth login"; exit 1; }

echo "== 1/4  Chave de assinatura nova =="
if [ -e "$KEYSTORE" ]; then
  echo "Já existe $KEYSTORE (a chave antiga inutilizável)."
  read -r -p "Apagar e gerar uma nova? [s/N] " resp
  case "$resp" in
    s|S|sim|SIM) rm -f "$KEYSTORE" ;;
    *) echo "Cancelado. Nada foi alterado."; exit 1 ;;
  esac
fi

# O keytool pede a palavra-passe interativamente (2x) e, com -keypass
# omitido, usa a mesma para a chave quando confirmas com Enter.
echo "O keytool vai pedir a palavra-passe do keystore (2x)."
echo "Quando pedir a palavra-passe DA CHAVE (\"key password\"), prime só Enter:"
echo "assim a chave fica com a mesma palavra-passe, como o workflow espera."
keytool -genkeypair -v \
  -keystore "$KEYSTORE" \
  -alias "$ALIAS" \
  -keyalg RSA -keysize 2048 -validity 10000 \
  -dname "CN=Gemma no Bolso"

echo
echo "== 2/4  Prova de integridade do base64 =="
TMP="$(mktemp)"
trap 'rm -f "$TMP" "$TMP.b64" "$TMP.csr"' EXIT
# base64 de linha única, portável (Linux/Git Bash e macOS)
if base64 -w0 "$KEYSTORE" > "$TMP.b64" 2>/dev/null; then :; else base64 -i "$KEYSTORE" | tr -d '\n' > "$TMP.b64"; fi
base64 -d "$TMP.b64" > "$TMP" 2>/dev/null || base64 -D -i "$TMP.b64" > "$TMP"

sha() { if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | cut -d' ' -f1; else shasum -a 256 "$1" | cut -d' ' -f1; fi; }
SHA_ORIG="$(sha "$KEYSTORE")"
SHA_COPIA="$(sha "$TMP")"
echo "SHA-256 original: $SHA_ORIG"
echo "SHA-256 cópia:    $SHA_COPIA"
[ "$SHA_ORIG" = "$SHA_COPIA" ] || { echo "ERRO: os SHA-256 não coincidem. Segredos NÃO atualizados."; exit 1; }
echo "A confirmar que a cópia descodificada abre (pede a palavra-passe outra vez):"
keytool -list -keystore "$TMP" -alias "$ALIAS" >/dev/null
echo "Cópia válida. Integridade provada."

echo
echo "== 3/4  Segredos de assinatura no GitHub =="
read -r -s -p "Palavra-passe da chave (a mesma que acabaste de definir): " PW; echo
# Confirma que a palavra-passe abre mesmo o keystore antes de gravar segredos
# (:env evita a palavra-passe aparecer na lista de processos)
PW="$PW" keytool -list -keystore "$KEYSTORE" -alias "$ALIAS" -storepass:env PW >/dev/null \
  || { echo "ERRO: essa palavra-passe não abre o keystore. Segredos NÃO atualizados."; unset PW; exit 1; }
# O -list só prova a palavra-passe do keystore. Provar também a DA CHAVE
# (um -certreq exige-a; o CSR gerado é descartado) — sem isto, uma chave
# com palavra-passe diferente passava aqui e só falhava a assinar no CI.
PW="$PW" keytool -certreq -keystore "$KEYSTORE" -alias "$ALIAS" \
  -storepass:env PW -keypass:env PW -file "$TMP.csr" >/dev/null 2>&1 \
  || { echo "ERRO: a palavra-passe da chave é diferente da do keystore."; \
       echo "Segredos NÃO atualizados. Corre o script outra vez e, no pedido"; \
       echo "\"key password\", prime só Enter para ficarem iguais."; unset PW; exit 1; }
rm -f "$TMP.csr"
echo "Palavra-passe confirmada para keystore E chave."

gh secret set KEYSTORE_BASE64 --repo "$REPO" < "$TMP.b64"
printf '%s' "$PW" | gh secret set KEYSTORE_PASSWORD --repo "$REPO"
printf '%s' "$PW" | gh secret set KEY_PASSWORD --repo "$REPO"
printf '%s' "$ALIAS" | gh secret set KEY_ALIAS --repo "$REPO"
unset PW
echo "4 segredos de assinatura atualizados."

echo
echo "== 4/4  Segredo HF_TOKEN (Hugging Face) =="
echo "Se ainda não tens token: huggingface.co -> Settings -> Access Tokens"
echo "-> Create new token (fine-grained, com escrita no repositório"
echo "afonsomarcos20/gemma-no-bolso — é lá que a exportação publica o modelo)."
read -r -s -p "Cola o token do Hugging Face (não aparece no ecrã): " HF; echo
[ -n "$HF" ] || { echo "Token vazio. HF_TOKEN NÃO criado."; exit 1; }
printf '%s' "$HF" | gh secret set HF_TOKEN --repo "$REPO"
unset HF
echo "HF_TOKEN criado."

echo
echo "== Confirmação (só nomes) =="
gh secret list --repo "$REPO"
echo
echo "Feito. Guarda $KEYSTORE e a palavra-passe no gestor de palavras-passe."
echo "Agora diz ao Muse: feito  -> ele lança o APK assinado e a exportação do modelo."
