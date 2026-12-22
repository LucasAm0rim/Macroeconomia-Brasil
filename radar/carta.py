"""Carta de conjuntura em PDF, duas páginas, com números calculados pelo projeto.

    uv run python -m radar --carta

Os gráficos são SVG desenhados aqui. A impressão usa o Chrome ou o Chromium instalado.
"""

from __future__ import annotations

import base64
import shutil
import subprocess
import tempfile
from collections.abc import Sequence
from pathlib import Path

import pandas as pd

from radar.analise import ipca_anual
from radar.explicacoes import Z_95, Estados, Inflacao
from radar.graficos import numero as n
from radar.series import RAIZ, RELATORIOS
from radar.tratamento import compor, recorte

DESTINO = RELATORIOS / "carta_de_conjuntura.pdf"
TINTA, AZUL, OURO, VINHO = "#1c1b19", "#1f2f4d", "#a9823a", "#7a2331"
FIO, CINZA, PAPEL = "#cfc6b4", "#6b655a", "#fbf8f1"


def _fonte(arquivo: str, familia: str, estilo: str = "normal") -> str:
    dados = base64.b64encode((RAIZ / "fontes" / arquivo).read_bytes()).decode()
    return (
        f"@font-face{{font-family:'{familia}';font-style:{estilo};font-weight:200 900;"
        f"src:url(data:font/woff2;base64,{dados}) format('woff2')}}"
    )


def _texto(x, y, conteudo, ancora="start", corpo=10.5, cor=TINTA, peso=400) -> str:
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{ancora}" font-size="{corpo}" '
        f'fill="{cor}" font-weight="{peso}">{conteudo}</text>'
    )


def _svg(largura: int, altura: int, corpo: Sequence[str], rotulo: str) -> str:
    return (
        f'<svg viewBox="0 0 {largura} {altura}" role="img" aria-label="{rotulo}">'
        f"{''.join(corpo)}</svg>"
    )


def _linhas(
    series: list[tuple[str, pd.Series, str, float]],
    limites: tuple[float, float],
    passo: float,
    rotulo: str,
    sufixo: str = "%",
    casas: int = 1,
    faixas: list[tuple[pd.Series, pd.Series, str]] | None = None,
    prefixo: str = "",
) -> str:
    """Gráfico de linhas com o nome e o último valor na ponta de cada uma."""
    esquerda, direita, topo, base = 40, 268, 10, 170
    baixo, alto = limites
    total = len(series[0][1]) - 1
    ano = (total + 1) / 5

    def px(i: float) -> float:
        return esquerda + i / total * (direita - esquerda)

    def py(v: float) -> float:
        return base - (v - baixo) / (alto - baixo) * (base - topo)

    out, marca = [], baixo
    while marca <= alto + 1e-9:
        cor = CINZA if marca == 0 and baixo < 0 else FIO
        out.append(
            f'<line x1="{esquerda}" x2="{direita}" y1="{py(marca):.1f}" y2="{py(marca):.1f}" '
            f'stroke="{cor}" stroke-width=".6"/>'
        )
        out.append(_texto(esquerda - 6, py(marca) + 3.5, n(marca, 0) + sufixo, "end", 9.5, CINZA))
        marca += passo
    for i in range(5):
        out.append(_texto(px(i * ano), base + 15, str(2021 + i), "start", 9.5, CINZA))
    for inferior, superior, cor in faixas or []:
        ida = [f"{px(i):.1f},{py(v):.1f}" for i, v in enumerate(superior)]
        volta = [f"{px(i):.1f},{py(v):.1f}" for i, v in reversed(list(enumerate(inferior)))]
        out.append(f'<polygon points="{" ".join(ida + volta)}" fill="{cor}" opacity=".14"/>')
    for nome, serie, cor, dy in series:
        pontos = " ".join(f"{px(i):.1f},{py(v):.1f}" for i, v in enumerate(serie))
        out.append(f'<polyline points="{pontos}" fill="none" stroke="{cor}" stroke-width="1.8"/>')
        fim = serie.iloc[-1]
        out.append(f'<circle cx="{px(total):.1f}" cy="{py(fim):.1f}" r="2.8" fill="{cor}"/>')
        out.append(_texto(direita + 8, py(fim) + dy, nome, corpo=10, cor=cor, peso=600))
        out.append(_texto(direita + 8, py(fim) + dy + 12, f"{prefixo}{n(fim, casas)}{sufixo}"))
    return _svg(340, 190, out, rotulo)


