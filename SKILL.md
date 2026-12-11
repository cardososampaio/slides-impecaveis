---
name: slides-impecaveis
version: 3.0.0
description: Cria apresentações, slides, aulas, palestras, bancas e keynotes offline em HTML 16x9. Classic gera também PDF e PowerPoint híbrido com texto editável. Studio permite cenas HTML e SVG personalizadas, animações por etapas e controles. Inclui piloto visual comparativo, fontes e imagens verificáveis, revisão e exportação opcional.
---

# slides-impecaveis

Use Classic para aulas, pesquisa e entregas editáveis. Escolha Studio para pedidos de HTML autônomo, animação narrativa ou interação. Respeite o formato solicitado. Leia `references/15-classic-studio.md` para o piloto, estados, formatos, preferências e exemplos. Este guia substitui recomendações antigas de ocupação, contagem de layouts e aprovação após correção nos modos novos.

> Diretiva do autor. "use sua capacidade máxima de criação, deixando o HTML no mais alto nível de apresentacao possivel, como movimentos, artes, desing e animações perfeitas dentro do tema. Busque somente informacoes reais, imagens e tudo que for pertinente para uma apresentacao impecável"

Ambição visual máxima e nada inventado. As regras abaixo fazem as duas coisas conviverem.

## Regras inegociáveis

1. **Fontes grandes.** No palco de 1920x1080, nada abaixo de 28 px, corpo a partir de 44 px, título a partir de 64 px. Tabela canônica dos pisos em `references/07-legibilidade-e-ocupacao.md`. O motor ajusta sem descer do piso. Se não couber, corte texto ou divida o slide.
2. **Espaço.** Use margens e áreas livres para organizar o olhar. Confira se o vazio é deliberado e se nenhum objeto sumiu. Os tetos de 33% e 16% só bloqueiam no legado.
3. **Só informação real.** Número e afirmação de terceiros com `fonte` no slide. Imagem com origem, licença e crédito no `.webp.json`. Nada de dado, citação, autor, lei, data ou imagem inventados.
4. **Imagem pertinente ou nenhuma.** Foto só quando o slide fala de algo concreto (lugar, pessoa, documento, objeto, época). Ideia abstrata (número, risco, custo, método) vira `numero`, gráfico, diagrama ou a arte do tema. Evite repetir a obra. Para continuidade, prefira etapas no mesmo slide.
5. **Sem texto dentro da imagem.** Nada de captura de tela, figura de livro, anúncio, ficha ou diagrama pronto em imagem. Refaça como `grafico`, `diagrama`, `tabela` ou texto. A exceção é o documento que é o próprio assunto (folha de rosto, mapa histórico), marcado `"documento": true`.
6. **Prefira texto em área própria.** Sem legenda e sem linha de fonte na tela, salvo pedido da pessoa. Referência curta entra no texto, como "(Riker, 1964)".
7. **Ritmo.** Preserve grade, escala e posição em comparações e retomadas. Varie a composição quando muda a função do slide. Repetição e contagem de layouts só bloqueiam no legado.
8. **Sem clichês e sem enfeites.** Nada de robô, cérebro, circuito, holograma, lâmpada, "IA" como imagem, foto de banco, rótulo pequeno acima do título, degradê no texto, emoji, número de slide na tela, quique.
9. **Densidade.** Ajuste o número de telas ao tempo e à tarefa. Uma pergunta ou um único gráfico pode ocupar a tela. Evite cortar uma ressalva para caber.
10. **Nunca edite o HTML gerado.** Edite `deck.json` e rode de novo.
11. **Ninguém se aprova.** A aprovação vem das verificações automáticas, de um avaliador com visão comprovada em contexto separado ou da própria pessoa. Diga sempre qual dos três aprovou.

## Modo automático (padrão)

