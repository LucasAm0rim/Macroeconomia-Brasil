# Conferência da planilha original

Compara `Macroeconomia Brasil e Goias 20212025.xlsx`, de outubro de 2026, com as séries oficiais baixadas em 21/12/2026. Gerado por `python -m radar`.

| Série | Observações | Divergências | Maior diferença | Situação |
|---|---:|---:|---:|---|
| IPCA Brasil, mensal | 60 | 0 | 0,00 | Confere |
| IPCA Brasil, 12 meses | 60 | 0 | 0,00 | Confere |
| Meta Selic, fim do mês | 60 | 0 | 0,00 | Confere |
| Meta Selic, média do mês | 60 | 0 | 0,00 | Confere |
| IBC-Br com ajuste | 60 | 56 | 0,20 | Série revisada pela fonte |
| IBC-Br sem ajuste | 60 | 45 | 0,09 | Série revisada pela fonte |
| IBCR-GO com ajuste | 60 | 59 | 2,13 | Série revisada pela fonte |
| IBCR-GO sem ajuste | 60 | 22 | 0,14 | Série revisada pela fonte |
| Desocupação Brasil | 20 | 1 | 0,10 | Corrigida |
| Desocupação Goiás | 20 | 7 | 0,50 | Corrigida |

## Como ler

- **IPCA e Selic** não são revisados depois de publicados. Por isso, qualquer diferença seria erro de preenchimento.
- **IBC-Br e IBCR-GO** são revisados pelo Banco Central a cada divulgação, e o ajuste sazonal é recalculado com a série inteira. As diferenças são esperadas e não indicam erro na planilha original.
- **Desocupação** vinha de releases publicados em datas diferentes. As diferenças de 0,1 p.p. são compatíveis com revisões dos pesos da PNAD Contínua. A de 0,5 p.p. em 2022T3 repete o valor de 2022T4 e parece erro de preenchimento. A planilha nova usa uma única extração da tabela 6468.

## Valores de desocupação corrigidos

| Série | Trimestre | Planilha original | SIDRA 6468 |
|---|---|---:|---:|
| Desocupação Brasil | 2021T3 | 12,6% | 12,7% |
| Desocupação Goiás | 2021T1 | 13,9% | 14,0% |
| Desocupação Goiás | 2021T2 | 12,4% | 12,5% |
| Desocupação Goiás | 2021T3 | 10,0% | 10,1% |
| Desocupação Goiás | 2021T4 | 8,7% | 8,8% |
| Desocupação Goiás | 2022T1 | 8,9% | 9,0% |
| Desocupação Goiás | 2022T2 | 6,8% | 6,9% |
| Desocupação Goiás | 2022T3 | 6,7% | 6,2% |
