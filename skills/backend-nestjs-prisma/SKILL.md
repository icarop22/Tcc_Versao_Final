---
name: backend-nestjs-prisma
description: Use ao construir ou estruturar o backend de uma aplicação web em NestJS com Prisma ORM, PostgreSQL, autenticação JWT (access + refresh) e autorização por perfil (RBAC), seguindo boas práticas de arquitetura.
---

# Backend — NestJS + Prisma + PostgreSQL + JWT + perfis

Etapa 4 do `fullstack-orquestrador`. Entradas: requisitos, matriz de permissões, `schema.prisma`, diagrama de componentes. Trechos de código de referência em `references/codigo-base.md`.

## 1. Princípios
- **Monólito modular**: um módulo NestJS por contexto de domínio (derivado dos RF).
- Camadas por módulo: `controller` (HTTP, DTOs) → `service` (regras de negócio, RN-xx) → `repository` (acesso via Prisma). O controller nunca acessa o Prisma.
- Injeção de dependência e SOLID; DTOs com `class-validator`; respostas sem `senhaHash` (DTO de saída ou `select`).
- Segurança por padrão: `JwtAuthGuard` e `RolesGuard` **globais**; rotas abertas marcadas com `@Public()`.
- Configuração validada no boot (`@nestjs/config` + Zod/Joi); nenhum segredo no código.

## 2. Estrutura de pastas
```
backend/
├── prisma/
│   ├── schema.prisma
│   ├── migrations/
│   └── seed.ts                  # cria o ADMIN inicial
├── src/
│   ├── main.ts                  # ValidationPipe, CORS, Helmet, Swagger, prefixo /api/v1
│   ├── app.module.ts
│   ├── config/
│   │   └── env.validation.ts
│   ├── common/
│   │   ├── decorators/          # @Public, @Roles, @CurrentUser
│   │   ├── guards/              # jwt-auth.guard.ts, roles.guard.ts
│   │   ├── filters/             # http-exception.filter.ts, prisma-exception.filter.ts
│   │   ├── interceptors/        # logging, transform
│   │   ├── dto/                 # pagination.dto.ts
│   │   └── enums/
│   ├── prisma/
│   │   ├── prisma.module.ts     # @Global
│   │   └── prisma.service.ts
│   └── modules/
│       ├── auth/
│       │   ├── auth.module.ts
│       │   ├── auth.controller.ts   # login, refresh, logout, me
│       │   ├── auth.service.ts
│       │   ├── strategies/jwt.strategy.ts
│       │   └── dto/
│       ├── users/
│       │   ├── users.module.ts
│       │   ├── users.controller.ts
│       │   ├── users.service.ts
│       │   ├── users.repository.ts
│       │   ├── dto/             # create-user.dto.ts, update-user.dto.ts, user-response.dto.ts
│       │   └── users.service.spec.ts
│       └── <dominio>/           # mesma estrutura para cada módulo de negócio
├── test/                        # e2e (supertest)
├── .env.example
├── Dockerfile
└── package.json
```

## 3. Autenticação e perfis
- `POST /auth/login` → valida com `bcrypt.compare`; retorna `accessToken` (15 min, `JWT_SECRET`) e `refreshToken` (7 dias, `JWT_REFRESH_SECRET`).
- Refresh token armazenado **como hash** na tabela `RefreshToken`; rotação a cada uso; `logout` revoga.
- Payload do JWT: `{ sub, email, role }` — nada sensível.
- `@Roles(Role.ADMIN, Role.GESTOR)` no controller/handler; `RolesGuard` lê com `Reflector`.
- Regras "somente o próprio registro" ficam no **service** (comparar `currentUser.sub` com o dono), não no Guard.
- Perfis configuráveis (entidade `Perfil` + `Permissao`) → trocar `@Roles` por `@Permissions('pedidos:aprovar')`, mantendo a mesma mecânica.

## 4. Padrões de API
- Prefixo `/api/v1`; REST com substantivos no plural; paginação `?page=&limit=` com resposta `{ data, meta: { total, page, limit } }`.
- Erros padronizados pelo filtro global: `{ statusCode, message, error, path, timestamp }`; `P2002` do Prisma → 409, `P2025` → 404.
- Swagger em `/api/docs` com `@ApiBearerAuth()` e o RF citado em `@ApiOperation({ summary: 'RF-03 — ...' })`.

## 5. Ordem de implementação
1. `nest new backend` (strict), dependências: `@nestjs/config @nestjs/jwt @nestjs/passport passport passport-jwt @prisma/client bcrypt class-validator class-transformer @nestjs/swagger helmet prisma` (o CLI `prisma` fica em `dependencies` para rodar `migrate deploy` no container) e dev `@types/bcrypt @types/passport-jwt`.
2. `PrismaModule` + `schema.prisma` + `npx prisma migrate dev --name init` + seed.
3. `common/` (decorators, guards, filtros) e `main.ts`.
4. `AuthModule` + `UsersModule`; testar login e 401/403.
5. Módulos de domínio, um por vez, com testes unitários dos services.
6. Testes e2e dos fluxos críticos (login, acesso negado por perfil, CRUD principal).

## 6. Scripts no package.json
`"prisma:migrate": "prisma migrate deploy"`, `"prisma:seed": "ts-node prisma/seed.ts"`, `"start:prod": "node dist/main.js"` e a chave `"prisma": { "seed": "ts-node prisma/seed.ts" }`.

## 7. Checklist
- [ ] Todo endpoint protegido, exceto os marcados com `@Public()`
- [ ] Toda célula da matriz de permissões tem teste (200 ou 403)
- [ ] `senhaHash` nunca aparece em resposta
- [ ] `npm run lint`, `npm run build`, `npm test` e `npm run test:e2e` passam
- [ ] Swagger lista todos os endpoints com o RF correspondente
