# Decisões tomadas durante a execução

Registro das decisões que surgiram depois da aprovação das specs, com o motivo de cada uma.

## Dados

- **`valor_compra` é o total da compra, não o preço por item.** Validado no notebook 00: dentro de cada categoria, o logaritmo do valor tem correlação de 0,38 a 0,74 com o número de itens. Continua sendo uma premissa a confirmar com a empresa.
- **Score acima de 100 foi limitado a 100** (1.833 linhas), em vez de excluído, para não perder compras válidas.
- **Valores extremos foram mantidos** e sinalizados por categoria (Q3 + 3 × IQR). Eles representam 12% da receita; removê-los distorceria o negócio.
- **Valores vazios não foram preenchidos por estimativa.** Dispositivo e resposta à campanha viram "Sem registro", pois a ausência pode ter significado.
- **Anos de comparação: 2021 a 2024.** 2018 a 2020 são de implantação (poucos clientes) e distorcem variações percentuais.

## Análise

- **Hipóteses descartadas também são publicadas** (campanha, sazonalidade forte, clientes que trocam de canal), porque evitam investimento em frentes sem retorno.
- **Comparações "simples" e "controladas".** Onde o perfil do cliente pode explicar a diferença (fidelidade, campanha, desconto), o notebook mostra os dois números. O controlado é o usado nas recomendações.
- **Fim de 2024.** A receita mensal cai 64% entre janeiro e dezembro de 2024, e uma queda parecida já ocorreu em 2022 (−37% do pico ao vale, seguida de recuperação). Foi incluída no Insight 1 com a ressalva de que os últimos meses podem estar incompletos.

## Painel

- **Dois cubos de dados agregados** em vez de um: ano × canal × categoria × classe (filtros completos) e mês × canal × classe (evolução mensal). Ficam bem menores e ambos somam exatamente a receita total (verificado no notebook 04).
- **Privacidade no cubo.** Células com menos de 30 clientes são agrupadas em uma linha "agrupada" por período: 0,9% da receita no cubo anual e 0,7% no mensal. Essas linhas só entram nos totais quando não há filtro de canal, categoria ou classe.
- **Região não é filtro, é tabela fixa** que responde só ao período, pois o estado só está informado em parte das compras (a cobertura é exibida no painel).
- **Clientes ativos** só aparecem sem filtro de canal, categoria ou classe, porque clientes distintos não podem ser somados entre grupos.
- **Evolução mensal** responde a canal e classe; com filtro de categoria, o painel mostra a evolução anual.
- **Arquivos únicos e offline**: o Plotly.js é embutido (cerca de 5 MB cada arquivo), sem dependência de internet.

## Repositório

- A base bruta fica fora do repositório e sem amostra; o caminho é informado pela variável `BASE_CSV`.
- O nome da empresa não aparece em nenhum arquivo. `tests/test_privacidade.py` pode checar isso com a variável `TERMOS_PROIBIDOS`, sem escrever o nome no repositório.
