"""Políticas de autoria. Projetos sem modo preservam as regras da v2."""
import hashlib
from pathlib import Path

MODOS = ("legado", "classic", "studio")
QUALIDADES = ("rapido", "profissional", "maximo")


def formatos(deck):
    padrao = ["html"] if deck.get("modo") == "studio" else ["html", "pdf", "pptx"]
    return deck.get("formatos", padrao)


def moderno(deck):
    return deck.get("modo") in ("classic", "studio")


def problemas(deck):
    if deck.get("modo", "legado") not in MODOS:
        yield "modo inválido. Escolha classic, studio ou legado."
    if deck.get("qualidade", "profissional") not in QUALIDADES:
        yield "qualidade inválida. Escolha rapido, profissional ou maximo."
    fs = formatos(deck)
    if not isinstance(fs, list) or "html" not in fs or any(f not in ("html", "pdf", "pptx") for f in fs):
        yield "formatos deve ser uma lista com html e, opcionalmente, pdf e pptx."
    if deck.get("movimento", "auto") not in ("auto", "nenhum"):
        yield "movimento deve ser auto ou nenhum."


def ocupacao(deck, medida, res):
    if not moderno(deck):
        return medida["tela_ocupada"]
    # Uma caixa transparente não comprova conteúdo. Exigir tinta além de geometria.
    return bool(res["items"] or res["visuais"]) and medida["fracao_vazia"] < 1


def assinatura():
    raiz = Path(__file__).resolve().parents[1]
    h = hashlib.sha256()
    for p in [Path(__file__), raiz / "scripts/medir.py", raiz / "scripts/verificar.py",
              *sorted((raiz / "templates/runtime").glob("*.js")),
              *sorted((raiz / "templates/runtime").glob("*.css"))]:
        h.update(p.read_bytes())
    return h.hexdigest()


def exige_revisao(deck, parecer, hash_atual, visao, dispensar):
    tipo = (parecer.get("avaliador") or {}).get("tipo")
    if tipo in ("agente", "pessoa") and parecer.get("aprovado") and parecer.get("hash") == hash_atual:
        return False
    if tipo in ("agente", "pessoa") and not parecer.get("aprovado"):
        return True
    if deck.get("qualidade") == "maximo":
        return True
    return visao == "com_visao" and not dispensar
