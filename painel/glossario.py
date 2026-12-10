"""Explicação dos indicadores do SonarQube. Texto apenas descritivo, sem juízo de valor.
Fonte das definições: documentação oficial do SonarQube Server (Metrics definition).
Usado pelo PDF, pelo painel e pelo arquivo evidencias/GLOSSARIO_SONAR.md."""

# (grupo, [(título, texto), ...])
GLOSSARIO = [
    ("Como o SonarQube organiza a medição", [
        ("Três dimensões de qualidade",
         "O SonarQube classifica os problemas encontrados em três dimensões: Confiabilidade (bugs), Segurança "
         "(vulnerabilidades e pontos sensíveis) e Manutenibilidade (code smells). Cada problema tem uma severidade "
         "(informativa, baixa/menor, média/maior, alta/crítica ou bloqueadora). Os problemas são indícios apontados "
         "por regras automáticas, não defeitos confirmados."),
        ("Escopos deste relatório",
         "Os valores são mostrados para o sistema inteiro (geral), para o backend (pasta app) e para o frontend "
         "(pasta frontend/src), porque as duas partes usam linguagens e regras diferentes."),
        ("Valores por mil linhas",
         "Não é uma métrica do SonarQube: é um cálculo do painel (contagem dividida pelas linhas de código e "
         "multiplicada por mil). Serve para relacionar um total ao tamanho do código, já que códigos maiores "
         "tendem a acumular mais ocorrências."),
    ]),
    ("Tamanho", [
        ("Linhas de código (ncloc)",
         "Linhas físicas que têm ao menos um caractere que não seja espaço, tabulação ou parte de comentário. "
         "Linhas em branco e comentários não entram."),
    ]),
    ("Confiabilidade e segurança", [
        ("Bugs",
         "Trechos que o SonarQube considera capazes de produzir comportamento incorreto na execução. Pertencem à "
         "dimensão Confiabilidade."),
        ("Vulnerabilidades",
         "Pontos do código que podem ser explorados por um atacante. Pertencem à dimensão Segurança."),
        ("Pontos sensíveis de segurança (security hotspots)",
         "Trechos que usam recursos sensíveis e que exigem revisão manual: o SonarQube não os classifica sozinho "
         "como vulnerabilidade. Cada um é marcado como revisado quando alguém o reconhece, corrige ou declara seguro."),
        ("Nota de confiabilidade (A a E)",
         "Depende do bug mais grave existente: A = nenhum bug; B = ao menos um bug menor; C = ao menos um maior; "
         "D = ao menos um crítico; E = ao menos um bloqueador."),
        ("Nota de segurança (A a E)",
         "Mesma lógica da confiabilidade, aplicada às vulnerabilidades: A = nenhuma; B a E conforme a severidade "
         "mais alta encontrada (menor, maior, crítica, bloqueadora)."),
    ]),
    ("Manutenibilidade", [
        ("Code smells",
         "Trechos que não impedem o funcionamento, mas tornam o código mais difícil de ler, alterar ou evoluir."),
        ("Dívida técnica (minutos)",
         "Soma do esforço estimado, em minutos, para corrigir todos os problemas de manutenibilidade. O esforço de "
         "cada um vem da regra que o detectou. Quando exibido em dias, o SonarQube considera 8 horas por dia."),
        ("Razão da dívida técnica (%)",
         "Dívida técnica dividida pelo custo estimado de escrever o código inteiro, que por padrão é de 30 minutos "
         "por linha de código."),
        ("Nota de manutenibilidade (A a E)",
         "Calculada pela razão da dívida técnica: A até 5%; B de 5% a menos de 10%; C de 10% a menos de 20%; "
         "D de 20% a menos de 50%; E a partir de 50%."),
        ("Complexidade ciclomática",
         "Para cada função, 1 mais o número de ramificações condicionais (if, laços, operadores lógicos e similares). "
         "O valor exibido é a soma de todas as funções e indica a quantidade de caminhos de execução."),
        ("Complexidade cognitiva",
         "Estima o quanto é difícil entender o fluxo de controle de uma função. Diferente da ciclomática, que conta "
         "caminhos, ela cresce com desvios e com o aninhamento de estruturas."),
        ("Duplicação (%)",
         "Linhas envolvidas em blocos repetidos, divididas pelo total de linhas. Para Python e TypeScript, um bloco "
         "conta como duplicado quando tem pelo menos 100 tokens seguidos em ao menos 10 linhas; diferenças de "
         "indentação e de textos literais são ignoradas. O SonarQube não mede duplicação em CSS."),
    ]),
    ("Testes e portão de qualidade", [
        ("Cobertura de testes (%)",
         "Proporção do código executável (linhas e condições) que os testes automatizados executam. O SonarQube não "
         "a calcula sozinho: lê um relatório externo. Neste trabalho esse relatório existe apenas para o backend "
         "(pytest-cov); por isso o frontend aparece sem cobertura. O frontend é validado por testes ponta a ponta "
         "(Playwright), que não geram cobertura."),
        ("Quality Gate",
         "Conjunto de condições sobre as métricas, definido no SonarQube. O resultado é Aprovado quando todas são "
         "atendidas e Reprovado quando alguma falha. A configuração padrão avalia principalmente o código novo; em uma "
         "primeira análise, todo o código costuma ser tratado como novo."),
    ]),
]
