# Classic e Studio

## Decisão de formato

O conteúdo, o palco de 1920 × 1080, as fontes locais, as notas, os créditos e a verificação pertencem aos dois modos. O contrato determina o que a plateia precisa entender. As restrições de edição e distribuição determinam os formatos.

| Campo de deck.json | Valores e comportamento |
|---|---|
| `modo` | `classic` para novos projetos, `studio` para HTML autônomo, `legado` se o campo faltar |
| `qualidade` | `profissional` por padrão, `rapido` para rascunho ou `maximo` com revisão independente obrigatória |
| `formatos` | Lista contendo `html`. Classic e legado incluem também `pdf` e `pptx` por padrão. Studio entrega apenas HTML por padrão |
| `movimento` | `auto` respeita o sistema e `nenhum` desliga o movimento do motor, preservando a progressão manual |
| `direcao` | Indicação textual para o seletor automático. Um nome explícito em `tema` fixa o tema |

Comandos para iniciar projetos independentes. Preencha os contratos e os slides antes de chamar fazer.py.

```sh
python3 scripts/novo_projeto.py aula --modo classic --perfil aula
python3 scripts/novo_projeto.py palestra --modo studio --qualidade maximo
python3 scripts/novo_projeto.py curso --modo studio --formatos html pdf --perfil gestores
python3 scripts/fazer.py aula --rapido
python3 scripts/fazer.py aula --final
```

O PPTX padrão combina fundo renderizado e caixas de texto. A edição de tabelas e gráficos depende de suporte ao tipo e da opção de dados nativos do exportador. Em Studio, teste a saída estática se for pedida. Animações e controles não passam para os arquivos estáticos. Quando o quadro final omitir uma alternativa importante, componha um apêndice com ela. Entregue somente os formatos da execução atual. Arquivos de pedidos passados podem continuar em dist.

## Antes de construir

1. Leia o contrato. Separe o que aparece em tela, a fala e as fontes. Mantenha ressalvas perto do dado. Em modo literal, preserve o original.
2. Nas passagens difíceis, registre no slide `intencao`, `relacao`, `ancora` e, quando necessário, `vazio_intencional`. Esses campos documentam decisões para o revisor. Não dispensam verificações.
3. Escolha uma referência de composição e outra de tratamento de evidência. Use material autorizado. Em `decisoes.md`, registre origem, licença se houver reprodução e quais recursos vai adaptar. Com acesso limitado, recorra ao repertório local. Nunca invente uma referência.
4. Inspecione recortes e defina a área que deve permanecer visível antes de fechar a composição. Não use fotos decorativas para atingir uma cota.
5. Escolha a forma pelo argumento. Compare números na mesma base. Desenhe subdivisões como árvore ou matriz. Mostre mudanças no mesmo trecho de documento. Em procedimentos destaque condições de parada. Preserve as posições dos objetos que continuam no passo seguinte.
6. Defina cores, papéis tipográficos, grade, alinhamentos e o comportamento das transições em `decisoes.md`. Confira o resultado com texto real em tamanho de projeção. Só então conclua a capa e replique a direção.

Para extrair referências próprias, rode `python3 scripts/extrair_estilo.py material.pptx --nome aula`. O JSON de estilo inclui observações sobre caixas normalizadas e fontes explícitas do PPTX. PDF depende de Poppler, HTML local usa propriedades calculadas e imagens dão uma estimativa de contraste por região. A grade 3 × 4 não identifica a família da fonte nem mede intenção. Heranças de mestres e grupos do PowerPoint podem faltar. Escolha o estilo em `estilo` e confira o resultado. Não execute HTML de origem desconhecida.

## Comparar antes de produzir em lote

Execute o piloto em qualidade máxima e em projetos com direção nova. No profissional, reutilize uma direção aprovada quando o problema for equivalente. Se o usuário só pediu uma conversão ou fixou o modelo institucional, preserve o original. A decisão estética é de quem observa as composições. O script prepara evidências e registra a decisão.

Crie um deck alternativo com o mesmo número de slides, mesma pergunta e evidência, usando os arquivos relativos ao projeto principal. Altere o layout ou o HTML no trecho a comparar. O piloto mostra até três cenas consecutivas a partir do número indicado, com A à esquerda e B à direita. Os arquivos gerados são rascunhos e não substituem o deck.

```sh
python3 scripts/direcao.py aula
python3 scripts/direcao.py aula --alternativa aula/alternativa.json --inicio 4
python3 scripts/direcao.py aula --escolha B --motivo "A segunda divisão fica visível e os rótulos permanecem alinhados"
```

