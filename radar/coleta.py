"""Baixa as séries oficiais e grava os dados brutos em CSV, sem nenhuma transformação.

Fontes: SGS e Expectativas de Mercado (Banco Central) e SIDRA (IBGE). As APIs são
públicas e não exigem chave.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime

import pandas as pd

from radar.series import (
    BRUTOS,
    FIM,
    INICIO,
    INICIO_COLETA,
    SGS,
    SIDRA_DESOCUPACAO,
    SIDRA_ESTADOS,
    SIDRA_IPCA_GOIANIA,
    SIDRA_ITENS,
)

URL_SGS = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados"
URL_SIDRA = "https://apisidra.ibge.gov.br/values/{consulta}?formato=json"
URL_FOCUS = (
    "https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/"
    "ExpectativasMercadoInflacao12Meses"
)


def baixar_json(url: str, tentativas: int = 4) -> object:
    """Baixa um JSON e tenta de novo, com espera crescente, em falhas temporárias."""
    for tentativa in range(1, tentativas + 1):
        try:
            with urllib.request.urlopen(url, timeout=60) as resposta:
                return json.load(resposta)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as erro:
            if tentativa == tentativas:
                raise RuntimeError(f"Falha ao baixar {url}: {erro}") from erro
            time.sleep(2**tentativa)
    raise AssertionError("inalcançável")


def ler_sgs(registros: list[dict]) -> pd.DataFrame:
    """Converte a resposta do SGS em data (ISO) e valor numérico."""
    df = pd.DataFrame(registros)
    return pd.DataFrame(
        {
            "data": pd.to_datetime(df["data"], format="%d/%m/%Y"),
            "valor": pd.to_numeric(df["valor"]),
        }
    )


def ler_sidra(registros: list[dict]) -> pd.DataFrame:
    """Converte a resposta do SIDRA. O primeiro registro é o cabeçalho.

    O SIDRA usa "...", ".." e "-" para dados indisponíveis, que viram ausentes.
    """
    df = pd.DataFrame(registros[1:])
    return pd.DataFrame(
        {
            "local": df["D1N"],
            "variavel": df["D2C"].astype(int),
            "periodo": df["D3C"],
            "valor": pd.to_numeric(df["V"], errors="coerce"),
        }
    )


def coletar_explicacoes() -> dict[str, str]:
    """Baixa os itens do IPCA e os dados por estado. Devolve arquivo -> endereço."""
    registro = {}
    for nome, consulta in {**SIDRA_ITENS, **SIDRA_ESTADOS}.items():
        url = URL_SIDRA.format(consulta=consulta)
        registros = baixar_json(url)
        df = ler_sidra(registros)
        if nome in SIDRA_ITENS:
            df["item"] = [int(r["D4C"]) for r in registros[1:]]
        df.to_csv(BRUTOS / nome, index=False)
        registro[nome] = url
        print(f"SIDRA: {nome}")
    return registro


def coletar() -> None:
    """Baixa todas as séries e registra quando e de onde vieram."""
    BRUTOS.mkdir(parents=True, exist_ok=True)
    registro: dict[str, str] = {}

    for serie in SGS:
        inicio = INICIO if serie.coluna == "selic_meta" else INICIO_COLETA
        parametros = urllib.parse.urlencode(
            {
                "formato": "json",
                "dataInicial": f"{pd.Timestamp(inicio):%d/%m/%Y}",
                "dataFinal": f"{pd.Timestamp(FIM):%d/%m/%Y}",
            }
        )
        url = f"{URL_SGS.format(codigo=serie.codigo)}?{parametros}"
        nome = f"sgs_{serie.codigo}.csv"
        ler_sgs(baixar_json(url)).to_csv(BRUTOS / nome, index=False)
        registro[nome] = url
        print(f"SGS {serie.codigo}: {serie.descricao}")

    for nome, consulta in (
        ("sidra_7060_goiania.csv", SIDRA_IPCA_GOIANIA),
        ("sidra_6468_desocupacao.csv", SIDRA_DESOCUPACAO),
    ):
        url = URL_SIDRA.format(consulta=consulta)
        ler_sidra(baixar_json(url)).to_csv(BRUTOS / nome, index=False)
        registro[nome] = url
        print(f"SIDRA: {nome}")

    filtro = (
        "Indicador eq 'IPCA' and Suavizada eq 'S' and baseCalculo eq 0 "
        f"and Data ge '{INICIO}' and Data le '{FIM}'"
    )
    parametros = urllib.parse.urlencode(
        {"$filter": filtro, "$select": "Data,Mediana", "$orderby": "Data", "$format": "json"},
        quote_via=urllib.parse.quote,
        safe="$,'",
    )
    url = f"{URL_FOCUS}?{parametros}"
    focus = pd.DataFrame(baixar_json(url)["value"])
    focus.columns = ["data", "mediana"]
    focus.to_csv(BRUTOS / "focus_ipca_12m.csv", index=False)
    registro["focus_ipca_12m.csv"] = url
    print("Focus: mediana do IPCA 12 meses à frente")

    registro |= coletar_explicacoes()
    metadados = {"coletado_em": datetime.now(UTC).isoformat(timespec="seconds"), "urls": registro}
    (BRUTOS / "coleta.json").write_text(
        json.dumps(metadados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
