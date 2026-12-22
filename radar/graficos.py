"""Gráficos do relatório. Goiás e Goiânia sempre em laranja; Brasil sempre em azul."""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter, MultipleLocator

from radar.explicacoes import Z_95, Estados, Inflacao
from radar.series import FIGURAS
from radar.tratamento import recorte

BRASIL, GOIAS = "#1d5fa8", "#c8701a"
TINTA, TINTA_2, GRADE = "#1f2933", "#5b6770", "#e4e7eb"


def numero(valor: float, casas: int = 1) -> str:
    """Formata com vírgula decimal e sinal de menos tipográfico."""
    texto = f"{abs(valor):,.{casas}f}".replace(",", "§").replace(".", ",").replace("§", ".")
    return f"−{texto}" if valor < 0 and float(f"{abs(valor):.{casas}f}") != 0 else texto


def _eixos(titulo: str, subtitulo: str, passo: float, sufixo: str = "%"):
    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=160)
    fig.subplots_adjust(left=0.07, right=0.84, top=0.80, bottom=0.14)
    fig.text(0.07, 0.93, titulo, fontsize=14, fontweight="bold", color=TINTA)
    fig.text(0.07, 0.87, subtitulo, fontsize=10, color=TINTA_2)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color(GRADE)
    ax.grid(axis="y", color=GRADE, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=TINTA_2, length=0, labelsize=9)
    ax.tick_params(axis="x", pad=8)
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.yaxis.set_major_locator(MultipleLocator(passo))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: numero(v, 0) + sufixo))
    return fig, ax


def _rotular(ax, serie: pd.Series, nome: str, cor: str, sufixo: str = "%", dy: float = 0) -> None:
    """Ponto e rótulo no fim da linha, com o texto em tinta neutra."""
    x, y = serie.index[-1], serie.iloc[-1]
    ax.plot([x], [y], "o", color=cor, markersize=6, clip_on=False, zorder=5)
    ax.annotate(
        f"{nome}\n{numero(y)}{sufixo}",
        (x, y),
        xytext=(9, dy),
        textcoords="offset points",
        va="center",
        fontsize=9,
        color=TINTA,
        annotation_clip=False,
    )


def _salvar(fig, nome: str, fonte: str) -> None:
    fig.text(0.07, 0.03, fonte, fontsize=8, color=TINTA_2)
    FIGURAS.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURAS / nome, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def grafico_inflacao(mensal: pd.DataFrame) -> None:
    m = recorte(mensal)
    fig, ax = _eixos(
        "Goiânia segue o ciclo nacional da inflação, com oscilações maiores",
        "IPCA acumulado em 12 meses; faixa cinza: intervalo de tolerância da meta",
        passo=2,
    )
    piso = m["meta_inflacao"] - (m["teto_meta"] - m["meta_inflacao"])
    ax.fill_between(m.index, piso, m["teto_meta"], color="#eceff2", step="post", linewidth=0)
    for coluna, cor, nome, dy in (
        ("ipca_br_12m", BRASIL, "Brasil", 14),
        ("ipca_gyn_12m", GOIAS, "Goiânia", -14),
    ):
        ax.plot(m.index, m[coluna], color=cor, linewidth=2)
        _rotular(ax, m[coluna], nome, cor, dy=dy)
    ax.set_ylim(0, 14)
    ax.set_xlim(m.index[0], m.index[-1])
    _salvar(fig, "inflacao.png", "Fontes: IBGE (SIDRA 7060), Banco Central (SGS 13522) e CMN.")


def grafico_juros(mensal: pd.DataFrame) -> None:
    m = recorte(mensal)
    fig, ax = _eixos(
        "O juro real esperado passou de negativo a mais de 10% ao ano",
        "Meta Selic no fim do mês e a mesma taxa descontada do IPCA esperado em 12 meses",
        passo=4,
    )
    ax.axhline(0, color=TINTA_2, linewidth=0.9)
    for coluna, cor, nome in (
        ("selic_fim_mes", BRASIL, "Meta Selic"),
        ("juro_real_ex_ante", "#1b8a7a", "Juro real\nesperado"),
    ):
        ax.plot(m.index, m[coluna], color=cor, linewidth=2)
        _rotular(ax, m[coluna], nome, cor)
    ax.set_ylim(-4, 16)
    ax.set_xlim(m.index[0], m.index[-1])
    _salvar(fig, "juros.png", "Fontes: Banco Central (SGS 432 e boletim Focus). Cálculo: Fisher.")


def grafico_atividade(mensal: pd.DataFrame) -> None:
    indice = mensal[["ibcbr_sa", "ibcrgo_sa"]].rolling(3).mean()
    indice = recorte(indice / mensal.loc["2020", ["ibcbr_sa", "ibcrgo_sa"]].mean() * 100)
    fig, ax = _eixos(
        "A atividade em Goiás cresceu mais que a do país, mas oscila mais",
        "IBC-Br e IBCR-GO com ajuste sazonal, média móvel de 3 meses (média de 2020 = 100)",
        passo=5,
        sufixo="",
    )
    for coluna, cor, nome in (("ibcbr_sa", BRASIL, "Brasil"), ("ibcrgo_sa", GOIAS, "Goiás")):
        ax.plot(indice.index, indice[coluna], color=cor, linewidth=2)
        _rotular(ax, indice[coluna], nome, cor, sufixo="")
    ax.set_xlim(indice.index[0], indice.index[-1])
    _salvar(fig, "atividade.png", "Fonte: Banco Central (SGS 24364 e 25384).")


