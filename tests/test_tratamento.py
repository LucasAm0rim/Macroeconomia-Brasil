"""Testes dos cálculos, com casos refeitos à mão."""

import numpy as np
import pandas as pd
import pytest

from radar.analise import testar_diferenca as diferenca_media
from radar.coleta import ler_sgs, ler_sidra
from radar.conferencia import comparar
from radar.graficos import numero
from radar.tratamento import compor, juro_real


def test_compor_multiplica_em_vez_de_somar():
    # 1,10 × 1,10 = 1,21
    assert compor(pd.Series([10.0, 10.0])) == pytest.approx(21.0)


def test_juro_real_usa_fisher():
    # 1,155 / 1,05 = 1,10; a subtração simples daria 10,5
    assert juro_real(15.5, 5.0) == pytest.approx(10.0)


def test_ler_sgs_interpreta_dia_antes_do_mes():
    df = ler_sgs([{"data": "02/01/2021", "valor": "0.25"}])
    assert df["data"].iloc[0] == pd.Timestamp("2021-01-02")
    assert df["valor"].iloc[0] == 0.25


def test_ler_sidra_ignora_cabecalho_e_marca_ausentes():
    cabecalho = {"D1N": "Local", "D2C": "Variável", "D3C": "Período", "V": "Valor"}
    linha = {"D1N": "Goiás", "D2C": "4099", "D3C": "202101"}
    df = ler_sidra([cabecalho, {**linha, "V": "14.0"}, {**linha, "V": "..."}])
    assert len(df) == 2
    assert df["valor"].iloc[0] == 14.0
    assert np.isnan(df["valor"].iloc[1])


def test_comparar_ignora_arredondamento_e_aponta_ausentes():
    planilha = pd.Series([1.00, 2.0, np.nan])
    oficial = pd.Series([1.004, 2.5, 3.0])
    assert list(comparar(planilha, oficial).index) == [1, 2]


def test_diferenca_media_detecta_deslocamento_e_aceita_ruido():
    ruido = pd.Series(np.random.default_rng(1).normal(0, 0.3, 200))
    zero = pd.Series(np.zeros(200))
    assert diferenca_media(ruido + 0.5, zero).p_valor < 0.01
    resultado = diferenca_media(ruido - ruido.mean() + 0.01, zero)
    assert resultado.p_valor > 0.05
    assert resultado.ic[0] < resultado.media < resultado.ic[1]


@pytest.mark.parametrize(
    ("valor", "casas", "texto"),
    [(1234.56, 1, "1.234,6"), (-0.5, 1, "−0,5"), (-0.04, 1, "0,0")],
)
def test_numero_em_pt_br(valor, casas, texto):
    assert numero(valor, casas) == texto
