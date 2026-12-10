# ESTRATÉGIA DOS PROMPTS

Documento informativo do TCC "Engenharia de Software Assistida por LLMs e o Paradigma Vibe Coding: análise comparativa da qualidade de código gerado por Gemini e Claude".

Este arquivo serve só de consulta e apoio para explicar a estratégia. Não é usado pelo código nem pelos scripts do projeto.

---

## 1. Ideia central

Separei **o que o sistema deve fazer** (especificações) de **como pedir** (prompts). As especificações e os prompts foram os mesmos para as duas IAs.

O sistema construído é um aplicativo de agendamento de apresentações de TCC. O backend usa FastAPI e SQLite, e o frontend usa React, TypeScript e Vite.

| | Versão Claude | Versão Gemini |
|---|---|---|
| Ferramenta | Claude Code | Google Antigravity |
| Modelo | Claude Sonnet 5.5 | Gemini 4 Neon (High) |

## 2. Os quatro princípios

1. **Especificação separada da instrução.** Todo o comportamento esperado está em documentos de especificação (`SPEC.md`, `SPEC_FASE2.md` e `SPEC_FRONTEND.md`). O prompt apenas manda ler a especificação e implementar a etapa pedida.
2. **Texto idêntico para as duas IAs.** O mesmo texto foi enviado ao Claude e ao Gemini, na mesma ordem, sem adaptar o estilo a cada ferramenta.
3. **Etapas pequenas e verificáveis.** Cada etapa termina com testes, para que o resultado possa ser conferido antes de seguir.
4. **Isolamento.** Cada IA trabalhou somente na pasta da sua versão, sem acesso à versão da outra e sem acesso à suíte de testes independente.

## 3. Fases e uso de cada prompt

| Fase | Etapas | Como foi enviado | O que gerou |
|---|---|---|---|
| 1 | 1 a 5 | Um prompt único com as regras gerais e as 5 etapas em sequência | Backend: estrutura e login, cadastros, agendamento com detecção de conflitos, consulta e testes |
| 2 | 6 a 9 | Quatro prompts separados, um por etapa | Nome e cadastro de usuários, edição de cadastros, testes e organização das dependências |
| 3 | 10 | Especificação de telas (`SPEC_FRONTEND.md`) como referência | Frontend (interface web) |

## 4. Regra de negócio central

O sistema não permite agendar duas apresentações no mesmo horário se elas compartilharem aluno, professor ou sala presencial. Uma apresentação que termina às 15h e outra que começa às 15h não entram em conflito. A conformidade com essa regra foi verificada por uma suíte independente de 29 testes, que as duas versões aprovaram.

## 5. Onde encontrar cada material

| Material | Local |
|---|---|
| Prompt da fase 1 (integral) | `arquivo_rodada1\versao_claude\PROMPT_COMPLETO.md` (cópia idêntica na pasta do Gemini) |
| Prompts da fase 2 (etapas 6 a 9) | `tcc_versaofinal\comum\PROMPTS_FASE2.md` |
| Especificações | `tcc_atualizado\comum\` |
| No texto do TCC | Seção 4.1 (estratégia e quadro das etapas) e Apêndice A (texto dos prompts) |

## 6. Como provar que o prompt foi o mesmo

Os arquivos de prompt e de especificação das duas versões são idênticos byte a byte (`PROMPTS.md`, `PROMPT_COMPLETO.md`, `SPEC.md`, `SPEC_FASE2.md` e `SPEC_FRONTEND.md`). Isso pode ser conferido comparando o hash dos arquivos nas duas pastas.

## 7. Limitações a declarar

- O texto exato do prompt do frontend (etapa 10) não foi preservado para a versão Gemini, somente a especificação de telas.
- É uma execução por ferramenta (quase-experimento com n = 1), então os resultados não se generalizam como se fossem estatísticos.
- A segunda rodada do protocolo, com execução automatizada e tempos medidos, existe completa apenas para o Claude. Para o Gemini a cota gratuita da API foi esgotada, e por isso o resultado final usa a primeira rodada das duas versões.

## 8. Frase para explicar ao professor

"Escrevi o que o sistema deve fazer em especificações e usei prompts curtos e idênticos para pedir cada etapa às duas IAs. Assim, a diferença no código vem da ferramenta, e não de instruções diferentes."
