#!/usr/bin/env python3
"""Lê e edita UM slide por vez no deck.json, sem carregar o arquivo inteiro no contexto do agente.

    python3 scripts/deck.py PROJETO lista                        # uma linha por slide: N, layout, título
    python3 scripts/deck.py PROJETO slide 12                    # resumo compacto do slide 12
    python3 scripts/deck.py PROJETO slide 12 --json             # o slide 12 inteiro, em JSON
    python3 scripts/deck.py PROJETO get 12 --campo titulo      # só o campo titulo do slide 12
    python3 scripts/deck.py PROJETO set 12 --campo titulo --valor "Nova afirmação"
    python3 scripts/deck.py PROJETO set 12 --campo itens --valor-json '["a", "b", "c"]'
    python3 scripts/deck.py PROJETO set 12 --arquivo parcial.json   # funde o objeto JSON no slide 12

Regras: nunca imprima o deck.json inteiro; `set` só aceita campo que já existe no slide ou
campo conhecido de layout (a lista vem de construir.py); o arquivo é regravado com a mesma
formatação (indent=2, ensure_ascii=False). Depois de editar, rode scripts/fazer.py.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))


def carregar(proj: Path):
    dj = proj / "deck.json"
    if not dj.is_file():
        raise SystemExit(f"ERRO {dj} não existe. Crie com scripts/novo_projeto.py.")
    try:
        return dj, json.loads(dj.read_text(encoding="utf8"))
    except json.JSONDecodeError as e:
        raise SystemExit(f"ERRO deck.json não é JSON válido: linha {e.lineno}, coluna {e.colno}: {e.msg}")


def salvar(dj: Path, deck):
    dj.write_text(json.dumps(deck, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


def slide_de(deck, n: int):
    slides = deck.get("slides") or []
    if not 1 <= n <= len(slides):
        raise SystemExit(f"ERRO o deck tem {len(slides)} slides; não existe o slide {n}.")
    return slides[n - 1]


def campos_conhecidos():
    try:
        import construir
        conhecidos = set(construir.LAYOUTS)
        for lay in construir.LAYOUTS.values():
            conhecidos.update(lay)
        return conhecidos | {"layout", "titulo", "subtitulo", "texto", "itens", "notas", "fonte", "fonte_visivel",
                             "legendas", "imagem", "imagens", "foco_imagem", "lado", "etapas", "intensidade",
                             "transicao", "morph", "minutos", "cortavel", "apendice", "rascunho_layout", "destaques",
                             "destaque", "tmax", "tmin", "cmax", "cmin", "cteto", "tteto", "porque", "citacao",
                             "numero", "numeros", "colunas", "eventos", "passos", "cartoes", "grafico", "diagrama",
                             "tabela", "pergunta", "referencias", "html", "torres"}
    except Exception:  # noqa: BLE001
        return set()


def resumir(s, n: int, limite=120):
    def curto(t):
        t = " ".join(str(t or "").split())
        return t if len(t) <= limite else t[: limite - 1] + "…"

    def rotulo(x):
        if isinstance(x, dict):
            return x.get("titulo") or x.get("texto") or x.get("valor") or x.get("ano") or ""
        return x

    linhas = [f"slide {n} · layout {s.get('layout')}", f"titulo: {curto(s.get('titulo'))}"]
    for k in ("subtitulo", "texto"):
        if s.get(k):
            linhas.append(f"{k}: {curto(s[k])}")
    for k in ("itens", "passos", "cartoes", "colunas", "eventos", "numeros"):
        v = s.get(k)
        if isinstance(v, list) and v:
            linhas.append(f"{k} ({len(v)}):")
            for x in v[:6]:
                linhas.append("  - " + curto(rotulo(x)))
            if len(v) > 6:
                linhas.append(f"  … e mais {len(v) - 6}")
        elif isinstance(v, dict) and v:
            linhas.append(f"{k}: {curto(v)}")
    for k in ("imagem", "imagens", "grafico", "diagrama", "tabela", "citacao", "numero", "fonte"):
        v = s.get(k)
        if not v:
            continue
        if k == "diagrama" and isinstance(v, dict):
            nos = v.get("nos") or v.get("acima") or []
            linhas.append(f"diagrama ({v.get('tipo', '?')}): {curto(', '.join(str(x) for x in nos))}")
        elif k == "tabela" and isinstance(v, dict):
            linhas.append(f"tabela: {len(v.get('linhas', []) or [])} linhas")
        elif k == "grafico" and isinstance(v, dict):
            linhas.append(f"grafico ({v.get('tipo', '?')}): {curto(v.get('titulo', ''))}")
        else:
            linhas.append(f"{k}: {curto(v)}")
    return "\n".join(linhas)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("projeto")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("lista", help="uma linha por slide")
    p = sub.add_parser("slide", help="resumo compacto de um slide (ou --json para o slide inteiro)")
    p.add_argument("n", type=int)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("get", help="o valor de um campo de um slide")
    p.add_argument("n", type=int)
    p.add_argument("--campo", required=True)
    p = sub.add_parser("set", help="altera um campo de um slide (ou funde um JSON parcial com --arquivo)")
    p.add_argument("n", type=int)
    p.add_argument("--campo")
    p.add_argument("--valor")
    p.add_argument("--valor-json")
    p.add_argument("--arquivo")
    a = ap.parse_args()
    proj = Path(a.projeto).resolve()
    dj, deck = carregar(proj)
    slides = deck.get("slides") or []
    if a.cmd == "lista":
        for n, s in enumerate(slides, 1):
            t = " ".join(str(s.get("titulo") or "").split())
            print(f"{n:>3} {str(s.get('layout') or '?'):14s} {t[:100]}")
        print(f"{len(slides)} slides.")
        return 0
    s = slide_de(deck, a.n)
    if a.cmd == "slide":
        print(json.dumps(s, ensure_ascii=False, indent=1) if a.json else resumir(s, a.n))
        return 0
    if a.cmd == "get":
        print(json.dumps(s.get(a.campo), ensure_ascii=False) if not isinstance(s.get(a.campo), str) else s.get(a.campo, ""))
        return 0
    # set
    if a.arquivo:
        try:
            parcial = json.loads(Path(a.arquivo).read_text(encoding="utf8"))
        except (OSError, ValueError) as e:
            raise SystemExit(f"ERRO não li {a.arquivo}: {e}")
        if not isinstance(parcial, dict):
            raise SystemExit("ERRO --arquivo precisa conter um objeto JSON (chave: valor).")
        conhecidos = campos_conhecidos()
        estranhos = [k for k in parcial if k not in conhecidos and not k.startswith("_")]
        if estranhos:
            print(f"AVISO campo(s) desconhecido(s), que o construtor pode recusar: {', '.join(estranhos)}")
        s.update(parcial)
        salvar(dj, deck)
        print(f"OK slide {a.n} atualizado com {len(parcial)} campo(s) de {a.arquivo}. Rode scripts/fazer.py.")
        return 0
    if not a.campo or (a.valor is None and a.valor_json is None):
        raise SystemExit("ERRO use --campo NOME --valor \"...\" (ou --valor-json) ou --arquivo parcial.json.")
    conhecidos = campos_conhecidos()
    if a.campo not in conhecidos and a.campo not in s:
        print(f"AVISO campo \"{a.campo}\" desconhecido; o construtor pode recusar. Verifique references/04-layouts.md.")
    valor = json.loads(a.valor_json) if a.valor_json is not None else a.valor
    s[a.campo] = valor
    salvar(dj, deck)
    print(f"OK slide {a.n}: {a.campo} atualizado. Rode scripts/fazer.py.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
