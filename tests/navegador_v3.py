"""Teste integrado em diretório temporário. Requer Chromium do Playwright."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def rodar(nome, projeto, *args):
    subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / nome), str(projeto), *args], check=True)


with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    browser = pw.chromium.launch()
    for nome in ("studio-autorizacao","studio-federalismo","classic-federalismo"):
        pasta = Path(tmp) / nome
        pasta.mkdir()
        deck = json.loads((ROOT / "exemplos" / nome / "deck.json").read_text(encoding="utf8"))
        arquivo = pasta / "deck.json"
        arquivo.write_text(json.dumps(deck))
        rodar("fazer.py", pasta, "--sem-avaliador")
        saida = pasta / "dist"
        esperado = {".html"} if nome.startswith("studio") else {".html",".pdf",".pptx"}
        assert {p.suffix for p in saida.iterdir() if p.suffix != ".json"} == esperado
        for reducao in ("reduce","no-preference"):
            pg = browser.new_page(offline=True, reduced_motion=reducao, viewport={"width":1366,"height":768})
            erros = []
            pg.on("pageerror",lambda e: erros.append(str(e)))
            pg.goto((saida / (nome+".html")).as_uri())
            pg.wait_for_function("window.SK?.pronto",timeout=10000)
            if nome.startswith("studio"):
                assert pg.evaluate("SK.estados(0)") == 4
                for tecla, visiveis in [("ArrowRight",1),("ArrowRight",2),("ArrowLeft",1),("ArrowRight",2),("ArrowRight",3)]:
                    pg.keyboard.press(tecla)
                    assert pg.evaluate("new Set([...document.querySelectorAll('[data-etapa]:not(.sk-oculta)')].map(e=>e.dataset.etapa)).size") == visiveis
                pg.evaluate("SK.final(true)")
                assert not pg.locator(".sk-oculta").count()
            assert not erros, erros
            pg.close()
    browser.close()
    a, b = Path(tmp)/"classic-federalismo", Path(tmp)/"studio-federalismo"
    rodar("direcao.py",a,"--alternativa",b/"deck.json","--memoria",Path(tmp)/"prefs")
    assert (a/"revisao/piloto/comparacao.jpg").stat().st_size > 0
    rodar("direcao.py",a,"--escolha","B","--motivo","bifurcação","--memoria",Path(tmp)/"prefs")
    assert not (Path(tmp)/"prefs").exists()
    rodar("fazer.py", b, "--rapido")
    rodar("fazer.py", b, "--final", "--sem-avaliador")
    rel = json.loads((b/"verificacao/relatorio.json").read_text())
    assert rel["deck"]["offline_testado"] and rel["slides"][0]["estados_testados"] == 4
    from pptx import Presentation
    pres = Presentation(str(a/"dist/classic-federalismo.pptx"))
    assert len(pres.slides) == 1 and any(s.has_text_frame and s.text.strip() for s in pres.slides[0].shapes)
    assert (a/"dist/classic-federalismo.pdf").read_bytes().startswith(b"%PDF")

    # Compatibilidade com o projeto antigo, sem escrever nas fontes originais.
    import shutil
    legado = Path(tmp)/"legado"
    shutil.copytree(ROOT/"exemplos/federalismo", legado,
                    ignore=shutil.ignore_patterns("dist","verificacao","revisao","brutas"))
    rodar("fazer.py", legado, "--sem-avaliador", "--sem-exportar")
    rel = json.loads((legado/"verificacao/relatorio.json").read_text())
    assert len(rel["slides"]) == 19 and rel["automatico_ok"]
    assert not rel["deck"]["variacao_diagnostica"]
    rodar("verificar.py", legado, "--incremental", "--curto")
    rel = json.loads((legado/"verificacao/relatorio.json").read_text())
    assert len(rel["reaproveitados"]) == 19

    # O pedido de máxima qualidade não pode ser aprovado por --sem-avaliador.
    dados = json.loads((b/"deck.json").read_text())
    dados["qualidade"] = "maximo"
    (b/"deck.json").write_text(json.dumps(dados))
    proc = subprocess.run([sys.executable, str(ROOT/"scripts/fazer.py"),str(b),"--sem-avaliador"])
    assert proc.returncode == 5
