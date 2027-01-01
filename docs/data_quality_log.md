# Log de qualidade de dados

Gerado automaticamente pelo notebook `01_tratamento_e_limpeza.ipynb`. Cada linha é uma regra aplicada à base.

- Linhas originais: 1.817.367 | removidas: 6.362 | finais: 1.811.005

| Regra | Coluna | Linhas afetadas | Decisão | Justificativa |
|---|---|---:|---|---|
| Q1 | (todas) | 5.436 | Removidas | Linhas idênticas em todos os campos são cópias do mesmo registro. |
| Q2 | idade | 2.191 | Convertida para nulo | Idade 0 é impossível para um comprador; o restante da compra é válido. |
| Q3 | score_fidelidade | 1.833 | Limitado a 100 | Escala esperada 0–100; excedentes tratados como topo da escala. |
| Q4 | satisfacao_cliente | 897 | Convertida para nulo | Escala esperada 0–10; valor acima disso é inválido. |
| Q5 | valor_compra | 926 | Linhas excluídas | Compra de valor zero não representa venda e distorce ticket médio. |
| Q6 | valor_compra | 43.516 | Marcadas (não removidas) | Limite = Q3 + 3×IQR dentro da categoria; mantidas, mas reportadas com e sem. |
| Q7 | dispositivo_utilizado | 804.548 | Grupo 'Sem registro' | Ausência tem significado próprio; mantém as linhas na análise. |
| Q7 | resposta_campanha_marketing | 395.685 | Grupo 'Sem registro' | Ausência tem significado próprio; mantém as linhas na análise. |
| Q7 | satisfacao_cliente | 272.135 | Mantido nulo (sem imputação) | Análises usam só as linhas preenchidas e informam a cobertura. |
| Q7 | desconto_medio | 217.278 | Mantido nulo (sem imputação) | Análises usam só as linhas preenchidas e informam a cobertura. |
| Q7 | renda_mensal | 37.233 | Mantido nulo (sem imputação) | Análises usam só as linhas preenchidas e informam a cobertura. |
| Q7 | cidade | 160.549 | Mantido nulo (sem imputação) | Análises usam só as linhas preenchidas e informam a cobertura. |
| Q7 | estado | 90.557 | Mantido nulo (sem imputação) | Análises usam só as linhas preenchidas e informam a cobertura. |
| Q7 | idade | 2.190 | Mantido nulo (sem imputação) | Análises usam só as linhas preenchidas e informam a cobertura. |
| Q8 | data_compra / estado | 1.811.005 | Criadas colunas de calendário e região | Facilita análises temporais e regionais; datas todas válidas. |
