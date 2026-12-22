# Metodologia e fontes

## 1. Escopo

O projeto cobre de janeiro de 2021 a dezembro de 2025. A coleta começa em 2020 para permitir variações sobre o ano anterior. O objetivo é descrever as séries, e não estimar efeitos causais.

## 2. Fontes

| Indicador | Fonte | Série ou tabela | Frequência | Observação |
|---|---|---|---|---|
| IPCA mensal, Brasil | IBGE, via Banco Central | SGS 433 | Mensal | Não é revisado. |
| IPCA em 12 meses, Brasil | IBGE, via Banco Central | SGS 13522 | Mensal | Valor oficial, sem cálculo próprio. |
| IPCA mensal e em 12 meses, Goiânia | IBGE | SIDRA 7060, município 5208707 | Mensal | A série SGS 13255 não trazia dez/2025 na data da coleta. |
| Meta Selic | Banco Central (Copom) | SGS 432 | Diária | É a meta, não a taxa efetiva. |
| IPCA esperado em 12 meses | Banco Central (Focus) | ExpectativasMercadoInflacao12Meses | Diária | Mediana da série suavizada. |
| IBC-Br com e sem ajuste | Banco Central | SGS 24364 e 24363 | Mensal | Revisado a cada divulgação. |
| IBCR-GO com e sem ajuste | Banco Central | SGS 25384 e 25383 | Mensal | Revisado a cada divulgação. |
| Taxa de desocupação | IBGE, PNAD Contínua | SIDRA 6468, variável 4099 | Trimestral | Pessoas de 14 anos ou mais. |
| Itens do IPCA | IBGE | SIDRA 7060, variáveis 63 e 66 | Mensal | Variação e peso, Brasil e Goiânia. |
| Precisão da desocupação | IBGE, PNAD Contínua | SIDRA 6468, variável 4103 | Trimestral | Coeficiente de variação, 27 estados. |
| Rendimento real do trabalho | IBGE, PNAD Contínua | SIDRA 6472, variáveis 5933 e 5941 | Trimestral | Habitual, todos os trabalhos, a preços da última divulgação. |
| Meta de inflação | CMN | Resoluções anuais | Anual | Tolerância de 1,5 p.p. nos cinco anos. |

## 3. Transformações

**Acumulação de taxas.** As taxas são compostas, nunca somadas:

$$\pi_{acum} = \prod_{t}(1 + \pi_t) - 1$$

**Juro real.** Usa a equação de Fisher. A subtração simples superestima o resultado quando a inflação é alta:

$$r = \frac{1 + i}{1 + \pi} - 1$$

- *Ex-ante:* meta Selic do fim do mês, descontada da mediana do Focus para os 12 meses seguintes.
- *Ex-post:* a mesma taxa, descontada do IPCA dos 12 meses anteriores.

**Selic mensal.** Há duas colunas: a meta vigente no último dia do mês e a média dos dias corridos.

**Atividade.** As variações mensais usam os índices com ajuste sazonal. O crescimento anual usa a média anual dos índices sem ajuste.

**Desocupação.** Permanece trimestral. Nenhum valor mensal foi interpolado.

## 4. Teste de diferença entre as inflações

A pergunta é se a inflação mensal média de Goiânia difere da nacional. O teste estima $d_t = \alpha + \varepsilon_t$, em que $d_t$ é a diferença mensal entre Goiânia e Brasil, e verifica se $\alpha = 0$.

A diferença pode ter autocorrelação, o que distorce o erro-padrão comum. Por isso são usados erros de Newey-West com seis defasagens. A conclusão é a mesma com três e com doze defasagens (p-valores de 0,74 e 0,59).

Não rejeitar a igualdade não prova que as médias são iguais. Significa que os 60 meses não trazem evidência de diferença.

## 5. Decomposição da diferença de inflação

A contribuição do item $i$ no mês $t$ é a variação vezes o peso: $c_{it} = w_{it}\pi_{it}$. A diferença entre Goiânia e Brasil é a soma das diferenças de contribuição, $D_t = \sum_i d_{it}$. A parcela do item na variância é:

$$s_i = \frac{\operatorname{cov}(d_i, D)}{\operatorname{var}(D)}, \qquad \sum_i s_i = 1$$

A conta é exata e não supõe um modelo. Os nove grupos reproduzem o IPCA publicado com erro menor que 0,01 p.p. Uma parcela pode ser negativa, quando o item atenua a diferença. O cálculo mostra de quais preços a diferença vem, e não a causa das variações.

## 6. Margem de erro por estado

O IBGE publica o coeficiente de variação (CV) de cada estimativa. O erro-padrão é a taxa vezes o CV. A diferença entre Goiás e Brasil é dividida pela raiz da soma dos quadrados dos dois erros e comparada com 1,96.

As duas amostras não são independentes, porque Goiás faz parte do Brasil. O estado pesa pouco no total, e o efeito é pequeno diante do tamanho das diferenças encontradas.

A renda compara médias anuais, de 2021 e de 2025, para reduzir o ruído e a sazonalidade.

## 7. Controle de qualidade

Os testes automáticos verificam que:

- há 60 meses, 20 trimestres e 1.826 dias de Selic, sem lacunas;
- o IPCA em 12 meses publicado coincide com a composição das taxas mensais, com tolerância de 0,05 p.p.;
- os valores da planilha final são iguais aos das bases tratadas;
- os grupos do IPCA somam o índice oficial, e a decomposição soma 100%;
- as afirmações fixas dos textos e dos títulos dos gráficos continuam verdadeiras.

A comparação com a planilha original está em [`relatorios/conferencia.md`](relatorios/conferencia.md).

## 8. Limitações

- O IPCA de Goiânia cobre a área de coleta do município. Não mede a inflação do estado.
- IBC-Br e IBCR-GO são indicadores de atividade e não substituem o PIB.
- O IBCR-GO oscila muito mesmo com ajuste sazonal. Variações de um único mês dizem pouco.
- A desocupação vem de uma amostra, com margem de erro maior nos estados que no país. A seção 6 mostra o cálculo.
- O juro real esperado usa projeções de analistas de mercado, que podem diferir das expectativas de famílias e empresas.
