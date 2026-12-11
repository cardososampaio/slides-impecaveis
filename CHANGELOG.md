# Slides Impecáveis 3.0.0

- Classic e Studio com políticas de composição, qualidade e formatos independentes.
- Seletor sem exclusão de temas nos modos novos. Piloto comparativo, observação de referências e memória local opcional.
- Navegação por estados, movimento reduzido, proteção de foco e capturas das etapas manuais de Studio.
- Integridade com SHA-256 completo, revisão após reprovação e correção do cache entre rascunho e final.
- Três exemplos, testes em Chromium e [guia de uso](references/15-classic-studio.md).

Projetos sem modo continuam usando o seletor e as restrições de composição do legado. Pareceres anteriores devem ser renovados após reconstrução.

# CHANGELOG — slides-impecaveis v2.0.0 (otimizada)

Base: commit `0ddbe1d66ea7694d284fa7a77daa54638c4453ea` do repositório
`cardososampaio/slides-impecaveis` (v1). Esta versão é uma cópia local otimizada;
nada foi commitado no repositório original.

## Correções antes da publicação (2026-12-03)

- **`scripts/deck.py` — bug corrigido:** `deck.py PROJETO slide N` quebrava com
  `AttributeError: 'str' object has no attribute 'get'` ao resumir slides cujos
  itens são strings simples (ex.: federalismo slides 3, 8, 16 e 18 — `itens`
  como lista de strings, não de dicionários). `resumir()` agora aceita item
  string, dicionário ou outro tipo, e resume `diagrama`/`tabela`/`grafico`
  (dict) pelo tipo e conteúdo em vez de despejar o dict inteiro. Testado:
  `deck.py slide N` para todos os 19 slides do federalismo, os 20 do deck de
  teste "Agentes de IA na pesquisa" e todos os slides dos demais exemplos —
  nenhum erro.
- **`TESTE.md` — tempos reais com Chromium real:** o texto antigo dizia que o
  Chromium do Playwright estava faltando e que o teste completo usara só um
  navegador falso. Em 2026-12-03 o Chromium real (159.0.8154.6) foi instalado
  e o teste completo repetido no federalismo (19 slides): `--rapido` 32,6 s,
  final 39,4 s, verificação incremental após editar 1 slide 6,7 s (3
  re-medidos, 16 reaproveitados), trava LIBERADO (automatico). Os tempos do
  navegador falso ficam marcados como "mock" e valem só como teste de
  pipeline; os tempos reais são os do Chromium real.

## O que não mudou (preservado)

- **Portões inegociáveis, idênticos:** fontes (nada abaixo de 28 px, corpo a
  partir de 44 px, título a partir de 64 px no palco 1920x1080), ocupação
  (≤33% de área vazia, nenhum vazio contínuo acima de 16%), contraste mínimo
  4,5:1, encaixe sem sobreposição, variação (nunca 3 layouts iguais seguidos,
  mínimo de layouts), imagens reais com origem/licença/crédito, sem texto
  dentro de imagem, sem clichês/enfeites proibidos.
- **Avaliador visual continua existindo no modo final** (G7); o modo rápido
  apenas o adia, não o elimina do fluxo final.
- **Limite de 3 rodadas de correção**, trava (`trava.py`) lendo só verificação
  completa, motor do deck (`templates/runtime/`), temas, layouts, scripts de
  imagem/exportação e exemplos — exceto onde listado abaixo.
- Licenças e créditos existentes (`LICENSE`, `LICENSE-NOTES.md`, `assets/`).

## Mudanças por arquivo

### Novos

- **`scripts/deck.py`** — CLI de slide único. `deck.py PROJETO lista`,
  `slide N` (resumo compacto ou `--json`), `get N --campo X`,
  `set N --campo X --valor ...` / `--valor-json` / `--arquivo parcial.json`.
  Avisa sobre campos desconhecidos (lista extraída de `construir.py`) e
  reescreve o `deck.json` com indent=2, sem tocar nos demais slides. Objetivo:
  o agente nunca precisar ler o `deck.json` inteiro numa correção.
- **`TESTE.md`** — como instalar, rodar o exemplo federalismo, tempos medidos
  e como usar `--rapido` / `deck.py` / verificação incremental.
- **`CHANGELOG.md`** — este arquivo.

### `scripts/verificar.py`

- Cache por slide em `verificacao/cache.json`: `hash_slide()` (conteúdo do
  slide + tema + limites + `ajustes_tema` + `secoes` + impressão digital das
  imagens) e `selecionar_remedidos()` (re-mede só alterados + vizinhos
  imediatos; sem `--incremental`, tudo é re-medido).
- Novas flags: `--incremental`, `--sem-folhas`, `--sem-marcas`, `--sem-offline`.
- Teste offline executado 1x por hash de build e guardado no cache.
- `relatorio.json` compacto: detalhe completo só de slides com falha; slides
  OK entram só com resumo (`resumir_slide()`), incluindo `n_avisos` e
  `situacao: ok`. `relatorio.md` continua como antes, gerado a partir do
  resumo. O relatório passa a registrar `remedidos` e `reaproveitados`.
