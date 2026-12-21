"""Transforma os dados brutos em bases mensal, trimestral e diária da Selic.

Regras do projeto:
- nenhum dado ausente é estimado;
- a desocupação continua trimestral, sem interpolação;
- taxas acumuladas são compostas, nunca somadas;
- o juro real usa a equação de Fisher, não a subtração simples.
"""

from __future__ import annotations

import pandas as pd

from radar.series import BRUTOS, FIM, INICIO, META_INFLACAO, SGS, TOLERANCIA, TRATADOS


def compor(taxas: pd.Series) -> float:
    """Acumula taxas percentuais: (1 + i₁)(1 + i₂)… − 1, em %."""
    return ((1 + taxas / 100).prod() - 1) * 100


def juro_real(nominal: pd.Series | float, inflacao: pd.Series | float) -> pd.Series | float:
    """Equação de Fisher: (1 + i) / (1 + π) − 1, em %."""
    return ((1 + nominal / 100) / (1 + inflacao / 100) - 1) * 100


def carregar_brutos() -> dict[str, pd.DataFrame]:
    dados = {
        s.coluna: pd.read_csv(BRUTOS / f"sgs_{s.codigo}.csv", parse_dates=["data"]) for s in SGS
    }
    dados["ipca_goiania"] = pd.read_csv(BRUTOS / "sidra_7060_goiania.csv")
    dados["desocupacao"] = pd.read_csv(BRUTOS / "sidra_6468_desocupacao.csv")
    dados["focus"] = pd.read_csv(BRUTOS / "focus_ipca_12m.csv", parse_dates=["data"])
    return dados


def montar_mensal(dados: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Base mensal de 2020 a 2025, indexada pelo primeiro dia do mês."""
    mensal = pd.DataFrame(index=pd.date_range("2020-01-01", FIM, freq="MS", name="data"))
    for coluna in ("ipca_br", "ipca_br_12m", "ibcbr_sa", "ibcbr", "ibcrgo_sa", "ibcrgo"):
        mensal[coluna] = dados[coluna].set_index("data")["valor"]

    goiania = dados["ipca_goiania"].copy()
    goiania["data"] = pd.to_datetime(goiania["periodo"].astype(str), format="%Y%m")
    goiania = goiania.pivot(index="data", columns="variavel", values="valor")
    mensal["ipca_gyn"] = goiania[63]
    mensal["ipca_gyn_12m"] = goiania[2265]

    selic = dados["selic_meta"].set_index("data")["valor"].resample("MS")
    mensal["selic_fim_mes"] = selic.last()
    mensal["selic_media_mes"] = selic.mean()
    mensal["focus_12m"] = dados["focus"].set_index("data")["mediana"].resample("MS").last()

    ano = mensal.index.year
    mensal["meta_inflacao"] = ano.map(META_INFLACAO)
    mensal["teto_meta"] = mensal["meta_inflacao"] + TOLERANCIA
    for coluna in ("ibcbr_sa", "ibcrgo_sa"):
        mensal[f"{coluna}_var_mes"] = mensal[coluna].pct_change() * 100
    mensal["juro_real_ex_post"] = juro_real(mensal["selic_fim_mes"], mensal["ipca_br_12m"])
    mensal["juro_real_ex_ante"] = juro_real(mensal["selic_fim_mes"], mensal["focus_12m"])
    return mensal


def montar_trimestral(dados: dict[str, pd.DataFrame], mensal: pd.DataFrame) -> pd.DataFrame:
    """Base trimestral de 2020T1 a 2025T4."""
    desocupacao = dados["desocupacao"].copy()
    texto = desocupacao["periodo"].astype(str)
    desocupacao["trimestre"] = pd.PeriodIndex(texto.str[:4] + "Q" + texto.str[-1], freq="Q")
    desocupacao = desocupacao.pivot(index="trimestre", columns="local", values="valor")

    grupos = mensal.groupby(mensal.index.to_period("Q"))
    trimestral = pd.DataFrame(
        {
            "desocupacao_br": desocupacao["Brasil"],
            "desocupacao_go": desocupacao["Goiás"],
            "ipca_br_trimestre": grupos["ipca_br"].apply(compor),
            "ipca_gyn_trimestre": grupos["ipca_gyn"].apply(compor),
            "ibcbr_sa_media": grupos["ibcbr_sa"].mean(),
            "ibcrgo_sa_media": grupos["ibcrgo_sa"].mean(),
        }
    )
    selic = dados["selic_meta"].set_index("data")["valor"]
    trimestral["selic_media"] = selic.groupby(selic.index.to_period("Q")).mean()
    trimestral["diferenca_go_br"] = trimestral["desocupacao_go"] - trimestral["desocupacao_br"]
    for uf in ("br", "go"):
        trimestral[f"desocupacao_{uf}_var_12m"] = trimestral[f"desocupacao_{uf}"].diff(4)
    for coluna in ("ibcbr_sa_media", "ibcrgo_sa_media"):
        trimestral[f"{coluna}_var"] = trimestral[coluna].pct_change() * 100
    trimestral.index.name = "trimestre"
    return trimestral


def recorte(df: pd.DataFrame) -> pd.DataFrame:
    """Limita a base ao período de análise (2021 a 2025)."""
    return df.loc[INICIO:FIM]


def processar() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Gera e grava as bases tratadas. Devolve as versões completas (com 2020)."""
    dados = carregar_brutos()
    mensal = montar_mensal(dados)
    trimestral = montar_trimestral(dados, mensal)
    TRATADOS.mkdir(parents=True, exist_ok=True)
    recorte(mensal).round(4).to_csv(TRATADOS / "mensal.csv")
    recorte(trimestral).round(4).to_csv(TRATADOS / "trimestral.csv")
    return mensal, trimestral
