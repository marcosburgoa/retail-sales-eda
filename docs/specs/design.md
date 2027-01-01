# Design — retail-sales-eda

> Status: **RASCUNHO para aprovação**. Depende de `requirements.md` (aprovado). Próximo: `tasks.md`.
> Os números abaixo vêm de uma exploração inicial (após remover duplicatas exatas) e servem para orientar o design. Os valores finais são calculados pelo pipeline.

## 1. O que a exploração inicial revelou

| Achado | Implicação no design |
|---|---|
| A base é UTF-8 válido. | Ler com `encoding="utf-8"` e validar os rótulos. |
| 2018 e 2019 são anos de implantação: 548 e 5.057 clientes ativos, contra 74 mil em 2024. | Comparar anos completos só de 2021 em diante. Olhar 2018–2020 como "crescimento da base", separado do desempenho. Sempre mostrar receita **e** clientes ativos para não confundir crescimento de base com crescimento de vendas. |
| Receita anual: R$ 48,8 mi (2021), 52,5 mi (2022), 74,2 mi (2023), 79,1 mi (2024). O ticket médio sobe de R$ 147 (2022) para R$ 197 (2023) e cai para R$ 170 (2024). | Decompor a variação de receita em **clientes ativos × compras por cliente × ticket** e investigar o salto de 2023 (suspeita: mudança de mix de categorias). |
| Sazonalidade mensal é fraca (mês mais forte ~R$ 24,7 mi, mais fraco ~R$ 20,8 mi em fevereiro, que tem menos dias). | Normalizar por dias do mês. Se a sazonalidade continuar fraca, o insight honesto é "a demanda é estável ao longo do ano", e não forçamos uma sazonalidade que não existe. |
| Loja física caiu de 44% (2021) para 34–36% (2023–24) da receita; o app subiu de 22% para 31–34%. | Candidato forte a insight: migração para o digital. |
| Eletrônicos respondem pela maior receita (R$ 45,5 mi, ticket R$ 509); alimentos têm ticket baixo (R$ 42–90). | Analisar receita e volume **separados**: categorias de alto ticket e de alta frequência pedem estratégias diferentes. |
| Clientes do programa de fidelidade têm ticket de R$ 203 contra R$ 121 dos demais. | Candidato a insight. Cuidado: pode refletir o perfil do cliente e não o efeito do programa. Controlar por classe e categoria. |
| Quem respondeu "Sim" à campanha tem ticket de R$ 166 e quem respondeu "Não", R$ 162. Quem não tem registro (22%) tem R$ 129. | A resposta à campanha quase não muda o ticket: candidato a insight sobre eficácia de marketing. |
| Ticket cai conforme o desconto sobe (R$ 362 com até 5%; R$ 70 acima de 20%). | Provavelmente efeito de mix de categoria e classe (produtos baratos têm mais desconto), não prova de que desconto reduz o ticket. Só concluir depois de controlar por categoria. |
| Os 10% de clientes que mais compram respondem por 35% da receita. | Concentração moderada. Olhar também por classe socioeconômica (A e B1 têm ticket de R$ 693 e R$ 411). |
| 20% das compras acontecem fora do canal preferido do cliente. | Candidato a insight sobre experiência e oferta omnichannel. |

## 2. Regras de limpeza (definitivas)

Cada regra grava uma linha em `docs/data_quality_log.md` (regra, coluna, linhas afetadas, decisão).

| ID | Regra | Decisão |
|---|---|---|
| Q1 | 5.436 duplicatas exatas | Remover. |
| Q2 | `idade` = 0 (~2.200 linhas) | Converter para nulo. Análises por faixa etária ignoram essas linhas. |
| Q3 | `score_fidelidade` > 100 (~1.800 linhas) | Limitar a 100 (o valor indica cliente de topo, não erro de cliente). |
| Q4 | `satisfacao_cliente` > 10 (~900 linhas) | Converter para nulo. |
| Q5 | `valor_compra` = 0 (~900 linhas) | Excluir das métricas de receita e ticket; contar em separado no log. |
| Q6 | `valor_compra` extremo | Não excluir. Marcar `outlier_valor` quando acima de Q3 + 3×IQR **dentro da categoria** (eletrônicos naturalmente têm valores altos). Mostrar receita total com e sem outliers no notebook. |
| Q7 | Nulos | Não imputar. Cada análise exibe o percentual de cobertura. Em `dispositivo_utilizado` e `resposta_campanha_marketing`, manter a categoria "Sem registro" como grupo próprio. |
| Q8 | Datas | Converter para `datetime`. Criar `ano`, `mes`, `trimestre`, `semana`, `dia_da_semana`. |

