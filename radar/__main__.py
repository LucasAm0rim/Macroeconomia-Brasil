"""Linha de comando do projeto.

python -m radar            refaz bases, relatórios, gráficos e planilha com os dados locais
python -m radar --coletar  antes disso, baixa de novo as séries oficiais
python -m radar --carta    refaz também a carta de conjuntura em PDF
"""

from __future__ import annotations

import argparse
import json

from radar import analise, conferencia, explicacoes, graficos, planilha
from radar.series import BRUTOS
from radar.tratamento import processar


def main() -> None:
    parser = argparse.ArgumentParser(prog="radar", description="Radar Macroeconômico BR e GO")
    parser.add_argument("--coletar", action="store_true", help="baixa os dados oficiais antes")
    parser.add_argument("--carta", action="store_true", help="refaz também a carta em PDF (Chrome)")
    argumentos = parser.parse_args()
    if argumentos.coletar:
        from radar.coleta import coletar

        coletar()

    coletado_em = json.loads((BRUTOS / "coleta.json").read_text(encoding="utf-8"))["coletado_em"]
    mensal, trimestral = processar()
    resultados = conferencia.conferir(mensal, trimestral)
    conferencia.gerar_relatorio(resultados, coletado_em)
    inflacao, estados = explicacoes.explicar_inflacao(), explicacoes.comparar_estados()
    explicacoes.gravar(inflacao, estados)
    graficos.gerar_graficos(mensal, trimestral, inflacao, estados)
    analise.gerar_relatorio(mensal, trimestral, inflacao, estados, coletado_em)
    planilha.gerar_planilha(mensal, trimestral, inflacao, estados, coletado_em)
    if argumentos.carta:
        from radar.carta import gerar_carta

        gerar_carta(mensal, trimestral, inflacao, estados)
    print("Bases, relatórios, gráficos e planilha atualizados.")


if __name__ == "__main__":
    main()
