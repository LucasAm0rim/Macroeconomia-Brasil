"""Gera a planilha final a partir da original, que não é alterada.

O visual da planilha original é mantido. Mudam os dados, que passam a vir das séries
oficiais, os cálculos, que viram fórmulas, e os textos de situação.
"""

from __future__ import annotations

from copy import copy

import openpyxl
import pandas as pd
from openpyxl.chart import LineChart, Reference
from openpyxl.worksheet.worksheet import Worksheet

from radar.graficos import BRASIL, GOIAS
from radar.series import PLANILHA_FINAL, PLANILHA_ORIGINAL
from radar.tratamento import recorte

MENSAL_DADOS = {
    "B": "ipca_br",
    "C": "ipca_br_12m",
    "D": "ipca_gyn",
    "E": "ipca_gyn_12m",
    "F": "meta_inflacao",
    "G": "selic_fim_mes",
    "I": "ibcbr_sa",
    "J": "ibcbr",
    "L": "ibcrgo_sa",
    "M": "ibcrgo",
    "O": "focus_12m",
}
SELIC = "'04 Selic Diária'!"
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def _copiar_estilo(origem, destino) -> None:
    for atributo in ("font", "fill", "border", "alignment", "number_format"):
        setattr(destino, atributo, copy(getattr(origem, atributo)))


def _remover_mesclagens_sobrepostas(aba: Worksheet) -> None:
    """A original tem intervalos mesclados dentro de outros, o que o Excel trata como erro."""
    faixas = list(aba.merged_cells.ranges)
    for menor in faixas:
        if any(maior != menor and maior.issuperset(menor) for maior in faixas):
            aba.merged_cells.remove(menor)


def _preencher_mensal(aba: Worksheet, mensal: pd.DataFrame) -> None:
    novas = {
        "O": "Focus: IPCA esperado em 12 meses (%)",
        "P": "Juro real esperado, ex-ante (% a.a.)",
        "Q": "Juro real passado, ex-post (% a.a.)",
    }
    for letra, titulo in novas.items():
        aba.column_dimensions[letra].width = aba.column_dimensions["K"].width
        for linha in range(1, len(mensal) + 2):
            _copiar_estilo(aba[f"K{linha}"], aba[f"{letra}{linha}"])
        aba[f"{letra}1"] = titulo
    for celula in (c for linha in aba.iter_rows() for c in linha):
        celula.comment = None

    for i, (_, dados) in enumerate(mensal.iterrows(), start=2):
        for letra, coluna in MENSAL_DADOS.items():
            aba[f"{letra}{i}"] = float(dados[coluna])
        aba[f"H{i}"] = (
            f'=AVERAGEIFS({SELIC}$B$2:$B$1827,{SELIC}$A$2:$A$1827,">="&A{i},'
            f'{SELIC}$A$2:$A$1827,"<="&EOMONTH(A{i},0))'
        )
        if i > 2:
            aba[f"K{i}"] = f"=(I{i}/I{i - 1}-1)*100"
            aba[f"N{i}"] = f"=(L{i}/L{i - 1}-1)*100"
        aba[f"P{i}"] = f"=((1+G{i}/100)/(1+O{i}/100)-1)*100"
        aba[f"Q{i}"] = f"=((1+G{i}/100)/(1+C{i}/100)-1)*100"


def _preencher_trimestral(aba: Worksheet, trimestral: pd.DataFrame) -> None:
    aba.column_dimensions["O"].width = aba.column_dimensions["J"].width
    for linha in range(1, len(trimestral) + 2):
        _copiar_estilo(aba[f"J{linha}"], aba[f"O{linha}"])
    aba["O1"] = "IPCA Goiânia no trimestre (composto, %)"
    for i, (_, dados) in enumerate(trimestral.iterrows(), start=2):
        aba[f"D{i}"] = float(dados["desocupacao_br"])
        aba[f"E{i}"] = float(dados["desocupacao_go"])
        aba[f"I{i}"] = (
            f'=AVERAGEIFS({SELIC}$B$2:$B$1827,{SELIC}$A$2:$A$1827,">="&B{i},'
            f'{SELIC}$A$2:$A$1827,"<="&C{i})'
        )
        primeira = 3 * (i - 2) + 2  # linha do primeiro mês do trimestre na aba mensal
        for destino, origem in (("J", "B"), ("O", "D")):
            fatores = "*".join(
                f"(1+'02 Mensal'!{origem}{linha}/100)" for linha in range(primeira, primeira + 3)
            )
            aba[f"{destino}{i}"] = f"=({fatores}-1)*100"


