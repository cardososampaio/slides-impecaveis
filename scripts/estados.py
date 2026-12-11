"""Auditoria de todas as etapas manuais do Studio, em modo determinístico."""
import medir


def conferir(pg, indice, pasta):
    erros = []
    total = pg.evaluate("i => SK.estados(i)", indice)
    if total <= 1:
        return []
    destino = pasta / "estados"
    destino.mkdir(exist_ok=True)
    raiz = pg.query_selector(f'.sk-slide[data-i="{indice}"]')
    for etapa in range(total):
        pg.evaluate("([i,p]) => SK.estado(i,p)", [indice, etapa])
        pg.evaluate("() => new Promise(ok => requestAnimationFrame(() => requestAnimationFrame(() => ok(true))))")
        pg.screenshot(path=str(destino / f"s{indice+1:03d}-{etapa:02d}.png"))
        dados = pg.evaluate(medir.JS_TEXTO, raiz)
        if not (dados["items"] or dados["visuais"]) or medir.sobreposicoes(dados["items"]):
            erros.append(f"error: slide {indice+1}, etapa {etapa}, conteúdo ausente ou sobreposição")
    return erros
