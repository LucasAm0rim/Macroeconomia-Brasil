"""Verifica as bases, a planilha e as afirmações fixas dos relatórios."""

import openpyxl
import pandas as pd
import pytest

from radar.conferencia import conferir
from radar.planilha import MENSAL_DADOS
from radar.series import PLANILHA_FINAL, RAIZ
from radar.tratamento import carregar_brutos, compor, montar_mensal, montar_trimestral, recorte

DADOS = carregar_brutos()
MENSAL_COMPLETO = montar_mensal(DADOS)
TRIMESTRAL_COMPLETO = montar_trimestral(DADOS, MENSAL_COMPLETO)
MENSAL, TRIMESTRAL = recorte(MENSAL_COMPLETO), recorte(TRIMESTRAL_COMPLETO)


def test_periodo_completo_e_sem_lacunas():
    assert len(MENSAL) == 60
    assert len(TRIMESTRAL) == 20
    assert not MENSAL.isna().any().any()
    assert not TRIMESTRAL.isna().any().any()


def test_selic_tem_um_valor_por_dia():
    dias = DADOS["selic_meta"]["data"]
    esperado = pd.date_range("2021-01-01", "2025-12-31")
    assert dias.is_unique
    assert set(dias) == set(esperado)


@pytest.mark.parametrize("praca", ["br", "gyn"])
def test_acumulado_oficial_bate_com_a_composicao(praca):
    """O acumulado em 12 meses publicado deve sair das taxas mensais.

    As taxas mensais têm só duas casas, por isso a tolerância de 0,05 p.p.
    """
    mensal = MENSAL_COMPLETO[f"ipca_{praca}"]
    calculado = mensal.rolling(12).apply(compor).loc["2021":]
    oficial = MENSAL[f"ipca_{praca}_12m"]
    assert (calculado - oficial).abs().max() < 0.05


def test_desocupacao_nao_e_interpolada_no_mensal():
    assert not [c for c in MENSAL.columns if "desocupacao" in c]


def test_ipca_e_selic_da_planilha_original_conferem():
    resultados = {r.rotulo: r for r in conferir(MENSAL_COMPLETO, TRIMESTRAL_COMPLETO)}
    for rotulo, resultado in resultados.items():
        if rotulo.startswith(("IPCA", "Meta Selic")):
            assert resultado.diferencas.empty, rotulo


def test_afirmacoes_fixas_dos_textos():
    """Títulos e frases sem número calculado só valem enquanto estas condições valerem."""
    assert (TRIMESTRAL["diferenca_go_br"] < 0).all()
    assert MENSAL["ipca_gyn"].std() > MENSAL["ipca_br"].std()
    assert MENSAL["juro_real_ex_ante"].iloc[0] < 0
    assert MENSAL["juro_real_ex_ante"].iloc[-1] > 10
    media = MENSAL_COMPLETO.groupby(MENSAL_COMPLETO.index.year)[["ibcbr", "ibcrgo"]].mean()
    crescimento = media.loc[2025] / media.loc[2020]
    assert crescimento["ibcrgo"] > crescimento["ibcbr"]
    variacao = MENSAL[["ibcbr_sa_var_mes", "ibcrgo_sa_var_mes"]].std()
    assert variacao["ibcrgo_sa_var_mes"] > variacao["ibcbr_sa_var_mes"]


def test_planilha_final_contem_os_dados_tratados():
    livro = openpyxl.load_workbook(PLANILHA_FINAL)
    mensal, trimestral = livro["02 Mensal"], livro["03 Trimestral"]
    for letra, coluna in MENSAL_DADOS.items():
        valores = [mensal[f"{letra}{i}"].value for i in range(2, 62)]
        assert valores == pytest.approx(MENSAL[coluna].tolist()), coluna
    for letra, coluna in (("D", "desocupacao_br"), ("E", "desocupacao_go")):
        valores = [trimestral[f"{letra}{i}"].value for i in range(2, 22)]
        assert valores == pytest.approx(TRIMESTRAL[coluna].tolist())


def test_planilha_final_nao_tem_celulas_mescladas_sobrepostas():
    for aba in openpyxl.load_workbook(PLANILHA_FINAL):
        faixas = list(aba.merged_cells.ranges)
        for i, a in enumerate(faixas):
            assert all(a.isdisjoint(b) for b in faixas[i + 1 :]), aba.title


def test_links_relativos_da_documentacao_existem():
    import re
    from urllib.parse import unquote

    for nome in ("README.md", "METODOLOGIA_E_FONTES.md", "relatorios/analise.md"):
        arquivo = RAIZ / nome
        for destino in re.findall(r"\]\(<?([^)>#]+)>?\)", arquivo.read_text(encoding="utf-8")):
            if not destino.startswith("http"):
                assert (arquivo.parent / unquote(destino)).exists(), f"{nome}: {destino}"