1. **Projeto.** `python3 scripts/novo_projeto.py PROJETO [--modo classic|studio|legado] [--qualidade rapido|profissional|maximo] [--texto ORIGEM] [--verbatim] [--perfil aula|congresso|banca|palestra|gestores]`. Com texto de origem, o script extrai tudo para `texto_origem.json`.
2. **Teste de visão, uma vez.** `python3 scripts/teste_visao.py PROJETO`. Abra a imagem e responda com `--resposta "N PALAVRA"`. Se você não consegue ver imagens, rode `--sem-visao` e não adivinhe. O resultado decide se as imagens serão escolhidas olhando ou pelos metadados e se haverá avaliador visual.
3. **Direção antes do lote.** Defina o contrato e consulte `python3 scripts/direcao.py PROJETO`. Leia `agents/diretor-de-arte.md`. Identifique o que a plateia precisa perceber e qual interpretação errada evitar. Escolha a relação antes do layout. No nível máximo ou em direção inédita, faça duas composições do trecho mais difícil com conteúdo real. Compare com `scripts/direcao.py PROJETO --alternativa PROJETO/alternativa.json --inicio 1`. Examine as capturas, registre a escolha e aplique-a ao deck principal. Se o piloto for inviável, declare a limitação. Preserve temas ou modelos explícitos. Sem preferência, use tema auto.
4. **Imagens.** `python3 scripts/imagens.py buscar loc "objeto concreto"` (também `met`, `nasa`, `ia`, `commons`, `openverse`), depois `baixar` e `tratar --proporcao 16:9`. Com visão, gere a folha com `olhar` e escolha olhando. Sem visão, escolha pelo título e pela descrição do acervo, prefira de 6 a 10 fotos boas a 20 duvidosas, e escreva um `alt` que diga quem ou o que aparece. Retrato de pessoa nunca vai para faixa estreita.
5. **Construção.** Rode `python3 scripts/fazer.py PROJETO`. Para rascunho use `--rapido` e depois `--final`. Studio gera HTML offline sem exigir PowerPoint. Revise os estados em movimento antes da entrega.

| Saída do fazer.py | O que fazer |
|---|---|
| 0, PASSOU | Confira se é rascunho. Entregue os formatos gerados nesta rodada e informe quem revisou, avisos e limitações |
| 1, CORRIJA | Mude só os slides citados, com edições pequenas no `deck.json`, e rode de novo |
| 5, chame o avaliador | Peça nova inspeção independente com `agents/avaliador-humano.md`. Sem avaliador disponível, informe revisão pendente. Não simule aprovação |
| 4, defeitos do avaliador | Corrija e rode novamente. A mudança de versão exige nova revisão |
| 6, limite de rodadas | Pare. Entregue o rascunho e liste à pessoa o que ficou |

O `fazer.py` permite três rodadas com erro (a primeira e duas correções). Examine os avisos de composição antes da entrega.

### Revisão e custo

Use `scripts/deck.py PROJETO slide 12` para consultar um slide e `scripts/deck.py PROJETO set 12 --campo titulo --valor "Texto"` para correções localizadas. No rascunho, priorize as mensagens curtas. Nos demais níveis, abra folhas de contato, relatórios e imagens em tamanho real. Veja todos os quadros finais no nível máximo. No Studio, veja também as transições, a volta, o movimento reduzido e as etapas manuais em `verificacao/estados`. Confira a fidelidade do texto e das fontes de informação. A aprovação técnica não atesta a qualidade estética.

## Modo acompanhado (quando a pessoa quer decidir)

Mesmos scripts, com pausas. A pessoa aprova o contrato e o roteiro, escolhe o tema numa amostra (`amostra_temas.py PROJETO --slides 1,3,7 [--todos]`), olha o painel (`revisao.py PROJETO`) e aprova por `trava.py --registrar --tipo pessoa`. Detalhes em `references/01-fluxo-e-portas.md` e `references/09-avaliador-humano.md`. Em congresso e banca, siga também `references/14-apresentacao-de-pesquisa.md`.

## Escolher o layout de cada slide

Responda em uma frase o que a plateia precisa ver e escolha o layout cuja ideia corresponde a essa frase — a tabela completa está em `references/04-layouts.md`, junto com os campos de cada layout. Exemplo completo em `exemplos/federalismo/deck.json`. Todos os layouts em `exemplos/catalogo-layouts/`. Campo com nome errado é recusado com a sugestão do nome certo.

