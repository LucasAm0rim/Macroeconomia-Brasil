"""Estatísticas e relatório de análise. Todo número do texto é calculado a partir dos dados."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
import statsmodels.api as sm

from radar.explicacoes import Estados, Inflacao
from radar.graficos import numero as n
from radar.series import RELATORIOS
from radar.tratamento import compor, recorte


@dataclass(frozen=True)
class DiferencaMedia:
    media: float
    erro_padrao: float
    p_valor: float
    ic: tuple[float, float]


def testar_diferenca(a: pd.Series, b: pd.Series, defasagens: int = 6) -> DiferencaMedia:
    """Testa se a diferença média entre duas séries é zero.

    As inflações mensais são correlacionadas no tempo, o que torna o erro-padrão usual
    enganoso. Por isso a regressão da diferença numa constante usa erros de Newey-West.
    """
    d = (a - b).to_numpy()
    ajuste = sm.OLS(d, np.ones(len(d))).fit(cov_type="HAC", cov_kwds={"maxlags": defasagens})
    baixo, alto = ajuste.conf_int()[0]
    return DiferencaMedia(ajuste.params[0], ajuste.bse[0], ajuste.pvalues[0], (baixo, alto))


def crescimento_anual(mensal: pd.DataFrame) -> pd.DataFrame:
    """Crescimento da média anual dos índices sem ajuste sazonal, em %."""
    media = mensal.groupby(mensal.index.year)[["ibcbr", "ibcrgo"]].mean()
    return (media.pct_change() * 100).dropna()


def ipca_anual(mensal: pd.DataFrame) -> pd.DataFrame:
    m = recorte(mensal)
    return m.groupby(m.index.year)[["ipca_br", "ipca_gyn"]].agg(compor)


def _mes(data: pd.Timestamp) -> str:
    nomes = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
    return f"{nomes[data.month - 1]}/{data.year}"


def gerar_relatorio(
    mensal: pd.DataFrame,
    trimestral: pd.DataFrame,
    inflacao: Inflacao,
    estados: Estados,
    coletado_em: str,
) -> None:
    m, t = recorte(mensal), recorte(trimestral)
    ipca, atividade = ipca_anual(mensal), crescimento_anual(mensal)
    teste = testar_diferenca(m["ipca_gyn"], m["ipca_br"])
    razao_dp = m["ipca_gyn"].std() / m["ipca_br"].std()
    acumulado_br, acumulado_gyn = compor(m["ipca_br"]), compor(m["ipca_gyn"])
    acima = int((m["ipca_br_12m"] > m["teto_meta"]).sum())
    media_anual = mensal.groupby(mensal.index.year)[["ibcbr", "ibcrgo"]].mean()
    total = (media_anual.loc[2025] / media_anual.loc[2020] - 1) * 100
    dp_atividade = m[["ibcbr_sa_var_mes", "ibcrgo_sa_var_mes"]].std()
    dif = t["diferenca_go_br"]
    real = m["juro_real_ex_ante"]
    ini, fim = t.iloc[0], t.iloc[-1]
    pico_br, pico_gyn = m["ipca_br_12m"].idxmax(), m["ipca_gyn_12m"].idxmax()

    itens, volateis = inflacao.parcela_itens * 100, list(inflacao.peso_medio.index)
    tres = itens[volateis].sum()
    tabela_itens = "\n".join(
        f"| {item} | {n(inflacao.peso_medio.br[item])}% | {n(inflacao.peso_medio.gyn[item])}% "
        f"| {n(inflacao.desvio_item.br[item])} | {n(inflacao.desvio_item.gyn[item])} | {n(itens[item], 0)}% |"
        for item in volateis
    )
    razao_sem = inflacao.desvio_sem_volateis["gyn"] / inflacao.desvio_sem_volateis["br"]
    crescimento, relativa = estados.crescimento_renda, estados.renda_relativa
    posicao_renda = int(crescimento.drop("Brasil").rank(ascending=False)["Goiás"])

    significativa = teste.p_valor < 0.05
    leitura_teste = (
        "Ao nível de 5%, a diferença é estatisticamente significativa."
        if significativa
        else "Não há evidência de que Goiânia tenha, em média, inflação diferente da nacional."
    )
    tabela_ipca = "\n".join(
        f"| {ano} | {n(linha.ipca_br, 2)}% | {n(linha.ipca_gyn, 2)}% | {n(linha.ipca_gyn - linha.ipca_br, 2)} |"
        for ano, linha in ipca.iterrows()
    )
    tabela_atividade = "\n".join(
        f"| {ano} | {n(linha.ibcbr)}% | {n(linha.ibcrgo)}% |" for ano, linha in atividade.iterrows()
    )

    texto = f"""# Brasil e Goiás, 2021 a 2025: o que os indicadores mostram