Abra `revisao/piloto/comparacao.jpg` e as capturas em resolução real. Antes de ler a intenção, descreva o que entendeu, o primeiro elemento observado e onde hesitou. Compare com o argumento. Descarte omissão de evidências e leituras enganosas. Confira os estados animados no navegador. Em empate prefira manutenção mais simples. Aceite `empate` e `refazer`. Transfira as decisões aprovadas para deck.json, incluindo os campos semânticos. O piloto não aplica a escolha sozinho.

Só acrescente `--confirmada-pela-pessoa` quando a pessoa confirmar a preferência e autorizar que ela seja lembrada. A memória fica em `~/.slides-impecaveis/preferencias.jsonl`. O parâmetro `--memoria DIRETORIO` troca o destino. Cada linha registra a decisão, perfil, data, motivo, temas e layouts. Use motivos sem dados privados. Apague a linha para esquecer uma decisão. O script recupera as cinco últimas do mesmo perfil. O agente as consulta e pode justificar uma exceção. O seletor não aprende silenciosamente.

## Escrever uma cena Studio

Use `layout` igual a `livre` e o campo `html` para HTML, CSS local e SVG. Use classes exclusivas da cena ou estilos inline para não afetar outros slides. Mantenha título e texto no DOM com `data-txt` e `data-role`. Declare imagens no projeto com crédito e alt e use `{{img:nome}}`. Evite scripts arbitrários, dependências remotas, gráficos sem descrição e números intermediários fictícios.

```json
{
  "layout": "livre",
  "titulo": "Quem autoriza o envio?",
  "etapas": true,
  "intencao": "Identificar a condição de parada",
  "relacao": "decisão",
  "ancora": "minuta",
  "html": "<h1 data-txt data-role='titulo' style='font-size:84px'>Quem autoriza o envio?</h1><p data-txt data-role='corpo' style='font-size:56px' data-etapa='01' data-a='sobe'>A minuta está pronta.</p><p data-txt data-role='corpo' style='font-size:56px' data-etapa='02' data-a='sobe'>Aguarde a autorização.</p>",
  "notas": "Simulação didática. Pergunte o que falta antes de avançar."
}
```

Mantenha conteúdo visível no passo zero. Use grupos ordenados como 01 e 02. Peças com a mesma chave entram juntas. `data-morph` liga o mesmo objeto em slides vizinhos. Um botão nativo com `data-passo="1"` salta para o primeiro grupo da cena ativa. Dê um nome inteligível ao botão. Preserve o foco visível e evite atalhos que interfiram em controles. A navegação para frente e para trás continua disponível pelas setas fora dos controles.

A API `SK.estados(i)` conta o início e os grupos. `SK.estado(i, passo)` restaura uma etapa. Ambos começam em zero. Use `SK.final(true)` para desligar a interpolação antes de gerar capturas determinísticas, depois `SK.ir(i)` para voltar ao quadro completo. A verificação de Studio grava etapas manuais em `verificacao/estados` e testa ausência de conteúdo e sobreposições. Os testes completos de fonte, contraste e encaixe incidem sobre o quadro final. Reveja o movimento real separadamente, incluindo interrupção, sentido inverso, toque e navegação sem animação.

## Repertório executável

| Projeto | Função |
|---|---|
| `exemplos/classic-federalismo` | Diagrama convencional para comparar com a nova leitura |
| `exemplos/studio-federalismo` | A divisão do poder aparece em duas esferas e depois em três funções |
| `exemplos/studio-autorizacao` | Minuta fictícia, condição de autorização e parada |

```sh
python3 scripts/direcao.py exemplos/classic-federalismo --alternativa exemplos/studio-federalismo/deck.json
python3 scripts/fazer.py exemplos/studio-federalismo
python3 scripts/fazer.py exemplos/studio-autorizacao
```

## Conferência

Faça uma passagem técnica, uma de leitura e uma de movimento. Teste nomes longos, proporções extremas de imagem, dados ausentes e notas com acentos numa cópia temporária. Não modifique os dados da apresentação final. Se mudar uma cena, reavalie-a com os vizinhos. Um parecer negativo permanece pendente até nova inspeção. A qualidade máxima exige pessoa ou agente independente com visão comprovada. O código de saída 5 significa que a avaliação ainda falta.

A métrica de vazio continua disponível como `tela_ocupada`. O critério de aprovação da política se chama `ocupacao_ok`. A variação continua medida. Nos modos novos a repetição é um alerta. Projetos sem modo preservam o seletor e os limites antigos, com as correções de integridade e revisão.

Testes para desenvolvimento, a partir da raiz do repositório.

```sh
python3 -m unittest discover -s tests -p test_v3.py -v
python3 tests/navegador_v3.py
```

A suíte verifica comportamento e arquivos. Para comparar preferência estética, mostre as opções em ordem alternada a pessoas que não participaram da criação, mantendo texto e tempo constantes. Registre interpretação, preferência e erros separadamente. Não atribua uma nota automática à beleza.
