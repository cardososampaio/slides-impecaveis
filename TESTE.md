# Teste da v2.0.0 (otimizada)

Como instalar, rodar o exemplo `federalismo` e medir o tempo. Tempos abaixo foram
**medidos** nesta máquina (Linux, Python 3.12.3, venv com `requirements.txt`) —
não são estimativas. O pipeline completo foi testado duas vezes: primeiro com
um navegador falso (tempos marcados como "mock") e depois com o **Chromium real
do Playwright, versão 159.0.8154.6** (tempos reais, seção 2). Os tempos reais
são os que valem; os do mock ficam registrados só como teste de pipeline.

## 1. Instalar

```bash
python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m playwright install chromium   # precisa de aprovação na primeira vez
.venv/bin/python scripts/verificar_ambiente.py
```

No ambiente de teste desta versão: pillow, numpy, python-pptx, playwright,
python-docx, pypdf, LibreOffice, pdfinfo/pdftoppm e fc-list **OK**;
Tesseract e OpenCV FALTAM (opcionais). O Chromium do Playwright foi instalado
manualmente em 2026-12-03 (versão **159.0.8154.6**, em
`~/.cache/ms-playwright/chromium-1255/`), porque o `playwright install
chromium` falhou no download automático; o Chromium do sistema
(`/opt/meta-chromium/chrome`) não serve ao Playwright (falha com "Hatch WebGL
domain policy is required for browser startup", código 13).

## 2. Rodar o exemplo federalismo (19 slides)

Nunca altere o exemplo original: copie para um projeto de teste.

```bash
cp -r exemplos/federalismo /tmp/teste-federalismo
python3 scripts/fazer.py /tmp/teste-federalismo --rapido   # rascunho
python3 scripts/fazer.py /tmp/teste-federalismo            # final (portão completo)
```

Tempos medidos (etapas sem navegador, reais):

| Etapa | Tempo medido |
|---|---|
| `construir.py` no federalismo (19 slides, HTML 6,1 MB) | **1,3–1,5 s** (1,46 s; 1,38 s; 1,33 s; 1,40 s em rodadas diferentes) |
| `deck.py lista` (19 slides) | **0,07 s** |
| `fazer.py --rapido` até o portão do navegador | 2,02 s no total (`construir` 1,38 s + `verificar` 0,64 s até falhar no `chromium.launch`) |

### Tempos reais com Chromium 159.0.8154.6 (2026-12-03, exemplo federalismo, 19 slides)

Medidos numa cópia de teste do exemplo (o original não foi alterado), com
`fazer.py` rodando o portão completo no render verdadeiro. Tempos de script
apenas — não incluem o tempo do agente escrevendo o roteiro nem buscando
imagens.

| Rodada | Total | Detalhe por etapa |
|---|---|---|
| `fazer.py --rapido` | **32,6 s** — PASSOU | construir 1,66 s; verificar 19,11 s; exportar_pdf 11,83 s. HTML + PDF RASCUNHO (19 páginas, 6,7 MB), sem PPTX, 6 avisos não bloqueantes |
| `fazer.py --sem-avaliador` (final) | **39,4 s** — PASSOU | construir 1,60 s; verificar 4,77 s (os 19 slides reaproveitados do cache); exportar_pdf 10,56 s; exportar_pptx 22,42 s. PDF 19 páginas (6,4 MB) + PPTX 19 slides (6,1 MB, modo híbrido); aprovado pelos checks automáticos sem revisão visual; `trava.py` = **LIBERADO (automatico)** |
| Verificação incremental (`verificar.py --curto --incremental`, após `deck.py set 5 --campo titulo ...` só na cópia de teste) | **6,7 s** — PASSOU | **3 re-medidos [4, 5, 6]** (o alterado + vizinhos imediatos), **16 reaproveitados** do cache, resultado idêntico ao da rodada anterior |

O pipeline inteiro de scripts fica abaixo de 1 minuto no federalismo — bem
dentro da meta de 20 minutos por deck. O gargalo do final é o PPTX (22,4 s),
não a verificação: com o cache quente, a verificação final custou só 4,77 s,
contra 19,11 s da primeira medição completa no rascunho.

Cada rodada do `fazer.py` grava `dist/tempo.json` com o tempo por etapa
(construir, verificar, exportar), slides re-medidos, rodadas e total. É a
medida oficial — leia esse arquivo, não estime de cabeça.

## 3. O que foi verificado (com navegador falso)

Como o Chromium real não estava disponível, o fluxo completo foi testado com um
Playwright falso (`/tmp/mockplaywright`, fora do pacote) que devolve slides
acima dos pisos, capturas 1920x1080 e PDF mínimo. Ele verifica o **pipeline**
(construir → verificar → cache → incremental → rascunho → final → trava), não
a precisão das medições no render real. Resultado, tudo PASSOU:

1. **Verificação completa** — `PASSOU`, 19 slides, 19 re-medidos, 0 reaproveitados.
   `relatorio.json` compacto: os 19 slides OK entram só com resumo
   (`situacao: ok`, sem `problemas_fonte` etc.); `cache.json` com 19 slides e
   o teste offline guardado por hash de build.
2. **Incremental** — editado só o slide 5 (`deck.py set 5 --campo titulo ...`),
   rebuild e `verificar.py --incremental`: `PASSOU`, **re-medidos [4, 5, 6]**
   (o alterado + vizinhos imediatos), **16 reaproveitados**, com resultado
   idêntico ao da rodada anterior.
3. **`fazer.py --rapido`** — rc=0, HTML + PDF com tarja RASCUNHO, sem PPTX,
   `parecer-rascunho.json` (não é aprovação). Total no mock: 2,01 s.
4. **`fazer.py` final (`--sem-avaliador`)** — rc=0, HTML + PDF (19 páginas) +
   PPTX (19 slides, modo híbrido, 15,1 MB), `trava.py` diz **LIBERADO
   (automatico)**. Total no mock: 17,25 s (o grosso, 13,42 s, é o PPTX).
   Os tempos do mock **não** são tempos reais: o render do Chromium foi
   simulado, então o tempo real com Chromium será maior. O ganho estrutural
   (3 slides re-medidos em vez de 19) é real; o tempo absoluto precisa ser
   medido de novo com o Chromium instalado.
5. **`deck.py`** — `lista`, `slide 12`, `get 12 --campo titulo`, `set 12
   --campo titulo`, `set 12 --arquivo parcial.json` (minutos 3, cortavel true),
   aviso de campo desconhecido e erro em slide 99 (rc=1). O `deck.json`
   continuou válido e o build passou.
6. **Cache (testes unitários)** — hash determinístico; slide alterado invalida,
   vizinho intacto; mudança de tema invalida todos; sem `--incremental` tudo é
   re-medido; cache vazio re-mede tudo; PNG apagado re-mede o slide + vizinhos.
7. **Pré-voo** — `construir.py` avisa (sem bloquear) quando o texto
   previsivelmente não cabe; o slide 19 (`referencias`, 524 caracteres) não
   gera falso positivo.

## 4. Como usar as novidades

```bash
# rascunho rápido, sem avaliador e sem PPTX
python3 scripts/fazer.py MEU_PROJETO --rapido
# final (padrão; --final vence --rapido se os dois forem passados)
python3 scripts/fazer.py MEU_PROJETO
# ver só um slide, sem abrir o deck.json inteiro
python3 scripts/deck.py MEU_PROJETO slide 12
python3 scripts/deck.py MEU_PROJETO slide 12 --json
# editar um campo (o fazer.py sugere esses comandos nas mensagens de correção)
python3 scripts/deck.py MEU_PROJETO set 12 --campo titulo --valor "Nova afirmação"
python3 scripts/deck.py MEU_PROJETO set 12 --arquivo parcial.json
# forçar verificação completa (o padrão nas correções já é incremental quando há cache)
python3 scripts/verificar.py MEU_PROJETO --curto
python3 scripts/verificar.py MEU_PROJETO --curto --incremental
```

## 5. Limitação conhecida — tempos do mock vs. tempos reais

Os testes de navegador desta versão foram feitos primeiro com um navegador
falso, porque a instalação automática do Chromium do Playwright falhou no
download; os tempos do mock (seção 3, itens 3 e 4) **não** são tempos reais e
ficam registrados só como teste de pipeline. Em 2026-12-03 o Chromium real
(159.0.8154.6) foi instalado manualmente por download direto do CDN do
Playwright e o teste completo foi repetido — os tempos reais estão na seção 2
e confirmam o portão completo com o render verdadeiro: rascunho 32,6 s, final
39,4 s, incremental 6,7 s, trava LIBERADO. Se algum portão falhar, corrija o
código, não afrouxe o portão.
