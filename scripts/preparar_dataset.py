#!/usr/bin/env python3
"""Valida um dataset JSONL de conversas e mostra estatísticas simples.

Uso:
    python scripts/preparar_dataset.py data/exemplos.jsonl
"""

import json
import sys
from collections import Counter
from pathlib import Path


def validar(caminho: Path) -> list[dict]:
    exemplos = []
    erros = []
    for numero, linha in enumerate(caminho.read_text(encoding="utf-8").splitlines(), 1):
        linha = linha.strip()
        if not linha:
            continue
        try:
            item = json.loads(linha)
        except json.JSONDecodeError as exc:
            erros.append(f"linha {numero}: JSON inválido ({exc.msg})")
            continue
        mensagens = item.get("messages")
        if not isinstance(mensagens, list) or not mensagens:
            erros.append(f"linha {numero}: falta a lista 'messages'")
            continue
        for mensagem in mensagens:
            if mensagem.get("role") not in {"system", "user", "assistant"}:
                erros.append(f"linha {numero}: role inválido: {mensagem.get('role')!r}")
            if not str(mensagem.get("content", "")).strip():
                erros.append(f"linha {numero}: content vazio")
        exemplos.append(item)
    if erros:
        print("Erros encontrados:")
        for erro in erros:
            print(f"  - {erro}")
        raise SystemExit(1)
    return exemplos


def main() -> None:
    if len(sys.argv) != 2:
        print(__doc__)
        raise SystemExit(2)
    exemplos = validar(Path(sys.argv[1]))
    roles = Counter(m["role"] for e in exemplos for m in e["messages"])
    comprimentos = [len(m["content"]) for e in exemplos for m in e["messages"]]
    print(f"Exemplos válidos: {len(exemplos)}")
    print(f"Mensagens por role: {dict(roles)}")
    if comprimentos:
        print(f"Comprimento médio das mensagens: {sum(comprimentos) / len(comprimentos):.0f} caracteres")


if __name__ == "__main__":
    main()
