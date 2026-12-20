#!/usr/bin/env python3
"""Checagem deterministica de um prompt gerado pela skill prompt-architect.

Uso:
  python3 gate.py PROMPT.md [--no-example] [--json]

Sai com 0 quando o prompt passa e 1 quando falha.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# secao canonica -> nomes aceitos no cabecalho (pt e en)
SECTIONS: list[tuple[str, tuple[str, ...]]] = [
    ("PERSONA", ("PERSONA",)),
    ("OBJETIVO", ("OBJETIVO", "OBJECTIVE", "GOAL")),
    ("CONTEXTO", ("CONTEXTO", "CONTEXT")),
    ("EXECUÇÃO", ("EXECUÇÃO", "EXECUCAO", "EXECUTION", "STEPS")),
    ("RESTRIÇÕES", ("RESTRIÇÕES", "RESTRIÇÕES TÉCNICAS", "RESTRICOES", "CONSTRAINTS")),
    ("FORMATO DE SAÍDA", ("FORMATO DE SAÍDA", "FORMATO", "FORMATO DE SAIDA", "OUTPUT FORMAT", "OUTPUT")),
    ("REGRAS", ("REGRAS", "RULES", "ACCEPTANCE CRITERIA", "CRITÉRIOS DE ACEITE")),
    ("FALLBACK", ("FALLBACK",)),
]

HEADING_RE = re.compile(r"^##\s+(.+?)\s*$")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
PLACEHOLDER_RE = re.compile(r"\{\{\s*([A-Z0-9_]+)\s*\}\}")
STUB_RE = re.compile(
    r"implementation goes here|your code here|code goes here|insert code|"
    r"//\s*todo\b|#\s*todo\b|//\s*\.\.\.\s*$|#\s*\.\.\.\s*$|/\*\s*\.\.\.\s*\*/|"
    r"//\s*implemente?\b|#\s*implemente?\b|lorem ipsum",
    re.I | re.M,
)
NUMBERED_RE = re.compile(r"^\s*\d+[.)]\s+\S")


def canon(name: str) -> str | None:
    up = name.strip().strip("#").strip().upper()
    for key, aliases in SECTIONS:
        if up in aliases:
            return key
    return None


def split_sections(text: str) -> tuple[list[tuple[str, str, list[str]]], list[str]]:
    """Retorna [(canonico, cabecalho_original, linhas_do_corpo)] e cabecalhos desconhecidos.

    Cabecalhos dentro de blocos de codigo sao ignorados.
    """
    out: list[tuple[str, str, list[str]]] = []
    unknown: list[str] = []
    fence: str | None = None
    current: tuple[str, str, list[str]] | None = None
    for line in text.splitlines():
        m = FENCE_RE.match(line)
        if m:
            mark = m.group(1)
            if fence is None:
                fence = mark
            elif mark[0] == fence[0] and len(mark) >= len(fence) and line.strip() == mark:
                fence = None
        if fence is None and not m:
            h = HEADING_RE.match(line)
            if h:
                key = canon(h.group(1))
                if key:
                    current = (key, h.group(1), [])
                    out.append(current)
                    continue
                unknown.append(h.group(1))
        if current is not None:
            current[2].append(line)
    return out, unknown


def fences_balanced(text: str) -> bool:
    fence: str | None = None
    for line in text.splitlines():
        m = FENCE_RE.match(line)
        if not m:
            continue
        mark = m.group(1)
        if fence is None:
            fence = mark
        elif mark[0] == fence[0] and len(mark) >= len(fence) and line.strip() == mark:
            fence = None
    return fence is None


def has_example(text: str) -> bool:
    return bool(re.search(r"^\s*(`{3,}|~{3,})", text, re.M))


def check(text: str, require_example: bool = True) -> dict:
    sections, unknown = split_sections(text)
    found = [s[0] for s in sections]
    order = [k for k, _ in SECTIONS]
    missing = [k for k in order if k not in found]
    dupes = sorted({k for k in found if found.count(k) > 1})
    in_order = [k for k in found if k in order] == [k for k in order if k in found]

    empty = [k for k, _, body in sections if not any(l.strip() for l in body)]

    regras_items = 0
    for k, _, body in sections:
        if k == "REGRAS":
            regras_items = sum(1 for l in body if NUMBERED_RE.match(l))

    closed = fences_balanced(text)
    example = has_example(text)
    stub = bool(STUB_RE.search(text))
    placeholders = list(dict.fromkeys(PLACEHOLDER_RE.findall(text)))

    problems: list[str] = []
    if missing:
        problems.append("faltam seções: " + ", ".join(missing))
    if dupes:
        problems.append("seções repetidas: " + ", ".join(dupes))
    if not in_order:
        problems.append("seções fora de ordem")
    if empty:
        problems.append("seções vazias: " + ", ".join(empty))
    if "REGRAS" in found and "REGRAS" not in empty and not 3 <= regras_items <= 7:
        problems.append(f"REGRAS deve ter 3 a 7 critérios numerados (tem {regras_items})")
    if not closed:
        problems.append("bloco de código aberto sem fechar")
    if require_example and not example:
        problems.append("falta exemplo concreto (bloco de código ou amostra de saída)")
    if stub:
        problems.append("há stub/placeholder de código (TODO, '...', 'your code here')")

    return {
        "ok": not problems,
        "sections": len([k for k in order if k in found]),
        "total": len(order),
        "missing": missing,
        "duplicated": dupes,
        "in_order": in_order,
        "empty": empty,
        "rules_items": regras_items,
        "fences_closed": closed,
        "example": example,
        "stub": stub,
        "placeholders": placeholders,
        "unknown_headings": unknown,
        "problems": problems,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", help="arquivo com o prompt (use - para stdin)")
    ap.add_argument("--no-example", action="store_true", help="não exigir bloco de exemplo")
    ap.add_argument("--json", action="store_true", help="saída em JSON")
    a = ap.parse_args()

    text = sys.stdin.read() if a.file == "-" else Path(a.file).read_text(encoding="utf-8")
    r = check(text, require_example=not a.no_example)

    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        line = (
            f"[check] {r['sections']}/{r['total']} seções · "
            f"cercas {'ok' if r['fences_closed'] else 'ABERTA'} · "
            f"exemplo {'sim' if r['example'] else 'não'} · "
            f"regras {r['rules_items']} · "
            f"placeholders: {', '.join(r['placeholders']) or '—'}"
        )
        print(line)
        for p in r["problems"]:
            print(f"[falha] {p}")
        if r["unknown_headings"]:
            print("[aviso] cabeçalhos fora do contrato: " + ", ".join(r["unknown_headings"]))
        print("[ok] passou" if r["ok"] else "[x] reprovado")
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
