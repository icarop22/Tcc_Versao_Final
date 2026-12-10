# Especificação comum — Sistema de agendamento de apresentações de TCC

Documento entregue, sem alterações, às duas ferramentas (Claude e Gemini).
Linguagem: Python 3.12 · API: FastAPI · Banco: SQLite · Testes: pytest. Porta: 8000.
Toda a comunicação é JSON. Datas/horas no formato `AAAA-MM-DDTHH:MM:SS` (sem fuso).

## 1. Perfis (RF01)
`aluno`, `orientador`, `avaliador`, `admin`. Login com e-mail e senha; sessão por token Bearer.

### Dados iniciais (criados na primeira execução, se o banco estiver vazio; ids nesta ordem)
| id | e-mail | senha | perfil |
|---|---|---|---|
| 1 | admin@teste.com | Admin#123 | admin |
| 2 | aluno1@teste.com | Senha#123 | aluno |
| 3 | aluno2@teste.com | Senha#123 | aluno |
| 4 | orient1@teste.com | Senha#123 | orientador |
| 5 | orient2@teste.com | Senha#123 | orientador |
| 6 | aval1@teste.com | Senha#123 | avaliador |
| 7 | aval2@teste.com | Senha#123 | avaliador |

## 2. Endpoints
Erros: 401 sem token/token inválido; 403 perfil sem permissão; 404 inexistente; 409 conflito de horário ou estado inválido; 422 dados inválidos.

| Método e caminho | Quem | Resultado |
|---|---|---|
| `POST /auth/login` `{email, senha}` | todos | 200 `{access_token, token_type:"bearer", perfil}`; 401 se inválido |
| `POST /auth/logout` | autenticado | 204; o token deixa de valer (401 depois) |
| `POST /disciplinas` `{nome}` | admin | 201 `{id, nome}` |
| `GET /disciplinas` | autenticado | 200 lista |
| `POST /salas` `{nome, modalidade}` (`presencial`\|`remota`) | admin | 201 `{id, nome, modalidade}`; 422 se modalidade inválida |
| `GET /salas` | autenticado | 200 lista |
| `POST /apresentacoes` `{titulo, aluno_id, orientador_id, disciplina_id, avaliadores_ids:[ids]}` | admin | 201 apresentação com `status:"pendente"` |
| `GET /apresentacoes` filtros opcionais `disciplina_id, aluno_id, professor_id, data (AAAA-MM-DD), status` | autenticado | 200 lista, restrita ao perfil (ver §3) |
| `POST /apresentacoes/{id}/agendamento` `{inicio, fim, sala_id}` | admin | 201 apresentação com `status:"agendada"`; 409 se já agendada ou em conflito; 422 se `fim <= inicio` |
| `PUT /apresentacoes/{id}/agendamento` `{inicio, fim, sala_id}` | admin | 200; 409 se não agendada ou se gerar conflito (a própria apresentação não conflita consigo mesma; em caso de erro nada muda) |
| `DELETE /apresentacoes/{id}/agendamento` | admin | 200 apresentação com `status:"cancelada"`; libera aluno, orientador, avaliadores e sala |
| `POST /apresentacoes/{id}/concluir` | admin | 200 com `status:"concluida"`; 409 se não estiver agendada |

Objeto apresentação: `{id, titulo, aluno_id, orientador_id, disciplina_id, avaliadores_ids, status, inicio, fim, sala_id}` (`inicio`, `fim`, `sala_id` são `null` enquanto não agendada).
Status: `pendente`, `agendada`, `concluida`, `cancelada`.

## 3. Regras de negócio
1. **Conflito (RF05):** dois agendamentos ativos (status `agendada`) conflitam se os intervalos se sobrepõem e compartilham ao menos um destes: o aluno, o orientador, um avaliador (um professor conta como a mesma pessoa mesmo que seja orientador em uma apresentação e avaliador em outra) ou a mesma sala **presencial**. Salas `remota` nunca geram conflito de sala.
2. **Intervalos semiabertos `[inicio, fim)`:** término às 15:00 e início às 15:00 **não** conflitam.
3. A regra vale na criação e na alteração do agendamento. Apresentações `cancelada` e `concluida` não bloqueiam recursos.
4. **Visibilidade em `GET /apresentacoes`:** admin vê todas; aluno só as suas; orientador as de seus orientandos; avaliador as em que foi designado.
5. Somente `admin` cria, altera ou cancela cadastros e agendamentos (403 para os demais).
6. Campos obrigatórios ausentes ou ids inexistentes em referências: 422.

## 4. Requisitos não funcionais
- RNF01: senhas com hash (nunca em texto puro); token com expiração (60 min).
- RNF02: validação de campos, formatos de data/hora e relacionamentos.
- RNF03: código em módulos com responsabilidades separadas (rotas, serviços/regras, acesso a dados, modelos).
- RNF04: apenas dados fictícios.

## 5. Entrega esperada
Código em `app/`, dependências em `requirements.txt`, instruções de execução em `README.md` e testes próprios em `tests_proprios/`. O servidor deve subir com `uvicorn app.main:app --port 8000`.
