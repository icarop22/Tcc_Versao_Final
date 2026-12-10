"""Relatórios em CSV, PDF e gráficos (SVG) a partir das coletas gravadas.

Texto apenas descritivo: nenhum relatório aponta "melhor" ou "pior"; as métricas têm pesos
diferentes e os totais absolutos dependem do tamanho do código."""
import csv
import io
import zipfile
from collections import Counter
from xml.sax.saxutils import escape

from reportlab.graphics import renderSVG
from reportlab.graphics.charts.barcharts import HorizontalBarChart
from reportlab.graphics.shapes import Drawing, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from glossario import GLOSSARIO
from sonar import ESCOPOS, METRICAS, NORMALIZAVEIS

NOMES = {"claude": "Claude", "gemini": "Gemini"}
CORES = {"claude": colors.HexColor("#b45309"), "gemini": colors.HexColor("#1d4ed8")}
ORDEM_ESCOPOS = ["geral", "app", "frontend/src"]
GRAFICOS = ["ncloc", "bugs", "vulnerabilities", "security_hotspots", "code_smells", "sqale_index",
            "complexity", "cognitive_complexity", "duplicated_lines_density", "coverage"]
LIMITES = (
    "Limitações: houve uma única geração por ferramenta, sem repetição, portanto as diferenças "
    "não têm significância estatística. A análise estática cobre backend (app) e frontend (frontend/src) "
    "de cada versão; a cobertura reportada refere-se aos testes automatizados do backend (pytest-cov), "
    "enquanto o frontend é validado pelos testes ponta a ponta (Playwright). "
    "Alertas do SonarQube são indícios, não defeitos confirmados. O relatório descreve as medições e "
    "não classifica nenhuma ferramenta como superior."
)


def formatar(chave: str, valor) -> str:
    if valor is None:
        return "—"
    if chave == "alert_status":
        return {"OK": "Aprovado", "ERROR": "Reprovado"}.get(valor, valor)
    if chave.endswith("_rating"):
        return "ABCDE"[int(float(valor)) - 1]
    return str(valor).replace(".", ",")


def medidas_do_escopo(coleta: dict | None, escopo: str) -> dict:
    if not coleta:
        return {}
    return coleta["medidas"] if escopo == "geral" else coleta.get("camadas", {}).get(escopo, {})


def por_mil(medidas: dict, chave: str) -> float | None:
    """Contagem dividida pelas linhas de código, vezes mil. Cálculo do painel, não do SonarQube."""
    try:
        ncloc = float(medidas["ncloc"])
        valor = float(medidas[chave])
    except (KeyError, TypeError, ValueError):
        return None
    return valor / ncloc * 1000 if ncloc else None


def _num(v: float | None) -> str:
    return "—" if v is None else f"{v:.1f}".replace(".", ",")


def _escopos_com_dados(coletas: dict) -> list[str]:
    return [e for e in ORDEM_ESCOPOS if any(medidas_do_escopo(c, e) for c in coletas.values())]


def _testes(coleta) -> str:
    t = (coleta or {}).get("testes")
    return f"{t['aprovados']}/{t['total']}" if t else "—"


def gerar_csv(coletas: dict) -> str:
    saida = io.StringIO()
    escritor = csv.writer(saida, delimiter=";")
    escritor.writerow(["escopo", "métrica"] + [NOMES[v] for v in coletas])
    for chave_info, rotulo in (("data", "Data da coleta"), ("codigo", "Versão do código")):
        escritor.writerow(["—", rotulo] + [(c or {}).get(chave_info, "") for c in coletas.values()])
    escritor.writerow(["—", "Testes independentes (aprovados/total)"] + [_testes(c) for c in coletas.values()])
    for escopo in _escopos_com_dados(coletas):
        for chave, rotulo in METRICAS.items():
            valores = [medidas_do_escopo(c, escopo).get(chave) for c in coletas.values()]
            if all(v is None for v in valores):
                continue
            escritor.writerow([ESCOPOS[escopo], rotulo] + [formatar(chave, v) for v in valores])
        for chave in NORMALIZAVEIS:
            valores = [por_mil(medidas_do_escopo(c, escopo), chave) for c in coletas.values()]
            if all(v is None for v in valores):
                continue
            escritor.writerow([ESCOPOS[escopo], f"{METRICAS[chave]} por mil linhas"] + [_num(v) for v in valores])
    return "﻿" + saida.getvalue()


