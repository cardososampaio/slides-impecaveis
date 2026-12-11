import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import construir
import fazer
import politicas
import verificar
import trava


class Politicas(unittest.TestCase):
    def test_temas(self):
        for tema in construir.TEMAS:
            deck = {"modo":"studio", "direcao":tema, "contrato":{"mundo":tema}}
            self.assertEqual(construir.tema_automatico(deck), tema)
        self.assertEqual(construir.tema_automatico({"contrato":{"perfil":"aula","sala":"clara"}}), "cartografico")

    def test_formatos(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(fazer, "rodar", return_value=(0,"OK teste")) as rodar:
            for config, esperados in [({},["pdf","pptx"]), ({"modo":"studio"},[]),
                                      ({"modo":"classic","formatos":["html","pdf"]},["pdf"])]:
                rodar.reset_mock()
                (Path(temp)/"deck.json").write_text(json.dumps(config))
                self.assertTrue(fazer.exportar(Path(temp))[1])
                self.assertEqual([c.args[0] for c in rodar.call_args_list], ["exportar_"+f+".py" for f in esperados])
        self.assertTrue(list(politicas.problemas({"formatos":["zip"]})))

    def test_ocupacao(self):
        oc = {"tela_ocupada":False, "fracao_vazia":.64}
        res = {"items":["titulo"], "visuais":[]}
        self.assertFalse(politicas.ocupacao({}, oc, res))
        self.assertTrue(politicas.ocupacao({"modo":"classic"},oc,res))
        res["items"] = []
        self.assertFalse(politicas.ocupacao({"modo":"studio"},oc,res))

    def test_revisao(self):
        p = {"avaliador":{"tipo":"agente"}, "hash":"anterior", "aprovado":False}
        self.assertTrue(politicas.exige_revisao({},p,"novo","sem_visao",True))
        self.assertTrue(politicas.exige_revisao({"qualidade":"maximo"},{},"novo","sem_visao",True))
        p.update(aprovado=True, hash="novo")
        self.assertFalse(politicas.exige_revisao({},p,"novo","com_visao",False))

    def test_cache(self):
        d = {"slides":[{"layout":"lista"}]}
        hashes = {verificar.hash_slide(dict(d, modo=m),ROOT,1,{}) for m in politicas.MODOS}
        self.assertEqual(len(hashes),3)

    def test_trava(self):
        import hashlib
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp)
            for sub in ["dist","verificacao","revisao"]:
                (p/sub).mkdir()
            (p/"dist/a.html").write_bytes(b"teste")
            h = hashlib.sha256(b"teste").hexdigest()
            (p/"dist/build.json").write_text(json.dumps(dict(arquivo="a.html",hash=h)))
            (p/"revisao/parecer.json").write_text(json.dumps(dict(avaliador=dict(tipo="automatico"),hash=h,aprovado=True)))
            for ok in [False,True]:
                (p/"verificacao/relatorio.json").write_text(json.dumps(dict(hash=h,automatico_ok=True,deck=dict(offline_testado=ok))))
                self.assertEqual(trava.checar(p)[0],ok)
            (p/"dist/a.html").write_bytes(b"outro")
            self.assertFalse(trava.checar(p)[0])

    def test_extracao(self):
        from pptx import Presentation
        from pptx.util import Inches, Pt
        import referencias_visuais as rv
        with tempfile.TemporaryDirectory() as temp:
            doc = Presentation()
            slide = doc.slides.add_slide(doc.slide_layouts[6])
            texto = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(5), Inches(1))
            run = texto.text_frame.paragraphs[0].add_run()
            run.text = "Revisão"
            run.font.name = "Arial"
            run.font.size = Pt(32)
            local = Path(temp)/"origem.pptx"
            doc.save(local)
            info = rv.pptx(local,(1,1))[0]
            self.assertEqual(info["familias_explicitas"],["Arial"])
            self.assertEqual(info["pontos_explicitos"],[32])
            self.assertEqual(len(info["caixas_xywh"]),1)

    def test_memoria(self):
        import direcao
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp)
            self.assertEqual(direcao.preferencias(p,"aula"),[])
            (p/"preferencias.jsonl").write_text('{"perfil":"aula","escolha":"A"}\n')
            self.assertEqual(direcao.preferencias(p,"aula")[0]["escolha"],"A")
            self.assertEqual(direcao.preferencias(p,"banca"),[])

    def test_estresse(self):
        import copy
        d = json.loads((ROOT/"exemplos/studio-autorizacao/deck.json").read_text(encoding="utf8"))
        d["slides"] = [dict(layout="lista", titulo="Órgãos públicos", itens=["Ação", "Revisão"]) for _ in range(3)]
        for modo in ["classic","legado"]:
            construir.ERROS.clear()
            construir.validar(dict(copy.deepcopy(d),modo=modo),ROOT)
            self.assertEqual(any("três slides" in x for x in construir.ERROS), modo=="legado")
        construir.ERROS.clear()
