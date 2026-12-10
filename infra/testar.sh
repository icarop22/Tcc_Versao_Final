#!/bin/sh
# Executado do mesmo modo nas duas versões, dentro de um container descartável.
# /codigo = pasta da versão; /suite = suíte independente (comum/tests).
set -u
export PYTHONDONTWRITEBYTECODE=1
cd /codigo
pip install -q --root-user-action=ignore -r requirements.txt pytest pytest-cov httpx
mkdir -p .analise
printf '[run]\nsource = app\nrelative_files = true\n' > /tmp/coveragerc

# 1. Testes próprios, para a cobertura medida pelo SonarQube.
COVERAGE_FILE=/tmp/.coverage python -m pytest tests_proprios -q -p no:cacheprovider \
  --cov=app --cov-config=/tmp/coveragerc --cov-report=xml:.analise/coverage.xml \
  --junitxml=.analise/proprios.xml

# 2. Suíte independente contra o servidor no ar, com banco novo.
mkdir -p /tmp/indep && cp -r app /tmp/indep/ && cp -r /suite /tmp/indep/tests
cd /tmp/indep
python -m uvicorn app.main:app --port 8000 > /tmp/servidor.log 2>&1 &
for i in $(seq 1 60); do
  python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/openapi.json')" 2>/dev/null && break
  sleep 1
done
python -m pytest tests -q -p no:cacheprovider --tb=no --junitxml=/codigo/.analise/independentes.xml
exit 0
