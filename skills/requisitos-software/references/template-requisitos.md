# Documento de Requisitos — [Nome do Sistema]

Versão: 1.0 — Data: DD-MM-AAAA — Responsável: [nome]

## 1. Visão geral
- **Objetivo:** [...]
- **Escopo do MVP:** [...]
- **Fora do escopo:** [...]

## 2. Perfis de usuário
| Perfil | Descrição | Objetivos principais |
|--------|-----------|----------------------|
| ADMIN | Administra o sistema | Gerenciar usuários e perfis |
| GESTOR | [...] | [...] |
| USUARIO | [...] | [...] |

## 3. Requisitos funcionais
| ID | Nome | Descrição | Perfis | Prioridade | RN |
|----|------|-----------|--------|------------|----|
| RF-01 | Autenticar usuário | O sistema deve permitir que qualquer usuário cadastrado faça login com e-mail e senha. | Todos | Must | RN-01 |
| RF-02 | Renovar sessão | O sistema deve renovar o access token a partir de um refresh token válido. | Todos | Must | — |
| RF-03 | Gerenciar usuários | O sistema deve permitir que ADMIN crie, edite, desative e liste usuários. | ADMIN | Must | RN-02 |

### Critérios de aceitação
**RF-01**
```gherkin
Dado um usuário ativo com e-mail "a@b.com" e senha correta
Quando ele enviar POST /auth/login
Então recebe status 200 com accessToken e refreshToken
E uma senha incorreta retorna 401 sem informar qual campo está errado
```

## 4. Regras de negócio
| ID | Regra |
|----|-------|
| RN-01 | Após 5 tentativas de login inválidas, a conta é bloqueada por 15 minutos. |
| RN-02 | Usuários não são excluídos fisicamente; são desativados (soft delete). |

## 5. Requisitos não funcionais
| ID | Categoria | Descrição | Métrica / verificação |
|----|-----------|-----------|-----------------------|
| RNF-01 | Segurança | Senhas armazenadas com bcrypt | Custo ≥ 10; inspeção do código |
| RNF-02 | Segurança | Tokens JWT com expiração | Access 15 min; refresh 7 dias |
| RNF-03 | Desempenho | Tempo de resposta da API | p95 ≤ 300 ms (k6, 100 VUs) |
| RNF-04 | Portabilidade | Containerização | `docker compose up --build` sobe tudo |

## 6. Matriz perfil × permissão
| Permissão | ADMIN | GESTOR | USUARIO |
|-----------|:-----:|:------:|:-------:|
| usuarios:listar | ✅ | ❌ | ❌ |
| usuarios:editar | ✅ | ❌ | próprio |
| [recurso]:criar | ✅ | ✅ | ✅ |
| [recurso]:aprovar | ✅ | ✅ | ❌ |

## 7. Glossário
| Termo | Definição |
|-------|-----------|

## 8. Entidades candidatas
- Usuario, Perfil, RefreshToken, [...]
