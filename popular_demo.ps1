# Popula os bancos de demonstracao (Versao Claude :8081 e Versao Gemini :8082)
# com dados ficticios realistas identicos via API REST (sem alterar testes nem SonarQube).
param([string]$Somente = '')
$ErrorActionPreference = 'Stop'

function Invoke-ApiJson {
    param(
        [string]$BaseUrl,
        [string]$Method,
        [string]$Path,
        [hashtable]$Headers = @{},
        [object]$Body = $null
    )
    $uri = "$BaseUrl$Path"
    $params = @{
        Method  = $Method
        Uri     = $uri
        Headers = $Headers
    }
    if ($null -ne $Body) {
        $json = $Body | ConvertTo-Json -Depth 5 -Compress
        $params['Body'] = [System.Text.Encoding]::UTF8.GetBytes($json)
        $params['ContentType'] = 'application/json; charset=utf-8'
    }
    return Invoke-RestMethod @params
}

$cursos = @(
    'Ciência da Computação',
    'Engenharia de Software',
    'Sistemas de Informação',
    'Análise e Desenvolvimento de Sistemas',
    'Engenharia Civil',
    'Engenharia Elétrica',
    'Engenharia Mecânica',
    'Engenharia de Produção',
    'Direito',
    'Administração',
    'Medicina',
    'Psicologia',
    'Arquitetura e Urbanismo',
    'Ciências Contábeis',
    'Enfermagem'
)

$salasDefinicao = @(
    @{ nome = 'Auditório Central'; modalidade = 'presencial' },
    @{ nome = 'Sala B-204 (Computação)'; modalidade = 'presencial' },
    @{ nome = 'Laboratório 03 — Inovação'; modalidade = 'presencial' },
    @{ nome = 'Sala Virtual Google Meet'; modalidade = 'remota' },
    @{ nome = 'Sala Virtual Microsoft Teams'; modalidade = 'remota' }
)

$usuariosExtras = @(
    @{ nome = 'Lucas Ferreira Mendes'; email = 'lucas.mendes@teste.com'; senha = 'Senha#123'; perfil = 'aluno' },
    @{ nome = 'Mariana Costa Oliveira'; email = 'mariana.oliveira@teste.com'; senha = 'Senha#123'; perfil = 'aluno' },
    @{ nome = 'Gabriel Henrique Souza'; email = 'gabriel.souza@teste.com'; senha = 'Senha#123'; perfil = 'aluno' },
    @{ nome = 'Beatriz Almeida Rocha'; email = 'beatriz.rocha@teste.com'; senha = 'Senha#123'; perfil = 'aluno' },
    @{ nome = 'Rafael Nogueira Lima'; email = 'rafael.lima@teste.com'; senha = 'Senha#123'; perfil = 'aluno' },
    @{ nome = 'Juliana Martins Ribeiro'; email = 'juliana.ribeiro@teste.com'; senha = 'Senha#123'; perfil = 'aluno' },
    @{ nome = 'Prof. Dr. Ricardo Tavares'; email = 'ricardo.tavares@teste.com'; senha = 'Senha#123'; perfil = 'orientador' },
    @{ nome = 'Profa. Dra. Fernanda Cavalcanti'; email = 'fernanda.cavalcanti@teste.com'; senha = 'Senha#123'; perfil = 'orientador' },
    @{ nome = 'Prof. Me. Eduardo Campos'; email = 'eduardo.campos@teste.com'; senha = 'Senha#123'; perfil = 'avaliador' },
    @{ nome = 'Profa. Dra. Patrícia Moreira'; email = 'patricia.moreira@teste.com'; senha = 'Senha#123'; perfil = 'avaliador' }
)

# Dentro do Docker os enderecos vem das variaveis; fora dele, usa as portas publicadas.
$alvos = @(
    @{ nome = 'Claude'; url = $(if ($env:URL_CLAUDE) { $env:URL_CLAUDE } else { 'http://127.0.0.1:8081/api' }) },
    @{ nome = 'Gemini'; url = $(if ($env:URL_GEMINI) { $env:URL_GEMINI } else { 'http://127.0.0.1:8082/api' }) }
)