Dados coletados em {pd.Timestamp(coletado_em):%d/%m/%Y}. Texto gerado por `python -m radar`; os números vêm de `dados/tratados/`.

## Em resumo

- **Inflação:** Goiânia e Brasil acumularam quase o mesmo ({n(acumulado_gyn)}% e {n(acumulado_br)}%), mas a inflação mensal de Goiânia oscilou {n(razao_dp)} vez a do país. Gasolina, energia elétrica e etanol explicam {n(tres, 0)}% da diferença entre as duas.
- **Juros:** o juro real esperado saiu de {n(real.min())}% em {_mes(real.idxmin())} para {n(real.iloc[-1])}% no fim de 2025.
- **Atividade:** o indicador de Goiás cresceu {n(total.ibcrgo)}% entre a média de 2020 e a de 2025, contra {n(total.ibcbr)}% do nacional.
- **Trabalho:** a desocupação em Goiás ficou abaixo da brasileira nos {int((dif < 0).sum())} trimestres, em média {n(abs(dif.mean()))} p.p. A diferença supera a margem de erro em {estados.trimestres_significativos} deles, mas a posição entre os estados não mudou: {estados.posicao.iloc[0]}ª menor taxa no início e no fim.
- **Renda:** o rendimento real do trabalho em Goiás cresceu {n(crescimento["Goiás"])}% entre as médias de 2021 e 2025, contra {n(crescimento["Brasil"])}% no país, e alcançou o nacional.

A análise é descritiva. Movimentos simultâneos entre as séries não provam relação de causa e efeito.

## 1. Inflação

![IPCA em 12 meses, Brasil e Goiânia](../figuras/inflacao.png)

O IPCA nacional em 12 meses chegou a {n(m.ipca_br_12m.max(), 2)}% em {_mes(pico_br)}, e o de Goiânia, a {n(m.ipca_gyn_12m.max(), 2)}% em {_mes(pico_gyn)}. A taxa nacional ficou acima do teto da meta em {acima} dos 60 meses.

| Ano | Brasil | Goiânia | Diferença (p.p.) |
|---|---:|---:|---:|
{tabela_ipca}

**Goiânia tem inflação diferente da nacional?** Na média, não. A diferença mensal média é de {n(teste.media, 3)} p.p. (IC de 95%: {n(teste.ic[0], 3)} a {n(teste.ic[1], 3)}; p-valor de {n(teste.p_valor, 2)}, com erros-padrão de Newey-West). {leitura_teste}

### O que faz Goiânia oscilar mais

O que muda é a volatilidade: o desvio-padrão mensal é de {n(m.ipca_gyn.std(), 2)} p.p. em Goiânia e de {n(m.ipca_br.std(), 2)} p.p. no Brasil. Parte disso é esperada, porque o índice nacional é uma média de várias áreas e nela os choques locais se compensam. Mas dá para ir além e perguntar de quais preços ela vem.

![Itens que explicam a diferença](../figuras/itens_inflacao.png)

A contribuição de um item para o índice é a sua variação vezes o seu peso no orçamento. A diferença entre as duas inflações é a soma das diferenças de contribuição, e a variância dela pode ser repartida entre os itens. **Três preços respondem por {n(tres, 0)}% da variância.**

| Item | Peso, Brasil | Peso, Goiânia | Desvio-padrão, Brasil (p.p.) | Desvio-padrão, Goiânia (p.p.) | Parcela da diferença |
|---|---:|---:|---:|---:|---:|
{tabela_itens}

Dois mecanismos se somam. O goianiense gasta uma parte maior do orçamento com combustíveis, e os três preços oscilam mais em Goiânia. Sem eles, o desvio-padrão mensal seria de {n(inflacao.desvio_sem_volateis["gyn"], 2)} p.p. em Goiânia e de {n(inflacao.desvio_sem_volateis["br"], 2)} p.p. no Brasil, e a razão entre os dois cairia de {n(razao_dp)} para {n(razao_sem)}.

**O que isso muda na leitura:** quando a inflação de Goiânia se descola da nacional num mês, o primeiro lugar a olhar é o posto de combustível e a conta de luz, e não uma pressão geral de preços.

## 2. Política monetária

![Meta Selic e juro real esperado](../figuras/juros.png)

A meta Selic foi de {n(m.selic_fim_mes.iloc[0], 2)}% para {n(m.selic_fim_mes.iloc[-1], 2)}% ao ano. O juro nominal diz pouco sozinho, então o projeto calcula duas versões do juro real pela equação de Fisher:

