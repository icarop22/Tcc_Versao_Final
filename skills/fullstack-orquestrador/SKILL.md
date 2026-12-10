---
name: fullstack-orquestrador
description: Use ao construir uma aplicação web completa (React + Vite no frontend, NestJS + Prisma + PostgreSQL + JWT + perfis no backend, Docker Compose), conduzindo as etapas de requisitos, modelagem, arquitetura, documentação, código e containers.
---

# Orquestrador — aplicação web full stack

Conduz a construção de ponta a ponta, chamando a skill de cada etapa na ordem abaixo. Cada etapa produz um artefato que é **entrada obrigatória** da seguinte.

## 1. Pipeline

| # | Etapa | Skill | Artefato de saída | Portão de passagem |
|---|-------|-------|-------------------|--------------------|
| 1 | Requisitos | `requisitos-software` | `docs/01-requisitos.md` | Todo RF tem critério de aceitação e perfil(is) autorizado(s) |
| 2 | Modelagem ER | `modelagem-er-mermaid` | `docs/02-modelo-er.md` + `schema.prisma` preliminar | Toda entidade citada nos RF existe no diagrama |
| 3 | Arquitetura | `diagrama-componentes` | `docs/03-arquitetura.md` | Todo módulo do backend aparece no diagrama |
| 4 | Backend | `backend-nestjs-prisma` | `backend/` | `npm run build` e testes passam; Swagger em `/api/docs` |
| 5 | Frontend | `frontend-react-vite` | `frontend/` | `npm run build` passa; rotas protegidas por perfil |
| 6 | Containers | `docker-compose-fullstack` | `docker-compose.yml`, Dockerfiles, `.env.example` | `docker compose up --build` sobe tudo e o login funciona |
| 7 | Documentação técnica | `documentacao-google-docs` | Documento no Google Docs | Contém todas as seções e diagramas das etapas 1–6 |

A documentação (etapa 7) é **consolidada no fim**, mas cada etapa já grava seu `.md` em `docs/`, que serve de fonte.

## 2. Regras gerais
- Ao fim de cada etapa: mostrar o artefato, listar pendências e **pedir aprovação** antes de seguir (salvo se o usuário pedir execução contínua).
- Rastreabilidade: IDs `RF-xx`, `RNF-xx`, `RN-xx` (regras de negócio) são citados no modelo ER, nos módulos, nos endpoints e nos testes.
- Mudou um requisito → revisar as etapas posteriores afetadas.
- Datas em `DD-MM-AAAA`. Código e identificadores em inglês; comentários, mensagens de erro ao usuário e documentação em português do Brasil.
- Versões de referência (confirmar as atuais antes de fixar): Node 22 LTS, NestJS 11, Prisma 6, PostgreSQL 17, React 19, Vite 6/7, TypeScript 5.x.

## 3. Prompt-mestre (copiar e preencher)

```
<papel>Arquiteto de software e desenvolvedor full stack sênior (NestJS, Prisma,
PostgreSQL, React + Vite, Docker).</papel>

<contexto>
Sistema: [nome] — [descrição em 2–3 linhas do problema que resolve].
Usuários/perfis: [ex.: ADMIN, GESTOR, USUARIO] — [o que cada um faz].
Escopo do MVP: [funcionalidades principais].
Fora do escopo: [...].
Restrições: [prazo, hospedagem, LGPD, idioma, etc.].
</contexto>

<stack>
Backend: NestJS 11 + Prisma 6 + PostgreSQL 17; autenticação JWT (access + refresh)
e autorização por perfil (RBAC) com Guards e decorator @Roles.
Frontend: React 19 + Vite + TypeScript, React Router, TanStack Query, React Hook Form + Zod.
Infra: Docker Compose (db, api, web).
</stack>

<tarefa>
Construa a aplicação seguindo as etapas, usando a skill de cada uma:
1. requisitos-software → RF, RNF, regras de negócio e matriz perfil × permissão.
2. modelagem-er-mermaid → diagrama ER em notação pé de galinha (Mermaid) + schema.prisma.
3. diagrama-componentes → diagrama de componentes da arquitetura (Mermaid).
4. backend-nestjs-prisma → API completa com estrutura de pastas em camadas.
5. frontend-react-vite → SPA com estrutura feature-based e rotas por perfil.
6. docker-compose-fullstack → containerização completa.
7. documentacao-google-docs → documento técnico consolidado no Google Docs.
Pare ao fim de cada etapa e peça minha aprovação.
</tarefa>

<criterios_de_qualidade>
- Rastreabilidade RF → entidade → endpoint → tela → teste.
- Nenhum segredo no código; tudo via variáveis de ambiente.
- `docker compose up --build` sobe o sistema e um usuário ADMIN de seed consegue logar.
</criterios_de_qualidade>
```

Ajustes comuns: trocar os perfis em `<contexto>`; remover o refresh token para projetos didáticos simples; pedir execução contínua retirando a última linha de `<tarefa>`.
