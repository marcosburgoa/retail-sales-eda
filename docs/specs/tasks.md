# Tarefas — retail-sales-eda

> Status: **RASCUNHO para aprovação**. Base: `requirements.md` e `design.md` (aprovados).
> Leitor: Claude Code no VS Code. Executar **uma tarefa por vez, na ordem**, marcar `[x]` ao concluir e só avançar se a verificação passar.

## Regras para quem executa (valem para todas as tarefas)
1. Ler `requirements.md` e `design.md` antes de começar.
2. **Privacidade:** nunca imprimir linhas brutas nem valores de `nome_cliente`; nunca escrever o nome da empresa em nenhum arquivo; nunca versionar `data/`, `*.csv` ou `*.parquet`.
3. Texto, comentários, títulos de gráficos e commits em **português**. Linguagem simples, pensando no executivo.
4. Todo tratamento e toda análise ficam **visíveis no notebook**. `src/` só recebe o que o design lista.
5. Se um resultado contradizer uma hipótese ou premissa do design, **não forçar a conclusão**: registrar no notebook e em `docs/specs/decisoes.md`.
6. Ao concluir cada tarefa, fazer um commit com mensagem curta (ex.: `feat: notebook 01 limpeza`).

---

## Fase 0 — Preparação

- [ ] **T0.1 Estrutura do repositório.** Criar as pastas e arquivos de `requirements.md` §7, com `README.md` mínimo, `.gitignore` (`data/`, `*.csv`, `*.parquet`, `.venv/`, `__pycache__/`, `.ipynb_checkpoints/`, `.env`) e `data/raw/.gitkeep`.
  *Verificação:* `git status` não lista nenhum CSV; a estrutura confere com a spec.
- [ ] **T0.2 Ambiente.** Criar `requirements.txt` com versões fixadas (pandas, pyarrow, numpy, scipy, statsmodels, plotly, jupyter, nbconvert, ipykernel) e instruções de ambiente virtual no README.
  *Verificação:* `pip install -r requirements.txt` termina sem erro em ambiente limpo e `import plotly, pandas, pyarrow` funciona.
- [ ] **T0.3 Utilitários.** Criar `src/utils.py` com (a) `suprimir_grupos_pequenos(df, coluna_clientes, minimo=30)`, (b) paleta e tema de gráficos acessíveis (RNF-6) e (c) `verificar_privacidade(texto_ou_df)` que falha se achar colunas proibidas (`nome_cliente`, `id_cliente` original) ou termos de uma lista lida da variável de ambiente `TERMOS_PROIBIDOS`.
  *Verificação:* testes curtos em `tests/test_utils.py` passam (grupo de 29 clientes é suprimido; de 30 não).

## Fase 1 — Notebook 00: perfil da base (RF-1, RF-2)

- [ ] **T1.1 Carga.** Ler `data/raw/base_segmentacao_treinamento_v2.csv` com `encoding="utf-8"` e tipos explícitos (categorias para colunas de texto de baixa cardinalidade, `data_compra` como data).
  *Verificação:* 1.817.367 linhas, 23 colunas, uso de memória impresso; rótulos `loja física`, `crédito`, `débito` aparecem com acento correto.
- [ ] **T1.2 Perfil.** Tabela de tipos, percentual de nulos, cardinalidade e faixas (mín., máx., quantis) por coluna. **Sem imprimir linhas brutas.**
  *Verificação:* a tabela de nulos bate com o design (`dispositivo_utilizado` ~44%, `resposta_campanha_marketing` ~22%, `satisfacao_cliente` ~15%, `desconto_medio` ~12%).
- [ ] **T1.3 Problemas conhecidos.** Quantificar: duplicatas exatas, `idade`=0, `score_fidelidade`>100, `satisfacao_cliente`>10, `valor_compra`=0 e extremos por categoria.
  *Verificação:* contagens próximas às do design (5.436; ~2.200; ~1.800; ~900; ~900) e listadas numa tabela-resumo no fim do notebook.
- [ ] **T1.4 Premissa de `valor_compra`.** Testar se `valor_compra` parece total ou por item (relação com `n_itens_por_compra` dentro da mesma categoria). Registrar conclusão e grau de confiança em `docs/specs/decisoes.md`.
  *Verificação:* conclusão escrita em linguagem simples; se for "por item", **parar** e avisar o autor (ticket médio muda).

## Fase 2 — Notebook 01: tratamento e limpeza (RF-3)

- [ ] **T2.1 Privacidade primeiro.** Descartar `nome_cliente`; criar `cliente_anon` (hash com sal vindo de variável de ambiente, ou sequência embaralhada) e descartar `id_cliente`.
  *Verificação:* nenhuma das duas colunas originais existe no DataFrame; célula de verificação passa.
