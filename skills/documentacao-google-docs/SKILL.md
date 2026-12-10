---
name: documentacao-google-docs
description: Use ao consolidar a documentação técnica de uma aplicação web (requisitos, modelo ER, arquitetura, API, execução com Docker) em um documento no formato Google Docs, com diagramas Mermaid convertidos em imagem.
---

# Documentação técnica no Google Docs

Etapa final do `fullstack-orquestrador`. Fontes: `docs/01-requisitos.md`, `docs/02-modelo-er.md`, `docs/03-arquitetura.md`, código do backend (Swagger), frontend e `docker-compose.yml`.

## 1. Estrutura do documento
1. Capa: nome do sistema, versão, data (DD-MM-AAAA), autores.
2. Histórico de revisões (tabela: versão | data | autor | alteração).
3. Sumário (gerado pelo Google Docs a partir dos títulos).
4. Introdução: objetivo, escopo, público, glossário.
5. Requisitos: RF, RNF, regras de negócio, matriz perfil × permissão.
6. Modelo de dados: diagrama ER (imagem) + dicionário de dados.
7. Arquitetura: diagramas de componentes, implantação e sequência (imagens) + ADRs.
8. Backend: estrutura de pastas, módulos, autenticação JWT e RBAC, tabela de endpoints (método | rota | perfis | RF | descrição).
9. Frontend: estrutura de pastas, rotas e perfis que as acessam, gerenciamento de estado.
10. Execução e implantação: pré-requisitos, variáveis de ambiente, `docker compose up`, migrations e seed, usuário inicial.
11. Testes: estratégia e como executar.
12. Rastreabilidade: RF → entidade → endpoint → tela → teste.

## 2. Formatação (estilos nativos do Google Docs)
- Títulos com **Título 1/2/3** (não usar negrito manual), para o sumário e a navegação funcionarem.
- Corpo: Arial ou Roboto 11 pt, espaçamento 1,15; código em Roboto Mono 10 pt com fundo cinza-claro.
- Tabelas com linha de cabeçalho destacada; legendas "Figura N — ..." e "Tabela N — ..." numeradas.
- Diagramas Mermaid **não renderizam no Google Docs**: converter para PNG (largura ≥ 1600 px) e inserir como imagem; manter o código-fonte Mermaid num apêndice para manutenção.

## 3. Como produzir
**a) Com o conector Google Drive/Docs disponível (preferencial)**
1. Ler a skill `google-workspace`, se listada, antes da primeira chamada.
2. Renderizar os diagramas: `npx -y @mermaid-js/mermaid-cli -i er.mmd -o er.png -w 1600 -b white` (ou o conector Mermaid Chart).
3. Criar o documento no Drive como Google Docs (conversão de HTML/Markdown → Google Docs) na pasta indicada pelo usuário.
4. Inserir as imagens nos pontos marcados e aplicar os estilos de título.
5. Gerar o sumário e conferir a numeração das figuras e tabelas.
6. Devolver o link do documento.

**b) Sem conector**
Gerar um `.docx` com estilos Heading 1–3 e imagens embutidas; o usuário envia ao Drive e abre com "Abrir com Google Docs" (a conversão preserva títulos, tabelas e imagens). Informar isso em uma linha.

## 4. Checklist
- [ ] Todas as 12 seções presentes
- [ ] Diagramas como imagem legível + fonte Mermaid no apêndice
- [ ] Tabela de endpoints coerente com o Swagger
- [ ] Instruções de execução testadas em ambiente limpo
- [ ] Matriz de rastreabilidade sem lacunas

## 5. Prompt da etapa
```
<papel>Redator técnico de software.</papel>
<contexto>Artefatos: docs/01-requisitos.md, docs/02-modelo-er.md, docs/03-arquitetura.md,
Swagger da API, estrutura do frontend e docker-compose.yml.</contexto>
<tarefa>Consolide a documentação técnica em um documento Google Docs com a estrutura
da skill documentacao-google-docs; converta os diagramas Mermaid em PNG.</tarefa>
<restricoes>Português do Brasil, norma culta, impessoal; estilos nativos de título;
datas DD-MM-AAAA.</restricoes>
<formato>Google Docs na pasta [pasta do Drive]; retornar o link.</formato>
```
