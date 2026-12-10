---
title: "Sistema de agendamento de apresentações de TCC"
subtitle: "Documentação técnica"
author: "Ícaro dos Santos Pereira"
date: "08-12-2026"
lang: pt-BR
---

# Apresentação e objetivos

Aplicação web para cadastrar, organizar e agendar apresentações de TCC, usada como objeto de um estudo comparativo do código de backend e de frontend produzido com Claude e com Gemini.

**Objetivo geral:** comparar a qualidade do código e o esforço de desenvolvimento das duas versões sob a mesma especificação.

**Objetivos específicos:** especificar requisitos comuns; gerar duas versões isoladas; verificar o comportamento com uma suíte independente; medir a qualidade com o SonarQube; apresentar os resultados em painel e relatórios.

# Requisitos

| Código | Requisito |
|---|---|
| RF01 | Login, logout e controle de acesso por perfil no servidor |
| RF02 | Cadastro, edição e consulta de disciplinas e salas |
| RF03 | Cadastro e edição de apresentações e bancas |
| RF04 | Agendamento, alteração, cancelamento e conclusão |
| RF05 | Prevenção de conflitos de horário |
| RF06 | Consulta filtrada conforme o perfil |
| RF07 | Cadastro e edição de usuários (fase 2) |
| RNF01 | Senhas com hash; token com expiração de 60 minutos |
| RNF02 | Validação de campos, datas e relacionamentos |
| RNF03 | Camadas de rotas, serviços, acesso a dados e modelos |
| RNF04 | Somente dados fictícios |
| RNF05 | Execução completa em containers |

## Regras de negócio

- Dois agendamentos ativos conflitam se os horários se sobrepõem e compartilham aluno, orientador, avaliador ou sala presencial.
- Intervalos semiabertos: terminar às 15:00 e começar às 15:00 não conflita.
- Sala remota não gera conflito de sala.
- Apresentações canceladas e concluídas não bloqueiam recursos.
- Apenas o administrador cria e altera registros.
- O perfil de um usuário que participa de apresentações não pode mudar.
- A modalidade de uma sala com apresentação agendada não pode mudar.

## Perfis e permissões

| Ação | Admin | Aluno | Orientador | Avaliador |
|---|---|---|---|---|
| Gerenciar usuários, cadastros e agendamentos | Sim | Não | Não | Não |
| Consultar disciplinas e salas | Sim | Sim | Sim | Sim |
| Consultar apresentações | Todas | Próprias | De orientandos | Em que avalia |

# Arquitetura

Cada versão tem frontend, backend e banco próprios, com o mesmo contrato de API e de interface (`SPEC_FRONTEND.md`). O painel é infraestrutura neutra, fora das versões avaliadas.

![Diagrama de componentes](componentes.png)

## Modelo de dados

![Diagrama entidade-relacionamento](er.png)

A banca é a tabela associativa `apresentacao_avaliadores`; o agendamento corresponde aos campos `inicio`, `fim`, `sala_id` e `status` da apresentação. O diagrama descreve a versão Claude.

## Autenticação e autorização

![Sequência de autenticação](autenticacao.png)

O login devolve um token opaco; o banco guarda apenas o hash. O logout remove o token. A autorização é verificada no servidor; a interface apenas esconde o que o perfil não pode usar.

## Decisões

| Decisão | Motivo | Consequência |
|---|---|---|
| Python, FastAPI e SQLite | Pilha definida na metodologia e já usada no experimento | As skills de NestJS e PostgreSQL não foram aplicadas ao backend |
| Um SQLite por versão, em volume próprio | Isolamento sem servidor de banco adicional | Não há container de banco por aplicação |
| Um frontend por versão | Pedido do orientador: comparar backend e frontend | A interface é equivalente em telas e fluxos, não idêntica no visual |
| Cobertura só no backend | Não há testes unitários de tela | O frontend é verificado pelos testes de ponta a ponta |
| SonarQube com banco embutido | Preserva o histórico das análises existentes | Adequado só para uso local |

# Estrutura e tecnologias

| Parte | Tecnologias |
|---|---|
| Backends | Python 3.12, FastAPI, SQLite, pytest |
| Frontend | React 19, Vite 6, TypeScript, React Router 7, CSS próprio, Nginx |
| Painel | FastAPI, SQLite, ReportLab |
| Qualidade | SonarQube Community Build 26.12, sonar-scanner |
| Testes de interface | Playwright |
| Infraestrutura | Docker Compose |

As pastas estão descritas no `README.md` do repositório.

# Endpoints da API

| Método e caminho | Perfis |
|---|---|
| POST /auth/login | todos |
| POST /auth/logout, GET /auth/me | autenticado |
| GET /usuarios | autenticado (e-mail só para admin) |
| POST /usuarios, PUT /usuarios/{id} | admin |
| GET /disciplinas, GET /salas | autenticado |
| POST, PUT /disciplinas e /salas | admin |
| GET /apresentacoes | autenticado (restrito ao perfil) |
| POST /apresentacoes, PUT /apresentacoes/{id} | admin |
| POST, PUT, DELETE /apresentacoes/{id}/agendamento | admin |
| POST /apresentacoes/{id}/concluir | admin |

