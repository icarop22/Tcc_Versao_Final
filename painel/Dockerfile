FROM python:3.12-slim
WORKDIR /srv
RUN pip install --no-cache-dir "fastapi>=0.115,<1" "uvicorn>=0.30,<1" "httpx>=0.27" "reportlab>=4"
COPY main.py sonar.py historico.py relatorios.py glossario.py index.html ./
RUN useradd --system app && mkdir /dados && chown app /dados
USER app
ENV PAINEL_DB=/dados/painel.db
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
