"""Catálogo das séries usadas no projeto: código, fonte, unidade e nome da coluna."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
BRUTOS = RAIZ / "dados" / "brutos"
TRATADOS = RAIZ / "dados" / "tratados"
RELATORIOS = RAIZ / "relatorios"
FIGURAS = RAIZ / "figuras"
PLANILHA_ORIGINAL = RAIZ / "Macroeconomia Brasil e Goias 20212025.xlsx"
PLANILHA_FINAL = RAIZ / "Radar_Macroeconomico_Brasil_Goias_2021_2025.xlsx"

INICIO = "2021-01-01"
FIM = "2025-12-31"
# A coleta recua um ano para permitir variações sobre dez/2020 e médias anuais de 2020.
INICIO_COLETA = "2020-01-01"


@dataclass(frozen=True)
class SerieSGS:
    """Série do Sistema Gerenciador de Séries Temporais do Banco Central."""

    codigo: int
    coluna: str
    descricao: str


SGS = (
    SerieSGS(433, "ipca_br", "IPCA Brasil, variação mensal (%)"),
    SerieSGS(13522, "ipca_br_12m", "IPCA Brasil, acumulado em 12 meses (%)"),
    SerieSGS(432, "selic_meta", "Meta Selic definida pelo Copom, diária (% a.a.)"),
    SerieSGS(24364, "ibcbr_sa", "IBC-Br com ajuste sazonal (índice)"),
    SerieSGS(24363, "ibcbr", "IBC-Br sem ajuste sazonal (índice)"),
    SerieSGS(25384, "ibcrgo_sa", "IBCR-GO com ajuste sazonal (índice)"),
    SerieSGS(25383, "ibcrgo", "IBCR-GO sem ajuste sazonal (índice)"),
)

# Tabela 7060 (IPCA), município de Goiânia, índice geral.
# Variável 63 = variação mensal; 2265 = acumulado em 12 meses.
SIDRA_IPCA_GOIANIA = "t/7060/n6/5208707/v/63,2265/p/202001-202512/c315/7169"
# Tabela 6468 (PNAD Contínua), taxa de desocupação, Brasil e Goiás.
SIDRA_DESOCUPACAO = "t/6468/n1/all/n3/52/v/4099/p/202001-202504"

# As três consultas abaixo sustentam as explicações (radar/explicacoes.py).
# Tabela 7060: variação (63) e peso (66) dos nove grupos e dos itens mais instáveis.
ITENS_IPCA = {
    7169: "Índice geral",
    7170: "Alimentação e bebidas",
    7445: "Habitação",
    7486: "Artigos de residência",
    7558: "Vestuário",
    7625: "Transportes",
    7660: "Saúde e cuidados pessoais",
    7712: "Despesas pessoais",
    7766: "Educação",
    7786: "Comunicação",
    7171: "Alimentação no domicílio",
    7485: "Energia elétrica",
    7657: "Gasolina",
    7658: "Etanol",
}
GRUPOS = tuple(list(ITENS_IPCA)[1:10])
_CODIGOS = ",".join(map(str, ITENS_IPCA))
SIDRA_ITENS = {
    "sidra_7060_itens_brasil.csv": f"t/7060/n1/all/v/63,66/p/202101-202512/c315/{_CODIGOS}",
    "sidra_7060_itens_goiania.csv": f"t/7060/n6/5208707/v/63,66/p/202101-202512/c315/{_CODIGOS}",
}
# Coeficiente de variação (4103 e 5941): mede a precisão da amostra em cada estado.
SIDRA_ESTADOS = {
    "sidra_6468_estados.csv": "t/6468/n1/all/n3/all/v/4099,4103/p/202101-202504",
    "sidra_6472_renda_estados.csv": "t/6472/n1/all/n3/all/v/5933,5941/p/202101-202504",
}

# Metas e tolerância definidas pelo CMN (% a.a.). A partir de 2025 a meta é contínua.
META_INFLACAO = {2021: 3.75, 2022: 3.50, 2023: 3.25, 2024: 3.00, 2025: 3.00}
TOLERANCIA = 1.5