`valor_compra` será tratado como **valor total da compra**, a hipótese mais provável (existe `n_itens_por_compra` separado). Isso fica documentado como premissa; se for falsa, o ticket médio muda.

## 3. Arquitetura

Os **notebooks são o lugar onde o trabalho acontece**: cada tratamento e cada análise tem o código visível e explicado. Os notebooks passam o resultado adiante gravando arquivos intermediários; `src/` só contém o que serve à geração dos entregáveis finais.

```
data/raw/*.csv
   │
   ▼
00_perfil_da_base.ipynb        → lê o CSV em UTF-8, perfil de tipos, nulos, faixas de valores
   ▼
01_tratamento_e_limpeza.ipynb  → aplica Q1–Q8, escreve docs/data_quality_log.md
   │                             remove nome, anonimiza id  →  data/processed/compras.parquet
   ▼
02_exploracao.ipynb            → evolução, canais, categorias, perfil dos clientes (RF-4 a RF-11, visão descritiva)
   ▼
03_analises_aprofundadas.ipynb → decomposição da receita, controle por categoria/classe, Pareto, testes das hipóteses I1–I8
   ▼
04_insights_e_recomendacoes.ipynb → insights finais, matriz impacto × facilidade
   │                                grava reports/data/cubo.json, insights.json e gráficos
   ▼
src/build_dashboard.py  ──► reports/dashboard.html
src/build_slides.py     ──► reports/apresentacao.html
```

| Item | Responsabilidade |
|---|---|
| `notebooks/00` a `04` | Todo o desenvolvimento, com código visível, texto explicativo e resultados. Executados e salvos com as saídas. Cada um lê o arquivo gerado pelo anterior. |
| `src/utils.py` | Apenas o que é compartilhado: regra de supressão de grupos com menos de 30 clientes e tema de cores dos gráficos. |
| `src/build_dashboard.py` | Gera o HTML do dashboard a partir de `reports/data/cubo.json`. |
| `src/build_slides.py` | Gera a apresentação HTML a partir de `insights.json` e dos gráficos salvos. |
| `main.py` | Executa os 5 notebooks em ordem (`nbconvert --execute`) e depois os dois geradores. Um comando para reproduzir tudo. |

**Convenções dos notebooks**
- Cada notebook começa com: objetivo, entrada (arquivo lido), saída (arquivo gerado) e requisitos atendidos (ex.: RF-4).
- Cada seção segue o padrão: **pergunta → código → resultado → o que concluímos** (em linguagem simples).
- Hipóteses que não se confirmam ficam no notebook, marcadas como "descartada", com o motivo.
- Antes de salvar as saídas, uma célula de verificação garante que nenhuma coluna de nome, id original ou nome de empresa aparece no que foi impresso ou gravado.

**Decisões técnicas**
- **Processamento:** pandas, com Parquet como formato intermediário (leitura rápida; `pyarrow` nas dependências). 1,8 milhão de linhas cabem na memória de um notebook comum.
- **Gráficos:** Plotly, exportando HTML. O mesmo gráfico serve ao notebook, ao dashboard e à apresentação. Plotly.js vai embutido no arquivo para funcionar offline (o arquivo fica com ~4–5 MB a mais).
- **Dashboard:** uma única página HTML com JavaScript próprio. Embute um cubo de dados agregado em JSON (mês × canal × categoria × estado × classe, com receita, compras e clientes) e recalcula os gráficos nos filtros do navegador. O cubo tem dezenas de milhares de linhas, não milhões, e não contém dado individual.
- **Clientes ativos nos filtros:** clientes distintos não se somam entre linhas. O cubo guarda clientes distintos por combinação e o dashboard só mostra "clientes ativos" quando o nível de agregação permite; caso contrário, oculta a métrica em vez de exibir um número errado.
- **Apresentação:** HTML simples em seções de tela cheia (navegação por setas), ~10 slides, gráficos Plotly estáticos embutidos.
- **Reprodução:** `requirements.txt` com versões fixadas (inclui `jupyter` e `nbconvert`); `main.py` executa os notebooks e gera os dois HTMLs.

## 4. Plano dos insights

Meta: pelo menos 5 insights com número, motivo, ação e limitação. As hipóteses abaixo vêm da exploração inicial e cada uma **só vira insight se a análise aprofundada confirmar**; se uma cair, é registrada como "hipótese descartada" no notebook.

