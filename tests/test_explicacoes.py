"""A decomposição da inflação, as margens de erro e a carta."""

import numpy as np
import pandas as pd
import pytest
from openpyxl import load_workbook

from radar.carta import montar
from radar.explicacoes import comparar_estados, explicar_inflacao, parcelas
from radar.graficos import numero
from radar.series import GRUPOS, ITENS_IPCA, PLANILHA_FINAL, RAIZ
from radar.tratamento import carregar_brutos, montar_mensal, montar_trimestral, recorte

DADOS = carregar_brutos()
MENSAL = montar_mensal(DADOS)
TRIMESTRAL = montar_trimestral(DADOS, MENSAL)
INFLACAO, ESTADOS = explicar_inflacao(), comparar_estados()


def test_parcelas_somam_um_e_seguem_a_conta_a_mao():
    # Partes independentes com variâncias 4 e 1: a primeira explica 80%.
    a, b = pd.Series([2.0, -2, 2, -2]), pd.Series([1.0, 1, -1, -1])
    resultado = parcelas(pd.DataFrame({"a": a, "b": b}), a + b)
    assert resultado["a"] == pytest.approx(0.8)
    assert resultado.sum() == pytest.approx(1)


@pytest.mark.parametrize("contribuicao", [INFLACAO.contribuicao_br, INFLACAO.contribuicao_gyn])
def test_grupos_somam_o_indice_oficial(contribuicao):
    """Os nove grupos reproduzem o IPCA publicado, a menos do arredondamento."""
    grupos = contribuicao[[ITENS_IPCA[g] for g in GRUPOS]].sum(axis=1)
    assert (grupos - contribuicao["Índice geral"]).abs().max() < 0.01


def test_itens_e_series_principais_vem_da_mesma_inflacao():
    m = recorte(MENSAL)
    assert INFLACAO.contribuicao_br["Índice geral"].to_numpy() == pytest.approx(m["ipca_br"])
    assert INFLACAO.contribuicao_gyn["Índice geral"].to_numpy() == pytest.approx(m["ipca_gyn"])


def test_parcelas_da_diferenca_fecham():
    assert INFLACAO.parcela_itens.sum() == pytest.approx(1)
    assert INFLACAO.parcela_grupos.sum() == pytest.approx(1, abs=0.01)


def test_desocupacao_por_estado_e_a_mesma_da_base_trimestral():
    t = recorte(TRIMESTRAL)
    assert ESTADOS.desocupacao["Goiás"].to_numpy() == pytest.approx(t["desocupacao_go"])
    assert ESTADOS.desocupacao["Brasil"].to_numpy() == pytest.approx(t["desocupacao_br"])
    assert ESTADOS.desocupacao.shape == (20, 28)
    assert not ESTADOS.renda.isna().any().any()


def test_afirmacoes_fixas_sobre_goias():
    """Frases sem número calculado nos textos, títulos e gráficos."""
    assert ESTADOS.posicao.iloc[0] == ESTADOS.posicao.iloc[-1] == 9
    assert list(ESTADOS.z.index[ESTADOS.z > -1.96].astype(str)) == ["2021Q1"]
    for vizinho in ("Mato Grosso", "Mato Grosso do Sul"):
        assert ESTADOS.desocupacao[vizinho].iloc[-1] < ESTADOS.desocupacao["Goiás"].iloc[-1]
    # Desde 2023, a renda de Goiás e a do Brasil não se distinguem estatisticamente.
    renda, erro = ESTADOS.renda.loc["2023":], ESTADOS.erro_renda.loc["2023":]
    z = (renda["Goiás"] - renda["Brasil"]) / np.hypot(erro["Goiás"], erro["Brasil"])
    assert (z.abs() < 1.96).all()
    # Os três itens oscilam mais em Goiânia, e os combustíveis pesam mais.
    assert (INFLACAO.desvio_item["gyn"] > INFLACAO.desvio_item["br"]).all()
    combustiveis = INFLACAO.peso_medio.loc[["Gasolina", "Etanol"]]
    assert (combustiveis["gyn"] > combustiveis["br"]).all()


def test_planilha_traz_as_abas_novas_com_formulas():
    livro = load_workbook(PLANILHA_FINAL)
    itens, estados = livro["07 Itens do IPCA"], livro["08 Goiás e Brasil"]
    assert itens["K63"].value.startswith("=SUMPRODUCT")
    assert estados["G2"].value.startswith("=F2/SQRT")
    assert [estados[f"I{i}"].value for i in range(2, 22)] == ESTADOS.posicao.tolist()


def test_carta_e_readme_citam_os_numeros_calculados():
    carta = montar(MENSAL, TRIMESTRAL, INFLACAO, ESTADOS)
    readme = (RAIZ / "README.md").read_text(encoding="utf-8")
    tres = INFLACAO.parcela_itens.drop("Demais itens").sum() * 100
    for texto in (carta, readme):
        for valor in (
            numero(tres, 0) + "%",
            numero(ESTADOS.crescimento_renda["Goiás"]) + "%",
            numero(ESTADOS.crescimento_renda["Brasil"]) + "%",
        ):
            assert valor in texto, valor
    assert carta.count('<section class="p">') == 2
