---
name: requisitos-software
description: Use ao levantar e especificar requisitos funcionais, não funcionais, regras de negócio e a matriz de perfis e permissões de um sistema web, antes da modelagem e do código.
---

# Requisitos funcionais e não funcionais

Etapa 1 do `fullstack-orquestrador`. Saída: `docs/01-requisitos.md`, no modelo de `references/template-requisitos.md`.

## 1. Fluxo
1. Ler a descrição do sistema; se faltarem **perfis, entidades principais ou escopo do MVP**, fazer no máximo 3 perguntas objetivas.
2. Identificar atores/perfis e os objetivos de cada um.
3. Derivar RF por perfil e por entidade (CRUD + operações de negócio + autenticação).
4. Derivar RNF pelas categorias da ISO/IEC 25010 (seção 3).
5. Extrair regras de negócio (RN) que restringem os RF.
6. Montar a matriz perfil × permissão — ela será implementada pelos Guards do NestJS e pelas rotas protegidas do React.
7. Priorizar (MoSCoW) e validar com o checklist.

## 2. Requisitos funcionais — regras de escrita
- ID `RF-01`, `RF-02`…; uma ação por requisito; formato: **"O sistema deve permitir que [perfil] [ação] [objeto]."**
- Campos: ID, nome, descrição, perfis, prioridade (Must/Should/Could/Won't), RN relacionadas, critério de aceitação em **Gherkin** (Dado / Quando / Então).
- Sempre incluir o bloco de autenticação: login, logout, renovação de token, alteração de senha, gestão de usuários e perfis (ADMIN).
- Evitar termos vagos ("rápido", "fácil", "amigável") — isso é RNF e precisa de métrica.

## 3. Requisitos não funcionais — categorias e métricas
| Categoria | Exemplo mensurável |
|-----------|--------------------|
| Segurança | Senhas com bcrypt (custo ≥ 10); access token JWT expira em 15 min, refresh em 7 dias; HTTPS em produção |
| Desempenho | p95 de resposta da API ≤ 300 ms com 100 usuários simultâneos |
| Usabilidade | Interface responsiva de 360 px a 1920 px; WCAG 2.1 AA |
| Confiabilidade | Backup diário do PostgreSQL; disponibilidade 99% |
| Manutenibilidade | Cobertura de testes ≥ 70% nos services; lint sem erros |
| Portabilidade | Execução completa via `docker compose up` |
| Conformidade | LGPD: consentimento e exclusão de dados pessoais |

Todo RNF tem **métrica e forma de verificação**.

## 4. Matriz perfil × permissão
Linhas = recursos/ações (`usuarios:criar`, `pedidos:aprovar`…), colunas = perfis, células = ✅ / ❌ / "próprio" (só os registros do próprio usuário). A coluna "próprio" vira regra de *ownership* no service, não no Guard.

## 5. Checklist
- [ ] Todo RF tem perfil, prioridade e critério de aceitação
- [ ] Todo RNF tem métrica verificável
- [ ] Matriz cobre todos os RF e todos os perfis
- [ ] Glossário com termos do domínio
- [ ] Entidades candidatas listadas (insumo da modelagem ER)

## 6. Prompt da etapa
```
<papel>Analista de requisitos sênior.</papel>
<contexto>[descrição do sistema, perfis, escopo do MVP]</contexto>
<tarefa>Especifique RF, RNF (ISO/IEC 25010), regras de negócio, matriz perfil × permissão,
glossário e lista de entidades candidatas, seguindo o template da skill requisitos-software.</tarefa>
<restricoes>Português do Brasil; IDs rastreáveis; critérios de aceitação em Gherkin; RNF com métrica.</restricoes>
<formato>Markdown em docs/01-requisitos.md, com tabelas.</formato>
```