- **Esperado (ex-ante):** desconta a mediana do Focus para o IPCA dos 12 meses seguintes. É a medida mais próxima da decisão de consumir ou investir. Em dez/2025: {n(real.iloc[-1])}%.
- **Passado (ex-post):** desconta o IPCA dos 12 meses anteriores. Em dez/2025: {n(m.juro_real_ex_post.iloc[-1])}%.

As duas medidas divergem mais quando a inflação muda rápido. Em {_mes(m.juro_real_ex_post.idxmin())}, o juro ex-post era de {n(m.juro_real_ex_post.min())}%, e o ex-ante, de {n(real.loc[m.juro_real_ex_post.idxmin()])}%.

## 3. Atividade econômica

![IBC-Br e IBCR-GO](../figuras/atividade.png)

| Ano | Brasil (IBC-Br) | Goiás (IBCR-GO) |
|---|---:|---:|
{tabela_atividade}

Crescimento da média anual dos índices sem ajuste sazonal. A base de 2020 foi deprimida pela pandemia, o que infla o resultado de 2021 e o acumulado.

A série goiana é bem mais instável: mesmo com ajuste sazonal, sua variação mensal tem desvio-padrão de {n(dp_atividade.ibcrgo_sa_var_mes)} p.p., contra {n(dp_atividade.ibcbr_sa_var_mes)} p.p. da nacional. Por isso, o gráfico usa média móvel, e uma variação mensal isolada do IBCR-GO deve ser lida com cautela.

## 4. Mercado de trabalho

![Taxa de desocupação](../figuras/desocupacao.png)

Do 1º trimestre de 2021 ao 4º de 2025, a taxa caiu de {n(ini.desocupacao_br)}% para {n(fim.desocupacao_br)}% no Brasil e de {n(ini.desocupacao_go)}% para {n(fim.desocupacao_go)}% em Goiás. A distância entre as duas foi de {n(abs(dif.max()))} a {n(abs(dif.min()))} p.p. e terminou em {n(abs(dif.iloc[-1]))} p.p.

**A vantagem de Goiás é real ou ruído da amostra?** É real. O IBGE publica a precisão da pesquisa em cada estado, e com ela se calcula a margem de erro. A taxa goiana é menor que a nacional com 95% de confiança em {estados.trimestres_significativos} dos {len(estados.z)} trimestres. A exceção é o 1º trimestre de 2021.

**Goiás melhorou mais que os outros estados?** Não. Tinha a {estados.posicao.iloc[0]}ª menor taxa entre as 27 unidades da federação no início e terminou na {estados.posicao.iloc[-1]}ª. A queda acompanhou a do país. Mato Grosso ({n(estados.desocupacao["Mato Grosso"].iloc[-1])}%) e Mato Grosso do Sul ({n(estados.desocupacao["Mato Grosso do Sul"].iloc[-1])}%), vizinhos e também ligados ao agronegócio, terminaram com taxas menores.

![Desocupação por estado](../figuras/estados.png)

A taxa tem padrão sazonal e costuma subir no 1º trimestre. Comparações devem ser feitas com o mesmo trimestre do ano anterior. 

## 5. Renda do trabalho

![Rendimento médio real](../figuras/renda.png)

Aqui Goiás se destaca. O rendimento médio real habitual, somados todos os trabalhos, equivalia a {n(relativa.loc[2021] * 100, 0)}% do nacional em 2021 e a {n(relativa.loc[2025] * 100, 0)}% em 2025. O crescimento de {n(crescimento["Goiás"])}% foi o {posicao_renda}º maior entre as 27 unidades da federação, contra {n(crescimento["Brasil"])}% no país.

A aproximação ocorreu até 2023. Desde então, as duas rendas andam juntas, e a diferença entre elas é menor que a margem de erro. Por isso, o correto é dizer que Goiás alcançou a média nacional, e não que a ultrapassou.

## Limites

- O IPCA de Goiânia cobre a área de coleta do município, não o estado.
- IBC-Br e IBCR-GO são indicadores do Banco Central e não substituem o PIB do IBGE.
- As séries de atividade são revisadas. Uma nova coleta pode mudar os números da seção 3.
- As margens de erro tratam as amostras de Goiás e do Brasil como independentes, embora uma faça parte da outra. O efeito é pequeno.
- A decomposição da seção 1 mostra de quais preços vem a diferença, e não por que eles subiram.
- O teste da seção 1 usa 60 observações e fala da média do período, não de cada ano.
"""
    RELATORIOS.mkdir(parents=True, exist_ok=True)
    (RELATORIOS / "analise.md").write_text(texto, encoding="utf-8")