# Containerização e execução

![Implantação](implantacao.png)

Portas publicadas apenas em 127.0.0.1: painel 8080, Claude 8081, Gemini 8082, SonarQube 9000. As APIs não são expostas. Há healthchecks, volumes persistentes e dependências de inicialização. A migração do banco é automática na inicialização do backend.

```
docker compose up -d --build
```

Encerrar com `docker compose down` (sem `-v`).

# Integração com o SonarQube

O script `analisar.ps1` executa, igualmente nas duas versões: testes próprios com cobertura, suíte independente, scanner (`app/` e `frontend/src` como código, `tests_proprios/` como testes, cobertura apenas do backend), espera do Quality Gate e coleta pela Web API. Cada coleta registra data, identificação da execução e commit. O token fica no arquivo `.env`, fora do repositório.

# Estratégia de testes

| Nível | O que cobre |
|---|---|
| Testes próprios (pytest) | Regras, autenticação, autorização e validações de cada versão |
| Suíte independente | 29 casos do contrato da fase 1, iguais para as duas |
| Ponta a ponta (Playwright) | Os mesmos 5 fluxos nas duas interfaces |

Resultado em 08-12-2026: Claude 101 testes próprios; Gemini 60; suíte independente 29 de 29 em ambas; ponta a ponta 10 de 10; Quality Gate aprovado nas duas.

# Resultados e comparação

## Estado atual (fases 1 a 3)

| Métrica | Claude back | Gemini back | Claude front | Gemini front |
|---|---|---|---|---|
| Linhas de código | 728 | 1.328 | 547 | 1.962 |
| Bugs | 0 | 1 | 0 | 0 |
| Vulnerabilidades | 0 | 0 | 0 | 0 |
| Code smells | 1 | 1 | 1 | 0 |
| Complexidade ciclomática | 149 | 162 | 173 | 247 |
| Complexidade cognitiva | 58 | 66 | 48 | 130 |
| Duplicação | 0% | 0% | 0% | 2,3% |
| Dívida técnica | 5 min | 5 min | 5 min | 0 min |
| Cobertura de linhas | 99,5% | 99,2% | não medida | não medida |

As linhas de frontend incluem TypeScript e CSS.

## Fase 1, somente backend (registro histórico)

| Métrica | Claude | Gemini |
|---|---|---|
| Linhas de código | 561 | 960 |
| Bugs | 0 | 1 |
| Code smells | 1 | 1 |
| Complexidade ciclomática | 104 | 117 |
| Complexidade cognitiva | 39 | 44 |
| Cobertura de linhas | 99,3% | 99,0% |
| Suíte independente | 29/29 | 29/29 |

As métricas de análise estática vêm do scan original (pasta `evidencias/`). Nele a cobertura aparecia como 0% por falha de configuração; os valores acima foram medidos novamente sobre o mesmo código.

**Interpretação (qualitativa):** as duas versões atendem aos mesmos testes. A versão Claude usa menos código e tem menor complexidade total; a versão Gemini tem um bug apontado pelo Sonar no backend, ainda não confirmado por teste, e menos code smells no frontend. Parte da diferença de linhas no frontend vem de escolhas de estilo visual. Por linha de código, a comparação de complexidade muda; não há base para declarar uma ferramenta superior em geral.

# Limitações do experimento

- Uma única execução por ferramenta: não há significância estatística.
- O frontend do Claude foi feito antes da `SPEC_FRONTEND.md`, a partir de um prompt mais amplo, e depois ajustado a ela; a especificação descreve em grande parte essa interface. O do Gemini foi gerado a partir da especificação. O esforço e as condições de geração do frontend não são comparáveis.
- O texto do prompt de frontend enviado ao Gemini não foi arquivado.
- Os testes de ponta a ponta foram escritos pelo Claude, com base na própria interface.
- As especificações das fases 2 e 3 foram redigidas com auxílio de uma das ferramentas avaliadas ou a partir do código de uma delas, o que pode favorecê-la.
- O painel e a infraestrutura foram produzidos com o Claude; não entram nas métricas.
- No Claude, as etapas 6 a 9 foram executadas em uma sessão única; o esforço da fase 2 não é comparável.
- Na fase 2 não há suíte independente: a verificação é feita pelos testes de cada versão e de ponta a ponta.
- O registro de esforço indica que, na versão Claude, arquivos de uma tentativa anterior foram excluídos durante a etapa 5.
- Alertas do SonarQube são indícios, não defeitos confirmados.
- Modelo usado pelo Claude nas fases 2 e 3: Claude Sonnet 5.5. Os demais modelos devem ser informados pelo autor.

# Referências

- SPEC.md, SPEC_FASE2.md, SPEC_FRONTEND.md, PROMPTS.md e PROMPTS_FASE2.md (pasta `comum/`).
- ISO/IEC 25010:2023.
- SONARSOURCE. Metrics definition. Documentação do SonarQube.
