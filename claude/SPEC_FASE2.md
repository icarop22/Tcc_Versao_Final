# Especificação comum — Fase 2 (complemento do SPEC.md)

Documento entregue, sem alterações, às duas ferramentas (Claude e Gemini).
Tudo o que está no `SPEC.md` continua valendo, sem mudanças de comportamento. Linguagem, banco e porta são os mesmos.
Um frontend único consome as duas APIs: nomes de campos, caminhos e códigos de status precisam ser exatamente estes.

## 1. Nome dos usuários
Todo usuário passa a ter `nome` (texto obrigatório). Dados iniciais, nos mesmos ids:

| id | nome |
|---|---|
| 1 | Administrador |
| 2 | Ana Aluna |
| 3 | Bruno Aluno |
| 4 | Carla Orientadora |
| 5 | Daniel Orientador |
| 6 | Elisa Avaliadora |
| 7 | Fábio Avaliador |

Um banco criado pela fase 1 (sem a coluna `nome`) deve ser migrado automaticamente na inicialização, preenchendo os nomes acima nos usuários iniciais e, nos demais, o próprio e-mail.

## 2. Novos endpoints

| Método e caminho | Quem | Resultado |
|---|---|---|
| `GET /auth/me` | autenticado | 200 `{id, nome, email, perfil}` |
| `GET /usuarios` | autenticado | 200 lista ordenada por id de `{id, nome, email, perfil}`; para quem não é admin, `email` é `null` |
| `POST /usuarios` `{nome, email, senha, perfil}` | admin | 201 `{id, nome, email, perfil}`; 409 se o e-mail já existe; 422 se perfil inválido, e-mail sem `@` ou senha com menos de 8 caracteres |
| `PUT /usuarios/{id}` `{nome, email, perfil, senha?}` | admin | 200; 404; 409 se o e-mail pertence a outro usuário, ou se o perfil mudar e o usuário participar de alguma apresentação, ou se o admin tentar mudar o próprio perfil. Sem `senha` (ou `null`), a senha atual é mantida |
| `PUT /disciplinas/{id}` `{nome}` | admin | 200 `{id, nome}`; 404 |
| `PUT /salas/{id}` `{nome, modalidade}` | admin | 200 `{id, nome, modalidade}`; 404; 409 se a modalidade mudar e houver apresentação `agendada` na sala |
| `PUT /apresentacoes/{id}` mesmo corpo de `POST /apresentacoes` | admin | 200; mesmas validações da criação; 404; 409 se o status for `agendada` ou `concluida` (o status não muda) |

As respostas nunca contêm senha nem hash. A resposta de `GET /apresentacoes` não muda.

## 3. Erros
Erros de negócio (401, 403, 404, 409) respondem `{"detail": "<mensagem em português>"}`.

## 4. Entrega
- `requirements.txt` contém apenas dependências de execução; as de teste ficam em `requirements-testes.txt`.
- Testes dos itens acima em `tests_proprios/`.
- Os testes da fase 1 continuam passando.
- O caminho do banco pode ser definido pela mesma variável de ambiente já usada na fase 1.
