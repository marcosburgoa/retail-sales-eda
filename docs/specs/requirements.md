# Requisitos — retail-sales-eda

> Status: **APROVADO** (ajustes pós-aprovação: contexto da base e RF-2, ver abaixo). Próximos documentos: `design.md`, `tasks.md`.
> Idioma do repositório: português. Leitor principal das specs: Claude Code no VS Code.

## 1. Contexto e objetivo

Análise exploratória de vendas de uma rede de varejo (19 categorias: alimentos, bebidas, higiene, limpeza, casa, roupas, cosméticos e eletrônicos; eletrônicos é a categoria de maior receita), baseada em trabalho autônomo feito para uma empresa. **O nome da empresa não é citado em nenhum artefato do repositório.**

**Pergunta central:** onde estão as oportunidades de crescimento e de melhoria nas vendas, e que ações recomendamos?

**Fora de escopo:** qualquer modelo preditivo ou previsão de vendas. O projeto vai até insight e recomendação.

## 2. Público

Executivo de negócio, com pouca profundidade técnica em dados.

- Linguagem simples, sem jargão estatístico. Quando um termo técnico for inevitável, explicar em uma frase.
- Cada gráfico tem título que afirma a conclusão (ex.: "O app já responde por 26% das vendas"), não só o nome da métrica.
- Cada insight termina em uma ação recomendada.

## 3. Dados

| Item | Valor |
|---|---|
| Arquivo | `base_segmentacao_treinamento_v2.csv` (fornecido pelo autor) |
| Volume | ~1,82 milhão de linhas (uma linha = uma compra), 23 colunas |
| Clientes | ~100 mil (`id_cliente`) |
| Período | 2018-01-28 a 2024-12-30 |

**Regras de privacidade e de repositório**
- R-DAD-1: a base bruta **nunca** entra no Git (`data/raw/` no `.gitignore`). O arquivo passa de 100 MB e contém dados pessoais.
- R-DAD-2: não há amostra no repositório. O README explica onde colocar o CSV para reproduzir.
- R-DAD-3: `nome_cliente` não é usado em nenhuma análise e não aparece em nenhuma saída. O `id_cliente` também não aparece em saídas publicadas.
- R-DAD-4: tudo que é publicado (gráficos, dashboard, apresentação, tabelas) é agregado. Grupo com menos de 30 clientes não é exibido individualmente.
- R-DAD-5: o nome da empresa, cidades de lojas específicas ou qualquer dado que a identifique ficam fora dos artefatos.

## 4. Requisitos funcionais

### 4.1 Qualidade dos dados
- RF-1: gerar um perfil da base (tipos, nulos, cardinalidade, faixas de valores).
- RF-2: ler o CSV explicitamente como UTF-8 e validar os rótulos de texto na carga. (Verificado: o arquivo é UTF-8 válido; os acentos quebrados só apareciam no terminal.)
- RF-3: tratar os problemas conhecidos por **regras escritas**, cada uma registrada em `docs/data_quality_log.md` com: regra, coluna, quantidade de linhas afetadas, decisão e justificativa.

| Problema observado | Regra inicial proposta (a confirmar no design) |
|---|---|
| 5.436 linhas duplicadas exatas | Remover duplicatas exatas |
| `idade` = 0 | Tratar como ausente |
| `score_fidelidade` > 100 | Limitar a 100 ou marcar como inválido (decidir no design) |
| `satisfacao_cliente` > 10 | Tratar como inválido (escala esperada 0–10) |
| `valor_compra` = 0 ou extremo (até ~R$ 36 mil) | Investigar; manter com sinalização e reportar as métricas com e sem outliers |
| Nulos em `dispositivo_utilizado` (44%), `resposta_campanha_marketing` (22%), `satisfacao_cliente` (15%), `desconto_medio` (12%), `cidade` (9%), `estado` (5%), `renda_mensal` (2%) | Não imputar por padrão; analisar a coluna apenas sobre as linhas preenchidas e informar a cobertura em cada análise |

### 4.2 Análises
- RF-4: evolução de receita, número de compras e ticket médio por mês, trimestre e ano.
- RF-5: tendência e sazonalidade (meses/semanas fortes e fracos, efeito de datas sazonais, se houver).
- RF-6: desempenho por categoria, canal de compra, método de pagamento, estado e região.
- RF-7: curva ABC (Pareto) de categorias e de clientes (concentração da receita).
- RF-8: perfil dos compradores por classe socioeconômica, faixa etária, renda e sexo.
- RF-9: efeito do programa de fidelidade, do desconto e da resposta a campanhas sobre ticket e frequência.
- RF-10: relação entre satisfação e comportamento de compra.
- RF-11: comparação entre `canal_compra` e `canal_preferido` (clientes que compram fora do canal preferido).