## Temas, paletas e estilo do texto

Dezessete temas (`tabuleiro`, `gravura`, `editorial`, `noturno`, `datilografo`, `cartografico`, `floresta`, `risografia`, `prancheta`, `porcelana`, `kraft`, `lousa`, `velino`, `revista`, `duna`, `civico`, `ardosia`), descritos em `templates/temas.json` e `references/03-direcao-de-arte.md`. `"paleta"` troca as cores, `"estilo"` reaproveita um estilo salvo e `ajustes_tema` aplica as cores da instituição. `"estilo_texto": {"sem": [":", ";", "—"], "vetadas": ["palavra"]}` faz o construtor recusar pontuação e palavras que a pessoa não usa.

Movimento. `"etapas": true` monta gráfico e diagrama peça a peça e `"intensidade"` (`sobrio`, `padrao`, `vivo`) regula o quanto tudo se mexe (`references/08-movimento.md`).

## O que os scripts conferem sozinhos

| Onde | O quê |
|---|---|
| `construir.py` | campos com nome errado, contrato, imagens sem crédito, mesma obra em mais de dois slides, texto dentro de imagem (OCR com Tesseract, se instalado, ou reconhecimento de telas e figuras), retratos, estilo do texto, limites de cada layout, variação, pré-voo de cabimento (aviso, não bloqueia) |
| `verificar.py` | fontes, vazio, contraste, texto sobreposto ou encostado, retrato em faixa, estado final, enfeites, internet; incremental com cache por slide (`--incremental`, `verificacao/cache.json`) |
| motor | tamanho das fontes, última palavra presa à anterior, foco de retrato no rosto, setas dos diagramas |
| `trava.py` | só libera a versão verificada, com aprovação automática, de avaliador com visão ou da pessoa |

## Comandos

```
python3 scripts/verificar_ambiente.py
python3 scripts/novo_projeto.py PROJETO --texto aula.docx
python3 scripts/teste_visao.py PROJETO
python3 scripts/imagens.py buscar loc "termo"
python3 scripts/imagens.py baixar loc ID --saida PROJETO/assets/brutas
python3 scripts/imagens.py tratar BRUTA.jpg PROJETO/assets/nome.webp --proporcao 16:9
python3 scripts/fazer.py PROJETO
python3 scripts/fazer.py PROJETO --rapido
python3 scripts/deck.py PROJETO slide 12
python3 scripts/deck.py PROJETO set 12 --campo titulo --valor "Nova afirmação"
python3 scripts/empacotar.py
```

Avulsos, para o modo acompanhado ou para depurar. `construir.py`, `verificar.py [--incremental]`, `deck.py`, `amostra_temas.py`, `revisao.py`, `trava.py`, `exportar_pdf.py`, `exportar_pptx.py --dados-nativos --max-mb 20`, `extrair_estilo.py`, `instalar_fontes.py`, `auditar_html.py` e `converter_html.py` (deck HTML feito fora da skill, sem texto editável e sem trava). No Windows, troque `python3` por `py`.

## Agentes auxiliares

- `agents/avaliador-humano.md`. Avaliador visual independente. Registra achados ligados ao hash e reexamina correções.
- `agents/diretor-de-arte.md` orienta o piloto e o acabamento. `agents/revisor-de-texto.md` confere fidelidade.

## Onde ler mais

`references/01-fluxo-e-portas.md` · `02-texto.md` · `03-direcao-de-arte.md` · `04-layouts.md` · `05-imagens-reais.md` · `06-graficos-e-diagramas.md` · `07-legibilidade-e-ocupacao.md` · `08-movimento.md` · `09-avaliador-humano.md` · `10-exportar-pdf-pptx.md` · `11-portabilidade.md` · `12-solucao-de-problemas.md` · `13-licoes-das-skills-anteriores.md` · `14-apresentacao-de-pesquisa.md` · `exemplos/README.md`