| # | Hipótese | Análise que decide | Ação candidata |
|---|---|---|---|
| I1 | O crescimento de 2021–2024 veio mais de **novos clientes** do que de clientes comprando mais. | Decomposição da receita: clientes ativos × compras por cliente × ticket. | Se for base de clientes, priorizar retenção e frequência; se for ticket, priorizar mix. |
| I2 | O **digital (app)** está tirando participação da loja física. | Participação por canal e ano; ticket e satisfação por canal. | Reforçar o app (oferta e logística); revisar o papel da loja física. |
| I3 | **Eletrônicos** sustentam a receita, enquanto alimentos sustentam a frequência. | Curva ABC por categoria; receita vs. número de compras vs. ticket. | Estratégias separadas: cross-sell a partir de alimentos, margem e estoque em eletrônicos. |
| I4 | O **programa de fidelidade** está associado a ticket bem maior. | Ticket e frequência dentro de cada classe e categoria, para separar efeito do programa de perfil do cliente. | Se o efeito resistir ao controle, ampliar adesão; senão, repensar os benefícios. |
| I5 | As **campanhas** não aumentam o ticket de quem responde. | Ticket de quem respondeu Sim vs. Não, por classe e categoria; efeito do desconto já controlado por categoria. | Redirecionar verba de campanha e calibrar o desconto. |
| I6 | **Concentração de receita** em poucos clientes e classes (A/B1). | Curva de Pareto de clientes e receita por classe. | Programa de relacionamento para o topo; plano de ativação para o restante. |
| I7 | Parte das compras acontece **fora do canal preferido** (20%). | Cruzamento canal de compra × canal preferido; satisfação desses clientes. | Oferta omnichannel; investigar por que migram. |
| I8 | **Sazonalidade** é fraca. | Receita por dia normalizada; semana do mês; datas comemorativas. | Evitar promoções de calendário sem evidência; focar em ações contínuas. |

Os 5 insights finais serão escolhidos pela **matriz impacto × facilidade** (RF-13). Os demais viram "achados complementares".

## 5. Estrutura do dashboard e da apresentação

**Dashboard (uma página, 4 abas):**
1. *Visão geral:* receita, compras, clientes ativos, ticket, evolução mensal.
2. *Canais e categorias:* participação, ticket, ranking.
3. *Clientes:* classe, faixa etária, fidelidade, concentração.
4. *Insights:* os 5 insights e recomendações, com link para o gráfico de apoio.

Filtros fixos no topo: período, canal, categoria, estado, classe. Textos e rótulos em português simples.

**Apresentação (~10 slides):** 1) o problema; 2) a base em uma página; 3) a saúde do negócio; 4–8) um insight por slide (achado → por que importa → ação); 9) priorização das ações; 10) próximos passos e limitações.

## 6. Privacidade na prática
- O notebook `01` descarta `nome_cliente` logo após a carga (antes de qualquer saída) e anonimiza `id_cliente`. O notebook `00` nunca imprime linhas brutas nem valores de `nome_cliente`, só contagens e estatísticas.
- Nenhum arquivo em `reports/` nem saída de notebook contém linha individual, nome de empresa, nome de cliente ou cidade de loja específica.
- `src/utils.py` suprime grupos com menos de 30 clientes, e os notebooks usam essa função em toda tabela que vai para publicação.
- `.gitignore` bloqueia `data/`, `*.csv`, `*.parquet`.
- Teste automático verifica que `reports/` não contém os termos proibidos (nomes de clientes de uma lista de amostra local e o nome da empresa, fornecido por você via variável de ambiente e nunca escrito no repositório).

## 7. Riscos e mitigações
| Risco | Mitigação |
|---|---|
| Crescimento da base de clientes é confundido com melhora de desempenho. | Sempre exibir clientes ativos; decomposição I1; comparações só entre anos completos e maduros. |
| Correlação lida como causa (fidelidade, desconto, campanha). | Controlar por categoria e classe; escrever "associado a", nunca "causa"; limitação em cada insight. |
| `valor_compra` por item em vez de total. | Premissa documentada; validar com `n_itens_por_compra`. |
| Arquivo HTML grande demais. | Cubo agregado e limite de ~25 MB (RNF-4), com verificação no `main.py`. |
| Dashboard com número incorreto ao filtrar clientes distintos. | Ver regra de "clientes ativos" na seção 3. |
