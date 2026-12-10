# Agendamento de apresentações de TCC

API em Python 3.12, FastAPI e SQLite. A especificação está em `SPEC.md` e `SPEC_FASE2.md`.

Para rodar o sistema completo (com interface), use o `docker compose` descrito no `README.md` da raiz.

## Instalação (Windows, PowerShell)

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt -r requirements-testes.txt
```

No Linux ou macOS: `python3.12 -m venv .venv` e use `.venv/bin/python`.

## Execução

```powershell
.venv\Scripts\python -m uvicorn app.main:app --port 8000
```

Documentação interativa em <http://localhost:8000/docs>.

O banco `tcc.db` é criado na primeira execução com os usuários fictícios do `SPEC.md`.
Para recomeçar, pare o servidor e apague o arquivo. A variável de ambiente `TCC_DB`
permite usar outro caminho.

## Testes

```powershell
.venv\Scripts\python -m pytest
```

Executa `tests_proprios/`, cada teste com um banco temporário.

## Estrutura

| Pasta/arquivo | Responsabilidade |
|---|---|
| `app/routes/` | rotas HTTP, autenticação e perfil |
| `app/services/` | regras de negócio |
| `app/repositories/` | acesso a dados (SQLite) |
| `app/models/` | modelos de entrada e saída, validação |
| `app/security.py` | hash de senha (scrypt) e tokens |

## Suposições

Pontos não definidos no `SPEC.md`, resolvidos da forma mais simples e conservadora.

**Cadastro de apresentação**
- `aluno_id` deve ser um usuário `aluno`; `orientador_id`, um `orientador`.
- `avaliadores_ids` aceita `avaliador` ou `orientador`, pois a regra de conflito prevê
  o mesmo professor nos dois papéis em apresentações diferentes.
- É exigido ao menos um avaliador (máximo de 20), sem repetição e sem incluir o orientador.
- Textos têm de 1 a 200 caracteres (espaços nas pontas são removidos, exceto na senha).
  Nomes repetidos de disciplina ou sala são aceitos.
- Ids no corpo JSON devem ser números inteiros (`"2"` é recusado).

**Agendamento e estados**
- Pode-se agendar uma apresentação `pendente` ou `cancelada`. `agendada` e `concluida` retornam 409.
- Cancelar só vale para `agendada` (senão 409) e volta `inicio`, `fim` e `sala_id` a `null`.
- Concluir mantém `inicio`, `fim` e `sala_id` como histórico.
- Não há restrição a datas no passado nem a intervalos que atravessem a meia-noite.
- Ordem das verificações: token (401), perfil (403), formato (422), existência da
  apresentação (404), estado (409), existência da sala (422), conflito (409).

**Consulta**
- Orientador vê apenas as apresentações em que é o orientador, mesmo que seja avaliador em outras.
- `professor_id` encontra o professor como orientador ou avaliador.
- `data` compara com o dia de `inicio`.
- Um filtro com id inexistente retorna lista vazia; filtro mal formatado retorna 422.

**Fase 2**
- O e-mail precisa ter o formato `algo@algo`; a diferença entre maiúsculas e minúsculas é considerada.
- Editar uma apresentação `cancelada` mantém o status.

**Autenticação**
- Token opaco, válido por 60 minutos a partir do login (sem renovação). O banco guarda só o hash.
- JSON malformado retorna 422. As respostas 422 não repetem o valor recebido.
