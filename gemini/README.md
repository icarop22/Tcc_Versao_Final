# Agendamento de apresentações de TCC — Versão Gemini (Antigravity)

API REST em Python 3.12, FastAPI e SQLite desenvolvida conforme os contratos definidos em `SPEC.md` (Fase 1) e `SPEC_FASE2.md` (Fase 2).

## Instalação (Windows, PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
```

Para executar os testes localmente, instale também as dependências de teste:

```powershell
.\.venv\Scripts\python -m pip install -r requirements-testes.txt
```

No Linux ou macOS: `python3.12 -m venv .venv` e `.venv/bin/python -m pip install -r requirements.txt`.

## Execução

```powershell
.\.venv\Scripts\python -m uvicorn app.main:app --port 8000
```

Documentação interativa disponível em <http://localhost:8000/docs>.

O banco SQLite `tcc.db` é inicializado automaticamente na primeira execução com os 7 usuários fictícios (já com seus nomes). Bancos criados na Fase 1 (sem a coluna `nome`) são migrados automaticamente na inicialização. É possível definir outro caminho pela variável de ambiente `TCC_DB`.

## Testes

```powershell
.\.venv\Scripts\python -m pytest
```

Executa a suíte própria em `tests_proprios/` (Fase 1 e Fase 2), usando um banco SQLite temporário isolado por teste.

Para executar a suíte independente de contrato (com o servidor ativo na porta `8000`):

```powershell
.\.venv\Scripts\python -m pytest tests -q
```

## Estrutura em camadas

| Pasta / arquivo | Responsabilidade |
|---|---|
| `app/routes/` | Rotas HTTP (`/auth`, `/usuarios`, `/disciplinas`, `/salas`, `/apresentacoes`), autenticação Bearer e autorização por perfil |
| `app/services/` | Regras de negócio (autenticação, usuários, cadastros/edições, agendamento/conflitos e consultas) |
| `app/repositories/` | Acesso a dados SQLite, transações atômicas (`BEGIN IMMEDIATE`), esquema DDL e migração automática |
| `app/models/` | Schemas Pydantic de validação de entrada e serialização de saída |
| `app/security.py` | Hash PBKDF2-HMAC-SHA256 com salt aleatório e tokens opacos com hash SHA-256 |
| `app/exceptions.py` | Exceções de domínio mapeadas para códigos HTTP com `{"detail": "..."}` |
| `app/config.py` | Constantes, perfis, status, usuários fictícios iniciais e resolução de `TCC_DB` |

## Endpoints principais

- **Autenticação:** `POST /auth/login`, `POST /auth/logout`, `GET /auth/me`
- **Usuários:** `GET /usuarios`, `POST /usuarios`, `PUT /usuarios/{id}`
- **Cadastros:** `POST/GET /disciplinas`, `PUT /disciplinas/{id}`, `POST/GET /salas`, `PUT /salas/{id}`
- **Apresentações e agendamento:** `POST/GET /apresentacoes`, `PUT /apresentacoes/{id}`, `POST/PUT/DELETE /apresentacoes/{id}/agendamento`, `POST /apresentacoes/{id}/concluir`

## Suposições adotadas

- **Usuários (Fase 2):** em `GET /usuarios`, não-administradores recebem `email: null`; `POST /usuarios` e `PUT /usuarios/{id}` exigem `@` no e-mail e mínimo de 8 caracteres para senha quando informada; `PUT /usuarios/{id}` bloqueia com `409` e-mail duplicado, alteração do próprio perfil pelo admin e alteração de perfil de usuário vinculado a alguma apresentação.
- **Edições (Fase 2):** `PUT /salas/{id}` permite alterar nome mesmo com apresentações agendadas, bloqueando com `409` apenas mudança de modalidade quando há apresentação `agendada`; `PUT /apresentacoes/{id}` permite edição apenas para status `pendente` ou `cancelada` (sem alterar o status).
- **Segurança:** tokens expiram após 60 minutos (armazenados apenas como hash SHA-256); respostas nunca expõem senha ou hash; respostas `422` omitem o valor bruto recebido.
