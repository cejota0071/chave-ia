# Script PowerShell para organizar a estrutura
param([switch]$Force)

Write-Host "📁 REORGANIZANDO ESTRUTURA DO PROJETO" -ForegroundColor Green

# 1. Criar diretórios principais
$directories = @(
    "frontend/public",
    "frontend/public/assets",
    "frontend/public/assets/css",
    "frontend/public/assets/js",
    "frontend/public/assets/images",
    "frontend/app",
    "frontend/app/assets",
    "backend/engine/app",
    "backend/engine/core",
    "backend/engine/services",
    "backend/engine/admin",
    "shared/static",
    "shared/utils",
    "tests/frontend",
    "tests/backend",
    "tests/integration",
    "docker",
    "docs",
    "scripts"
)

foreach ($dir in $directories) {
    if (!(Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
        Write-Host "  Criado: $dir" -ForegroundColor Cyan
    }
}

# 2. Mover arquivos HTML para o lugar correto
$htmlFiles = Get-ChildItem -Filter "*.html" -Path "." | Where-Object {$_.Directory.Name -ne "frontend"}

foreach ($file in $htmlFiles) {
    $dest = "frontend/public/$($file.Name)"

    if ($Force -or !(Test-Path $dest)) {
        Move-Item -Path $file.FullName -Destination $dest -Force
        Write-Host "  Movido: $($file.Name) -> frontend/public/" -ForegroundColor Yellow
    }
}

# 3. Mover admin para backend/engine/admin se existir
if (Test-Path "admin") {
    Move-Item -Path "admin" -Destination "backend/engine/admin" -Force
    Write-Host "  Movido: admin -> backend/engine/admin" -ForegroundColor Yellow
}

# 4. Verificar e mover engine/
if (Test-Path "engine") {
    # Mover tudo exceto o que já foi movido
    Get-ChildItem -Path "engine" | ForEach-Object {
        $dest = "backend/engine/$($_.Name)"
        if (!(Test-Path $dest)) {
            Move-Item -Path $_.FullName -Destination $dest -Force
        }
    }
    Remove-Item -Path "engine" -Recurse -Force
    Write-Host "  Movido: engine/ -> backend/engine/" -ForegroundColor Yellow
}

# 5. Mover arquivos estáticos
if (Test-Path "static") {
    Get-ChildItem -Path "static" | ForEach-Object {
        Move-Item -Path $_.FullName -Destination "frontend/public/assets/" -Force
    }
    Remove-Item -Path "static" -Recurse -Force
    Write-Host "  Movido: static/ -> frontend/public/assets/" -ForegroundColor Yellow
}

Write-Host "`n✅ ESTRUTURA ORGANIZADA COM SUCESSO!" -ForegroundColor Green
Write-Host "📋 Próximos passos:" -ForegroundColor Blue
Write-Host "   1. Execute: python fix_imports.py"
Write-Host "   2. Execute: pip install -r requirements.txt"
Write-Host "   3. Execute: pytest tests/ -v"