def _grafico(aba_dados: Worksheet, colunas, titulo: str, categorias, ultima: int) -> LineChart:
    grafico = LineChart()
    grafico.title = titulo
    grafico.height, grafico.width = 8.4, 15.2
    grafico.roundedCorners = False
    for coluna, cor in colunas:
        dados = Reference(aba_dados, min_col=coluna, min_row=1, max_row=ultima)
        grafico.add_data(dados, titles_from_data=True)
        serie = grafico.series[-1]
        serie.graphicalProperties.line.solidFill = cor.lstrip("#")
        serie.graphicalProperties.line.width = 25400
        serie.smooth = False
    grafico.set_categories(categorias)
    grafico.y_axis.number_format = "0"
    grafico.y_axis.delete = grafico.x_axis.delete = False
    grafico.x_axis.tickLblPos = "low"
    grafico.legend.position = "b"
    grafico.legend.overlay = False
    grafico.title.overlay = False
    return grafico


def _atualizar_dashboard(livro, coletado_em: str) -> None:
    aba = livro["01 Dashboard"]
    _remover_mesclagens_sobrepostas(aba)
    data = f"{pd.Timestamp(coletado_em):%d/%m/%Y}"
    aba["A5"] = (
        f"SITUAÇÃO: séries completas. Dados do IBGE e do Banco Central coletados em {data}. "
        "Detalhes nas abas 05 Fontes e 06 Controle de Qualidade."
    )
    aba["J8"] = "DESOCUPAÇÃO GOIÁS • 4T25"
    aba["J9"] = "='03 Trimestral'!E21"
    _copiar_estilo(aba["G9"], aba["J9"])
    aba["D12"] = (
        '="IPCA em 12 meses em dez/2025: "&FIXED(\'02 Mensal\'!C61,2,TRUE)&"% no Brasil e "&'
        "FIXED('02 Mensal'!E61,2,TRUE)&\"% em Goiânia. O índice de Goiânia cobre a área de coleta "
        'do município, não o estado."'
    )
    aba["D13"] = (
        '="A meta Selic terminou 2025 em "&FIXED(\'02 Mensal\'!G61,2,TRUE)&"% a.a. Descontada a '
        'inflação esperada (Focus), o juro real era de "&FIXED(\'02 Mensal\'!P61,1,TRUE)&"% a.a."'
    )
    aba["D14"] = (
        "Goiás cresceu mais que o país desde 2020, mas com oscilações mensais bem maiores. Para "
        "variações no mês, use as séries com ajuste sazonal."
    )
    aba["D15"] = (
        "=\"No 4º trimestre de 2025, a desocupação foi de \"&FIXED('03 Trimestral'!D21,1,TRUE)&"
        '"% no Brasil e de "&FIXED(\'03 Trimestral\'!E21,1,TRUE)&"% em Goiás, segundo uma única '
        'extração da tabela SIDRA 6468."'
    )
    aba["A34"] = (
        "Nota: IBC-Br é nacional e IBCR-GO é estadual. A desocupação é trimestral e não foi "
        "interpolada. Movimentos simultâneos entre as séries não provam causalidade."
    )
    for i in range(1, 61):
        aba[f"P{i}"] = f"{MESES[(i - 1) % 12]}/{21 + (i - 1) // 12}"

    aba._charts = []
    mensal, trimestral = livro["02 Mensal"], livro["03 Trimestral"]
    inflacao = _grafico(
        mensal,
        ((3, BRASIL), (5, GOIAS), (7, "#7a8791")),
        "Inflação em 12 meses e meta Selic (%)",
        Reference(aba, min_col=16, min_row=1, max_row=60),
        61,
    )
    inflacao.x_axis.tickLblSkip = 6
    trabalho = _grafico(
        trimestral,
        ((4, BRASIL), (5, GOIAS)),
        "Taxa de desocupação (%)",
        Reference(trimestral, min_col=1, min_row=2, max_row=21),
        21,
    )
    trabalho.x_axis.tickLblSkip = 4
    aba.add_chart(inflacao, "A18")
    aba.add_chart(trabalho, "H18")
    aba.page_setup.orientation = "landscape"
    aba.page_setup.fitToWidth, aba.page_setup.fitToHeight = 1, 1
    aba.sheet_properties.pageSetUpPr = openpyxl.worksheet.properties.PageSetupProperties(
        fitToPage=True
    )
    aba.print_area = "A1:N37"


