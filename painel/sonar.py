"""Leitura da Web API do SonarQube. Nenhum número é calculado ou inventado aqui."""
import os

import httpx

PROJETOS = {"claude": "TCC-CLAUDE", "gemini": "TCC-GEMINI"}
CAMADAS = ["app", "frontend/src", "app/routes", "app/services", "app/repositories", "app/models"]

# chave no Sonar -> rótulo. Nenhuma métrica tem "melhor direção": o painel só descreve.
METRICAS = {
    "alert_status": "Quality Gate",
    "ncloc": "Linhas de código",
    "bugs": "Bugs",
    "vulnerabilities": "Vulnerabilidades",
    "security_hotspots": "Pontos sensíveis de segurança",
    "code_smells": "Code smells",
    "coverage": "Cobertura de testes (%)",
    "duplicated_lines_density": "Duplicação (%)",
    "complexity": "Complexidade ciclomática",
    "cognitive_complexity": "Complexidade cognitiva",
    "sqale_index": "Dívida técnica (min)",
    "sqale_debt_ratio": "Razão da dívida técnica (%)",
    "sqale_rating": "Manutenibilidade (nota)",
    "reliability_rating": "Confiabilidade (nota)",
    "security_rating": "Segurança (nota)",
}
# Contagens que fazem sentido relacionar ao tamanho do código (valor por mil linhas).
NORMALIZAVEIS = ["bugs", "vulnerabilities", "security_hotspots", "code_smells",
                 "complexity", "cognitive_complexity", "sqale_index"]
ESCOPOS = {"geral": "Geral (backend + frontend)", "app": "Backend (app)", "frontend/src": "Frontend (frontend/src)"}


def _cliente() -> httpx.Client:
    return httpx.Client(
        base_url=os.environ.get("SONAR_URL", "http://sonarqube:9000"),
        auth=(os.environ.get("SONAR_TOKEN", ""), ""),
        timeout=30,
    )


def _medidas(cliente: httpx.Client, componente: str) -> dict | None:
    r = cliente.get(
        "/api/measures/component",
        params={"component": componente, "metricKeys": ",".join(METRICAS)},
    )
    if r.status_code == 404:
        return None
    r.raise_for_status()
    return {m["metric"]: m.get("value") for m in r.json()["component"]["measures"]}


def coletar(versao: str) -> dict | None:
    """Retorna None se o projeto ainda não foi analisado."""
    projeto = PROJETOS[versao]
    with _cliente() as cliente:
        medidas = _medidas(cliente, projeto)
        if not medidas:
            return None
        r = cliente.get(
            "/api/issues/search",
            params={"componentKeys": projeto, "resolved": "false", "ps": 500},
        )
        r.raise_for_status()
        problemas = [
            {
                "tipo": i.get("type", ""),
                "severidade": i.get("severity", ""),
                "regra": i.get("rule", ""),
                "arquivo": i.get("component", "").split(":", 1)[-1],
                "linha": i.get("line"),
                "mensagem": i.get("message", ""),
            }
            for i in r.json()["issues"]
        ]
        camadas = {}
        for camada in CAMADAS:
            valores = _medidas(cliente, f"{projeto}:{camada}")
            if valores:
                camadas[camada] = valores
    return {"projeto": projeto, "medidas": medidas, "problemas": problemas, "camadas": camadas}
