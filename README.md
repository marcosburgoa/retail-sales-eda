# Análise exploratória de vendas no varejo

Análise de **1,8 milhão de compras** de **100 mil clientes** (jan/2018 a dez/2024) de uma rede de varejo, para responder a uma pergunta de negócio:
**onde estão as oportunidades de crescimento e de melhoria nas vendas?**

O público-alvo é um executivo de negócio, com pouca profundidade em dados. Por isso o projeto entrega conclusões e ações, não modelos de previsão.

> A empresa é real e seu nome não é citado em nenhum lugar do projeto. Todos os resultados publicados são agregados; nenhum cliente é identificado e a base bruta **não** está no repositório.

## Por onde começar

1. Leia [`docs/RESUMO.md`](docs/RESUMO.md): meia página com a pergunta, o método e o resultado.
2. Abra `reports/apresentacao.html` (10 slides) no navegador (não abra no editor de texto).
3. Leia `notebooks/` na ordem 00, 01, 02, 03, 04. Eles são o caminho de aprendizado: mostram o raciocínio passo a passo.
4. Use `reports/dashboard.html` para explorar com filtros.
5. Ficou em dúvida com um termo? Procure em [`docs/GLOSSARIO.md`](docs/GLOSSARIO.md).
6. Só depois, se quiser ver como foi feito por dentro, abra `src/` e `main.py`.

## O que foi entregue

| Entrega | Arquivo | Para quem |
|---|---|---|
| Apresentação (10 slides) | [`reports/apresentacao.html`](reports/apresentacao.html) | Executivos: uma página por insight, com ação recomendada |
| Painel interativo | [`reports/dashboard.html`](reports/dashboard.html) | Exploração com filtros de período, canal, categoria e classe |
| Notebooks (código e raciocínio) | [`notebooks/`](notebooks) | Quem quer ver como cada número foi calculado |
| Log de qualidade dos dados | [`docs/data_quality_log.md`](docs/data_quality_log.md) | Quem quer saber o que foi corrigido na base |
| Especificações do projeto | [`docs/specs/`](docs/specs) | Requisitos, desenho, tarefas e decisões |

Os dois arquivos HTML são independentes e funcionam offline: baixe e abra no navegador.

## Os 5 insights

1. **Retenção.** A receita cresceu 62% entre 2021 e 2024 só porque o número de clientes mais que dobrou (+118%). Cada cliente compra 45% menos vezes, e 40% dos clientes ativos em 2022 não voltaram em 2023. A receita mensal também caiu 64% de janeiro a dezembro de 2024; é preciso confirmar com a empresa se os últimos meses estão completos.
2. **Canais.** O app passou de 22% para 31% da receita, enquanto a loja física caiu de 44% para 36%. O ticket médio do app (R$ 176) é maior que o da loja (R$ 156), e o WhatsApp tem o menor ticket e a menor satisfação.
3. **Campanhas.** As campanhas atuais não aumentam o valor da compra (efeito de −1,4% depois de ajustar pelo perfil do cliente). Além disso, cerca de 1 em cada 5 compras não tem registro de resposta à campanha.
4. **Fidelidade.** O programa parece elevar o ticket em 67%, mas só 16% se mantêm quando comparamos clientes parecidos. A adesão vai de 25% (classe D) a 72% (classe A).
5. **Portfólio e clientes.** Quatro categorias (eletrônicos, roupas, orgânicos e carnes) somam 47% da receita, e 10% dos clientes geram 36%.

Cada insight traz achado, por que importa, ação recomendada, limitação e uma nota de prioridade (impacto × facilidade). Também foram testadas e descartadas hipóteses (por exemplo, sazonalidade forte e clientes que trocam de canal).

## Como os dados foram tratados

A base bruta (1.817.367 linhas) passou por regras de limpeza documentadas e justificadas no notebook 01:

- 5.436 duplicatas removidas; 926 compras de valor zero excluídas;
- idade zero tratada como ausente; notas de satisfação e score fora do intervalo corrigidas;
- valores extremos **mantidos** e sinalizados (representam 12% da receita);
- campos vazios **não** foram preenchidos por estimativa; quando faz sentido, aparecem como "Sem registro".

Resultado: 1.811.005 compras, 100.000 clientes e R$ 282,2 milhões de receita. Nome e identificador do cliente são removidos e substituídos por um código anônimo.

Comparações de desempenho usam 2021 a 2024. Os anos de 2018 a 2020 são de implantação, com poucos clientes.

## Como reproduzir

Requisitos: Python 3.12 ou superior.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:BASE_CSV = "C:/caminho/para/base_segmentacao_treinamento_v2.csv"
python main.py
```

O `main.py` executa os notebooks 00 a 04 em ordem, depois gera `reports/dashboard.html` e `reports/apresentacao.html`. Para e mostra o erro se qualquer etapa falhar.
Sem a base bruta é possível apenas abrir os relatórios já gerados e rodar os testes (`python -m pytest`).

## Estrutura

```
notebooks/   00 perfil da base · 01 tratamento · 02 exploração · 03 análises aprofundadas · 04 insights
src/         utils.py (regras de privacidade e tema) · build_dashboard.py · build_slides.py
reports/     dashboard.html · apresentacao.html · data/ (tabelas agregadas que alimentam os relatórios)
docs/        specs/ (requisitos, design, tarefas, decisões) · data_quality_log.md
tests/       testes das funções e da privacidade
main.py      executa tudo de ponta a ponta
```

## Privacidade

- A base bruta e os arquivos tratados (`data/`, `*.csv`, `*.parquet`) ficam fora do Git.
- Relatórios usam só tabelas agregadas; grupos com menos de 30 clientes são agrupados e não aparecem isolados.
- `tests/test_privacidade.py` verifica colunas de identificação e, opcionalmente, termos proibidos (variável `TERMOS_PROIBIDOS`) em todos os arquivos publicáveis.

## Limitações

- Os resultados mostram associações, não causas ("está associado a", não "causa").
- A análise usa receita; não há dados de margem ou custo por canal.
- Assumiu-se que `valor_compra` é o valor total da compra (validado estatisticamente, a confirmar com a empresa).
- Algumas colunas têm lacunas: dispositivo (44%), resposta à campanha (22%) e satisfação (15%).
- A queda da receita no fim de 2024 pode refletir registro incompleto dos últimos meses.

## Tecnologias

Python, pandas, statsmodels, scipy, Plotly, Jupyter. Painel e apresentação em HTML, CSS e JavaScript puro.
