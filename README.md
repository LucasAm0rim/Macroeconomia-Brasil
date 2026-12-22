# Macroeconomia: Brasil e Goiás (2021–2025)

**A economia de Goiás se afastou da brasileira entre 2021 e 2025?** O projeto responde com dados oficiais do IBGE e do Banco Central: baixa as séries, confere, mede a margem de erro e explica de onde vêm as diferenças.

**[Carta de conjuntura, 2 páginas (PDF)](relatorios/carta_de_conjuntura.pdf)** · **[Análise completa](relatorios/analise.md)** · **[Baixar a planilha](Radar_Macroeconomico_Brasil_Goias_2021_2025.xlsx)** · **[Metodologia e fontes](METODOLOGIA_E_FONTES.md)**

## O que descobri

1. **A renda do trabalho em Goiás alcançou a nacional.** Cresceu 20,8% em termos reais entre as médias de 2021 e 2025, contra 12,8% no país. Era 94% da média brasileira. Hoje as duas empatam dentro da margem de erro.
2. **Três preços explicam a inflação diferente de Goiânia.** Gasolina, energia elétrica e etanol respondem por 82% da variância da diferença mensal. Os acumulados de cinco anos são próximos (31,9% e 33,1%), e as médias não diferem estatisticamente (p-valor de 0,70).
3. **O desemprego menor é real, mas não é novo.** A taxa goiana supera a margem de erro em 19 dos 20 trimestres. Mesmo assim, o estado era o 9º do país em 2021 e terminou em 9º, atrás de Mato Grosso e Mato Grosso do Sul.
4. **O juro real esperado passou de −1,8% para 10,6% ao ano,** descontada da Selic a inflação prevista no boletim Focus.
5. **A atividade cresceu mais em Goiás,** 23,0% contra 17,1% desde 2020. A série goiana é instável, e 2020 é uma base deprimida.

![Três preços explicam a inflação diferente de Goiânia](figuras/itens_inflacao.png)

| | |
|---|---|
| ![Renda do trabalho](figuras/renda.png) | ![Atividade econômica](figuras/atividade.png) |
| ![IPCA em 12 meses](figuras/inflacao.png) | ![Meta Selic e juro real esperado](figuras/juros.png) |

<details>
<summary>Desocupação nos 27 estados</summary>

![Taxa de desocupação por estado](figuras/estados.png)

</details>

A análise é descritiva: séries que se movem juntas não provam relação de causa e efeito.

## Dados

| Indicador | Fonte | Frequência |
|---|---|---|
| IPCA Brasil, mensal e em 12 meses | Banco Central, SGS [433](https://dadosabertos.bcb.gov.br/dataset/433-indice-nacional-de-precos-ao-consumidor-amplo-ipca) e 13522 | Mensal |
| IPCA Goiânia, mensal e em 12 meses | IBGE, SIDRA [7060](https://sidra.ibge.gov.br/tabela/7060) | Mensal |
| Meta Selic | Banco Central, SGS [432](https://dadosabertos.bcb.gov.br/dataset/432-taxa-de-juros---meta-selic-definida-pelo-copom) | Diária |
| IPCA esperado em 12 meses | Banco Central, [Expectativas de Mercado](https://dadosabertos.bcb.gov.br/dataset/expectativas-mercado) | Diária |
| IBC-Br, com e sem ajuste sazonal | Banco Central, SGS 24364 e 24363 | Mensal |
| IBCR-GO, com e sem ajuste sazonal | Banco Central, SGS 25384 e 25383 | Mensal |
| Itens do IPCA: variação e peso | IBGE, SIDRA [7060](https://sidra.ibge.gov.br/tabela/7060) | Mensal |
| Taxa de desocupação e sua precisão, 27 estados | IBGE, SIDRA [6468](https://sidra.ibge.gov.br/tabela/6468) | Trimestral |
| Rendimento médio real do trabalho, 27 estados | IBGE, SIDRA [6472](https://sidra.ibge.gov.br/tabela/6472) | Trimestral |

A data e o endereço de cada consulta ficam em [`dados/brutos/coleta.json`](dados/brutos/coleta.json).

## Conferência da primeira versão

A primeira planilha, de outubro de 2026, listava séries sem validação. Todas foram comparadas com a fonte oficial:

- **IPCA e Selic:** todos os valores conferem.
- **Desocupação:** oito valores foram corrigidos. O maior desvio era de 0,5 p.p., em Goiás no 3º trimestre de 2022.
- **IBC-Br e IBCR-GO:** as diferenças vêm das revisões do Banco Central, e a nova versão usa os dados mais recentes.
- **IPCA de Goiânia:** estava vazio e agora tem os 60 meses.

O resultado completo está em [`relatorios/conferencia.md`](relatorios/conferencia.md). A [planilha original](<Macroeconomia Brasil e Goias 20212025.xlsx>) foi mantida sem alterações.

## Como executar

Requer [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run python -m radar             # refaz tudo com os dados já baixados
uv run python -m radar --coletar   # baixa de novo as séries oficiais antes
uv run python -m radar --carta     # refaz também a carta em PDF (usa o Chrome)
uv run pytest                      # testes
```

A coleta pode mudar os números da atividade econômica, porque o Banco Central revisa essas séries. Depois dela, revise os resultados citados neste README.

As fórmulas da planilha são calculadas quando ela é aberta no Excel ou no LibreOffice.

## Organização

```
radar/
├── series.py        códigos, fontes e período
├── coleta.py        APIs do Banco Central e do IBGE → dados/brutos
├── tratamento.py    bases mensal e trimestral, juro real, variações
├── conferencia.py   planilha original × séries oficiais
├── analise.py       estatísticas, teste de médias e texto da análise
├── explicacoes.py   itens do IPCA, margem de erro e renda por estado
├── graficos.py      figuras
├── carta.py         carta de conjuntura em PDF
└── planilha.py      planilha final, com fórmulas
dados/brutos/        respostas das APIs em CSV, sem alteração
dados/tratados/      bases prontas para uso (Excel, Power BI, Python ou R)
relatorios/          análise e conferência, gerados pelo código
tests/               cálculos, integridade dos dados e planilha
```

## Próximos passos

- Publicar um dashboard em Power BI a partir de `dados/tratados/`.
- Investigar quais setores puxaram a renda em Goiás.
- Incluir o crédito e o emprego formal (Novo Caged).

---

**Autor:** Lucas Souza Amorim · Estudante de Ciências Econômicas, Universidade Federal de Goiás (UFG)
