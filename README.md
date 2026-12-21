# Macroeconomia: Brasil e Goiás (2021–2025)

Como inflação, juros, atividade e emprego evoluíram no Brasil e em Goiás entre 2021 e 2025. O projeto baixa as séries oficiais do IBGE e do Banco Central, confere os dados e gera a planilha, os gráficos e a análise.

**[Ler a análise](relatorios/analise.md)** · **[Baixar a planilha](Radar_Macroeconomico_Brasil_Goias_2021_2025.xlsx)** · **[Metodologia e fontes](METODOLOGIA_E_FONTES.md)**

## Principais resultados

- **A inflação média de Goiânia não difere da nacional, mas oscila mais.** Os acumulados do período são próximos (31,9% e 33,1%), e o teste com erros-padrão de Newey-West não rejeita a igualdade das médias (p-valor de 0,70). O desvio-padrão mensal, porém, é 1,5 vez o do país.
- **O juro real esperado passou de −1,8% para 10,6% ao ano.** O cálculo desconta da meta Selic a inflação esperada no boletim Focus, pela equação de Fisher.
- **A atividade cresceu mais em Goiás.** Entre as médias de 2020 e 2025, o IBCR-GO subiu 23,0%, e o IBC-Br, 17,1%. A série goiana é bem mais instável, e 2020 é uma base deprimida.
- **A desocupação em Goiás ficou abaixo da nacional nos 20 trimestres**, em média 1,7 p.p.

| | |
|---|---|
| ![IPCA em 12 meses, Brasil e Goiânia](figuras/inflacao.png) | ![Meta Selic e juro real esperado](figuras/juros.png) |
| ![IBC-Br e IBCR-GO](figuras/atividade.png) | ![Taxa de desocupação](figuras/desocupacao.png) |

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
| Taxa de desocupação, Brasil e Goiás | IBGE, SIDRA [6468](https://sidra.ibge.gov.br/tabela/6468) | Trimestral |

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
├── graficos.py      figuras
└── planilha.py      planilha final, com fórmulas
dados/brutos/        respostas das APIs em CSV, sem alteração
dados/tratados/      bases prontas para uso (Excel, Power BI, Python ou R)
relatorios/          análise e conferência, gerados pelo código
tests/               cálculos, integridade dos dados e planilha
```

## Próximos passos

- Publicar um dashboard em Power BI a partir de `dados/tratados/`.
- Comparar Goiás com os outros estados do Centro-Oeste.
- Incluir o crédito e o emprego formal (Novo Caged).

---

**Autor:** Lucas Souza Amorim · Estudante de Ciências Econômicas, Universidade Federal de Goiás (UFG)
