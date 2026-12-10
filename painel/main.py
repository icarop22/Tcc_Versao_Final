"""Painel comparativo: infraestrutura neutra, fora das duas versões avaliadas."""
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel

import historico
import relatorios
import sonar
from glossario import GLOSSARIO

app = FastAPI(title="Painel de qualidade", docs_url=None, redoc_url=None, openapi_url=None)


class Testes(BaseModel):
    aprovados: int
    total: int


class Execucao(BaseModel):
    codigo: str | None = None
    testes: Testes | None = None


class Pedido(BaseModel):
    execucao: str | None = None
    versoes: dict[str, Execucao] = {}


@app.get("/")
def pagina():
    return FileResponse(Path(__file__).parent / "index.html")


@app.post("/api/coletar")
def coletar(pedido: Pedido | None = None):
    pedido = pedido or Pedido()
    resultado = {}
    for versao in sonar.PROJETOS:
        try:
            dados = sonar.coletar(versao)
        except httpx.HTTPError as erro:
            raise HTTPException(502, f"Não foi possível ler o SonarQube: {erro}. Confira se ele está no ar e o SONAR_TOKEN.")
        if dados is None:
            resultado[versao] = "ainda não analisado"
            continue
        anterior = historico.ultima(versao) or {}
        info = pedido.versoes.get(versao)
        dados["execucao"] = pedido.execucao or anterior.get("execucao")
        dados["codigo"] = (info and info.codigo) or anterior.get("codigo")
        dados["testes"] = (info.testes.model_dump() if info and info.testes else anterior.get("testes"))
        novo = any(dados[k] != anterior.get(k) for k in ("execucao", "medidas", "problemas"))
        if novo:
            historico.gravar(versao, dados)
        resultado[versao] = "coletado" if novo else "sem mudanças"
    return resultado


@app.get("/api/dados")
def dados():
    return {
        "metricas": {k: {"rotulo": r} for k, r in sonar.METRICAS.items()},
        "normalizaveis": sonar.NORMALIZAVEIS,
        "escopos": sonar.ESCOPOS,
        "glossario": [{"grupo": g, "itens": [{"titulo": a, "texto": b} for a, b in itens]} for g, itens in GLOSSARIO],
        "historico": {v: historico.listar(v) for v in sonar.PROJETOS},
    }


@app.get("/relatorio/{nome}.{formato}")
def relatorio(nome: str, formato: str):
    if (nome, formato) == ("glossario", "md"):
        return Response(relatorios.gerar_glossario_md(), media_type="text/markdown; charset=utf-8",
                        headers={"Content-Disposition": 'attachment; filename="GLOSSARIO_SONAR.md"'})
    versoes = {"claude": ["claude"], "gemini": ["gemini"], "comparativo": ["claude", "gemini"],
               "graficos": ["claude", "gemini"]}.get(nome)
    formatos = ("zip",) if nome == "graficos" else ("pdf", "csv")
    if versoes is None or formato not in formatos:
        raise HTTPException(404, "Relatório inexistente")
    coletas = {v: historico.ultima(v) for v in versoes}
    if not all(coletas.values()):
        raise HTTPException(409, "Ainda não há análise coletada. Rode analisar.ps1 e tente de novo.")
    if formato == "pdf":
        conteudo, tipo = relatorios.gerar_pdf(coletas), "application/pdf"
    elif formato == "zip":
        conteudo, tipo = relatorios.gerar_graficos_zip(coletas), "application/zip"
    else:
        conteudo, tipo = relatorios.gerar_csv(coletas), "text/csv; charset=utf-8"
    cabecalho = {"Content-Disposition": f'attachment; filename="relatorio-{nome}.{formato}"'}
    return Response(conteudo, media_type=tipo, headers=cabecalho)
