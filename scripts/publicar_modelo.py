#!/usr/bin/env python3
"""Publica uma nova versão do modelo: calcula SHA-256/tamanho e atualiza o manifesto.

Uso típico, depois do treino no Colab:

    python scripts/publicar_modelo.py gemma-4-e2b-v1.litertlm --versao 1.0.0 \
        --hf-repo afonsomarcos20/gemma-no-bolso

Nota: o utilizador do Hugging Face é `afonsomarcos20` (o do GitHub é
`amarcos20`). É este repositório que a app lê em
`ModelManager.MANIFEST_URL`; publicar noutro sítio deixa a app sem ver
a versão nova.

Com --hf-repo e a variável de ambiente HF_TOKEN definida, faz também o
upload do ficheiro para o Hugging Face antes de atualizar o manifesto.

O manifesto (model-manifest.json) é o que a app lê para saber que existe
uma versão nova. Depois de correr este script, faz commit do manifesto
e publica-o no alojamento público (ver docs/treino-colab.md).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MANIFESTO = RAIZ / "model-manifest.json"
# Repositório que a app lê (ModelManager.MANIFEST_URL). Publicar noutro
# repositório não chega ao telemóvel, por isso é o destino esperado.
HF_REPO_ESPERADO = "afonsomarcos20/gemma-no-bolso"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def upload_hf(path: Path, repo: str, manifesto: dict) -> str:
    token = os.environ.get("HF_TOKEN")
    if not token:
        sys.exit("HF_TOKEN não definido; define-o ou usa --url com um upload manual.")
    try:
        from huggingface_hub import HfApi
    except ImportError:
        sys.exit("Instala o cliente: pip install huggingface_hub")
    api = HfApi(token=token)
    # Público: a app descarrega modelo e manifesto sem autenticação.
    api.create_repo(repo, repo_type="model", exist_ok=True, private=False)
    api.upload_file(
        path_or_fileobj=str(path),
        path_in_repo=path.name,
        repo_id=repo,
        repo_type="model",
    )
    # A app lê o manifesto deste mesmo repositório (ModelManager.MANIFEST_URL):
    # sem este upload, publicar o modelo não chega para a app o ver.
    api.upload_file(
        path_or_fileobj=json.dumps(manifesto, indent=2, ensure_ascii=False).encode("utf-8"),
        path_in_repo="model-manifest.json",
        repo_id=repo,
        repo_type="model",
    )
    return f"https://huggingface.co/{repo}/resolve/main/{path.name}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modelo", type=Path, help="ficheiro .litertlm exportado")
    parser.add_argument("--versao", required=True, help="versão do modelo, ex.: 1.0.0")
    parser.add_argument("--url", help="URL pública do modelo já alojado")
    parser.add_argument("--hf-repo", help="repositório HF para upload, ex.: afonsomarcos20/gemma-no-bolso")
    parser.add_argument("--app-versao", default="0.1.0", help="versão mínima/atual da app")
    parser.add_argument("--force", action="store_true",
                        help="publicar mesmo se --hf-repo não for o repositório que a app lê")
    args = parser.parse_args()

    if args.hf_repo and args.hf_repo != HF_REPO_ESPERADO and not args.force:
        sys.exit(
            f"--hf-repo={args.hf_repo} não é o repositório que a app lê "
            f"({HF_REPO_ESPERADO}). Corrige o destino ou usa --force se for intencional."
        )

    if not args.modelo.is_file():
        sys.exit(f"Ficheiro não encontrado: {args.modelo}")
    if args.modelo.suffix != ".litertlm":
        sys.exit("Esperava um ficheiro .litertlm.")

    url = args.url
    if args.hf_repo:
        url = f"https://huggingface.co/{args.hf_repo}/resolve/main/{args.modelo.name}"
    if not url:
        sys.exit("Indica --url ou --hf-repo para a app saber onde descarregar.")

    manifesto = {
        "modelVersion": args.versao,
        "modelUrl": url,
        "sha256": sha256(args.modelo),
        "sizeBytes": args.modelo.stat().st_size,
        "minAppVersion": args.app_versao,
        "latestAppVersion": args.app_versao,
        "apkUrl": "",
    }
    if args.hf_repo:
        upload_hf(args.modelo, args.hf_repo, manifesto)
        print(f"Modelo e manifesto publicados em https://huggingface.co/{args.hf_repo}")
    MANIFESTO.write_text(json.dumps(manifesto, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Manifesto atualizado: {MANIFESTO}")
    print(json.dumps(manifesto, indent=2, ensure_ascii=False))
    print("\nPróximos passos: commit do manifesto e correr a avaliação pessoal")
    print("antes de anunciar a versão.")


if __name__ == "__main__":
    main()
