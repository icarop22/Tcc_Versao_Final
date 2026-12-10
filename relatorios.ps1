# Sobe o SonarQube + painel, prepara token (1a vez), testa e analisa as duas versoes e atualiza o painel.
#   .\relatorios.ps1                       (as duas versoes)
#   .\relatorios.ps1 -Versoes claude
# Painel com graficos, tabelas, explicacoes, PDF e CSV: http://localhost:8080   |   SonarQube: http://localhost:9000
param([string[]]$Versoes = @('claude','gemini'))
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

docker info *> $null
if ($LASTEXITCODE -ne 0) { throw 'Docker nao esta rodando. Abra o Docker Desktop e tente de novo.' }

function Ler-Env($chave) {
  if (-not (Test-Path .env)) { return '' }
  $l = Get-Content .env -Encoding UTF8 | Where-Object { $_ -match "^$chave=" } | Select-Object -First 1
  if ($l) { return $l.Substring($chave.Length + 1) } else { return '' }
}

# 1. SonarQube no ar (a primeira inicializacao leva ~2 min)
Write-Host 'Iniciando o SonarQube...'
docker compose up -d --wait sonarqube
if ($LASTEXITCODE -ne 0) { throw 'O SonarQube nao ficou saudavel. Rode: docker compose logs --tail 80 sonarqube' }

# 2. Senha e token (so na primeira vez; ficam no .env local, fora do codigo)
$token = Ler-Env 'SONAR_TOKEN'
if (-not $token) {
  $senha = 'Tcc#Sonar2026-' + (Get-Random -Minimum 1000 -Maximum 9999)
  $b = 'http://localhost:9000'
  $auth = @{ Authorization = 'Basic ' + [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes('admin:admin')) }
  try {
    Invoke-RestMethod -Method Post -Uri "$b/api/users/change_password" -Headers $auth -Body @{ login = 'admin'; previousPassword = 'admin'; password = $senha } | Out-Null
  } catch { throw 'Nao consegui trocar a senha inicial do SonarQube (ja foi trocada antes?). Apague o volume com: docker compose down -v  e rode de novo.' }
  $auth = @{ Authorization = 'Basic ' + [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("admin:$senha")) }
  $r = Invoke-RestMethod -Method Post -Uri "$b/api/user_tokens/generate" -Headers $auth -Body @{ name = 'tcc-painel'; type = 'GLOBAL_ANALYSIS_TOKEN' }
  $token = $r.token
  Set-Content -Path .env -Value @("SONAR_TOKEN=$token", "SONAR_ADMIN_SENHA=$senha") -Encoding UTF8
  Write-Host "Token criado e gravado em .env (senha do admin do Sonar: $senha)"
}
$env:SONAR_TOKEN = $token

# 3. Painel (recebe o token pelo .env)
docker compose up -d --build --wait painel
if ($LASTEXITCODE -ne 0) { throw 'O painel nao iniciou. Rode: docker compose logs --tail 50 painel' }

# 4. Testes + analise de cada versao
$execucao = Get-Date -Format 'yyyyMMdd-HHmmss'
$info = @{}
foreach ($v in $Versoes) {
  $h = (Get-ChildItem "$v\app", "$v\frontend\src" -Recurse -File | Get-FileHash -Algorithm SHA1 | ForEach-Object { $_.Hash }) -join ''
  $codigo = ([BitConverter]::ToString([Security.Cryptography.SHA1]::Create().ComputeHash([Text.Encoding]::UTF8.GetBytes($h))) -replace '-', '').Substring(0, 8).ToLower()
  Write-Host "== $v : testes e cobertura"
  docker compose run --rm --no-deps "testar-$v"
  if ($LASTEXITCODE -ne 0) { throw "Falha ao testar a versao $v." }
  Write-Host "== $v : analise do SonarQube (aguarda o processamento)"
  $env:CODIGO = $codigo
  docker compose run --rm --no-deps "scanner-$v"
  if ($LASTEXITCODE -ne 0) { Write-Warning "O scanner de $v terminou com codigo $LASTEXITCODE (pode ser Quality Gate reprovado); veja o log acima." }
  [xml]$xml = Get-Content "$v\.analise\independentes.xml" -Encoding UTF8
  $s = $xml.testsuites.testsuite
  $total = [int]$s.tests
  $info[$v] = @{ codigo = $codigo; testes = @{ total = $total; aprovados = $total - [int]$s.failures - [int]$s.errors - [int]$s.skipped } }
}

# 5. Atualiza o painel
$corpo = @{ execucao = $execucao; versoes = $info } | ConvertTo-Json -Depth 5
Invoke-RestMethod -Method Post -Uri http://localhost:8080/api/coletar -ContentType 'application/json' -Body $corpo | Format-List
Write-Host "Execucao $execucao concluida. Painel: http://localhost:8080" -ForegroundColor Green
Start-Process http://localhost:8080
