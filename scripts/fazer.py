#!/usr/bin/env python3
"""Um comando para o deck inteiro. Constrói, verifica, aprova e exporta, e imprime só o que exige ação.

    python3 scripts/fazer.py PROJETO                  # modo final (padrão): portão completo
    python3 scripts/fazer.py PROJETO --rapido         # rascunho rápido: sem avaliador e sem PPTX
    python3 scripts/fazer.py PROJETO --sem-avaliador  # dispensa a primeira revisão opcional
    python3 scripts/fazer.py PROJETO --sem-exportar   # para depois da aprovação (sem PDF e PPTX)

Como decide (modo final).
  1. Tema vazio ou "auto" vira a sugestão do contrato, gravada no deck.json. Sem amostra de temas.
  2. Constrói e verifica. Se algo bloqueia, imprime cada problema com a correção e conta uma rodada.
     Avisos não contam e não pedem correção. A primeira verificação é completa; as rodadas de
     correção usam verificação incremental (só os slides alterados e os vizinhos são remedidos).
  3. Depois de três rodadas com erro (a primeira e duas correções) ele para de tentar, exporta com a tarja
     RASCUNHO e lista o que ficou para a pessoa. Isso impede voltas sem fim.
  4. Com tudo certo, aprova. Se esta sessão passou no teste de visão (scripts/teste_visao.py) e ainda não
     houve avaliação, ele para e pede o avaliador (agents/avaliador-humano.md). Se o avaliador apontou
     defeitos, o novo build precisa ser revisto. Qualidade máxima exige avaliação independente.
  5. Exporta os formatos solicitados. Studio usa só HTML por padrão.

Modo --rapido: o mesmo portão de fontes, encaixe, contraste e ocupação, mas sem o segundo
lançamento do Chromium (offline), sem folhas de contato, sem imagens marcadas, sem avaliador
visual e sem PPTX. Entrega o HTML e um PDF com a tarja RASCUNHO e registra a aprovação como
rascunho em revisao/parecer-rascunho.json (não é um parecer e não libera a versão final).
Rode `fazer.py PROJETO` depois para o portão completo.

Telemetria: toda execução grava dist/tempo.json com o tempo de cada etapa, os slides
remedidos, as rodadas e o tempo total. É a medida para saber onde o tempo vai.

Saídas (código de retorno): 0 pronto, 1 corrigir e rodar de novo, 4 corrigir os defeitos do avaliador,
5 chamar o avaliador, 6 limite de rodadas (entregue o rascunho).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import politicas
MAX_RODADAS = 3
TEMPO: dict = {"etapas": {}}


def rodar(script, *args):
    t0 = time.monotonic()
    r = subprocess.run([sys.executable, str(AQUI / script), *map(str, args)], capture_output=True, text=True, encoding="utf8", errors="replace")
    TEMPO["etapas"][script] = round(TEMPO["etapas"].get(script, 0.0) + (time.monotonic() - t0), 2)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def estado(proj: Path):
    p = proj / "dist" / "rodadas.json"
    try:
        return json.loads(p.read_text(encoding="utf8")) if p.is_file() else {"falhas": 0}
    except ValueError:
        return {"falhas": 0}


def salvar_estado(proj: Path, st):
    (proj / "dist").mkdir(parents=True, exist_ok=True)
    (proj / "dist" / "rodadas.json").write_text(json.dumps(st), encoding="utf8")


def corte(t, n=60):
    t = " ".join(str(t).split())
    return t if len(t) <= n else t[: n - 1] + "…"


def problemas_da_verificacao(rel):
    """Lista curta de problemas que bloqueiam, cada um com a correção."""
    out = []
    for s in rel.get("slides", []):
        n = f"slide {s['slide']} ({s['layout']})"
        if not s.get("fontes_ok"):
            p = (s.get("problemas_fonte") or [{}])[0]
            out.append(f"{n}: texto de {p.get('px', '?')} px, abaixo do piso de {p.get('piso', '?')} (\"{corte(p.get('trecho', ''), 40)}\"). "
                       "Encurte o texto, tire itens ou divida o slide.")
        if not s.get("ocupacao_ok", s.get("tela_ocupada")):
            dica = ("O espaço sobra entre blocos de texto. Escreva um pouco mais em cada item, use menos colunas ou passos, ou troque o layout."
                    if s.get("visual") else "Ponha imagem, gráfico ou diagrama, ou troque para um layout com visual maior.")
            out.append(f"{n}: {int(s.get('fracao_vazia', 0) * 100)}% da tela vazia (maior vazio {int(s.get('maior_vazio', 0) * 100)}%). {dica}")
        if not s.get("encaixe_ok"):
            sob = s.get("texto_sobreposto") or []
            enc = [x for x in sob if x.get("tipo") == "encostado"]
            if enc:
                x = enc[0]
                out.append(f"{n}: \"{corte(x['a'], 30)}\" encosta em \"{corte(x['b'], 30)}\". Encurte a palavra longa, reduza o número de "
                           "colunas ou passos, ou troque o layout.")
            elif sob:
                x = sob[0]
                out.append(f"{n}: \"{corte(x['a'], 30)}\" está por cima de \"{corte(x['b'], 30)}\". Encurte o texto ou troque o layout.")
            else:
                out.append(f"{n}: o texto não cabe nem no tamanho mínimo. Corte texto ou divida em dois slides.")
        if not s.get("contraste_ok"):
            c = (s.get("problemas_contraste") or [{}])[0]
            out.append(f"{n}: contraste {c.get('razao', '?')} em \"{corte(c.get('trecho', ''), 30)}\" (mínimo 4,5). Tire o texto de cima da imagem "
                       "ou use o lado do campo de cor.")
        if not s.get("retrato_ok", True):
            r = (s.get("retrato_em_faixa") or [{}])[0]
            out.append(f"{n}: o retrato \"{r.get('k', '')}\" aparece numa faixa de {r.get('w')}x{r.get('h')} px e o rosto sai cortado. "
                       "Use \"dividido\", \"imagem-total\" ou \"numero\" para retratos, ou outra imagem na faixa.")
        out.extend(s.get("falhas_estado") or [])
        for x in (s.get("enfeites") or []) + (s.get("estado_final") or []):
            out.append(f"{n}: {x.get('msg', x.get('tipo', ''))}")
    d = rel.get("deck") or {}
    if d.get("variacao_diagnostica"):
        d = dict(d, tres_iguais_seguidos=[], quase_iguais=[], minimo_layouts=0)
    if d.get("tres_iguais_seguidos"):
        out.append(f"três layouts iguais seguidos nos slides {d['tres_iguais_seguidos']}. Troque o layout do slide do meio.")
    if d.get("quase_iguais"):
        out.append(f"slides vizinhos quase idênticos: {d['quase_iguais']}. Mude layout, lado ou visual de um deles.")
    if d.get("layouts_distintos", 99) < d.get("minimo_layouts", 0):
        out.append(f"só {d['layouts_distintos']} layouts diferentes (mínimo {d['minimo_layouts']}). Varie mais.")
    if not (d.get("offline") or {}).get("ok", True):
        out.append("o HTML tenta usar a internet: " + "; ".join((d.get("offline") or {}).get("detalhe", [])[:2]))
    erros = [c for c in d.get("console", []) if c.startswith(("error", "pageerror"))]
    if erros:
        out.append("erro de JavaScript: " + corte(erros[0], 120))
    return out


def exportar(proj: Path, rascunho=False, so_pdf=False):
    """Exporta e devolve (linhas para imprimir, tudo_ok). Falha de exportação não é silenciada:
    quem chama decide o rc conforme os formatos solicitados."""
    linhas = []
    tudo_ok = True
    extra = ["--rascunho"] if rascunho else []
    scripts = ("exportar_pdf.py",) if so_pdf else ("exportar_pdf.py", "exportar_pptx.py")
    fs = politicas.formatos(json.loads((proj / "deck.json").read_text(encoding="utf8")))
    for script in scripts:
        if Path(script).stem.removeprefix("exportar_") not in fs:
            continue
        rc, out = rodar(script, proj, *extra)
        ok = [ln for ln in out.splitlines() if ln.startswith("OK ")]
        if rc == 0 and ok:
            linhas += ok
        else:
            tudo_ok = False
            linhas.append(f"{script} falhou: " + corte(out.strip().splitlines()[-1] if out.strip() else "?", 160))
    return linhas, tudo_ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("projeto")
    ap.add_argument("--rapido", action="store_true", help="rascunho rápido: sem avaliador, sem PPTX, sem folhas/marcas/offline")
    ap.add_argument("--final", action="store_true", help="portão completo (padrão; vence --rapido se os dois forem passados)")
    ap.add_argument("--sem-avaliador", action="store_true", help="dispensa revisão opcional, exceto após reprovação ou no nível máximo")
    ap.add_argument("--sem-exportar", action="store_true")
    a = ap.parse_args()
    rapido = bool(a.rapido and not a.final)
    proj = Path(a.projeto).resolve()
    t0 = time.monotonic()
    TEMPO.update({"modo": "rapido" if rapido else "final", "inicio": datetime.now(timezone.utc).isoformat(), "rodadas": 0})

    def gravar_tempo(resultado):
        TEMPO["resultado"] = resultado
        TEMPO["total_s"] = round(time.monotonic() - t0, 2)
        try:
            (proj / "dist").mkdir(parents=True, exist_ok=True)
            (proj / "dist" / "tempo.json").write_text(json.dumps(TEMPO, ensure_ascii=False, indent=1), encoding="utf8")
        except OSError:
            pass

    def sair(rc, resultado):
        gravar_tempo(resultado)
        return rc

    dj = proj / "deck.json"
    if not dj.is_file():
        print(f"ERRO {dj} não existe. Crie com scripts/novo_projeto.py.")
        return sair(1, "sem deck.json")
    try:
        deck = json.loads(dj.read_text(encoding="utf8"))
    except json.JSONDecodeError as e:
        print(f"ERRO deck.json não é JSON válido: linha {e.lineno}, coluna {e.colno}: {e.msg}")
        return sair(1, "deck.json inválido")

    erros = list(politicas.problemas(deck))
    if erros:
        print("ERRO", *erros)
        return sair(1, "configuração")
    rapido = rapido or (deck.get("qualidade") == "rapido" and not a.final)
    TEMPO.update(modo="rapido" if rapido else "final", autoria=deck.get("modo", "legado"),
                 formatos=politicas.formatos(deck), qualidade=deck.get("qualidade", "profissional"))
    # 1. tema automático, gravado para não mudar entre rodadas
    if not deck.get("estilo") and deck.get("tema") in (None, "", "auto"):
        import construir
        deck["tema"] = construir.tema_automatico(deck)
        dj.write_text(json.dumps(deck, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
        print(f"tema: {deck['tema']} (escolhido pelo contrato e gravado no deck.json)")

    st = estado(proj)

    def falhou(problemas, origem):
        st["falhas"] = st.get("falhas", 0) + 1
        TEMPO["rodadas"] = st["falhas"]
        salvar_estado(proj, st)
        if st["falhas"] >= MAX_RODADAS:
            print(f"LIMITE DE RODADAS ({MAX_RODADAS}). Pare de corrigir. Problemas que ficaram:")
            for p in problemas[:12]:
                print(" -", p)
            if origem == "verificacao" and not a.sem_exportar:
                linhas_exp, _ok_exp = exportar(proj, rascunho=True)
                for ln in linhas_exp:
                    print(ln)
                print("Entregue o HTML e as exportações com a tarja RASCUNHO e diga à pessoa quais problemas ficaram.")
            elif origem == "construcao":
                print("O deck não constrói. Diga à pessoa quais erros ficaram.")
            return sair(6, "limite de rodadas")
        print(f"CORRIJA (rodada {st['falhas']} de {MAX_RODADAS}). Mude só os slides citados, sem reler o deck inteiro.")
        print("Use scripts/deck.py para ver e editar um slide por vez, por exemplo:")
        print("  python3 scripts/deck.py PROJETO slide 12")
        print("  python3 scripts/deck.py PROJETO set 12 --campo titulo --valor \"Nova afirmação\"")
        for p in problemas[:15]:
            print(" -", p)
        if len(problemas) > 15:
            print(f" - e mais {len(problemas) - 15}.")
        return sair(1, "corrigir")

    # 2. construir
    rc, out = rodar("construir.py", proj, "--curto", *(["--rascunho"] if rapido else []))
    if rc != 0:
        erros = [ln[6:].strip() for ln in out.splitlines() if ln.startswith("ERRO")]
        return falhou(erros or [corte(out, 300)], "construcao")

    # 3. verificar (incremental nas rodadas de correção; completa na primeira vez)
    args_ver = ["--curto"]
    if (proj / "verificacao" / "cache.json").is_file():
        args_ver.append("--incremental")
    if rapido:
        args_ver += ["--sem-folhas", "--sem-marcas", "--sem-offline"]
    rc, out = rodar("verificar.py", proj, *args_ver)
    rp = proj / "verificacao" / "relatorio.json"
    if rc != 0 and rp.is_file() and json.loads(rp.read_text(encoding="utf8")).get("automatico_ok"):
        print("ERRO", corte(out, 400))
        return sair(1, "falha ao verificar")
    if not rp.is_file():
        print("ERRO a verificação não rodou: " + corte(out, 300))
        return sair(1, "verificação não rodou")
    rel = json.loads(rp.read_text(encoding="utf8"))
    TEMPO["estados"] = sum(s.get("estados_testados", 1) for s in rel.get("slides", []))
    TEMPO["remedidos"] = rel.get("remedidos", [])
    TEMPO["reaproveitados"] = rel.get("reaproveitados", [])
    if not rel.get("automatico_ok"):
        return falhou(problemas_da_verificacao(rel) or ["verificação reprovada. Veja verificacao/relatorio.md."], "verificacao")
    st["falhas"] = 0
    TEMPO["rodadas"] = 0
    salvar_estado(proj, st)
    n_av = sum(s.get("n_avisos", len(s.get("avisos") or [])) for s in rel.get("slides", [])) + len((rel.get("deck") or {}).get("avisos") or [])
    build = json.loads((proj / "dist" / "build.json").read_text(encoding="utf8"))

    # 4a. modo rápido: entrega o HTML e um PDF com tarja RASCUNHO; não é aprovação final
    if rapido:
        (proj / "revisao").mkdir(exist_ok=True)
        (proj / "revisao" / "parecer-rascunho.json").write_text(json.dumps(
            {"hash": build["hash"], "arquivo": build["arquivo"], "modo": "rapido",
             "nota": "rascunho rápido: passou em fontes, encaixe, contraste e ocupação; sem teste offline, sem folhas, sem avaliador visual e sem PPTX. Rode fazer.py (final) para o portão completo.",
             "aprovado": False}, ensure_ascii=False, indent=1), encoding="utf8")
        linhas_exp, ok_exp = ([], True) if a.sem_exportar else exportar(proj, rascunho=True, so_pdf=True)
        if not ok_exp:
            for ln in linhas_exp:
                print(ln)
            print("ERRO a exportação do PDF de rascunho falhou; o HTML está em dist/.")
            return sair(1, "exportação falhou")
        print(f"PASSOU (rascunho rápido: {len(rel.get('slides', []))} slides, {n_av} aviso(s)). Sem revisão visual e sem PPTX.")
        print(f"HTML: {proj / 'dist' / build['arquivo']}")
        for ln in linhas_exp:
            print(ln)
        print("Para a versão final, rode: python3 scripts/fazer.py PROJETO --final")
        return sair(0, "rascunho rápido")

    # 4b. aprovação (modo final)
    import teste_visao
    import trava
    par = trava.parecer_atual(proj)
    tipo = (par.get("avaliador") or {}).get("tipo")
    mesma = par.get("hash") == build["hash"]
    if tipo == "pessoa" and mesma and par.get("aprovado"):
        caminho = "aprovado pela pessoa"
    elif tipo == "agente" and mesma and par.get("aprovado"):
        caminho = "aprovado pelo avaliador com visão, sem defeitos"
    elif tipo == "agente" and mesma and par.get("defeitos"):
        print(f"O avaliador apontou {len(par['defeitos'])} defeito(s). Corrija e rode fazer.py de novo:")
        for d in par["defeitos"][:12]:
            print(f" - slide {d.get('slide')}: {str(d.get('defeito', '')).rstrip('.')}." + (f" Correção: {d['correcao']}" if d.get("correcao") else ""))
        return sair(4, "defeitos do avaliador")
    elif politicas.exige_revisao(deck, par, build["hash"], teste_visao.estado(proj), a.sem_avaliador):
        print("REVISÃO VISUAL PENDENTE. Examine as capturas desta versão e reavalie os defeitos anteriores. Veja agents/avaliador-humano.md.")
        return sair(5, "visual_pendente")
    else:
        trava.registrar_automatico(proj)
        caminho = "aprovado pelas verificações automáticas, sem revisão visual"
    TEMPO["aprovacao"] = caminho
    ok, motivos = trava.checar(proj)
    if not ok:
        print("TRAVADO: " + " ".join(motivos[:3]))
        return sair(1, "travado")

    # 5. exportar
    linhas_exp, ok_exp = ([], True) if a.sem_exportar else exportar(proj)
    if not ok_exp:
        for ln in linhas_exp:
            print(ln)
        print("ERRO a exportação falhou; o HTML está em dist/ e a trava está liberada.")
        return sair(1, "exportação falhou")
    print(f"PASSOU ({len(rel.get('slides', []))} slides, {n_av} aviso(s) que não bloqueiam). {caminho[0].upper() + caminho[1:]}.")
    print(f"HTML: {proj / 'dist' / build['arquivo']}")
    for ln in linhas_exp:
        print(ln)
    return sair(0, "pronto")


if __name__ == "__main__":
    sys.exit(main())
