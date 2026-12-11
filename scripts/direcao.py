"""Compara duas composições reais, sem substituir o projeto. Memória local opcional."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
from datetime import datetime, timezone

sys.path.insert(0, str(Path(__file__).resolve().parent))
import construir
from amostra_temas import sugerir


def ler(arquivo):
    return json.loads(arquivo.read_text(encoding="utf8"))


def salvar(arquivo, obj):
    arquivo.parent.mkdir(exist_ok=True, parents=True)
    arquivo.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


def preferencias(pasta, perfil):
    arquivo = pasta / "preferencias.jsonl"
    if not arquivo.exists():
        return []
    entradas = [json.loads(l) for l in arquivo.read_text(encoding="utf8").splitlines() if l.strip()]
    return [p for p in entradas if p["perfil"] == perfil][-5:]


def comparar(proj, alternativa, inicio, pasta):
    decks = [ler(proj / "deck.json"), ler(alternativa)]
    base, outra = decks
    perfil = base["contrato"].get("perfil", "aula")
    if len(base["slides"]) != len(outra["slides"]) or not 1 <= inicio <= len(base["slides"]):
        raise SystemExit("Use sequências de mesmo tamanho e início válido.")
    trecho = range(inicio-1, min(inicio+2, len(base["slides"])))
    if all((base["slides"][i].get("layout"),base["slides"][i].get("html")) ==
           (outra["slides"][i].get("layout"),outra["slides"][i].get("html")) for i in trecho):
        raise SystemExit("Mude a composição do trecho. Trocar apenas a cor ou o tema não basta.")
    pistas = sugerir(base, ranking=True)[:3]
    manifesto = {"perfil":perfil, "sugestoes":pistas, "slides":[i+1 for i in trecho],
                 "preferencias":preferencias(pasta, perfil), "variantes":{}}
    saida = proj / "revisao" / "piloto"
    saida.mkdir(parents=True, exist_ok=True)
    (saida/"manifesto.json").unlink(missing_ok=True)
    (saida/"decisao.json").unlink(missing_ok=True)
    for nome, deck in zip("AB", decks):
        construir.ERROS.clear()
        construir.AVISOS.clear()
        construir.estilo_e_paleta(deck, proj)
        construir.validar(deck, proj)
        if construir.ERROS:
            raise SystemExit("\n".join(construir.ERROS))
        html = construir.montar(deck, proj, rascunho=True)
        (saida / (nome + ".html")).write_bytes(html.encode())
        manifesto["variantes"][nome] = dict(tema=deck["tema"], hash=hashlib.sha256(html.encode()).hexdigest(),
                                            layouts=[deck["slides"][i]["layout"] for i in trecho],
                                            avisos=list(construir.AVISOS))
    from playwright.sync_api import sync_playwright
    from PIL import Image
    folha = Image.new("RGB", (1616, len(trecho)*466), "#232323")
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for col,nome in enumerate("AB"):
            pg = browser.new_page(viewport={"width":1920,"height":1080},offline=True,reduced_motion="reduce")
            pg.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())
            pg.goto((saida/(nome+".html")).as_uri()+"?final")
            pg.wait_for_function("window.SK?.pronto")
            for linha,i in enumerate(trecho):
                pg.evaluate("i => SK.ir(i)", i)
                arq = saida / f"{nome}-{i+1}.png"
                pg.screenshot(path=str(arq))
                with Image.open(arq) as img:
                    folha.paste(img.resize((800,450)), (col*816, linha*466))
            pg.close()
        browser.close()
    folha.save(saida/"comparacao.jpg",quality=94)
    salvar(saida/"manifesto.json", manifesto)
    print(saida/"comparacao.jpg")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("projeto", type=Path)
    ap.add_argument("--alternativa", type=Path, help="Segundo deck completo com caminhos relativos ao projeto")
    ap.add_argument("--inicio", type=int, default=1)
    ap.add_argument("--escolha", choices=["A","B","empate","refazer"])
    ap.add_argument("--motivo")
    ap.add_argument("--confirmada-pela-pessoa", action="store_true")
    ap.add_argument("--memoria", type=Path, default=Path.home()/".slides-impecaveis")
    a = ap.parse_args()
    proj = a.projeto.resolve()
    if a.escolha:
        if not a.motivo or not a.motivo.strip():
            ap.error("Informe o motivo da escolha.")
        saida = proj/"revisao"/"piloto"
        m = ler(saida/"manifesto.json")
        for nome, info in m["variantes"].items():
            if hashlib.sha256((saida/(nome+".html")).read_bytes()).hexdigest() != info["hash"]:
                ap.error("A amostra mudou. Gere a comparação novamente.")
        reg = dict(perfil=m["perfil"], escolha=a.escolha, motivo=a.motivo, data=datetime.now(timezone.utc).isoformat(),
                   confirmado=a.confirmada_pela_pessoa, variantes={k:{"tema":v["tema"],"layouts":v["layouts"]} for k,v in m["variantes"].items()})
        salvar(saida/"decisao.json", dict(reg, hashes=[v["hash"] for v in m["variantes"].values()]))
        if a.confirmada_pela_pessoa:
            a.memoria.mkdir(parents=True, exist_ok=True)
            with (a.memoria/"preferencias.jsonl").open("a", encoding="utf8") as f:
                f.write(json.dumps(reg, ensure_ascii=False)+"\n")
    elif a.alternativa:
        comparar(proj, a.alternativa, a.inicio, a.memoria)
    else:
        d = ler(proj/"deck.json")
        print(json.dumps(dict(temas=sugerir(d,ranking=True)[:3],
                              preferencias=preferencias(a.memoria,d["contrato"].get("perfil","aula"))),
                         ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
