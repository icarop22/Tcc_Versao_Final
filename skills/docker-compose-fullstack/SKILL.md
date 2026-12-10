---
name: docker-compose-fullstack
description: Use ao containerizar uma aplicação web com frontend React + Vite (Nginx), backend NestJS + Prisma e PostgreSQL usando Docker Compose — Dockerfiles multi-stage, healthchecks, migrations, seed e variáveis de ambiente.
---

# Containerização com Docker Compose

Etapa 6 do `fullstack-orquestrador`. Arquivos prontos para adaptar em `references/arquivos.md`.

## 1. Serviços
| Serviço | Imagem/base | Porta | Função |
|---------|-------------|-------|--------|
| `db` | `postgres:17-alpine` | 5432 (só rede interna em produção) | Banco com volume `pgdata` e healthcheck |
| `api` | build `backend/` (Node 22 alpine, multi-stage) | 3000 | Executa `prisma migrate deploy` e inicia o NestJS |
| `web` | build `frontend/` (Vite → `nginx:alpine`) | 80 | Serve a SPA e faz proxy de `/api` para `api:3000` |

Opcional em desenvolvimento: `adminer` ou `pgadmin` via *profile* `tools`.

## 2. Boas práticas
- **Multi-stage**: estágio `build` com devDependencies; estágio final só com `dist/`, `node_modules` de produção, `prisma/` e o cliente Prisma gerado.
- Usuário não root (`USER node`) no runtime; `.dockerignore` excluindo `node_modules`, `dist`, `.env`, `.git`.
- `depends_on` com `condition: service_healthy` (api espera o db; web espera a api).
- Migrations no start (`prisma migrate deploy`), nunca `migrate dev` em container. Seed executado uma vez: `docker compose exec api npx prisma db seed`.
- Segredos em `.env` (fora do Git) e `.env.example` versionado; `env_file` ou interpolação `${VAR}` no compose.
- Prisma em Alpine: `binaryTargets = ["native", "linux-musl-openssl-3.0.x"]` no generator, ou usar base `node:22-slim`.
- Frontend: Nginx com `try_files $uri /index.html` (rotas do React Router) e proxy `/api/` → evita CORS em produção.
- Desenvolvimento: `docker-compose.override.yml` com bind mount e `npm run start:dev` / `vite --host`.

## 3. Comandos
```bash
cp .env.example .env              # ajustar segredos
docker compose up -d --build
docker compose exec api npx prisma db seed
docker compose logs -f api
docker compose down               # -v apaga o volume do banco
```

## 4. Checklist
- [ ] `docker compose up --build` em máquina limpa sobe os 3 serviços saudáveis
- [ ] `http://localhost` abre a SPA; login do ADMIN do seed funciona
- [ ] `http://localhost/api/v1/...` responde via proxy; Swagger em `/api/docs` (se habilitado)
- [ ] Dados persistem após `docker compose down` / `up`
- [ ] Nenhum segredo nas imagens (`docker history` limpo)
