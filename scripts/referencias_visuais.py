"""Observações de composição. Distingue propriedades declaradas de medidas e estimativas."""
import subprocess
import shutil
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np


def pptx(arquivo, intervalo):
    with ZipFile(arquivo) as z:
        pres = ET.fromstring(z.read("ppt/presentation.xml"))
        size = pres.find("{*}sldSz")
        w, h = int(size.get("cx")), int(size.get("cy"))
        rel = ET.fromstring(z.read("ppt/_rels/presentation.xml.rels"))
        dest = {r.get("Id"):r.get("Target") for r in rel}
        out = []
        ids = pres.find("{*}sldIdLst")
        for entry in list(ids)[intervalo[0]-1:intervalo[1]]:
            rid = next(v for k,v in entry.attrib.items() if k.endswith("}id"))
            target = dest[rid]
            root = ET.fromstring(z.read(target.lstrip("/") if target.startswith("/") else "ppt/"+target))
            caixas = []
            for obj in root.find(".//{*}spTree"):
                x = obj.find("./{*}spPr/{*}xfrm")
                if x is None:
                    continue
                off, ext = x.find("{*}off"), x.find("{*}ext")
                if off is None or ext is None:
                    continue
                caixas.append([round(int(e.get(k))/d,4) for e,k,d in
                               [(off,"x",w),(off,"y",h),(ext,"cx",w),(ext,"cy",h)]])
            fontes = sorted({el.get("typeface") for el in root.iter() if el.get("typeface")})
            pts = sorted({int(el.get("sz"))/100 for el in root.findall(".//{*}rPr") if el.get("sz")})
            out.append(dict(caixas_xywh=caixas, familias_explicitas=fontes, pontos_explicitos=pts))
        return out


def observar(arquivo, intervalo, imagens):
    dados = {}
    if imagens:
        densidade = []
        for im in imagens:
            a = np.asarray(im.convert("L").resize((192,108)), dtype=float)
            blocos = a.reshape(3,36,4,48).transpose(0,2,1,3)
            densidade.append(blocos.std(axis=(2,3)).round(1).tolist())
        dados["contraste_estimado_grade_3x4"] = densidade
    if arquivo.suffix.lower() == ".pptx":
        dados["declarado_pptx"] = pptx(arquivo,intervalo)
    if arquivo.suffix.lower() == ".pdf" and shutil.which("pdftohtml"):
        r = subprocess.run(["pdftohtml","-xml","-stdout","-i","-f",str(intervalo[0]),"-l",str(intervalo[1]),str(arquivo.resolve())],capture_output=True,timeout=60)
        if r.returncode == 0:
            paginas = []
            for pag in ET.fromstring(r.stdout).iter("page"):
                w,h = float(pag.get("width")),float(pag.get("height"))
                caixas = [[round(float(t.get(k))/d,4) for k,d in [("left",w),("top",h),("width",w),("height",h)]] for t in pag.iter("text")]
                paginas.append(dict(caixas_xywh=caixas, fontes=[f.attrib for f in pag.iter("fontspec")]))
            dados["medido_poppler"] = paginas
    return dados
