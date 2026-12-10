---
name: modelagem-er-mermaid
description: Use ao modelar o banco de dados de um sistema a partir dos requisitos — diagrama entidade-relacionamento em notação pé de galinha (Crow's Foot) com Mermaid erDiagram e conversão para schema.prisma.
---

# Modelagem ER — notação pé de galinha (Mermaid)

Etapa 2 do `fullstack-orquestrador`. Entrada: `docs/01-requisitos.md`. Saídas: `docs/02-modelo-er.md` e `backend/prisma/schema.prisma` preliminar.

## 1. Fluxo
1. Partir das entidades candidatas e dos RF; cada substantivo relevante do domínio é candidato a entidade.
2. Definir atributos, tipos, PK, FK, UK e obrigatoriedade.
3. Definir relacionamentos e **cardinalidade mínima e máxima** de cada lado.
4. Resolver N:N com entidade associativa (com atributos próprios, se houver).
5. Normalizar até a 3FN; justificar qualquer desnormalização.
6. Desenhar em Mermaid e validar a renderização (conector Mermaid Chart, se disponível, ou `npx @mermaid-js/mermaid-cli`).
7. Gerar o dicionário de dados e o `schema.prisma`.

## 2. Notação pé de galinha no Mermaid
| Símbolo (esq.) | Símbolo (dir.) | Significado |
|----------------|----------------|-------------|
| `\|o` | `o\|` | zero ou um |
| `\|\|` | `\|\|` | exatamente um |
| `}o` | `o{` | zero ou muitos |
| `}\|` | `\|{` | um ou muitos |

- `--` linha contínua = relacionamento identificador; `..` tracejada = não identificador.
- Rótulo do relacionamento: verbo no presente, entre aspas (`"possui"`).
- Atributos: `tipo nome PK|FK|UK "comentário"`.

## 3. Convenções
- No diagrama, entidades em MAIÚSCULAS com `_` (`ITEM_PEDIDO`), legíveis para o domínio; no Prisma, models em PascalCase no singular e em inglês (`OrderItem`), com o nome do domínio no dicionário de dados. Atributos em camelCase.
- PK `id` do tipo `uuid` (ou `int` autoincremento se o projeto for didático).
- Toda entidade tem `createdAt` e `updatedAt`; soft delete com `deletedAt` quando exigido por RN.
- Perfis como **enum** (`Role`) se forem fixos; como entidade `Perfil` + `Permissao` (N:N) se forem configuráveis pelo ADMIN — decidir a partir da matriz de permissões.
- Cada relacionamento cita o RF que o motiva no dicionário de dados.

## 4. Exemplo
```mermaid
erDiagram
    USUARIO ||--o{ REFRESH_TOKEN : "possui"
    USUARIO ||--o{ PEDIDO : "realiza"
    PEDIDO ||--|{ ITEM_PEDIDO : "contém"
    PRODUTO ||--o{ ITEM_PEDIDO : "compõe"

    USUARIO {
        uuid id PK
        string nome
        string email UK
        string senhaHash
        enum role "ADMIN | GESTOR | USUARIO"
        boolean ativo
        datetime createdAt
        datetime updatedAt
    }
    REFRESH_TOKEN {
        uuid id PK
        uuid usuarioId FK
        string tokenHash
        datetime expiresAt
        datetime revokedAt
    }
    PEDIDO {
        uuid id PK
        uuid usuarioId FK
        enum status "ABERTO | APROVADO | CANCELADO"
        decimal total
        datetime createdAt
    }
    ITEM_PEDIDO {
        uuid pedidoId PK, FK
        uuid produtoId PK, FK
        int quantidade
        decimal precoUnitario
    }
    PRODUTO {
        uuid id PK
        string nome
        decimal preco
    }
```

## 5. Mapeamento para Prisma
| ER | Prisma |
|----|--------|
| `uuid id PK` | `id String @id @default(uuid())` |
| `UK` | `@unique` |
| 1:N | campo `Tipo[]` no lado 1; `@relation(fields: [xId], references: [id])` no lado N |
| 1:1 | FK com `@unique` |
| N:N com atributos | model associativo com `@@id([aId, bId])` |
| enum | `enum Role { ADMIN GESTOR USUARIO }` |
| nomes de tabela | `@@map("usuarios")` (snake_case plural no banco) |
| `decimal` | `Decimal @db.Decimal(10, 2)` |

## 6. Saída esperada em `docs/02-modelo-er.md`
1. Diagrama Mermaid.
2. Dicionário de dados: entidade | atributo | tipo | restrição | descrição | RF.
3. Decisões de modelagem (perfis como enum ou entidade, soft delete, índices).
4. `schema.prisma` correspondente.

## 7. Checklist
- [ ] Toda entidade candidata dos requisitos está no diagrama (ou foi descartada com justificativa)
- [ ] Cardinalidades mínima e máxima nos dois lados
- [ ] N:N resolvidos com entidade associativa
- [ ] O diagrama renderiza sem erros
- [ ] `npx prisma validate` passa