def _barras(inflacao: Inflacao) -> str:
    out = []
    for i, (item, parcela) in enumerate(inflacao.parcela_itens.items()):
        y, largura = 8 + i * 30, parcela * 440
        cor = "#b9b2a4" if item == "Demais itens" else VINHO
        out.append(_texto(112, y + 13, item, "end", 11.5))
        out.append(f'<rect x="122" y="{y}" width="{largura:.1f}" height="18" fill="{cor}"/>')
        out.append(_texto(130 + largura, y + 13, n(parcela * 100, 0) + "%", corpo=11.5, peso=600))
    return _svg(690, 126, out, "Itens que explicam a diferença entre as inflações")


def _posicoes(estados: Estados) -> str:
    """Todas as unidades da federação na mesma régua, no início e no fim."""
    out = []

    def px(v: float) -> float:
        return 92 + v / 22 * 580

    for marca in range(0, 23, 4):
        out.append(
            f'<line x1="{px(marca):.1f}" x2="{px(marca):.1f}" y1="14" y2="104" stroke="{FIO}" '
            'stroke-width=".6"/>'
        )
        out.append(_texto(px(marca), 120, f"{marca}%", "middle", 9.5, CINZA))
    for y, linha, nome in (
        (38, estados.desocupacao.iloc[0], "1º tri. 2021"),
        (84, estados.desocupacao.iloc[-1], "4º tri. 2025"),
    ):
        out.append(_texto(82, y + 4, nome, "end", 11))
        for local, valor in linha.items():
            if local not in ("Goiás", "Brasil"):
                out.append(
                    f'<circle cx="{px(valor):.1f}" cy="{y}" r="4.5" fill="#b9b2a4" opacity=".6"/>'
                )
        for local, cor, dy in (("Brasil", AZUL, 20), ("Goiás", VINHO, -12)):
            valor = linha[local]
            out.append(f'<circle cx="{px(valor):.1f}" cy="{y}" r="6" fill="{cor}"/>')
            out.append(_texto(px(valor), y + dy, f"{local} {n(valor)}%", "middle", 10.5, cor, 600))
    return _svg(690, 126, out, "Desocupação nas 27 unidades da federação")


def _tabela(cabecalho: list[str], linhas: list[list[str]]) -> str:
    topo = "".join(f"<th>{c}</th>" for c in cabecalho)
    corpo = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in linha) + "</tr>" for linha in linhas)
    return f"<table><thead><tr>{topo}</tr></thead><tbody>{corpo}</tbody></table>"


