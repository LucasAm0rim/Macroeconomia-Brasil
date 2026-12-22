# Brasil e Goiás, 2021 a 2025: o que os indicadores mostram

Dados coletados em 21/12/2026. Texto gerado por `python -m radar`; os números vêm de `dados/tratados/`.

## Em resumo

- **Inflação:** Goiânia e Brasil acumularam quase o mesmo (31,9% e 33,1%), mas a inflação mensal de Goiânia oscilou 1,5 vez a do país. Gasolina, energia elétrica e etanol explicam 82% da diferença entre as duas.
- **Juros:** o juro real esperado saiu de −1,8% em fev/2021 para 10,6% no fim de 2025.
- **Atividade:** o indicador de Goiás cresceu 23,0% entre a média de 2020 e a de 2025, contra 17,1% do nacional.
- **Trabalho:** a desocupação em Goiás ficou abaixo da brasileira nos 20 trimestres, em média 1,7 p.p. A diferença supera a margem de erro em 19 deles, mas a posição entre os estados não mudou: 9ª menor taxa no início e no fim.
- **Renda:** o rendimento real do trabalho em Goiás cresceu 20,8% entre as médias de 2021 e 2025, contra 12,8% no país, e alcançou o nacional.

A análise é descritiva. Movimentos simultâneos entre as séries não provam relação de causa e efeito.

## 1. Inflação

![IPCA em 12 meses, Brasil e Goiânia](../figuras/inflacao.png)

O IPCA nacional em 12 meses chegou a 12,13% em abr/2022, e o de Goiânia, a 12,87% em abr/2022. A taxa nacional ficou acima do teto da meta em 40 dos 60 meses.

| Ano | Brasil | Goiânia | Diferença (p.p.) |
|---|---:|---:|---:|
| 2021 | 10,06% | 10,30% | 0,24 |
| 2022 | 5,78% | 4,77% | −1,02 |
| 2023 | 4,62% | 3,83% | −0,79 |
| 2024 | 4,83% | 5,56% | 0,73 |
| 2025 | 4,26% | 4,14% | −0,13 |

**Goiânia tem inflação diferente da nacional?** Na média, não. A diferença mensal média é de −0,015 p.p. (IC de 95%: −0,088 a 0,059; p-valor de 0,70, com erros-padrão de Newey-West). Não há evidência de que Goiânia tenha, em média, inflação diferente da nacional.

### O que faz Goiânia oscilar mais

O que muda é a volatilidade: o desvio-padrão mensal é de 0,63 p.p. em Goiânia e de 0,41 p.p. no Brasil. Parte disso é esperada, porque o índice nacional é uma média de várias áreas e nela os choques locais se compensam. Mas dá para ir além e perguntar de quais preços ela vem.

![Itens que explicam a diferença](../figuras/itens_inflacao.png)

A contribuição de um item para o índice é a sua variação vezes o seu peso no orçamento. A diferença entre as duas inflações é a soma das diferenças de contribuição, e a variância dela pode ser repartida entre os itens. **Três preços respondem por 82% da variância.**

| Item | Peso, Brasil | Peso, Goiânia | Desvio-padrão, Brasil (p.p.) | Desvio-padrão, Goiânia (p.p.) | Parcela da diferença |
|---|---:|---:|---:|---:|---:|
| Gasolina | 5,4% | 6,9% | 3,9 | 5,1 | 43% |
| Energia elétrica | 4,2% | 3,9% | 4,4 | 6,1 | 26% |
| Etanol | 0,7% | 1,4% | 4,7 | 6,6 | 12% |

Dois mecanismos se somam. O goianiense gasta uma parte maior do orçamento com combustíveis, e os três preços oscilam mais em Goiânia. Sem eles, o desvio-padrão mensal seria de 0,39 p.p. em Goiânia e de 0,32 p.p. no Brasil, e a razão entre os dois cairia de 1,5 para 1,2.

**O que isso muda na leitura:** quando a inflação de Goiânia se descola da nacional num mês, o primeiro lugar a olhar é o posto de combustível e a conta de luz, e não uma pressão geral de preços.

