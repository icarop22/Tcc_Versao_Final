# Sobe UMA versao (ou as duas) em containers, cadastra os dados ficticios e abre o navegador.
#   .\iniciar.ps1 -Versao claude      -> http://localhost:8081
#   .\iniciar.ps1 -Versao gemini      -> http://localhost:8082
#   .\iniciar.ps1 -Versao ambas
#   .\iniciar.ps1 -Versao claude -Parar      (derruba os containers, mantem os bancos)
param(
  [Parameter(Mandatory=$true)][ValidateSet('claude','gemini','ambas')][string]$Versao,
  [switch]$Parar,
  [switch]$SemNavegador
)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$versoes = if ($Versao -eq 'ambas') { @('claude','gemini') } else { @($Versao) }
$porta = @{ claude = 8081; gemini = 8082 }

# 1. Docker precisa estar rodando (tenta abrir o Docker Desktop se nao estiver)
docker info *> $null
if ($LASTEXITCODE -ne 0) {
  $exe = "$env:ProgramFiles\Docker\Docker\Docker Desktop.exe"
  if (Test-Path $exe) { Write-Host 'Abrindo o Docker Desktop...'; Start-Process $exe }
  for ($i = 0; $i -lt 60; $i++) { Start-Sleep 3; docker info *> $null; if ($LASTEXITCODE -eq 0) { break } }
  if ($LASTEXITCODE -ne 0) { throw 'O Docker nao iniciou. Abra o Docker Desktop, espere ficar verde e rode de novo.' }
}

if ($Parar) {
  foreach ($v in $versoes) { docker compose stop "web-$v" "api-$v" }
  return
}

# 2. API + site de cada versao (banco proprio em volume proprio)
$servicos = @(); foreach ($v in $versoes) { $servicos += "api-$v", "web-$v" }
Write-Host "Construindo e iniciando: $($servicos -join ', ') (a primeira vez leva alguns minutos)..."
docker compose up -d --build --wait @servicos
if ($LASTEXITCODE -ne 0) { throw 'Falha ao subir os containers. Rode: docker compose logs --tail 50' }

# 3. Dados ficticios (os mesmos 8 apresentacoes, 15 cursos, 5 salas, 17 usuarios), so se o banco estiver vazio
foreach ($v in $versoes) {
  $nome = (Get-Culture).TextInfo.ToTitleCase($v)
  & "$PSScriptRoot\popular_demo.ps1" -Somente $nome
}

Write-Host ''
foreach ($v in $versoes) {
  $url = "http://localhost:$($porta[$v])"
  Write-Host "Versao $v NO AR: $url   (login admin@teste.com / Admin#123)" -ForegroundColor Green
  if (-not $SemNavegador) { Start-Process $url }
}
