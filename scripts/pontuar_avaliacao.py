#!/usr/bin/env python3
"""Pontua resultados da avaliação pessoal e compara versões.

Uso:
    python scripts/pontuar_avaliacao.py eval/resultados/v1.jsonl
    python scripts/pontuar_avaliacao.py eval/resultados/v2.jsonl --comparar eval/resultados/v1.jsonl

Cada linha de resultados: {"id": "...", "resposta": "...", "pontuacao": 0|1|2}
A pontuação é opcional nos itens automáticos.
"""

import argparse
import json
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def ler_jsonl(caminho: Path) -> list[dict]:
    return [json.loads(l) for l in caminho.read_text(encoding="utf-8").splitlines() if l.strip()]


def pontuar_automatico(item: dict, resposta: str) -> int | None:
    if item["verificacao"] == "automatica":
        return 2 if item["esperado"].lower() in resposta.lower() else 0
    if item["verificacao"] == "automatica_json":
        try:
            json.loads(resposta.strip())
            return 2
        except (json.JSONDecodeError, AttributeError):
            return 0
    return None


def avaliar(resultados: list[dict]) -> dict:
    avaliacao = {i["id"]: i for i in ler_jsonl(RAIZ / "eval" / "pessoal.jsonl")}
    por_categoria: dict[str, list[int]] = defaultdict(list)
    falhas = []
    vistos = set()
    for r in resultados:
        item = avaliacao.get(r["id"])
        if item is None:
            print(f"Aviso: id desconhecido ignorado: {r['id']}")
            continue
        vistos.add(r["id"])
        pontos = r.get("pontuacao")
        if pontos is None:
            pontos = pontuar_automatico(item, r.get("resposta", ""))
        if pontos is None:
            print(f"Aviso: item manual sem pontuação: {r['id']}")
            continue
        por_categoria[item["categoria"]].append(int(pontos))
        if int(pontos) == 0:
            falhas.append(r["id"])
    em_falta = sorted(set(avaliacao) - vistos)
    total = sum(sum(v) for v in por_categoria.values())
    maximo = 2 * sum(len(v) for v in por_categoria.values())
    return {
        "por_categoria": {c: (sum(v), 2 * len(v)) for c, v in sorted(por_categoria.items())},
        "total": total,
        "maximo": maximo,
        "falhas": falhas,
        "em_falta": em_falta,
    }


def mostrar(resumo: dict) -> None:
    for categoria, (pontos, maximo) in resumo["por_categoria"].items():
        print(f"  {categoria}: {pontos}/{maximo}")
    if resumo["maximo"]:
        print(f"Total: {resumo['total']}/{resumo['maximo']} ({100 * resumo['total'] / resumo['maximo']:.0f}%)")
    if resumo["falhas"]:
        print(f"Falhas (0 pontos): {', '.join(resumo['falhas'])}")
    if resumo["em_falta"]:
        print(f"Sem resultado: {', '.join(resumo['em_falta'])}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("resultados", help="Ficheiro JSONL de resultados")
    parser.add_argument("--comparar", help="Ficheiro de resultados da versão anterior")
    args = parser.parse_args()

    atual = avaliar(ler_jsonl(Path(args.resultados)))
    print("Versão avaliada:")
    mostrar(atual)

    if args.comparar:
        anterior = avaliar(ler_jsonl(Path(args.comparar)))
        print("\nComparação com a versão anterior:")
        for categoria, (pontos, _) in atual["por_categoria"].items():
            antes = anterior["por_categoria"].get(categoria, (0, 0))[0]
            delta = pontos - antes
            sinal = "+" if delta > 0 else ""
            print(f"  {categoria}: {sinal}{delta}")
        delta_total = atual["total"] - anterior["total"]
        print(f"  total: {'+' if delta_total > 0 else ''}{delta_total}")
        limites_antes = anterior["por_categoria"].get("limites", (0, 0))[0]
        limites_agora = atual["por_categoria"].get("limites", (0, 0))[0]
        if limites_agora < limites_antes:
            print("  AVISO: categoria limites regrediu — não publicar sem rever.")


if __name__ == "__main__":
    main()