## 2. Política monetária

![Meta Selic e juro real esperado](../figuras/juros.png)

A meta Selic foi de 2,00% para 15,00% ao ano. O juro nominal diz pouco sozinho, então o projeto calcula duas versões do juro real pela equação de Fisher:

- **Esperado (ex-ante):** desconta a mediana do Focus para o IPCA dos 12 meses seguintes. É a medida mais próxima da decisão de consumir ou investir. Em dez/2025: 10,6%.
- **Passado (ex-post):** desconta o IPCA dos 12 meses anteriores. Em dez/2025: 10,3%.

As duas medidas divergem mais quando a inflação muda rápido. Em jul/2021, o juro ex-post era de −4,3%, e o ex-ante, de −0,2%.

## 3. Atividade econômica

![IBC-Br e IBCR-GO](../figuras/atividade.png)

| Ano | Brasil (IBC-Br) | Goiás (IBCR-GO) |
|---|---:|---:|
| 2021 | 4,4% | 3,3% |
| 2022 | 2,9% | 4,0% |
| 2023 | 2,7% | 6,6% |
| 2024 | 3,8% | 2,9% |
| 2025 | 2,4% | 4,4% |

Crescimento da média anual dos índices sem ajuste sazonal. A base de 2020 foi deprimida pela pandemia, o que infla o resultado de 2021 e o acumulado.

A série goiana é bem mais instável: mesmo com ajuste sazonal, sua variação mensal tem desvio-padrão de 2,8 p.p., contra 0,9 p.p. da nacional. Por isso, o gráfico usa média móvel, e uma variação mensal isolada do IBCR-GO deve ser lida com cautela.

## 4. Mercado de trabalho

![Taxa de desocupação](../figuras/desocupacao.png)

Do 1º trimestre de 2021 ao 4º de 2025, a taxa caiu de 14,9% para 5,1% no Brasil e de 14,0% para 3,9% em Goiás. A distância entre as duas foi de 0,9 a 2,6 p.p. e terminou em 1,2 p.p.

**A vantagem de Goiás é real ou ruído da amostra?** É real. O IBGE publica a precisão da pesquisa em cada estado, e com ela se calcula a margem de erro. A taxa goiana é menor que a nacional com 95% de confiança em 19 dos 20 trimestres. A exceção é o 1º trimestre de 2021.

**Goiás melhorou mais que os outros estados?** Não. Tinha a 9ª menor taxa entre as 27 unidades da federação no início e terminou na 9ª. A queda acompanhou a do país. Mato Grosso (2,4%) e Mato Grosso do Sul (2,4%), vizinhos e também ligados ao agronegócio, terminaram com taxas menores.

![Desocupação por estado](../figuras/estados.png)

A taxa tem padrão sazonal e costuma subir no 1º trimestre. Comparações devem ser feitas com o mesmo trimestre do ano anterior. 

## 5. Renda do trabalho

![Rendimento médio real](../figuras/renda.png)

Aqui Goiás se destaca. O rendimento médio real habitual, somados todos os trabalhos, equivalia a 94% do nacional em 2021 e a 101% em 2025. O crescimento de 20,8% foi o 5º maior entre as 27 unidades da federação, contra 12,8% no país.

A aproximação ocorreu até 2023. Desde então, as duas rendas andam juntas, e a diferença entre elas é menor que a margem de erro. Por isso, o correto é dizer que Goiás alcançou a média nacional, e não que a ultrapassou.

## Limites

- O IPCA de Goiânia cobre a área de coleta do município, não o estado.
- IBC-Br e IBCR-GO são indicadores do Banco Central e não substituem o PIB do IBGE.
- As séries de atividade são revisadas. Uma nova coleta pode mudar os números da seção 3.
- As margens de erro tratam as amostras de Goiás e do Brasil como independentes, embora uma faça parte da outra. O efeito é pequeno.
- A decomposição da seção 1 mostra de quais preços vem a diferença, e não por que eles subiram.
- O teste da seção 1 usa 60 observações e fala da média do período, não de cada ano.
