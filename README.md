# slides-impecaveis

**Versão 3.0.0** · [Guia de Classic e Studio](references/15-classic-studio.md)

- **Classic** gera HTML, PDF e PowerPoint híbrido com texto editável.
- **Studio** cria HTML offline com cenas personalizadas, SVG e etapas interativas. PDF e PPTX estáticos são opcionais.
- **Legado** preserva as regras de composição de projetos anteriores sem o campo modo.

Peça “Crie uma aula em Classic com PowerPoint editável” ou “Crie uma apresentação Studio em HTML offline e revele o diagrama por etapas”. Para comparar duas composições use [o piloto visual](references/15-classic-studio.md#comparar-antes-de-produzir-em-lote).


> [!TIP]
> ## Não entende nada de programação? [Comece pelo tutorial](#tutorial-para-iniciantes).
> É um passo a passo para instalar a skill e pedir seus primeiros slides, sem abrir o terminal.

> [!WARNING]
> **Apresentação pronta não é sinônimo de apresentação conferida.** Confira nomes, datas, números, imagens e créditos antes de usar. Em órgãos públicos ou empresas, verifique antes as regras de uso de inteligência artificial e o que pode ser compartilhado. Nenhum resultado dispensa a conferência de uma pessoa.

Você entrega um texto, um artigo ou só uma ideia. O agente de IA, usando esta skill, monta uma apresentação em um arquivo HTML que abre no navegador mesmo sem internet e, no Classic, também um PDF e um PPTX.

A skill existe para que o resultado não dependa de o modelo estar "com vontade": as regras de letra grande, imagem com crédito e conferência automática ficam em scripts e no motor do deck, não só nas instruções. Ela funciona em agentes que leem skills e conseguem rodar Python, como Claude Code, Cowork, Codex, OpenCode e Gemini CLI (detalhes em `references/11-portabilidade.md`).

## O que você ganha

| Cuidado | Como aparece na prática |
|---|---|
| **Letra legível de longe** | Nada abaixo de 28 px; corpo a partir de 44 px e título a partir de 64 px numa tela de 1920×1080. Isso é medido no slide renderizado, não "de olho". |
| **Slide aproveitado** | A medição de áreas vazias orienta a revisão. Os limites numéricos antigos valem no legado. |
| **Imagem de verdade** | Fotos vêm de acervos abertos (Library of Congress, Metropolitan Museum, NASA, Internet Archive, Wikimedia Commons), com origem, licença e crédito registrados. Nada de imagem inventada. |
| **Dado com fonte** | Número e afirmação de terceiros aparecem com fonte no slide. |
| **Variedade** | Layouts prontos e composição livre. Repetições podem manter uma comparação alinhada. |
| **Conferência antes de entregar** | Checa fonte, encaixe, contraste e ocupação; pega texto dentro de imagem, obra repetida, título encostado e retrato cortado. |
| **Revisão visual quando há olhos** | Se o modelo enxerga imagens, um avaliador em contexto separado examina a sequência e as capturas. Se não enxerga, o registro diz que não houve revisão visual — e você pode avaliar pelo painel. |
| **Funciona sozinha** | O agente constrói, confere e corrige. Uma reprovação visual exige nova avaliação. |

## O que você recebe

| Arquivo | Para que serve |
|---|---|
| `.html` | A apresentação animada. Abre no navegador, funciona offline e tem atalhos de apresentador. |
| `.pdf` | Para enviar por e-mail, imprimir ou projetar em qualquer lugar. |
| `.pptx` | Para editar no PowerPoint ou no LibreOffice. O texto continua editável. |

## Como pedir

| O que você diz | O que acontece |
|---|---|
| "Faça slides sobre federalismo para uma turma de graduação, 30 minutos" | O agente monta o deck, confere e entrega os três arquivos. |
| "Transforme este texto em slides" (com os slides separados por `&&&`) | O conteúdo que você deu vira o deck. |
| "Quero acompanhar as decisões" | O agente mostra o contrato, o tema e cada slide antes de montar. |
| "É só um rascunho, pode ser rápido" | Entrega HTML e PDF com tarja de RASCUNHO; a conferência completa fica para depois. |

Por padrão o agente segue o **modo automático** do `SKILL.md` e não fica perguntando. Se quiser decidir junto, diga isso no pedido.

## Instalação para quem usa terminal

Sem experiência com terminal? Vá ao [tutorial para iniciantes](#tutorial-para-iniciantes).

```bash
python3 -m pip install -r requirements.txt
python3 -m playwright install chromium
python3 scripts/verificar_ambiente.py
```

Requisitos: Python 3.9 ou superior e o Chromium do Playwright (usado para renderizar e medir os slides). No Windows, use `py` no lugar de `python`. O LibreOffice é opcional; sem ele, a conferência visual fica registrada como não verificada.

Depois coloque a pasta onde o seu agente procura skills. Para distribuir, `python3 scripts/empacotar.py` gera um ZIP sem projetos, capturas e exportações e avisa se passar de 50 MB.

## Primeiro deck (para quem já usa terminal)

```bash
python3 scripts/novo_projeto.py aula --texto aula.docx
python3 scripts/fazer.py aula
```

Para um rascunho rápido, `python3 scripts/fazer.py aula --rapido`: pula o avaliador visual e o PPTX, confere fontes, encaixe, contraste e ocupação e entrega HTML + PDF com tarja RASCUNHO. **Não é aprovação final** — rode `fazer.py` sem `--rapido` para fechar.

## Tutorial para iniciantes

### Primeiro, o que é isso?

- **Agente de IA** é o programa ou site com que você conversa e que também executa tarefas: Claude, ChatGPT, Gemini, Antigravity, Copilot.
- **Skill** (ou "habilidade") é uma pasta com instruções que ensina o agente a fazer um tipo de trabalho do jeito certo. Você instala uma vez e ele passa a usar quando o pedido combina.
- **ZIP** é uma pasta compactada em um arquivo só. Normalmente você **não precisa abri-lo**.
- **HTML** é o arquivo da apresentação: você abre com um duplo clique e navega com as setas, sem precisar de internet.
- **PDF** é a versão para enviar e imprimir. **PPTX** é a versão que você edita no PowerPoint.
- **Terminal** é a janela preta onde se digitam comandos. Você **não precisa dela** para os passos abaixo.

### Passo 1: baixar

Na página do repositório, clique no botão verde **Code** e depois em **Download ZIP**. O arquivo vai para a pasta **Downloads**. Se você recebeu o ZIP `slides-impecaveis-v2.0.0.zip`, pode usar esse diretamente.

<details>
<summary><b>Outro jeito: pelo botão do navegador, sem procurar o ZIP</b></summary>

Você também pode copiar esta frase e colar na conversa com o agente:

> Instale a skill slides-impecaveis a partir de https://github.com/cardososampaio/slides-impecaveis

</details>

### Passo 2: pedir para instalar

Anexe o ZIP na conversa (botão de clipe ou **+**) e escreva:

> Instale a skill que está neste arquivo ZIP. Depois me confirme se ela aparece na minha lista de skills.

Se o agente **não** tiver botão de anexar, cole o endereço do repositório e peça a mesma coisa. Em Claude Code, Codex e OpenCode, outra opção é pedir para colocar a pasta da skill em `~/.claude/skills/`, `~/.agents/skills/` ou `.opencode/skills/` do projeto.

### Passo 3: conferir

Abra uma conversa **nova** e pergunte se a skill `slides-impecaveis` aparece na lista. Depois faça um teste pequeno:

> Use a skill slides-impecaveis e transforme este texto em cinco slides: [cole seu texto aqui]

Se o agente disser que não conseguiu rodar alguma conferência, trate aquele ponto como **não verificado**.

### Na hora de apresentar

| Tecla | O que faz |
|---|---|
| `→` e `←` | Avançar e voltar um slide |
| Número + `Enter` | Ir direto para o slide |
| `F` | Tela cheia |
| `G` | Ver todos os slides de uma vez |
| `P` | Janela do apresentador, com o próximo slide e o cronômetro |
| `B` / `W` | Tela preta / tela branca |
| `I` | Créditos das imagens e dos dados |
| `N` | Notas |
| `?` | Ajuda |

### Deu errado?

| Problema | O que tentar |
|---|---|
| A skill não aparece na lista | Abra uma conversa nova; confira se ela foi instalada na pasta que o agente lê. |
| O agente só leu o ZIP, sem instalar | Repita o pedido dizendo: "instale a skill na pasta de skills e me confirme o caminho do arquivo SKILL.md". |
| Falta Python ou Chromium | Peça ao agente para rodar `python3 scripts/verificar_ambiente.py` e dizer o que falta. |
| O PDF ou o PPTX não saiu | Peça para rodar a conferência completa (`fazer.py` sem `--rapido`); o modo rascunho de propósito não gera PPTX. |
| Nada funciona | Anexe o ZIP e peça: "leia o arquivo SKILL.md deste ZIP e siga as instruções". Não é instalação, mas permite experimentar. |

<details>
<summary><b>Detalhes técnicos (para quem quer mexer nos bastidores)</b></summary>

### O que mudou na v2.0.0

Mesmos portões de qualidade da v1 — fontes, ocupação, contraste, imagens reais e avaliador visual no final — com menos tempo e menos gasto de tokens. A verificação passou a ser incremental, com cache por slide; o `deck.py` mostra e edita um slide por vez; `fazer.py --rapido` gera rascunhos; `construir.py` faz pré-voo estático; cada rodada grava tempos em `dist/tempo.json`. Detalhes arquivo por arquivo em `CHANGELOG.md`.

### Comandos avulsos

```bash
python3 scripts/novo_projeto.py aula --texto aula.docx
python3 scripts/teste_visao.py aula
python3 scripts/fazer.py aula
python3 scripts/fazer.py aula --rapido
python3 scripts/deck.py aula slide 12
python3 scripts/deck.py aula set 12 --campo titulo --valor "Nova afirmação"
python3 scripts/construir.py aula
python3 scripts/verificar.py aula
python3 scripts/amostra_temas.py
python3 scripts/revisao.py aula
python3 scripts/trava.py aula
python3 scripts/exportar_pdf.py aula
python3 scripts/exportar_pptx.py aula --conferir
python3 scripts/converter_html.py deck.html --saida convertido/
python3 scripts/instalar_fontes.py
```

`deck.py` evita ler o deck inteiro: mostra só o slide pedido e aplica edições por campo ou por um JSON parcial. Nas rodadas de correção, `fazer.py` re-mede só os slides alterados e os vizinhos imediatos, reaproveitando as capturas dos demais (`verificacao/cache.json`). A verificação completa roda na primeira vez ou quando o cache invalida.

### Estrutura do repositório

```
SKILL.md                 instruções para o agente (comece aqui)
AGENTS.md                ponte para agentes que não leem SKILL.md
references/              um arquivo por assunto (fluxo, texto, direção de arte, layouts, imagens, ...)
agents/                  avaliador humano (bloqueante), diretor de arte e revisor de texto
scripts/                 construir, verificar, revisar, travar, exportar, imagens, auditar, converter
templates/runtime/       motor do deck (sk.css, temas.css, sk.js)
templates/projeto-modelo deck.json vazio
assets/fontes            fontes livres embutidas no HTML (woff2) e licenças
assets/fontes-ttf        as mesmas fontes para instalar e usar no PowerPoint
exemplos/                deck de exemplo, catálogo de layouts e referências comentadas
```

### Exemplos e verificação

`exemplos/federalismo/` é um deck completo de 19 slides com imagens de acervo. `exemplos/catalogo-layouts/` mostra os 21 layouts; `exemplos/README.md` traz folhas de contato e o que copiar ou evitar. Os exemplos vêm sem HTML, folhas, aprovação registrada, PDF e PPTX para o pacote ficar leve: `python3 scripts/fazer.py exemplos/federalismo` constrói, aprova e exporta.

Em 3 de dezembro de 2026, com Chromium real, o teste no federalismo registrou 32,6 s no modo rápido, 39,4 s no modo final e 6,7 s na verificação incremental depois de editar um slide (3 re-medidos, 16 reaproveitados). Os tempos com navegador falso valem só como teste de pipeline. Detalhes e comandos em `TESTE.md`.

### Licença

MIT. Procedência de fontes e imagens em `LICENSE-NOTES.md`.

</details>
