---
name: frontend-react-vite
description: Use ao construir ou estruturar o frontend de uma aplicação web em React + Vite + TypeScript que consome uma API NestJS com JWT, com rotas e menus controlados por perfil de usuário e estrutura de pastas feature-based.
---

# Frontend — React + Vite + TypeScript

Etapa 5 do `fullstack-orquestrador`. Entradas: requisitos (RF por perfil), matriz de permissões, endpoints do Swagger. Código de referência em `references/codigo-base.md`.

## 1. Stack
React 19, Vite, TypeScript (strict), React Router, TanStack Query (estado do servidor), Axios, React Hook Form + Zod, biblioteca de UI à escolha (MUI, shadcn/ui ou Tailwind), Vitest + Testing Library, ESLint + Prettier.

## 2. Princípios
- **Feature-based**: cada funcionalidade agrupa páginas, componentes, hooks, serviços e tipos; `shared/` só para o que é usado por 2+ features.
- Separação: componentes de apresentação ↔ hooks de dados (TanStack Query) ↔ serviços HTTP (`api/`). Componentes não chamam Axios diretamente.
- Estado do servidor no TanStack Query; estado global de cliente mínimo (sessão no `AuthProvider`).
- Autorização na UI é **conveniência**, não segurança — a API sempre revalida.
- Alias `@/` para `src/`; variáveis só via `import.meta.env.VITE_*`.

## 3. Estrutura de pastas
```
frontend/
├── src/
│   ├── main.tsx
│   ├── app/
│   │   ├── App.tsx
│   │   ├── providers.tsx          # QueryClient, AuthProvider, Theme
│   │   └── router.tsx             # rotas + ProtectedRoute por perfil
│   ├── features/
│   │   ├── auth/
│   │   │   ├── pages/LoginPage.tsx
│   │   │   ├── components/LoginForm.tsx
│   │   │   ├── context/AuthProvider.tsx
│   │   │   ├── hooks/useAuth.ts
│   │   │   ├── services/auth.service.ts
│   │   │   ├── schemas/login.schema.ts
│   │   │   └── types.ts
│   │   ├── users/                 # pages, components, hooks, services, schemas, types
│   │   └── <dominio>/
│   ├── shared/
│   │   ├── api/http.ts            # Axios + interceptors (Bearer, refresh, 401)
│   │   ├── components/            # Button, DataTable, ConfirmDialog...
│   │   ├── layouts/               # AppLayout (menu filtrado por perfil), AuthLayout
│   │   ├── routes/ProtectedRoute.tsx
│   │   ├── auth/permissions.ts    # espelho da matriz perfil × permissão
│   │   ├── hooks/
│   │   └── utils/
│   ├── styles/
│   └── test/setup.ts
├── .env.example                   # VITE_API_URL=/api/v1
├── nginx.conf
├── Dockerfile
└── vite.config.ts
```

## 4. Autenticação e perfis na UI
- Login → guarda `accessToken` em memória (estado do `AuthProvider`) e `refreshToken` em `localStorage` (simples) — ou, preferível em produção, refresh em cookie `httpOnly` emitido pela API.
- Interceptor de request adiciona `Authorization: Bearer`; interceptor de response, ao receber 401, chama `/auth/refresh` **uma única vez** (fila de requisições pendentes) e repete; se falhar, faz logout.
- `ProtectedRoute` com `allowedRoles`; sem sessão → `/login`; perfil não autorizado → `/403`.
- `permissions.ts` define `can(role, 'pedidos:aprovar')`, usado para esconder botões e itens de menu.

## 5. Padrões de tela
- Toda tela trata os estados **carregando, vazio, erro e sucesso**.
- Formulários com React Hook Form + Zod; mensagens de validação em português; erros 409/422 da API mapeados para o campo.
- Listagens com paginação no servidor (`page`, `limit`) alinhada à API.
- Acessibilidade: rótulos em inputs, foco visível, contraste ≥ 4,5:1.

## 6. Ordem de implementação
1. `npm create vite@latest frontend -- --template react-ts`; alias, ESLint/Prettier, Vitest.
2. `shared/api/http.ts`, `AuthProvider`, `LoginPage`, `ProtectedRoute`, páginas 403/404.
3. `AppLayout` com menu filtrado por perfil.
4. Features de domínio, uma por RF, com hooks de query/mutation.
5. Testes: login, redirecionamento por perfil, um fluxo CRUD.

## 7. Checklist
- [ ] Toda rota tem perfis definidos conforme a matriz
- [ ] Refresh automático funciona e não entra em laço
- [ ] Nenhuma URL ou segredo fixo no código
- [ ] Estados de carregamento/erro/vazio em todas as telas
- [ ] `npm run build`, `npm run lint` e `npm test` passam