### 4.3 Insights e recomendações
- RF-12: entregar **no mínimo 5 insights**. Cada um contém: (a) achado com número, (b) por que importa para o negócio, (c) ação ou estratégia recomendada, (d) cobertura dos dados usada e limitações.
- RF-13: priorizar os insights por impacto potencial e facilidade de execução (matriz simples, explicada em linguagem de negócio).

### 4.4 Entregáveis
- RF-14: **notebooks Jupyter** com todo o desenvolvimento, em sequência numerada e reproduzível do início ao fim: perfil da base, tratamentos e limpeza, explorações, análises aprofundadas, insights e recomendações. O código de cada tratamento e de cada análise fica **visível dentro do notebook**, com texto explicando o raciocínio e o resultado de cada etapa (incluindo hipóteses descartadas).
- RF-15: **dashboard interativo em HTML**, arquivo único, com filtros (período, canal, categoria, estado, classe). Usa tabelas agregadas embutidas, sem depender de servidor e sem a base bruta.
- RF-16: **apresentação em HTML** para executivos: resumo do problema, 5+ insights, recomendações e próximos passos.
- RF-17: **README** em português com objetivo, como reproduzir, estrutura do repositório, prints dos gráficos principais e o resumo dos insights.

## 5. Requisitos não funcionais
- RNF-1: Python com pandas para processamento; gráficos interativos em HTML (biblioteca a decidir no design).
- RNF-2: o processamento da base de 1,8 milhão de linhas roda em um notebook de uso pessoal (ordem de minutos, não horas).
- RNF-3: o projeto roda do zero (`data/raw/` com o CSV → notebook → dashboard e apresentação) sem erro, com as dependências fixadas em `requirements.txt`.
- RNF-4: o dashboard e a apresentação abrem offline em qualquer navegador e funcionam em telas de notebook. Cada arquivo tem menos de ~25 MB.
- RNF-5: os notebooks são a **fonte do desenvolvimento**. Só o que é reaproveitado fora deles (geração do dashboard e da apresentação, regra de mínimo de 30 clientes) fica em `src/`, com nomes claros. Nenhum tratamento ou análise fica escondido em `src/`.
- RNF-5b: os notebooks são entregues **executados**, com saídas e gráficos salvos, para quem abrir no GitHub ver o resultado sem rodar nada. Nenhuma saída contém nome de cliente, de empresa ou linha individual.
- RNF-6: cores e gráficos acessíveis (contraste e legenda legível, sem depender só de cor).

## 6. Critérios de aceite (definição de pronto)
1. Pelo menos 5 insights, cada um com número, recomendação e limitação.
2. O notebook roda do zero sem erro e gera todos os gráficos.
3. O log de qualidade de dados lista cada regra com o total de linhas afetadas.
4. O dashboard HTML abre offline, com filtros funcionando, e a apresentação HTML conta a história em até ~10 slides.
5. Nenhum dado pessoal, nome de empresa ou linha individual aparece em qualquer arquivo versionado ou publicado.
6. O README mostra os gráficos principais e explica como reproduzir.

## 7. Estrutura prevista do repositório
```
retail-sales-eda/
├─ README.md
├─ requirements.txt
├─ .gitignore              # data/raw/, data/processed/
├─ data/raw/               # CSV fornecido (fora do Git)
├─ docs/
│  ├─ specs/               # requirements.md, design.md, tasks.md
│  └─ data_quality_log.md
├─ notebooks/
│  ├─ 00_perfil_da_base.ipynb
│  ├─ 01_tratamento_e_limpeza.ipynb
│  ├─ 02_exploracao.ipynb
│  ├─ 03_analises_aprofundadas.ipynb
│  └─ 04_insights_e_recomendacoes.ipynb
├─ src/                    # geração de dashboard/apresentação e utilitários compartilhados
└─ reports/
   ├─ dashboard.html
   └─ apresentacao.html
```

## 8. Perguntas em aberto (para o design)
- Qual a escala real de `satisfacao_cliente` e `score_fidelidade`? Confirmar com a empresa, se possível.
- `valor_compra` é o total da compra ou por item? Isso muda o ticket médio.
- Confirmar que é permitido publicar resultados agregados desse trabalho autônomo no portfólio.