def gerar_glossario_md() -> str:
    linhas = ["# O que o SonarQube mede (explicação, sem juízo de valor)", ""]
    for grupo, itens in GLOSSARIO:
        linhas += [f"## {grupo}", ""]
        linhas += [f"- **{titulo}.** {texto}" for titulo, texto in itens]
        linhas.append("")
    return "\n".join(linhas)


def _tabela(linhas, larguras) -> Table:
    estilo = getSampleStyleSheet()["BodyText"]
    t = Table([[Paragraph(escape(str(c)), estilo) for c in linha] for linha in linhas], colWidths=larguras, repeatRows=1)
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#c9ced6")),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eef0f3")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


def _rotulo_barra(v) -> str:
    return f"{v:.0f}" if float(v).is_integer() else f"{v:.1f}"


def _grafico(titulo: str, valores: dict) -> Drawing | None:
    """valores: {versao: número ou None}. Devolve None quando não há nada a mostrar."""
    if all(v is None for v in valores.values()):
        return None
    desenho = Drawing(480, 70)
    desenho.add(String(0, 60, titulo, fontSize=9, fontName="Helvetica-Bold"))
    grafico = HorizontalBarChart()
    grafico.x, grafico.y, grafico.width, grafico.height = 60, 5, 380, 48
    versoes = list(valores)
    grafico.data = [[float(valores[v] or 0) for v in versoes]]
    grafico.categoryAxis.categoryNames = [NOMES[v] for v in versoes]
    grafico.valueAxis.valueMin = 0
    grafico.valueAxis.valueMax = max(max(grafico.data[0]) * 1.15, 1)
    grafico.valueAxis.visible = False
    grafico.barLabelFormat = _rotulo_barra
    grafico.barLabels.dx = 14
    grafico.barLabels.fontSize = 8
    for i, versao in enumerate(versoes):
        grafico.bars[(0, i)].fillColor = CORES[versao]
    desenho.add(grafico)
    return desenho


def graficos_do_escopo(coletas: dict, escopo: str) -> list[tuple[str, Drawing]]:
    """Lista (nome do arquivo, desenho) para o escopo. Métricas sem valor no escopo são omitidas."""
    base = escopo.replace("/", "_")
    saida = []
    for chave in GRAFICOS:
        d = _grafico(f"{METRICAS[chave]}", {v: _f(medidas_do_escopo(c, escopo).get(chave)) for v, c in coletas.items()})
        if d:
            saida.append((f"{base}_{chave}.svg", d))
    for chave in NORMALIZAVEIS:
        d = _grafico(f"{METRICAS[chave]} por mil linhas", {v: por_mil(medidas_do_escopo(c, escopo), chave) for v, c in coletas.items()})
        if d:
            saida.append((f"{base}_{chave}_por_mil.svg", d))
    return saida