- [ ] **T2.2 Regras Q1 a Q5.** Aplicar duplicatas, `idade`, `score_fidelidade`, `satisfacao_cliente` e `valor_compra`=0, **uma regra por célula**, cada uma registrando linhas antes/depois.
  *Verificação:* contagens do log somam com a diferença entre o total antes e depois.
- [ ] **T2.3 Regra Q6 (outliers).** Marcar `outlier_valor` por IQR dentro da categoria; mostrar receita com e sem outliers.
  *Verificação:* nenhuma linha é removida por outlier; percentual de receita em outliers impresso.
- [ ] **T2.4 Regras Q7 e Q8.** Manter nulos com categoria "Sem registro" onde o design manda; criar `ano`, `mes`, `trimestre`, `semana`, `dia_da_semana`, `dias_no_mes`.
  *Verificação:* nenhuma imputação numérica; todas as datas convertidas.
- [ ] **T2.5 Log e saída.** Gerar `docs/data_quality_log.md` a partir dos registros das células e gravar `data/processed/compras.parquet`.
  *Verificação:* o log lista Q1–Q8 com regra, coluna, linhas afetadas e decisão; o Parquet relido tem as mesmas linhas que o notebook mostra.

## Fase 3 — Notebook 02: exploração (RF-4 a RF-11, visão descritiva)

Em cada análise: mostrar sempre **receita e clientes ativos** juntos, informar a cobertura dos dados (% de linhas preenchidas) e aplicar `suprimir_grupos_pequenos`.

- [ ] **T3.1 Evolução no tempo (RF-4).** Receita, compras, clientes ativos e ticket por mês, trimestre e ano; marcar 2018–2020 como "implantação da base".
  *Verificação:* receita anual bate com o design (2021 ≈ R$ 48,8 mi; 2024 ≈ R$ 79,1 mi), com tolerância pelas exclusões de limpeza.
- [ ] **T3.2 Sazonalidade (RF-5).** Receita por dia normalizada por dias do mês, por semana do mês e por dia da semana; decomposição simples da série de 2021–2024.
  *Verificação:* texto conclui com clareza se há ou não sazonalidade relevante.
- [ ] **T3.3 Canais, categorias, pagamento e região (RF-6).** Participação, ticket e ranking; estados agrupados em regiões.
  *Verificação:* participações somam 100%; gráfico de canais por ano mostra a queda da loja física e a alta do app.
- [ ] **T3.4 Pareto (RF-7).** Curva ABC de categorias e de clientes.
  *Verificação:* percentual de receita dos 10% maiores clientes impresso (esperado ≈ 35%).
- [ ] **T3.5 Perfil dos compradores (RF-8).** Classe socioeconômica, faixa etária, renda e sexo (ignorando `idade` nula).
  *Verificação:* gráficos com título que afirma a conclusão.
- [ ] **T3.6 Fidelidade, desconto, campanha, satisfação (RF-9, RF-10, RF-11 — versão descritiva).** Ticket e frequência por programa, faixa de desconto, resposta à campanha e nota de satisfação; cruzar canal de compra com canal preferido.
  *Verificação:* cada gráfico traz a cobertura dos dados; nenhuma frase usa "causa" sem análise controlada.

## Fase 4 — Notebook 03: análises aprofundadas (testa as hipóteses I1–I8)

- [ ] **T4.1 I1 — Decomposição da receita.** Decompor a variação anual (2021→2022→2023→2024) em clientes ativos × compras por cliente × ticket.
  *Verificação:* a soma das partes reproduz a variação total; explica o salto de ticket de 2023.
- [ ] **T4.2 I2 — Migração de canais.** Participação por canal e ano, ticket e satisfação por canal, com teste estatístico para as diferenças de satisfação.
  *Verificação:* conclusão informa se a diferença é relevante e não só significativa.
- [ ] **T4.3 I3 — Receita vs. frequência por categoria.** Quadrante receita × número de compras × ticket.
  *Verificação:* categorias de alto ticket e de alta frequência identificadas.
- [ ] **T4.4 I4 — Efeito do programa de fidelidade.** Comparar ticket e frequência **dentro** de cada classe e categoria (ou regressão simples com controles).
  *Verificação:* relatar se a diferença de R$ 203 × R$ 121 se mantém depois do controle; texto usa "associado a".
- [ ] **T4.5 I5 — Campanhas e desconto.** Ticket de quem respondeu Sim × Não por classe e categoria; efeito do desconto controlado por categoria.
  *Verificação:* conclusão diz se a campanha muda o ticket e se o desconto tem relação com o ticket dentro da mesma categoria.
- [ ] **T4.6 I6 — Concentração.** Pareto de clientes e receita por classe (A/B1); perfil do topo.
  *Verificação:* tabela com participação de cada classe na receita e na base de clientes.
- [ ] **T4.7 I7 e I8 — Omnichannel e sazonalidade.** Compras fora do canal preferido e satisfação desses clientes; conclusão final sobre sazonalidade.
  *Verificação:* cada hipótese termina marcada como **confirmada** ou **descartada**, com o número que a sustenta.

