"""Linha de comando do projeto.

python -m radar            refaz bases, relatórios, gráficos e planilha com os dados locais
python -m radar --coletar  antes disso, baixa de novo as séries oficiais
"""

from __future__ import annotations

import argparse
import json

from radar import analise, conferencia, graficos, planilha
from radar.series import BRUTOS
from radar.tratamento import processar


def main() -> None:
    parser = argparse.ArgumentParser(prog="radar", description="Radar Macroeconômico BR e GO")
    parser.add_argument("--coletar", action="store_true", help="baixa os dados oficiais antes")
    if parser.parse_args().coletar:
        from radar.coleta import coletar

        coletar()

    coletado_em = json.loads((BRUTOS / "coleta.json").read_text(encoding="utf-8"))["coletado_em"]
    mensal, trimestral = processar()
    resultados = conferencia.conferir(mensal, trimestral)
    conferencia.gerar_relatorio(resultados, coletado_em)
    graficos.gerar_graficos(mensal, trimestral)
    analise.gerar_relatorio(mensal, trimestral, coletado_em)
    planilha.gerar_planilha(mensal, trimestral, coletado_em)
    print("Bases, relatórios, gráficos e planilha atualizados.")


if __name__ == "__main__":
    main()