- Reaproveita as capturas dos slides intactos; "quase iguais" recalculado a
  partir da sequência de dhash (inclui slides reaproveitados).
- Erro limpo de uma linha quando o Chromium não consegue iniciar (antes era
  um traceback cru do Playwright).

### `scripts/fazer.py` (reescrito)

- `--rapido` / `--final` (`--final` é o padrão e vence `--rapido` se os dois
  forem passados). `--rapido` pula avaliador visual e PPTX, pula folhas de
  contato, imagens marcadas e o teste offline, e grava
  `revisao/parecer-rascunho.json` (não é aprovação); exporta só PDF com tarja
  RASCUNHO. Fontes, encaixe, contraste e ocupação continuam medidos no estado
  final em 1920x1080 — a captura reduzida (960x540) prevista no plano inicial
  **não** foi implementada, de propósito: medir fontes em meia resolução
  arriscaria falsos positivos/negativos nos pisos, e o ganho de tempo viria de
  pular etapas, não de afrouxar a medição.
- Verificação incremental nas rodadas de correção (completa na primeira vez
  ou quando o cache invalida); a trava continua lendo só verificação completa.
- Telemetria em `dist/tempo.json`: modo, tempo por etapa (construir,
  verificar, exportar), slides re-medidos e reaproveitados, rodadas e total.
- Mensagens de correção citam `scripts/deck.py` com exemplos.
- Falha de exportação não é mais silenciada: se PDF/PPTX falhar, o `fazer.py`
  sai com rc=1 e diz que o HTML está em `dist/` (antes imprimia a falha e
  devolvia rc=0 como "pronto").

### `scripts/construir.py`

- `pre_voo()`: estimativa estática de cabimento por layout (itens, caracteres,
  células de tabela) antes do navegador. Só **avisa** (nunca bloqueia). O
  limite para o layout `referencias` é 2500 caracteres — o slide 19 do
  federalismo (524 caracteres) não gera falso positivo.

### `scripts/imagens.py`

- `buscar --n` com padrão 12 → **6** no modo automático (menos resultados
  para o agente triar).
- `baixar_loc` ganha `--tela-cheia`: o TIFF mestre (até 150 MB) só é baixado
  para imagem de tela cheia; JPEG 1800 px basta para painel/coluna.
- Exemplos de uso em `references/05-imagens-reais.md` atualizados para `--n 6`.

### `SKILL.md`

- Frontmatter: `version: 2.0.0` e nota da v2.0.
- A tabela de 21 layouts saiu do `SKILL.md` e foi para
  `references/04-layouts.md` (nova seção "Escolher o layout"); no `SKILL.md`
  ficou só a regra de decisão de 1 frase + ponteiro.
- Pisos de fonte: tabela canônica só em
  `references/07-legibilidade-e-ocupacao.md`; o `SKILL.md` aponta para ela.
- Regras duras novas de economia de contexto: nunca abrir
  `relatorio.json`/`relatorio.md`/scripts para depurar (usar só a saída curta
  do `fazer.py`); scripts que falham imprimem `arquivo:linha`; usar `deck.py`
  para correções; nunca abrir `sNNN.png` individual — só folhas de contato,
  e só quando flagged.
- `--rapido` e `deck.py` documentados; linhas de `construir`/`verificar`
  atualizadas na tabela de comandos.

### `references/04-layouts.md`

- Nova seção "Escolher o layout" com a tabela de 21 layouts (antes no
  `SKILL.md`). Nenhuma regra de layout mudou.

### `references/05-imagens-reais.md`

- Exemplos de `buscar` atualizados para `--n 6` (padrão novo).

### `README.md`

- Versão 2.0.0, resumo das mudanças, `--rapido`, `deck.py`, verificação
  incremental e `dist/tempo.json`; ponteiros para `CHANGELOG.md` e `TESTE.md`.

## Não feito (fora do escopo seguro desta versão)

- Não foram fundidas/aparadas as duplicações entre `references/01`, `11` e
  `12`: a sobreposição é de instruções de fluxo, e aparar ali arriscaria
  perder regras. Fica para uma revisão manual futura.
- Nenhuma regra de qualidade foi afrouxada para ganhar tempo.

## Limitação conhecida

Os testes de navegador desta versão usaram um navegador falso (Playwright
simulado) porque a instalação do Chromium do Playwright não foi aprovada a
tempo (ver `TESTE.md`, seção 5). O pipeline, o cache, o incremental, o
`--rapido`, o final e a trava foram verificados de ponta a ponta com ele; a
precisão das medições no render real e os tempos absolutos com Chromium
precisam ser confirmados depois de instalar o Chromium.