## Fase 5 — Notebook 04: insights e recomendações (RF-12, RF-13)

- [ ] **T5.1 Insights.** Escolher os ≥ 5 insights entre as hipóteses confirmadas. Para cada um: achado com número, por que importa, ação recomendada, cobertura e limitação.
  *Verificação:* nenhum insight sem número, sem ação ou sem limitação.
- [ ] **T5.2 Priorização.** Matriz impacto × facilidade, com o critério de cada nota explicado em linguagem de negócio.
  *Verificação:* cada insight tem nota e justificativa de uma frase.
- [ ] **T5.3 Arquivos para os entregáveis.** Gravar `reports/data/insights.json`, `reports/data/cubo.json` (mês × canal × categoria × estado × classe, com receita, compras e clientes distintos) e os gráficos principais em `reports/img/`.
  *Verificação:* `cubo.json` sem grupos < 30 clientes; `verificar_privacidade` passa; tamanho < 5 MB.
- [ ] **T5.4 Execução limpa.** Executar os 5 notebooks do zero, em ordem, e salvar com as saídas.
  *Verificação:* nenhum erro; `verificar_privacidade` passa nas saídas de todos.

## Fase 6 — Dashboard e apresentação (RF-15, RF-16)

- [ ] **T6.1 Dashboard.** `src/build_dashboard.py`: HTML único e offline (Plotly.js embutido), 4 abas (visão geral, canais e categorias, clientes, insights), filtros de período, canal, categoria, estado e classe, lendo `cubo.json`. "Clientes ativos" só aparece onde o nível de agregação permite.
  *Verificação:* abre sem internet; cada filtro altera os gráficos; receita total sem filtros bate com o notebook; arquivo < 25 MB.
- [ ] **T6.2 Apresentação.** `src/build_slides.py`: ~10 slides em HTML (problema, base, saúde do negócio, 5 insights, priorização, próximos passos e limitações), navegação por setas, lendo `insights.json`.
  *Verificação:* cada slide de insight tem achado, por que importa e ação; funciona offline; legível em tela de notebook.
- [ ] **T6.3 Conferência visual.** Abrir os dois arquivos no navegador e revisar em tela de notebook e de celular (sem rolagem horizontal, textos legíveis, contraste adequado).
  *Verificação:* capturas de tela salvas em `reports/img/` para o README.

## Fase 7 — Fechamento

- [ ] **T7.1 `main.py`.** Executar notebooks 00–04 (`nbconvert --execute`) e os dois geradores, em ordem, parando no primeiro erro.
  *Verificação:* `python main.py` em ambiente limpo (com o CSV em `data/raw/`) reproduz todos os entregáveis.
- [ ] **T7.2 Teste de privacidade.** `tests/test_privacidade.py` varre `reports/`, `docs/` e os notebooks salvos procurando nomes de cliente de uma amostra local, o nome da empresa (`TERMOS_PROIBIDOS`) e colunas proibidas.
  *Verificação:* teste passa; qualquer termo encontrado faz o teste falhar.
- [ ] **T7.3 README.** Em português: objetivo, contexto sem nome da empresa, como reproduzir (onde colocar o CSV), estrutura, prints do dashboard e da apresentação, resumo dos 5 insights e limitações.
  *Verificação:* um colega consegue reproduzir seguindo só o README.
- [ ] **T7.4 Critérios de aceite.** Conferir os 6 critérios do `requirements.md` §6 um a um e marcar no final deste arquivo.
  *Verificação:* todos marcados com evidência (arquivo ou número).
- [ ] **T7.5 Publicação.** Revisão final do que será enviado (`git ls-files`), sem dados, sem nomes, sem a empresa; `git push` para `github.com/marcosburgoa/retail-sales-eda`.
  *Verificação:* o repositório no GitHub não contém `data/`, `.csv` nem `.parquet`; notebooks aparecem renderizados com saídas.

---

## Decisões em aberto (resolver antes da tarefa indicada)
- **Antes de T1.4:** `valor_compra` é total ou por item? (premissa: total)
- **Antes de T2.2:** confirmar Q3 (limitar `score_fidelidade` a 100) ou preferir tratar como inválido.
- **Antes de T7.5:** o autor confirma que pode publicar resultados agregados deste trabalho.

## Critérios de aceite (marcar na T7.4)
- [ ] ≥ 5 insights, cada um com número, recomendação e limitação.
- [ ] Notebooks rodam do zero sem erro e geram todos os gráficos.
- [ ] `data_quality_log.md` lista cada regra com linhas afetadas.
- [ ] Dashboard abre offline com filtros; apresentação com ~10 slides.
- [ ] Nenhum dado pessoal, nome de empresa ou linha individual em arquivos versionados ou publicados.
- [ ] README mostra os gráficos principais e explica como reproduzir.