if ($Somente) { $alvos = @($alvos | Where-Object { $_.nome -eq $Somente }) }
foreach ($alvo in $alvos) {
    Write-Host "=== Populando Versao $($alvo.nome) ($($alvo.url)) ==="
    $login = Invoke-ApiJson -BaseUrl $alvo.url -Method 'POST' -Path '/auth/login' -Body @{
        email = 'admin@teste.com'
        senha = 'Admin#123'
    }
    $headers = @{ Authorization = "Bearer $($login.access_token)" }

    $jaExistentes = Invoke-ApiJson -BaseUrl $alvo.url -Method 'GET' -Path '/apresentacoes' -Headers $headers
    if (@($jaExistentes).Count -gt 0) {
        Write-Host "  -> O banco ja tem apresentacoes; nada foi alterado."
        continue
    }

    # 1. Cadastrar 15 principais cursos do Brasil (evitando duplicar se ja existirem)
    $discExistentes = @{}
    foreach ($d in (Invoke-ApiJson -BaseUrl $alvo.url -Method 'GET' -Path '/disciplinas' -Headers $headers)) {
        $discExistentes[$d.nome] = $d.id
    }
    $discIds = @{}
    foreach ($curso in $cursos) {
        if ($discExistentes.ContainsKey($curso)) {
            $discIds[$curso] = $discExistentes[$curso]
        } else {
            $criada = Invoke-ApiJson -BaseUrl $alvo.url -Method 'POST' -Path '/disciplinas' -Headers $headers -Body @{ nome = $curso }
            $discIds[$curso] = $criada.id
        }
    }

    # 2. Cadastrar salas
    $salasExistentes = @{}
    foreach ($s in (Invoke-ApiJson -BaseUrl $alvo.url -Method 'GET' -Path '/salas' -Headers $headers)) {
        $salasExistentes[$s.nome] = $s.id
    }
    $salaIds = @{}
    foreach ($sDef in $salasDefinicao) {
        if ($salasExistentes.ContainsKey($sDef.nome)) {
            $salaIds[$sDef.nome] = $salasExistentes[$sDef.nome]
        } else {
            $criada = Invoke-ApiJson -BaseUrl $alvo.url -Method 'POST' -Path '/salas' -Headers $headers -Body $sDef
            $salaIds[$sDef.nome] = $criada.id
        }
    }

    # 3. Cadastrar usuarios com nomes reais ficticios
    $usersPorEmail = @{}
    foreach ($u in (Invoke-ApiJson -BaseUrl $alvo.url -Method 'GET' -Path '/usuarios' -Headers $headers)) {
        if ($u.email) { $usersPorEmail[$u.email] = $u.id }
    }
    foreach ($uDef in $usuariosExtras) {
        if (-not $usersPorEmail.ContainsKey($uDef.email)) {
            $criado = Invoke-ApiJson -BaseUrl $alvo.url -Method 'POST' -Path '/usuarios' -Headers $headers -Body $uDef
            $usersPorEmail[$criado.email] = $criado.id
        }
    }

    # 4. Cadastrar 8 apresentacoes de TCC ficticias realistas (sem duplicar por titulo)
    $apresExistentes = @{}
    foreach ($a in (Invoke-ApiJson -BaseUrl $alvo.url -Method 'GET' -Path '/apresentacoes' -Headers $headers)) {
        $apresExistentes[$a.titulo] = $a.id
    }

    $apresentacoesDef = @(
        @{
            titulo      = 'Análise comparativa de qualidade de código gerado por LLMs em aplicações web'
            curso       = 'Ciência da Computação'
            aluno       = 'lucas.mendes@teste.com'
            orientador  = 'ricardo.tavares@teste.com'
            avaliadores = @('eduardo.campos@teste.com', 'patricia.moreira@teste.com')
            acao        = 'agendar'
            inicio      = '2026-12-10T09:00:00'
            fim         = '2026-12-10T10:00:00'
            sala        = 'Auditório Central'
        },
        @{
            titulo      = 'Arquitetura de microsserviços resilientes para sistemas acadêmicos distribuídos'
            curso       = 'Engenharia de Software'
            aluno       = 'mariana.oliveira@teste.com'
            orientador  = 'fernanda.cavalcanti@teste.com'
            avaliadores = @('eduardo.campos@teste.com', 'aval1@teste.com')
            acao        = 'agendar'
            inicio      = '2026-12-10T10:30:00'
            fim         = '2026-12-10T11:30:00'
            sala        = 'Sala B-204 (Computação)'
        },
        @{
            titulo      = 'Detecção automatizada de fraudes financeiras utilizando aprendizado de máquina'
            curso       = 'Sistemas de Informação'
            aluno       = 'gabriel.souza@teste.com'
            orientador  = 'orient1@teste.com'
            avaliadores = @('patricia.moreira@teste.com', 'aval2@teste.com')
            acao        = 'agendar'
            inicio      = '2026-12-10T14:00:00'
            fim         = '2026-12-10T15:00:00'
            sala        = 'Laboratório 03 — Inovação'
        },
        @{
            titulo      = 'Aplicativo móvel para monitoramento remoto de pacientes hipertensos'
            curso       = 'Enfermagem'
            aluno       = 'beatriz.rocha@teste.com'
            orientador  = 'orient2@teste.com'
            avaliadores = @('aval1@teste.com', 'aval2@teste.com')
            acao        = 'agendar'
            inicio      = '2026-12-11T09:00:00'
            fim         = '2026-12-11T10:00:00'
            sala        = 'Sala Virtual Google Meet'
        },
        @{
            titulo      = 'Automação residencial de baixo custo com IoT e geração fotovoltaica'
            curso       = 'Engenharia Elétrica'
            aluno       = 'rafael.lima@teste.com'
            orientador  = 'ricardo.tavares@teste.com'
            avaliadores = @('eduardo.campos@teste.com', 'aval1@teste.com')
            acao        = 'pendente'
        },
        @{
            titulo      = 'Impactos da inteligência artificial generativa na proteção de dados sob a LGPD'
            curso       = 'Direito'
            aluno       = 'juliana.ribeiro@teste.com'
            orientador  = 'fernanda.cavalcanti@teste.com'
            avaliadores = @('patricia.moreira@teste.com', 'aval2@teste.com')
            acao        = 'pendente'
        },
        @{
            titulo      = 'Gestão enxuta de estoque aplicada a pequenas indústrias de Goiás'
            curso       = 'Administração'
            aluno       = 'aluno1@teste.com'
            orientador  = 'orient1@teste.com'
            avaliadores = @('eduardo.campos@teste.com', 'aval1@teste.com')
            acao        = 'concluir'
            inicio      = '2026-12-09T14:00:00'
            fim         = '2026-12-09T15:00:00'
            sala        = 'Sala Virtual Microsoft Teams'
        },
        @{
            titulo      = 'Reabilitação urbana sustentável de espaços públicos em áreas metropolitanas'
            curso       = 'Arquitetura e Urbanismo'
            aluno       = 'aluno2@teste.com'
            orientador  = 'orient2@teste.com'
            avaliadores = @('patricia.moreira@teste.com', 'aval2@teste.com')
            acao        = 'cancelar'
            inicio      = '2026-12-12T16:00:00'
            fim         = '2026-12-12T17:00:00'
            sala        = 'Auditório Central'
        }
    )

    foreach ($ap in $apresentacoesDef) {
        if ($apresExistentes.ContainsKey($ap.titulo)) {
            continue
        }
        $body = @{
            titulo          = $ap.titulo
            aluno_id        = [int]$usersPorEmail[$ap.aluno]
            orientador_id   = [int]$usersPorEmail[$ap.orientador]
            disciplina_id   = [int]$discIds[$ap.curso]
            avaliadores_ids = @($ap.avaliadores | ForEach-Object { [int]$usersPorEmail[$_] })
        }
        $criada = Invoke-ApiJson -BaseUrl $alvo.url -Method 'POST' -Path '/apresentacoes' -Headers $headers -Body $body
        $id = $criada.id

        if ($ap.acao -in @('agendar', 'concluir', 'cancelar')) {
            Invoke-ApiJson -BaseUrl $alvo.url -Method 'POST' -Path "/apresentacoes/$id/agendamento" -Headers $headers -Body @{
                inicio  = $ap.inicio
                fim     = $ap.fim
                sala_id = [int]$salaIds[$ap.sala]
            } | Out-Null
        }
        if ($ap.acao -eq 'concluir') {
            Invoke-ApiJson -BaseUrl $alvo.url -Method 'POST' -Path "/apresentacoes/$id/concluir" -Headers $headers | Out-Null
        }
        if ($ap.acao -eq 'cancelar') {
            Invoke-ApiJson -BaseUrl $alvo.url -Method 'DELETE' -Path "/apresentacoes/$id/agendamento" -Headers $headers | Out-Null
        }
    }

    $totDisc = (Invoke-ApiJson -BaseUrl $alvo.url -Method 'GET' -Path '/disciplinas' -Headers $headers).Count
    $totSalas = (Invoke-ApiJson -BaseUrl $alvo.url -Method 'GET' -Path '/salas' -Headers $headers).Count
    $totUsers = (Invoke-ApiJson -BaseUrl $alvo.url -Method 'GET' -Path '/usuarios' -Headers $headers).Count
    $totApres = (Invoke-ApiJson -BaseUrl $alvo.url -Method 'GET' -Path '/apresentacoes' -Headers $headers).Count
    Write-Host "  -> Cursos/Disciplinas: $totDisc | Salas: $totSalas | Usuarios: $totUsers | Apresentacoes: $totApres"
}