def montar(
    mensal: pd.DataFrame, trimestral: pd.DataFrame, inflacao: Inflacao, estados: Estados
) -> str:
    m, t = recorte(mensal), recorte(trimestral)
    itens, volateis = inflacao.parcela_itens, list(inflacao.peso_medio.index)
    crescimento, relativa = estados.crescimento_renda, estados.renda_relativa
    media = mensal.groupby(mensal.index.year)[["ibcbr", "ibcrgo"]].mean()
    atividade = (media.loc[2025] / media.loc[2020] - 1) * 100
    indice = mensal[["ibcbr_sa", "ibcrgo_sa"]].rolling(3).mean()
    indice = recorte(indice / mensal.loc["2020", ["ibcbr_sa", "ibcrgo_sa"]].mean() * 100)
    renda, margem = estados.renda, estados.erro_renda * Z_95
    destaques = [
        (n(itens[volateis].sum() * 100, 0) + "%", "da diferença mensal de inflação vem de três preços"),
        (n(m.juro_real_ex_ante.iloc[-1]) + "%", "juro real esperado no fim de 2025"),
        (n(t.desocupacao_go.iloc[-1]) + "%", "desocupação em Goiás; Brasil, " + n(t.desocupacao_br.iloc[-1]) + "%"),
        ("+" + n(crescimento["Goiás"]) + "%", "renda real em Goiás; Brasil, +" + n(crescimento["Brasil"]) + "%"),
    ]  # fmt: skip
    caixas = "".join(f"<div><b>{v}</b><span>{r}</span></div>" for v, r in destaques)
    css = (
        _fonte("playfair-display-latin-wght-normal.woff2", "Playfair")
        + _fonte("source-serif-4-latin-wght-normal.woff2", "Fonte Texto")
        + _fonte("source-serif-4-latin-wght-italic.woff2", "Fonte Texto", "italic")
        + f"""
@page{{size:A4;margin:0}}*{{box-sizing:border-box}}
body{{margin:0;font:400 10.6pt/1.45 'Fonte Texto';color:{TINTA};-webkit-print-color-adjust:exact}}
.p{{width:210mm;height:297mm;padding:15mm 18mm 12mm;background:{PAPEL};position:relative}}
.p+.p{{page-break-before:always}}
.k{{display:flex;justify-content:space-between;font-size:9.5pt;color:{CINZA};border-bottom:.6pt solid {TINTA};padding-bottom:2.4mm}}
h1{{font:500 30pt/1.12 Playfair;margin:7mm 0 3mm;color:{AZUL};font-feature-settings:"lnum"}}
.d{{font-style:italic;font-size:12.6pt;line-height:1.42;margin:0 0 6mm;max-width:166mm}}
.b{{display:grid;grid-template-columns:repeat(4,1fr);gap:4mm;border-top:.6pt solid {FIO};border-bottom:.6pt solid {FIO};padding:3mm 0;margin-bottom:5mm}}
.b b{{display:block;font:500 19pt/1.2 Playfair;color:{AZUL};font-feature-settings:"lnum"}}
.b span{{display:block;font-size:9.4pt;line-height:1.35;color:{CINZA}}}
h2{{font:600 13.6pt/1.25 Playfair;color:{AZUL};margin:5mm 0 1.4mm}}p{{margin:0 0 2.2mm}}
table{{width:100%;border-collapse:collapse;font-size:9.7pt;font-feature-settings:"lnum","tnum"}}
th{{font-weight:600;text-align:right;border-bottom:.8pt solid {TINTA};padding:1mm 0}}td{{text-align:right;border-bottom:.4pt solid {FIO};padding:1.1mm 0}}
th+th,td+td{{padding-left:2.2mm;white-space:nowrap}}th:first-child,td:first-child{{text-align:left}}
svg{{width:100%;display:block;font-family:'Fonte Texto'}}
.g{{display:grid;grid-template-columns:1fr 1fr;gap:8mm}}
.f{{position:absolute;left:18mm;right:18mm;bottom:10mm;font-size:8.6pt;line-height:1.4;color:{CINZA};border-top:.6pt solid {FIO};padding-top:2mm}}
"""
    )
    ms, mt = (estados.desocupacao[uf].iloc[-1] for uf in ("Mato Grosso do Sul", "Mato Grosso"))
    peso = inflacao.peso_medio.loc[["Gasolina", "Etanol"]].sum()
    pesos, desvios = inflacao.peso_medio, inflacao.desvio_item
    tabela_itens = _tabela(
        ["", "Peso GYN", "BR", "DP GYN", "BR"],
        [
            [i, *(n(v) for v in (pesos.gyn[i], pesos.br[i], desvios.gyn[i], desvios.br[i]))]
            for i in volateis
        ],
    )
    anos = ipca_anual(mensal)
    tabela_anos = _tabela(
        ["", *[str(a) for a in anos.index]],
        [
            ["Goiânia", *[n(v) + "%" for v in anos.ipca_gyn]],
            ["Brasil", *[n(v) + "%" for v in anos.ipca_br]],
            ["Diferença", *[n(v) for v in anos.ipca_gyn - anos.ipca_br]],
        ],
    )
    return f"""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Goiás e o Brasil, 2021 a 2025</title><style>{css}</style>
<section class="p"><div class="k"><span>Carta de conjuntura</span><span>Lucas Souza Amorim, dezembro de 2026</span></div>
<h1>Goiás e o Brasil, 2021 a 2025</h1>
<p class="d">Em cinco anos, a renda do trabalho em Goiás alcançou a nacional. O desemprego menor é antigo, e a inflação mais instável de Goiânia vem de três preços.</p>
<div class="b">{caixas}</div>
<h2>A mesma inflação, por um caminho mais acidentado</h2>
<p>Goiânia acumulou {n(compor(m.ipca_gyn))}% de inflação no período, e o país, {n(compor(m.ipca_br))}%. A diferença média mensal não é estatisticamente distinta de zero. Já a oscilação mensal foi {n(m.ipca_gyn.std() / m.ipca_br.std())} vez a nacional.</p>
<div class="g"><div>{_linhas([("Brasil", m.ipca_br_12m, AZUL, 14), ("Goiânia", m.ipca_gyn_12m, VINHO, -14)], (0, 14), 2, "IPCA em 12 meses")}</div>
<div><p>A decomposição por item mostra a origem. Combustíveis pesam {n(peso.gyn)}% no orçamento do goianiense, contra {n(peso.br)}% na média do país, e os preços de gasolina, etanol e energia elétrica variam mais na cidade.</p><p>Quando a inflação de Goiânia se descola num mês, vale olhar primeiro o posto e a conta de luz.</p></div></div>
<h2>De onde vem a diferença mensal</h2>{_barras(inflacao)}
<div class="g"><div><h2>Peso e oscilação</h2>{tabela_itens}</div><div><h2>Inflação no ano</h2>{tabela_anos}</div></div>
<p style="margin-top:4mm">Sem os três itens, o desvio-padrão mensal em Goiânia cairia de {n(inflacao.desvio["gyn"], 2)} para {n(inflacao.desvio_sem_volateis["gyn"], 2)} p.p., perto dos {n(inflacao.desvio_sem_volateis["br"], 2)} p.p. do país.</p>
<div class="f">As barras mostram a parcela de cada item na variância da diferença mensal entre o IPCA de Goiânia (GYN) e o nacional (BR). Peso em % do orçamento; DP é o desvio-padrão da variação mensal, em p.p. O índice de Goiânia cobre a área de coleta do município, não o estado. Análise descritiva: não prova causa e efeito.</div></section>
<section class="p"><div class="k"><span>Goiás e o Brasil, 2021 a 2025</span><span>2</span></div>
<h2>Desemprego menor, mas na mesma posição</h2>
<p>A desocupação em Goiás ficou abaixo da nacional nos {len(estados.z)} trimestres, e em {estados.trimestres_significativos} deles a diferença supera a margem de erro. Isso não é um avanço recente: o estado tinha a {estados.posicao.iloc[0]}ª menor taxa do país em 2021 e terminou na {estados.posicao.iloc[-1]}ª. Mato Grosso ({n(mt)}%) e Mato Grosso do Sul ({n(ms)}%) foram além.</p>
{_posicoes(estados)}
<div class="g"><div><h2>A renda alcançou a nacional</h2>
{_linhas([("Goiás", renda["Goiás"], VINHO, -10), ("Brasil", renda["Brasil"], AZUL, 16)], (2800, 4200), 200, "Rendimento médio real", "", 0, [(renda[u] - margem[u], renda[u] + margem[u], c) for u, c in (("Goiás", VINHO), ("Brasil", AZUL))], "R$ ")}
<p>O rendimento médio real era {n(relativa.loc[2021] * 100, 0)}% do nacional em 2021 e chegou a {n(relativa.loc[2025] * 100, 0)}% em 2025. As faixas mostram a margem de erro: hoje os dois estão empatados.</p></div>
<div><h2>A atividade cresceu mais</h2>
{_linhas([("Goiás", indice.ibcrgo_sa, VINHO, 0), ("Brasil", indice.ibcbr_sa, AZUL, 0)], (95, 130), 5, "Atividade econômica, 2020 = 100", "")}
<p>Entre as médias de 2020 e 2025, o indicador do Banco Central subiu {n(atividade.ibcrgo)}% em Goiás e {n(atividade.ibcbr)}% no país. A série goiana oscila muito, e 2020 foi um ano deprimido.</p></div></div>
<h2>O aperto monetário</h2>
<div class="g"><div>{_linhas([("Meta Selic", m.selic_fim_mes, AZUL, -2), ("Juro real", m.juro_real_ex_ante, OURO, -2)], (-4, 16), 4, "Selic e juro real esperado")}</div>
<div><p>A Selic foi de {n(m.selic_fim_mes.iloc[0], 0)}% a {n(m.selic_fim_mes.iloc[-1], 0)}% ao ano. Descontada a inflação que o mercado esperava, o juro real passou de {n(m.juro_real_ex_ante.min())}% a {n(m.juro_real_ex_ante.iloc[-1])}%.</p><p><b>O que acompanhar:</b> se a renda em Goiás resiste a esse juro, e se os combustíveis voltam a separar a inflação de Goiânia da nacional.</p></div></div>
<div class="f">Fontes: IBGE (IPCA, SIDRA 7060; PNAD Contínua, SIDRA 6468 e 6472) e Banco Central (SGS e Focus). Renda a preços da última divulgação. Atividade: média móvel de três meses, média de 2020 = 100. Dados e código: github.com/LucasAm0rim/Macroeconomia-Brasil.</div></section></html>"""


def gerar_carta(
    mensal: pd.DataFrame, trimestral: pd.DataFrame, inflacao: Inflacao, estados: Estados
) -> None:
    nomes = ("google-chrome", "chromium", "chrome")
    chrome = next(filter(None, map(shutil.which, nomes)), None)
    if chrome is None:
        raise SystemExit("A carta em PDF precisa do Chrome ou do Chromium instalado.")
    with tempfile.TemporaryDirectory() as pasta:
        origem = Path(pasta) / "carta.html"
        origem.write_text(montar(mensal, trimestral, inflacao, estados), encoding="utf-8")
        comando = [
            chrome,
            "--headless",
            "--no-sandbox",
            "--no-pdf-header-footer",
            f"--print-to-pdf={DESTINO}",
            origem.as_uri(),
        ]
        subprocess.run(comando, check=True, capture_output=True, timeout=90)
    print(f"{DESTINO.name} gerada.")
