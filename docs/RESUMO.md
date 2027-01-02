# Resumo: retail-sales-eda

**Pergunta.** Onde estão as oportunidades de crescimento e de melhoria nas vendas de uma rede de varejo?

**Dados.** 1,8 milhão de compras de 100 mil clientes (2018 a 2024). Dados reais, agregados; a base bruta e o nome da empresa não estão no repositório.

**Método, em três linhas.**
1. Olhar a base e limpá-la com regras escritas (duplicatas, zeros, valores impossíveis).
2. Explorar por tempo, canal, campanha, fidelidade e portfólio.
3. Aprofundar comparando clientes parecidos, para não confundir associação com causa, e transformar em 5 insights com ação.

**Resultado.**
- A receita cresceu porque entraram mais clientes, não porque cada um comprou mais: cada cliente compra 45% menos vezes e 40% dos ativos em 2022 não voltaram em 2023.
- O app ganhou espaço (22% para 31% da receita).
- As campanhas atuais não aumentam o valor da compra.
- O programa de fidelidade parece elevar o ticket em 67%, mas só 16% se mantêm ao comparar clientes parecidos.

**Limites.** Só associações, sem custo ou margem; os últimos meses de 2024 podem estar incompletos.

**O que você aprende aqui.** Limpar dados com regras documentadas, explorar com método e escrever conclusões que um executivo entende.

**Leia primeiro:** `reports/apresentacao.html`, depois os notebooks 00 a 04.
