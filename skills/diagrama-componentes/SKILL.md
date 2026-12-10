---
name: diagrama-componentes
description: Use ao documentar a arquitetura de uma aplicação web (React + Vite, NestJS, Prisma, PostgreSQL, Docker) com diagrama de componentes em Mermaid, incluindo módulos, interfaces, fluxo de autenticação JWT e implantação em containers.
---

# Diagrama de componentes da arquitetura

Etapa 3 do `fullstack-orquestrador`. Entradas: requisitos e modelo ER. Saída: `docs/03-arquitetura.md`.

## 1. Diagramas a produzir
1. **Componentes (visão lógica)** — obrigatório: componentes do frontend, módulos do NestJS, camadas e dependências.
2. **Implantação (containers)** — serviços do Docker Compose, portas e rede.
3. **Sequência de autenticação** — login, acesso com access token, renovação com refresh token, autorização por perfil.

## 2. Convenções para o diagrama de componentes
- Mermaid `flowchart LR` com `subgraph` para cada fronteira (Frontend, Backend, Dados).
- Componentes como retângulos; interfaces nas setas (`-- "REST /api/v1 (JSON)" -->`).
- Setas indicam **dependência** (quem usa → quem é usado), nunca fluxo de dados genérico.
- Um nó por módulo de domínio do NestJS (derivados dos RF); módulos transversais (`AuthModule`, `PrismaModule`, `ConfigModule`) separados.
- `classDef` para distinguir camadas (UI, aplicação, domínio, infraestrutura).

## 3. Exemplo — componentes
```mermaid
flowchart LR
    subgraph FE["Frontend — React + Vite"]
        Pages["Pages / Routes"]
        Guard["ProtectedRoute (perfil)"]
        Hooks["Hooks TanStack Query"]
        Api["apiClient (Axios + interceptors)"]
        AuthCtx["AuthProvider"]
        Pages --> Guard --> AuthCtx
        Pages --> Hooks --> Api
        Api --> AuthCtx
    end

    subgraph BE["Backend — NestJS"]
        Ctrl["Controllers"]
        JwtG["JwtAuthGuard"]
        RolesG["RolesGuard (@Roles)"]
        Auth["AuthModule"]
        Users["UsersModule"]
        Dom["[Domínio]Module"]
        Prisma["PrismaModule (PrismaService)"]
        Ctrl --> JwtG --> RolesG
        Ctrl --> Auth & Users & Dom
        Auth --> Users
        Auth & Users & Dom --> Prisma
    end

    subgraph DB["Dados"]
        PG[("PostgreSQL")]
    end

    Api -- "HTTPS REST /api/v1 + Bearer JWT" --> Ctrl
    Prisma -- "TCP 5432" --> PG

    classDef ui fill:#E3F2FD,stroke:#1565C0
    classDef app fill:#E8F5E9,stroke:#2E7D32
    classDef infra fill:#FFF3E0,stroke:#EF6C00
    class Pages,Guard,Hooks,Api,AuthCtx ui
    class Ctrl,JwtG,RolesG,Auth,Users,Dom app
    class Prisma,PG infra
```

## 4. Exemplo — implantação
```mermaid
flowchart LR
    User(("Navegador")) -- ":80" --> Web["web (Nginx + build Vite)"]
    Web -- "/api → proxy" --> Api["api (NestJS :3000)"]
    Api -- ":5432" --> Db[("db (postgres:17)")]
    Db --- Vol[("volume pgdata")]
```

## 5. Exemplo — sequência de autenticação
```mermaid
sequenceDiagram
    actor U as Usuário
    participant W as Frontend
    participant A as API
    participant D as PostgreSQL
    U->>W: e-mail e senha
    W->>A: POST /auth/login
    A->>D: busca usuário + bcrypt.compare
    A-->>W: accessToken (15 min) + refreshToken (7 dias)
    W->>A: GET /pedidos (Bearer accessToken)
    A->>A: JwtAuthGuard → RolesGuard
    A-->>W: 200 ou 403
    W->>A: POST /auth/refresh (accessToken expirado)
    A-->>W: novo par de tokens (rotação)
```

## 6. Texto que acompanha os diagramas
- Estilo arquitetural (SPA + API REST em camadas / monólito modular) e justificativa.
- Responsabilidade de cada componente (tabela: componente | responsabilidade | RF atendidos).
- Decisões arquiteturais no formato ADR curto: contexto → decisão → consequências.

## 7. Checklist
- [ ] Todo módulo de domínio derivado dos RF aparece no diagrama
- [ ] Interfaces (protocolo/porta) rotuladas nas setas
- [ ] Guards de autenticação e perfil visíveis
- [ ] Os três diagramas renderizam sem erro