def _f(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def gerar_graficos_zip(coletas: dict) -> bytes:
    saida = io.BytesIO()
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        for escopo in _escopos_com_dados(coletas):
            for nome, desenho in graficos_do_escopo(coletas, escopo):
                z.writestr(nome, renderSVG.drawToString(desenho))
    return saida.getvalue()


def descrever(coleta: dict) -> list[str]:
    """Frases descritivas (sem juízo) sobre o sistema inteiro."""
    m = coleta["medidas"]
    n = lambda k: float(m.get(k) or 0)
    kloc = n("ncloc") / 1000 or 1
    return [
        f"Achados (bugs + vulnerabilidades + code smells): {(n('bugs') + n('vulnerabilities') + n('code_smells')) / kloc:.1f} por mil linhas.",
        f"Complexidade cognitiva: {n('cognitive_complexity') / kloc:.0f} por mil linhas.",
        "Cada achado é um indício apontado por regra automática e deve ser revisado manualmente.",
    ]


def _resumo_problemas(problemas: list[dict]) -> list[list]:
    contagem = Counter((p["tipo"], p["severidade"]) for p in problemas)
    return [["Tipo", "Severidade", "Quantidade"]] + [[t, s, q] for (t, s), q in sorted(contagem.items())]


def _regras(problemas: list[dict], topo: int = 10) -> list[list]:
    contagem = Counter(p["regra"] for p in problemas if p.get("regra"))
    return [["Regra", "Ocorrências"]] + [[r, q] for r, q in contagem.most_common(topo)]


def gerar_pdf(coletas: dict) -> bytes:
    """Uma versão em `coletas`: relatório individual. Duas: comparativo."""
    est = getSampleStyleSheet()
    p = lambda texto, estilo="BodyText": Paragraph(escape(texto), est[estilo])
    comparativo = len(coletas) == 2
    titulo = "Relatório comparativo: Claude × Gemini" if comparativo else f"Relatório individual: {NOMES[next(iter(coletas))]}"
    itens = [p(titulo, "Title"),
             p("Sistema de agendamento de apresentações de TCC: backend (Python/FastAPI) e frontend (React/TypeScript). "
               "Fonte: SonarQube (Web API). As explicações dos indicadores estão no final do documento.")]

    ident = [["Versão", "Projeto", "Data da coleta", "Versão do código", "Testes independentes"]]
    ident += [[NOMES[v], c["projeto"], c["data"], c.get("codigo", "—"), _testes(c)] for v, c in coletas.items()]
    itens += [p("Identificação", "Heading2"), _tabela(ident, [70, 100, 110, 110, 90])]

    larguras = [220] + [100] * len(coletas)
    for escopo in _escopos_com_dados(coletas):
        itens.append(p(ESCOPOS[escopo], "Heading2"))
        linhas = [["Métrica"] + [NOMES[v] for v in coletas]]
        for chave, rotulo in METRICAS.items():
            valores = [medidas_do_escopo(c, escopo).get(chave) for c in coletas.values()]
            if any(v is not None for v in valores):
                linhas.append([rotulo] + [formatar(chave, v) for v in valores])
        for chave in NORMALIZAVEIS:
            valores = [por_mil(medidas_do_escopo(c, escopo), chave) for c in coletas.values()]
            if any(v is not None for v in valores):
                linhas.append([f"{METRICAS[chave]} por mil linhas"] + [_num(v) for v in valores])
        itens.append(_tabela(linhas, larguras))
        if comparativo:
            itens.append(p(f"Gráficos: {ESCOPOS[escopo]}", "Heading3"))
            itens += [d for _, d in graficos_do_escopo(coletas, escopo)]

    for versao, coleta in coletas.items():
        itens.append(PageBreak())
        itens.append(p(f"Problemas identificados: {NOMES[versao]}", "Heading2"))
        probs = coleta["problemas"]
        if probs:
            itens += [p("Resumo por tipo e severidade", "Heading3"), _tabela(_resumo_problemas(probs), [120, 120, 100]),
                      p("Regras mais frequentes", "Heading3"), _tabela(_regras(probs), [250, 100]),
                      p("Lista (até 100 primeiros)", "Heading3")]
            tabela = [["Tipo", "Severidade", "Arquivo:linha", "Mensagem"]]
            tabela += [[i["tipo"], i["severidade"], f"{i['arquivo']}:{i['linha'] or ''}", i["mensagem"]] for i in probs[:100]]
            itens.append(_tabela(tabela, [75, 65, 140, 205]))
        else:
            itens.append(p("Nenhum problema em aberto."))
        itens.append(p("Leitura descritiva", "Heading3"))
        itens += [p("• " + f) for f in descrever(coleta)]

    itens += [PageBreak(), p("Como ler os indicadores", "Heading1")]
    for grupo, lista in GLOSSARIO:
        itens.append(p(grupo, "Heading3"))
        itens += [p(f"{titulo_}. {texto}") for titulo_, texto in lista]
    itens += [Spacer(1, 12), p(LIMITES, "Italic")]

    saida = io.BytesIO()
    SimpleDocTemplate(saida, pagesize=A4, leftMargin=40, rightMargin=40, title=titulo).build(itens)
    return saida.getvalue()
