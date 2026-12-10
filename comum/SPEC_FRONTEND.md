# Especificação comum — Frontend (Fase 3 / Interface Web)

Documento comum de referência para as duas implementações independentes (`versao_claude/frontend` e `versao_gemini/frontend`).

## 1. Stack e empacotamento
- **Tecnologias:** React 19, TypeScript, Vite 6, React Router 7, CSS próprio.
- **Servidor web (Docker):** build com `node:22-alpine`, entrega de arquivos estáticos via `nginx:1.27-alpine`.
- **Proxy e identificação da versão:**
  - `/api/*` redireciona para a API FastAPI correspondente (`${API_URL}/`).
  - `/config.json` retorna `{"versao":"${VERSAO}"}` (`Claude` na porta `8081`, `Gemini` na porta `8082`).

## 2. Autenticação e navegação
- **Tela de Login (`/`):** campos rotulados `E-mail` e `Senha`, botão `Entrar`. Em caso de erro (`401`/`422`), exibe mensagem em elemento com `role="alert"`.
- **Sessão:** token Bearer armazenado no cliente e enviado no cabeçalho `Authorization`; dados do usuário obtidos via `GET /auth/me`. Botão `Sair` chama `POST /auth/logout`, limpa a sessão e redireciona para o login.
- **Menu por perfil:**
  - `admin`: links `Apresentações`, `Disciplinas`, `Salas`, `Usuários`.
  - `aluno`, `orientador`, `avaliador`: apenas `Apresentações` (sem acesso a telas/botões de cadastro ou gerenciamento).

## 3. Telas e fluxos obrigatórios
1. **Apresentações (título `Apresentações`):**
   - Filtros: `Situação` (`pendente`, `agendada`, `concluida`, `cancelada`), disciplina, professor e data.
   - Tabela com título, disciplina, aluno, orientador, banca, data/horário/sala e situação (`Pendente`, `Agendada`, `Concluída`, `Cancelada`).
   - Ações do `admin`:
     - `Cadastrar apresentação` (diálogo com `Título`, `Disciplina`, `select[name=aluno_id]`, `select[name=orientador_id]`, `select[name=avaliadores_ids]`, botão `Salvar apresentação`).
     - `Editar` em apresentações `pendente`/`cancelada`.
     - `Agendar` (diálogo com `Data`, `Início`, `Fim`, `Sala` exibindo `Nome (modalidade)`, botão `Salvar horário`, `Voltar`, exibindo `role="alert"` em caso de conflito `409`).
     - `Remarcar`, `Cancelar` (confirmação com botão `Confirmar cancelamento`) e `Concluir` (confirmação com botão `Confirmar conclusão`) em apresentações `agendada`.
2. **Disciplinas (título `Disciplinas` — admin):** listagem, botão `Cadastrar disciplina` e `Editar` em diálogo (`Nome`, botão `Salvar disciplina`).
3. **Salas (título `Salas` — admin):** listagem, botão `Cadastrar sala` e `Editar` em diálogo (`Nome`, `Modalidade` padrão `presencial`, botão `Salvar sala`, exibindo `role="alert"` em caso de `409`).
4. **Usuários (título `Usuários` — admin):** listagem, botão `Cadastrar usuário` e `Editar` em diálogo (`Nome`, `E-mail`, `Senha`, `Perfil`, botão `Salvar usuário`, exibindo `role="alert"` em caso de erro).

## 4. Critérios de aceitação
- Compilação sem erros (`tsc --noEmit && vite build`).
- Aprovação integral da suíte independente de tela (`e2e/fluxos.spec.ts`) em ambas as versões.
- Análise estática conjunta de backend (`app`) e frontend (`frontend/src`) no SonarQube (`TCC-CLAUDE` e `TCC-GEMINI`).