def grafico_desocupacao(trimestral: pd.DataFrame) -> None:
    t = recorte(trimestral)
    x = t.index.to_timestamp()
    fig, ax = _eixos(
        "A desocupação caiu, e Goiás ficou sempre abaixo do país",
        "Taxa de desocupação trimestral, pessoas de 14 anos ou mais",
        passo=4,
    )
    for coluna, cor, nome, dy in (
        ("desocupacao_br", BRASIL, "Brasil", 6),
        ("desocupacao_go", GOIAS, "Goiás", -6),
    ):
        serie = pd.Series(t[coluna].to_numpy(), index=x)
        ax.plot(x, serie, color=cor, linewidth=2)
        _rotular(ax, serie, nome, cor, dy=dy)
    ax.set_ylim(0, 16)
    ax.set_xlim(x[0], x[-1])
    _salvar(fig, "desocupacao.png", "Fonte: IBGE, PNAD Contínua (SIDRA 6468).")


def _quadro(titulo: str, subtitulo: str, altura: float):
    """Figura para barras horizontais ou pontos, sem eixo de datas."""
    fig, ax = plt.subplots(figsize=(9, altura), dpi=160)
    topo = 1 - 0.95 / altura
    fig.subplots_adjust(left=0.22, right=0.93, top=topo, bottom=0.62 / altura)
    fig.text(0.07, 1 - 0.34 / altura, titulo, fontsize=14, fontweight="bold", color=TINTA)
    fig.text(0.07, 1 - 0.62 / altura, subtitulo, fontsize=10, color=TINTA_2)
    ax.spines[["top", "right", "left", "bottom"]].set_visible(False)
    ax.tick_params(colors=TINTA_2, length=0, labelsize=9.5)
    return fig, ax


def grafico_itens(inflacao: Inflacao) -> None:
    p = inflacao.parcela_itens * 100
    fig, ax = _quadro(
        "Três preços explicam a inflação diferente de Goiânia",
        "Parcela de cada item na variância da diferença mensal entre Goiânia e Brasil, 2021 a 2025",
        3.4,
    )
    cores = [GOIAS if nome != "Demais itens" else "#c9ced4" for nome in p.index]
    ax.barh(p.index[::-1], p.iloc[::-1], color=cores[::-1], height=0.62)
    for y, valor in enumerate(p.iloc[::-1]):
        ax.text(valor + 0.8, y, numero(valor, 0) + "%", va="center", fontsize=10, color=TINTA)
    ax.set_xticks([])
    _salvar(fig, "itens_inflacao.png", "Fonte: IBGE (SIDRA 7060). Cálculo: variação × peso.")


def grafico_estados(estados: Estados) -> None:
    ini, fim = estados.desocupacao.iloc[0], estados.desocupacao.iloc[-1]
    ordem = fim.sort_values(ascending=False).index
    fig, ax = _quadro(
        "O desemprego caiu em todo o país, e Goiás manteve o 9º lugar",
        "Taxa de desocupação, 1º trimestre de 2021 (claro) e 4º trimestre de 2025 (cheio)",
        7.6,
    )
    for y, local in enumerate(ordem):
        cor = {"Goiás": GOIAS, "Brasil": BRASIL}.get(local, "#8a949e")
        ax.plot([fim[local], ini[local]], [y, y], color=cor, linewidth=1.4, alpha=0.45)
        ax.plot(ini[local], y, "o", color="white", markeredgecolor=cor, markersize=6)
        ax.plot(fim[local], y, "o", color=cor, markersize=7)
    ax.set_yticks(range(len(ordem)), ordem)
    for rotulo in ax.get_yticklabels():
        if rotulo.get_text() in ("Goiás", "Brasil"):
            rotulo.set_fontweight("bold")
            rotulo.set_color(TINTA)
    ax.grid(axis="x", color=GRADE, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: numero(v, 0) + "%"))
    ax.set_xlim(0, None)
    _salvar(fig, "estados.png", "Fonte: IBGE, PNAD Contínua (SIDRA 6468).")


def grafico_renda(estados: Estados) -> None:
    x = estados.renda.index.to_timestamp()
    fig, ax = _eixos(
        "A renda do trabalho em Goiás alcançou a nacional",
        "Rendimento médio real habitual, R$ por mês; faixas: intervalo de 95% da amostra",
        passo=200,
        sufixo="",
    )
    for local, cor, dy in (("Brasil", BRASIL, -12), ("Goiás", GOIAS, 12)):
        serie = pd.Series(estados.renda[local].to_numpy(), index=x)
        margem = Z_95 * estados.erro_renda[local].to_numpy()
        ax.fill_between(x, serie - margem, serie + margem, color=cor, alpha=0.13, linewidth=0)
        ax.plot(x, serie, color=cor, linewidth=2)
        ax.plot([x[-1]], [serie.iloc[-1]], "o", color=cor, markersize=6, clip_on=False)
        ax.annotate(
            f"{local}\nR$ {numero(serie.iloc[-1], 0)}",
            (x[-1], serie.iloc[-1]),
            xytext=(9, dy),
            textcoords="offset points",
            va="center",
            fontsize=9,
            color=TINTA,
            annotation_clip=False,
        )
    ax.set_xlim(x[0], x[-1])
    _salvar(
        fig, "renda.png", "Fonte: IBGE, PNAD Contínua (SIDRA 6472), a preços da última divulgação."
    )


def gerar_graficos(
    mensal: pd.DataFrame, trimestral: pd.DataFrame, inflacao: Inflacao, estados: Estados
) -> None:
    plt.rcParams["font.family"] = "DejaVu Sans"
    grafico_inflacao(mensal)
    grafico_juros(mensal)
    grafico_atividade(mensal)
    grafico_desocupacao(trimestral)
    grafico_itens(inflacao)
    grafico_estados(estados)
    grafico_renda(estados)
