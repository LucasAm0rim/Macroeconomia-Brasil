"""Por que as séries de Goiás se comportam assim.

Três perguntas, cada uma com um método simples e verificável:

1. Quais itens fazem a inflação de Goiânia se afastar da nacional?
   Contribuição do item = variação × peso. Como as contribuições dos grupos somam o índice,
   a parcela de cada item na variância da diferença é cov(dᵢ, D) / var(D).
2. O desemprego menor em Goiás é real ou ruído de amostra?
   O IBGE publica o coeficiente de variação; com ele se calcula o erro-padrão.
3. O emprego veio acompanhado de renda?
   Rendimento médio real habitual de todos os trabalhos, em relação ao nacional.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from radar.series import BRUTOS, GRUPOS, ITENS_IPCA, TRATADOS

VARIACAO, PESO = 63, 66
VOLATEIS = ("Gasolina", "Energia elétrica", "Etanol")
Z_95 = 1.96


@dataclass(frozen=True)
class Inflacao:
    contribuicao_br: pd.DataFrame  # p.p. por mês; colunas = grupos e itens
    contribuicao_gyn: pd.DataFrame
    parcela_grupos: pd.Series  # parcela da variância da diferença; soma 1
    parcela_itens: pd.Series  # três itens voláteis e o restante; soma 1
    desvio: dict[str, float]  # desvio-padrão mensal do índice
    desvio_sem_volateis: dict[str, float]
    peso_medio: pd.DataFrame  # linhas = itens voláteis; colunas = br, gyn
    desvio_item: pd.DataFrame


@dataclass(frozen=True)
class Estados:
    desocupacao: pd.DataFrame  # trimestre × local
    erro: pd.DataFrame
    z: pd.Series  # Goiás menos Brasil, em erros-padrão
    posicao: pd.Series  # 1 = menor desocupação entre as 27 UFs
    renda: pd.DataFrame
    erro_renda: pd.DataFrame
    renda_relativa: pd.Series  # Goiás / Brasil, média anual

    @property
    def crescimento_renda(self) -> pd.Series:
        """Variação da média anual da renda real, 2021 a 2025, em %."""
        anual = self.renda.groupby(self.renda.index.year).mean()
        return (anual.loc[2025] / anual.loc[2021] - 1) * 100

    @property
    def trimestres_significativos(self) -> int:
        """Trimestres em que a desocupação de Goiás é menor com 95% de confiança."""
        return int((self.z < -Z_95).sum())


def parcelas(partes: pd.DataFrame, total: pd.Series) -> pd.Series:
    """Decompõe a variância do total entre as partes que o somam."""
    return partes.apply(lambda parte: parte.cov(total)) / total.var()


def _itens(praca: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = pd.read_csv(BRUTOS / f"sidra_7060_itens_{praca}.csv")
    df["data"] = pd.to_datetime(df["periodo"].astype(str), format="%Y%m")
    df["nome"] = df["item"].map(ITENS_IPCA)
    tabela = df.pivot(index="data", columns=["variavel", "nome"], values="valor")
    return tabela[VARIACAO], tabela[PESO]


def explicar_inflacao() -> Inflacao:
    contribuicao, desvio, sem, pesos, desvios = {}, {}, {}, {}, {}
    for sigla, praca in (("br", "brasil"), ("gyn", "goiania")):
        variacao, peso = _itens(praca)
        contribuicao[sigla] = variacao * peso / 100
        indice = variacao["Índice geral"]
        resto = indice - contribuicao[sigla][list(VOLATEIS)].sum(axis=1)
        parcela_resto = 1 - peso[list(VOLATEIS)].sum(axis=1) / 100
        desvio[sigla] = indice.std()
        sem[sigla] = (resto / parcela_resto).std()
        pesos[sigla] = peso[list(VOLATEIS)].mean()
        desvios[sigla] = variacao[list(VOLATEIS)].std()

    diferenca = contribuicao["gyn"] - contribuicao["br"]
    total = diferenca["Índice geral"]
    grupos = diferenca[[ITENS_IPCA[g] for g in GRUPOS]]
    itens = diferenca[list(VOLATEIS)].copy()
    itens["Demais itens"] = total - itens.sum(axis=1)
    return Inflacao(
        contribuicao["br"],
        contribuicao["gyn"],
        parcelas(grupos, total).sort_values(ascending=False),
        parcelas(itens, total),
        desvio,
        sem,
        pd.DataFrame(pesos),
        pd.DataFrame(desvios),
    )


def _por_local(nome: str, valor: int, cv: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = pd.read_csv(BRUTOS / nome)
    texto = df["periodo"].astype(str)
    df["trimestre"] = pd.PeriodIndex(texto.str[:4] + "Q" + texto.str[-1], freq="Q")
    tabela = df.pivot(index="trimestre", columns=["variavel", "local"], values="valor")
    return tabela[valor], tabela[valor] * tabela[cv] / 100


def comparar_estados() -> Estados:
    taxa, erro = _por_local("sidra_6468_estados.csv", 4099, 4103)
    renda, erro_renda = _por_local("sidra_6472_renda_estados.csv", 5933, 5941)
    # Goiás faz parte da amostra do Brasil. Tratar as duas como independentes é uma
    # aproximação: o estado pesa cerca de 4% no total.
    z = (taxa["Goiás"] - taxa["Brasil"]) / np.hypot(erro["Goiás"], erro["Brasil"])
    posicao = taxa.drop(columns="Brasil").rank(axis=1, method="min")["Goiás"].astype(int)
    anual = renda.groupby(renda.index.year)[["Goiás", "Brasil"]].mean()
    return Estados(taxa, erro, z, posicao, renda, erro_renda, anual["Goiás"] / anual["Brasil"])


def gravar(inflacao: Inflacao, estados: Estados) -> None:
    """Bases prontas para uso em Excel ou Power BI."""
    longo = [
        c.melt(ignore_index=False, var_name="item", value_name="contribuicao_pp").assign(local=nome)
        for nome, c in (
            ("Brasil", inflacao.contribuicao_br),
            ("Goiânia", inflacao.contribuicao_gyn),
        )
    ]
    pd.concat(longo).round(4).to_csv(TRATADOS / "ipca_contribuicoes.csv")
    juntos = {
        "desocupacao": estados.desocupacao,
        "erro_padrao_desocupacao": estados.erro,
        "renda_real": estados.renda,
        "erro_padrao_renda": estados.erro_renda,
    }
    base = pd.DataFrame({nome: tabela.stack() for nome, tabela in juntos.items()})
    base.round(3).to_csv(TRATADOS / "estados.csv")