def _atualizar_documentacao(livro, coletado_em: str) -> None:
    data = pd.Timestamp(coletado_em).tz_localize(None).normalize().to_pydatetime()
    leia = livro["00 Leia-me"]
    leia["B6"] = (
        "O IPCA de Goiânia não representa todo o estado de Goiás. O IBC-Br é nacional; o IBCR-GO é "
        "estadual. A desocupação permanece trimestral."
    )
    leia["B7"] = (
        "Nenhum dado foi estimado. Os dados vêm das APIs do IBGE e do Banco Central, e os cálculos "
        "são fórmulas. A aba Controle de Qualidade resume as conferências."
    )
    leia["A8"] = "REVISÕES"
    leia["B8"] = (
        "IBC-Br e IBCR-GO são revisados pelo Banco Central. Uma nova coleta pode alterar "
        "observações passadas dessas séries."
    )
    leia["B9"] = f"Gerada por python -m radar com dados coletados em {data:%d/%m/%Y}."

    fontes = livro["05 Fontes"]
    situacao = {
        2: "60 meses extraídos do SGS 433.",
        3: "60 meses extraídos do SGS 13522.",
        4: "60 meses extraídos da tabela SIDRA 7060 (IPCA mensal e em 12 meses).",
        5: "1.826 dias extraídos do SGS 432.",
        6: "60 meses extraídos do SGS 24364.",
        7: "60 meses extraídos do SGS 24363.",
        8: "60 meses extraídos do SGS 25384.",
        9: "60 meses extraídos do SGS 25383.",
        10: "20 trimestres de uma única extração da tabela SIDRA 6468.",
        11: "Metas anuais do CMN, 2021 a 2025.",
    }
    observacao = {
        2: "Série não revisada após a publicação.",
        3: "Valor oficial, sem cálculo próprio.",
        4: "Área de coleta de Goiânia, não representativa do estado. A série SGS 13255 não trazia "
        "dez/2025 na data da coleta; por isso a fonte é o SIDRA.",
        5: "Meta definida pelo Copom, diferente da taxa Selic efetiva.",
        6: "Sujeita a revisões. A variação mensal usa índices consecutivos.",
        7: "Sujeita a revisões. Usar para comparações com o mesmo mês do ano anterior.",
        8: "Sujeita a revisões. Mais volátil que a série nacional, mesmo com ajuste.",
        9: "Sujeita a revisões. Sazonalidade forte.",
        10: "Pessoas de 14 anos ou mais. O IBGE pode revisar a série ao mudar os pesos.",
        11: "2021=3,75%; 2022=3,50%; 2023=3,25%; 2024=3,00%; 2025=3,00%. Tolerância de 1,5 p.p.",
    }
    for linha in situacao:
        fontes[f"J{linha}"] = situacao[linha]
        fontes[f"L{linha}"] = observacao[linha]
        fontes[f"K{linha}"] = data
    fontes["C4"], fontes["D4"], fontes["E4"] = "SIDRA", 7060, "Goiânia"
    fontes["I4"] = "https://sidra.ibge.gov.br/tabela/7060"
    fontes["I4"].hyperlink = "https://sidra.ibge.gov.br/tabela/7060"
    focus = (
        "IPCA esperado em 12 meses (mediana)",
        "BCB",
        "Expectativas de Mercado (Focus)",
        "ExpectativasMercadoInflacao12Meses",
        "Brasil",
        "%",
        "Diária",
        "Não se aplica",
        "https://dadosabertos.bcb.gov.br/dataset/expectativas-mercado",
        "Última observação de cada mês, série suavizada.",
        data,
        "Usada para calcular o juro real esperado pela equação de Fisher.",
    )
    for coluna, valor in enumerate(focus, start=1):
        _copiar_estilo(fontes.cell(10, coluna), fontes.cell(12, coluna))
        fontes.cell(12, coluna).value = valor
    fontes.row_dimensions[12].height = fontes.row_dimensions[10].height

    qualidade = livro["06 Controle de Qualidade"]
    linhas = [
        ("Período mensal", "60 meses (jan/2021 a dez/2025)", "OK", "Nenhuma."),
        ("Meta Selic diária", "1.826 dias iguais ao SGS 432", "OK", "Nenhuma."),
        ("IPCA Brasil mensal", "60 de 60 valores iguais ao SGS 433", "OK", "Nenhuma."),
        ("IPCA Brasil 12 meses", "60 de 60 valores iguais ao SGS 13522", "OK", "Nenhuma."),
        (
            "IPCA Goiânia",
            "60 de 60 valores da SIDRA 7060",
            "OK",
            "Não representa o estado.",
        ),
        (
            "IBC-Br com e sem ajuste",
            "120 valores da versão vigente na coleta",
            "OK, SUJEITO A REVISÃO",
            "Coletar de novo antes de citar valores recentes.",
        ),
        (
            "IBCR-GO",
            "120 valores da versão vigente na coleta",
            "OK, SUJEITO A REVISÃO",
            "Coletar de novo antes de citar valores recentes.",
        ),
        (
            "Desocupação Brasil e Goiás",
            "40 valores de uma única extração da SIDRA 6468",
            "OK",
            "Comparar com o mesmo trimestre do ano anterior.",
        ),
        ("Dashboard", "Indicadores e textos ligados às bases", "OK", "Nenhuma."),
        ("Causalidade", "Análise descritiva", "OK", "Não inferir causa a partir de correlação."),
    ]
    for i, valores in enumerate(linhas, start=2):
        for coluna, valor in enumerate(valores, start=1):
            qualidade.cell(i, coluna).value = valor


def gerar_planilha(mensal: pd.DataFrame, trimestral: pd.DataFrame, coletado_em: str) -> None:
    livro = openpyxl.load_workbook(PLANILHA_ORIGINAL)
    _preencher_mensal(livro["02 Mensal"], recorte(mensal))
    _preencher_trimestral(livro["03 Trimestral"], recorte(trimestral))
    _atualizar_dashboard(livro, coletado_em)
    _atualizar_documentacao(livro, coletado_em)
    livro.active = 0
    livro.save(PLANILHA_FINAL)
