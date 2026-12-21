"""Confere a planilha original (out/2026) contra as séries oficiais baixadas agora."""

from __future__ import annotations

from dataclasses import dataclass

import openpyxl
import pandas as pd

from radar.graficos import numero
from radar.series import PLANILHA_ORIGINAL, RELATORIOS
from radar.tratamento import recorte

# (aba, coluna da planilha, base, coluna tratada, rótulo, a série passa por revisões?)
COMPARACOES = (
    ("02 Mensal", "B", "mensal", "ipca_br", "IPCA Brasil, mensal", False),
    ("02 Mensal", "C", "mensal", "ipca_br_12m", "IPCA Brasil, 12 meses", False),
    ("02 Mensal", "G", "mensal", "selic_fim_mes", "Meta Selic, fim do mês", False),
    ("02 Mensal", "H", "mensal", "selic_media_mes", "Meta Selic, média do mês", False),
    ("02 Mensal", "I", "mensal", "ibcbr_sa", "IBC-Br com ajuste", True),
    ("02 Mensal", "J", "mensal", "ibcbr", "IBC-Br sem ajuste", True),
    ("02 Mensal", "L", "mensal", "ibcrgo_sa", "IBCR-GO com ajuste", True),
    ("02 Mensal", "M", "mensal", "ibcrgo", "IBCR-GO sem ajuste", True),
    ("03 Trimestral", "D", "trimestral", "desocupacao_br", "Desocupação Brasil", False),
    ("03 Trimestral", "E", "trimestral", "desocupacao_go", "Desocupação Goiás", False),
)
# Metade da última casa publicada: diferenças menores que isso são arredondamento.
TOLERANCIA = 0.0051


@dataclass(frozen=True)
class Resultado:
    rotulo: str
    observacoes: int
    diferencas: pd.DataFrame  # colunas: planilha, oficial, diferenca
    revisavel: bool

    @property
    def maior(self) -> float:
        return 0.0 if self.diferencas.empty else self.diferencas["diferenca"].abs().max()


def comparar(planilha: pd.Series, oficial: pd.Series, tolerancia: float = TOLERANCIA):
    """Linhas em que planilha e fonte oficial divergem além do arredondamento."""
    tabela = pd.DataFrame({"planilha": planilha, "oficial": oficial})
    tabela["diferenca"] = tabela["oficial"] - tabela["planilha"]
    fora = (tabela["diferenca"].abs() > tolerancia) | tabela["diferenca"].isna()
    return tabela[fora]


def conferir(mensal: pd.DataFrame, trimestral: pd.DataFrame) -> list[Resultado]:
    livro = openpyxl.load_workbook(PLANILHA_ORIGINAL, data_only=True)
    bases = {"mensal": recorte(mensal), "trimestral": recorte(trimestral)}
    resultados = []
    for aba, letra, base, coluna, rotulo, revisavel in COMPARACOES:
        oficial = bases[base][coluna]
        valores = [livro[aba][f"{letra}{i}"].value for i in range(2, len(oficial) + 2)]
        planilha = pd.Series(valores, index=oficial.index, dtype=float)
        resultados.append(Resultado(rotulo, len(oficial), comparar(planilha, oficial), revisavel))
    return resultados


def gerar_relatorio(resultados: list[Resultado], coletado_em: str) -> None:
    linhas = [
        "# Conferência da planilha original",
        "",
        "Compara `Macroeconomia Brasil e Goias 20212025.xlsx`, de outubro de 2026, com as séries "
        f"oficiais baixadas em {pd.Timestamp(coletado_em):%d/%m/%Y}. "
        "Gerado por `python -m radar`.",
        "",
        "| Série | Observações | Divergências | Maior diferença | Situação |",
        "|---|---:|---:|---:|---|",
    ]
    for r in resultados:
        if r.diferencas.empty:
            situacao = "Confere"
        elif r.revisavel:
            situacao = "Série revisada pela fonte"
        else:
            situacao = "Corrigida"
        linhas.append(
            f"| {r.rotulo} | {r.observacoes} | {len(r.diferencas)} | {numero(r.maior, 2)} "
            f"| {situacao} |"
        )
    linhas += [
        "",
        "## Como ler",
        "",
        "- **IPCA e Selic** não são revisados depois de publicados. Por isso, qualquer diferença "
        "seria erro de preenchimento.",
        "- **IBC-Br e IBCR-GO** são revisados pelo Banco Central a cada divulgação, e o ajuste "
        "sazonal é recalculado com a série inteira. As diferenças são esperadas e não indicam erro "
        "na planilha original.",
        "- **Desocupação** vinha de releases publicados em datas diferentes. As diferenças de 0,1 "
        "p.p. são compatíveis com revisões dos pesos da PNAD Contínua. A de 0,5 p.p. em 2022T3 "
        "repete o valor de 2022T4 e parece erro de preenchimento. A planilha nova usa uma única "
        "extração da tabela 6468.",
        "",
        "## Valores de desocupação corrigidos",
        "",
        "| Série | Trimestre | Planilha original | SIDRA 6468 |",
        "|---|---|---:|---:|",
    ]
    for r in resultados:
        if r.rotulo.startswith("Desocupação"):
            linhas += [
                f"| {r.rotulo} | {i.year}T{i.quarter} | {numero(d.planilha)}% "
                f"| {numero(d.oficial)}% |"
                for i, d in r.diferencas.iterrows()
            ]
    RELATORIOS.mkdir(parents=True, exist_ok=True)
    (RELATORIOS / "conferencia.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
